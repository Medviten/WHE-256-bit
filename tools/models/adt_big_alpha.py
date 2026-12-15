#!/usr/bin/env python3
"""Rewrite 3.3.5a ADTs' 4-bit alpha maps (2048 bytes per layer) as big alpha (8-bit, 4096 bytes), in place.

  python -I adt_big_alpha.py TILE_DIR [TILE_DIR ...]

For tiles made for a map without the WDT's big alpha flag (0x4) that are drawn as part of one with it: a terrain swap
(F-152) reads its tiles with the base map's WDT flags, and Open Azeroth's Eastern Kingdoms and Kalimdor have 0xe. The
client reads every alpha map of such a map as 4096 bytes, so 2048-byte ones come out as garbage.

Each nibble becomes a byte (n * 17, low nibble first). Without MCNK flag 0x8000 the client copies the 63rd row and
column of a 4-bit map into the 64th; big alpha maps are read as they are, so that copy is made here. Every MCNK then
gets flag 0x8000: with the WDT's big alpha flag the client unpacks no chunk without it ("UnpackAlphaShadowBits(): Bad
genformat", also chunks with only shadows). Compressed layers (MCLY 0x200) and chunks already holding 4096-byte layers
keep their alpha maps. Every offset after a chunk's MCAL
(MCNK header, MCIN, MHDR) is moved by what the MCAL grew."""
import os, struct, sys

MHDR_FIELDS = 12          # flags + 11 offsets (mcin, mtex, mmdx, mmid, mwmo, mwid, mddf, modf, mfbo, mh2o, mtxf)
OFFSET_FIELDS = (0x14, 0x18, 0x1C, 0x20, 0x24, 0x2C, 0x58, 0x60, 0x74, 0x78)


def expand(a, fix):
    out = bytearray(4096)
    for i, b in enumerate(a[:2048]):
        out[2 * i], out[2 * i + 1] = (b & 0xF) * 17, (b >> 4) * 17
    if fix:
        for y in range(64):
            out[y * 64 + 63] = out[y * 64 + 62]
        out[63 * 64:64 * 64] = out[62 * 64:63 * 64]
    return bytes(out)


def convert_mcnk(m):
    """m: an MCNK chunk with its 8-byte header. Returns the new chunk (or m unchanged)."""
    d = bytearray(m)
    h = 8                                       # the 128-byte MCNK header starts after the chunk header
    flags, n_layers = struct.unpack_from("<I", d, h)[0], struct.unpack_from("<I", d, h + 0xC)[0]
    ofs_ly, ofs_al = struct.unpack_from("<I", d, h + 0x1C)[0], struct.unpack_from("<I", d, h + 0x24)[0]
    if not flags & 0x8000:
        struct.pack_into("<I", d, h, flags | 0x8000)
    if not n_layers or not ofs_al or d[ofs_al:ofs_al + 4] != b"LACM":
        return bytes(d) if d != m else m
    al_size = struct.unpack_from("<I", d, ofs_al + 4)[0]
    al = d[ofs_al + 8:ofs_al + 8 + al_size]
    layers = [list(struct.unpack_from("<4I", d, ofs_ly + 8 + 16 * k)) for k in range(n_layers)]
    alpha = [ly for ly in layers if ly[1] & 0x100]
    if not alpha or any(ly[1] & 0x200 for ly in alpha) or al_size >= 4096 * len(alpha):
        return bytes(d) if d != m else m
    new, fix = bytearray(), not flags & 0x8000
    for ly in layers:
        if ly[1] & 0x100:
            src = al[ly[2]:ly[2] + 2048]
            ly[2] = len(new)
            new += expand(src.ljust(2048, b"\0"), fix)
    for k, ly in enumerate(layers):
        struct.pack_into("<4I", d, ofs_ly + 8 + 16 * k, *ly)
    grow = len(new) - al_size
    for f in OFFSET_FIELDS:
        v = struct.unpack_from("<I", d, h + f)[0]
        if v > ofs_al:
            struct.pack_into("<I", d, h + f, v + grow)
    old_size_field = struct.unpack_from("<I", d, h + 0x28)[0]
    struct.pack_into("<I", d, h + 0x28, old_size_field + grow)
    d[ofs_al:ofs_al + 8 + al_size] = b"LACM" + struct.pack("<I", len(new)) + bytes(new)
    struct.pack_into("<I", d, 4, len(d) - 8)
    return bytes(d)


def convert(data):
    chunks, i = [], 0
    while i + 8 <= len(data):
        tag, size = data[i:i + 4], struct.unpack_from("<I", data, i + 4)[0]
        chunks.append([tag, data[i:i + 8 + size], i])
        i += 8 + size
    assert i == len(data), "trailing bytes"
    changed = False
    for c in chunks:
        if c[0] == b"KNCM":
            n = convert_mcnk(c[1])
            changed |= n is not c[1]
            c[1] = n
    if not changed:
        return None
    out, where = bytearray(), {}
    for c in chunks:
        where.setdefault(c[0], []).append(len(out))
        out += c[1]
    # MHDR: offsets relative to its data (file offset 0x14), found by the chunk they pointed at before
    mh = where[b"RDHM"][0] + 8
    old_pos = {}
    for c in chunks:
        old_pos.setdefault(c[2], c[0])
    for k in range(1, MHDR_FIELDS):
        v = struct.unpack_from("<I", out, mh + 4 * k)[0]
        if v:
            tag = old_pos[v + 0x14] if v + 0x14 in old_pos else None
            assert tag, "MHDR offset %#x doesn't point at a chunk" % v
            struct.pack_into("<I", out, mh + 4 * k, where[tag][0] - 0x14)
    mcin = where[b"NICM"][0] + 8
    for k, pos in enumerate(where[b"KNCM"]):
        struct.pack_into("<II", out, mcin + 16 * k, pos, struct.unpack_from("<I", out, pos + 4)[0] + 8)
    return bytes(out)


def main():
    n = t = 0
    for d in sys.argv[1:]:
        for f in sorted(os.listdir(d)):
            if not f.lower().endswith(".adt"):
                continue
            t += 1
            p = os.path.join(d, f)
            new = convert(open(p, "rb").read())
            if new:
                open(p, "wb").write(new)
                n += 1
    print("%d of %d tiles converted to big alpha" % (n, t))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        a = bytes([0x21] * 2048)
        e = expand(a, True)
        assert e[0] == 17 and e[1] == 34 and len(e) == 4096 and e[63] == e[62]
        hdr = bytearray(136)
        hdr[0:8] = b"KNCM" + struct.pack("<I", 128)
        assert struct.unpack_from("<I", convert_mcnk(bytes(hdr)), 8)[0] == 0x8000
        print("ok")
    else:
        main()
