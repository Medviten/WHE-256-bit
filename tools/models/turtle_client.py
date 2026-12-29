#!/usr/bin/env python3
"""F-161 Turtle World's client files: mod-turtle-content's patch-y as a patch that changes nothing for players without
the Turtle World aura.

  python -I -X utf8 turtle_client.py PATCH_Y OUT REMAP_JSON [--client DATA] [--sql MD5_SQL]

PATCH_Y is patch-y.mpq extracted (mod-turtle-content's client/Extracted MPQ files), OUT the patch folder
(WHE-common/patch-TurtleWorld.MPQ), REMAP_JSON what tools/races/turtle_world_port.py --remap wrote (area ids it moved).

- Turtle's Eastern Kingdoms and Kalimdor tiles become the terrain swap maps AzerothTurtle and KalimdorTurtle
  (World/Maps/<swap>/<swap>_x_y.adt; swap_wdt.py writes their WDTs), Turtle's own maps keep their folders. Every
  MCNK's area id goes through the port's moves (Turtle's ids that F-010/F-153 use)
- Minimaps: Turtle ships them under md5 names with its own md5translate.trs (a copy of the whole stock one). Tiles and
  WMO minimaps the client's md5translate doesn't list are written under their plain names (Textures/Minimap/<dir>/
  <name>), the continents' under the swap maps' folders; --sql writes their md5translate rows
- Every other file is copied only when the client has no file of that name: Turtle's changed stock WMOs (Deadmines,
  Wailing Caverns, Arugal's tower, ...), its Zul'Farrak tiles and re-saved stock textures are left out, so nothing
  changes for players outside the phase
- Left for later: the world map (Interface/WorldMap and WorldMapArea), DBFilesClient (the port writes those rows)
"""
import argparse, glob, json, os, re, shutil, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from swap_tile_models import client_files  # noqa: E402
from mpq_unpack import Archive  # noqa: E402

SWAP = {"azeroth": "AzerothTurtle", "kalimdor": "KalimdorTurtle"}
# Zul'Farrak and, since the 2026-12-25 release, more dungeons: Turtle's tiles replace stock ones
SKIP_MAPS = {"tanarisinstance", "monasteryinstances", "razorfendowns", "razorfenkraulinstance", "shadowfang",
             "wailingcaverns"}
SKIP_TOP = ("dbfilesclient\\", "textures\\minimap\\", "world\\maps\\", "interface\\worldmap\\", "(listfile)",
            "(attributes)")


def remap_areas(data, areas):
    d = bytearray(data)
    i = 0
    while i + 8 <= len(d):
        magic, size = struct.unpack_from("<4sI", d, i)
        if magic == b"NICM":
            for c in range(256):
                off = struct.unpack_from("<I", d, i + 8 + 16 * c)[0]
                assert d[off:off + 4] == b"KNCM"
                a = struct.unpack_from("<I", d, off + 8 + 0x34)[0]
                struct.pack_into("<I", d, off + 8 + 0x34, areas.get(a, a))
            return bytes(d)
        i += 8 + size
    raise ValueError("no MCIN")


def trs_entries(text):
    """{(dir lower, name lower): md5 file} of an md5translate.trs."""
    out, cur = {}, None
    for line in text.replace("\r", "").split("\n"):
        if line.startswith("dir: "):
            cur = line[5:].strip()
        elif "\t" in line and cur is not None:
            name, md5 = line.split("\t", 1)
            out[(cur.lower(), name.strip().lower())] = (cur, name.strip(), md5.strip())
    return out


def client_trs(data):
    have = {}
    for path in glob.glob(os.path.join(data, "*.[Mm][Pp][Qq]")) + glob.glob(os.path.join(data, "*", "*.[Mm][Pp][Qq]")):
        try:
            if os.path.isdir(path):
                f = os.path.join(path, "Textures", "Minimap", "md5translate.trs")
                raw = open(f, "rb").read() if os.path.isfile(f) else None
            else:
                raw = Archive(path).read("Textures\\Minimap\\md5translate.trs")
        except Exception:
            raw = None
        if raw:
            have.update(trs_entries(raw.decode("latin1")))
    return have


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("patch_y")
    p.add_argument("out")
    p.add_argument("remap")
    p.add_argument("--client", default=r"C:\Users\Medviten\Desktop\WowSquished-256-bit\Data")
    p.add_argument("--sql")
    a = p.parse_args()
    areas = {int(k): v for k, v in json.load(open(a.remap))["areas"].items()}
    files = {}
    for root, _, fn in os.walk(a.patch_y):
        for f in fn:
            full = os.path.join(root, f)
            files[os.path.relpath(full, a.patch_y).replace("/", "\\").lower()] = full

    # tiles
    tiles = 0
    for rel, full in files.items():
        m = re.fullmatch(r"world\\maps\\([^\\]+)\\([^\\]+)", rel)
        if not m or m.group(1) in SKIP_MAPS:
            continue
        mapdir, name = m.group(1), os.path.basename(full)
        if mapdir in SWAP:
            if not name.lower().endswith(".adt"):
                continue                      # the swap WDT comes from swap_wdt.py
            out_dir = os.path.join(a.out, "World", "Maps", SWAP[mapdir])
            name = SWAP[mapdir] + name[name.index("_"):]
        else:
            out_dir = os.path.join(a.out, "World", "Maps", os.path.basename(os.path.dirname(full)))
        os.makedirs(out_dir, exist_ok=True)
        data = open(full, "rb").read()
        if name.lower().endswith(".adt"):
            data = remap_areas(data, areas)
            tiles += 1
        open(os.path.join(out_dir, name), "wb").write(data)

    # minimaps
    trs_path = files["textures\\minimap\\md5translate.trs"]
    turtle = trs_entries(open(trs_path, "rb").read().decode("latin1"))
    stock = client_trs(a.client)
    rows, mm = [], 0
    for key, (d, name, md5) in sorted(turtle.items()):
        src = files.get("textures\\minimap\\" + md5.lower())
        if not src:
            continue
        top = d.split("\\")[0].lower()
        if top in SWAP and "\\" not in d:
            d, name = SWAP[top], SWAP[top] + name[name.index("\\"):]
        elif key in stock or top in SKIP_MAPS:
            continue
        dst = os.path.join(a.out, "Textures", "Minimap", *name.split("\\"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        rows.append((name, name, d))
        mm += 1

    # everything else the client lacks
    have = client_files(a.client)
    copied = skipped = 0
    for rel, full in files.items():
        if rel.startswith(SKIP_TOP):
            continue
        if rel in have:
            skipped += 1
            continue
        dst = os.path.join(a.out, *os.path.relpath(full, a.patch_y).replace("\\", "/").split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(full, dst)
        copied += 1
    print("%d tiles, %d minimaps, %d other files (%d the client already has left out) -> %s" % (
        tiles, mm, copied, skipped, a.out))
    if a.sql:
        q = lambda s: "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
        out = ["-- F-161 Turtle World: md5translate rows for the minimaps it ships under their plain names",
               "-- (Textures\\Minimap\\<dir>\\<name>.blp): the swap maps' tiles and Turtle's own maps and buildings.",
               "-- Generated by tools/models/turtle_client.py --sql.", ""]
        for i in range(0, len(rows), 500):   # by row: some folders (WMO\...) also hold stock rows
            out.append("DELETE FROM `md5translate` WHERE (`dir`, `src`) IN (%s);" % ", ".join(
                "(%s, %s)" % (q(d), q(s)) for s, _, d in rows[i:i + 500]))
        for i in range(0, len(rows), 500):
            out.append("INSERT INTO `md5translate` (`src`, `dst`, `dir`) VALUES\n%s;" % ",\n".join(
                "(%s, %s, %s)" % (q(s), q(t), q(d)) for s, t, d in rows[i:i + 500]))
        open(a.sql, "w", encoding="utf8", newline="\n").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
