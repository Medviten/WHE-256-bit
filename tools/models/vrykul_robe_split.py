"""Split the lower skirt of the female Vrykul PC robe (geoset 1302) between her legs, so her feet stop going through it.

Below the knees the robe follows the shins: the left half the left shin (bone 8), the right half the right one (9), and
the panels at the front and back middle both, about half and half. In a running stride those middle panels stay
halfway between the legs, so the half of the skirt with the striding leg is open on that side and its foot comes out
through the shared panel (a robe hides the legs: only the feet, part of the body, show under it). Here every robe
vertex below TOP that uses both shins hands the other side's shin weight over to its own side's (by which side of the
middle it is on), none at TOP and all at FULL and below. Vertices on the middle line (within MIDDLE) keep their weights.
The skirt then opens like a slit between the legs in a stride instead. Positions and the bone palette do not change.

usage: python -I vrykul_robe_split.py <VrykulPCFemale.m2>   (in place)"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vrykul_robe_seam import ROBE, VERTEX_SIZE, geosets, load, position   # noqa: E402

LEFT, RIGHT = 8, 9   # shin bones; the left leg is on +y
TOP = 0.7       # height above which the robe keeps its weights (the knees are at 0.78)
FULL = 0.45     # height at and below which the split is complete
MIDDLE = 0.01   # distance from the middle line (y = 0) within which a vertex keeps its weights


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    model = sys.argv[1]
    data, skin = load(model)
    robe = sorted({v for t in geosets(data, skin)[ROBE] for v in t})
    overt = struct.unpack_from('<I', data, 0x40)[0]
    changed = 0
    for v in robe:
        p = position(data, v)
        f = min(1.0, max(0.0, (TOP - p[2]) / (TOP - FULL)))
        if f <= 0 or abs(p[1]) < MIDDLE:
            continue
        own, other = (LEFT, RIGHT) if p[1] > 0 else (RIGHT, LEFT)
        o = overt + VERTEX_SIZE * v
        mixed = {}
        for w, b in zip(data[o + 12:o + 16], data[o + 16:o + 20]):
            if w:
                mixed[b] = mixed.get(b, 0) + w
        if not mixed.get(other):
            continue
        moved = mixed[other] * f
        mixed[own] = mixed.get(own, 0) + moved
        mixed[other] -= moved
        if mixed[other] < 0.5:
            del mixed[other]
        top4 = sorted(mixed.items(), key=lambda item: -item[1])[:4]
        total = sum(w for _, w in top4)
        weights = [int(round(w * 255 / total)) for _, w in top4]
        weights[0] += 255 - sum(weights)
        data[o + 12:o + 16] = bytes(weights + [0] * (4 - len(weights)))
        data[o + 16:o + 20] = bytes([b for b, _ in top4] + [0] * (4 - len(top4)))
        changed += 1
    if not changed:
        sys.exit('%s: no robe vertex below %.2f uses both shins' % (model, TOP))
    with open(model, 'wb') as f:
        f.write(data)
    print('%s: %d robe vertices split between the shins' % (model, changed))


if __name__ == '__main__':
    main()
