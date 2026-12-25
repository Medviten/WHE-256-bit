#!/usr/bin/env python3
"""Copy or convert the Cataclysm client files F-175's displays name into WHE-common's patch-CataWorld.MPQ.

  python -I cata_world_assets.py [--modpak DIR] [--stage DIR] [--client DATA] [--copy] [--convert]
                                 [--assets LIST] [--dest DIR]   (F-189's hulls: ships_assets.txt, patch-A.MPQ)

The wanted files are MODPAK/cata_assets.txt, which tools/races/cata_world_port.py writes: models stock lacks, texture
variations and NPC bakes of the new creature displays, and the new object displays' models (M2 or WMO). The
icons, models (a helmet's every race variant) and armour textures of its dbc/*itemdisplayinfo.sql come too. Each wanted
file, and the textures, skins, .anim files, WMO groups and WMO doodads it names in turn, is
- present: WHE-common's patch-A.MPQ / patch-CataWorld.MPQ or the stock client's MPQs have it (the other ports'
  patches don't count: a player can lack them)
- in Cataclysm_Assets or Open Azeroth's extracted work: copied as it is (a model of another version than 264 is skipped)
- in the 4.3.4 client's MPQs: textures and WMOs copied as they are, M2s staged in --stage for wotlkconv
- missing: listed.
Without --copy it only counts. --convert runs wotlkconv over the stage (tools/models/mop_assets.py's convert:
m2_unshare_tracks.py and m2_restore_anim_refs.py included) and copies the result in too. Then rerun
cata_world_port.py, which takes a model stock lacks once WHE-common has its .m2.
"""
import argparse, glob, os, re, shutil, struct, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "checks"))
from mpq_extract import Archive as ReadArchive  # noqa: E402
from check_f013_assets import Archive  # noqa: E402
from f013_item_assets import needs, tree  # noqa: E402

B = "\\"
COMMON = "D:/GitHub/WHE-common"
STOCK_MPQS = ("patch-3.mpq", "enUS/patch-enUS-3.MPQ", "enUS/base-enus.mpq")   # the squished client's stock files
# textures a downported model names with its retail file id, and the copies of them its folder has
ALIASES = {"CREATURE\\MERCILESSONE\\MERCILESSONE_1_2869787.BLP": "creature\\mercilessone\\orbreflect_2869787.blp",
           "CREATURE\\MERCILESSONE\\MERCILESSONE_2_2869788.BLP":
               "creature\\mercilessone\\smokewispy_roundsponge_edit_2869788.blp"}
# downported from a later client whose .anim files nobody has; 4.3.4's keeps every sequence in the model
NOT_FROM_WORK = ("ITEM\\OBJECTCOMPONENTS\\SHOULDER\\LSHOULDER_MAIL_COMMON_B_02",)
DEST = os.path.join(COMMON, "patch-CataWorld.MPQ")
WORK = ("D:/WoW/Cataclysm_Assets/Work", "D:/WoW/Open Azeroth/Work")
C434 = "D:/Downloads/Torrents/World of Warcraft - Cataclysm 4.3.4 (15595)/Data"
# newest first: the first archive with a full copy (not a PTCH patch) wins
MPQS = [os.path.join(C434, n) for n in ("wow-update-base-15595.MPQ", "wow-update-base-15354.MPQ",
                                         "wow-update-base-15211.MPQ")] + \
    ["D:/wow-scratch/cata434/Data/expansion3.MPQ"] + \
    [os.path.join(C434, n) for n in ("world2.MPQ", "world.MPQ", "art.MPQ", "expansion1.MPQ", "base-Win.MPQ")]


def m2_refs(data, stem):
    """Textures, skins and external .anim files an M2 (MD20, version 264 or 272) names."""
    out = []
    n, ofs = struct.unpack_from("<II", data, 0x50)
    for k in range(min(n, 256)):
        _, _, length, at = struct.unpack_from("<IIII", data, ofs + 16 * k)
        if length > 1:
            out.append(data[at:at + length - 1].decode("latin1"))
    views = struct.unpack_from("<I", data, 0x44)[0]
    out += ["%s%02d.skin" % (stem, i) for i in range(views)]
    n, ofs = struct.unpack_from("<II", data, 0x1C)
    for k in range(n):
        anim, sub = struct.unpack_from("<HH", data, ofs + 64 * k)
        if not struct.unpack_from("<I", data, ofs + 64 * k + 12)[0] & 0x20:   # not in the .m2: an .anim file
            out.append("%s%04d-%02d.anim" % (stem, anim, sub))
    return out


def chunks(data):
    out, i = {}, 0
    while i + 8 <= len(data):
        tag, size = data[i:i + 4][::-1], struct.unpack_from("<I", data, i + 4)[0]
        out.setdefault(tag, data[i + 8:i + 8 + size])
        i += 8 + size
    return out


def wmo_refs(data, path):
    """Groups, textures and doodads a WMO root names."""
    c = chunks(data)
    if b"MOHD" not in c:
        return []
    stem = path[:-4]
    out = ["%s_%03d.wmo" % (stem, i) for i in range(struct.unpack_from("<I", c[b"MOHD"], 4)[0])]
    for tag in (b"MOTX", b"MODN"):
        out += [re.sub(r"\.(mdx|mdl)$", ".m2", s.decode("latin1"), flags=re.I)
                for s in c.get(tag, b"").split(b"\0") if s]
    return out


class Sources:
    def __init__(self, client):
        self.present = set()
        for r in (os.path.join(COMMON, "patch-A.MPQ"), DEST):
            self.present |= set(tree(r))
        self.archives = [Archive(os.path.join(client, p)) for p in STOCK_MPQS]
        self.work = [tree(w) for w in WORK]
        self.mpqs = [ReadArchive(p) for p in MPQS]

    def has(self, path):
        return path.upper() in self.present or any(a.has(path) for a in self.archives)

    def find(self, path):
        """('work', real path) or ('434', bytes) or None."""
        path = ALIASES.get(path.upper(), path)
        for w in self.work:
            real = None if path.upper().startswith(NOT_FROM_WORK) else w.get(path.upper())
            if real and (not real.lower().endswith(".m2") or open(real, "rb").read(8)[4:] == b"\x08\x01\0\0"):
                return "work", real
        for a in self.mpqs:
            data = a.read(path)
            if data and data[:4] != b"PTCH":
                return "434", data
        return None


def item_files(modpak, src):
    """(files, [what nobody has]) for the modpak's item displays."""
    from mop_assets import sql_rows
    races = [""] + ["_%s%s" % (r, g) for r in ("Hu", "Or", "Dw", "Ni", "Sc", "Ta", "Gn", "Tr", "Go", "Be", "Dr", "Wo")
                    for g in "MF"]
    wants = {what.upper(): (what, c) for row in
             sql_rows(glob.glob(os.path.join(modpak, "dbc", "*itemdisplayinfo.sql")), "itemdisplayinfo")
             for what, c in needs(row)}
    files, lost = [], []
    for what, candidates in wants.values():
        if what.startswith("model "):
            paths = [c + s + ".m2" for c in candidates for s in (races if B + "Head" + B in c else [""])]
            hits = [p for p in paths if src.has(p) or src.find(p)]       # every race's helmet, not only the first
        else:
            hit = next((p for p in candidates if src.has(p)), None) or next((p for p in candidates if src.find(p)), None)
            hits = [hit] if hit else []
        files += hits
        if not hits:
            lost.append(what)
    return files, lost


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modpak", default=os.path.join(HERE, "..", "..", "modpaks", "F-175_cata-world-content"))
    ap.add_argument("--stage", default="D:/wow-scratch/cata-world/models-src")
    ap.add_argument("--client", default="C:/Users/Medviten/Desktop/WowSquished-256-bit/Data")
    ap.add_argument("--copy", action="store_true")
    ap.add_argument("--convert", action="store_true")
    ap.add_argument("--assets", default="cata_assets.txt", help="the wanted files' list, in MODPAK")
    ap.add_argument("--dest", help="the WHE-common folder the files go to (patch-CataWorld.MPQ)")
    a = ap.parse_args()
    global DEST
    DEST = a.dest or DEST
    want = [line.strip() for line in open(os.path.join(a.modpak, a.assets), encoding="utf8") if line.strip()]
    start = time.time()
    src = Sources(a.client)
    print("indexed the sources in %d s" % (time.time() - start), flush=True)
    counts = {"present": 0, "copied from work": 0, "copied from 4.3.4": 0, "staged for conversion": 0}
    files, lost = item_files(a.modpak, src)
    print("item displays: %d files, nobody has %d: %s" % (len(files), len(lost), ", ".join(sorted(lost)[:60])), flush=True)
    missing, seen, queue = [], set(), want + files
    while queue:
        path = queue.pop(0).replace("/", B)
        if path.upper() in seen:
            continue
        seen.add(path.upper())
        if len(seen) % 500 == 0:
            print("%d files, %d s" % (len(seen), time.time() - start), flush=True)
        if src.has(path):
            counts["present"] += 1
            continue
        found = src.find(path)
        if not found:
            # a .skin / .anim the header names but no archive has is the model's business, not a gap worth listing
            if not path.lower().endswith((".anim",)):
                missing.append(path)
            continue
        kind, what = found
        data = open(what, "rb").read() if kind == "work" else what
        low = path.lower()
        convert = kind == "434" and low.endswith((".m2", ".skin", ".anim"))
        if low.endswith(".m2"):
            queue += m2_refs(data, path[:-3])
        elif low.endswith(".wmo") and not re.search(r"_\d{3}\.wmo$", low):
            queue += wmo_refs(data, path)
        if low.endswith((".m2", ".skin", ".anim", ".wmo")):
            print("%s %s: %s" % ("stage" if convert else "copy", what if kind == "work" else "4.3.4", path), flush=True)
        counts["staged for conversion" if convert else "copied from work" if kind == "work" else "copied from 4.3.4"] += 1
        if a.copy:
            out = os.path.join(a.stage if convert else DEST, *path.split(B))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)
    for k, v in counts.items():
        print("%s: %d" % (k, v))
    print("missing (%d): %s" % (len(missing), ", ".join(sorted(missing)[:40])))
    if a.convert:
        from mop_assets import convert
        open(os.path.join(a.stage, "listfile.csv"), "a").close()   # convert() merges it; 4.3.4 M2s name files by path
        out = convert(a.stage, "D:/wow-scratch/listfile/community-listfile.csv")
        n = 0
        for f in glob.glob(os.path.join(out, "**", "*"), recursive=True):
            if os.path.isfile(f) and not f.endswith((".csv", ".json", ".txt")):
                dest = os.path.join(DEST, os.path.relpath(f, out))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(f, dest)
                n += 1
        print("installed %d converted files into %s" % (n, DEST))


if __name__ == "__main__":
    main()
