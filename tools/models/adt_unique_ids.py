#!/usr/bin/env python3
"""Give the doodads and WMOs placed in a set of ADTs fresh uniqueIds from a range of their own, in place.

  python -I adt_unique_ids.py BASE TILE_DIR [TILE_DIR ...]      (BASE e.g. 0x46100000)
  python -I adt_unique_ids.py --self-check

The client draws a placed object once per uniqueId (CMap::doodadDefHash / mapObjDefHash): an object that crosses a tile
border is listed in each tile with the same id. Tiles from another source (F-161's Turtle WoW swap tiles) reuse ids
among themselves and against the base map's tiles beside them, so whichever tile loads first decides what is drawn and
objects come and go as tiles stream. One object (same model, same placement) keeps one new id in every tile of the
run; ids are BASE, BASE+1, ... in file order, so a rerun on the same files gives the same ids."""
import os, struct, sys

ENTRY = {b"FDDM": 36, b"FDOM": 64}     # MDDF, MODF (reversed tags as stored)
NAMES = {b"FDDM": (b"XDMM", b"DIMM"), b"FDOM": (b"OMWM", b"DIWM")}


def chunks(b):
    i = 0
    while i + 8 <= len(b):
        size = struct.unpack_from("<I", b, i + 4)[0]
        yield bytes(b[i:i + 4]), i + 8, size
        i += 8 + size


def renumber(data, ids, base):
    """data: bytearray of one ADT; ids: {(kind, model, placement bytes): new id}, shared across the run."""
    found = {t: (o, s) for t, o, s in chunks(data)}
    for kind, n in ENTRY.items():
        if kind not in found:
            continue
        o, s = found[kind]
        blob_t, ofs_t = NAMES[kind]
        blob = data[found[blob_t][0]:found[blob_t][0] + found[blob_t][1]] if blob_t in found else b""
        offs = struct.unpack_from("<%dI" % (found[ofs_t][1] // 4), data, found[ofs_t][0]) if ofs_t in found else ()
        for k in range(s // n):
            e = o + n * k
            name_id = struct.unpack_from("<I", data, e)[0]
            model = blob[offs[name_id]:blob.find(b"\0", offs[name_id])].lower() if name_id < len(offs) else b"%d" % name_id
            key = (kind, bytes(model), bytes(data[e + 8:e + n]))
            if key not in ids:
                ids[key] = base + len(ids)
            struct.pack_into("<I", data, e + 4, ids[key])


def main(base, dirs):
    ids, n = {}, 0
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(".adt"):
                p = os.path.join(d, f)
                data = bytearray(open(p, "rb").read())
                old = bytes(data)
                renumber(data, ids, base)
                if data != old:
                    open(p, "wb").write(data)
                    n += 1
    print("%d objects got ids %#x..%#x; %d tiles changed" % (len(ids), base, base + len(ids) - 1, n))


def self_check():
    def chunk(tag, payload):
        return tag + struct.pack("<I", len(payload)) + payload
    entry = lambda uid, x: struct.pack("<II3f3fHH", 0, uid, x, 0, 0, 0, 0, 0, 1024, 0)
    tile = lambda xs: bytearray(chunk(b"XDMM", b"a.m2\0") + chunk(b"DIMM", struct.pack("<I", 0))
                                + chunk(b"FDDM", b"".join(entry(7, x) for x in xs)))
    ids = {}
    a, b = tile([1.0, 2.0]), tile([2.0])          # uid 7 reused by two objects; x=2 crosses into the second tile
    renumber(a, ids, 100)
    renumber(b, ids, 100)
    uid = lambda t, k: struct.unpack_from("<I", t, 8 + 5 + 8 + 4 + 8 + 36 * k + 4)[0]
    assert (uid(a, 0), uid(a, 1), uid(b, 0)) == (100, 101, 101), (uid(a, 0), uid(a, 1), uid(b, 0))
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        self_check()
    elif len(sys.argv) > 2:
        main(int(sys.argv[1], 0), sys.argv[2:])
    else:
        sys.exit(__doc__)
