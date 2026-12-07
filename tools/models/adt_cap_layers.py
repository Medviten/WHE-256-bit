#!/usr/bin/env python3
"""Cut 3.3.5a ADT chunks down to 4 texture layers in place (tiles converted by cata_adt_to_wotlk.py before it did so).

  python -I adt_cap_layers.py FOLDER_OR_ADT...

Retail tiles (Midnight's Harandar, Forever's Zephras Isle) paint up to 7 layers a chunk; 3.3.5a's terrain code keeps
them in 4-slot arrays, so such a chunk overwrites memory and the client dies without a crash log (teleporting to
Zephras Isle). cata_adt_to_wotlk.cap_layers picks the base layer and the 3 upper layers covering the most ground; the
other MCLY entries are cut, the MCNK's size and later header offsets, MCIN and MHDR moved back to match. MCAL is
untouched (each entry names its own alpha offset). Tiles without such chunks are left as they are. Safe to rerun."""
import bisect, glob, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cata_adt_to_wotlk import cap_layers  # noqa: E402
from adt_strip_empty_mcsh import MCNK_OFFSETS  # noqa: E402


def fix(d):
    d = bytearray(d)
    mhdr = 20
    mcin = mhdr + struct.unpack_from("<I", d, mhdr + 4)[0] + 8
    cuts = []  # (absolute position, length) of the cut MCLY entries
    for k in range(256):
        off = struct.unpack_from("<I", d, mcin + k * 16)[0]
        hdr = off + 8
        n = struct.unpack_from("<I", d, hdr + 3 * 4)[0]
        if n <= 4:
            continue
        ly = struct.unpack_from("<I", d, hdr + 7 * 4)[0]
        al, al_size = struct.unpack_from("<II", d, hdr + 9 * 4)
        mcal = bytes(d[off + al + 8:off + al + al_size])
        kept = cap_layers(d[off + ly + 8:off + ly + 8 + 16 * n], mcal)
        d[off + ly + 8:off + ly + 8 + 64] = kept
        cut = 16 * (n - 4)
        cuts.append((off + ly + 8 + 64, cut))
        for f in MCNK_OFFSETS:
            v = struct.unpack_from("<I", d, hdr + f * 4)[0]
            if v > ly:
                struct.pack_into("<I", d, hdr + f * 4, v - cut)
        struct.pack_into("<I", d, hdr + 3 * 4, 4)
        struct.pack_into("<I", d, off + ly + 4, 64)
        struct.pack_into("<I", d, off + 4, struct.unpack_from("<I", d, off + 4)[0] - cut)
    if not cuts:
        return None
    starts, before = [c[0] for c in cuts], [0]
    for _, n in cuts:
        before.append(before[-1] + n)
    shift = lambda pos: pos - before[bisect.bisect_left(starts, pos)]  # noqa: E731
    for k in range(256):
        off, size = struct.unpack_from("<II", d, mcin + k * 16)
        struct.pack_into("<II", d, mcin + k * 16, shift(off), shift(off + size) - shift(off))
    base = mhdr + 8
    for f in range(1, 12):
        v = struct.unpack_from("<I", d, base + f * 4)[0]
        if v:
            struct.pack_into("<I", d, base + f * 4, shift(base + v) - base)
    for pos, n in reversed(cuts):
        del d[pos:pos + n]
    return bytes(d), len(cuts)


def check(d):
    """Every MCIN entry lands on an MCNK whose size matches, its header's chunks are where it says, 4 layers at most."""
    mcin = 20 + struct.unpack_from("<I", d, 24)[0] + 8
    for k in range(256):
        off, size = struct.unpack_from("<II", d, mcin + k * 16)
        assert d[off:off + 4] == b"KNCM" and struct.unpack_from("<I", d, off + 4)[0] + 8 == size, k
        hdr = off + 8
        assert struct.unpack_from("<I", d, hdr + 12)[0] <= 4, k
        for f, tag in ((5, b"TVCM"), (6, b"RNCM"), (7, b"YLCM"), (8, b"FRCM"), (9, b"LACM")):
            o = struct.unpack_from("<I", d, hdr + f * 4)[0]
            assert d[off + o:off + o + 4] == tag, (k, f)


def main():
    files = []
    for a in sys.argv[1:]:
        files += sorted(glob.glob(os.path.join(a, "*.adt"))) if os.path.isdir(a) else [a]
    fixed = chunks = 0
    for path in files:
        out = fix(open(path, "rb").read())
        if out:
            check(out[0])
            open(path, "wb").write(out[0])
            fixed += 1
            chunks += out[1]
    print(f"{fixed} of {len(files)} tiles had chunks over 4 layers ({chunks} chunks); cut to 4")


if __name__ == "__main__":
    main()
