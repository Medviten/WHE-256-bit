#!/usr/bin/env python3
"""Continuation DBCs that layer Project Reforged's patch A HD (patch-AHD.mpq) over a realm's built DBCs.

  python -I reforged_hd.py STOCK_DIR REFORGED_DIR REALM_DIR OUT_DIR [--goblin-race 169]

STOCK_DIR holds the stock 3.3.5 DBCs, REFORGED_DIR the six from patch-AHD.mpq, REALM_DIR the realm's own (e.g.
Data/patch-WHE.war.MPQ/DBFilesClient). Writes OUT_DIR/DBFilesClient/<Table>.dbc5-ReforgedHD for the client's
continuation DBCs (WowClientDB.h), to pack into patch-WHE-ReforgedHD.<realm>.MPQ beside Reforged's own MPQ renamed to
patch-3-ReforgedHD.<realm>.MPQ: that name sorts right after stock patch-3, so every WHE patch (our assets and full DBCs)
wins over Reforged's copies, and only these rows bring its DBC changes in. Ours sorts after patch-WHE-assets, whose
Gilnean models its own replace (below).

Rules: only rows Reforged changed from stock are taken. Reforged's goblin (race 9) is the NPC goblin model in
Character\\Goblin, which WHE moved to --goblin-race (race 9 is the playable GoblinPC), so its race 9 becomes that race.
A stock row the realm changed in any other way keeps the realm's version. New rows get IDs after the realm's highest,
except new CreatureDisplayInfoExtra and HelmetGeosetVisData rows, which no table of Reforged's points at and are left
out. HelmetGeosetVisData's 256-bit hide masks take Reforged's bits for races 1-11 (its bit 9 on --goblin-race) and keep
the realm's others. CharacterFacialHairStyles has no ID: its rows replace the realm's row with the same race, sex and
variation (needs wowdecomp 1debb8b7 or later). Races that copy a stock race's rows (MIRRORS: Gilneas' human form,
race 23, wears the human model) get each change too, on every row still equal to that race's, so they fit its new model.

With --reforged-mpq, also writes OUT_DIR/Character/Gilnean: the Gilnean models are copies of the human ones, which
Reforged replaces along with their textures at the stock paths, so the old copies wore HD textures they don't fit (a
face on the side of the head). They become copies of Reforged's human models, skins and anims, plus the attachment 50
that Two Forms puts the worgen on (Unit_C.cpp, BeginAlteredFormTransition): WHE-common's Gilnean has it on a bone that
only follows bone 1 at its pivot, so here it sits on bone 1 at that pivot. Their 486 and $ALT already match ours.

shortcut: built against one realm's DBCs; rerun and republish when that realm's DBCs gain rows past the new IDs used
here or change a stock row Reforged also changes (the script prints both counts)."""
import argparse, os, struct, sys

TABLES = {  # name: (string columns, race column, sex column)
    'CharSections': ((4, 5, 6), 1, 2),
    'CharHairGeosets': ((), 1, 2),
    'CharacterFacialHairStyles': ((), 0, 1),
    'CreatureDisplayInfoExtra': ((20,), 1, 2),
    'EmotesTextSound': ((), 2, 3),
    'HelmetGeosetVisData': ((), None, None),
}
MIRRORS = {1: (23,)}  # stock race: realm races built from a copy of its rows and model
NEW_ROWS_UNUSED ={'CreatureDisplayInfoExtra', 'HelmetGeosetVisData'}
SUFFIX = '.dbc5-ReforgedHD'


def read(path, strings_at=()):
    data = open(path, 'rb').read()
    magic, n, fields, row_size, _ = struct.unpack_from('<4s4I', data)
    if magic != b'WDBC' or row_size != fields * 4:
        sys.exit(f'{path}: not a plain WDBC file')
    strings = data[20 + n * row_size:]
    rows = []
    for i in range(n):
        row = list(struct.unpack_from(f'<{fields}I', data, 20 + i * row_size))
        for c in strings_at:
            row[c] = strings[row[c]:strings.index(b'\0', row[c])].decode('latin1')
        rows.append(row)
    return fields, rows


def write(path, fields, rows, strings_at=()):
    table, offsets, out = bytearray(b'\0'), {'': 0}, bytearray()
    for row in rows:
        row = list(row)
        for c in strings_at:
            if row[c] not in offsets:
                offsets[row[c]] = len(table)
                table += row[c].encode('latin1') + b'\0'
            row[c] = offsets[row[c]]
        out += struct.pack(f'<{fields}I', *row)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4s4I', b'WDBC', len(rows), fields, fields * 4, len(table)) + out + table)


def same(a, b, strings_at):  # string columns compare without case, as the client opens files
    return all((x.lower() == y.lower()) if i in strings_at else (x == y) for i, (x, y) in enumerate(zip(a, b)))


def helmet_row(ref, realm, goblin):
    row = list(realm)
    for m in range(7):  # 7 hide masks: stock 1 word each, realm 8 words each, bit = race id
        new = ref[1 + m]
        words = row[1 + 8 * m:9 + 8 * m]
        stock_races = 0b111111111110 & ~(1 << 9)  # races 1-11 except the goblin
        words[0] = (words[0] & ~stock_races) | (new & stock_races)
        moves = [(9, goblin)]
        for src, copies in MIRRORS.items():  # only where the realm still hides the same as for the stock race
            moves += [(src, c) for c in copies if (words[c // 32] >> (c % 32)) & 1 == (words[0] >> src) & 1]
        for src, dst in moves:
            w, b = divmod(dst, 32)
            words[w] = (words[w] & ~(1 << b)) | (((new >> src) & 1) << b)
        row[1 + 8 * m:9 + 8 * m] = words
    return row


def mirrored(table, rows, realm, realm_by, key):
    """Copies of the replacing rows for the MIRRORS races, on their realm rows equal to the replaced one."""
    strings_at, race, _ = TABLES[table]
    if race is None:
        return []
    has_id = table != 'CharacterFacialHairStyles'
    drop = {race, 0} if has_id else {race}
    body = lambda r: tuple(x.lower() if i in strings_at else x for i, x in enumerate(r) if i not in drop)
    by_body = {(r[race], body(r)): r for r in realm}
    out = []
    for r in rows:
        old = realm_by.get(key(r))
        if r[race] not in MIRRORS or old is None:
            continue  # new rows: the copies' races have no row to replace
        for c in MIRRORS[r[race]]:
            twin = by_body.get((c, body(old)))
            if twin is not None:
                copy = list(r)
                copy[race] = c
                if has_id:
                    copy[0] = twin[0]
                out.append(copy)
    return out


def build(table, stock_dir, ref_dir, realm_dir, goblin):
    strings_at, race, _ = TABLES[table]
    _, stock = read(f'{stock_dir}/{table}.dbc', strings_at)
    _, ref = read(f'{ref_dir}/{table}.dbc', strings_at)
    fields, realm = read(f'{realm_dir}/{table}.dbc', strings_at)
    key = (lambda r: tuple(r[:3])) if table == 'CharacterFacialHairStyles' else (lambda r: r[0])
    stock_by, realm_by = {key(r): r for r in stock}, {key(r): r for r in realm}

    rows, kept_realm, next_id = [], 0, max((r[0] for r in realm), default=0) + 1
    for r in ref:
        if key(r) in stock_by and same(r, stock_by[key(r)], strings_at):
            continue  # unchanged from stock
        r = list(r)
        if table == 'HelmetGeosetVisData':
            if key(r) not in stock_by:
                continue
            rows.append(helmet_row(r, realm_by[key(r)], goblin))
            continue
        if race is not None and r[race] == 9:
            r[race] = goblin
        if table == 'CharacterFacialHairStyles':
            rows.append(r)  # replaces by race, sex, variation in the client
            continue
        old = stock_by.get(key(r))
        if old is None:
            if table in NEW_ROWS_UNUSED:
                continue
            r[0], next_id = next_id, next_id + 1
            rows.append(r)
            continue
        ours = realm_by.get(key(r))
        expected = list(old)
        if race is not None and expected[race] == 9:
            expected[race] = goblin  # our only change to the NPC goblin's stock rows
        if ours is not None and not same(ours, expected, strings_at) and not same(ours, old, strings_at):
            kept_realm += 1
            continue
        rows.append(r)
    rows += mirrored(table, rows, realm, realm_by, key)
    ids = '' if table == 'CharacterFacialHairStyles' else f', new IDs up to {next_id - 1}'
    print(f'{table}: {len(rows)} rows, {kept_realm} stock rows kept as the realm has them{ids}')
    return fields, rows, strings_at


ALTERED_ATTACHMENT, ATTACHMENT_SIZE, BONE_SIZE, SEQ_SIZE = 50, 40, 88, 64


def add_altered_attachment(m2):
    """The model with attachment ALTERED_ATTACHMENT on bone 1 at its pivot; its attachments move to the file's end."""
    m2 = bytearray(m2)
    n, ofs = struct.unpack_from('<2I', m2, 0xF0)
    looks, look_ofs = struct.unpack_from('<2I', m2, 0xF8)
    ids = [struct.unpack_from('<I', m2, ofs + ATTACHMENT_SIZE * i)[0] for i in range(n)]
    assert ALTERED_ATTACHMENT not in ids and looks > ALTERED_ATTACHMENT, 'model already has it, or a short lookup'
    bones_ofs = struct.unpack_from('<I', m2, 0x30)[0]
    pivot = struct.unpack_from('<3f', m2, bones_ofs + BONE_SIZE + 76)
    new = struct.pack('<IHH3fhhIIII', ALTERED_ATTACHMENT, 1, 0, *pivot, 0, -1, 0, 0, 0, 0)  # never-animated track
    table = m2[ofs:ofs + ATTACHMENT_SIZE * n] + new
    m2 += b'\0' * (-len(m2) % 16)
    struct.pack_into('<2I', m2, 0xF0, n + 1, len(m2))
    struct.pack_into('<h', m2, look_ofs + 2 * ALTERED_ATTACHMENT, n)
    return bytes(m2 + table)


def gilnean_models(mpq, out):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'))
    from mpq_extract import extract
    for sex in ('Male', 'Female'):
        src, dst = f'Character\\Human\\{sex}\\Human{sex}', f'Character/Gilnean/{sex}/Gilnean{sex}'
        m2 = extract(mpq, src + '.m2')
        if m2 is None:
            sys.exit(f'{src}.m2 is not in {mpq}')
        n_seq, seq_ofs = struct.unpack_from('<2I', m2, 0x1C)
        names = {'.M2': add_altered_attachment(m2)}
        names.update({f'{i:02}.skin': f'{i:02}.skin' for i in range(struct.unpack_from('<I', m2, 0x44)[0])})
        for i in range(n_seq):
            anim, sub, _, _, flags = struct.unpack_from('<HHIfI', m2, seq_ofs + SEQ_SIZE * i)
            if not flags & 0x60:  # 0x20: in the .m2, 0x40: an alias
                names[f'{anim:04}-{sub:02}.anim'] = f'{anim:04}-{sub:02}.anim'
        os.makedirs(os.path.dirname(f'{out}/{dst}'), exist_ok=True)
        for tail, data in names.items():
            if isinstance(data, str):
                data = extract(mpq, src + data)
                if data is None:
                    sys.exit(f'{src}{tail} is not in {mpq}')
            with open(f'{out}/{dst}{tail}', 'wb') as f:
                f.write(data)
        print(f'{dst}: model, {len(names) - 1} skins and anims')


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('stock'), p.add_argument('reforged'), p.add_argument('realm'), p.add_argument('out')
    p.add_argument('--goblin-race', type=int, default=169)
    p.add_argument('--reforged-mpq', help="Reforged's patch-AHD.mpq, for the Gilnean models")
    a = p.parse_args()
    os.makedirs(f'{a.out}/DBFilesClient', exist_ok=True)
    for table in TABLES:
        fields, rows, strings_at = build(table, a.stock, a.reforged, a.realm, a.goblin_race)
        write(f'{a.out}/DBFilesClient/{table}{SUFFIX}', fields, rows, strings_at)
    if a.reforged_mpq:
        gilnean_models(a.reforged_mpq, a.out)


if __name__ == '__main__':
    main()
