#!/usr/bin/env python3
"""Hide single doodads of a WMO: moved 10,000 yards down in the root file, so the groups' doodad indices stay valid.

  python wmo_hide_doodad.py ROOT.wmo OUT.wmo NAME X Y Z [NAME X Y Z ...]

NAME is part of the model's path (any case), X Y Z its position in the WMO (within 1 yard). Each must match exactly one
doodad. F-176 removes the Deeprun Tram's portal swirls with it."""
import math, struct, sys


def main():
    args = sys.argv[3:]
    if not args or len(args) % 4:
        sys.exit(__doc__)
    data = bytearray(open(sys.argv[1], "rb").read())
    chunks, at = {}, 0
    while at + 8 <= len(data):
        size = struct.unpack_from("<I", data, at + 4)[0]
        chunks[bytes(data[at:at + 4][::-1]).decode("latin1")] = (at + 8, size)
        at += 8 + size
    names, (start, size) = chunks["MODN"][0], chunks["MODD"]
    for k in range(0, len(args), 4):
        wanted, point, found = args[k].lower(), tuple(map(float, args[k + 1:k + 4])), []
        for o in range(start, start + size, 40):
            name_at = names + (struct.unpack_from("<I", data, o)[0] & 0xFFFFFF)
            name = data[name_at:data.index(0, name_at)].decode("latin1").lower()
            if wanted in name and math.dist(struct.unpack_from("<3f", data, o + 4), point) < 1:
                found.append(o)
        if len(found) != 1:
            sys.exit(f"{args[k]} at {point}: {len(found)} doodads match, expected 1")
        z = struct.unpack_from("<f", data, found[0] + 12)[0]
        struct.pack_into("<f", data, found[0] + 12, z - 10000)
        print(f"hid {args[k]} at {point} (doodad {(found[0] - start) // 40})")
    with open(sys.argv[2], "wb") as out:
        out.write(data)


if __name__ == "__main__":
    main()
