#!/usr/bin/env python3
"""Convert Cataclysm split ADTs (root + _tex0 + _obj0) to 3.3.5a single-file ADTs.

  python cata_adt_to_wotlk.py IN_DIR OUT_DIR --cata-dbc DIR --stock-dbc DIR [--effects GroundEffectTexture.dbc]
                               [--name NEW_PREFIX]

Converts every <map>_<x>_<y>.adt in IN_DIR that has its _tex0 and _obj0 files. The output keeps the input's names
(or NEW_PREFIX_<x>_<y>.adt). The 3.3.5a client must have the big alpha flag (0x4) set in the WDT of the map these
tiles are loaded for, as Cataclysm alpha maps are 4096 bytes (or compressed, MCLY flag 0x200), which 3.3.5a reads
only then. Open Azeroth's Kalimdor.wdt has it.

What goes where (3.3.5a layout as in Blizzard's and Open Azeroth's own tiles):
- MVER, MHDR (offsets from its data), MCIN (absolute offsets, sizes with the chunk header)
- MTEX and MTXF from _tex0 (MAMP is Cataclysm-only and dropped); MMDX, MMID, MWMO, MWID, MDDF, MODF from _obj0;
  MH2O from the root. Its layout didn't change, but later files give some liquid instances a LiquidObject id (42 and
  up) where 3.3.5a reads the vertex format (0-3), and liquid types 3.3.5a lacks (301 Shallow Water). Both are
  resolved from the Cataclysm DBCs (--cata-dbc: LiquidObject -> LiquidType -> LiquidMaterial's vertex format), a
  type stock LiquidType.dbc (--stock-dbc) lacks becomes the stock type of the same kind (water, ocean, magma or
  slime), and an instance whose vertex data doesn't fit its format becomes depth-only (format 2, no data)
- each MCNK: the root's 128-byte header with its offsets redone, then MCVT, MCCV, MCNR (written as 435 bytes plus
  13 padding bytes, as 3.3.5a does), MCLY, MCRF (the _obj0 chunk's MCRD doodad refs then MCRW map object refs),
  MCSH (only if _tex0 has shadow data), MCAL, MCLQ (if the root has one) and MCSE. _tex0's MCMT is dropped. Cataclysm's high-res holes (flag
  0x10000, 8 bytes where 3.3.5a keeps the MCVT and MCNR offsets) become low-res holes: a 2 x 2 group of them that
  is all holes makes its low-res hole, as Zeppelin-Craft's server map builder does.
- Later tiles (MoP Classic, retail) name textures and models by file id: _tex0 has MDID instead of MTEX, and _obj0
  has no MMDX/MWMO (its MDDF/MODF entries hold file ids, flags 0x40/0x8). --listfile (the community listfile,
  "id;path" lines) turns them back into the name lists 3.3.5a reads; MDDF/MODF keep only the flags 3.3.5a knows.
  Ids it doesn't name become unknown\\<id> (not drawn). Use MoP's DBCs as --cata-dbc for their liquids. --wdt also
  writes a 3.3.5a <map>.wdt for the converted tiles (the later WDTs are file id based too) and, from the input's
  <map>.wdl, a 3.3.5a <map>.wdl (its MARE heights unchanged, the later chunks dropped).
- MCLY ground effect ids are kept. The client skips ids GroundEffectTexture.dbc doesn't have (Open Azeroth's own
  tiles have such ids too); --effects (the client's GroundEffectTexture.dbc) sets them to 0 instead."""
import argparse, os, re, struct

MCNK_HEADER = 128
STOCK_KIND = {0: 1, 1: 2, 2: 3, 3: 4}  # LiquidType.Type (water, ocean, magma, slime) -> stock LiquidType id
VERTEX_BYTES = (5, 8, 1, 9)           # per vertex, by vertex format: height+depth, height+uv, depth, all three


def dbc_rows(path):
    d = open(path, "rb").read()
    _, n, f, size, _ = struct.unpack_from("<4s4I", d)
    return {r[0]: r for r in (struct.unpack_from(f"<{f}i", d, 20 + i * size) for i in range(n))}


def mh2o_offsets(mh2o):
    """Every offset an MH2O's headers and instances point at, sorted: where each block of data ends."""
    offs = {len(mh2o)}
    for k in range(256):
        first, count, attrs = struct.unpack_from("<3I", mh2o, k * 12)
        offs |= {first, attrs}
        for n in range(count):
            exists, data = struct.unpack_from("<II", mh2o, first + n * 24 + 16)
            offs |= {exists, data}
    return sorted(offs - {0})


def data_format(mh2o, data, w, h, fmt, offs=None):
    """The vertex format an instance's data (at offset data, (w + 1) x (h + 1) vertices) is in, from its length up to
    the next offset: the format whose size matches exactly, else fmt."""
    if not data:
        return fmt
    offs = offs or mh2o_offsets(mh2o)
    end = next((o for o in offs if o > data), len(mh2o))
    n = (w + 1) * (h + 1)
    return next((f for f, size in enumerate(VERTEX_BYTES) if size * n == end - data), fmt)


def format3_to_0(mh2o, data, w, h):
    """Rewrite format 3 vertex data (heights, uvs, depths: 9 bytes a vertex, Cataclysm and later) as format 0 (heights,
    depths) in place: 3.3.5a's CInstanceVertexData knows only 0-2 and reads 3 as height 0 and depth 0."""
    n = (w + 1) * (h + 1)
    heights, depths = bytes(mh2o[data:data + 4 * n]), bytes(mh2o[data + 8 * n:data + 9 * n])
    mh2o[data:data + 5 * n] = heights + depths


class Liquids:
    def __init__(self, cata_dir, stock_dir):
        self.objects = dbc_rows(os.path.join(cata_dir, "LiquidObject.dbc"))      # id, flow dir, speed, type, ...
        self.types = dbc_rows(os.path.join(cata_dir, "LiquidType.dbc"))          # id, name, flags, kind, ... 14 material
        self.materials = dbc_rows(os.path.join(cata_dir, "LiquidMaterial.dbc"))  # id, vertex format, flags
        self.stock = set(dbc_rows(os.path.join(stock_dir, "LiquidType.dbc")))
        self.fixed = 0

    def fix(self, mh2o):
        """Rewrite the MH2O instances 3.3.5a can't read, in place."""
        size = len(mh2o)
        offs = mh2o_offsets(mh2o)
        for k in range(256):
            first, count, _ = struct.unpack_from("<3I", mh2o, k * 12)
            for n in range(count):
                at = first + n * 24
                ltype, fmt, _, _, _, _, w, h, exists, data = struct.unpack_from("<HHffBBBBII", mh2o, at)
                old = (ltype, fmt, data)
                if fmt >= 42:
                    obj = self.objects.get(fmt)
                    kind = self.types.get(obj[3]) if obj else None
                    material = self.materials.get(kind[14]) if kind else None
                    fmt = material[1] if material else 2
                if ltype not in self.stock:
                    kind = self.types.get(ltype)
                    ltype = STOCK_KIND.get(kind[3] if kind else 0, 1)
                # the data's own length decides: the LiquidObject's material can name a format the data isn't in
                # (Forever's Zephras Isle: format 2, depth only, over height + depth data), which 3.3.5a doesn't draw
                fmt = data_format(mh2o, data, w, h, fmt, offs)
                if fmt == 3 and data and data + (w + 1) * (h + 1) * 9 <= size:
                    format3_to_0(mh2o, data, w, h)
                    fmt = 0
                if data and (fmt > 3 or data + (w + 1) * (h + 1) * VERTEX_BYTES[fmt] > size):
                    fmt, data = 2, 0
                if (ltype, fmt, data) != old:
                    struct.pack_into("<HH", mh2o, at, ltype, fmt)
                    struct.pack_into("<I", mh2o, at + 20, data)
                    self.fixed += 1
        return bytes(mh2o)


def chunks(d, start=0, end=None):
    i, end = start, len(d) if end is None else end
    while i + 8 <= end:
        tag = d[i:i + 4][::-1].decode("latin1")
        size = struct.unpack_from("<I", d, i + 4)[0]
        yield tag, d[i + 8:i + 8 + size]
        i += 8 + size


def chunk(tag, data, size=None):
    return tag[::-1].encode("latin1") + struct.pack("<I", len(data) if size is None else size) + data


def top(d):
    out = {}
    mcnk = []
    for tag, data in chunks(d):
        if tag == "MCNK":
            mcnk.append(data)
        else:
            out[tag] = data
    return out, mcnk


def sub(data, start=0):
    out = {}
    for tag, payload in chunks(data, start):
        out.setdefault(tag, payload)
    return out


def known_effects(path):
    if not path:
        return None
    d = open(path, "rb").read()
    _, n, _, size, _ = struct.unpack_from("<4s4I", d)
    return {struct.unpack_from("<I", d, 20 + i * size)[0] for i in range(n)}


def file_ids(tex, obj):
    """The file ids a later (MoP Classic, retail) tile names its textures and models by: _tex0's MDID instead of
    MTEX, and _obj0 placements without MMDX/MWMO (MDDF flag 0x40, MODF flag 0x8)."""
    ids = set()
    if "MTEX" not in tex and "MDID" in tex:
        ids.update(struct.unpack(f"<{len(tex['MDID']) // 4}I", tex["MDID"]))
    if "MMDX" not in obj:
        ids.update(struct.unpack_from("<I", obj.get("MDDF", b""), k)[0] for k in range(0, len(obj.get("MDDF", b"")), 36))
    if "MWMO" not in obj:
        ids.update(struct.unpack_from("<I", obj.get("MODF", b""), k)[0] for k in range(0, len(obj.get("MODF", b"")), 64))
    return ids


def load_listfile(path, wanted):
    names = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            fdid, _, name = line.rstrip("\n").partition(";")
            if fdid.isdigit() and int(fdid) in wanted:
                names[int(fdid)] = name.replace("/", "\\")
    return names


def name_table(paths):
    """Null-separated names and their offsets (MMDX + MMID, MWMO + MWID)."""
    data, offsets = bytearray(), []
    for p in paths:
        offsets.append(len(data))
        data.extend(p.encode("latin1") + b"\0")
    return bytes(data), struct.pack(f"<{len(offsets)}I", *offsets)


def resolve_file_ids(tex, obj, names, missing):
    """Rewrite a later tile's file id references as the name lists 3.3.5a reads, in place."""
    def name(fdid, ext):
        if fdid not in names:
            missing.add(fdid)
            return f"unknown\\{fdid}{ext}"
        return names[fdid]
    if "MTEX" not in tex and "MDID" in tex:
        ids = struct.unpack(f"<{len(tex['MDID']) // 4}I", tex["MDID"])
        # MDID names the specular texture (<name>_s.blp); MTEX names the base one, as in Cataclysm's own tiles
        tex["MTEX"] = b"".join(re.sub(r"_s\.blp$", ".blp", name(i, ".blp"), flags=re.I).encode("latin1") + b"\0"
                               for i in ids)
    for kind, size, flag_at, keep, ext, names_tag, ids_tag in (("MDDF", 36, 34, 0x3, ".m2", "MMDX", "MMID"),
                                                                ("MODF", 64, 56, 0x7, ".wmo", "MWMO", "MWID")):
        if names_tag in obj or kind not in obj:
            continue
        entries = bytearray(obj[kind])
        order = {}
        for k in range(0, len(entries), size):
            fdid = struct.unpack_from("<I", entries, k)[0]
            index = order.setdefault(fdid, len(order))
            flags = struct.unpack_from("<H", entries, k + flag_at)[0]
            struct.pack_into("<I", entries, k, index)
            struct.pack_into("<H", entries, k + flag_at, flags & keep)  # drops the file id flag and later-only flags
        obj[kind] = bytes(entries)
        obj[names_tag], obj[ids_tag] = name_table([name(i, ext) for i in order])


def wotlk_wdt(tiles, vertex_colors):
    """A 3.3.5a WDT for the converted tiles: big alpha maps (MPHD 0x4, the later tiles' alpha maps need it) and
    vertex colours (0x2) if any tile has MCCV; MAIN marks each (x, y) tile."""
    main = bytearray(64 * 64 * 8)
    for x, y in tiles:
        struct.pack_into("<I", main, (y * 64 + x) * 8, 1)
    return (chunk("MVER", struct.pack("<I", 18)) + chunk("MPHD", struct.pack("<8I", 0x4 | (0x2 if vertex_colors else 0),
            *[0] * 7)) + chunk("MAIN", bytes(main)) + chunk("MWMO", b""))


def wotlk_wdl(d):
    """A later WDL (low-detail heights for distant terrain) as 3.3.5a reads it: MAOF's absolute offsets to each
    tile's MARE, rewritten for a file without the later chunks (MLDD..MLMX, MAOE)."""
    found = dict(chunks(d))
    maof = struct.unpack("<4096I", found["MAOF"])
    head = chunk("MVER", struct.pack("<I", 18)) + chunk("MWMO", b"") + chunk("MWID", b"") + chunk("MODF", b"")
    at = len(head) + 8 + 4096 * 4
    offsets, body = [], bytearray()
    for o in maof:
        if not o:
            offsets.append(0)
            continue
        size = struct.unpack_from("<I", d, o + 4)[0]
        offsets.append(at + len(body))
        body.extend(d[o:o + 8 + size])
    return head + chunk("MAOF", struct.pack("<4096I", *offsets)) + bytes(body)


def alpha_coverage(mcal, offset, flags):
    """Sum of a layer's 64 x 64 alpha map (MCAL at offset; flag 0x200: run-length compressed, else 4096 bytes)."""
    if not flags & 0x100:
        return 0
    if not flags & 0x200:
        return sum(mcal[offset:offset + 4096])
    total, done, i = 0, 0, offset
    while done < 4096 and i < len(mcal):
        b = mcal[i]
        n = b & 0x7F
        if b & 0x80:                                          # fill: the next byte n times
            total += mcal[i + 1] * n if i + 1 < len(mcal) else 0
            i += 2
        else:                                                 # copy: the next n bytes
            total += sum(mcal[i + 1:i + 1 + n])
            i += 1 + n
        done += n
    return total


def cap_layers(mcly, mcal):
    """At most 4 MCLY entries, which is all 3.3.5a holds: retail tiles (Midnight, Forever) paint up to 7, and the
    client's terrain code keeps layers in 4-slot arrays (a stack array among them), so more overwrites memory and the
    client dies without a crash log. Keeps the base layer and the 3 upper layers covering the most ground, in their
    order; dropped layers show the ones below them. MCAL stays as is: each entry names its own alpha offset."""
    entries = [bytes(mcly[k:k + 16]) for k in range(0, len(mcly), 16)]
    if len(entries) <= 4:
        return mcly
    upper = sorted(range(1, len(entries)), reverse=True,
                   key=lambda k: alpha_coverage(mcal, *struct.unpack_from("<2I", entries[k], 4)[::-1]))[:3]
    return bytearray(b"".join(entries[k] for k in [0] + sorted(upper)))


def convert(root_path, tex_path, obj_path, liquids, effects=None, names=None, missing=None):
    root, root_mcnk = top(open(root_path, "rb").read())
    tex, tex_mcnk = top(open(tex_path, "rb").read())
    obj, obj_mcnk = top(open(obj_path, "rb").read())
    if names is not None:
        resolve_file_ids(tex, obj, names, missing)
    if "MH2O" in root:
        root["MH2O"] = liquids.fix(bytearray(root["MH2O"]))
    if not (len(root_mcnk) == len(tex_mcnk) == len(obj_mcnk) == 256):
        raise SystemExit(f"{root_path}: MCNK counts {len(root_mcnk)}/{len(tex_mcnk)}/{len(obj_mcnk)}, not 256")

    dropped = 0
    cells = []
    for r, t, o in zip(root_mcnk, tex_mcnk, obj_mcnk):
        header = bytearray(r[:MCNK_HEADER])
        if struct.unpack_from("<I", header, 0)[0] & 0x10000:
            hi = header[0x14:0x1C]
            low = 0
            for row in range(4):
                for col in range(4):
                    if all((hi[row * 2 + dr] >> (col * 2 + dc)) & 1 for dr in (0, 1) for dc in (0, 1)):
                        low |= 1 << (row * 4 + col)
            struct.pack_into("<I", header, 0, struct.unpack_from("<I", header, 0)[0] & ~0x10000)
            struct.pack_into("<H", header, 0x3C, low)
        rs, ts, os_ = sub(r, MCNK_HEADER), sub(t), sub(o)
        mcly = cap_layers(bytearray(ts.get("MCLY", b"")), ts.get("MCAL", b""))
        if effects is not None:
            for k in range(0, len(mcly), 16):
                effect = struct.unpack_from("<I", mcly, k + 12)[0]
                if effect and effect not in effects:
                    struct.pack_into("<I", mcly, k + 12, 0)
                    dropped += 1
        doodads, objects = os_.get("MCRD", b""), os_.get("MCRW", b"")
        body = bytearray()
        offsets = {}

        def put(tag, data, size=None):
            offsets[tag] = 8 + MCNK_HEADER + len(body)
            body.extend(chunk(tag, data, size))

        put("MCVT", rs["MCVT"])
        if "MCCV" in rs:
            put("MCCV", rs["MCCV"])
        normals = rs["MCNR"]
        put("MCNR", normals[:448].ljust(448, b"\0"), 435)
        put("MCLY", bytes(mcly))
        put("MCRF", doodads + objects)
        # no empty MCSH, as 3.3.5a's own tiles: the client points its shadow map at any MCSH and QueryShadow reads
        # 512 bytes there, past the file buffer's end in a tile's last chunk (crash flying over the Dragon Isles)
        shadow = ts.get("MCSH", b"")
        if shadow:
            put("MCSH", shadow)
        put("MCAL", ts.get("MCAL", b""))
        if "MCLQ" in rs:
            put("MCLQ", rs["MCLQ"])
        put("MCSE", rs.get("MCSE", b""))

        def field(index, value):
            struct.pack_into("<I", header, index * 4, value)
        field(3, len(mcly) // 16)                             # nLayers
        field(4, len(doodads) // 4)                           # nDoodadRefs
        field(5, offsets["MCVT"])
        field(6, offsets["MCNR"])
        field(7, offsets["MCLY"])
        field(8, offsets["MCRF"])
        field(9, offsets["MCAL"])
        field(10, len(ts.get("MCAL", b"")) + 8)               # sizeAlpha, as 3.3.5a stores it (with the header)
        field(11, offsets.get("MCSH", 0))
        field(12, len(shadow))                                # sizeShadow
        field(0, (struct.unpack_from("<I", header, 0)[0] & ~1) | (1 if shadow else 0))  # flag 1: has MCSH
        field(14, len(objects) // 4)                          # nMapObjRefs
        field(22, offsets["MCSE"])
        field(23, len(rs.get("MCSE", b"")) // 28)             # nSndEmitters (28-byte entries)
        field(24, offsets.get("MCLQ", 0))
        field(25, len(rs["MCLQ"]) + 8 if "MCLQ" in rs else 8)  # sizeLiquid: 8 with no MCLQ, as 3.3.5a writes it
        field(29, offsets.get("MCCV", 0))
        field(30, 0)                                          # ofsMCLV: Cataclysm only
        cells.append(bytes(header) + bytes(body))

    out = bytearray(chunk("MVER", struct.pack("<I", 18)))
    mhdr_at = len(out)
    out.extend(chunk("MHDR", bytes(64)))
    base = mhdr_at + 8
    mhdr = {}
    mcin_at = len(out)
    out.extend(chunk("MCIN", bytes(256 * 16)))
    mhdr["MCIN"] = mcin_at - base
    for tag, source in (("MTEX", tex), ("MMDX", obj), ("MMID", obj), ("MWMO", obj), ("MWID", obj),
                        ("MDDF", obj), ("MODF", obj), ("MH2O", root)):
        if tag in source or tag in ("MTEX", "MMDX", "MMID", "MWMO", "MWID", "MDDF", "MODF"):
            mhdr[tag] = len(out) - base
            out.extend(chunk(tag, source.get(tag, b"")))
    mcin = bytearray()
    for cell in cells:
        mcin.extend(struct.pack("<4I", len(out), len(cell) + 8, 0, 0))
        out.extend(chunk("MCNK", cell))
    if "MFBO" in root:
        mhdr["MFBO"] = len(out) - base
        out.extend(chunk("MFBO", root["MFBO"]))
    if "MTXF" in tex:
        mhdr["MTXF"] = len(out) - base
        out.extend(chunk("MTXF", tex["MTXF"]))
    out[mcin_at + 8:mcin_at + 8 + len(mcin)] = mcin
    order = ("MCIN", "MTEX", "MMDX", "MMID", "MWMO", "MWID", "MDDF", "MODF", "MFBO", "MH2O", "MTXF")
    values = [1 if "MFBO" in mhdr else 0] + [mhdr.get(tag, 0) for tag in order] + [0] * 4
    out[base:base + 64] = struct.pack("<16I", *values)
    return bytes(out), dropped


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--cata-dbc", required=True)
    p.add_argument("--stock-dbc", required=True)
    p.add_argument("--effects")
    p.add_argument("--name")
    p.add_argument("--listfile")
    p.add_argument("--wdt", action="store_true")
    a = p.parse_args()
    effects = known_effects(a.effects)
    liquids = Liquids(a.cata_dbc, a.stock_dbc)
    os.makedirs(a.output, exist_ok=True)
    files = {f.lower(): f for f in os.listdir(a.input)}
    jobs = []
    for low, name in sorted(files.items()):
        m = re.fullmatch(r"(.+)_(\d+)_(\d+)\.adt", low)
        if not m:
            continue
        tex, obj = files.get(f"{m.group(1)}_{m.group(2)}_{m.group(3)}_tex0.adt"), files.get(
            f"{m.group(1)}_{m.group(2)}_{m.group(3)}_obj0.adt")
        if not tex or not obj:
            print(f"{name}: no _tex0/_obj0, skipped")
            continue
        jobs.append((m, name, tex, obj))
    names, missing = None, set()
    if a.listfile:
        wanted = set()
        for _, name, tex, obj in jobs:
            wanted |= file_ids(top(open(os.path.join(a.input, tex), "rb").read())[0],
                               top(open(os.path.join(a.input, obj), "rb").read())[0])
        names = load_listfile(a.listfile, wanted)
        print(f"{len(wanted)} file ids, {len(names)} named by the listfile")
    done, tiles, vertex_colors = 0, [], False
    for m, name, tex, obj in jobs:
        before = liquids.fixed
        data, dropped = convert(*(os.path.join(a.input, f) for f in (name, tex, obj)), liquids, effects, names, missing)
        tiles.append((int(m.group(2)), int(m.group(3))))
        vertex_colors |= b"VCCM" in data
        if liquids.fixed > before:
            dropped_note = f", {liquids.fixed - before} liquid instances made readable"
        else:
            dropped_note = ""
        prefix = a.name or name[:-len(f"_{m.group(2)}_{m.group(3)}.adt")]
        target = os.path.join(a.output, f"{prefix}_{m.group(2)}_{m.group(3)}.adt")
        with open(target, "wb") as f:
            f.write(data)
        done += 1
        print(f"{os.path.basename(target)}: {len(data)} bytes" + dropped_note
              + (f", {dropped} unknown ground effects cleared" if dropped else ""))
    print(f"{done} tiles")
    if missing:
        print(f"{len(missing)} file ids the listfile doesn't name (written as unknown\\<id>): {sorted(missing)[:20]}")
    if a.wdt and jobs:
        prefix = a.name or jobs[0][1][:-len(f"_{jobs[0][0].group(2)}_{jobs[0][0].group(3)}.adt")]
        with open(os.path.join(a.output, f"{prefix}.wdt"), "wb") as f:
            f.write(wotlk_wdt(tiles, vertex_colors))
        print(f"{prefix}.wdt: {len(tiles)} tiles")
        source = files.get(jobs[0][0].group(1) + ".wdl")
        if source:
            with open(os.path.join(a.output, f"{prefix}.wdl"), "wb") as f:
                f.write(wotlk_wdl(open(os.path.join(a.input, source), "rb").read()))
            print(f"{prefix}.wdl")


if __name__ == "__main__":
    main()
