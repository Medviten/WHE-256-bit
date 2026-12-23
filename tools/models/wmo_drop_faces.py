#!/usr/bin/env python3
"""Remove invisible collision faces from a WMO group file: each face's three corners point at one vertex, so it has no
area and blocks nothing. The BSP and render batches stay as they are.

  python wmo_drop_faces.py GROUP_NNN.wmo OUT.wmo FACE [FACE ...]

FACE is the face's index in MOPY/MOVI. Only collision-only faces (material 0xFF) are taken. F-176 removes the walls
Blizzard put across the Deeprun Tram's entrance corridors behind the portals with it."""
import struct, sys


def chunks(data, at, end):
    found = {}
    while at + 8 <= end:
        size = struct.unpack_from("<I", data, at + 4)[0]
        found[bytes(data[at:at + 4][::-1]).decode("latin1")] = (at + 8, size)
        at += 8 + size
    return found


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    data = bytearray(open(sys.argv[1], "rb").read())
    start, size = chunks(data, 0, len(data))["MOGP"]
    group = chunks(data, start + 68, start + size)
    mopy, movi = group["MOPY"][0], group["MOVI"][0]
    for face in map(int, sys.argv[3:]):
        if face >= group["MOPY"][1] // 2 or data[mopy + 2 * face + 1] != 0xFF:
            sys.exit(f"face {face}: not a collision-only face")
        first = struct.unpack_from("<H", data, movi + 6 * face)[0]
        struct.pack_into("<3H", data, movi + 6 * face, first, first, first)
    open(sys.argv[2], "wb").write(data)


if __name__ == "__main__":
    main()
