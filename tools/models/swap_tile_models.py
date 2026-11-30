#!/usr/bin/env python3
"""Models, WMOs and terrain textures that terrain swap tiles use but the client doesn't have, and where else they can be found.

  python -I swap_tile_models.py TILE_DIR [TILE_DIR ...] [--client DATA] [--source DIR ...] [--copy OUT_DIR]

Reads every *.adt's MMDX/MWMO/MTEX names, and looks each up in the client's archives (Data\\*.MPQ files) and folder
patches (Data\\*.MPQ folders), as the client would. Missing ones are then looked up (case-insensitively) in each
--source folder (extracted asset dumps such as D:\\WoW\\Cataclysm_Assets\\Work or D:\\WoW\\Open Azeroth\\Work).
--copy copies what a source has into OUT_DIR at the same path (an M2 with its .skin files and the textures nothing
else is checked for: the caller converts and checks them). Prints a summary and writes TILE_DIR's parent/missing.txt."""
import argparse, glob, os, re, shutil, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "checks"))
from mpq_unpack import Archive  # noqa: E402


def adt_models(path):
    b = open(path, "rb").read()
    out, i = set(), 0
    while i + 8 <= len(b):
        tag, size = b[i:i + 4][::-1], struct.unpack_from("<I", b, i + 4)[0]
        if tag in (b"MMDX", b"MWMO", b"MTEX"):  # MTEX: terrain textures, copied as they are
            out |= {n.decode("latin1").replace("/", "\\").lower() for n in b[i + 8:i + 8 + size].split(b"\0") if n}
        i += 8 + size
    return {re.sub(r"\.mdx$", ".m2", n) for n in out}


def client_files(data):
    have = set()
    for path in glob.glob(os.path.join(data, "*.[Mm][Pp][Qq]")) + glob.glob(os.path.join(data, "*", "*.[Mm][Pp][Qq]")):
        if os.path.isdir(path):
            for root, _, files in os.walk(path):
                for f in files:
                    have.add(os.path.relpath(os.path.join(root, f), path).replace("/", "\\").lower())
            continue
        try:
            raw = Archive(path).read("(listfile)") or b""
        except Exception:
            continue
        have |= {n.strip().replace("/", "\\").lower() for n in raw.decode("latin1").replace("\r", "\n").split("\n") if n.strip()}
    return have


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tiles", nargs="+")
    p.add_argument("--client", default=r"C:\Users\Medviten\Desktop\WowSquished-256-bit\Data")
    p.add_argument("--source", nargs="*", default=[r"D:\WoW\Cataclysm_Assets\Work", r"D:\WoW\Open Azeroth\Work"])
    p.add_argument("--copy")
    a = p.parse_args()
    wanted = set()
    for d in a.tiles:
        for f in glob.glob(os.path.join(d, "*.adt")):
            wanted |= adt_models(f)
    have = client_files(a.client)
    missing = sorted(n for n in wanted if n not in have)
    print(f"{len(wanted)} models/WMOs/terrain textures used, {len(missing)} not in the client")

    index = {}
    for src in a.source:
        for root, _, files in os.walk(src):
            for f in files:
                full = os.path.join(root, f)
                index.setdefault(os.path.relpath(full, src).replace("/", "\\").lower(), full)
    found, lines = 0, []
    for n in missing:
        hit = index.get(n)
        lines.append(f"{'found ' if hit else 'none  '} {n}" + (f"  <- {hit}" if hit else ""))
        if hit:
            found += 1
            if a.copy:
                stem = n[:-3] if n.endswith(".m2") else n[:-4]
                extra = [k for k in index if k.startswith(stem) and (k.endswith(".skin") or re.match(re.escape(stem) + r"_\d{3}\.wmo$", k))]
                for k in [n] + extra:
                    dst = os.path.join(a.copy, *k.split("\\"))
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copyfile(index[k], dst)
    out = os.path.join(os.path.dirname(os.path.abspath(a.tiles[0])), "missing.txt")
    if a.copy:
        # the textures the copied models and WMOs use that the client doesn't have either
        textures = set()
        for root, _, files in os.walk(a.copy):
            for f in files:
                textures |= model_textures(os.path.join(root, f))
        tex_missing = sorted(t for t in textures if t not in have)
        tex_found = 0
        for t in tex_missing:
            hit = index.get(t)
            lines.append(f"{'found ' if hit else 'none  '} {t}" + (f"  <- {hit}" if hit else ""))
            if hit:
                tex_found += 1
                dst = os.path.join(a.copy, *t.split("\\"))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(hit, dst)
        print(f"textures: {len(textures)} used by the copied files, {len(tex_missing)} not in the client, "
              f"{tex_found} copied from the sources, {len(tex_missing) - tex_found} nowhere")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"{found} of them in the sources, {len(missing) - found} nowhere; list: {out}")


def model_textures(path):
    """BLP names an M2 (version 264: texture definitions at 0x50) or a WMO root (MOTX) names."""
    b = open(path, "rb").read()
    names = set()
    if b[:4] == b"MD20" and len(b) > 0x58:
        n, ofs = struct.unpack_from("<II", b, 0x50)
        for k in range(min(n, 256)):
            _, _, length, at = struct.unpack_from("<IIII", b, ofs + 16 * k)
            if length > 1:
                names.add(b[at:at + length - 1].decode("latin1"))
    elif b[:4] == b"REVM":
        i = 0
        while i + 8 <= len(b):
            tag, size = b[i:i + 4][::-1], struct.unpack_from("<I", b, i + 4)[0]
            if tag == b"MOTX":
                names |= {n.decode("latin1") for n in b[i + 8:i + 8 + size].split(b"\0") if n}
            i += 8 + size
    return {n.replace("/", "\\").lower() for n in names if n.lower().endswith(".blp")}


if __name__ == "__main__":
    main()
