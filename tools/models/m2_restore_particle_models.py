#!/usr/bin/env python3
"""Restore the particle models of a model converted by wotlkconv from its source model.

  python -I m2_restore_particle_models.py CONVERTED.m2 SOURCE.m2 LISTFILE.csv
  python -I m2_restore_particle_models.py --test

An emitter can emit small models instead of sprites, or take its child emitters from another model. Newer clients name
those by file id, one per emitter, in the GPID and RPID chunks, which wotlkconv drops. 3.3.5a wants their paths in the
emitter itself; without one it draws the emitter's whole texture as a sprite (the Wandering Isle's red trees dropped
whole flowering branches instead of petals). The converted model is fixed in place. Safe to rerun."""
import os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m2_retail_combiners import append_data, arr  # noqa: E402
from retail_fetch import chunks  # noqa: E402

PARTICLES, PARTICLE_SIZE = 0x128, 476
FIELDS = {b'GPID': 24, b'RPID': 32}     # chunk -> the emitter's name field (count, offset)


def restore(data, source, names):
    """data (a bytearray) with the paths of source's particle models; returns how many were set. names: id -> path."""
    n, at = arr(data, PARTICLES)
    parts, done = chunks(source), 0
    for tag, field in FIELDS.items():
        body = parts.get(tag, b'')
        ids = struct.unpack('<%dI' % (len(body) // 4), body)
        if any(ids) and len(ids) != n:
            raise ValueError('%d %s ids for %d emitters' % (len(ids), tag.decode(), n))
        for i, fdid in enumerate(ids):
            if not fdid:
                continue
            if fdid not in names:
                raise ValueError('particle model %d is not in the listfile' % fdid)
            path = names[fdid].replace('/', '\\').encode() + b'\0'
            slot = at + i * PARTICLE_SIZE + field
            size, offset = struct.unpack_from('<II', data, slot)
            if data[offset:offset + size] != path:
                struct.pack_into('<II', data, slot, len(path), append_data(data, path))
                done += 1
    return done


def fix(path, source_path, names):
    data = bytearray(open(path, 'rb').read())
    done = restore(data, open(source_path, 'rb').read(), names)
    if done:
        with open(path, 'wb') as f:
            f.write(data)
    return done


def test():
    data = bytearray(0x130 + 2 * PARTICLE_SIZE)
    struct.pack_into('<II', data, PARTICLES, 2, 0x130)
    source = b'GPID' + struct.pack('<III', 8, 0, 7)
    assert restore(data, source, {7: 'a/b.m2'}) == 1
    assert struct.unpack_from('<II', data, 0x130 + 24) == (0, 0)
    size, offset = struct.unpack_from('<II', data, 0x130 + PARTICLE_SIZE + 24)
    assert data[offset:offset + size] == b'a\\b.m2\0'
    assert restore(data, source, {7: 'a/b.m2'}) == 0
    print('ok')


def main():
    if sys.argv[1:] == ['--test']:
        return test()
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    names = {}
    for line in open(sys.argv[3], encoding='utf8', errors='replace'):
        fdid, _, name = line.strip().partition(';')
        if fdid.isdigit():
            names[int(fdid)] = name
    print('%s: %d particle models restored' % (sys.argv[1], fix(sys.argv[1], sys.argv[2], names)))


if __name__ == '__main__':
    main()
