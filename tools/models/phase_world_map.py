#!/usr/bin/env python3
"""A phase world's World map art (F-149's World map with the phase's own Eastern Kingdoms and Kalimdor) and its
continent highlights, for the client's phase world maps (WHE F-153/F-161).

  python -I phase_world_map.py SUFFIX PHASE_PATCH [--source-world DIR] [--common-modpak DIR] [--sql FILE]
                               [--wdt-dir DIR] [--preview PNG]

SUFFIX names the phase (its continent maps are Azeroth<SUFFIX> and Kalimdor<SUFFIX>, "Turtle"); PHASE_PATCH is the
WHE-common folder with its swap maps (World/Maps/Azeroth<SUFFIX>/Azeroth<SUFFIX>.wdt). SOURCES says where the phase's
own World map art is and how it places the continents.

- World<SUFFIX>1..12 (only the tiles that change; F-149's WorldMapFrame.lua shows World's elsewhere): F-149's World
  art with the Eastern Kingdoms and Kalimdor replaced by the phase's own World map's drawing of them, as
  retail_world_map.paste_oa does with Open Azeroth's: the land of either, the shelf round it and the phase art's label,
  moved from its placement to F-149's, blended in over a few pixels. The other continents stay F-149's.
- <Continent><SUFFIX>Highlight: the gold coast line F-149 draws (retail_world_map.highlight) round the new art's land,
  counting the swap map's tiles as the continent's too.

Written into COMMON_MODPAK (WHE-common's F-149 modpak), as the art matches F-149's World map and placement. The client
returns SUFFIX as GetMapInfo's 5th value while that phase's continent maps are shown."""
import argparse, os, re, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retail_world_map import (CONTINENTS, OA_PASTE, decode, is_gold, owners, highlight, paste_oa, wdt_tiles,  # noqa: E402
                              world_to_pixel, png, _write_tile, _write_highlight)

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(HERE, "..", "..", "..", "References")
# phase -> (its World map's tiles, its land test, {map: (the art's placement as WorldMapContinent's offset x, offset y,
# scale; its label's rectangle in that art; the label's rectangle in F-149's art, covered; the rectangle of F-149's art
# replaced, inside the art's parchment)}). Turtle: the 3.3.5 port's World art (vanilla's layout). Neither Turtle
# 1.18.1's WorldMapContinent offsets nor the port's (stock) place it on F-149's continents, so the placements are a fit:
# the scale and offset that best overlay its land on F-149's (2026-12-17, both ways ~77-85% of land pixels matched)
SOURCES = {"Turtle": (os.path.join(REFS, "TurtleWoW", "TurtleWow-3.3.5", "Work", "Interface", "WorldMap", "world"),
                      lambda r, g, b: r - g > 40 and r - b > 60,   # its sea is yellow-green: is_land takes it too
                      {0: ((16.38898, -4.16315, 0.73067), (630, 362, 828, 408), (770, 238, 940, 292),
                           (773, 185, 945, 478)),
                       1: ((-18.37116, 2.47479, 0.75690), (105, 305, 340, 335), (78, 315, 272, 350),
                           (72, 190, 300, 525))})}
NAMES = {0: "Azeroth", 1: "Kalimdor"}


def read_placement(sql):
    """{map: (offset x, offset y, scale, (left, right, top, bottom))} from F-149's worldmapcontinent SQL."""
    text = open(sql, encoding="utf8").read()
    out = {}
    num = r"(-?[\d.]+)"
    for m in re.finditer(r"`left_boundary` = (\d+), `right_boundary` = (\d+), `top_boundary` = (\d+), `bottom_boundary` = "
                         r"(\d+), `continent_offset_x` = %s, `continent_offset_y` = %s, `scale` = %s.*?WHERE `map_id` = (\d+)"
                         % (num, num, num), text):
        L, R, T, B, ox, oy, sc, mp = m.groups()
        out[int(mp)] = (float(ox), float(oy), float(sc), (int(L), int(R), int(T), int(B)))
    for block in text.split("INSERT INTO `worldmapcontinent` SET")[1:]:
        v = dict(re.findall(r"`(\w+)` = (-?[\d.]+)", block.split(";")[0]))
        out[int(v["map_id"])] = (float(v["continent_offset_x"]), float(v["continent_offset_y"]), float(v["scale"]),
                                 (int(v["left_boundary"]), int(v["right_boundary"]), int(v["top_boundary"]),
                                  int(v["bottom_boundary"])))
    assert 0 in out and 1 in out, "no Eastern Kingdoms / Kalimdor placement in " + sql
    return out


def load_tiles(folder, name):
    """1024 x 768 RGBA of the map tiles <name>1..12."""
    canvas = bytearray(1024 * 768 * 4)
    for i in range(12):
        w, h, px = decode(os.path.join(folder, f"{name}{i + 1}.blp"))
        for y in range(256):
            k = ((i // 4 * 256 + y) * 1024 + i % 4 * 256) * 4
            canvas[k:k + 1024] = px[y * w * 4:y * w * 4 + 1024]
    return canvas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("suffix", choices=sorted(SOURCES))
    p.add_argument("phase_patch")
    p.add_argument("--common-modpak", default=os.path.join(HERE, "..", "..", "..", "WHE-common", "modpaks",
                                                           "F-149_retail-world-map"))
    p.add_argument("--sql", default=os.path.join(HERE, "..", "..", "modpaks", "F-149_retail-world-map", "dbc",
                                                 "[F-149]_worldmapcontinent.sql"))
    p.add_argument("--wdt-dir", default="D:/wow-scratch/retail-worldmap/wdt",
                   help="the continents' WDTs, as retail_world_map.py's WDT_DIR")
    p.add_argument("--preview")
    a = p.parse_args()
    wm = os.path.join(a.common_modpak, "Interface", "WorldMap")
    place = read_placement(a.sql)
    world = load_tiles(os.path.join(wm, "World"), "World")
    before = bytes(world)
    src_dir, src_land, conts = SOURCES[a.suffix]
    src = load_tiles(src_dir, "World")
    for m, (src_place, src_label, label, area) in conts.items():
        holes = OA_PASTE[m][2]   # the neighbours F-149 keeps out of Open Azeroth's paste (the Dragon Isles, Khaz Algar)
        paste_oa(world, src, src_place, place[m][:3], area, holes, src_label, label, land=is_gold, oa_land=src_land)

    tiles = {}
    for m, (name, wdt) in CONTINENTS.items():
        if m not in place:
            continue
        x0, x1, y0, y1 = place[m][3]
        found = wdt_tiles(os.path.join(a.wdt_dir, wdt))
        swap = os.path.join(a.phase_patch, "World", "Maps", name + a.suffix, name + a.suffix + ".wdt")
        if m in conts and os.path.isfile(swap):   # the swap map's tiles are the continent's too
            found |= wdt_tiles(swap)
        tiles[m] = {(x, y) for x, y in found if x0 <= x <= x1 and y0 <= y <= y1}
    order = list(tiles)
    own = owners(world, [(tiles[m], *place[m][:3]) for m in order])
    jobs, lights = [], {}
    for m in conts:
        name = NAMES[m] + a.suffix
        lights[m] = highlight(bytes(v == order.index(m) + 1 for v in own), place[m][3], *place[m][:3])
        os.makedirs(os.path.join(wm, name), exist_ok=True)
        jobs.append((os.path.join(wm, name, f"{name}Highlight.blp"), lights[m]))
    folder = os.path.join(wm, "World" + a.suffix)
    os.makedirs(folder, exist_ok=True)
    for i in range(12):   # tiles left from an earlier run with other art would show instead of World's
        stale = os.path.join(folder, f"World{a.suffix}{i + 1}.blp")
        if os.path.isfile(stale):
            os.remove(stale)
    for i in range(12):
        tx, ty = i % 4 * 256, i // 4 * 256
        rows = [slice(((ty + y) * 1024 + tx) * 4, ((ty + y) * 1024 + tx + 256) * 4) for y in range(256)]
        px = b"".join(bytes(world[r]) for r in rows)
        if px != b"".join(before[r] for r in rows):
            jobs.append((os.path.join(folder, f"World{a.suffix}{i + 1}.blp"), px))
    with Pool() as pool:
        pool.map(_write_tile, [j for j in jobs if "Highlight" not in j[0]])
        pool.map(_write_highlight, [j for j in jobs if "Highlight" in j[0]])
    print(f"written: {[os.path.basename(j[0]) for j in jobs]}")
    if a.preview:
        prev = bytearray(world)
        for m in conts:
            ox, oy, sc, (bl, br, bt, bb) = place[m]
            x0, y0 = world_to_pixel(ox, oy, sc, bl, bt)
            x1, y1 = world_to_pixel(ox, oy, sc, br + 1, bb + 1)
            tw, th = br - bl + 1, bb - bt + 1
            tcx, tcy = (tw / th, 1.0) if th >= tw else (1.0, th / tw)
            for y in range(max(0, int(y0)), min(668, int(y1))):
                for x in range(max(0, int(x0)), min(1002, int(x1))):
                    u, v = int((x - x0) / (x1 - x0) * tcx * 512), int((y - y0) / (y1 - y0) * tcy * 512)
                    s, k = (v * 512 + u) * 4, (y * 1024 + x) * 4
                    if 0 <= u < 512 and 0 <= v < 512 and lights[m][s + 3]:
                        for c in range(3):
                            prev[k + c] = min(255, prev[k + c] + lights[m][s + c])
        png(a.preview, 1024, 768, prev)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
