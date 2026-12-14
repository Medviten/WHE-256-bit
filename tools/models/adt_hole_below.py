#!/usr/bin/env python3
"""Turn 3.3.5a ADT chunks that lie wholly below a height into terrain holes (all 16 low-res hole bits).

  python -I adt_hole_below.py [--below 5] ADT...

Made for Zephras Isle (F-157): Forever's tiles put the floating island on an untextured filler floor at 0-1.6 yards,
which Forever's sky hides; holed, the island floats over the ocean adt_fill_ocean.py gives every chunk (the liquid
is kept, so the water shows where the floor was), and swap_server_maps.py's grids have no ground there. Chunks
where the island's slopes meet the floor keep their terrain. Writes in place; safe to rerun."""
import argparse, struct


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        yield bytes(d[i:i + 4]), i, struct.unpack_from("<I", d, i + 4)[0]
        i += 8 + struct.unpack_from("<I", d, i + 4)[0]


def hole_below(path, below):
    d = bytearray(open(path, "rb").read())
    n = 0
    for tag, o, _ in chunks(d):
        if tag != b"KNCM":
            continue
        h = o + 8
        base = struct.unpack_from("<f", d, h + 0x70)[0]
        mcvt = h + struct.unpack_from("<I", d, h + 0x14)[0]      # MCVT chunk offset (from the MCNK chunk's start) + 8
        heights = struct.unpack_from("<145f", d, mcvt)
        if base + max(heights) < below:
            struct.pack_into("<I", d, h + 0x3C, 0xFFFF)
            n += 1
    open(path, "wb").write(d)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adts", nargs="+")
    ap.add_argument("--below", type=float, default=5.0)
    a = ap.parse_args()
    total = sum(hole_below(p, a.below) for p in a.adts)
    print("holed %d chunks below %.1f in %d tiles" % (total, a.below, len(a.adts)))


if __name__ == "__main__":
    main()
