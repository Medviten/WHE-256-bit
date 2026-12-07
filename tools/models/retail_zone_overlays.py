#!/usr/bin/env python3
"""World map overlays (explored areas) for F-149's retail zone maps: retail_map_overlays.py on each zone.

  python -I retail_zone_overlays.py CSV_DIR [--version 12.1.5.70961] [--common D:/GitHub/WHE-common] [--only Name,...]

CSV_DIR holds what retail_map_overlays.py reads, plus UiMap (<table>-<version>.csv). For every zone map in F-149's
dbc/[F-149]_worldmaparea.sql (UiMap type 3; continents and the painted Maelstrom have no overlays) it writes the
zone's overlays against F-149's own WorldMapArea row (--wma-id: the UiMap id, or RETAIL_ID_SHIFT + it) as
dbc/[F-149]_<Zone>_worldmapoverlay.sql, and their pieces next to F-149's zone art in WHE-common's
modpaks/F-149_retail-world-map/Interface/WorldMap/<Zone>. Overlays retail gives no area get the subzones the
continent's tiles put under them (ZONE_TILES, --tiles)."""
import argparse, csv, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from retail_world_map import RETAIL_ID_SHIFT, ZONE_TILES  # noqa: E402

MODPAK = os.path.join(HERE, "..", "..", "modpaks", "F-149_retail-world-map")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv_dir")
    p.add_argument("--version", default="12.1.5.70961")
    p.add_argument("--common", default="D:/GitHub/WHE-common")
    p.add_argument("--only", help="comma-separated zone map names")
    a = p.parse_args()
    with open(os.path.join(a.csv_dir, "UiMap-%s.csv" % a.version), encoding="utf-8", newline="") as fh:
        kind = {int(r["ID"]): r["Type"] for r in csv.DictReader(fh)}
    text = open(os.path.join(MODPAK, "dbc", "[F-149]_worldmaparea.sql"), encoding="utf-8").read()
    rows = re.findall(r"`id` = (\d+),\s*`map_id` = (\d+),\s*`area_id` = \d+,\s*`area_name` = '([^']+)'", text)
    only = set(a.only.split(",")) if a.only else None
    out = os.path.join(a.common, "modpaks", "F-149_retail-world-map")
    done = 0
    for wma, map_id, name in rows:
        wma, map_id = int(wma), int(map_id)
        ui = wma - RETAIL_ID_SHIFT if wma > RETAIL_ID_SHIFT else wma
        if kind.get(ui) != "3" or (only and name not in only):
            continue
        cmd = [sys.executable, "-I", os.path.join(HERE, "retail_map_overlays.py"), a.csv_dir, MODPAK, out,
               "--uimap", str(ui), "--map", str(map_id), "--name", name, "--tag", "F-149", "--version", a.version,
               "--wma-id", str(wma)]
        if map_id in ZONE_TILES:
            cmd += ["--tiles", os.path.join(a.common, ZONE_TILES[map_id])]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(("%s (UiMap %d): " % (name, ui)) + (r.stdout.strip().replace("\n", " | ") or r.stderr.strip()[-300:]))
        done += r.returncode == 0
    print("%d zones done" % done)


if __name__ == "__main__":
    main()
