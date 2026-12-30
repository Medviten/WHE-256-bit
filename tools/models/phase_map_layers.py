#!/usr/bin/env python3
"""Continent maps (Eastern Kingdoms, Kalimdor) of every phase with every area that phase has (F-161).

  python phase_map_layers.py COMMON STOCK_MPQ OA_MPQ RELEASE_WORLDMAP REMAP_JSON F161_WORLDMAPAREA_SQL
                             [--preview DIR] [--dry-run]

COMMON: WHE-common. STOCK_MPQ: the client's Data/enUS/patch-enUS-3.MPQ (stock 3.3.5's continent art). OA_MPQ: Open
Azeroth's patch-OA-maps.MPQ (the normal Kalimdor map). RELEASE_WORLDMAP: mod-turtle-content's (2026-12-25)
"client/Extracted MPQ files/Interface/WorldMap". REMAP_JSON: turtle_world_port.py --remap's file (area id moves).

All these maps share stock's frame (their WorldMapArea rows' bounds are stock's), so a pixel is the same spot on each.
Turtle's map is stock plus its own changes, so Turtle's islands are a layer: the pixels where its art differs from stock, in pieces,
each piece kept only if it holds land (not a moved label), blended in over a few pixels.

- Turtle phase (patch-TurtleWorld.MPQ, AzerothTurtle / KalimdorTurtle): the release's tiles over stock's (the
  release ships only the tiles Turtle redrew, drawn on stock's), plus the normal map's own islands (EXTRAS: Open
  Azeroth's, F-162's Harandar) where Turtle changed nothing
- Normal maps (modpaks/F-161_turtle-world, Azeroth / Kalimdor: F-161 is after F-162 in the manifest, so its copy
  wins): F-162's Eastern Kingdoms and Open Azeroth's Kalimdor plus Turtle's islands (ISLAND_ZONES: their tiles are
  for everyone, turtle_islands.py)
- Cata phase (modpaks/F-161_turtle-world, AzerothCata / KalimdorCata, after F-153): F-153's maps plus the islands
  and the normal maps' that F-153's lack (SIMPLIFY's: Harandar, Crestfall, Havenswood, the Lost Isles, Kezan)
- The normal maps' islands drawn from zone map art (SIMPLIFY) are redrawn in the continent map's plainer style first
- Each map's .zmp (the hover map: 128 x 128 area ids) gets the same areas: the layer's cells where the map has none
"""
import argparse, json, os, re, struct, sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mpq_extract import extract  # noqa: E402
from retail_world_map import decode, box_max, box_blur, is_land, png, write_tiles  # noqa: E402

W, H = 1002, 668
DIFF = 24          # a channel this far from stock's is a change
LAND = 40          # a piece of change with fewer land pixels is a label or noise, left out
FEATHER = 3        # blend width in pixels
# Turtle's island zones (WorldMapArea names in F-161's dbc), whose tiles are for everyone
ISLAND_ZONES = {"Azeroth": ("BalorTurtle", "GillijimTurtle", "LapidisTurtle"),
                "Kalimdor": ("TelAbimTurtle", "BlackstoneIslandTurtle", "IcepointTurtle")}
FRAME = {"Azeroth": (18171.97, -22569.21, 11176.34, -15973.34), "Kalimdor": (17066.6, -19733.21, 12799.9, -11733.3)}
ISLAND_MARGIN = 6  # pixels round a zone's rectangle
# the normal maps' own islands, for the Turtle phase (pixels of 1002 x 668, x0, y0, x1, y1): F-162's and Open Azeroth's
# maps are their own paintings (labels, corners and parchment differ from stock's everywhere), so a difference from
# stock can't find them. Each rectangle pasted whole, fading out over EXTRA_FEATHER * 2 outside it, where Turtle
# changed nothing
EXTRAS = {"Azeroth": [(712, 2, 852, 168),     # Harandar (F-162)
                      # Open Azeroth's three isles west of Lordaeron and the small one north of them, with its
                      # "The Great Sea" (moved for them), over stock's
                      (176, 218, 336, 376),
                      (158, 388, 212, 438)],  # Crestfall
          "Kalimdor": [(706, 274, 800, 362),  # Open Azeroth's isles east of Kalimdor (above "The Great Sea")
                       (714, 552, 816, 648)]}
EXTRA_FEATHER = 10
# normal-map islands for the Turtle phase that reach under a label: (the island's rectangle, its map's own label's
# rectangle, whose strokes are painted out: unlettered), pasted with a narrow edge under Turtle's label's strokes:
# Vashj'ir, the grey-blue isle west of the Wetlands, under "Eastern Kingdoms" (the normal map's "Ea" on its tip)
UNDER_LABEL = {"Azeroth": [((240, 358, 394, 468), (344, 392, 396, 434))], "Kalimdor": []}
# Turtle's islands drawn with a pale glow the others lack (as if highlighted): their pale pixels (summed channels
# above 450) blended this far toward the island's own land colour (its other land pixels' mean, a fifth brighter)
DIM = {"BalorTurtle": 0.6}
# islands the normal maps draw from their zone map art (far more detail than the continent map's style), redrawn in
# that style by simplify(): Harandar (F-162), Open Azeroth's Crestfall and Havenswood, the Lost Isles and Kezan.
# F-153's maps lack them all: the Cata phase gets them too, their land and shelf only (its sea is another tone)
SIMPLIFY = {"Azeroth": [(706, 12, 852, 170), (152, 384, 216, 442), (286, 214, 340, 256)],
            "Kalimdor": [(704, 270, 808, 370), (716, 552, 814, 652)]}
SEA_DIST = 60      # simplify(): a pixel this far (summed channels) from the rectangle's sea is land
# simplify(): open sea on stock's map (x, y of a 150 x 150 patch, no labels or drawings), its grain tiled on the
# redrawn island and sea (stock's own parchment under them has the compass and labels)
GRAIN_PATCH = {"Azeroth": (100, 40), "Kalimdor": (830, 150)}


def find(folder, name):
    """A file in folder whose name matches case-insensitively, or None."""
    if not os.path.isdir(folder):
        return None
    for f in os.listdir(folder):
        if f.lower() == name.lower():
            return os.path.join(folder, f)
    return None


def canvas(get):
    """The 1024 x 768 RGBA of a map's 12 tiles; get(i) gives tile i's (1..12) BLP bytes or path."""
    out = bytearray(1024 * 768 * 4)
    for i in range(1, 13):
        src = get(i)
        if isinstance(src, (bytes, bytearray)):
            tmp = os.path.join(os.environ.get("TEMP", "."), "phase_map_layers.blp")
            open(tmp, "wb").write(src)
            src = tmp
        w, h, px = decode(src)
        assert (w, h) == (256, 256), (src, w, h)
        tx, ty = (i - 1) % 4 * 256, (i - 1) // 4 * 256
        for y in range(256):
            k = ((ty + y) * 1024 + tx) * 4
            out[k:k + 1024] = px[y * 1024:(y + 1) * 1024]
    return out


def folder_tiles(folder, name):
    return lambda i: find(folder, "%s%d.blp" % (name, i))


def mpq_tiles(mpq, name):
    return lambda i: extract(mpq, "Interface\\WorldMap\\%s\\%s%d.blp" % (name, name, i))


def changed(a, b):
    """1002 x 668 0/1: where a differs from b."""
    out = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            k = (y * 1024 + x) * 4
            if max(abs(a[k] - b[k]), abs(a[k + 1] - b[k + 1]), abs(a[k + 2] - b[k + 2])) > DIFF:
                out[y * W + x] = 1
    return out


def land_pieces(diff, art, rects=None):
    """diff's pieces (joined over 3 pixels) that hold LAND land pixels of art, inside rects (x0, y0, x1, y1) if given."""
    if rects:
        diff = bytearray(v and any(x0 <= i % W < x1 and y0 <= i // W < y1 for x0, y0, x1, y1 in rects)
                         for i, v in enumerate(diff))
    grown = box_max(diff, W, H, 3)
    keep, seen = bytearray(W * H), bytearray(W * H)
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
        land = sum(1 for q in comp if diff[q] and is_land(*art[(q // W * 1024 + q % W) * 4:(q // W * 1024 + q % W) * 4 + 3]))
        if land >= LAND:
            for q in comp:
                keep[q] = 1
    return keep


def _erode(m, w, h, r):
    return bytearray(1 - v for v in box_max(bytearray(1 - v for v in m), w, h, r))


def _pieces(m, w, h):
    """Connected pieces (4-neighbour) of the pixels where m is 1: lists of indices."""
    seen, out = bytearray(w * h), []
    for s in range(w * h):
        if not m[s] or seen[s]:
            continue
        comp, stack, seen[s] = [], [s], 1
        while stack:
            q = stack.pop()
            comp.append(q)
            x = q % w
            for n in ((q - 1) if x else -1, (q + 1) if x < w - 1 else -1, q - w, q + w):
                if 0 <= n < w * h and m[n] and not seen[n]:
                    seen[n] = 1
                    stack.append(n)
        out.append(comp)
    return out


def land_of(art, rect):
    """The island in rect (pixels of 1002 x 668): w x h 0/1 of what differs from the rectangle's sea (its border's
    median), smoothed, holes filled; specks, thin slivers and pieces cut by the rectangle's edge (but the largest)
    dropped. Also returns the sea colour."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    at = lambda i: (((y0 + i // w) * 1024 + x0 + i % w) * 4)
    border = [i for i in range(w * h) if i % w < 3 or i // w < 3 or i % w >= w - 3 or i // w >= h - 3]
    sea = [sorted(art[at(i) + c] for i in border)[len(border) // 2] for c in range(3)]
    land = bytearray(sum(abs(art[at(i) + c] - sea[c]) for c in range(3)) > SEA_DIST for i in range(w * h))
    land = bytearray(v > 0.5 for v in box_blur(list(land), w, h, 2))          # smooth the coast
    land = _erode(box_max(land, w, h, 2), w, h, 2)                           # close small gaps
    land = box_max(_erode(land, w, h, 2), w, h, 2)                           # open: thin tendrils off the coast go
    core = _erode(land, w, h, 2)                                             # what survives opening: not a sliver
    pieces = _pieces(land, w, h)
    big = max(pieces, key=len) if pieces else []
    for comp in pieces:
        edge = any(q % w < 7 or q // w < 7 or q % w >= w - 7 or q // w >= h - 7 for q in comp)
        if comp is not big and (len(comp) < 30 or edge or not any(core[q] for q in comp)):
            for q in comp:
                land[q] = 0
    for comp in _pieces(bytearray(1 - v for v in land), w, h):               # holes (not reaching the edge): land
        if not any(q % w in (0, w - 1) or q // w in (0, h - 1) for q in comp):
            for q in comp:
                land[q] = 1
    return land, sea


def letters(art, rect, thick=True, dark_sum=300, red=30):
    """1002 x 668 0/1 of the brown label strokes in rect (dark, red over blue: not the grey-blue isles or the sea;
    thick: only strokes thicker than the 1-2 pixel coastlines, which an erosion by 1 removes)."""
    x0, y0, x1, y1 = rect
    out = bytearray(W * H)
    for y in range(y0, y1):
        for x in range(x0, x1):
            k = (y * 1024 + x) * 4
            out[y * W + x] = art[k] + art[k + 1] + art[k + 2] < dark_sum and art[k] > art[k + 2] + red
    return box_max(_erode(out, W, H, 1), W, H, 1) if thick else out


def unlettered(art, rect):
    """art with the label strokes in rect (a label's own rectangle: every stroke, thin or faint) painted out: the
    blur of the pixels round them."""
    out = bytearray(art)
    let = box_max(letters(art, rect, thick=False, dark_sum=330, red=25), W, H, 1)
    keep = [0.0 if v else 1.0 for v in let]
    for r in (5, 12):                     # the wider blur where the near one has no unlettered pixel
        den = box_blur(keep, W, H, r)
        for c in range(3):
            num = box_blur([art[(i // W * 1024 + i % W) * 4 + c] * keep[i] for i in range(W * H)], W, H, r)
            for i in range(W * H):
                if let[i] and den[i] > 1e-6:
                    out[(i // W * 1024 + i % W) * 4 + c] = round(num[i] / den[i])
        let = [v and d <= 1e-6 for v, d in zip(let, den)]
    return out


def global_mask(local, rect):
    """A w x h 0/1 of rect as 1002 x 668."""
    x0, y0, x1, y1 = rect
    w = x1 - x0
    out = bytearray(W * H)
    for i, v in enumerate(local):
        if v:
            out[(y0 + i // w) * W + x0 + i % w] = 1
    return out


def simplify(art, stock, rect, patch):
    """Redraws the island in rect (pixels of 1002 x 668) in the continent map's style: its land (what differs from
    the rectangle's sea, holes filled) one soft colour, its own colours blurred, with a dark coast and a pale shelf;
    the sea round it the rectangle's sea colour; both with the grain of stock's parchment at patch (GRAIN_PATCH);
    faded into the map over the rectangle's edge. Returns the land's pixel indices (of 1002 x 668)."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    at = lambda img, i: (((y0 + i // w) * 1024 + x0 + i % w) * 4)
    land, sea = land_of(art, rect)
    fl = list(land)
    den = box_blur(fl, w, h, 7)
    num = [box_blur([art[at(art, i) + c] * fl[i] for i in range(w * h)], w, h, 7) for c in range(3)]
    px, py = patch
    src = lambda i: ((py + i // w % 150) * 1024 + px + i % w % 150) * 4
    grain = [[stock[src(i) + c] - g for i, g in enumerate(box_blur([stock[src(i) + c] for i in range(w * h)], w, h, 2))]
             for c in range(3)]
    edge = [a - b for a, b in zip(box_max(land, w, h, 1), _erode(land, w, h, 1))]
    shelf = box_blur([float(a and not b) for a, b in zip(box_max(land, w, h, 5), land)], w, h, 2)
    fade = lambda i: min(1.0, min(i % w, i // w, w - 1 - i % w, h - 1 - i // w) / 6)
    for i in range(w * h):
        k = at(art, i)
        for c in range(3):
            if land[i]:
                v = num[c][i] / max(den[i], 1e-6) * 1.15 + grain[c][i]
            else:
                v = sea[c] + grain[c][i]
                v = v * (1 - shelf[i] * 0.55) + (190, 170, 130)[c] * shelf[i] * 0.55
            v = v * (1 - edge[i] * 0.85) + (100, 72, 38)[c] * edge[i] * 0.85
            a = fade(i)
            art[k + c] = max(0, min(255, round(art[k + c] * (1 - a) + v * a)))
    return [(y0 + i // w) * W + x0 + i % w for i in range(w * h) if land[i]]


def blend(target, art, mask, protect=None, feather=FEATHER, grow=True):
    """art over target where mask is (feathered); never where protect is (the target's own changes)."""
    if protect:
        mask = bytearray(m and not p for m, p in zip(mask, box_max(protect, W, H, feather + 1)))
    alpha = box_blur(list(box_max(mask, W, H, feather) if grow else mask), W, H, feather)
    n = 0
    for i, a in enumerate(alpha):
        if a <= 0:
            continue
        k = (i // W * 1024 + i % W) * 4
        for c in range(3):
            target[k + c] = round(target[k + c] * (1 - a) + art[k + c] * a)
        n += 1
    return n


def zone_rects(sql, names, cont):
    """Pixel rectangles (of 1002 x 668) of the named WorldMapArea rows on the continent's map, and their area ids."""
    L, R, T, B = FRAME[cont]
    out, ids = [], set()
    for name in names:
        m = re.search(r"\(\d+, -?\d+, (\d+), '%s', ([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+)," % name, sql)
        assert m, name
        ids.add(int(m.group(1)))
        l, r, t, b = map(float, m.groups()[1:])
        out.append(((L - l) / (L - R) * W - ISLAND_MARGIN, (T - t) / (T - B) * H - ISLAND_MARGIN,
                    (L - r) / (L - R) * W + ISLAND_MARGIN, (T - b) / (T - B) * H + ISLAND_MARGIN))
    return out, ids


def zmp_merge(target, layer, cells, wins=()):
    """target's .zmp ids with layer's where cells(i, j) (128 x 128, row-major) holds and target has none, or the
    layer's id is one of wins (an island drawn over the target's sea zones: Open Azeroth's Vashj'ir, ...)."""
    t = list(struct.unpack("<16384I", target))
    s = struct.unpack("<16384I", layer)
    n = 0
    for k in range(16384):
        if s[k] and (not t[k] or s[k] in wins) and s[k] != t[k] and cells(k % 128, k // 128):
            t[k] = s[k]
            n += 1
    return struct.pack("<16384I", *t), n


def dark(art, keep_out):
    """1002 x 668 0/1 of art's dark strokes (labels, the map's torn edge) outside keep_out: a pasted shelf leaves them."""
    return bytearray(not keep_out[i] and sum(art[(i // W * 1024 + i % W) * 4 + c] for c in range(3)) < 240
                     for i in range(W * H))


def rect_mask(rects, f=EXTRA_FEATHER):
    """1002 x 668 0/1 of the rectangles grown by f: blend(..., feather=f, grow=False) pastes each whole."""
    return bytearray(any(x0 - f <= i % W < x1 + f and y0 - f <= i // W < y1 + f for x0, y0, x1, y1 in rects)
                     for i in range(W * H))


def in_rects(rects):
    """cells(i, j): the zmp cell's middle inside one of rects (pixels of 1002 x 668)."""
    return lambda i, j: any(x0 <= (i + 0.5) / 128 * W < x1 and y0 <= (j + 0.5) / 128 * H < y1 for x0, y0, x1, y1 in rects)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ("common", "stock_mpq", "oa_mpq", "release", "remap", "f161_wma"):
        p.add_argument(arg)
    p.add_argument("--preview", help="writes <map>.png of each map there")
    p.add_argument("--dry-run", action="store_true", help="previews only, nothing written to COMMON")
    a = p.parse_args()
    wm = lambda *parts: os.path.join(a.common, *parts, "Interface", "WorldMap")
    tw, f161, cata, f162 = wm("patch-TurtleWorld.MPQ"), wm("modpaks", "F-161_turtle-world"), wm("patch-CataWorld.MPQ"), \
        wm("modpaks", "F-162_harandar")
    areas = {int(k): v for k, v in json.load(open(a.remap))["areas"].items()}
    sql = open(a.f161_wma, encoding="utf8").read()
    normal_zmp = {"Azeroth": os.path.join(f162, "Azeroth.zmp"), "Kalimdor": wm("patch-A.MPQ") + "/Kalimdor.zmp"}
    out = []   # (folder, name, canvas, zmp bytes)
    for cont in ("Azeroth", "Kalimdor"):
        stock = canvas(mpq_tiles(a.stock_mpq, cont))
        rel = os.path.join(a.release, cont)
        turtle = canvas(lambda i: find(rel, "%s%d.blp" % (cont, i)) or extract(
            a.stock_mpq, "Interface\\WorldMap\\%s\\%s%d.blp" % (cont, cont, i)))
        normal = canvas(folder_tiles(os.path.join(f162, "Azeroth"), "Azeroth") if cont == "Azeroth"
                        else mpq_tiles(a.oa_mpq, "Kalimdor"))
        simple = bytearray(W * H)
        for r in SIMPLIFY[cont]:
            for i in simplify(normal, stock, r, GRAIN_PATCH[cont]):
                simple[i] = 1
        cata_art = canvas(folder_tiles(os.path.join(cata, cont + "Cata"), cont + "Cata"))
        d = open(os.path.join(a.release, cont + ".zmp"), "rb").read()
        turtle_zmp = struct.pack("<16384I", *(areas.get(v, v) for v in struct.unpack("<16384I", d)))
        n_zmp = open(normal_zmp[cont], "rb").read()
        c_zmp = open(os.path.join(cata, cont + "Cata.zmp"), "rb").read()

        turtle_diff = changed(turtle, stock)
        rects, island_ids = zone_rects(sql, ISLAND_ZONES[cont], cont)
        islands = land_pieces(turtle_diff, turtle, rects)
        for name in ISLAND_ZONES[cont]:
            if name in DIM:
                ((x0, y0, x1, y1),), _ = zone_rects(sql, [name], cont)
                inside = [(i // W * 1024 + i % W) * 4 for i in range(W * H)
                          if islands[i] and x0 <= i % W < x1 and y0 <= i // W < y1]
                pale = [k for k in inside if sum(turtle[k:k + 3]) > 450]
                land = [k for k in inside if k not in set(pale) and is_land(*turtle[k:k + 3])]
                tone = [min(255, 1.2 * sum(turtle[k + c] for k in land) / max(1, len(land))) for c in range(3)]
                f = DIM[name]
                for k in pale:
                    for c in range(3):
                        turtle[k + c] = round(turtle[k + c] * (1 - f) + tone[c] * f)
        extras = EXTRAS[cont]
        own = rect_mask(extras)

        t_out = bytearray(turtle)
        print(cont, "Turtle phase: %d pixels of the normal map's own" % blend(t_out, normal, own, protect=turtle_diff,
                                                                                   feather=EXTRA_FEATHER, grow=False))
        for r, label in UNDER_LABEL[cont]:
            print(cont, "Turtle phase: %d pixels of the normal map's islands under a label" % blend(
                t_out, unlettered(normal, label), rect_mask([r], 3), feather=3, grow=False,
                protect=bytearray(a or b for a, b in zip(turtle_diff, letters(turtle, r)))))
        t_zmp, k1 = zmp_merge(turtle_zmp, n_zmp, in_rects(extras + [r for r, _ in UNDER_LABEL[cont]]))
        n_out = bytearray(normal)
        print(cont, "normal: %d pixels of Turtle's islands" % blend(n_out, turtle, islands))
        n_zmp2, k2 = zmp_merge(n_zmp, turtle_zmp, in_rects(rects), island_ids)
        c_out = bytearray(cata_art)
        print(cont, "Cata phase: %d pixels of Turtle's islands" % blend(c_out, turtle, islands))
        print(cont, "Cata phase: %d pixels of the normal map's own" % blend(c_out, normal, box_max(simple, W, H, 6),
                                                                           protect=dark(cata_art, simple)))
        c_zmp2, k3 = zmp_merge(c_zmp, turtle_zmp, in_rects(rects), island_ids)
        c_zmp2, k4 = zmp_merge(c_zmp2, n_zmp, in_rects(SIMPLIFY[cont]))
        k3 += k4
        print(cont, "hover cells added: Turtle %d, normal %d, Cata %d" % (k1, k2, k3))
        out += [(os.path.join(tw, cont + "Turtle"), cont + "Turtle", t_out, t_zmp),
                (os.path.join(f161, cont), cont, n_out, n_zmp2),
                (os.path.join(f161, cont + "Cata"), cont + "Cata", c_out, c_zmp2)]
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        for _, name, px, _ in out:
            png(os.path.join(a.preview, name + ".png"), 1024, 768, px)
    if a.dry_run:
        return
    with Pool() as pool:
        for folder, name, px, zmp in out:
            write_tiles(px, folder, name, pool)
            open(os.path.join(os.path.dirname(folder), name + ".zmp"), "wb").write(zmp)
            print(name, "->", folder)


if __name__ == "__main__":
    main()
