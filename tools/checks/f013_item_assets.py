#!/usr/bin/env python3
"""Find the files F-013's item displays name that the client doesn't have, and copy those Zeppelin has.

Zeppelin's goblin-start items use Cataclysm icons, armour textures and models. Its own client carries them, ours only
when they are in WHE-common (or stock). An item whose files are missing shows no icon and paints nothing when worn.

For each row of the modpak's dbc/*itemdisplayinfo*.sql (F-013's by default, --modpak for another) this looks up the icon, the models (any ObjectComponents
folder; head models with any race suffix) and textures, and the armour textures (_U, or both _M and _F) in WHE-common, the
client's patch folders and its MPQs (enUS ones included). With --copy, what is missing but in Zeppelin's extracted
client files (ZEPPELIN/Work, the output of extracting its patches) is copied to WHE-common under the client's path.
With --art (the 4.3.4 client's art.MPQ), what Zeppelin lacks comes from there: textures and icons to WHE-common, models
(Cataclysm M2s, with their skins) to --stage, to be converted with wotlkconv and m2_unshare_tracks.py and then copied to
WHE-common. A head model counts as present with any race variant, so --art also stages the race variants it has that the
client lacks (NPCs of those races would show a missing-model cube).

usage: f013_item_assets.py [--client DATA] [--common PATH] [--zeppelin DATA] [--art ART.MPQ [--stage DIR]] [--copy]"""
import argparse, collections, glob, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_f013_assets import Archive  # noqa: E402

B = chr(92)
HERE = os.path.dirname(os.path.abspath(__file__))
F013 = os.path.join(HERE, '..', '..', 'modpaks', 'F-013_zep-goblin-start')
MODEL_DIRS = ('Weapon', 'Shield', 'Head', 'Shoulder', 'Quiver', 'Ammo', 'Cape')
REGIONS = {'upper_arm_texture': 'ArmUpperTexture', 'lower_arm_texture': 'ArmLowerTexture', 'hands_texture': 'HandTexture',
           'upper_torso_texture': 'TorsoUpperTexture', 'lower_torso_texture': 'TorsoLowerTexture',
           'upper_leg_texture': 'LegUpperTexture', 'lower_leg_texture': 'LegLowerTexture', 'foot_texture': 'FootTexture'}


def tree(root):
    """Upper-case client path -> real path for every file under root."""
    out = {}
    for dirpath, _, names in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        for name in names:
            out[os.path.normpath(os.path.join(rel, name)).upper().replace(os.sep, B).lstrip('.' + B)] = \
                os.path.join(dirpath, name)
    return out


def needs(row):
    """(what, [candidate client paths]) for each file a display row names."""
    out = []
    if row.get('icon_1'):
        out.append(('icon ' + row['icon_1'], [B.join(('Interface', 'Icons', row['icon_1'] + '.blp'))]))
    for k in ('left_model', 'right_model'):
        m = re.sub(r'\.(mdx|mdl|m2)$', '', row.get(k, ''), flags=re.I)
        if m:
            out.append(('model ' + m, [B.join(('Item', 'ObjectComponents', d, m)) for d in MODEL_DIRS]))
    for k in ('left_model_texture', 'right_model_texture'):
        t = row.get(k, '')
        if t:
            out.append(('texture ' + t, [B.join(('Item', 'ObjectComponents', d, t + '.blp')) for d in MODEL_DIRS]))
    for k, region in REGIONS.items():
        t = row.get(k, '')
        # the client tries _U, then the wearer's sex: each sex needs _U or its own file
        for sex in ('_M', '_F'):
            if t:
                out.append((region + ' ' + t + sex, [B.join(('Item', 'TextureComponents', region, t + s + '.blp'))
                                                     for s in ('_U', sex)]))
    return out


def creature_needs(client):
    """(display, what, [candidates]) for the models and texture variations of F-013's creature displays; model paths
    come from the client's built CreatureModelData.dbc (the displays can name a model by a variable)."""
    import struct
    # the realm patches (patch-WHE.<realm>.MPQ, patch-A.<realm>.MPQ before) hold the DBCs since deploy-dbc.sh went per realm
    dbc = sorted(glob.glob(os.path.join(client, 'patch-WHE.*.MPQ', 'DBFilesClient', 'CreatureModelData.dbc')) + glob.glob(os.path.join(client, 'patch-A*.MPQ', 'DBFilesClient', 'CreatureModelData.dbc')))
    d = open(dbc[0], 'rb').read()
    _, n, fields, size, _ = struct.unpack('<4s4I', d[:20])
    table = 20 + n * size
    models = {}
    for i in range(n):
        mid, _, name = struct.unpack_from('<3I', d, 20 + i * size)
        models[mid] = d[table + name:d.index(b'\0', table + name)].decode('latin1')
    # every display the modpak inserts or updates, as the client's built DBC has it
    ids = set()
    for path in glob.glob(os.path.join(F013, 'dbc', '*creaturedisplayinfo*.sql')):
        text = open(path, encoding='utf-8').read()
        ids.update(int(i) for i in re.findall(r"`id` = (\d+),", text))
        for where in re.findall(r"WHERE\s+`?id`?\s*(?:=\s*(\d+)|IN\s*\(([\d,\s]+)\))", text, re.I):
            ids.update(int(i) for i in (where[0] or where[1]).replace(' ', '').split(',') if i)
    d = open(os.path.join(os.path.dirname(dbc[0]), 'CreatureDisplayInfo.dbc'), 'rb').read()
    _, n, fields, size, _ = struct.unpack('<4s4I', d[:20])
    table = 20 + n * size
    text = lambda o: d[table + o:d.index(b'\0', table + o)].decode('latin1')
    out = []
    for i in range(n):
        row = struct.unpack_from('<%dI' % fields, d, 20 + i * size)
        if row[0] not in ids or row[1] not in models:
            continue
        model = re.sub(r'\.(mdx|mdl|m2)$', '', models[row[1]], flags=re.I)
        folder = model.rsplit(B, 1)[0]
        out.append((row[0], 'creature model ' + model, [model]))
        for o in row[6:9]:
            if o and text(o):
                out.append((row[0], 'creature texture ' + folder + B + text(o), [folder + B + text(o) + '.blp']))
    return out


def new_display_rows(a):
    """(id, row dict) for each display of the built ItemDisplayInfo.dbc that stock lacks or has different."""
    import struct
    names = ('id', 'left_model', 'right_model', 'left_model_texture', 'right_model_texture', 'icon_1', 'icon_2') + \
        ('g1', 'g2', 'g3', 'flags', 'visual', 'sound', 'hm', 'hf') + tuple(REGIONS) + ('item_visual', 'particle')
    strings = set(range(1, 7)) | set(range(15, 23))

    def rows(path):
        d = open(path, 'rb').read()
        _, n, fields, size, _ = struct.unpack('<4s4I', d[:20])
        table = 20 + n * size
        out = {}
        for i in range(n):
            raw = struct.unpack_from('<%dI' % fields, d, 20 + i * size)
            out[raw[0]] = {k: (d[table + v:d.index(b'\x00', table + v)].decode('latin1') if j in strings else v)
                           for j, (k, v) in enumerate(zip(names, raw))}
        return out
    stock = rows(a.stock_dbc)
    built = rows(os.path.join(a.client, 'patch-WHE.%s.MPQ' % a.realm, 'DBFilesClient', 'ItemDisplayInfo.dbc'))
    return [(i, r) for i, r in sorted(built.items()) if stock.get(i) != r]


def modpak_wanted(a):
    sql = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(F013, 'dbc', '*itemdisplayinfo*.sql')))
    wanted = []
    for block in re.findall(r"INSERT INTO `itemdisplayinfo` SET(.*?);", sql, re.S):
        row = dict(re.findall(r"`(\w+)` = '?([^',\n]*)'?", block))
        wanted += [(int(row['id']), what, candidates) for what, candidates in needs(row)]
    return wanted + creature_needs(a.client)



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--client', default='C:/Users/Medviten/Desktop/WowSquished-256-bit/Data')
    ap.add_argument('--common', default='D:/GitHub/WHE-common/patch-A.MPQ')
    ap.add_argument('--zeppelin', default='D:/GitHub/References/Zeppelin_patches/Data')
    ap.add_argument('--copy', action='store_true')
    ap.add_argument('--modpak', help='modpak folder whose dbc/ and sql/ to check (default F-013)')
    ap.add_argument('--art', help="the 4.3.4 client's art.MPQ, a second source after Zeppelin")
    ap.add_argument('--all-new', action='store_true',
                    help="check every row of the client's built ItemDisplayInfo.dbc that stock lacks or changes, not one modpak's SQL")
    ap.add_argument('--stock-dbc', default='D:/GitHub/References/original-client-dbc/ItemDisplayInfo.dbc')
    ap.add_argument('--realm', default='256-bit', help='realm patch (patch-WHE.<realm>.MPQ) whose built DBC --all-new reads')
    ap.add_argument('--stage', default='D:/wow-scratch/cata434/items-src', help='where --art models go for conversion')
    a = ap.parse_args()
    global F013
    F013 = a.modpak or F013
    local = {}
    # every patch folder the client has (patch-MoP.MPQ, patch-ER.MPQ, ...), not only the lettered ones
    for root in [a.common] + sorted(p for p in glob.glob(os.path.join(a.client, 'patch*.[mM][pP][qQ]')) if os.path.isdir(p)):
        for k, v in tree(root).items():
            local.setdefault(k, v)
    archives = [Archive(p) for p in glob.glob(os.path.join(a.client, '*.[mM][pP][qQ]'))
                + glob.glob(os.path.join(a.client, 'enUS', '*.[mM][pP][qQ]')) if os.path.isfile(p)]
    work = tree(os.path.join(a.zeppelin, 'Work'))
    art, art_names = None, {}
    if a.art:
        sys.path.insert(0, os.path.join(HERE, '..', 'models'))
        from mpq_unpack import Archive as ReadArchive
        art = ReadArchive(a.art)
        art_names = {n.strip().upper(): n.strip() for n in art.read('(listfile)').decode('latin1').splitlines()
                     if n.strip()}

    def present(path):
        if path.upper().endswith('.BLP'):
            return path.upper() in local or any(x.has(path) for x in archives)
        # a model: the path without extension, any race suffix (head models) or none
        stem = path.upper()
        return any(k.startswith(stem) and k.endswith('.M2') for k in local) or \
            any(x.has(path + suffix + '.m2') for x in archives for suffix in ('', '_HuM', '_HuF'))

    items = collections.defaultdict(list)
    for path in glob.glob(os.path.join(F013, 'sql', 'db-world', 'base', '*item_template*.sql')):
        for entry, name, display in re.findall(r"`entry` = (\d+),.*?`name` = '(.*?)',\s*\n.*?`displayid` = (\d+)",
                                               open(path, encoding='utf-8').read(), re.S):
            items[int(display)].append('%s %s' % (entry, name))
    if a.all_new:
        import struct
        d = open(os.path.join(a.client, 'patch-WHE.%s.MPQ' % a.realm, 'DBFilesClient', 'Item.dbc'), 'rb').read()
        _, n, fields, size, _ = struct.unpack('<4s4I', d[:20])
        for i in range(n):
            row = struct.unpack_from('<%dI' % fields, d, 20 + i * size)
            items[row[5]].append(str(row[0]))
        wanted =[(row[0], what, candidates) for row in new_display_rows(a) for what, candidates in needs(row[1])]
    else:
        wanted = modpak_wanted(a)
    copied, lost = 0, collections.defaultdict(list)

    def art_models(candidates):
        """art.MPQ's .m2s with any race suffix and their skins for a model's candidate paths."""
        return [n for k, n in art_names.items() for c in candidates
                if k == c.upper() or (not c.upper().endswith('.BLP') and k.startswith(c.upper())
                                      and k.endswith(('.M2', '.SKIN')))]

    def stage(names):
        n = 0
        for name in names:
            root = a.stage if not name.upper().endswith('.BLP') else a.common
            out = os.path.join(root, *name.split(B))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, 'wb') as f:
                f.write(art.read(name))
            n += 1
        return n

    for display, what, candidates in wanted:
        if True:
            if any(present(c) for c in candidates):
                # a head model counts as present with any race variant; fill in the races art.MPQ has and we lack
                if art and what.startswith('model '):
                    gaps = [os.path.splitext(n)[0] for n in art_models(candidates)
                            if n.upper().endswith('.M2') and not present(os.path.splitext(n)[0])]
                    gaps = [n for g in gaps for n in art_models([g])]
                    if gaps and a.copy:
                        copied += stage(sorted(set(gaps)))
                    elif gaps:
                        lost[what + ' (race variants in art.MPQ)'].append(display)
                continue
            source = next(((c, work[k]) for c in candidates for k in work
                           if k == c.upper() or (k.startswith(c.upper()) and k.endswith('.M2'))), None)
            if source and a.copy:
                client_path, real = source
                folder = os.path.join(a.common, os.path.dirname(client_path.replace(B, os.sep)))
                os.makedirs(folder, exist_ok=True)
                stem = os.path.splitext(real)[0]
                skins = glob.glob(stem + '*.skin') + glob.glob(stem + '*.SKIN') if real.upper().endswith('.M2') else []
                for f in [real] + skins:
                    shutil.copy2(f, os.path.join(folder, os.path.basename(f)))
                    copied += 1
            elif not source:
                names = art_models(candidates)
                if not names:
                    lost[what].append(display)
                elif a.copy:
                    copied += stage(names)
    print('copied %d files' % copied if a.copy else '(dry run: --copy copies what Zeppelin and --art have)')
    print('%d files nobody has:' % len(lost))
    for what, displays in sorted(lost.items()):
        print('  %-60s displays %s, items %s' % (what, displays[:4], [i for d in displays for i in items.get(d, [])][:3]))


if __name__ == '__main__':
    main()
