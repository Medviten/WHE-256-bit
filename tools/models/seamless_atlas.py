#!/usr/bin/env python3
"""Seamless continents: the atlas layout. Every continent's 64 x 64 tile grid gets a whole-tile offset in one shared
grid (the atlas), placed where retail's World map (F-149) draws it, at one common scale; sea maps fill the gaps
(mod-seamless-ocean). Tiles can't be scaled, so each continent keeps its true size and only its centre follows the
World map.

  python -I seamless_atlas.py LANDTILES.json WORLDMAP_CACHE OUT_DIR [--scale 0.32]

LANDTILES.json: {map: {"x,y": highest ground}} of every server grid (D:/wow-scratch/seamless/landtiles.py on the
server's maps folder); WORLDMAP_CACHE: retail_world_map.py's wago CSV cache. Writes OUT_DIR/atlas.json (map ->
[column offset, row offset]: atlas tile = ADT tile + offset) and atlas.png (one pixel block per tile: land in the
continent's colour, its other tiles dim), and prints each pair's land gap in tiles. NUDGE moves continents whose
land comes too close to a neighbour's; a seam needs MIN_GAP tiles of open sea between the two coasts."""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import retail_world_map as w  # noqa: E402

BUILD = "12.1.5.70961"
# the continents joined by sea; Outland and Draenor are other worlds, Khaz Algar's underground (2601) is reached by
# its shafts; Harandar (2694) by its portal too: retail paints it nowhere, F-162's place for it overlaps EK's north
# coast, and its map holds several far-apart pieces. The Maelstrom (1469, The Heart of Azeroth) sits on the whirlpool
# F-149 paints between the Broken Isles and Zandalar (retail_world_map.PAINTED)
MAPS = (0, 1, 571, 870, 1220, 1643, 1642, 2444, 2552, 1469, 1718, 2175, 860, 2991, 10001)
# maps retail's World map doesn't place (or only as a button): whole-tile offsets chosen by hand (2026-12-12), each
# at least MIN_GAP from its neighbours' land. Nazjatar between Zandalar, Kul Tiras and the Broken Isles (retail's
# button sits on both islands' maps); Exile's Reach west of the Maelstrom, all of map 2175's pieces and the ship
# intro's lanes (columns 27-41, rows 16-52) inside its land; the Wandering Isle south-east of Pandaria, 13 tiles off
# (the turtle faces west); Zephras Isle (Forever places it nowhere) east of the turtle; the Risen Depths (Sirus's,
# F-170) in Kalimdor's north-eastern sea, as Sirus had it
MANUAL = {1718: (89, 49), 2175: (37, 31), 860: (99, 77), 2991: (109, 81), 10001: (22, -8)}
LAND = 0.0        # a tile is land if its ground rises above sea level anywhere
MIN_GAP = 5       # open-sea tiles between two continents' coasts: coast copies, the seam and its overlap strip
# map -> (columns, rows) added to the World map's placement where coasts clash: Kul Tiras sits in a 22-column gap
# between the Broken Isles and EK and is 19 wide; 3 rows north gives 5 tiles to both (6 would take a 19-tile move)
NUDGE = {1643: (0, -3)}
COLOURS = {0: (230, 80, 70), 1: (230, 170, 60), 571: (120, 190, 240), 870: (80, 200, 110), 1220: (170, 110, 220),
           1643: (60, 120, 230), 1642: (210, 200, 60), 2444: (240, 120, 200), 2552: (150, 150, 150),
           2694: (60, 200, 200), 1469: (220, 60, 60), 1718: (40, 160, 160), 2175: (200, 140, 90), 860: (120, 230, 120),
           2991: (240, 240, 240), 10001: (90, 90, 230)}
NAMES = {1718: "Nazjatar", 2175: "ExilesReach", 860: "WanderingIsle", 2991: "ZephrasIsle", 10001: "RisenDepths"}


def offsets(place, land, scale):
    """map -> (dx, dy): the land's centre tile goes where the World map draws it, at `scale` (World map units per
    tile: a continent drawn at scale k spans k units per tile of its own)."""
    out = {}
    for m in MAPS:
        if m in MANUAL:
            out[m] = MANUAL[m]
            continue
        ox, oy, k, _ = place[m]
        xs, ys = [t[0] for t in land[m]], [t[1] for t in land[m]]
        cx, cy = (min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2
        gx = (31.3125 + ox - (32 - cx) * k) / scale       # see retail_world_map.placement
        gy = (20.875 + oy - (32 - cy) * k) / scale
        n = NUDGE.get(m, (0, 0))
        out[m] = (round(gx - cx) + n[0], round(gy - cy) + n[1])
    return out


def gaps(land, off):
    """(map a, map b) -> smallest Chebyshev distance between their land tiles in the atlas, minus one (open tiles)."""
    out = {}
    for i, a in enumerate(MAPS):
        A = [(x + off[a][0], y + off[a][1]) for x, y in land[a]]
        for b in MAPS[i + 1:]:
            B = [(x + off[b][0], y + off[b][1]) for x, y in land[b]]
            bx0, bx1 = min(p[0] for p in B), max(p[0] for p in B)
            by0, by1 = min(p[1] for p in B), max(p[1] for p in B)
            # cheap bound first: boxes far apart need no tile-by-tile test
            near = [p for p in A if bx0 - MIN_GAP * 3 <= p[0] <= bx1 + MIN_GAP * 3
                    and by0 - MIN_GAP * 3 <= p[1] <= by1 + MIN_GAP * 3]
            if near:
                out[(a, b)] = min(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p in near for q in B) - 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("landtiles")
    ap.add_argument("worldmap_cache")
    ap.add_argument("out_dir")
    ap.add_argument("--scale", type=float, default=0.32)
    a = ap.parse_args()
    raw = json.load(open(a.landtiles))
    tiles = {m: {tuple(map(int, k.split(","))): h for k, h in raw[str(m)].items()} for m in MAPS}
    land = {m: {t for t, h in tiles[m].items() if h > LAND} for m in MAPS}
    rows = {t: w.table(a.worldmap_cache, t, BUILD) for t in w.TABLES}
    place = w.placement(rows, set(MAPS))
    missing = [m for m in MAPS if m not in place and m not in MANUAL]
    assert not missing, "not on retail's World map: %s" % missing
    off = offsets(place, land, a.scale)

    names = {m: NAMES.get(m) or w.CONTINENTS[m][0] for m in MAPS}
    print("map            offset (col,row)  land tiles  atlas columns    rows")
    for m in MAPS:
        xs = [x + off[m][0] for x, _ in land[m]]
        ys = [y + off[m][1] for _, y in land[m]]
        print("%-14s %5d %5d  %10d  %6d..%-6d %5d..%d" % (names[m], *off[m], len(land[m]), min(xs), max(xs),
                                                          min(ys), max(ys)))
    print("\nland gaps under %d tiles (open-sea tiles between coasts):" % (MIN_GAP * 3))
    bad = 0
    for (p, q), g in sorted(gaps(land, off).items(), key=lambda kv: kv[1]):
        flag = "  TOO CLOSE" if g < MIN_GAP else ""
        bad += g < MIN_GAP
        print("  %-12s / %-12s %4d%s" % (names[p], names[q], g, flag))
    print("%d pair(s) closer than %d tiles" % (bad, MIN_GAP))

    # preview: 4 px per tile over the atlas's bounding box, land bright, the map's other tiles dim, sea dark blue
    every = [(x + off[m][0], y + off[m][1], m, t in land[m]) for m in MAPS for t in tiles[m] for x, y in [t]]
    x0, x1 = min(e[0] for e in every) - 2, max(e[0] for e in every) + 2
    y0, y1 = min(e[1] for e in every) - 2, max(e[1] for e in every) + 2
    P = 4
    W, H = (x1 - x0 + 1) * P, (y1 - y0 + 1) * P
    img = bytearray([20, 35, 60, 255] * W * H)
    for drawn_land in (False, True):     # land over any other map's ocean tiles
        for x, y, m, is_land in every:
            if is_land != drawn_land:
                continue
            c = COLOURS[m] if is_land else tuple(v // 4 + 20 for v in COLOURS[m])
            for py in range(P):
                i = (((y - y0) * P + py) * W + (x - x0) * P) * 4
                img[i:i + P * 4] = bytes(list(c) + [255]) * P
    os.makedirs(a.out_dir, exist_ok=True)
    w.png(os.path.join(a.out_dir, "atlas.png"), W, H, img)
    json.dump({str(m): off[m] for m in MAPS}, open(os.path.join(a.out_dir, "atlas.json"), "w"), indent=1)
    print("\natlas %d x %d tiles; wrote atlas.png and atlas.json to %s" % (x1 - x0 + 1, y1 - y0 + 1, a.out_dir))


if __name__ == "__main__":
    main()
