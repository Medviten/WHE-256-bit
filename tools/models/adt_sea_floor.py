#!/usr/bin/env python3
"""Turn retail's empty sea and void tiles into sea: a floor under the water, ocean over it, no flight ceiling.

  python -I adt_sea_floor.py [--below 5] [--floor -30] ADT...

Retail leaves its oceans' filler tiles untextured with ground up to 0, the ocean's own height: where a chunk has no
water that ground is a white, walkable plane at sea level (Khaz Algar's, Nazjatar's and Zandalar's filler tiles; the
"mirror"). Harandar floats in a void instead: chunks that are all holes, no water, so on Eastern Kingdoms (F-162) the
sea round it shows the void and the server kills a player under its missing floor. Per tile:
- a chunk that is all holes gets its holes cleared (its ground becomes the sea floor); partly holed chunks (cliff
  edges) keep theirs
- ground below BELOW is lowered to FLOOR (deeper ground stays), its normals pointing up
- every chunk with ground below BELOW and no liquid gets ocean at 0 (adt_fill_ocean.py's flat instance); chunks of
  land high above the sea stay dry, and so do non-void chunks whose ground lies wholly below FLOOR (sunken zones)
- a tile whose ground is all below BELOW loses its flight box (MFBO): retail's sea tiles cap flight at the map's
  edge (Kul Tiras's at 130, the Dragon Isles' at 555), an invisible wall out on the seamless sea
Writes in place; safe to rerun. Then rebuild the server's .map files from the tiles (swap_server_maps.py)."""
import argparse, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adt_fill_ocean import chunks, fill  # noqa: E402

UP = struct.pack("<3b", 0, 0, 127)


def floor_tile(path, below, floor):
    d = bytearray(open(path, "rb").read())
    sea_chunks, high = set(), False
    unholed = lowered = 0
    for t, p, n in chunks(d):
        if t != b"KNCM":
            continue
        h = p + 8
        ix, iy = struct.unpack_from("<2I", d, h + 4)
        void = struct.unpack_from("<H", d, h + 0x3C)[0] == 0xFFFF
        if void:
            struct.pack_into("<H", d, h + 0x3C, 0)
            unholed += 1
        base = struct.unpack_from("<f", d, h + 0x70)[0]
        mcvt = p + struct.unpack_from("<I", d, h + 0x14)[0] + 8
        mcnr = p + struct.unpack_from("<I", d, h + 0x18)[0] + 8
        for i in range(145):
            z = base + struct.unpack_from("<f", d, mcvt + i * 4)[0]
            if floor < z < below:
                struct.pack_into("<f", d, mcvt + i * 4, floor - base)
                d[mcnr + i * 3:mcnr + i * 3 + 3] = UP
                lowered += 1
        heights = [base + v for v in struct.unpack_from("<145f", d, mcvt)]
        # dry ground wholly below the floor is a sunken zone (Nazjatar's basin), not sea floor: ocean over it would
        # put a player down there underwater
        if min(heights) < below and (void or max(heights) >= floor):
            sea_chunks.add(iy * 16 + ix)
        if max(heights) >= below:
            high = True
    mhdr = next(p for t, p, n in chunks(d) if t == b"RDHM") + 8
    no_ceiling = not high and struct.unpack_from("<I", d, mhdr)[0] & 1
    if no_ceiling:
        struct.pack_into("<I", d, mhdr, struct.unpack_from("<I", d, mhdr)[0] & ~1)
    open(path, "wb").write(d)
    filled, _ = fill(path, 0.0, 2, None, only=sea_chunks)
    return unholed, lowered, filled, bool(no_ceiling)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adts", nargs="+")
    ap.add_argument("--below", type=float, default=5.0)
    ap.add_argument("--floor", type=float, default=-30.0)
    a = ap.parse_args()
    assert a.floor < 0 < a.below
    tot = [0, 0, 0, 0]
    for p in a.adts:
        for i, v in enumerate(floor_tile(p, a.below, a.floor)):
            tot[i] += v
    print("%d tiles: %d void chunks floored, %d vertices lowered to %.0f, %d chunks given ocean, %d flight boxes "
          "dropped" % (len(a.adts), tot[0], tot[1], a.floor, tot[2], tot[3]))


if __name__ == "__main__":
    main()
