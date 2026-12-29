#!/usr/bin/env python3
"""Move Turtle WoW's whole new islands out of the Turtle World phase (F-161) into the normal Eastern Kingdoms and
Kalimdor: terrain swaps are for land that changes, and these lie where everyone else has open sea.

  python -I turtle_islands.py WHE_COMMON BASE_DIR [MD5TRANSLATE_SQL ...]

Run after turtle_client.py, adt_big_alpha.py, adt_unique_ids.py and adt_strip_empty_mcsh.py. BASE_DIR has Azeroth/ and
Kalimdor/, each with the <Map>.wdl the client uses without this (Azeroth's from F-162's modpak, so Harandar stays on
the horizon; Kalimdor's from patch-OA-ocean.MPQ), and in Azeroth/ Open Azeroth's own Azeroth_<x>_<y>.adt for the
FOREVER_OWN tiles below and their minimaps as map<x>_<y>.blp. Safe to rerun.

- ISLANDS' tiles (and minimaps) go from the swap maps to modpaks/F-161_turtle-world, which deploy-dbc.sh copies into
  the realm's patch. Tyrandas and the Isle of Eternal Autumn stay in the phase: their tiles also hold changed mainland
- The Cataclysm's and Forever's swap tiles there are bare sea floor and would cut the islands up: removed. Forever has
  Gillijim islands of its own, so south of row 52 it keeps its tiles and gets the plain sea where it has none
- Writes the <Map>.wdl with the islands on the horizon. The WDTs need no change (Open Azeroth's list every tile), but
  the swap maps' do: run swap_wdt.py for all six afterwards
- Drops the INSERT rows of MD5TRANSLATE_SQL (F-153's and F-161's) whose swap minimap is no longer there"""
import os, re, shutil, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from map_add_tiles import mare  # noqa: E402
from wdl_fill import area_blocks, chunks  # noqa: E402

box = lambda x0, x1, y0, y1: {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
ISLANDS = {   # tile boxes; what the Turtle swap doesn't have in them is skipped
    # Balor, Crown Island, Lapidis, Kazon, the Southsea Sandbar, Gillijim. Not the coast of Stranglethorn (land there)
    "Azeroth": box(23, 28, 45, 59) - {(27, 50), (27, 52), (28, 45), (28, 46), (28, 51)},
    # Blackstone Island; Tel'Abim and the Jagged Isles; Icepoint Rock
    "Kalimdor": box(44, 47, 30, 34) | box(43, 50, 43, 50) | box(43, 44, 5, 6),
}
FOREVER_OWN = {"Azeroth": box(23, 28, 52, 59) - {(27, 52)}, "Kalimdor": set()}


def move(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)


def prune(common, sql):
    s, dropped = open(sql, encoding="utf8").read(), 0
    kept = []
    for line in s.split("\n"):
        m = re.match(r"\('[^']*', '(\w+)\\\\(map\d+_\d+\.blp)', '\w+'\)([,;])$", line)
        if m and m.group(1).endswith(("Cata", "Turtle")) and not os.path.isfile(os.path.join(
                common, "patch-%sWorld.MPQ" % re.search("Cata|Turtle", m.group(1))[0], "Textures", "Minimap", *m.groups()[:2])):
            dropped += 1
            if m.group(3) == ";":
                assert kept[-1].endswith(","), "a whole INSERT would go"
                kept[-1] = kept[-1][:-1] + ";"
            continue
        kept.append(line)
    open(sql, "w", encoding="utf8", newline="\n").write("\n".join(kept))
    print("%s: %d rows dropped" % (os.path.basename(sql), dropped))


def main(common, base, *sqls):
    pak = os.path.join(common, "modpaks", "F-161_turtle-world")
    for name, islands in ISLANDS.items():
        tile = lambda patch, tag, t: os.path.join(common, patch, "World", "Maps", name + tag, "%s%s_%d_%d.adt" % (name, tag, *t))
        mini = lambda patch, tag, t: os.path.join(common, patch, "Textures", "Minimap", name + tag, "map%02d_%02d.blp" % t)
        out = lambda t: os.path.join(pak, "World", "Maps", name, "%s_%d_%d.adt" % (name, *t))
        moved = cut = filled = 0
        for t in sorted(islands):
            if os.path.isfile(tile("patch-TurtleWorld.MPQ", "Turtle", t)):
                move(tile("patch-TurtleWorld.MPQ", "Turtle", t), out(t))
                if os.path.isfile(mini("patch-TurtleWorld.MPQ", "Turtle", t)):
                    move(mini("patch-TurtleWorld.MPQ", "Turtle", t),
                         os.path.join(pak, "Textures", "Minimap", name, "map%02d_%02d.blp" % t))
                moved += 1
            if not os.path.isfile(out(t)):
                continue
            for patch, tag in (("patch-CataWorld.MPQ", "Cata"), ("patch-ForeverWorld.MPQ", "Forever")):
                if tag == "Forever" and t in FOREVER_OWN[name]:
                    if not os.path.isfile(tile(patch, tag, t)):
                        shutil.copyfile(os.path.join(base, name, "%s_%d_%d.adt" % (name, *t)), tile(patch, tag, t))
                        shutil.copyfile(os.path.join(base, name, "map%02d_%02d.blp" % t), mini(patch, tag, t))
                        filled += 1
                    continue
                for p in (tile(patch, tag, t), mini(patch, tag, t)):
                    if os.path.isfile(p):
                        os.remove(p)
                        cut += p.endswith(".adt")
        wdl = open(os.path.join(base, name, name + ".wdl"), "rb").read()
        maof = next(at for tag, at, _ in chunks(wdl) if tag == "MAOF")
        blocks = area_blocks(wdl, struct.unpack_from("<4096I", wdl, maof + 8))
        here = [t for t in sorted(islands) if os.path.isfile(out(t))]
        for x, y in here:
            blocks[y * 64 + x] = b"ERAM" + struct.pack("<I545h", 1090, *mare(open(out((x, y)), "rb").read()))
        offsets, body, at = [], bytearray(), maof + 8 + 4096 * 4
        for i in range(4096):
            offsets.append(at + len(body) if i in blocks else 0)
            body += blocks.get(i, b"")
        with open(os.path.join(pak, "World", "Maps", name, name + ".wdl"), "wb") as f:
            f.write(wdl[:maof] + b"FOAM" + struct.pack("<I4096I", 4096 * 4, *offsets) + body)
        print("%s: %d island tiles (%d moved now), %d Cataclysm/Forever tiles removed, %d sea tiles added to Forever" % (
            name, len(here), moved, cut, filled))
    for sql in sqls:
        prune(common, sql)


if __name__ == "__main__":
    main(*sys.argv[1:])
