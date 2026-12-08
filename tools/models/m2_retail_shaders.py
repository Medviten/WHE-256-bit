#!/usr/bin/env python3
"""Give converted retail M2s the texture blends retail draws them with, from the retail source skins.

  python -I m2_retail_shaders.py --source STAGE [--source STAGE ...] FOLDER...

A retail .skin batch's shader id says how its second texture layer combines: ops in the low bits (3 Add, 4 Mod2x,
6 Mod2xNA, 7 AddNA, 0 multiply), or with 0x8000 an index into retail's table of special shaders (reflections,
alpha-weighted glows, crossfades). wotlkconv keeps the plain ids, zeroes those with 0x4000 or 0x8000 set, and writes
header flags 0, under which the 3.3.5a client ignores the id and multiplies every second layer in
(CM2Shared::SubstituteSimpleShaders). A glow mask that is mostly black then turns the whole model black: the Isle of
Dorn's 11xp_mushroom_green03 (retail 0x7, Opaque + AddNA), Harandar's bioluminescent plants (0x17), Dornogal's
Earthen pieces.

Each converted skin is matched by path to the retail skin of a STAGE (mop_assets.py's fetch folder; the first with
the same batch count wins). Models whose batches retail blends otherwise than the client's default get header flag 8
and a combiner table (the 0x130 header slot is freed as in mop_m2_env.py), so the client uses:
- plain ids: the second op retail names (multiply, Add, Mod2x, Mod2xNA, AddNA; Decal and Fade as Mod). Ids with
  0x8 (retail env-maps the second texture, the converted model has it on a UV set) lose that layer instead.
- special ids: Mod or Mod2x for retail's two-UV Mod_Mod / Mod_Mod2x / Mod_Mod_Depth / 3-texture shaders, Add for
  the alpha-weighted glows on UV sets (AddAlpha, AddAlpha_Wgt); every other one (env reflections, alpha decals,
  crossfades, guild tabards) loses its second layer: the client has no shader for it, and multiplied it goes dark.
Models already flagged 8 (m2_retail_combiners.py, mop_m2_env.py) are left alone, so this is safe to rerun.
Skins with no retail source keep the client's default."""
import argparse, glob, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m2_retail_combiners import ADD, BATCH, FLAG_COMBINERS, HEADER_COMBINERS, MOD, MOD2X, OPAQUE, append_data, arr  # noqa: E402
from mop_m2_env import enable_combiners  # noqa: E402

DROP = 'drop'
SECOND_OP = {0: OPAQUE, 3: ADD, 4: MOD2X, 6: 6, 7: 7}       # retail's low bits; Decal (2) and Fade (5) draw as Mod
# retail's 0x8000 table (wowdev M2 shader table) by index: what 3.3.5a can draw of it, else DROP
SPECIAL = {5: ADD, 6: ADD, 10: ADD, 14: ADD, 15: ADD,       # Opaque/Mod_AddAlpha(_Wgt) on T1_T1 / T1_T2
           21: MOD, 30: MOD, 31: MOD, 35: MOD,              # Mod_Mod (EdgeFade), Mod_Mod_Mod_Const, Mod_Mod_Depth
           33: MOD2X}                                       # Mod_Mod2x (EdgeFade)


def second_op(retail):
    if retail & 0x8000:
        return SPECIAL.get(retail & 0x7FFF, DROP)
    if retail & 0x8:
        return DROP
    return SECOND_OP.get(retail & 7, MOD)


def index_sources(stages):
    found = {}
    for stage in stages:
        for p in glob.glob(os.path.join(stage, '**', '*.skin'), recursive=True):
            found.setdefault(os.path.relpath(p, stage).lower(), []).append(p)
    return found


def source_batches(rel, count, sources):
    for p in sources.get(rel, ()):
        s = open(p, 'rb').read()
        n, o = arr(s, 0x24)
        if n == count:
            return [struct.unpack_from('<HH', s, o + BATCH * b + 2)[0:1] + struct.unpack_from('<H', s, o + BATCH * b + 14)
                    for b in range(n)]
    return None


def patch(path, root, sources):
    """Returns (batches given retail ops, second layers dropped), or None when the model is left as is."""
    d = bytearray(open(path, 'rb').read())
    if d[:4] != b'MD20' or struct.unpack_from('<I', d, 0x10)[0] & FLAG_COMBINERS:
        return None
    skins, special, dropped = [], 0, 0
    for skin_path in sorted(glob.glob(path[:-3] + '0?.skin')):
        s = bytearray(open(skin_path, 'rb').read())
        nb, ob = arr(s, 0x24)
        retail = source_batches(os.path.relpath(skin_path, root).lower(), nb, sources)
        batches = []
        for b in range(nb):
            o = ob + BATCH * b
            count, = struct.unpack_from('<H', s, o + 14)
            ops = (MOD, OPAQUE)[:max(min(count, 2), 1)]      # the client's default: first Mod (Opaque if opaque)
            if retail and count == 2:
                op = second_op(retail[b][0]) if retail[b][1] == 2 else DROP
                if op == DROP:
                    struct.pack_into('<H', s, o + 14, 1)
                    ops = (MOD,)
                    dropped += 1
                else:
                    ops = (MOD, op)
                    special += op != OPAQUE
            batches.append((o, ops))
        skins.append((skin_path, s, batches))
    if not special and not dropped:
        return None
    if special and not enable_combiners(d):
        return None
    combiners = []

    def combiner(ops):
        for i in range(len(combiners) - len(ops) + 1):
            if combiners[i:i + len(ops)] == list(ops):
                return i
        combiners.extend(ops)
        return len(combiners) - len(ops)

    for skin_path, s, batches in skins:
        if special:
            for o, ops in batches:
                struct.pack_into('<H', s, o + 2, combiner(ops))
        open(skin_path, 'wb').write(s)
    if special:
        struct.pack_into('<II', d, HEADER_COMBINERS, len(combiners),
                         append_data(d, struct.pack('<%dH' % len(combiners), *combiners)))
        open(path, 'wb').write(d)
    return special, dropped


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--source', action='append', required=True)
    ap.add_argument('folders', nargs='+')
    a = ap.parse_args()
    sources = index_sources(a.source)
    assert second_op(0x7) == 7 and second_op(0x8000) == DROP and second_op(0x4014) == MOD2X and second_op(0xE) == DROP
    for root in a.folders:
        models = glob.glob(os.path.join(root, '**', '*.m2'), recursive=True)
        done = [r for r in (patch(m, root, sources) for m in models) if r]
        print('%s: %d of %d models changed; %d batches given retail ops, %d second layers dropped' % (
            root, len(done), len(models), sum(r[0] for r in done), sum(r[1] for r in done)))


if __name__ == '__main__':
    main()
