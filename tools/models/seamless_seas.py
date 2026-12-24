#!/usr/bin/env python3
"""Seamless continents (F-164): the sea maps and handoff rules for the atlas seamless_atlas.py lays out, for
mod-seamless-ocean and the wowdecomp client's seamless ocean (after Kalibros's make_ocean_maps.py, generalised from
his three hand-placed frames to any atlas).

  python -I seamless_seas.py plan  ATLAS.json LANDTILES.json
  python -I seamless_seas.py build ATLAS.json LANDTILES.json CLIENT_DATA OUT_DIR MODPAK [--realm 256-bit]

Ownership: every atlas tile has one owner, the frame whose map a player there belongs on.
- A continent's frame (its 64 x 64 grid at its atlas offset) owns the tiles nearest its land among the frames whose
  inner 62 x 62 tiles cover the tile (Chebyshev distance to land, ties to the lower map id), so seams lie halfway between two coasts.
- Tiles no continent frame covers go to open-sea frames: 64 x 64 grids of ocean laid 62 tiles apart over the rest
  of the atlas. Every seam lies at least a tile inside both frames it joins.
- The atlas wraps both ways (WRAP, a torus): a sea's edge hands the player over to the frame across the wrap, so
  no map has an edge to stop at.

Sea maps (ids SEA_BASE + n): each continent frame gets one in the same frame. The client loads a continent and its
sea map as one tile table (frame union), so the sea map's client files are only the ocean tiles the continent lacks;
a handoff between the two keeps the loaded terrain. Its region is the frame's open water reached from the edge of
the continent's owned area or the frame's edge without crossing land (islands and inland water stay with the
continent). Each open-sea frame is a sea map of generated ocean. Generated tiles are byte copies of one open-ocean
tile of the continent itself (TEMPLATES: its format matches the continent's WDT header) with the chunk positions
moved; open-sea frames copy EK's. They aren't shipped: each sea's .seamless names its template ("template <file>"), and
the wowdecomp client loads it for every tile the sea's WDT lists but its folder lacks and moves the chunks.

Handoff rules (seamless_ocean_boundary, as make_ocean_maps.boundary_rules): a continent tile the sea owns hands the
player to the sea map (adopt, same frame); a sea's coast copies hand back to the continent; a sea tile next to land
is a neutral band (whoever is there stays); a tile owned by another frame hands over to that frame's sea map,
shifted into its frame (stream). A continent tile out in another frame's water (Open Azeroth's filler ocean) hands
over the same way.

build writes into OUT_DIR:
  client/   World\\Maps\\<Dir>\\ (.wdt, .wdl, .seamless, the Maelstrom's filled tiles), World\\Maps\\SeamlessOcean.txt,
            World\\Maps\\SeamlessFrames.txt (write_frames; also alone: frames ATLAS LANDTILES OUT_DIR), each sea's
            Textures\\Minimap\\<Dir>\\ocean.blp and DBFilesClient\\WorldMapTransforms.dbc1-seamless; pack it
            with mpq_build.py into Data\\patch-Seamless.MPQ (flat ocean packs to ~6 KB a tile)
  server.sh hard-links the sea maps' server grids to the continents' grids and frozen template copies (run in the maps folder)
and into MODPAK: dbc/[F-164]_map.sql, dbc/[F-164]_light.sql, sql/db-world/base/[F-164]_seamless_ocean.sql (rules and
sea maps) and sql/db-world/base/[F-164]_terrain_swap_phase.sql (the continents' terrain swaps on their seas). LANDTILES.json: every server grid's highest ground (landtiles.py on the server's maps folder)."""
import argparse, json, os, re, struct, sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq_extract import extract  # noqa: E402
from adt_fill_ocean import fill  # noqa: E402

OPEN_SEA_Z = -20.0   # as Kalibros's PURE_OCEAN_MAX_Z: a tile whose ground stays below this is open sea
# The atlas wraps both ways (a torus): columns repeat every WRAP[0], rows every WRAP[1], so the world has no edge.
# Each wrap's sea is as wide as the gap the same coasts have the other way round: Kalimdor's east coast to EK's west
# coast is 92 columns, so EK's east coast is 92 columns from Kalimdor's west coast across the wrap (200 + 92); north to
# south, Northrend's south coast to the Tuskarr island (Iskirr, the South Pole, rows 126-127, 12 rows south of
# Pandaria) is 97 rows, and so is the island to Northrend's north coast across the wrap (rows 8-127 + 97). The box is
# centred on the land.
WRAP = (292, 217)
SEA_BASE = 9000      # sea map ids (and their Light.dbc ids) from here: continents' seas first, then open-sea frames
TILE = 1600.0 / 3.0
CHUNK = TILE / 16.0
HANDOFF_MARGIN = 50.0  # yards inside a foreign-owned tile before the handoff starts (Kalibros's MARGIN)
ADOPT, STREAM = 1, 0
DIRS = {0: "Azeroth", 1: "Kalimdor", 571: "Northrend", 870: "HawaiiMainland", 1220: "Troll Raid",
        1643: "KulTiras", 1642: "Zandalar", 2444: "DragonIsles", 2552: "KhazAlgar", 1469: "MaelstromShaman",
        1718: "Nazjatar", 2175: "ExilesReach", 860: "NewRaceStartZone", 2991: "ZephrasIsle", 10001: "RisenDepths"}
NAMES = {0: "Eastern Kingdoms", 1: "Kalimdor", 571: "Northrend", 870: "Pandaria", 1220: "the Broken Isles",
         1643: "Kul Tiras", 1642: "Zandalar", 2444: "the Dragon Isles", 2552: "Khaz Algar", 1469: "the Maelstrom",
         1718: "Nazjatar", 2175: "Exile's Reach", 860: "the Wandering Isle", 2991: "Zephras Isle", 10001: "the Risen Depths"}
# continents joined after the first nine: their sea maps come after the open seas, so the earlier ids stay
LATE = (1469, 1718, 2175, 860, 2991, 10001)   # the Maelstrom (2026-12-10), the islands (2026-12-12)
# continents whose tiles have no water of their own: every chunk gets a flat ocean of this liquid type at 0 (the
# client's tiles, written into OUT/client), but the dry funnel (adt_fill_ocean.py: X, Y, radius, below). The
# Maelstrom: liquid 2000, invisible ocean ([F-164]_liquidtype.sql; the wowdecomp client doesn't draw it), so the
# whirlpool model shows and is swimmable, as the seas round it
FILL = {1469: (2000, (800.0, 800.0, 430.0, -100.0))}
EK_LIGHT = 1         # EK's map-wide light (stock Light.dbc): the open-sea frames light like EK's sea
TAG = "F-164"
# Maps stacked over the same tiles, joined where both have the same building: (map, to map, x/y box on map, z range
# on map going to the other, z range on the other going back, shift to the other). Khaz Algar's Coreway
# (11ea_earthen_corridor01.wmo, tile 36_27) is on the surface 2552 at z 154.91 and on the underground 2601 at
# 1286.24, x/y 0.34/0.82 off: down past surface -350 is underground 781, up past underground 881 is surface -250, so
# the 100 yards between can't bounce a player back.
STACKED = [(2552, 2601, (2217.0, 2573.0, -2621.0, -2179.0), (-776.0, -350.0), (881.0, 1402.0), (0.34, 0.82, 1131.33))]


def load(atlas_path, land_path):
    atlas = {int(m): tuple(o) for m, o in json.load(open(atlas_path)).items()}
    raw = json.load(open(land_path))
    tiles = {m: {tuple(map(int, k.split(","))): h for k, h in raw[str(m)].items()} for m in atlas}
    return atlas, tiles


def ownership(atlas, tiles):
    """(owner {(gx, gy): continent map id or ('sea', k)}, box, land {map: local tiles}, open frames [(gx0, gy0)])."""
    land = {m: {t for t, h in tiles[m].items() if h > OPEN_SEA_Z} for m in atlas}
    gland = {m: {(x + atlas[m][0], y + atlas[m][1]) for x, y in land[m]} for m in atlas}
    every = set().union(*gland.values())
    lx0, lx1 = min(p[0] for p in every), max(p[0] for p in every)
    ly0, ly1 = min(p[1] for p in every), max(p[1] for p in every)
    assert lx1 - lx0 < WRAP[0] - 2 and ly1 - ly0 < WRAP[1] - 2, "the land doesn't fit in the wrap"
    x0, y0 = lx0 - (WRAP[0] - (lx1 - lx0 + 1)) // 2, ly0 - (WRAP[1] - (ly1 - ly0 + 1)) // 2
    x1, y1 = x0 + WRAP[0] - 1, y0 + WRAP[1] - 1
    assert all(x0 <= o[0] and o[0] + 63 <= x1 and y0 <= o[1] and o[1] + 63 <= y1 for o in atlas.values()), \
        "a continent's frame crosses the wrap"
    dist = {}
    for m in atlas:   # distance to each continent's land: breadth-first over the box, 8-way (Chebyshev)
        d = {p: 0 for p in gland[m] if x0 <= p[0] <= x1 and y0 <= p[1] <= y1}
        todo = deque(d)
        while todo:
            x, y = todo.popleft()
            for nx in (x - 1, x, x + 1):
                for ny in (y - 1, y, y + 1):
                    if x0 <= nx <= x1 and y0 <= ny <= y1 and (nx, ny) not in d:
                        d[(nx, ny)] = d[(x, y)] + 1
                        todo.append((nx, ny))
        dist[m] = d
    # a frame owns only its inner 62 x 62 tiles, so every seam lies a tile inside both frames it joins and each
    # side has the other's tiles in its grid for the handoff strip (as Kalibros's owner())
    covers = lambda m, gx, gy: 1 <= gx - atlas[m][0] < 63 and 1 <= gy - atlas[m][1] < 63  # noqa: E731
    owner = {}
    for gx in range(x0, x1 + 1):
        for gy in range(y0, y1 + 1):
            cands = [m for m in atlas if covers(m, gx, gy)]
            if cands:
                owner[(gx, gy)] = min(cands, key=lambda m: (dist[m][(gx, gy)], m))
    frames = {}
    for gx in range(x0, x1 + 1):
        for gy in range(y0, y1 + 1):
            if (gx, gy) not in owner:
                frames.setdefault(((gx - x0) // 62, (gy - y0) // 62), []).append((gx, gy))
    open_frames = []
    for key, cells in sorted(frames.items()):
        for c in cells:
            owner[c] = ("sea", len(open_frames))
        open_frames.append((x0 + key[0] * 62 - 1, y0 + key[1] * 62 - 1))   # 62 owned, a tile spare each side
    return owner, (x0, x1, y0, y1), land, open_frames


def canon(box, g):
    """The atlas tile g is across the wraps: its copy inside the box."""
    x0, x1, y0, y1 = box
    return (g[0] - x0) % (x1 - x0 + 1) + x0, (g[1] - y0) % (y1 - y0 + 1) + y0


class Frame:
    """A sea map: its id, directory, frame offset in the atlas and continent (None for an open-sea frame)."""

    def __init__(self, map_id, directory, name, offset, continent, open_index=None):
        self.map_id, self.directory, self.name = map_id, directory, name
        self.offset, self.continent, self.open_index = offset, continent, open_index
        self.plan = {}   # local tile -> 'ocean' (generated), 'sea' (continent's open-sea tile), 'coast', 'overlap'

    def key(self):
        return self.continent if self.continent is not None else ("sea", self.open_index)


def frames_for(atlas, open_frames):
    """Continents' seas (in map id order, LATE ones last), the open seas between the two."""
    early = [m for m in sorted(atlas) if m not in LATE]
    out = [Frame(SEA_BASE + n, "SeamlessSea%s" % DIRS[m].replace(" ", ""), "Sea of %s" % NAMES[m], atlas[m], m)
           for n, m in enumerate(early)]
    for k, off in enumerate(open_frames):
        out.append(Frame(SEA_BASE + len(out), "SeamlessOpenSea%d" % k, "The Great Sea", off, None, k))
    for m in (m for m in LATE if m in atlas):
        out.append(Frame(SEA_BASE + len(out), "SeamlessSea%s" % DIRS[m].replace(" ", ""), "Sea of %s" % NAMES[m],
                         atlas[m], m))
    return out


def plan_frames(atlas, tiles, owner, land, frames, box):
    by_key = {f.key(): f for f in frames}
    near4 = lambda x, y: ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))  # noqa: E731
    near8 = lambda x, y: [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]  # noqa: E731
    for f in frames:
        ox, oy = f.offset
        own = lambda t: 0 <= t[0] < 64 and 0 <= t[1] < 64 and owner.get(canon(box, (t[0] + ox, t[1] + oy))) == f.key()  # noqa
        mland = land[f.continent] if f.continent is not None else set()
        have = set(tiles[f.continent]) if f.continent is not None else set()
        passable = lambda t: own(t) and t not in mland  # noqa: E731
        todo = [(x, y) for x in range(64) for y in range(64)
                if passable((x, y)) and any(not own(n) for n in near4(x, y))]
        found = set(todo)
        while todo:
            for n in near4(*todo.pop()):
                if n not in found and passable(n):
                    found.add(n)
                    todo.append(n)
        f.plan = {t: "sea" if t in have else "ocean" for t in found}
        for t in found:   # continent land touching the sea: copied on the server, owned by the continent
            for n in near8(*t):
                if n in mland and n not in f.plan and own(n):
                    f.plan[n] = "coast"
        for t in found:   # other frames' tiles next to the sea: the handoff strip
            for n in near8(*t):
                if 0 <= n[0] < 64 and 0 <= n[1] < 64 and n not in f.plan and \
                        owner.get(canon(box, (n[0] + ox, n[1] + oy))) not in (None, f.key()):
                    f.plan[n] = "overlap"
    return by_key


def target(frames_by_key, owner, f, t, box):
    """Where a player on f's map in its tile t belongs when another frame owns t: (frame, its local tile), across the
    wraps where that is where the owner's frame has it."""
    g = canon(box, (t[0] + f.offset[0], t[1] + f.offset[1]))
    o = frames_by_key[owner[g]]
    ot = ((g[0] - o.offset[0]) % (box[1] - box[0] + 1), (g[1] - o.offset[1]) % (box[3] - box[2] + 1))
    assert ot[0] < 64 and ot[1] < 64, (f.map_id, t, o.map_id, ot)
    return o, ot


def boundary_rules(atlas, tiles, owner, land, frames, by_key, box):
    """(map, x, y) -> (to_map, mode, dx, dy)."""
    rules = {}

    for f in frames:
        mland = land[f.continent] if f.continent is not None else set()
        near8 = lambda x, y: [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]  # noqa: E731
        for t, kind in f.plan.items():
            if kind == "overlap":
                o, ot = target(by_key, owner, f, t, box)
                # the continent where the target is its coast or its land (land at its frame's edge: F-162's Harandar)
                dest = o.map_id if o.plan.get(ot) in ("sea", "ocean") or o.continent is None else o.continent
                dx, dy = ((t[1] - ot[1]) * TILE, (t[0] - ot[0]) * TILE)
                rules[(f.map_id, t[0], t[1])] = (dest, STREAM, dx, dy)
            elif kind == "coast":
                rules[(f.map_id, t[0], t[1])] = (f.continent, ADOPT, 0.0, 0.0)
            elif kind == "sea" and any(f.plan.get(n) == "coast" or n in mland for n in near8(*t)):
                continue   # neutral band along the coast: whoever is here stays
            elif f.continent is not None:
                rules[(f.continent, t[0], t[1])] = (f.map_id, ADOPT, 0.0, 0.0)
        if f.continent is None:
            continue
        sea = f
        for t in tiles[f.continent]:   # the continent's own tiles out in another frame's water
            if (f.continent, t[0], t[1]) in rules or t in sea.plan or t in land[f.continent]:
                continue
            g = (t[0] + f.offset[0], t[1] + f.offset[1])
            if owner.get(canon(box, g)) in (None, f.continent):
                continue
            o, ot = target(by_key, owner, f, t, box)
            if o.plan.get(ot) not in ("sea", "ocean"):
                continue
            rules[(f.continent, t[0], t[1])] = (o.map_id, STREAM, (t[1] - ot[1]) * TILE, (t[0] - ot[0]) * TILE)
    # every target tile exists on its map: a sea target must be its own water, or the player is handed on at once
    plans = {f.map_id: f.plan for f in frames}
    for (m, x, y), (to, _mode, dx, dy) in rules.items():
        tx, ty = x - round(dy / TILE), y - round(dx / TILE)
        if to in plans:
            assert plans[to].get((tx, ty)) in ("sea", "ocean"), (m, x, y, to, (tx, ty), plans[to].get((tx, ty)))
        else:
            assert (tx, ty) in tiles[to], (m, x, y, to, (tx, ty))
    return rules


def rule_rect(rules, terrain, m, x, y):
    """World (minX, maxX, minY, maxY) of the tile, pulled in by HANDOFF_MARGIN on sides whose neighbour leads
    elsewhere; no margin where map m has no terrain in the tile (Kalibros's rule_rect)."""
    to = rules[(m, x, y)][0]
    min_x, max_x = (32 - y - 1) * TILE, (32 - y) * TILE
    min_y, max_y = (32 - x - 1) * TILE, (32 - x) * TILE
    if (x, y) not in terrain[m]:
        return min_x, max_x, min_y, max_y
    same = lambda nx, ny: rules.get((m, nx, ny), (None,))[0] == to  # noqa: E731
    max_y -= 0 if same(x - 1, y) else HANDOFF_MARGIN
    min_y += 0 if same(x + 1, y) else HANDOFF_MARGIN
    max_x -= 0 if same(x, y - 1) else HANDOFF_MARGIN
    min_x += 0 if same(x, y + 1) else HANDOFF_MARGIN
    return min_x, max_x, min_y, max_y


# --- client files -----------------------------------------------------------------------------------------------

class ClientData:
    """Reads a file the way the client resolves it: patch-*.MPQ folders and archives, ranked alphabetically without
    case or .MPQ (later overrides), a realm-tagged patch only for its realm (PatchFiles.cpp)."""

    def __init__(self, data, realm):
        names = [e for e in os.listdir(data) if re.fullmatch(r"patch-[^.]+(\.[^.]+)?\.mpq", e, re.I)]
        keep = []
        for e in names:
            stem = e[:-4]
            tag = stem.split(".", 1)[1] if "." in stem else None
            if tag is None or tag.lower() == realm.lower():
                keep.append(e)
        self.sources = [os.path.join(data, e) for e in sorted(keep, key=lambda e: e[:-4].lower(), reverse=True)]

    def read(self, name):
        for src in self.sources:
            if os.path.isdir(src):
                p = os.path.join(src, *name.split("\\"))
                if os.path.isfile(p):
                    return open(p, "rb").read()
            elif os.path.getsize(src) > 1024:
                d = extract(src, name)
                if d is not None:
                    return d
        return None


def chunks(b):
    i = 0
    while i + 8 <= len(b):
        yield b[i:i + 4][::-1].decode("latin-1"), i, struct.unpack_from("<I", b, i + 4)[0]
        i += 8 + struct.unpack_from("<I", b, i + 4)[0]


def open_sea_adt(adt):
    """No doodads or WMOs and liquid on all 256 chunks (Kalibros's is_open_sea, heights from the server grids)."""
    sizes, mh2o, mcnk = {}, None, 0
    for tag, o, s in chunks(adt):
        sizes[tag] = s
        mcnk += tag == "MCNK"
        if tag == "MH2O":
            mh2o = o + 8
    if sizes.get("MDDF", 0) or sizes.get("MODF", 0) or mh2o is None or mcnk != 256:
        return False
    return all(struct.unpack_from("<I", adt, mh2o + k * 12 + 4)[0] for k in range(256))


def ocean_adt(adt):
    """Every chunk's first liquid is ocean (type 2): Nazjatar's open water is lake water (1), which would seam."""
    mh2o = next(o for t, o, _s in chunks(adt) if t == "MH2O") + 8
    return all(struct.unpack_from("<H", adt, mh2o + struct.unpack_from("<I", adt, mh2o + k * 12)[0])[0] == 2
               for k in range(256))


def template_tile(cd, m, tiles, land):
    """(map, tile, ADT): the continent's deepest tile that is open ocean on the client (no doodads, ocean on every
    chunk), else the Eastern Kingdoms' (the Maelstrom's are all doodads and funnel)."""
    d = DIRS[m]
    for t in sorted((t for t in tiles[m] if t not in land[m]), key=lambda t: tiles[m][t]):
        adt = cd.read("World\\Maps\\%s\\%s_%d_%d.adt" % (d, d, t[0], t[1]))
        if adt and open_sea_adt(adt) and ocean_adt(adt):
            return m, t, adt
    if m != 0:
        return template_tile(cd, 0, tiles, land)
    raise SystemExit("map %d: no open-sea tile to copy" % m)


def wdt_with(base, present):
    out = bytearray(base)
    mo = next(o for t, o, _s in chunks(base) if t == "MAIN") + 8
    for y in range(64):
        for x in range(64):
            struct.pack_into("<II", out, mo + (y * 64 + x) * 8, 1 if (x, y) in present else 0, 0)
    return bytes(out)


def empty_wdl(wdl):
    out = bytearray(wdl)
    maof = next(o for t, o, _s in chunks(wdl) if t == "MAOF") + 8
    out[maof:maof + 4096 * 4] = bytes(4096 * 4)
    return bytes(out)


def grid(m, x, y):
    return "%03d%02d%02d.map" % (m, y, x)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(data)


HEADER = "-- Generated by tools/models/seamless_seas.py: change the script, not this file.\n\n"
MAP_COLUMNS = ("`id`, `directory`, `instance_type`, `flags`, `pvp`, " + ", ".join(
    "`name_%s`" % l for l in ("enus", "kokr", "frfr", "dede", "zhcn", "zhtw", "eses", "esmx", "ruru", "jajp", "ptpt",
                              "itit", "unused_1", "unused_2", "unused_3", "unused_4")) +
    ", `name_flags`, `area_table_id`, " + ", ".join(
    "`desc_%d_%s`" % (k, l) for k in (0, 1) for l in (
        "enus", "kokr", "frfr", "dede", "zhcn", "zhtw", "eses", "esmx", "ruru", "jajp", "ptpt", "itit", "unused_1",
        "unused_2", "unused_3", "unused_4", "flags")) +
    ", `loading_screen_id`, `minimap_icon_scale`, `corpse_map_id`, `corpse_x`, `corpse_y`, `time_override`, "
    "`expansion`, `raid_offset`, `max_players`")


def map_row(f):
    name = "'%s'" % f.name.replace("'", "''")
    names = ", ".join([name] + ["''"] * 15)
    desc = ", ".join(["''"] * 16)
    return ("(%d, '%s', 0, 0, 0, %s, 16712190, 0, %s, 16712188, %s, 16712188, 0, 1.0, -1, 0, 0, -1, 2, 0, 0)"
            % (f.map_id, f.directory, names, desc, desc))


def build(a, atlas, tiles):
    owner, box, land, open_frames = ownership(atlas, tiles)
    frames = frames_for(atlas, open_frames)
    by_key = plan_frames(atlas, tiles, owner, land, frames, box)
    rules = boundary_rules(atlas, tiles, owner, land, frames, by_key, box)
    cd = ClientData(a.client_data, a.realm)
    out = os.path.join(a.out_dir, "client")
    # hard links, not copies (tens of thousands of 132 KB grids): a sea's tile of its continent links to the
    # continent's grid, so it follows fixes to it; generated ocean links to a frozen copy of its template (seamless-*),
    # so a template tile rewritten later (Siren Isle on Khaz Algar's) can't turn the open sea into land
    server = ["#!/bin/sh", "# seamless_seas.py: the sea maps' grids, linked to the continents' and templates' grids",
              "set -e", "rm -f seamless-*.map %s" % " ".join("%d????.map" % f.map_id for f in frames)]
    frozen = set()
    templates = {}
    for m in sorted(atlas):
        templates[m] = template_tile(cd, m, tiles, land)
        print("map %d: ocean template tile %d,%d of map %d" % (m, *templates[m][1], templates[m][0]))
    for m, (ltype, dry) in FILL.items():
        if m not in atlas:
            continue
        d = DIRS[m]
        filled = dried = 0
        for x, y in sorted(tiles[m]):
            name = "World\\Maps\\%s\\%s_%d_%d.adt" % (d, d, x, y)
            path = os.path.join(out, *name.split("\\"))
            write(path, cd.read(name))
            f, k = fill(path, 0.0, ltype, dry)
            filled, dried = filled + f, dried + k
        print("map %d: %d chunks given liquid %d, %d left dry" % (m, filled, ltype, dried))
    ek_wdt = cd.read("World\\Maps\\Azeroth\\Azeroth.wdt")
    ek_wdl = cd.read("World\\Maps\\Azeroth\\Azeroth.wdl")
    pairs = []
    count = 0
    for f in frames:
        m = f.continent
        src, (tx, ty), _adt = templates[m if m is not None else 0]
        have = set(tiles[m]) if m is not None else set()
        generated = {t for t, kind in f.plan.items() if kind in ("ocean", "overlap") and t not in have}
        base = "World\\Maps\\%s\\%s" % (f.directory, f.directory)
        # the generated ocean tiles aren't shipped: the wowdecomp client loads the template named in .seamless for a
        # tile the WDT lists but the folder lacks, and moves its chunks there (CMap::LoadArea, CMapArea::AsyncCallback)
        tmpl = "template World\\Maps\\%s\\%s_%d_%d.adt\n" % (DIRS[src], DIRS[src], tx, ty)
        count += len(generated)
        if m is not None:
            d = DIRS[m]
            write(os.path.join(out, *(base + ".wdt").split("\\")),
                  wdt_with(cd.read("World\\Maps\\%s\\%s.wdt" % (d, d)), generated))
            # OA's MaelstromShaman ships no WDL; an empty one keeps the sea's far terrain blank
            write(os.path.join(out, *(base + ".wdl").split("\\")),
                  cd.read("World\\Maps\\%s\\%s.wdl" % (d, d)) or empty_wdl(ek_wdl))
            write(os.path.join(out, *(base + ".seamless").split("\\")), ("parent %s\n%s" % (d, tmpl)).encode("ascii"))
            pairs += ["%d:%d" % (m, f.map_id), "%d:%d" % (f.map_id, m)]
        else:
            write(os.path.join(out, *(base + ".wdt").split("\\")), wdt_with(ek_wdt, generated))
            write(os.path.join(out, *(base + ".wdl").split("\\")), empty_wdl(ek_wdl))
            write(os.path.join(out, *(base + ".seamless").split("\\")), tmpl.encode("ascii"))
            pairs.append(str(f.map_id))
        for (x, y), kind in sorted(f.plan.items()):
            if m is not None and (x, y) in have:
                server.append("ln %s %s" % (grid(m, x, y), grid(f.map_id, x, y)))
            else:
                if (src, tx, ty) not in frozen:
                    frozen.add((src, tx, ty))
                    server.append("cp %s seamless-%s" % (grid(src, tx, ty), grid(src, tx, ty)))
                server.append("ln seamless-%s %s" % (grid(src, tx, ty), grid(f.map_id, x, y)))
        print("map %d %-26s %4d tiles (%4d generated)" % (f.map_id, f.directory, len(f.plan), len(generated)))
    write(os.path.join(out, "World", "Maps", "SeamlessOcean.txt"), (" ".join(pairs) + "\n").encode("ascii"))
    write_frames(out, frames, atlas)
    write_minimaps(cd, out, frames, templates)
    write_world_map_transforms(out, frames, atlas)
    # the server's kill floor (grid_flight_floor.py, run inline): the continents' edge tiles have flight-box floors above
    # the sea (Northrend's at 105-207) and grids without them default to -500, above the open sea's floor (-1630); every
    # grid a sea uses gets a floor below its ground (links share the file, so the continent's copy of a tile does too)
    tool = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grid_flight_floor.py"), encoding="utf-8")
    server += ["python3 - %s <<'PY'" % " ".join("%d????.map" % f.map_id for f in frames), tool.read().rstrip("\n"), "PY"]
    open(os.path.join(a.out_dir, "server.sh"), "w", newline="\n").write("\n".join(server) + "\n")

    # SQL
    dbc = os.path.join(a.modpak, "dbc")
    os.makedirs(dbc, exist_ok=True)
    ids = ", ".join(str(f.map_id) for f in frames)
    open(os.path.join(dbc, "[%s]_map.sql" % TAG), "w", newline="\n").write(
        HEADER + "-- The sea maps between the continents (mod-seamless-ocean)\n"
        "DELETE FROM `map` WHERE `id` IN (%s);\nINSERT INTO `map` (%s) VALUES\n%s;\n"
        % (ids, MAP_COLUMNS, ",\n".join(map_row(f) for f in frames)))
    open_ids = [f.map_id for f in frames if f.continent is None]
    light_cols = "`map_id`, `pos_x`, `pos_y`, `pos_z`, `falloff_start`, `falloff_end`, `params_clear`, " \
                 "`params_clear_underwater`, `params_storm`, `params_storm_underwater`, `params_death`, " \
                 "`params_unk_1`, `params_unk_2`, `params_unk_3`"
    open(os.path.join(dbc, "[%s]_light.sql" % TAG), "w", newline="\n").write(
        HEADER + "-- The open-sea maps light like EK's sea (its map-wide light %d); a continent's sea map lights with "
        "the continent's own lights on the client\nDELETE FROM `light` WHERE `id` IN (%s);\n%s" % (
            EK_LIGHT, ", ".join(map(str, open_ids)), "".join(
                "INSERT INTO `light` (`id`, %s) SELECT %d, %d, %s FROM `light` WHERE `id` = %d;\n"
                % (light_cols, i, i, light_cols.split(", ", 1)[1], EK_LIGHT) for i in open_ids)))
    terrain = {f.map_id: set(f.plan) for f in frames}
    terrain.update({m: set(tiles[m]) for m in atlas})
    rows = []
    for (m, x, y), (to, mode, dx, dy) in sorted(rules.items()):
        rect = ", ".join("%.2f" % v for v in rule_rect(rules, terrain, m, x, y))
        rows.append("(%d, %d, %d, %d, %d, %s, %.3f, %.3f, %s, %s, 0)" % (m, x, y, to, mode, rect, dx, dy, -1e9, 1e9))
    rows += stacked_rows()
    sqld = os.path.join(a.modpak, "sql", "db-world", "base")
    os.makedirs(sqld, exist_ok=True)
    open(os.path.join(sqld, "[%s]_seamless_ocean.sql" % TAG), "w", newline="\n").write(
        HEADER + "-- mod-seamless-ocean: the handoff rules (a player on `map` inside the tile's rect goes to `to_map` at "
        "their position + (dx, dy, dz) when between min_z and max_z; mode 1 adopt, 0 stream) and the sea maps (no "
        "deep-water fatigue). Recreated: the height columns came later\n"
        "DROP TABLE IF EXISTS `seamless_ocean_boundary`;\n"
        "CREATE TABLE `seamless_ocean_boundary` (\n"
        "  `map` INT UNSIGNED NOT NULL, `tile_x` TINYINT UNSIGNED NOT NULL, `tile_y` TINYINT UNSIGNED NOT NULL,\n"
        "  `to_map` INT UNSIGNED NOT NULL, `mode` TINYINT UNSIGNED NOT NULL,\n"
        "  `min_x` FLOAT NOT NULL, `max_x` FLOAT NOT NULL, `min_y` FLOAT NOT NULL, `max_y` FLOAT NOT NULL,\n"
        "  `dx` FLOAT NOT NULL, `dy` FLOAT NOT NULL,\n"
        "  `min_z` FLOAT NOT NULL DEFAULT -1e9, `max_z` FLOAT NOT NULL DEFAULT 1e9, `dz` FLOAT NOT NULL DEFAULT 0,\n"
        "  PRIMARY KEY (`map`, `tile_x`, `tile_y`, `min_z`)\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n"
        "DELETE FROM `seamless_ocean_boundary`;\n"
        "INSERT INTO `seamless_ocean_boundary` (`map`, `tile_x`, `tile_y`, `to_map`, `mode`, `min_x`, `max_x`, "
        "`min_y`, `max_y`, `dx`, `dy`, `min_z`, `max_z`, `dz`) VALUES\n%s;\n\n"
        "CREATE TABLE IF NOT EXISTS `seamless_ocean_sea` (`map` INT UNSIGNED NOT NULL, PRIMARY KEY (`map`)) "
        "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\nDELETE FROM `seamless_ocean_sea`;\n"
        "INSERT INTO `seamless_ocean_sea` (`map`) VALUES %s;\n\n"
        "-- each map's 64 x 64 grid at its tile offset in the atlas (the nearest graveyard across the maps)\n"
        "CREATE TABLE IF NOT EXISTS `seamless_ocean_frame` (`map` INT UNSIGNED NOT NULL, `tile_x` INT NOT NULL, "
        "`tile_y` INT NOT NULL, PRIMARY KEY (`map`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n"
        "DELETE FROM `seamless_ocean_frame`;\n"
        "INSERT INTO `seamless_ocean_frame` (`map`, `tile_x`, `tile_y`) VALUES %s;\n"
        % (",\n".join(rows), ", ".join("(%d)" % f.map_id for f in frames),
           ", ".join("(%d, %d, %d)" % (m, o[0], o[1]) for m, o in sorted(atlas.items()))
           + "".join(", (%d, %d, %d)" % (f.map_id, f.offset[0], f.offset[1]) for f in frames)))
    write_swap_sql(a.modpak, [(f.map_id, f.continent) for f in frames if f.continent is not None])
    print("%d generated tiles, %d handoff rules, %d sea maps" % (count, len(rules), len(frames)))


def minimap_image(cd, d, x, y):
    """The minimap image of tile (x, y) of directory D, as the client finds it: a plain name, else md5translate.trs."""
    tile = "%s\\map%d_%02d.blp" % (d, x, y)
    data = cd.read("Textures\\Minimap\\" + tile)
    if data is None:
        trs = (cd.read("Textures\\Minimap\\md5translate.trs") or b"").decode("latin-1").replace("\r", "")
        names = dict(line.split("\t", 1) for line in trs.split("\n") if "\t" in line)
        hashed = {k.lower(): v for k, v in names.items()}.get(tile.lower())
        data = hashed and cd.read("Textures\\Minimap\\" + hashed)
    return data


def write_minimaps(cd, out, frames, templates):
    """Each sea map's Textures\\Minimap\\<Dir>\\ocean.blp: the minimap image of the ocean tile its generated tiles copy.
    The client shows it for any tile with no minimap image of its own (a continent sea's tiles the continent has use
    the continent's images), instead of keeping the texture the slot last held."""
    for f in frames:
        src, (tx, ty), _adt = templates[f.continent if f.continent is not None else 0]
        data = minimap_image(cd, DIRS[src], tx, ty)
        assert data, "no minimap image for %s tile %d,%d" % (DIRS[src], tx, ty)
        write(os.path.join(out, "Textures", "Minimap", f.directory, "ocean.blp"), data)


def nearest_continent(atlas, f):
    """The continent whose frame lies nearest an open-sea frame (by frame offsets, ties to the lower map id)."""
    return min(sorted(atlas), key=lambda m: max(abs(atlas[m][0] - f.offset[0]), abs(atlas[m][1] - f.offset[1])))


def write_frames(out, frames, atlas):
    """World\\Maps\\SeamlessFrames.txt: the wrap, then every map's frame offset in the atlas ("map column row"),
    continents first. The client draws the continents of the frames near the player's on the horizon, shifted into
    its frame (CMapLowDetail::LoadNeighbors), so a continent shows long before its handoff."""
    lines = ["wrap %d %d" % WRAP] + ["%d %d %d" % (m, atlas[m][0], atlas[m][1]) for m in sorted(atlas)]
    lines += ["%d %d %d" % (f.map_id, f.offset[0], f.offset[1]) for f in frames]
    write(os.path.join(out, "World", "Maps", "SeamlessFrames.txt"), ("\n".join(lines) + "\n").encode("ascii"))


def write_world_map_transforms(out, frames, atlas):
    """DBFilesClient\\WorldMapTransforms.dbc1-seamless (a continuation DBC the wowdecomp client layers over the stock
    table): each sea map shows on a continent's world map. A continent's sea shares its grid (no offset); an open sea
    shows on the nearest continent, shifted into that continent's frame as a handoff would shift a player."""
    rows = []
    for f in frames:
        c = f.continent if f.continent is not None else nearest_continent(atlas, f)
        dx, dy = (atlas[c][1] - f.offset[1]) * TILE, (atlas[c][0] - f.offset[0]) * TILE
        rows.append(struct.pack("<2i4fi2fi", f.map_id, f.map_id, -32 * TILE, -32 * TILE, 32 * TILE, 32 * TILE,
                                c, dx, dy, 0))
    write(os.path.join(out, "DBFilesClient", "WorldMapTransforms.dbc1-seamless"),
          b"WDBC" + struct.pack("<4I", len(rows), 10, 40, 1) + b"".join(rows) + b"\0")


def stacked_rows():
    """STACKED's handoffs, both ways, one row per tile the box touches (mode 0: the client loads the other map)."""
    rows = []
    for m, to, (x0, x1, y0, y1), down, up, (dx, dy, dz) in STACKED:
        for a, b, box, zr, d in ((m, to, (x0, x1, y0, y1), down, (dx, dy, dz)),
                                 (to, m, (x0 + dx, x1 + dx, y0 + dy, y1 + dy), up, (-dx, -dy, -dz))):
            for tx in range(int(32 - box[3] / TILE), int(32 - box[2] / TILE) + 1):      # ADT x runs along world y
                for ty in range(int(32 - box[1] / TILE), int(32 - box[0] / TILE) + 1):
                    rows.append("(%d, %d, %d, %d, 0, %.2f, %.2f, %.2f, %.2f, %.3f, %.3f, %.2f, %.2f, %.3f)"
                                % ((a, tx, ty, b) + box + d[:2] + zr + d[2:]))
    return rows


def write_swap_sql(modpak, seas):
    """A continent's map-wide terrain swaps (F-152's terrain_swap_phase: F-153's Cataclysm world, F-161's Turtle World)
    apply on its sea map too: the sea shares the continent's grid, and the server sends a map's swaps after each
    handoff. SEAS: (sea map, continent) pairs. Copied at deploy time, so F-164 must come after those modpaks."""
    sqld = os.path.join(modpak, "sql", "db-world", "base")
    os.makedirs(sqld, exist_ok=True)
    open(os.path.join(sqld, "[%s]_terrain_swap_phase.sql" % TAG), "w", newline="\n").write(
        HEADER + "-- The continents' map-wide terrain swaps (F-152) on their sea maps, so a swap (the Cataclysm world "
        "aura's...) stays on over the sea\n"
        "CREATE TABLE IF NOT EXISTS `terrain_swap_phase` (\n"
        "  `map_id` INT UNSIGNED NOT NULL,\n  `phasemask` INT UNSIGNED NOT NULL,\n"
        "  `terrainswapmap` INT UNSIGNED NOT NULL,\n  `priority` TINYINT UNSIGNED NOT NULL DEFAULT 0,\n"
        "  `comment` VARCHAR(255) NOT NULL DEFAULT '',\n  PRIMARY KEY (`map_id`, `phasemask`, `terrainswapmap`)\n"
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='WHE F-152 map-wide terrain swaps by phase';\n"
        "DELETE FROM `terrain_swap_phase` WHERE `map_id` IN (%s);\n%s" % (
            ", ".join(str(sea) for sea, _ in seas), "".join(
                "INSERT INTO `terrain_swap_phase` (`map_id`, `phasemask`, `terrainswapmap`, `priority`, `comment`) "
                "SELECT %d, `phasemask`, `terrainswapmap`, `priority`, CONCAT('F-164 sea map: ', `comment`) "
                "FROM `terrain_swap_phase` WHERE `map_id` = %d;\n" % (sea, continent) for sea, continent in seas)))


def plan(atlas, tiles):
    owner, box, land, open_frames = ownership(atlas, tiles)
    frames = frames_for(atlas, open_frames)
    by_key = plan_frames(atlas, tiles, owner, land, frames, box)
    rules = boundary_rules(atlas, tiles, owner, land, frames, by_key, box)
    print("atlas box: columns %d..%d, rows %d..%d (%d x %d tiles)" % (
        box[0], box[1], box[2], box[3], box[1] - box[0] + 1, box[3] - box[2] + 1))
    total = 0
    for f in frames:
        have = set(tiles[f.continent]) if f.continent is not None else set()
        gen = sum(1 for t, k in f.plan.items() if k in ("ocean", "overlap") and t not in have)
        total += gen
        kinds = {k: sum(1 for v in f.plan.values() if v == k) for k in ("sea", "ocean", "coast", "overlap")}
        print("map %d %-26s %s, %d generated" % (f.map_id, f.directory, kinds, gen))
    print("generated ocean tiles: %d, handoff rules: %d" % (total, len(rules)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["plan", "build", "frames"])
    ap.add_argument("atlas")
    ap.add_argument("landtiles")
    ap.add_argument("client_data", nargs="?")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("modpak", nargs="?")
    ap.add_argument("--realm", default="256-bit")
    a = ap.parse_args()
    atlas, tiles = load(a.atlas, a.landtiles)
    if a.action == "plan":
        plan(atlas, tiles)
    elif a.action == "frames":   # OUT_DIR is the second optional argument's place: frames ATLAS LANDTILES OUT_DIR
        owner, box, land, open_frames = ownership(atlas, tiles)
        write_frames(a.client_data, frames_for(atlas, open_frames), atlas)
    else:
        assert a.client_data and a.out_dir and a.modpak, "build needs CLIENT_DATA OUT_DIR MODPAK"
        build(a, atlas, tiles)


if __name__ == "__main__":
    main()
