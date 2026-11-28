#!/usr/bin/env python3
"""Write a terrain swap map's WDT: the tiles it has, for the client's terrain swap (F-152) to know which of the base
map's tiles to replace.

  python -I swap_wdt.py TILE_DIR BASE_WDT

TILE_DIR holds <Name>_<x>_<y>.adt (cata_adt_to_wotlk.py output); writes TILE_DIR/<Name>.wdt with the base map's
WDT header (MPHD: its flags, e.g. big alpha 0x4, which the swap tiles need as the base map's tiles do) and a MAIN whose
flag 1 marks each tile the folder has."""
import os, re, struct, sys


def chunk(tag, data):
    return tag[::-1] + struct.pack("<I", len(data)) + data


def main():
    tile_dir, base_wdt = sys.argv[1], sys.argv[2]
    base = open(base_wdt, "rb").read()
    i = base.find(b"DHPM")
    mphd = base[i + 8:i + 8 + struct.unpack_from("<I", base, i + 4)[0]]
    name = os.path.basename(os.path.normpath(tile_dir))
    main_ = bytearray(64 * 64 * 8)
    n = 0
    for f in os.listdir(tile_dir):
        m = re.fullmatch(re.escape(name) + r"_(\d+)_(\d+)\.adt", f, re.I)
        if m:
            x, y = int(m.group(1)), int(m.group(2))
            struct.pack_into("<II", main_, (y * 64 + x) * 8, 1, 0)
            n += 1
    out = os.path.join(tile_dir, name + ".wdt")
    open(out, "wb").write(chunk(b"MVER", struct.pack("<I", 18)) + chunk(b"MPHD", mphd) + chunk(b"MAIN", bytes(main_)))
    print(f"{out}: {n} tiles, MPHD flags {struct.unpack_from('<I', mphd)[0]:#x}")


if __name__ == "__main__":
    main()
