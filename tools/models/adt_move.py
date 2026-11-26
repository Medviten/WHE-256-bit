#!/usr/bin/env python3
"""Copy 3.3.5a ADT tiles to another map and/or place on the tile grid.

  python -I adt_move.py IN_DIR SRC_NAME OUT_DIR DST_NAME DCOL DROW [UID_OFFSET]

Reads IN_DIR/SRC_NAME_<col>_<row>.adt and writes OUT_DIR/DST_NAME_<col+DCOL>_<row+DROW>.adt. A tile is 533.33 yards;
DCOL moves it along world Y (columns run west to east, so +1 = 533.33 yards east, Y down), DROW along world X (+1 =
south, X down). Shifted: each MCNK's position (world X, Y, height) and the doodad (MDDF) and WMO (MODF) placements and
WMO extents, which are in placement coordinates (17066.67 - Y, height, 17066.67 - X). Unique ids of placements get
UID_OFFSET (default 0x20000000) added, as the client draws one object per unique id on a map and the target map's own
tiles use theirs. Heights, textures, water and area ids are kept (adt_set_area.py changes areas). The target map's WDT
must list the new tiles. Made to place Map 1469's Maelstrom (MaelstromShaman_28..32_28..32) on Kalimdor."""
import glob, os, re, struct, sys

TILE = 1600.0 / 3


def move(data, dcol, drow, uid_offset):
    d = bytearray(data)
    dx, dy = -drow * TILE, -dcol * TILE        # world X / Y change
    i = 0
    while i + 8 <= len(d):
        tag, n = bytes(d[i:i + 4]), struct.unpack_from("<I", d, i + 4)[0]
        body = i + 8
        if tag == b"KNCM":
            x, y, z = struct.unpack_from("<3f", d, body + 0x68)
            struct.pack_into("<3f", d, body + 0x68, x + dx, y + dy, z)
        elif tag == b"FDDM":
            for e in range(body, body + n - 35, 36):
                uid, px, py, pz = struct.unpack_from("<I3f", d, e + 4)
                struct.pack_into("<I3f", d, e + 4, (uid + uid_offset) & 0xFFFFFFFF, px - dy, py, pz - dx)
        elif tag == b"FDOM":
            for e in range(body, body + n - 63, 64):
                uid, px, py, pz = struct.unpack_from("<I3f", d, e + 4)
                struct.pack_into("<I3f", d, e + 4, (uid + uid_offset) & 0xFFFFFFFF, px - dy, py, pz - dx)
                for o in (e + 32, e + 44):
                    ex, ey, ez = struct.unpack_from("<3f", d, o)
                    struct.pack_into("<3f", d, o, ex - dy, ey, ez - dx)
        i += 8 + n
    return bytes(d)


def main():
    if len(sys.argv) not in (7, 8):
        sys.exit(__doc__)
    src, sname, dst, dname, dcol, drow = sys.argv[1:7]
    dcol, drow = int(dcol), int(drow)
    uid_offset = int(sys.argv[7], 0) if len(sys.argv) == 8 else 0x20000000
    os.makedirs(dst, exist_ok=True)
    n = 0
    for p in sorted(glob.glob(os.path.join(src, sname + "_*_*.adt"))):
        m = re.search(r"_(\d+)_(\d+)\.adt$", p, re.I)
        col, row = int(m.group(1)) + dcol, int(m.group(2)) + drow
        assert 0 <= col < 64 and 0 <= row < 64, p
        out = move(open(p, "rb").read(), dcol, drow, uid_offset)
        # self-check: the first chunk's corner sits on the new tile's corner
        k = out.find(b"KNCM")
        x, y = struct.unpack_from("<2f", out, k + 8 + 0x68)
        assert abs(x - (32 - row) * TILE) < 1 and abs(y - (32 - col) * TILE) < 1, (p, x, y)
        with open(os.path.join(dst, "%s_%d_%d.adt" % (dname, col, row)), "wb") as f:
            f.write(out)
        n += 1
    print("moved %d tiles to %s (%+d columns, %+d rows)" % (n, dst, dcol, drow))


if __name__ == "__main__":
    main()
