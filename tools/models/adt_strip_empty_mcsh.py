#!/usr/bin/env python3
"""Remove empty MCSH chunks from 3.3.5a ADTs in place (tiles converted by cata_adt_to_wotlk.py before bb914ff9).

  python -I adt_strip_empty_mcsh.py FOLDER_OR_ADT...

The client points a chunk's shadow map at any MCSH and CMap::QueryShadow reads up to 512 bytes there; an empty one
in a tile's last chunk reads past the file buffer and crashes (F-155, flying over the Dragon Isles); elsewhere it
reads the next chunk's bytes as shadow bits. Each empty MCSH (found through the MCNK header's ofsShadow, sizeShadow
0) is cut; the MCNK's size and later header offsets, MCIN and MHDR are moved back to match, and MCNK flag 1 (has
MCSH) is cleared. Tiles without one are left untouched. Safe to rerun."""
import bisect, glob, os, struct, sys

MCNK_OFFSETS = (5, 6, 7, 8, 9, 11, 22, 24, 29, 30)  # header fields that are offsets from the MCNK's start


def fix(d):
    d = bytearray(d)
    mhdr = 20
    mcin = mhdr + struct.unpack_from("<I", d, mhdr + 4)[0] + 8
    cuts = []  # absolute positions of the 8-byte empty MCSH headers
    for k in range(256):
        off = struct.unpack_from("<I", d, mcin + k * 16)[0]
        hdr = off + 8
        ofs, size = struct.unpack_from("<II", d, hdr + 11 * 4)
        if ofs and not size and d[off + ofs:off + ofs + 8] == b"HSCM" + bytes(4):
            cuts.append(off + ofs)
            for f in MCNK_OFFSETS:
                v = struct.unpack_from("<I", d, hdr + f * 4)[0]
                if v > ofs:
                    struct.pack_into("<I", d, hdr + f * 4, v - 8)
            struct.pack_into("<I", d, hdr + 11 * 4, 0)
            struct.pack_into("<I", d, hdr, struct.unpack_from("<I", d, hdr)[0] & ~1)
            struct.pack_into("<I", d, off + 4, struct.unpack_from("<I", d, off + 4)[0] - 8)
    if not cuts:
        return None
    shift = lambda pos: pos - 8 * bisect.bisect_left(cuts, pos)  # noqa: E731
    for k in range(256):
        off, size = struct.unpack_from("<II", d, mcin + k * 16)
        struct.pack_into("<II", d, mcin + k * 16, shift(off), shift(off + size) - shift(off))
    base = mhdr + 8
    for f in range(1, 12):
        v = struct.unpack_from("<I", d, base + f * 4)[0]
        if v:
            struct.pack_into("<I", d, base + f * 4, shift(base + v) - base)
    for pos in reversed(cuts):
        del d[pos:pos + 8]
    return bytes(d), len(cuts)


def check(d):
    """Every MCIN entry lands on an MCNK whose size matches, and none has an empty MCSH left."""
    mcin = 20 + struct.unpack_from("<I", d, 24)[0] + 8
    for k in range(256):
        off, size = struct.unpack_from("<II", d, mcin + k * 16)
        assert d[off:off + 4] == b"KNCM" and struct.unpack_from("<I", d, off + 4)[0] + 8 == size, k
        ofs, sz = struct.unpack_from("<II", d, off + 8 + 44)
        assert not ofs or sz, k
        for f in (5, 6, 7):  # MCVT, MCNR, MCLY still where the header says
            o = struct.unpack_from("<I", d, off + 8 + f * 4)[0]
            assert d[off + o:off + o + 4] in (b"TVCM", b"RNCM", b"YLCM"), (k, f)


def main():
    files = []
    for a in sys.argv[1:]:
        files += sorted(glob.glob(os.path.join(a, "*.adt"))) if os.path.isdir(a) else [a]
    fixed = 0
    for path in files:
        out = fix(open(path, "rb").read())
        if out:
            check(out[0])
            open(path, "wb").write(out[0])
            fixed += 1
    print(f"{fixed} of {len(files)} tiles had empty MCSH chunks; removed")


if __name__ == "__main__":
    main()
