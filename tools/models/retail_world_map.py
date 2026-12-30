#!/usr/bin/env python3
"""Retail's World map (UiMap 947) for the 3.3.5 client: art, continent placement and continent maps (F-149).

  python -I retail_world_map.py COMMON_MODPAK MODPAK WDT_DIR [--build 12.1.5.70961] [--cache DIR]
                                [--stock-dbc DIR] [--modpaks DIR] [--preview PNG]

COMMON_MODPAK: WHE-common/modpaks/F-149_retail-world-map, laid out as a patch (deploy-dbc.sh copies it into the realm
patch, after F-133's patch-MoP.MPQ in load order, so these World tiles and highlights win). MODPAK: the WHE modpak,
whose dbc/[F-149]_worldmapcontinent.sql and dbc/[F-149]_worldmaparea.sql are written. WDT_DIR holds each continent's
WDT under the names in CONTINENTS (Open Azeroth's Azeroth/Kalimdor, stock Northrend, Patch-5's HawaiiMainLand and the
F-146..F-148 tiles' WDTs): which tiles exist bounds the clickable rectangles and the highlights.

- World tiles: retail's 3840 x 2560 World art scaled to the 1002 x 668 the 3.3.5 World map shows, cut into its 12
  256 x 256 tiles (World1..12).
- WorldMapContinent: offset and scale solved from retail's UiMapAssignment regions on UiMap 947 (as mop_map_port.py
  does for MoP Classic), so each continent's map position lands where retail's art draws it. The boundaries are the
  map's tiles inside retail's region: they are the rectangle the World map clicks and highlights, so OA's far-off
  islands (Kalimdor's WDT spans tiles 0..56) don't spill over the neighbouring continents.
- Highlights (<continent>Highlight): drawn from the World art itself, the land pixels whose position falls on one of
  the continent's tiles, at a third of their brightness (the World map adds the highlight over the art). Placed as
  Script_UpdateMapHighlight draws them: the boundaries' rectangle, over the top-left part of the texture its aspect gives.
- New continents (the Broken Isles, Kul Tiras, Zandalar, the Dragon Isles, Khaz Algar's surface): a continent
  WorldMapArea row each (map coordinates from their own UiMap's UiMapAssignment) and retail's continent art as
  <name>1..12.
  WorldMapArea ids (continents' and zones') are retail's UiMap ids, or RETAIL_ID_SHIFT + it where the id is taken
  (stock 3.3.5, Cata/MoP ids in other modpaks, or Khaz Algar's surface and underground sharing UiMap 2274). The
  client orders continents by id: all are above Northrend's 485, so the stock four keep their indices (FrameXML's
  WORLDMAP_OUTLAND_ID is 3); later ones (Pandaria) move, which only Draenor's button cares about (found by name).
- Painted continents (PAINTED: the Maelstrom, map 1469): retail draws them but places no map there, so their own
  UiMap's region is set on the painting by hand, then placed as the others. A continent row and art as the new
  continents'; the highlight is a ring round the painting.
- Cosmic map (UiMap 946): its art as Cosmic1..12, and a highlight for each UiMapLink button the FrameXML has
  (Cosmic-<name>-Highlight, stretched over the button: the art inside the button's ellipse). The buttons' rectangles
  are printed, for F-149's WorldMapFrame.xml.
- Cosmic-only continents (Draenor, as Outland): continent art, a WorldMapArea row and a WorldMapContinent row with
  world map id 0, so the World map neither clicks nor shows them. Khaz Algar's underground (map 2601) is one too:
  retail draws it on the same continent map (UiMap 2274) as the surface (2552), which the World map clicks, so the
  underground gets that art again and its own zones, shown while a player is down there.
- Linked continents (LINKED: Argus, map 1669, from a button on the Broken Isles map as retail): retail's planet art
  (UiMap 905) as <name>1..12, a continent row as the Cosmic-only ones', and highlights for retail's UiMapLink buttons
  into and on it (<parent>-<child>-Highlight, retail's atlas highlights); the buttons' rectangles are printed.
- Zone maps of the new continents (F-145..F-148, F-155, F-156 have retail's zones,
  tools/races/retail_zones_port.py): each zone UiMap under the continent's that retail assigns to the map gets its art (<Zone>1..12; a name stock or another modpak uses gets the continent's
  name added, as ShadowmoonValleyDraenor), retail's highlight file stretched as Script_UpdateMapHighlight draws it, and
  a WorldMapArea row. The continent map finds the zone under the cursor in <Continent>.zmp, 128 x 128 area ids over the
  whole map, made from the area ids of WHE-common's tiles (ZONE_TILES).

--preview writes a PNG of the new World map with each continent's clickable rectangle and highlight, to check."""
import argparse, collections, csv, glob, os, re, struct, sys, time, urllib.error, zlib
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "races"))
from retail_fetch import API, get  # noqa: E402
from maghar_modern_prep import read_dxt, crop_scale, write_blp  # noqa: E402
from mop_bake_prep import read_pal  # noqa: E402
from cata406_dbc_port import Dbc, block  # noqa: E402
from mop_map_port import taken_ids, chunks  # noqa: E402

TAG = "[F-149]"
TILE = 533.3333333
WORLD_UIMAP = 947
# map id: (WorldMapArea folder name, WDT file in WDT_DIR)
CONTINENTS = {0: ("Azeroth", "Azeroth.wdt"), 1: ("Kalimdor", "Kalimdor.wdt"), 571: ("Northrend", "Northrend.wdt"),
              870: ("Pandaria", "HawaiiMainLand.wdt"), 1220: ("BrokenIsles", "troll raid.wdt"),
              1643: ("KulTiras", "kultiras.wdt"), 1642: ("Zandalar", "zandalar.wdt"),
              1469: ("TheMaelstrom", "MaelstromShaman.wdt"), 2444: ("DragonIsles", "DragonIsles.wdt"),
              2552: ("KhazAlgar", "KhazAlgar.wdt"), 2175: ("ExilesReachIsle", "ExilesReach.wdt")}
# the continents this modpak adds: map id -> their own UiMap
NEW = {1220: 619, 1643: 876, 1642: 875, 2444: 1978, 2552: 2274}
# continents retail's World art paints but places nowhere (no UiMapAssignment on UiMap 947): map id -> (their own
# UiMap, the painted centre in pixels of the 1002 x 668 art, the width in pixels their own UiMap's region gets there).
# The Maelstrom (map 1469, The Heart of Azeroth) goes on the whirlpool between the Broken Isles and Zandalar, a
# teleport map of its own (not on Kalimdor), with retail's art of it as its continent map (F-010's zone map,
# MaelstromShaman, stays Open Azeroth's); the highlight is a ring round the whirlpool
# Exile's Reach (map 2175, F-137; 2026-12-12) has no spot on retail's World map: ISLANDS paints it, west of the
# Maelstrom where F-164's atlas puts it (seamless_atlas.MANUAL: offset 37, 31; an atlas tile is 5.12 pixels here), at
# that scale (its UiMap 1409 region, 6.34 tiles wide)
PAINTED = {1469: (726, (463, 319), 80), 2175: (1409, (374.5, 319.6), 32.46)}
# painted maps whose island the World art lacks: their own UiMap's art, cut to the land of their tiles (WHE-common's
# tiles under --island-tiles: chunks whose ground rises above sea level), pasted on the painted spot
ISLANDS = {2175: "ExilesReach"}
# the ring's radius in pixels of the 1002 x 668 art (the painted whirlpool's arms reach ~50 from its centre); the
# continent's highlight rectangle (its WorldMapContinent boundaries) gets a tile more on each side to hold it.
# ISLANDS outline their coast instead
RING = {1469: 50}
# the map's point (tile column, row) that goes on the painted spot: the whirlpool's eye (world 800, 800, the funnel
# adt_fill_ocean.py leaves dry), not the middle of the tiles retail's region touches (half a tile off)
PAINTED_EYE = {1469: (30.5, 30.5), 2175: (36.14, 31.43)}   # Exile's Reach: its UiMap region's middle
# continents reached from the Cosmic map only, as Outland: map id -> (their own UiMap, folder name, WDT)
COSMIC_ONLY = {1116: (572, "Draenor", "draenor.wdt"),
               2601: (2274, "KhazAlgarUnderground", "KhazAlgarUnderground.wdt"),
               2222: (1550, "Shadowlands", "Shadowlands.wdt")}   # F-166: its zone maps are F-166's own
COSMIC_UIMAP = 946
RETAIL_ID_SHIFT = 20000  # a WorldMapArea id is its UiMap id, or this + it where that id is taken
# the Cosmic map's buttons (UiMapLink children): UiMap -> highlight name (Interface\WorldMap\Cosmic\Cosmic-<name>-Highlight)
COSMIC_LINKS = {947: "Azeroth", 101: "Outland", 572: "Draenor", 1550: "Shadowlands"}
# continents reached by a button on another continent's map, as retail's Argus on the Broken Isles: map id -> (their
# own UiMap, folder name). Retail's Argus map is a picture of the planet, not to scale (no UiMapAssignment), so it gets
# no .zmp: its zones are buttons on UiMapLink's rectangles, as the Cosmic map's continents (F-149's interface patch),
# and its continent row's world region lies off the map (the player arrow stays hidden there)
LINKED = {1669: (905, "Argus")}
GLOW_PEAK = 160   # link_highlights(): the brightest channel of a button's glow
LINKED_REGION = (-17066.0, -17066.0, -17065.0, -17065.0)   # (xmin, ymin, xmax, ymax): a corner no tile reaches
# Open Azeroth's own World art draws its Eastern Kingdoms and Kalimdor, at F-010's WorldMapContinent placement:
# map -> ((offset x, offset y, scale), area of the retail art to paste them over, rectangles of it to leave alone (the
# Dragon Isles, Khaz Algar), OA's label (in OA's art), retail's label to cover), rectangles in pixels of the 1002 x 668 art
OA_PASTE = {0: ((21.06681, -1.32375, 0.524978), (765, 175, 992, 505), [(670, 40, 865, 218)],
                (700, 185, 962, 252), (782, 402, 972, 462)),
            1: ((-20.0, 2.0, 0.524978), (40, 185, 310, 560), [(225, 495, 345, 620)],
                (85, 318, 312, 348), (100, 333, 272, 362))}
OA_CLEAN = (20.0, 20.0, 975.0, 645.0)   # OA's World art inside its burnt edge
OA_CORNER = [(945, 495, 1002, 668), (835, 600, 1002, 668)]   # its bottom-right corner piece
TABLES = ("UiMapAssignment", "UiMapXMapArt", "UiMapArt", "UiMapArtStyleLayer", "UiMapArtTile", "UiMapLink", "UiMap")
# where WHE-common ships the tiles of the continents this modpak adds zone maps to (F-145..F-148's real zones): their
# MCNK area ids make the continent's .zmp, the grid the continent map clicks zones by
ZONE_TILES = {1116: "patch-Draenor.MPQ/World/Maps/Draenor", 1220: "patch-BrokenIsles.MPQ/World/Maps/Troll Raid",
              1643: "patch-KulTiras.MPQ/World/Maps/KulTiras", 1642: "patch-Zandalar.MPQ/World/Maps/Zandalar",
              2444: "patch-DragonIsles.MPQ/World/Maps/DragonIsles", 2552: "patch-KhazAlgar.MPQ/World/Maps/KhazAlgar",
              2601: "patch-KhazAlgar.MPQ/World/Maps/KhazAlgarUnderground",
              2222: "patch-Shadowlands.MPQ/World/Maps/Shadowlands"}
UIMAP_ZONE = "3"
HEADER = "-- Generated by tools/models/retail_world_map.py: change the script, not this file.\n\n"


def fetch(url):
    """get() paced for wago.tools, which answers fast requests with 429."""
    for attempt in range(6):
        time.sleep(0.3)
        try:
            return get(url)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(30 * (attempt + 1))


def table(cache, name, build):
    path = os.path.join(cache, f"{name}.csv")
    if not os.path.exists(path):
        data = get(f"https://wago.tools/db2/{name}/csv?build={build}")
        with open(path, "wb") as fh:
            fh.write(data)
    return list(csv.DictReader(open(path, encoding="utf-8")))


def decode(path):
    """(w, h, rgba) of any BLP2 the retail map art uses."""
    b = open(path, "rb").read()
    if b[8] == 3:                                      # raw BGRA
        w, h = struct.unpack_from("<II", b, 12)
        off = struct.unpack_from("<I", b, 20)[0]
        px = bytearray(b[off:off + w * h * 4])
        px[0::4], px[2::4] = px[2::4], px[0::4]
        return w, h, px
    if b[8] == 2 and b[10] == 0 and b[9]:              # DXT1 with 1-bit alpha (read_dxt would make it opaque)
        w, h = struct.unpack_from("<II", b, 12)
        return w, h, dxt1_alpha(b[struct.unpack_from("<I", b, 20)[0]:], w, h)
    return read_dxt(path) or read_pal(path)


def dxt1_alpha(data, w, h):
    """RGBA of a DXT1 image whose 3-colour blocks (c0 <= c1) mark index 3 transparent: retail's overlay pieces store
    their empty parts so, which decoded as opaque DXT1 came out as black rectangles over the map."""
    px = bytearray(w * h * 4)
    expand = lambda c: ((c >> 11) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31)
    k = 0
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            c0, c1, bits = struct.unpack_from("<HHI", data, k)
            k += 8
            a, b = expand(c0), expand(c1)
            if c0 > c1:
                pal = [a + (255,), b + (255,), tuple((2 * x + y) // 3 for x, y in zip(a, b)) + (255,),
                       tuple((x + 2 * y) // 3 for x, y in zip(a, b)) + (255,)]
            else:
                pal = [a + (255,), b + (255,), tuple((x + y) // 2 for x, y in zip(a, b)) + (255,), (0, 0, 0, 0)]
            for n in range(16):
                x, y = bx + n % 4, by + n // 4
                if x < w and y < h:
                    o = (y * w + x) * 4
                    px[o:o + 4] = bytes(pal[(bits >> (2 * n)) & 3])
    return px


def art_image(rows, ui_map, cache, build):
    """Retail's art of a UiMap stitched into one RGBA image: (w, h, rgba)."""
    art = next(int(r["UiMapArtID"]) for r in rows["UiMapXMapArt"]
               if int(r["UiMapID"]) == ui_map and r["PhaseID"] == "0")
    style = next(int(r["UiMapArtStyleID"]) for r in rows["UiMapArt"] if int(r["ID"]) == art)
    layer = next(r for r in rows["UiMapArtStyleLayer"] if int(r["UiMapArtStyleID"]) == style and r["LayerIndex"] == "0")
    W, H, tw, th = (int(layer[k]) for k in ("LayerWidth", "LayerHeight", "TileWidth", "TileHeight"))
    out = bytearray(W * H * 4)
    tiles = [r for r in rows["UiMapArtTile"] if int(r["UiMapArtID"]) == art and r["LayerIndex"] == "0"]
    os.makedirs(os.path.join(cache, "tiles"), exist_ok=True)
    for r in tiles:
        fdid = int(r["FileDataID"])
        path = os.path.join(cache, "tiles", f"{fdid}.blp")
        if not os.path.exists(path):
            data = fetch(f"{API}/casc/{fdid}?download&version={build}")
            if not data or data[:4] != b"BLP2":
                raise SystemExit(f"UiMap {ui_map}: tile {fdid} isn't a BLP at {build}")
            open(path, "wb").write(data)
        w, h, px = decode(path)
        x0, y0 = int(r["ColIndex"]) * tw, int(r["RowIndex"]) * th
        for y in range(min(h, H - y0)):
            n = min(w, W - x0) * 4
            out[((y0 + y) * W + x0) * 4:((y0 + y) * W + x0) * 4 + n] = px[y * w * 4:y * w * 4 + n]
    print(f"UiMap {ui_map}: art {art}, {len(tiles)} tiles, {W} x {H}")
    return W, H, out


def scaled_1002(img):
    """The image at 1002 x 668 inside the 1024 x 768 the 3.3.5 map's 12 tiles cover."""
    W, H, px = img
    if (W, H) == (1002, 668):
        small = px
    else:
        small = crop_scale(px, W, 0, 0, W, H, 1002, 668)
    out = bytearray(1024 * 768 * 4)
    for y in range(668):
        out[y * 4096:y * 4096 + 1002 * 4] = small[y * 1002 * 4:(y + 1) * 1002 * 4]
    return out


def _write_tile(job):
    path, px = job
    write_blp(path, 256, 256, bytearray(px))


def write_tiles(canvas, folder, name, pool):
    os.makedirs(folder, exist_ok=True)
    jobs = []
    for i in range(12):
        tx, ty = i % 4 * 256, i // 4 * 256
        px = b"".join(bytes(canvas[((ty + y) * 1024 + tx) * 4:((ty + y) * 1024 + tx + 256) * 4]) for y in range(256))
        jobs.append((os.path.join(folder, f"{name}{i + 1}.blp"), px))
    pool.map(_write_tile, jobs)


def wdt_tiles(path):
    b = open(path, "rb").read()
    i = b.find(b"NIAM")
    return {(x, y) for y in range(64) for x in range(64) if struct.unpack_from("<I", b, i + 8 + (y * 64 + x) * 8)[0] & 1}


def placement(rows, maps):
    """{map: (offset x, offset y, scale, tile region (x0, x1, y0, y1))} from retail's regions on the World map: 3.3.5
    puts world position p at (31.3125 + offset - p * scale / 533.33) / 62.625 of the map's width (20.875 and 41.75
    for the height)."""
    out = {}
    for r in rows["UiMapAssignment"] + painted_regions(rows):
        m = int(r["MapID"])
        if int(r["UiMapID"]) != WORLD_UIMAP or m not in maps or m in out:
            continue
        f = {k: float(v) for k, v in r.items() if k.startswith(("UiM", "Region"))}
        xmin, ymin, xmax, ymax = f["Region_0"], f["Region_1"], f["Region_3"], f["Region_4"]
        kx = (f["UiMax_0"] - f["UiMin_0"]) / (ymax - ymin)
        ky = (f["UiMax_1"] - f["UiMin_1"]) / (xmax - xmin)
        tile = lambda v: round((32 * TILE - v) / TILE)
        out[m] = (round((f["UiMin_0"] + ymax * kx) * 62.625 - 31.3125, 5),
                  round((f["UiMin_1"] + xmax * ky) * 41.75 - 20.875, 5), round(kx * TILE * 62.625, 4),
                  (tile(ymax), tile(ymin) - 1, tile(xmax), tile(xmin) - 1))
    return out


def own_region(rows, ui, m):
    """(xmin, ymin, xmax, ymax): map m's world region on its own UiMap ui (the one spanning the whole map art). When
    the art holds several maps (Khaz Algar: 2552 and 2601), each covers part of it: its region is then extended
    to the art's edges (art x runs along world y from ymax, art y along world x from xmax)."""
    mine = [r for r in rows["UiMapAssignment"] if int(r["UiMapID"]) == ui and int(r["MapID"]) == m]
    own = next((r for r in mine if float(r["UiMin_0"]) == 0 and float(r["UiMax_0"]) == 1), None)
    if own:
        return own, tuple(float(own[k]) for k in ("Region_0", "Region_1", "Region_3", "Region_4"))
    own = max(mine, key=lambda r: float(r["UiMax_0"]) - float(r["UiMin_0"]))
    f = {k: float(v) for k, v in own.items() if k.startswith(("UiM", "Region"))}
    sy = (f["Region_4"] - f["Region_1"]) / (f["UiMax_0"] - f["UiMin_0"])   # world y per art width
    sx = (f["Region_3"] - f["Region_0"]) / (f["UiMax_1"] - f["UiMin_1"])   # world x per art height
    ymax, xmax = f["Region_4"] + f["UiMin_0"] * sy, f["Region_3"] + f["UiMin_1"] * sx
    return own, (xmax - sx, ymax - sy, xmax, ymax)


def painted_regions(rows):
    """UiMapAssignment-like rows on the World map for PAINTED: the map's own region at the given width (the height
    keeps its aspect, so both axes get the same pixels per yard), placed so the middle of the tiles it touches (the
    clickable rectangle) lands on the painted spot."""
    out = []
    for m, (ui, (cx, cy), width) in PAINTED.items():
        own, (xmin, ymin, xmax, ymax) = own_region(rows, ui, m)
        w, h = width / 1002, width * (xmax - xmin) / (ymax - ymin) / 668
        kx, ky = w / (ymax - ymin), h / (xmax - xmin)
        tile = lambda v: round((32 * TILE - v) / TILE)   # as placement()
        mid_y = (32 - (tile(ymax) + tile(ymin)) / 2) * TILE   # world y, x of the tile range's middle
        mid_x = (32 - (tile(xmax) + tile(xmin)) / 2) * TILE
        if m in PAINTED_EYE:
            mid_y, mid_x = ((32 - v) * TILE for v in PAINTED_EYE[m])
        u0, v0 = cx / 1002 - (ymax - mid_y) * kx, cy / 668 - (xmax - mid_x) * ky
        out.append({**own, "UiMapID": str(WORLD_UIMAP), "UiMin_0": u0, "UiMax_0": u0 + w,
                    "UiMin_1": v0, "UiMax_1": v0 + h})
    return out


def ring(m):
    """1002 x 668 mask of a disk on the painted spot, RING[m] pixels round: highlight() outlines it, a ring round the
    whirlpool."""
    (cx, cy), r = PAINTED[m][1], RING[m]
    return bytes((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 < r * r for y in range(668) for x in range(1002))


def world_to_pixel(ox, oy, sc, tx, ty):
    """World map pixel (of 1002 x 668) of tile corner (tx, ty), 16 pixels per unit as the client lays it out."""
    return (tx * sc + 31.3125 - sc * 32 + ox) * 16, (ty * sc + 20.875 - sc * 32 + oy) * 16


def owners(canvas, conts):
    """Which continent owns each piece of land in the World art: a 1002 x 668 bytearray of indices into conts
    (a list of (tiles, ox, oy, sc)) plus 1, 0 for sea. Each island (with whatever lies within 2 pixels of it) goes to
    the continent whose tiles most of it falls on: the tiles' footprints overlap where continents sit close."""
    W, H = 1002, 668
    gold = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            k = (y * 1024 + x) * 4
            gold[y * W + x] = is_gold(canvas[k], canvas[k + 1], canvas[k + 2])
    grown = box_max(gold, W, H, 2)
    out, seen = bytearray(W * H), bytearray(W * H)
    for s in range(W * H):
        if not grown[s] or seen[s]:
            continue
        comp, stack, seen[s] = [], [s], 1
        while stack:
            q = stack.pop()
            comp.append(q)
            x = q % W
            for n in ((q - 1) if x else -1, (q + 1) if x < W - 1 else -1, q - W, q + W):
                if 0 <= n < W * H and grown[n] and not seen[n]:
                    seen[n] = 1
                    stack.append(n)
        votes = [0] * len(conts)
        for q in comp:
            if gold[q]:
                x, y = q % W, q // W
                for i, (tiles, ox, oy, sc) in enumerate(conts):
                    t = (int(((x + 0.5) / 16 - 31.3125 + 32 * sc - ox) / sc),
                         int(((y + 0.5) / 16 - 20.875 + 32 * sc - oy) / sc))
                    votes[i] += t in tiles
        if max(votes):
            owner = votes.index(max(votes)) + 1
            for q in comp:
                if gold[q]:
                    out[q] = owner
    return out


def tex_layout(bounds, size=512):
    """Where Script_UpdateMapHighlight draws a highlight: the boundaries' tiles over the top-left part of the
    texture their aspect gives. (L, T, tiles wide, tiles high, texels wide, texels high)."""
    L, R, T, B = bounds
    tw, th = R - L + 1, B - T + 1
    tcx, tcy = (tw / th, 1.0) if th >= tw else (1.0, th / tw)
    return L, T, tw, th, tcx * size, tcy * size


def highlight(owned, bounds, ox, oy, sc, size=512):
    """RGBA size x size, where Script_UpdateMapHighlight draws the texture: a gold line along the coast of the
    continent's land (owned: 1002 x 668, nonzero where it is), as the stock highlights draw (the World map adds it
    over the art)."""
    L, T, tw, th, w, h = tex_layout(bounds, size)
    rx0, ry0 = world_to_pixel(ox, oy, sc, L, T)
    rw, rh = sc * tw * 16, sc * th * 16
    land = bytearray(size * size)
    for j in range(int(h)):
        py = ry0 + (j + 0.5) / h * rh
        if not 0 <= py < 668:
            continue
        for i in range(int(w)):
            px = rx0 + (i + 0.5) / w * rw
            if 0 <= px < 1002:
                land[j * size + i] = owned[int(py) * 1002 + int(px)]
    # flip small specks: the label text inside the land, and the sea's flecks of gold, so only the coast is outlined
    for value, smallest in ((0, 400), (1, 40)):
        seen = bytearray(size * size)
        for s in range(size * size):
            if land[s] != value or seen[s]:
                continue
            comp, stack, seen[s] = [], [s], 1
            while stack:
                q = stack.pop()
                comp.append(q)
                x = q % size
                for n in ((q - 1) if x else -1, (q + 1) if x < size - 1 else -1, q - size, q + size):
                    if 0 <= n < size * size and land[n] == value and not seen[n]:
                        seen[n] = 1
                        stack.append(n)
            if len(comp) < smallest:
                for q in comp:
                    land[q] = 1 - value
    edge = bytearray(size * size)
    for s in range(size * size):
        x, y = s % size, s // size
        if land[s] and any(not (0 <= x + dx < size and 0 <= y + dy < size) or not land[(y + dy) * size + x + dx]
                           for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            edge[s] = 1
    glow = box_blur(list(box_max(edge, size, size, 1)), size, size, 1)
    out = bytearray(size * size * 4)
    for s, v in enumerate(glow):
        if v > 0:
            out[s * 4:s * 4 + 4] = bytes((round(170 * v), round(130 * v), round(60 * v), 255))
    return out


def cosmic_highlight(canvas, x0, y0, x1, y1, size=512):
    """RGBA size x size stretched over a Cosmic button (x0, y0)-(x1, y1): the art inside the circle centred in the
    button, as wide as its short side (the globe; the rectangle also takes in the banner's ends), at a third of its
    brightness and fading out over its outer tenth (the button's highlight is added)."""
    out = bytearray(size * size * 4)
    r = min(x1 - x0, y1 - y0) / 2 * 0.96
    for j in range(size):
        v = (j + 0.5) / size
        for i in range(size):
            u = (i + 0.5) / size
            d = (((u - 0.5) * (x1 - x0)) ** 2 + ((v - 0.5) * (y1 - y0)) ** 2) ** 0.5 / r
            if d >= 1:
                continue
            fade = min(1.0, (1 - d) * 10)
            k = (int(y0 + v * (y1 - y0)) * 1024 + int(x0 + u * (x1 - x0))) * 4
            o = (j * size + i) * 4
            out[o:o + 4] = bytes((int(canvas[k] / 3 * fade), int(canvas[k + 1] / 3 * fade),
                                  int(canvas[k + 2] / 3 * fade), 255))
    return out


def link_highlights(rows, a, wm):
    """Highlights of the LINKED continents' buttons: the Argus button on the Broken Isles map and the zone buttons on
    the Argus map, retail's atlas highlight of each (UiMapArt.HighlightAtlasID, brightened) stretched over the button as
    <parent>-<child>-Highlight in the parent's folder. Prints the buttons' rectangles for F-149's WorldMapFrame.xml."""
    folders = {ui: name for m, (ui, name) in LINKED.items()}
    folders.update({ui: CONTINENTS[m][0] for m, ui in NEW.items()})
    linked = {ui for ui, _ in LINKED.values()}
    parents = linked | {int(r["ParentUiMapID"]) for r in rows["UiMap"] if int(r["ID"]) in linked}
    art_of = {int(r["UiMapID"]): int(r["UiMapArtID"]) for r in rows["UiMapXMapArt"] if r["PhaseID"] == "0"}
    atlas_of = {int(r["ID"]): int(r["HighlightAtlasID"]) for r in rows["UiMapArt"]}
    member = {int(r["ID"]): r for r in table(a.cache, "UiTextureAtlasMember", a.build)}
    atlas = {int(r["ID"]): r for r in table(a.cache, "UiTextureAtlas", a.build)}
    names = {int(r["ID"]): "".join(ch for ch in r["Name_lang"] if ch.isalnum()) for r in rows["UiMap"]}
    jobs = []
    for r in sorted(rows["UiMapLink"], key=lambda r: (int(r["ParentUiMapID"]), int(r["OrderIndex"]))):
        parent, child = int(r["ParentUiMapID"]), int(r["ChildUiMapID"])
        if parent not in parents:
            continue
        x0, y0 = float(r["UiMin_0"]) * 1002, float(r["UiMin_1"]) * 668
        x1, y1 = float(r["UiMax_0"]) * 1002, float(r["UiMax_1"]) * 668
        folder, name = folders[parent], names[child]
        print(f"{folder} button {name}: TOPLEFT x={round(x0)} y={-round(y0)}, size {round(x1 - x0)} x {round(y1 - y0)}")
        mem = member[atlas_of[art_of[child]]]
        fdid = int(atlas[int(mem["UiTextureAtlasID"])]["FileDataID"])
        path = os.path.join(a.cache, "tiles", f"{fdid}.blp")
        if not os.path.exists(path):
            open(path, "wb").write(fetch(f"{API}/casc/{fdid}?download&version={a.build}"))
        w, h, px = decode(path)
        L, R, T, B = (int(mem[k]) for k in ("CommittedLeft", "CommittedRight", "CommittedTop", "CommittedBottom"))
        # retail's atlas highlights are a dim glow (no alpha) added over the map: brightened so their brightest channel
        # is GLOW_PEAK, or the 3.3.5 map's ADD highlight barely shows them
        crop = [(T + int((j + 0.5) / 512 * (B - T))) * w + L + int((i + 0.5) / 512 * (R - L))
                for j in range(512) for i in range(512)]
        gain = GLOW_PEAK / max(1, max(max(px[k * 4:k * 4 + 3]) for k in crop))
        tex = bytearray(512 * 512 * 4)
        for n, k in enumerate(crop):
            tex[n * 4:n * 4 + 4] = bytes([min(255, int(v * gain)) for v in px[k * 4:k * 4 + 3]] + [255])
        jobs.append((os.path.join(wm, folder, f"{folder}-{name}-Highlight.blp"), bytes(tex)))
    return jobs


def is_land(r, g, b):
    """The World art's land is gold to green parchment, its sea grey-blue."""
    return r > b + 40 and g > b + 20


def is_gold(r, g, b):
    """Stricter than is_land: the land's gold and orange, not the beige shelf around it."""
    return r > 150 and g > 90 and r > b + 110


def box_max(m, w, h, r):
    """Square dilation of a 0/1 bytearray (w x h) by r."""
    t = bytearray(w * h)
    for y in range(h):
        row = m[y * w:(y + 1) * w]
        for x in range(w):
            if row[max(0, x - r):x + r + 1].count(1):
                t[y * w + x] = 1
    out = bytearray(w * h)
    for x in range(w):
        col = t[x::w]
        for y in range(h):
            if col[max(0, y - r):y + r + 1].count(1):
                out[y * w + x] = 1
    return out


def box_blur(v, w, h, r):
    """Box blur of a list of floats (w x h), clamped at the edges."""
    t = [0.0] * (w * h)
    for y in range(h):
        row = v[y * w:(y + 1) * w]
        for x in range(w):
            s = row[max(0, x - r):x + r + 1]
            t[y * w + x] = sum(s) / len(s)
    out = [0.0] * (w * h)
    for x in range(w):
        col = t[x::w]
        for y in range(h):
            s = col[max(0, y - r):y + r + 1]
            out[y * w + x] = sum(s) / len(s)
    return out


def land_chunks(tiles_dir, name):
    """{(chunk column, chunk row) over the map's 1024 x 1024 chunk grid} whose ground rises above sea level."""
    out = set()
    for f in os.listdir(tiles_dir):
        mt = re.fullmatch(r"%s_(\d+)_(\d+)\.adt" % re.escape(name), f, re.I)
        if not mt:
            continue
        tx, ty = int(mt.group(1)), int(mt.group(2))
        d = open(os.path.join(tiles_dir, f), "rb").read()
        i = 0
        while i + 8 <= len(d):
            tag, size = d[i:i + 4], struct.unpack_from("<I", d, i + 4)[0]
            if tag == b"KNCM":
                h = i + 8
                ix, iy = struct.unpack_from("<II", d, h + 4)
                base = struct.unpack_from("<f", d, h + 0x70)[0]
                heights = struct.unpack_from("<145f", d, h + struct.unpack_from("<I", d, h + 0x14)[0])
                if base + max(heights) > 0.5:
                    out.add((tx * 16 + ix, ty * 16 + iy))
            i += 8 + size
    return out


def paint_island(canvas, rows, m, tiles_dir, name, cache, build):
    """ISLANDS: the map's own UiMap art at its PAINTED size, its land pixels (by the tiles) blended on the World art.
    Returns the 1002 x 668 mask of the pixels mostly land, for its highlight."""
    ui, (cx, cy), width = PAINTED[m]
    own, (xmin, ymin, xmax, ymax) = own_region(rows, ui, m)
    W, H, px = art_image(rows, ui, cache, build)
    w, h = round(width * 2), round(width * 2 * H / W)          # twice the size, averaged down: soft coasts
    small = crop_scale(px, W, 0, 0, W, H, w, h)
    land = land_chunks(tiles_dir, name)
    chunk = TILE / 16
    x0, y0 = cx - w / 4, cy - h / 4
    acc = {}
    for v in range(h):
        for u in range(w):
            wy = ymax - (u + 0.5) / w * (ymax - ymin)
            wx = xmax - (v + 0.5) / h * (xmax - xmin)
            on = (int((32 * TILE - wy) // chunk), int((32 * TILE - wx) // chunk)) in land
            k = (v * w + u) * 4
            px_ = (int(x0 + u / 2), int(y0 + v / 2))
            a_ = acc.setdefault(px_, [0, 0, 0, 0, 0])
            a_[4] += 1
            if on:
                for c in range(3):
                    a_[c] += small[k + c]
                a_[3] += 1
    n, mask = 0, bytearray(1002 * 668)
    for (x, y), (r, g, b, k, total) in acc.items():
        if k and 0 <= x < 1002 and 0 <= y < 668:
            o, f = (y * 1024 + x) * 4, k / total
            for c, v in enumerate((r / k, g / k, b / k)):
                canvas[o + c] = round(canvas[o + c] * (1 - f) + v * f)
            mask[y * 1002 + x] = f >= 0.5
            n += 1
    print(f"map {m}: painted {n} pixels of its island at {cx}, {cy}")
    return bytes(mask)


def paste_oa(canvas, oa, src, dst, area, holes, oa_label, label, land=None, oa_land=None):
    """Replaces a continent of the World art (canvas, at placement dst) with Open Azeroth's drawing of it (oa, at
    placement src): the land of either, the shelf around it, OA's label (oa_label, in OA's art) and retail's (label),
    within area minus holes (x0, y0, x1, y1 rectangles in pixels of the 1002 x 668 art), blended in over a few
    pixels. OA's label comes along, at the placement's scale: its letters are the colour of its coasts and sea lines,
    so painting them out smears the land. land / oa_land: the land tests of either art (is_land by default)."""
    land, oa_land = land or is_land, oa_land or is_land
    (sox, soy, ssc), (dox, doy, dsc) = src, dst
    k = ssc / dsc
    to_oa = lambda x, y: ((((x + 0.5) / 16 - 31.3125 + 32 * dsc - dox) * k + 31.3125 - 32 * ssc + sox) * 16 - 0.5,
                          (((y + 0.5) / 16 - 20.875 + 32 * dsc - doy) * k + 20.875 - 32 * ssc + soy) * 16 - 0.5)
    inside = lambda x, y, rects: any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in rects)
    W, H = 1002, 668
    seed = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            if not inside(x, y, [area]) or inside(x, y, holes):
                continue
            ox, oy = to_oa(x, y)
            o = (min(667, max(0, round(oy))) * 1024 + min(1001, max(0, round(ox)))) * 4
            c = (y * 1024 + x) * 4
            if land(*canvas[c:c + 3]) or oa_land(*oa[o:o + 3]) or inside(x, y, [label]) \
                    or inside(ox, oy, [oa_label]):
                seed[y * W + x] = 1
    mask = box_max(seed, W, H, 10)
    for y in range(H):
        for x in range(W):
            ox, oy = to_oa(x, y)
            clean = OA_CLEAN[0] <= ox <= OA_CLEAN[2] and OA_CLEAN[1] <= oy <= OA_CLEAN[3] \
                and not inside(ox, oy, OA_CORNER)
            # retail's label is covered even past OA's parchment, where the sampling below repeats its edge
            if not (clean or inside(x, y, [label])) or not inside(x, y, [area]) or inside(x, y, holes):
                mask[y * W + x] = 0
    alpha = box_blur(box_blur(list(mask), W, H, 4), W, H, 4)
    for y in range(H):
        for x in range(W):
            a = alpha[y * W + x]
            if a <= 0:
                continue
            ox, oy = to_oa(x, y)
            # stay on OA's parchment, repeating its edge sideways (like the art's horizontal sea lines) where the
            # blend's soft edge or retail's label reaches past it
            ox, oy = min(OA_CLEAN[2], max(OA_CLEAN[0], ox)), min(OA_CLEAN[3], max(OA_CLEAN[1], oy))
            for x0, y0, x1, y1 in OA_CORNER:
                if x0 <= ox < x1 and y0 <= oy < y1:
                    ox = x0 - 1
            ix, iy = int(ox), int(oy)
            fx, fy = ox - ix, oy - iy
            c = (y * 1024 + x) * 4
            for i in range(3):
                p = lambda xx, yy: oa[(yy * 1024 + xx) * 4 + i]
                v = (p(ix, iy) * (1 - fx) + p(ix + 1, iy) * fx) * (1 - fy) + (p(ix, iy + 1) * (1 - fx) + p(ix + 1, iy + 1) * fx) * fy
                canvas[c + i] = round(canvas[c + i] * (1 - a) + v * a)


def png(path, w, h, rgba):
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("common_modpak")
    p.add_argument("modpak")
    p.add_argument("wdt_dir")
    p.add_argument("--build", default="12.1.5.70961")
    p.add_argument("--cache", default="D:/wow-scratch/retail-worldmap")
    p.add_argument("--stock-dbc", default=os.path.join(here, "..", "..", "..", "References", "original-client-dbc"))
    p.add_argument("--modpaks", default=os.path.join(here, "..", "..", "modpaks"))
    p.add_argument("--oa-world", default="D:/wow-scratch/retail-worldmap/oa",
                   help="Open Azeroth's World1..12.blp (Interface/WorldMap/World in patch-OA-maps.MPQ)")
    p.add_argument("--island-tiles", default="D:/GitHub/WHE-common/patch-ER.MPQ/World/Maps",
                   help="the folder holding ISLANDS' tile folders")
    p.add_argument("--preview")
    a = p.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    rows = {t: table(a.cache, t, a.build) for t in TABLES}
    wm = os.path.join(a.common_modpak, "Interface", "WorldMap")
    place = placement(rows, CONTINENTS)
    missing = set(CONTINENTS) - set(place)
    if missing:
        raise SystemExit(f"no region on UiMap {WORLD_UIMAP} for maps {sorted(missing)}")

    with Pool() as pool:
        canvas = scaled_1002(art_image(rows, WORLD_UIMAP, a.cache, a.build))
        oa = bytearray(1024 * 768 * 4)
        for i in range(12):
            w, h, px = decode(os.path.join(a.oa_world, f"World{i + 1}.blp"))
            for y in range(256):
                k = ((i // 4 * 256 + y) * 1024 + i % 4 * 256) * 4
                oa[k:k + 1024] = px[y * 1024:(y + 1) * 1024]
        for m, (src, area, holes, oa_label, label) in OA_PASTE.items():
            paste_oa(canvas, oa, src, place[m][:3], area, holes, oa_label, label)
        island = {m: paint_island(canvas, rows, m, os.path.join(a.island_tiles, directory), directory, a.cache, a.build)
                  for m, directory in ISLANDS.items()}
        write_tiles(canvas, os.path.join(wm, "World"), "World", pool)
        for m, ui in list(NEW.items()) + [(m, p[0]) for m, p in PAINTED.items()]:
            name = CONTINENTS[m][0]
            write_tiles(scaled_1002(art_image(rows, ui, a.cache, a.build)), os.path.join(wm, name), name, pool)

        bounds, lights, tiles = {}, [], {}
        for m, (name, wdt) in CONTINENTS.items():
            ox, oy, sc, (x0, x1, y0, y1) = place[m]
            tiles[m] = {(x, y) for x, y in wdt_tiles(os.path.join(a.wdt_dir, wdt)) if x0 <= x <= x1 and y0 <= y <= y1}
            if not tiles[m]:
                raise SystemExit(f"map {m}: no tiles of {wdt} in retail's region {x0}..{x1} x {y0}..{y1}")
            xs, ys = [x for x, _ in tiles[m]], [y for _, y in tiles[m]]
            bounds[m] = (min(xs), max(xs), min(ys), max(ys))
            if m in PAINTED:   # room for the ring (its tiles' rectangle is only as large as the painting)
                bounds[m] = (bounds[m][0] - 1, bounds[m][1] + 1, bounds[m][2] - 1, bounds[m][3] + 1)
            print(f"map {m} ({name}): offset {ox}, {oy}, scale {sc}, tiles x {bounds[m][0]}..{bounds[m][1]}, "
                  f"y {bounds[m][2]}..{bounds[m][3]}")
        own = owners(canvas, [(tiles[m], *place[m][:3]) for m in CONTINENTS])
        for i, m in enumerate(CONTINENTS):
            # a painted island's highlight outlines its coast, as the others' (a ring round it was cut off by the
            # Maelstrom's); the Maelstrom's painting is the whirlpool, so a ring
            owned = island[m] if m in island else ring(m) if m in PAINTED else bytes(v == i + 1 for v in own)
            lights.append((m, highlight(owned, bounds[m], *place[m][:3])))
        jobs = []
        for m, px in lights:
            folder = os.path.join(wm, CONTINENTS[m][0])
            os.makedirs(folder, exist_ok=True)
            jobs.append((os.path.join(folder, f"{CONTINENTS[m][0]}Highlight.blp"), px))
        pool.map(_write_highlight, jobs)

        cosmic = scaled_1002(art_image(rows, COSMIC_UIMAP, a.cache, a.build))
        write_tiles(cosmic, os.path.join(wm, "Cosmic"), "Cosmic", pool)
        jobs = []
        for r in rows["UiMapLink"]:
            child = int(r["ChildUiMapID"])
            if int(r["ParentUiMapID"]) != COSMIC_UIMAP or child not in COSMIC_LINKS:
                continue
            x0, y0 = float(r["UiMin_0"]) * 1002, float(r["UiMin_1"]) * 668
            x1, y1 = float(r["UiMax_0"]) * 1002, float(r["UiMax_1"]) * 668
            name = COSMIC_LINKS[child]
            print(f"Cosmic button {name}: TOPLEFT x={round(x0)} y={-round(y0)}, size {round(x1 - x0)} x {round(y1 - y0)}")
            jobs.append((os.path.join(wm, "Cosmic", f"Cosmic-{name}-Highlight.blp"), cosmic_highlight(cosmic, x0, y0, x1, y1)))
        pool.map(_write_highlight, jobs)
        for m, (ui, name, wdt) in COSMIC_ONLY.items():
            write_tiles(scaled_1002(art_image(rows, ui, a.cache, a.build)), os.path.join(wm, name), name, pool)
            tiles = wdt_tiles(os.path.join(a.wdt_dir, wdt))
            xs, ys = [x for x, _ in tiles], [y for _, y in tiles]
            bounds[m] = (min(xs), max(xs), min(ys), max(ys))
        for m, (ui, name) in LINKED.items():
            write_tiles(scaled_1002(art_image(rows, ui, a.cache, a.build)), os.path.join(wm, name), name, pool)
            bounds[m] = (0, 63, 0, 63)   # world map id 0: the World map neither clicks nor highlights it
        jobs = link_highlights(rows, a, wm)
        pool.map(_write_highlight, jobs)
        stock_names = {Dbc(os.path.join(a.stock_dbc, "WorldMapArea.dbc")).s(r[3]).lower()
                       for r in Dbc(os.path.join(a.stock_dbc, "WorldMapArea.dbc")).records}
        zones = zone_maps(rows, a, wm, pool, stock_names | taken_names(a.modpaks, TAG))

    rects = {m: (*world_to_pixel(place[m][0], place[m][1], place[m][2], bounds[m][0], bounds[m][2]),
                 *world_to_pixel(place[m][0], place[m][1], place[m][2], bounds[m][1] + 1, bounds[m][3] + 1))
             for m in CONTINENTS}
    order = [0, 1, 571, 870] + list(NEW) + list(PAINTED)
    for i, m in enumerate(order):
        for n in order[i + 1:]:
            a0, b0 = rects[m], rects[n]
            if a0[0] < b0[2] and b0[0] < a0[2] and a0[1] < b0[3] and b0[1] < a0[3]:
                print(f"note: map {m}'s and map {n}'s clickable rectangles overlap; the first in WorldMapArea order wins")

    write_sql(a, rows, place, bounds, zones)
    if a.preview:
        prev = bytearray(canvas)
        for m, px in lights:
            L, T, R, B = rects[m]
            L_, R_, T_, B_ = bounds[m]
            tw, th = R_ - L_ + 1, B_ - T_ + 1
            tcx, tcy = (tw / th, 1.0) if th >= tw else (1.0, th / tw)
            for y in range(max(0, int(T)), min(668, int(B))):
                for x in range(max(0, int(L)), min(1002, int(R))):
                    u, v = int((x - L) / (R - L) * tcx * 512), int((y - T) / (B - T) * tcy * 512)
                    k, s = (y * 1024 + x) * 4, (v * 512 + u) * 4
                    if 0 <= u < 512 and 0 <= v < 512 and px[s + 3]:
                        for c in range(3):
                            prev[k + c] = min(255, prev[k + c] + px[s + c])
                    if x in (int(L), int(R) - 1) or y in (int(T), int(B) - 1):
                        prev[k:k + 4] = b"\xff\x00\xff\xff"
        png(a.preview, 1024, 768, prev)
        print("preview:", a.preview)


def _write_highlight(job):
    path, px = job
    write_blp(path, 512, 512, px)


def zone_texture_rows(width, height):
    """The part of a zone highlight's height Script_UpdateMapHighlight shows (its texture coordinate), from the
    zone's world size, as the client works it out."""
    size = int(128.0 * height / width)
    ts = size
    if size:
        if (size - 1) & size:
            for bit in range(7, -1, -1):
                if (1 << bit) & size:
                    ts = 1 << (bit + 1)
                    break
        while 8 * ts < size:
            ts *= 2
        if size > 256:
            ts += (size >> 8 << 8) + 256
    return size / ts


def zone_maps(rows, a, wm, pool, taken_names):
    """Zone maps of the continents in ZONE_TILES: per zone (retail's zone UiMaps under the continent's) its art,
    highlight and WorldMapArea row data; per continent its .zmp. Returns [(map, area id, folder, (left, right, top,
    bottom))]."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(a.common_modpak)))
    conts = {m: (ui, CONTINENTS[m][0]) for m, ui in NEW.items()}
    conts.update({m: (ui, name) for m, (ui, name, _) in COSMIC_ONLY.items()})
    art_of = {int(r["UiMapID"]): int(r["UiMapArtID"]) for r in rows["UiMapXMapArt"] if r["PhaseID"] == "0"}
    light_of = {int(r["ID"]): int(r["HighlightFileDataID"]) for r in rows["UiMapArt"]}
    theirs = other_zone_maps(a.modpaks)
    out = []
    for m, (cont_ui, cont_name) in conts.items():
        zones = [r for r in rows["UiMap"] if int(r["ParentUiMapID"]) == cont_ui and r["Type"] == UIMAP_ZONE]
        for z in sorted(zones, key=lambda r: int(r["ID"])):
            ui = int(z["ID"])
            own = next((r for r in rows["UiMapAssignment"] if int(r["UiMapID"]) == ui and int(r["MapID"]) == m
                        and float(r["UiMin_0"]) == 0 and float(r["UiMax_0"]) == 1), None)
            if own is None:
                continue  # on another map (Khaz Algar's surface vs underground) or none (Zaralek Cavern)
            xmin, ymin, xmax, ymax = (float(own[k]) for k in ("Region_0", "Region_1", "Region_3", "Region_4"))
            reused = theirs.get(ui, (None,))[0] == m
            if reused:
                folder = theirs[ui][1]       # its row and art are the other modpak's: the highlight only
                os.makedirs(os.path.join(wm, folder), exist_ok=True)
            else:
                folder = "".join(ch for ch in z["Name_lang"] if ch.isalnum())
                if folder.lower() in taken_names:
                    folder += cont_name
                taken_names.add(folder.lower())
                write_tiles(scaled_1002(art_image(rows, ui, a.cache, a.build)), os.path.join(wm, folder), folder, pool)
            fdid = light_of.get(art_of.get(ui), 0)
            if fdid:
                path = os.path.join(a.cache, "tiles", f"{fdid}.blp")
                if not os.path.exists(path):
                    open(path, "wb").write(fetch(f"{API}/casc/{fdid}?download&version={a.build}"))
                w, h, px = decode(path)
                # stretched over the zone's rectangle on the continent map: the whole width, the top part of the
                # height the client's texture coordinates show
                rows_shown = int(512 * zone_texture_rows(ymax - ymin, xmax - xmin))
                tex = bytearray(512 * 512 * 4)
                for j in range(rows_shown):
                    sy = int((j + 0.5) / rows_shown * h)
                    for i in range(512):
                        s = (sy * w + int((i + 0.5) / 512 * w)) * 4
                        tex[(j * 512 + i) * 4:(j * 512 + i) * 4 + 4] = px[s:s + 4]
                pool.map(_write_highlight, [(os.path.join(wm, folder, f"{folder}Highlight.blp"), bytes(tex))])
            if not reused:
                out.append((m, int(own["AreaID"]), folder, (round(ymax, 2), round(ymin, 2), round(xmax, 2),
                                                            round(xmin, 2)), ui))
            print(f"zone {z['Name_lang']} (UiMap {ui}, area {own['AreaID']}): {folder}" + ("" if fdid else ", no highlight"))
        # the .zmp: 128 x 128 area ids over the whole map (half a tile each, rows by world x, columns by world y),
        # each the area most of the cell's chunks have (chunks() gives their centres)
        votes = collections.defaultdict(collections.Counter)
        for area, x, y, *_ in chunks(os.path.join(root, ZONE_TILES[m])):
            if area:
                votes[int((0.5 - x / (64 * TILE)) * 128), int((0.5 - y / (64 * TILE)) * 128)][area] += 1
        grid = [0] * (128 * 128)
        for (gy, gx), c in votes.items():
            if 0 <= gx < 128 and 0 <= gy < 128:
                grid[gy * 128 + gx] = c.most_common(1)[0][0]
        with open(os.path.join(wm, f"{cont_name}.zmp"), "wb") as fh:
            fh.write(struct.pack("<16384I", *grid))
    return out


def other_zone_maps(modpaks_dir):
    """WorldMapArea rows other modpaks write as retail_map_overlays.py does (one `SET` block each, id = the UiMap id):
    id -> (map, art folder). F-166's Shadowlands zones, made with their overlays before their continent map was."""
    rows = {}
    for f in glob.glob(os.path.join(modpaks_dir, "*", "dbc", "*worldmaparea.sql")):
        if TAG not in os.path.basename(f):
            for i, m, name in re.findall(r"`id` = (\d+),\s*`map_id` = (\d+),\s*`area_id` = \d+,\s*`area_name` = '([^']*)'",
                                         open(f, encoding="utf-8").read()):
                rows[int(i)] = (int(m), name)
    return rows


def taken_names(modpaks_dir, own_tag):
    """WorldMapArea names (art folders) the other modpaks use."""
    names = set()
    for f in glob.glob(os.path.join(modpaks_dir, "*", "dbc", "*worldmaparea.sql")):
        if own_tag not in os.path.basename(f):
            names |= {n.lower() for n in re.findall(r"`area_name` = '([^']*)'", open(f, encoding="utf-8").read())}
            for vals in re.findall(r"INSERT INTO `worldmaparea` \([^)]*\) VALUES \(([^)]*)\)", open(f, encoding="utf-8").read()):
                parts = [v.strip().strip("'") for v in vals.split(",")]
                if len(parts) > 3:
                    names.add(parts[3].lower())
    return names


def write_sql(a, rows, place, bounds, zones):
    dbc_dir = os.path.join(a.modpak, "dbc")
    os.makedirs(dbc_dir, exist_ok=True)
    stock_wmc = Dbc(os.path.join(a.stock_dbc, "WorldMapContinent.dbc")).records
    stock_wma = Dbc(os.path.join(a.stock_dbc, "WorldMapArea.dbc")).records
    wmc_ids = {r[0] for r in stock_wmc} | taken_ids(a.modpaks, "worldmapcontinent", TAG)
    wma_ids = {r[0] for r in stock_wma} | taken_ids(a.modpaks, "worldmaparea", TAG)
    next_wmc = max(wmc_ids) + 1

    def wma_id(ui):
        # retail's UiMap id where free; else (a stock or Cata/MoP id, or a UiMap two maps share) RETAIL_ID_SHIFT + it
        i = ui if ui not in wma_ids else RETAIL_ID_SHIFT + ui
        if i in wma_ids:
            raise SystemExit(f"UiMap {ui}: WorldMapArea ids {ui} and {i} are both taken")
        wma_ids.add(i)
        return i

    out = [HEADER, "-- Retail's placement of the continents on the World map, to match retail's World map art\n"]
    for m in (0, 1, 571, 870):
        ox, oy, sc, _ = place[m]
        L, R, T, B = bounds[m]
        out.append(f"UPDATE `worldmapcontinent` SET `left_boundary` = {L}, `right_boundary` = {R}, `top_boundary` = {T}, "
                   f"`bottom_boundary` = {B}, `continent_offset_x` = {ox}, `continent_offset_y` = {oy}, `scale` = {sc}, "
                   f"`world_map_id` = 1 WHERE `map_id` = {m};\n")
    wma = [HEADER]
    # World map continents, then the Cosmic-only ones: not on the World map (world map id 0, as Outland), which the
    # client (WorldMap.cpp, GetWorldPosition) then keeps off it
    added = [(m, ui, CONTINENTS[m][0], place[m][:3], 1) for m, ui in NEW.items()]
    added += [(m, ui, name, (0, 0, 1), 0) for m, (ui, name, _) in COSMIC_ONLY.items()]
    added += [(m, ui, name, (0, 0, 1), 0) for m, (ui, name) in LINKED.items()]
    # painted continents last (the Maelstrom's UiMap 726 is F-080's id, so it gets 20726: after the World map's others)
    painted = [(m, ui, CONTINENTS[m][0], place[m][:3], 1) for m, (ui, _, _) in PAINTED.items()]
    for row in added + [None] + painted:
        if row is None:
            # zone maps of the continents above (F-145..F-148's retail zones)
            for m, area, folder, (left, right, top, bottom), ui in zones:
                i = wma_id(ui)
                wma.append("\n" + block("worldmaparea", i, {"id": i,
                    "map_id": m, "area_id": area, "area_name": folder, "loc_left": left, "loc_right": right,
                    "loc_top": top, "loc_bottom": bottom, "display_map_id": -1,
                    "default_dungeon_floor": 0, "parent_world_map_id": 0}, folder))
            continue
        m, ui, name, (ox, oy, sc), world = row
        L, R, T, B = bounds[m]
        if m in PAINTED:
            # Open Azeroth's own row for the map (F-010's Maelstrom, id 10) comes first, and the client places the
            # highlight by the first row with the map: this one replaces it
            out.append(f"\nDELETE FROM `worldmapcontinent` WHERE `map_id` = {m} AND `id` <> {next_wmc};")
        xmin, ymin, xmax, ymax = LINKED_REGION if m in LINKED else own_region(rows, ui, m)[1]
        out.append("\n" + block("worldmapcontinent", next_wmc, {"id": next_wmc,
            "map_id": m, "left_boundary": L, "right_boundary": R, "top_boundary": T, "bottom_boundary": B,
            "continent_offset_x": ox, "continent_offset_y": oy, "scale": sc, "taxi_min_x": 0, "taxi_min_y": 0,
            "taxi_max_x": 0, "taxi_max_y": 0, "world_map_id": world}, name))
        i = wma_id(ui)
        wma.append("\n" + block("worldmaparea", i, {"id": i,
            "map_id": m, "area_id": 0, "area_name": name, "loc_left": round(ymax, 2), "loc_right": round(ymin, 2),
            "loc_top": round(xmax, 2), "loc_bottom": round(xmin, 2), "display_map_id": -1,
            "default_dungeon_floor": 0, "parent_world_map_id": 0}, name))
        next_wmc += 1
    for fname, parts in ((f"{TAG}_worldmapcontinent.sql", out), (f"{TAG}_worldmaparea.sql", wma)):
        with open(os.path.join(dbc_dir, fname), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(parts))
    print("wrote", dbc_dir)


if __name__ == "__main__":
    main()
