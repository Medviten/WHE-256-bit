#!/usr/bin/env python3
"""Give 3.3.5a ADT chunks without liquid a flat ocean surface, as Open Azeroth's ocean tiles have.

  python -I adt_fill_ocean.py [--height 0] [--type 2] [--dry X Y RADIUS BELOW] ADT...

Every MCNK that has no MH2O layer gets one: liquid type 2 (Ocean), vertex format 2 (no vertex data: flat at HEIGHT),
covering the whole chunk, the same instance OA's ocean tiles carry. Chunks that already have liquid keep theirs. With
--dry, chunks whose centre lies within RADIUS yards of world (X, Y) and whose lowest ground is below BELOW stay dry:
the Maelstrom's funnel (map 1469's tiles on Kalimdor: --dry 800 -15200 430 -100), where flat water would cut through
the vortex model. The rebuilt MH2O is appended to the file and MHDR points at it; an old MH2O is left unreferenced.
Writes in place. Safe to rerun (filled chunks count as having liquid)."""
import argparse, math, struct

TILE, CHUNK = 1600.0 / 3, 100.0 / 3


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        yield bytes(d[i:i + 4]), i, struct.unpack_from("<I", d, i + 4)[0]
        i += 8 + struct.unpack_from("<I", d, i + 4)[0]


def fill(path, height, ltype, dry, only=None):
    """only: the chunk indices (row * 16 + column) to fill, None for all."""
    d = bytearray(open(path, "rb").read())
    top = {t: (p, n) for t, p, n in chunks(d) if t != b"KNCM"}
    mhdr = top[b"RDHM"][0] + 8
    old = struct.unpack_from("<I", d, mhdr + 0x28)[0]
    old = mhdr + old + 8 if old else None  # MHDR points at the chunk tag; MH2O offsets count from its data
    # per chunk: list of (instance bytes, exists bitmap bytes or None, vertex bytes or None), attributes bytes or None
    layers = [([], None) for _ in range(256)]
    if old:
        for k in range(256):
            ofs_i, count, ofs_a = struct.unpack_from("<3I", d, old + k * 12)
            insts = []
            for L in range(count):
                inst = bytearray(d[old + ofs_i + L * 24:old + ofs_i + L * 24 + 24])
                lt, lvf, mn, mx, xo, yo, w, h, ofs_e, ofs_v = struct.unpack_from("<2H2f4B2I", inst)
                bitmap = bytes(d[old + ofs_e:old + ofs_e + (w * h + 7) // 8]) if ofs_e else None
                nv = (w + 1) * (h + 1)
                vsize = {0: 5, 1: 8, 2: 1, 3: 9}.get(lvf, 0) * nv  # height+depth, height+uv, depth, all three
                verts = bytes(d[old + ofs_v:old + ofs_v + vsize]) if ofs_v and vsize else None
                insts.append((inst, bitmap, verts))
            layers[k] = (insts, bytes(d[old + ofs_a:old + ofs_a + 16]) if ofs_a and count else None)
    filled = kept_dry = 0
    for t, p, n in chunks(d):
        if t != b"KNCM":
            continue
        ix, iy = struct.unpack_from("<2I", d, p + 8 + 4)
        k = iy * 16 + ix
        if layers[k][0] or (only is not None and k not in only):
            continue
        x, y, z = struct.unpack_from("<3f", d, p + 8 + 0x68)
        if dry:
            cx, cy = x - CHUNK / 2, y - CHUNK / 2
            mv = d.find(b"TVCM", p, p + 8 + n)
            low = z + min(struct.unpack_from("<145f", d, mv + 8))
            if math.hypot(cx - dry[0], cy - dry[1]) < dry[2] and low < dry[3]:
                kept_dry += 1
                continue
        inst = bytearray(struct.pack("<2H2f4B2I", ltype, 2, height, height, 0, 0, 8, 8, 0, 0))
        layers[k] = ([(inst, None, None)], None)
        filled += 1
    if not filled:
        return 0, kept_dry   # nothing to add: the file stays as it is (no stray MH2O per rerun)
    # rebuild: 256 headers, then per chunk its instances, bitmaps, vertices and attributes
    body = bytearray(256 * 12)
    for k, (insts, attrs) in enumerate(layers):
        if not insts:
            continue
        ofs_i = len(body)
        body += b"\0" * (24 * len(insts))
        for L, (inst, bitmap, verts) in enumerate(insts):
            inst = bytearray(inst)
            ofs_e = ofs_v = 0
            if bitmap:
                ofs_e = len(body)
                body += bitmap
            if verts:
                ofs_v = len(body)
                body += verts
            struct.pack_into("<2I", inst, 16, ofs_e, ofs_v)
            body[ofs_i + L * 24:ofs_i + L * 24 + 24] = inst
        ofs_a = 0
        if attrs:
            ofs_a = len(body)
            body += attrs
        struct.pack_into("<3I", body, k * 12, ofs_i, len(insts), ofs_a)
    # no alignment padding: vmap4_extractor walks chunks back to back and stray bytes derail it
    struct.pack_into("<I", d, mhdr + 0x28, len(d) - mhdr)
    d += b"O2HM" + struct.pack("<I", len(body)) + body
    last = list(chunks(d))[-1]
    assert last[0] == b"O2HM" and last[1] + 8 + last[2] == len(d), path
    open(path, "wb").write(d)
    # self-check: every chunk header points inside the new MH2O
    b = len(d) - len(body)
    for k in range(256):
        ofs_i, count, _ = struct.unpack_from("<3I", d, b + k * 12)
        assert not count or ofs_i + 24 * count <= len(body), (path, k)
    return filled, kept_dry


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adts", nargs="+")
    ap.add_argument("--height", type=float, default=0.0)
    ap.add_argument("--type", type=int, default=2)
    ap.add_argument("--dry", type=float, nargs=4, metavar=("X", "Y", "RADIUS", "BELOW"))
    a = ap.parse_args()
    tf = td = 0
    for p in a.adts:
        f, k = fill(p, a.height, a.type, a.dry)
        tf += f
        td += k
    print("filled %d chunks with liquid %d at %.1f in %d tiles; %d left dry" % (tf, a.type, a.height, len(a.adts), td))


if __name__ == "__main__":
    main()
