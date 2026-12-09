#!/usr/bin/env python3
"""Harandar (F-162) on the Eastern Kingdoms: its island moved from map 2694 onto Azeroth, east of Eversong Woods.

  python -I harandar_ek.py CLIENT_DATA HARANDAR_PATCH OUT [--work DIR]

CLIENT_DATA: the client's Data folder (Open Azeroth's Azeroth WDT, WDL, continent map art and .zmp are read from its
patches, the realm-tagged ones left out, so a deployed F-162 isn't read back). HARANDAR_PATCH: WHE-common's
patch-Harandar.MPQ folder (map 2694's converted tiles and minimap). OUT: WHE-common's modpaks/F-162_harandar, laid
out as a patch (deploy-dbc.sh copies it into the realm patch). Writes:

- World/Maps/Azeroth: the island's tiles (Harandar columns 25..38, rows 23..37: the zone map's land and its ocean
  ring; the rest of map 2694 is flat filler and a dev area) moved by DCOL, DROW (adt_move.py, unique ids + UID), and
  Azeroth's WDT and WDL with them (map_add_tiles.py). They replace Open Azeroth's filler ocean there.
- textures/Minimap/Azeroth: their minimap tiles under the new names (the client loads plain-named tiles before
  md5translate.trs's, wowdecomp MinimapFrame.cpp).
- Interface/WorldMap/Azeroth/Azeroth1..12: Open Azeroth's continent map with Harandar's zone map art painted where the
  island lies, cut to its land (the tiles' chunks above sea level, the coast feathered); Interface/WorldMap/Azeroth.zmp
  with Harandar's zone (15355) on its cells, so the continent map hovers and clicks it; and
  Interface/WorldMap/Harandar/HarandarHighlight.blp, the island's land as the hover highlight, laid out as
  Script_UpdateMapHighlight draws it over the zone map's rectangle (retail_world_map.zone_texture_rows).

The zone map's WorldMapArea row moves with the tiles: retail_map_overlays.py ... --map 0 --retail-map 2694
--shift 25 -15. Areas: retail_zones_port.py ... OUT/World/Maps/Azeroth ... --map 0."""
import argparse, os, shutil, subprocess, sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "races"))
from adt_move import move  # noqa: E402
from maghar_modern_prep import crop_scale, write_blp  # noqa: E402
from mop_map_port import chunks  # noqa: E402
from retail_world_map import box_blur, decode, scaled_1002, write_tiles, zone_texture_rows  # noqa: E402
from seamless_seas import ClientData  # noqa: E402

TILE = 1600.0 / 3
CHUNK = TILE / 16
COLS, ROWS = range(25, 39), range(23, 38)   # the island's block on map 2694
DCOL, DROW = 25, -15                        # east of Eversong Woods (approved 2026-12-09)
UID = 0x30000000                            # Harandar's unique ids go up to 0x43557fb
ZONE = 15355
# WorldMapArea 2413 (Harandar's zone map) on retail's map 2694: (left, right, top, bottom) in world Y, Y, X, X
ZONE_BOUNDS = (3579.17, -3993.75, 2527.08, -2520.83)
EK_CONTINENT = (18171.97, -22569.21, 11176.34, -15973.34)   # WorldMapArea 14 (Open Azeroth keeps stock's)
SEA_LEVEL = 1.0                             # a chunk whose ground is higher is land on the continent map


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("client_data")
    p.add_argument("harandar_patch")
    p.add_argument("out")
    p.add_argument("--work", default="D:/wow-scratch/harandar-ek")
    a = p.parse_args()
    client = ClientData(a.client_data, "none")
    src = os.path.join(a.harandar_patch, "World", "Maps", "Harandar")
    maps = os.path.join(a.out, "World", "Maps", "Azeroth")
    base = os.path.join(a.work, "base")
    for d in (maps, base):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)

    # tiles, WDT and WDL
    moved = 0
    for c in COLS:
        for r in ROWS:
            f = os.path.join(src, f"Harandar_{c}_{r}.adt")
            if os.path.exists(f):
                with open(f, "rb") as fh:
                    data = move(fh.read(), DCOL, DROW, UID)
                with open(os.path.join(maps, f"Azeroth_{c + DCOL}_{r + DROW}.adt"), "wb") as fh:
                    fh.write(data)
                moved += 1
    for ext in ("wdt", "wdl"):
        with open(os.path.join(base, f"Azeroth.{ext}"), "wb") as fh:
            fh.write(client.read(f"World\\Maps\\Azeroth\\Azeroth.{ext}"))
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "map_add_tiles.py"), base, maps], check=True)

    # minimaps
    mini_src = os.path.join(a.harandar_patch, "Textures", "Minimap", "Harandar")
    mini = os.path.join(a.out, "textures", "Minimap", "Azeroth")
    shutil.rmtree(mini, ignore_errors=True)
    os.makedirs(mini)
    minis = 0
    for c in COLS:
        for r in ROWS:
            f = os.path.join(mini_src, f"map{c}_{r:02d}.blp")
            if os.path.exists(f):
                shutil.copyfile(f, os.path.join(mini, f"map{c + DCOL}_{r + DROW:02d}.blp"))
                minis += 1

    # the island's land, chunk by chunk, in world coordinates of its new place
    land = [(x, y) for area, x, y, z, wet in chunks(maps) if z > SEA_LEVEL]
    zone_cells = {(x, y) for area, x, y, z, wet in chunks(maps) if area}
    dx, dy = -DROW * TILE, -DCOL * TILE
    zl, zr, zt, zb = ZONE_BOUNDS[0] + dy, ZONE_BOUNDS[1] + dy, ZONE_BOUNDS[2] + dx, ZONE_BOUNDS[3] + dx
    cl, cr, ct, cb = EK_CONTINENT

    def mask(width, height, left, right, top, bottom, feather):
        """width x height floats, 1 on land (a chunk is CHUNK yards square round its centre x, y), the edge blurred"""
        m = [0.0] * (width * height)
        for x, y in land:
            i0 = (left - (y + CHUNK / 2)) / (left - right) * width
            i1 = (left - (y - CHUNK / 2)) / (left - right) * width
            j0 = (top - (x + CHUNK / 2)) / (top - bottom) * height
            j1 = (top - (x - CHUNK / 2)) / (top - bottom) * height
            for j in range(max(0, int(j0)), min(height, int(j1) + 1)):
                for i in range(max(0, int(i0)), min(width, int(i1) + 1)):
                    m[j * width + i] = 1.0
        return box_blur(m, width, height, feather) if feather else m

    # continent art: the zone art scaled into the island's rectangle on the 1002 x 668 continent map, cut to its land
    canvas = bytearray(1024 * 768 * 4)
    for i in range(12):
        w, h, px = decode_file(client, f"Interface\\WorldMap\\Azeroth\\Azeroth{i + 1}.blp", a.work)
        tx, ty = i % 4 * 256, i // 4 * 256
        for y in range(h):
            canvas[((ty + y) * 1024 + tx) * 4:((ty + y) * 1024 + tx + w) * 4] = px[y * w * 4:(y + 1) * w * 4]
    zone_art = bytearray(1002 * 668 * 4)
    for i in range(12):
        w, h, px = decode(os.path.join(a.harandar_patch, "Interface", "WorldMap", "Harandar", f"Harandar{i + 1}.blp"))
        tx, ty = i % 4 * 256, i // 4 * 256
        for y in range(min(h, 668 - ty)):
            n = min(w, 1002 - tx)
            zone_art[((ty + y) * 1002 + tx) * 4:((ty + y) * 1002 + tx + n) * 4] = px[y * w * 4:y * w * 4 + n * 4]
    x0 = (cl - zl) / (cl - cr) * 1002
    x1 = (cl - zr) / (cl - cr) * 1002
    y0 = (ct - zt) / (ct - cb) * 668
    y1 = (ct - zb) / (ct - cb) * 668
    rw, rh = round(x1) - round(x0), round(y1) - round(y0)
    small = crop_scale(zone_art, 1002, 0, 0, 1002, 668, rw, rh)
    m = mask(rw, rh, zl, zr, zt, zb, 1)
    for j in range(rh):
        for i in range(rw):
            k = m[j * rw + i]
            if k <= 0:
                continue
            o = ((round(y0) + j) * 1024 + round(x0) + i) * 4
            s = (j * rw + i) * 4
            for c in range(3):
                canvas[o + c] = round(canvas[o + c] * (1 - k) + small[s + c] * k)
    with Pool() as pool:
        write_tiles(canvas, os.path.join(a.out, "Interface", "WorldMap", "Azeroth"), "Azeroth", pool)

    # highlight: the land over the zone rectangle's width, the top part of the height the client shows
    rows_shown = int(512 * zone_texture_rows(zl - zr, zt - zb))
    hm = mask(512, rows_shown, zl, zr, zt, zb, 2)
    tex = bytearray(512 * 512 * 4)
    for s, v in enumerate(hm):
        if v > 0:
            tex[s * 4:s * 4 + 4] = bytes((round(110 * v), round(95 * v), round(60 * v), 255))
    hl = os.path.join(a.out, "Interface", "WorldMap", "Harandar")
    os.makedirs(hl, exist_ok=True)
    write_blp(os.path.join(hl, "HarandarHighlight.blp"), 512, 512, tex)

    # .zmp: 128 x 128 area ids over the whole map, half a tile a cell (rows by world x, columns by world y)
    zmp = bytearray(client.read("Interface\\WorldMap\\Azeroth.zmp"))
    assert len(zmp) == 128 * 128 * 4
    cells = set()
    for x, y in zone_cells:
        gy, gx = int((0.5 - x / (64 * TILE)) * 128), int((0.5 - y / (64 * TILE)) * 128)
        if 0 <= gx < 128 and 0 <= gy < 128:
            cells.add((gy, gx))
    for gy, gx in cells:
        zmp[(gy * 128 + gx) * 4:(gy * 128 + gx + 1) * 4] = ZONE.to_bytes(4, "little")
    with open(os.path.join(a.out, "Interface", "WorldMap", "Azeroth.zmp"), "wb") as fh:
        fh.write(zmp)
    print(f"{moved} tiles, {minis} minimaps, {len(land)} land chunks; continent art rectangle "
          f"{round(x0)},{round(y0)} {rw} x {rh}; {len(cells)} .zmp cells")


def decode_file(client, name, work):
    path = os.path.join(work, os.path.basename(name.replace("\\", "/")))
    with open(path, "wb") as fh:
        fh.write(client.read(name))
    return decode(path)


if __name__ == "__main__":
    main()
