#!/usr/bin/env python3
"""Write a map's WDT and WDL for tiles added to it or replaced in it (another map's tiles copied in by adt_move.py).

  python -I map_add_tiles.py BASE_DIR TILE_DIR [--check]

BASE_DIR holds the map's own <Name>.wdt and <Name>.wdl; TILE_DIR the tiles that change (<Name>_<x>_<y>.adt). Writes
TILE_DIR/<Name>.wdt: the base WDT with every tile of TILE_DIR marked present (MAIN flag 1), so the client loads tiles
the map didn't have; and TILE_DIR/<Name>.wdl: the base WDL with those tiles' low-detail heights (MARE: the 17 x 17
chunk-corner heights and 16 x 16 chunk-centre heights) taken from the tiles, so the distant horizon (CMapLowDetail)
draws the new terrain, not the old. Their low-detail holes (MAHO) are dropped. The WDT header (MPHD flags) stays the
base map's: copied tiles must agree with it (big alpha 0x4, vertex colours 0x2).

--check compares the heights computed from BASE_DIR's own tiles with its WDL instead (the reading order self-test)."""
import argparse, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdl_fill import area_blocks, chunks  # noqa: E402


def mare(adt):
    """The tile's low-detail heights from its MCNK outer vertices: 545 int16 (17 x 17 corners, 16 x 16 centres)."""
    grid = [[0.0] * 129 for _ in range(129)]
    for tag, at, _ in chunks(adt):     # top-level chunks only: a name inside another chunk can spell "KNCM"
        if tag != "MCNK":
            continue
        ix, iy = struct.unpack_from("<II", adt, at + 12)
        base = struct.unpack_from("<f", adt, at + 8 + 0x70)[0]
        v = at + struct.unpack_from("<I", adt, at + 8 + 0x14)[0]   # ofsHeight, from the MCNK chunk's start
        assert adt[v:v + 4] == b"TVCM"
        heights = struct.unpack_from("<145f", adt, v + 8)
        for r in range(9):
            for c in range(9):
                grid[iy * 8 + r][ix * 8 + c] = base + heights[r * 17 + c]
    clamp = lambda h: max(-32768, min(32767, int(round(h))))
    return ([clamp(grid[r * 8][c * 8]) for r in range(17) for c in range(17)] +
            [clamp(grid[r * 8 + 4][c * 8 + 4]) for r in range(16) for c in range(16)])


def tiles(folder, name):
    for f in os.listdir(folder):
        m = re.fullmatch(re.escape(name) + r"_(\d+)_(\d+)\.adt", f, re.I)
        if m:
            yield int(m.group(1)), int(m.group(2)), os.path.join(folder, f)


def find(folder, ext):
    return next(os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(ext))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base_dir")
    ap.add_argument("tile_dir", nargs="?")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    wdt_path, wdl_path = find(a.base_dir, ".wdt"), find(a.base_dir, ".wdl")
    name = os.path.splitext(os.path.basename(wdt_path))[0]
    wdl = open(wdl_path, "rb").read()
    maof_at = next(at for tag, at, _ in chunks(wdl) if tag == "MAOF")
    blocks = area_blocks(wdl, struct.unpack_from("<4096I", wdl, maof_at + 8))

    if a.check:
        worst = 0
        for x, y, p in tiles(a.base_dir, name):
            have = struct.unpack_from("<545h", blocks[y * 64 + x], 8)
            worst = max(worst, max(abs(h - w) for h, w in zip(mare(open(p, "rb").read()), have)))
        print("largest difference from the WDL: %d" % worst)
        assert worst <= 1, "the MARE reading order doesn't match the client's"
        return

    wdt = bytearray(open(wdt_path, "rb").read())
    main_at = wdt.find(b"NIAM") + 8
    added = 0
    for x, y, p in tiles(a.tile_dir, name):
        flags = struct.unpack_from("<I", wdt, main_at + (y * 64 + x) * 8)[0]
        added += not flags & 1
        struct.pack_into("<I", wdt, main_at + (y * 64 + x) * 8, flags | 1)
        blocks[y * 64 + x] = b"ERAM" + struct.pack("<I", 545 * 2) + struct.pack("<545h", *mare(open(p, "rb").read()))
    head = wdl[:maof_at]
    at = len(head) + 8 + 4096 * 4
    offsets, body = [], bytearray()
    for i in range(4096):
        offsets.append(at + len(body) if i in blocks else 0)
        body += blocks.get(i, b"")
    open(os.path.join(a.tile_dir, os.path.basename(wdt_path)), "wb").write(wdt)
    open(os.path.join(a.tile_dir, os.path.basename(wdl_path)), "wb").write(
        head + b"FOAM" + struct.pack("<I", 4096 * 4) + struct.pack("<4096I", *offsets) + bytes(body))
    print("%s: %d tiles added, the others' low-detail heights replaced" % (name, added))


if __name__ == "__main__":
    main()
