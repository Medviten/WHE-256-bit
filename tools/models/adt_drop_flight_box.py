#!/usr/bin/env python3
"""Turn off 3.3.5a ADTs' flight box (MFBO) in place: no invisible flying ceiling or floor on those tiles.

  python -I adt_drop_flight_box.py FOLDER_OR_ADT...

Retail tiles carry MFBO planes the client turns into collision (CMap::CreateFlightBoundsFacets) when MHDR flag 0x1 is
set (CMapArea, MapArea.cpp). Nazjatar's and Harandar's sit low over the ground, an invisible ceiling for a flying
player. Clearing the flag drops them; the chunk stays where it is, nothing moves. Safe to rerun."""
import glob, os, struct, sys


def main():
    files = []
    for a in sys.argv[1:]:
        files += sorted(glob.glob(os.path.join(a, "*.adt"))) if os.path.isdir(a) else [a]
    fixed = 0
    for path in files:
        d = bytearray(open(path, "rb").read())
        assert d[12:16] == b"RDHM", path   # MHDR right after MVER
        flags = struct.unpack_from("<I", d, 20)[0]
        if flags & 1:
            struct.pack_into("<I", d, 20, flags & ~1)
            open(path, "wb").write(d)
            fixed += 1
    print(f"{fixed} of {len(files)} tiles had a flight box; turned off")


if __name__ == "__main__":
    main()
