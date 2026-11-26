#!/usr/bin/env python3
"""Which files do the shipped map files reference that no shipped patch provides?

  python -I shipped_refs.py MANIFEST CLIENT_DIR OUT_TSV [ARCHIVE.MPQ...]

MANIFEST is the launcher's manifest.json (WoWLauncher tools/whe_publish.py); CLIENT_DIR the client it was built from.
Starts from every ADT/WDT, WMO and M2 in the manifest's folder patches (Data/patch-*.MPQ/) and follows their textures,
doodads, WMOs, group files, .skin and external .anim files. A name passes when a shipped folder patch or a shipped
MPQ (checked by name hash) has it. Files only in an MPQ are not opened (stock archives are taken as complete), except
in the shipped ARCHIVEs named after OUT_TSV (e.g. patch-OA-maps.MPQ): their map files, found by their (listfile),
are scanned too, where they outrank the folder patches (alphabetical patch order, as the client).
Writes one line per missing name: name, referrer count, up to three referrers."""
import collections, json, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_f013_assets import Archive  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
from mpq_extract import extract  # noqa: E402

if len(sys.argv) < 4:
    sys.exit(__doc__)
manifest, client, out = sys.argv[1:4]
scan = {a.lower() for a in sys.argv[4:]}
m = json.load(open(manifest, encoding="utf-8"))
paths = [f["path"] for f in m["files"]]

folder = {}          # UPPER backslash rel -> (patch, local path); later patch name wins (alphabetical, as the client)
archives = []
for p in sorted(paths, key=lambda p: p.lower()):
    mm = re.match(r"Data/(patch-[^/]+\.MPQ)/(.+)$", p, re.I)
    if mm:
        folder[mm.group(2).replace("/", "\\").upper()] = (mm.group(1), os.path.join(client, p))
    elif p.lower().endswith(".mpq"):
        archives.append(os.path.join(client, p))
opened = []
for a in archives:
    try:
        opened.append((os.path.basename(a), Archive(a)))
    except BaseException as e:  # noqa: BLE001
        print("cannot open", a, e)
def norm(name):
    name = name.replace("/", "\\").strip("\0 ").upper()
    if name.endswith((".MDX", ".MDL")):
        name = name[:-4] + ".M2"
    return name


inside = {}  # UPPER name -> (archive name, archive path) for scanned archives whose copy outranks the folders
for a in archives:
    n = os.path.basename(a)
    if n.lower() not in scan:
        continue
    scan.discard(n.lower())
    listing = extract(a, "(listfile)")
    if listing is None:
        sys.exit(n + " has no (listfile)")
    for line in listing.decode("latin-1").splitlines():
        k = norm(line)
        if k and (k not in folder or n.lower() > folder[k][0].lower()):
            inside[k] = (n, a)
    print(n, "scanned:", sum(1 for v in inside.values() if v[0] == n), "files it provides")
if scan:
    sys.exit("not shipped: " + ", ".join(sorted(scan)))
print(len(folder), "folder files;", len(opened), "archives:", ", ".join(n for n, _ in opened))


def provided(name):
    return name in folder or any(a.has(name) for _, a in opened)


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        tag, n = d[i:i + 4][::-1], struct.unpack_from("<I", d, i + 4)[0]
        yield tag, d[i + 8:i + 8 + n]
        i += 8 + n


def strings(b):
    return [s.decode("latin-1") for s in b.split(b"\0") if s.strip()]


def at(b, o):
    e = b.find(b"\0", o)
    return b[o:e if e >= 0 else len(b)].decode("latin-1")


def refs_of(name, d):
    ext = name.rsplit(".", 1)[-1]
    r = []
    if ext in ("ADT", "WDT"):
        for tag, b in chunks(d):
            if tag in (b"MTEX", b"MMDX", b"MWMO"):
                r += strings(b)
    elif ext == "WMO" and not re.search(r"_\d{3}\.WMO$", name):
        c = dict((t, b) for t, b in chunks(d))
        if b"MOHD" in c:
            groups = struct.unpack_from("<I", c[b"MOHD"], 4)[0]
            r += [name[:-4] + "_%03d.wmo" % g for g in range(groups)]
        tx = c.get(b"MOTX", b"")
        mt = c.get(b"MOMT", b"")
        for k in range(0, len(mt) - 63, 64):
            for o in (0x0C, 0x18):
                ofs = struct.unpack_from("<I", mt, k + o)[0]
                if ofs < len(tx) and at(tx, ofs).strip():
                    r.append(at(tx, ofs))
        dn, dd = c.get(b"MODN", b""), c.get(b"MODD", b"")
        for k in range(0, len(dd) - 39, 40):
            ofs = struct.unpack_from("<I", dd, k)[0] & 0xFFFFFF
            if ofs < len(dn) and at(dn, ofs).strip():
                r.append(at(dn, ofs))
        if c.get(b"MOSB", b"").strip(b"\0"):
            r.append(at(c[b"MOSB"], 0))
    elif ext == "M2" and d[:4] == b"MD20":
        base = name[:-3]
        nseq, oseq = struct.unpack_from("<2I", d, 28)
        if struct.unpack_from("<I", d, 4)[0] <= 264:
            nviews = struct.unpack_from("<I", d, 68)[0]
            r += [base + "%02d.skin" % v for v in range(nviews)]
            for k in range(nseq):
                sid, var, _, _, fl = struct.unpack_from("<2HIfI", d, oseq + 64 * k)
                if not fl & 0x20 and not fl & 0x40:
                    r.append(base + "%04d-%02d.anim" % (sid, var))
        ntex, otex = struct.unpack_from("<2I", d, 80)
        for k in range(ntex):
            typ, _, ln, lo = struct.unpack_from("<4I", d, otex + 16 * k)
            if typ == 0 and ln > 1:
                r.append(d[lo:lo + ln].split(b"\0")[0].decode("latin-1"))
    return r


missing = collections.defaultdict(set)   # missing name -> referrers
seen, todo = set(), [k for k in list(folder) + list(inside) if k.endswith((".ADT", ".WDT", ".WMO", ".M2"))]
parsed = 0
while todo:
    name = todo.pop()
    if name in seen:
        continue
    seen.add(name)
    if name in inside:
        source, d = inside[name][0], extract(inside[name][1], name)
        if d is None:
            continue  # a (listfile) name the archive doesn't hold
    elif name in folder:
        source = folder[name][0]
        try:
            d = open(folder[name][1], "rb").read()
        except OSError as e:
            missing[name].add("(unreadable locally: %s)" % e)
            continue
    else:
        continue  # only in an unscanned archive (stock): assumed complete
    parsed += 1
    for ref in refs_of(name, d):
        rn = norm(ref)
        if not provided(rn):
            missing[rn].add(source + "\\" + name)
        elif rn.endswith((".WMO", ".M2")):
            todo.append(rn)
print("parsed", parsed, "files;", len(missing), "missing names")
with open(out, "w", encoding="utf-8") as f:
    for n in sorted(missing):
        rs = sorted(missing[n])
        f.write("%s\t%d\t%s\n" % (n, len(rs), " | ".join(rs[:3])))
