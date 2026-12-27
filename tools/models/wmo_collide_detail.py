#!/usr/bin/env python3
"""Make a retail WMO's rendered "detail" triangles solid for the 3.3.5a client (F-137's WMOs).

  python -I wmo_collide_detail.py ROOT_WMO...

Player movement queries WMOs with an ignore mask of 0x84 (CMovement_C::GetFacetQueryFlags 0x100111 through
CMapObj::CreateWmoIgnoreFlags), so a triangle whose MOPY flags have F_DETAIL (0x04) never stops a player. Retail flags
most visible geometry render + detail (0x24 / 0x64), floors included: players fell through Darkmaul Citadel's floors
and the Exile's Reach ships' decks. This clears F_DETAIL on every rendered
triangle in the root's groups (<root>_NNN.wmo, the _lodN groups too). The BSP (MOBN / MOBR) already lists every
triangle, so nothing else changes. Safe to rerun."""
import glob, re, struct, sys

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
        if re.search(r'_\d{3}(_lod\d)?\.wmo$', root, re.I):
            continue   # a group file (retail's _NNN_lodN escape a plain `! -iregex _NNN.wmo` find): its root does it
        groups = glob.glob(root[:-4] + '_[0-9][0-9][0-9].wmo') + glob.glob(root[:-4] + '_[0-9][0-9][0-9]_lod[0-9].wmo')
        assert groups, root
        print('%s: %d triangles made solid in %d groups' % (root, sum(patch(g) for g in groups), len(groups)))


if __name__ == '__main__':
    main()
