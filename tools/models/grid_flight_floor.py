#!/usr/bin/env python3
"""Lower AzerothCore grids' kill floor below their ground (run on the server's maps folder: grid_flight_floor.py *.map).

The core kills anyone below a grid's minimum height (Map::GetMinHeight: the MFBO flight-box floor the extractor wrote,
else -500). Retail maps sink below -500 (Nazjatar's floor is at -1306, the open sea's at -1630), and the old continents'
edge tiles have floors above the sea (Northrend's at 105-207, their map-edge walls). Each grid's floor becomes at most
its lowest ground minus MARGIN where it is a trap: a floor above some of the grid's ground, or no flight bounds and ground
within NEAR of -500; a grid without flight bounds gets them (36 bytes inserted
after its height data, the later sections' offsets moved). Files are rewritten in place, so hard links stay linked.
"""
import os
import struct
import sys

MARGIN = 500        # yards below the lowest ground: WMO caves can go below the terrain
DEFAULT = -500      # MIN_HEIGHT, the core's floor for a grid without flight bounds
NEAR = 100          # a grid without flight bounds is only touched if its ground comes this close to DEFAULT
FLIGHT = 0x8        # MAP_HEIGHT_HAS_FLIGHT_BOUNDS


def height_end(b, ho):
    """(flags, lowest ground, offset of the flight bounds / end of the height data)."""
    _fourcc, flags, low, _high = struct.unpack_from("<4sIff", b, ho)
    o = ho + 16
    if not flags & 1:
        o += (129 * 129 + 128 * 128) * (4 if not flags & 6 else 2 if flags & 2 else 1)
    return flags, low, o


def floor(b):
    """The grid with its floor lowered, or None if it's already low enough."""
    ho = struct.unpack_from("<I", b, 20)[0]
    if not ho:
        return None
    flags, low, o = height_end(b, ho)
    want = max(-32768, int(low) - MARGIN)
    if flags & FLIGHT:
        mx = list(struct.unpack_from("<9h", b, o))
        mn = list(struct.unpack_from("<9h", b, o + 18))
        if max(mn) <= max(low, -32768):     # no ground under the floor (or already the lowest it can be)
            return None
        out = bytearray(b)
        struct.pack_into("<9h", out, o + 18, *[min(v, want) for v in mn])
        return bytes(out)
    if low >= DEFAULT + NEAR:
        return None
    out = bytearray(b[:o]) + struct.pack("<9h", *[3000] * 9) + struct.pack("<9h", *[want] * 9) + b[o:]
    struct.pack_into("<I", out, ho + 4, flags | FLIGHT)
    struct.pack_into("<I", out, 24, struct.unpack_from("<I", b, 24)[0] + 36)
    for k in (12, 28, 36):      # area, liquid, holes offsets after the insert point move with it
        v = struct.unpack_from("<I", b, k)[0]
        if v >= o:
            struct.pack_into("<I", out, k, v + 36)
    return bytes(out)


def selfcheck():
    # a flat grid (no height data) at -1306 with a liquid section after it
    head = struct.pack("<11I", 0, 0, 0, 0, 0, 44, 16, 60, 4, 0, 0)
    b = head + struct.pack("<4sIff", b"MHGT", 1, -1306.0, -1306.0) + b"LIQD"
    g = floor(b)
    flags, low, o = height_end(g, 44)
    assert flags == 9 and struct.unpack_from("<9h", g, o + 18) == (-1806,) * 9
    assert struct.unpack_from("<I", g, 28)[0] == 96 and g[96:100] == b"LIQD" and floor(g) is None
    # an edge strip at 105 over ground at -500 drops to -1000
    s = head + struct.pack("<4sIff", b"MHGT", 9, -500.0, -500.0) + struct.pack("<18h", *[1000] * 9, *[105] * 9)
    assert struct.unpack_from("<9h", floor(s), 60 + 18) == (-1000,) * 9
    # stock grids that are no trap stay as they are
    assert floor(head + struct.pack("<4sIff", b"MHGT", 1, -100.0, -100.0) + b"LIQD") is None
    assert floor(head + struct.pack("<4sIff", b"MHGT", 9, -50.0, 0.0) + struct.pack("<18h", *[1000] * 9, *[-60] * 9)) is None


def main(files):
    selfcheck()
    seen, changed = set(), 0
    for f in files:
        with open(f, "r+b") as h:
            ino = os.fstat(h.fileno()).st_ino
            if ino in seen:
                continue
            seen.add(ino)
            g = floor(h.read())
            if g is not None:
                h.seek(0)
                h.write(g)
                h.truncate()
                changed += 1
    print("%d of %d grid files given a lower floor" % (changed, len(seen)))


if __name__ == "__main__":
    main(sys.argv[1:])
