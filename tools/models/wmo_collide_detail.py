#!/usr/bin/env python3
"""Make a retail WMO's rendered "detail" triangles solid for the 3.3.5a client (F-137's ships).

  python -I wmo_collide_detail.py ROOT_WMO...

The 3.3.5a client collides with a triangle when its MOPY flags have F_COLLISION (0x08), or F_RENDER (0x20) without
F_DETAIL (0x04). Retail flags most of a ship's visible geometry, the deck planks included, render + detail (0x24 /
0x64), so a player standing on the Exile's Reach ships fell through the deck. This clears F_DETAIL on every rendered
triangle in the root's groups (<root>_NNN.wmo, the _lodN groups too). The BSP (MOBN / MOBR) already lists every
triangle, so nothing else changes. Safe to rerun."""
import glob, struct, sys

F_DETAIL, F_RENDER = 0x04, 0x20


def patch(path):
    d = bytearray(open(path, 'rb').read())
    p, changed = 12 + 8 + 0x44, 0              # MVER, the MOGP header; its subchunks follow
    while p + 8 <= len(d):
        tag, n = d[p:p + 4], struct.unpack_from('<I', d, p + 4)[0]
        if tag == b'YPOM':
            for i in range(p + 8, p + 8 + n, 2):
                if d[i] & F_RENDER and d[i] & F_DETAIL:
                    d[i] &= ~F_DETAIL
                    changed += 1
        p += 8 + n
    if changed:
        open(path, 'wb').write(d)
    return changed


def main():
    for root in sys.argv[1:]:
        groups = glob.glob(root[:-4] + '_[0-9][0-9][0-9].wmo') + glob.glob(root[:-4] + '_[0-9][0-9][0-9]_lod[0-9].wmo')
        assert groups, root
        print('%s: %d triangles made solid in %d groups' % (root, sum(patch(g) for g in groups), len(groups)))


if __name__ == '__main__':
    main()
