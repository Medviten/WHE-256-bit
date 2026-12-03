#!/usr/bin/env python3
"""Build patch-Y2010.MPQ, the "pretend it's 2010" patch: it hides WHE's client changes where it can.

  python -I y2010_build.py DATA_DIR OUT.MPQ [--whe-common D:\\GitHub\\WHE-common] [--stage DIR]

DATA_DIR is a client's Data folder with the stock archives and WHE's required patches. The patch holds:
  - the stock copy of every file WHE's required patches replace with their own (character and creature models,
    helmets, sounds, icons, the race icons of character creation, login-screen textures), when it differs from stock;
  - stock CharBaseInfo.dbc, so only the stock race and class pairs can be created;
  - WHE-common's Optional/patch-Y2010.MPQ files: the stock character create and select screens, changed only under
    the hood (stock races on their stock buttons, a list that scrolls past ten characters);
  - WHE-common patch-A.MPQ's GlueXML.toc without WHE's *_CharacterCreate.lua hooks, so rebuild after it changes.
Optional patches (MoP, Exile's Reach, Open Azeroth seas and music) are left alone: a purist leaves them off.
Terrain, buildings, maps, DBCs and FrameXML are not reverted either: the realms' server data depends on them.
The name sorts after every WHE and Open Azeroth patch, so its files win."""
import argparse, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq_unpack import Archive  # noqa: E402

STOCK = ["patch-3.mpq", r"enUS\patch-enUS-3.MPQ", r"enUS\base-enUS.MPQ"]
REQUIRED = ["patch-WHE.MPQ", "patch-WHE-assets.MPQ", "patch-WHE-sounds.MPQ", "patch-OA-maps.MPQ"]
REVERT = ("character\\", "creature\\", "item\\objectcomponents\\", "sound\\", "interface\\icons\\", "interface\\glues\\models\\",
          "interface\\glues\\charactercreate\\")


def read_stock(archives, name):
    for archive in archives:
        try:
            data = archive.read(name)
        except Exception:
            data = None
        if data is not None:
            return data
    return None


def patch_names(path):
    """(name, reader) pairs of a patch, which is an MPQ or a folder named like one."""
    if os.path.isdir(path):
        for root, _, files in os.walk(path):
            for file in files:
                full = os.path.join(root, file)
                yield os.path.relpath(full, path), (lambda full=full: open(full, "rb").read())
        return
    archive = Archive(path)
    listfile = archive.read("(listfile)") or b""
    for name in listfile.decode("latin1").replace("\r", "\n").split("\n"):
        name = name.strip()
        if name and not name.startswith("("):
            yield name, (lambda name=name: archive.read(name))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data")
    parser.add_argument("out")
    parser.add_argument("--whe-common", default=r"D:\GitHub\WHE-common")
    parser.add_argument("--stage", default=r"D:\wow-scratch\y2010-stage")
    args = parser.parse_args()

    shutil.rmtree(args.stage, ignore_errors=True)
    source = os.path.join(args.whe_common, "Optional", "patch-Y2010.MPQ")
    shutil.copytree(source, args.stage)
    stock = [Archive(os.path.join(args.data, name)) for name in STOCK]

    def write(name, data):
        target = os.path.join(args.stage, *name.split("\\"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as stream:
            stream.write(data)

    toc_path = os.path.join(args.whe_common, "patch-A.MPQ", "Interface", "GlueXML", "GlueXML.toc")
    toc = [line for line in open(toc_path, "rb").read().splitlines() if not line.strip().lower().endswith(b"_charactercreate.lua")]
    write("Interface\\GlueXML\\GlueXML.toc", b"\r\n".join(toc) + b"\r\n")
    charbase = read_stock(stock, "DBFilesClient\\CharBaseInfo.dbc")
    if charbase is None:
        sys.exit("No stock CharBaseInfo.dbc in " + ", ".join(STOCK))
    write("DBFilesClient\\CharBaseInfo.dbc", charbase)

    seen = set()
    for patch in REQUIRED:
        path = os.path.join(args.data, patch)
        if not os.path.exists(path):
            sys.exit(f"Missing {path}")
        reverted = 0
        for name, read in patch_names(path):
            key = name.lower().replace("/", "\\")
            if not key.startswith(REVERT) or key in seen:
                continue
            original = read_stock(stock, name)
            if original is None:
                continue
            if read() != original:
                write(name, original)
                seen.add(key)
                reverted += 1
        print(f"{patch}: {reverted} files back to stock", flush=True)

    tools = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, "-I", os.path.join(tools, "mpq_build.py"), args.stage, args.out], check=True)


if __name__ == "__main__":
    main()
