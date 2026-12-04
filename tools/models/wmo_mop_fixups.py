#!/usr/bin/env python3
"""Fix converted MoP WMO groups for the 3.3.5a client: near-white exterior vertex colours and river-typed WMO water.

  python -I wmo_mop_fixups.py FOLDER_OR_GROUP_WMO...

The client adds an exterior group's vertex colours on top of its sun lighting, so they are stored near black (F-134's
WMOs average 0-60). A few MoP groups carry near-white ones (the Singing Pools' tu_boardwalk_004: 252), which
washes their textures out to a glow (the red footbridge turned pink). Groups whose average colour is above 128 get
black colours; alpha, which can blend texture layers, is kept.

Groups with their own water (MLIQ) whose liquid is a river type (1 Water, 5 Slow Water) get 13, WMO Water: stock WMO
pools use it, while river water is shaded by a depth the WMO liquid doesn't have (the Singing Pools'
pa_pools_of_sight came out purple).

Groups whose liquid id isn't in the stock LiquidType.dbc (retail's, e.g. 940 8XP Azerite) crash the client when a player
is over that water (CMapObjGroup::QueryLiquid reads the missing record's flags). They get the stock WMO liquid of the
same kind, from retail 12.1.5's LiquidType (sound bank and material); retail's fog volumes, which stock has no liquid
for, get WMO Water with every MLIQ tile marked empty (flags 0xF), so no water is drawn or swum in. Other unknown ids get
WMO Water.

Legion+ render batches (MOBA) keep their material id as a uint16 at 0x0A, flag 0x02 set, and leave the int16 bounding
box (0x00-0x0B) zero; the 3.3.5 client reads the material from byte 0x17 (so every batch drew material 0, one texture
over a whole building) and culls batches by that box. Such batches get the material at 0x17, flag 0x02 cleared and a
box around their vertices (MOVI/MOVT). Material ids above 255 can't fit a byte: those batches keep flag 0x02 and their 16-bit id, which wowdecomp-256-bit's client reads (stock clients don't). Batches with flag 0x02 and a
real box come from wotlkconv, which rebuilds the box over the material id when the source has MPY2 (Dragon Isles,
Exile's Reach): their material is taken from their triangles' MOPY instead (it matches retail's). Safe to rerun."""
import glob, math, os, struct, sys

LIMIT = 128
RIVER, WMO_WATER = (1, 5), 13
STOCK = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 19, 20, 21, 41, 61, 81, 100, 121, 141, 181}
# retail id -> stock: water 13, interior water 17, ocean 14, fel 15 Green Lava, azerite 19 WMO Magma, slime 20
RETAIL = {301: 13, 689: 13, 941: 13, 1055: 13, 411: 17, 896: 14, 856: 20, 940: 19,
          869: 15, 870: 15, 873: 15, 876: 15, 877: 15, 878: 15, 879: 15}
FOG = {814, 864, 880, 909}  # retail material 10: volumetric fog


def chunks(d, start, end):
    p = start
    while p + 8 <= end:
        t, n = d[p:p + 4], struct.unpack_from('<I', d, p + 4)[0]
        yield t, p, n
        p += 8 + n


def patch(path):
    d = bytearray(open(path, 'rb').read())
    changed = 0
    for t, p, n in chunks(d, 0, len(d)):
        if t != b'PGOM':
            continue
        liquid = struct.unpack_from('<I', d, p + 8 + 0x34)[0]
        mliq = [(sp, sn) for st, sp, sn in chunks(d, p + 8 + 0x44, p + 8 + n) if st == b'QILM']
        if liquid in RIVER and mliq:
            struct.pack_into('<I', d, p + 8 + 0x34, WMO_WATER)
            changed += 1
        elif liquid and liquid not in STOCK and mliq:
            sp, sn = mliq[0]
            xv, yv, xt, yt = struct.unpack_from('<4I', d, sp + 8)
            tiles = sp + 8 + 30 + xv * yv * 8
            assert tiles + xt * yt <= sp + 8 + sn, path
            if liquid in FOG:
                for i in range(tiles, tiles + xt * yt):
                    d[i] |= 0xF
            struct.pack_into('<I', d, p + 8 + 0x34, RETAIL.get(liquid, WMO_WATER))
            changed += 1
        sub = {bytes(st): (sp + 8, sn) for st, sp, sn in chunks(d, p + 8 + 0x44, p + 8 + n)}
        if b'ABOM' in sub:
            bo, bn = sub[b'ABOM']
            for b in range(bo, bo + bn - 23, 24):
                if not d[b + 22] & 0x2:
                    continue
                start, count = struct.unpack_from('<IH', d, b + 12)
                if any(d[b:b + 10]):
                    # wotlkconv's box: max Z sits at 0x0A (reading it as a material crashed the client on ER's
                    # npedungeon_spiderdungeon02); the batch's triangles still name its material.
                    mo = sub.get(b'YPOM', (None,))[0]
                    mats = {d[mo + 2 * t + 1] for t in range(start // 3, (start + count) // 3)} - {255} if mo else set()
                    if len(mats) != 1:
                        print('%s: batch with materials %s left as is' % (path, sorted(mats)))
                        continue
                    d[b + 22] &= ~0x2 & 0xFF
                    d[b + 23] = mats.pop()
                    changed += 1
                    continue
                mat = struct.unpack_from('<H', d, b + 0x0A)[0]
                if mat > 255:
                    print('%s: batch material %d > 255 kept 16-bit (needs wowdecomp-256-bit)' % (path, mat))
                    continue
                io, vo = sub[b'IVOM'][0], sub[b'TVOM'][0]
                idx = struct.unpack_from('<%dH' % count, d, io + start * 2)
                pts = [struct.unpack_from('<3f', d, vo + i * 12) for i in idx] or [(0.0, 0.0, 0.0)]
                lo = [max(-32768, math.floor(min(q[a] for q in pts))) for a in range(3)]
                hi = [min(32767, math.ceil(max(q[a] for q in pts))) for a in range(3)]
                struct.pack_into('<6h', d, b, *lo, *hi)
                d[b + 22] &= ~0x2 & 0xFF
                d[b + 23] = mat
                changed += 1
        if not struct.unpack_from('<I', d, p + 16)[0] & 0x8:
            continue
        for st, sp, sn in chunks(d, p + 8 + 0x44, p + 8 + n):
            if st != b'VCOM':
                continue
            c = d[sp + 8:sp + 8 + sn]
            if sn >= 4 and (sum(c[0::4]) + sum(c[1::4]) + sum(c[2::4])) / (3 * (sn // 4)) > LIMIT:
                for i in range(sp + 8, sp + 8 + sn, 4):
                    d[i:i + 3] = b'\0\0\0'
                changed += 1
    if changed:
        open(path, 'wb').write(d)
    return changed


def main():
    files = []
    for x in sys.argv[1:]:
        files += glob.glob(os.path.join(x, '**', '*_[0-9][0-9][0-9].wmo'), recursive=True) if os.path.isdir(x) else [x]
    n = sum(patch(f) for f in files)
    print('fixed %d vertex colour sets, WMO waters and batches in %d group files' % (n, len(files)))


if __name__ == '__main__':
    main()
