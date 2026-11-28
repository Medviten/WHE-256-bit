#!/usr/bin/env python3
"""Extract the Cataclysm split ADTs of F-153's tiles from the 4.3.4 client, for cata_adt_to_wotlk.py.

  python -I cata_phase_extract.py SELECTED_CSV OUT_DIR [--cata DATA]

SELECTED_CSV: map,x,y rows (cata_phase_inventory.py's tiles.csv filtered to the phase's tiles). Writes
OUT_DIR/<Map>/<Map>_<x>_<y>.adt, _tex0.adt and _obj0.adt from world.MPQ, world2.MPQ winning."""
import argparse, csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cata_phase_inventory import Source  # noqa: E402

NAMES = {"azeroth": "Azeroth", "kalimdor": "Kalimdor"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("selected")
    p.add_argument("out")
    p.add_argument("--cata", default=r"D:\Downloads\Torrents\World of Warcraft - Cataclysm 4.3.4 (15595)\Data")
    a = p.parse_args()
    cata = Source([os.path.join(a.cata, "world.MPQ"), os.path.join(a.cata, "world2.MPQ")])
    done = missing = 0
    for row in csv.DictReader(open(a.selected, encoding="utf-8")):
        name = NAMES[row["map"]]
        folder = os.path.join(a.out, name)
        os.makedirs(folder, exist_ok=True)
        for suffix in ("", "_tex0", "_obj0"):
            base = f"{name}_{row['x']}_{row['y']}{suffix}.adt"
            data = cata.read(f"world\\maps\\{name.lower()}\\{base.lower()}")
            if data is None:
                print("missing", base)
                missing += 1
                continue
            open(os.path.join(folder, base), "wb").write(data)
            done += 1
    print(f"{done} files written, {missing} missing")


if __name__ == "__main__":
    main()
