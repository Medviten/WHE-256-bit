#!/usr/bin/env python3
"""Which Eastern Kingdoms / Kalimdor tiles a Cataclysm terrain phase (F-153) would swap: stock WotLK, Open Azeroth and
Cataclysm 4.3.4 compared tile by tile.

  python -I cata_phase_inventory.py OUT_DIR [--client DATA] [--cata DATA] [--stock-dbc DIR]
  python -I cata_phase_inventory.py OUT_DIR --forever DIR --listfile CSV     # WoW Forever's tiles instead (F-173)

--forever: a folder with azeroth/ and kalimdor/ split tiles (as wdt_fetch.py downloads them), compared in Cataclysm's
place. Those tiles name textures and models by file id; --listfile (the community listfile) names them.

Open Azeroth's EK and Kalimdor are stock WotLK tiles, Cataclysm's where WotLK had no terrain, and many tiles in
between (WotLK's edited, or Cataclysm's edited back towards WotLK). The phase swaps every tile where Cataclysm's
differs from what Open Azeroth shows now; the stock comparison only says how far each is from WotLK.

Per tile and version: the 256 chunks' absolute heights (MCNK position z + MCVT), holes, liquid (MH2O instances or MCNK
liquid flags), the texture names (MTEX; Cataclysm's from _tex0) and the placed model names (MMDX/MWMO with their
MDDF/MODF counts; Cataclysm's from _obj0). Compared:
  oa_stock    OA against stock: mean height difference, whether textures and models are the same sets
  cata_stock  Cataclysm against stock: mean/max height difference, chunks moved over 2 yd, texture and model overlap
              (Jaccard), liquid chunks gained or lost
  swap        Cataclysm against OA, the same measures
A tile is a phase candidate when OA and Cataclysm both have it and they differ (8+ chunks moved 2 yd, or texture or
model overlap under 0.7, or 16+ chunks' liquid changed).

Writes OUT_DIR/tiles.csv (every tile) and OUT_DIR/zones.txt (candidates per zone, by the stock tiles' area ids)."""
import argparse, collections, csv, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "checks"))
sys.path.insert(0, os.path.join(HERE, "..", "races"))
from mpq_unpack import Archive  # noqa: E402
from cata406_dbc_port import Dbc  # noqa: E402

MAPS = ("Azeroth", "Kalimdor")
TILE_RE = re.compile(r"world\\maps\\(azeroth|kalimdor)\\\1_(\d+)_(\d+)(_tex0|_obj0|_tex1|_obj1|_lod)?\.adt$")


class Source:
    """Files of several archives, a later archive's copy winning, looked up by lower-case name."""

    def __init__(self, paths):
        self.files = {}
        for path in paths:
            a = Archive(path)
            raw = a.read("(listfile)") or b""
            for n in raw.decode("latin1").replace("\r", "\n").split("\n"):
                n = n.strip()
                if n and not n.startswith("("):
                    self.files[n.lower().replace("/", "\\")] = (a, n)

    def tiles(self):
        out = {}
        for key in self.files:
            m = TILE_RE.match(key)
            if m and not m.group(4):
                out[(m.group(1), int(m.group(2)), int(m.group(3)))] = key
        return out

    def read(self, key):
        hit = self.files.get(key)
        if not hit:
            return None
        try:
            return hit[0].read(hit[1])
        except (struct.error, ValueError, OSError) as e:   # a listfile entry with a broken or empty block
            print(f"unreadable: {hit[1]} ({e})")
            return None


class FolderSource:
    """Split tiles in <dir>/<map>/<map>_x_y[_tex0|_obj0].adt, looked up by the same keys as Source."""

    def __init__(self, root):
        self.files = {}
        for m in MAPS:
            d = os.path.join(root, m.lower())
            for n in os.listdir(d) if os.path.isdir(d) else ():
                self.files[f"world\\maps\\{m.lower()}\\{n.lower()}"] = os.path.join(d, n)

    tiles = Source.tiles

    def read(self, key):
        path = self.files.get(key)
        return open(path, "rb").read() if path else None


def load_listfile(path, wanted=None):
    names = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            fdid, _, name = line.rstrip("\n").partition(";")
            if fdid.isdigit():
                names[int(fdid)] = name.lower().replace("/", "\\")
    return names


def chunks(data):
    i = 0
    while i + 8 <= len(data):
        tag, size = data[i:i + 4][::-1], struct.unpack_from("<I", data, i + 4)[0]
        yield tag, i + 8, size
        i += 8 + size


def names(data, off, size):
    return {n.decode("latin1").lower().replace("/", "\\") for n in data[off:off + size].split(b"\0") if n}


def parse(root, tex=None, obj=None, fdids=None):
    """{'h': {(ix, iy): heights}, 'holes': set, 'liquid': set, 'tex': set, 'models': Counter}
    fdids: listfile names for later tiles that name textures (MDID) and models (MDDF/MODF) by file id."""
    out = {"h": {}, "holes": set(), "liquid": set(), "tex": set(), "models": collections.Counter()}
    mmdx, mwmo, mddf, modf = [], [], 0, 0

    def objects(data):
        nonlocal mddf, modf
        for tag, off, size in chunks(data):
            if tag == b"MMDX":
                mmdx.extend(n.decode("latin1").lower() for n in data[off:off + size].split(b"\0") if n)
            elif tag == b"MWMO":
                mwmo.extend(n.decode("latin1").lower() for n in data[off:off + size].split(b"\0") if n)
            elif tag == b"MDDF":
                ids = [struct.unpack_from("<I", data, off + 36 * k)[0] for k in range(size // 36)]
                out["models"].update(by_id(ids, mmdx))
                mddf += size // 36
            elif tag == b"MODF":
                ids = [struct.unpack_from("<I", data, off + 64 * k)[0] for k in range(size // 64)]
                out["models"].update(by_id(ids, mwmo))
                modf += size // 64

    def by_id(ids, table):
        if table or fdids is None:
            return [table[k] for k in ids if k < len(table)]
        # shortcut: a .mdx/.m2 name and its retail file id are the same model only if the listfile spells it alike
        return [re.sub(r"\.mdx$", ".m2", fdids.get(k, f"fdid {k}")) for k in ids]

    for tag, off, size in chunks(root):
        if tag == b"MCNK":
            flags, ix, iy = struct.unpack_from("<III", root, off)
            holes = struct.unpack_from("<I", root, off + 0x3C)[0] & 0xFFFF
            z = struct.unpack_from("<f", root, off + 0x68 + 8)[0]
            if holes:
                out["holes"].add((ix, iy))
            if flags & 0x3C:            # old MCLQ liquid flags
                out["liquid"].add((ix, iy))
            for stag, soff, ssize in chunks(root[off + 128:off + size]):
                if stag == b"MCVT" and ssize >= 580:
                    base = off + 128 + soff
                    out["h"][(ix, iy)] = [z + v for v in struct.unpack_from("<145f", root, base)]
                    break
        elif tag == b"MH2O":
            for k in range(256):
                ofs, layers, _ = struct.unpack_from("<III", root, off + 12 * k)
                if layers:
                    out["liquid"].add((k % 16, k // 16))
        elif tag == b"MTEX" and tex is None:
            out["tex"] = names(root, off, size)
    if tex is not None:
        for tag, off, size in chunks(tex):
            if tag == b"MTEX":
                out["tex"] = names(tex, off, size)
            elif tag == b"MDID" and fdids is not None and not out["tex"]:
                ids = struct.unpack_from(f"<{size // 4}I", tex, off)
                out["tex"] = {re.sub(r"_s\.blp$", ".blp", fdids.get(i, f"fdid {i}")) for i in ids}
    objects(obj if obj is not None else root)
    return out


def jaccard(a, b):
    return 1.0 if not a and not b else len(a & b) / len(a | b)


def compare(a, b):
    """mean |dz| over shared chunks, max, chunks whose mean |dz| > 2, texture and model Jaccard, liquid chunks changed"""
    diffs = []
    for key, ha in a["h"].items():
        hb = b["h"].get(key)
        if hb:
            diffs.append(sum(abs(x - y) for x, y in zip(ha, hb)) / 145)
    mean = sum(diffs) / len(diffs) if diffs else 0.0
    return {"dz": round(mean, 2), "dz_max": round(max(diffs, default=0.0), 2), "moved": sum(d > 2 for d in diffs),
            "tex": round(jaccard(a["tex"], b["tex"]), 2),
            "models": round(jaccard(set(a["models"]), set(b["models"])), 2),
            "liquid": len(a["liquid"] ^ b["liquid"]), "holes": len(a["holes"] ^ b["holes"])}


def differs(d):
    return d["moved"] >= 8 or d["tex"] < 0.7 or d["models"] < 0.7 or d["liquid"] >= 16


def area_of(root):
    c = collections.Counter()
    for tag, off, size in chunks(root):
        if tag == b"MCNK":
            c[struct.unpack_from("<I", root, off + 0x34)[0]] += 1
    return c.most_common(1)[0][0] if c else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out")
    p.add_argument("--client", default=r"C:\Users\Medviten\Desktop\WowSquished-256-bit\Data")
    p.add_argument("--cata", default=r"D:\Downloads\Torrents\World of Warcraft - Cataclysm 4.3.4 (15595)\Data")
    p.add_argument("--stock-dbc", default=os.path.join(HERE, "..", "..", "..", "References", "original-client-dbc"))
    p.add_argument("--forever", help="WoW Forever's split tiles (azeroth/, kalimdor/) in Cataclysm's place")
    p.add_argument("--listfile", help="community listfile, for --forever's file ids")
    p.add_argument("--cata-dbc", default=os.path.join(HERE, "..", "..", "..", "References", "Cataclysm", "Cataclysm_data",
                                                      "dbc"), help="for the names of Cataclysm's areas")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)

    stock = Source([os.path.join(a.client, "patch-3.mpq")])
    oa = Source([os.path.join(a.client, "patch-OA-maps.MPQ")])
    if a.forever:
        cata, fdids = FolderSource(a.forever), load_listfile(a.listfile)
    else:
        cata, fdids = Source([os.path.join(a.cata, "world.MPQ"), os.path.join(a.cata, "world2.MPQ")]), None
    st, ot, ct = stock.tiles(), oa.tiles(), cata.tiles()
    print(f"tiles: stock {len(st)}, OA {len(ot)}, Cataclysm {len(ct)}")

    areas = {}
    for path in (os.path.join(a.cata_dbc, "AreaTable.dbc"), os.path.join(a.stock_dbc, "AreaTable.dbc")):  # stock wins
        dbc = Dbc(path)
        areas.update({r[0]: (r[2], dbc.s(r[11])) for r in dbc.records})

    def zone(area):
        parent = areas.get(area, (0, ""))[0]
        return areas.get(parent or area, (0, f"area {area}"))[1]

    rows, per_zone = [], collections.defaultdict(lambda: [0, 0])
    keys = sorted(set(st) | set(ot) | set(ct))
    for n, key in enumerate(keys, 1):
        m, x, y = key
        row = {"map": m, "x": x, "y": y, "stock": key in st, "oa": key in ot, "cata": key in ct}
        s_root = stock.read(st[key]) if key in st else None
        o_root = oa.read(ot[key]) if key in ot else None
        s = parse(s_root) if s_root else None
        o = parse(o_root) if o_root else None
        c = None
        if key in ct:
            base = ct[key][:-4]
            c_root = cata.read(ct[key])
            if c_root:
                c = parse(c_root, cata.read(base + "_tex0.adt") or b"", cata.read(base + "_obj0.adt") or b"", fdids)
        row["zone"] = zone(area_of(s_root or o_root or b""))
        if s and o:
            d = compare(s, o)
            row.update({"oa_dz": d["dz"], "oa_tex": d["tex"], "oa_models": d["models"]})
            row["oa_is_stock"] = d["dz"] < 0.05 and d["tex"] == 1.0 and d["models"] == 1.0
        if s and c:
            d = compare(s, c)
            row.update({f"cata_{k}": v for k, v in d.items()})
            row["cata_changed"] = differs(d)
        if o and c:
            # what the phase changes for the player: Cataclysm's tile against the one Open Azeroth shows now
            d = compare(o, c)
            row.update({f"swap_{k}": v for k, v in d.items()})
            row["candidate"] = differs(d)
            if row["candidate"]:
                per_zone[(m, row["zone"])][0 if s else 1] += 1
        rows.append(row)
        if n % 200 == 0:
            print(f"{n}/{len(keys)}")

    fields = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("map", "x", "y", "zone"), k))
    with open(os.path.join(a.out, "tiles.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    cand = [r for r in rows if r.get("candidate")]
    lines = [f"{len(cand)} tiles where Cataclysm's differs from Open Azeroth's; 'WotLK zone' = stock has the tile too, "
             f"'OA-only' = terrain WotLK didn't have",
             f"{'map':9} {'zone':32} WotLK-zone  OA-only"]
    for (m, z), (c, e) in sorted(per_zone.items(), key=lambda kv: (-kv[1][0], kv[0])):
        lines.append(f"{m:9} {z[:32]:32} {c:10}  {e}")
    open(os.path.join(a.out, "zones.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    main()
