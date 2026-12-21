"""Makes a headband-like helmet's variants for WHE's races (Helm_X_GoF.m2 and so on) from its stock race ones.

usage: helm_race_fit.py HELMET_FOLDER HELMET STOCK_HEAD_FOLDER WHE_HEAD_FOLDER [--check]

HELMET is the name without race and .m2 (Helm_Felskorn_Maid_Headdress); existing files are kept. STOCK_HEAD_FOLDER holds
the stock Helm_Circlet_* and Helm_Blindfold_* models, WHE_HEAD_FOLDER is WHE-common's.

COPIES: WHE's helmets of these races are a stock race's, scaled, vertex for vertex.
FITTED: these races' helmets were remodelled, so the human helmet gets the size and place their circlets have compared
with the human ones (median per axis). shortcut: an estimate, fine for headbands, look at each race in game before
using it for full helmets.

--check fits the stock races the same way and prints how far off their own files that is; it writes nothing."""
import glob, os, re, shutil, statistics, struct, sys

COPIES = {'HeF': ('BeF', 1), 'HeM': ('BeM', 1), 'OgF': ('OrM', .58), 'OgM': ('OrM', 1), 'VrF': ('HuF', 2.65),
          'VrM': ('HuM', 2), 'DkF': ('TaM', 1), 'DkM': ('TaM', 1)}
FITTED = [r + s for r in ('Br', 'Go', 'Kt', 'Pa', 'Vu', 'Wo') for s in 'FM']
STOCK = [r + s for r in ('Be', 'Dr', 'Dw', 'Gn', 'Ni', 'Or', 'Sc', 'Ta', 'Tr') for s in 'FM']
VERTEX, BONE = 48, 88          # 3.3.5 M2Vertex; M2CompBone with three 20-byte tracks, pivot at +76


def box(path):
    d = open(path, 'rb').read()
    n, o = struct.unpack_from('<II', d, 0x3C)
    v = [struct.unpack_from('<3f', d, o + VERTEX * i) for i in range(n)]
    return [(min(c), max(c)) for c in zip(*v)]


def references(folder):
    """{(helmet, race and sex) in lower case: path}"""
    found = {}
    for path in glob.glob(os.path.join(folder, '*')):
        m = re.match(r'(helm_(?:circlet|blindfold)_.*)_(..[mf])\.m2$', os.path.basename(path).lower())
        if m:
            found[m[1], m[2]] = path
    return found


def fit(stock, other, suffix):
    """[(scale, offset)] per axis from the human helmets to the race's"""
    found = []
    for (name, s), path in other.items():
        human = stock.get((name, 'hu' + suffix[2].lower()))
        if s == suffix.lower() and human:
            a, b = box(human), box(path)
            if a and b:
                found.append([((q1 - q0) / (p1 - p0), (p0 + p1) / 2, (q0 + q1) / 2)
                              for (p0, p1), (q0, q1) in zip(a, b)])
    if not found:
        sys.exit('no reference helmets for ' + suffix)
    result = []
    for axis in zip(*found):
        scale = statistics.median(s for s, a, b in axis)
        result.append((scale, statistics.median(b - scale * a for s, a, b in axis)))
    return result


def move(path, f):
    d = bytearray(open(path, 'rb').read())
    n, o = struct.unpack_from('<II', d, 0x3C)
    points = [o + VERTEX * i for i in range(n)]
    n, o = struct.unpack_from('<II', d, 0x2C)
    points += [o + BONE * i + 76 for i in range(n)]
    points += [0xA0, 0xAC, 0xBC, 0xC8]           # bounding and collision box corners
    for p in points:
        struct.pack_into('<3f', d, p, *(s * x + t for x, (s, t) in zip(struct.unpack_from('<3f', d, p), f)))
    for radius in (0xB8, 0xD4):
        struct.pack_into('<f', d, radius, struct.unpack_from('<f', d, radius)[0] * max(s for s, t in f))
    return d


def main():
    folder, helmet, stock_dir, whe_dir = sys.argv[1:5]
    base = os.path.join(folder, helmet + '_')
    stock = references(stock_dir)
    if '--check' in sys.argv:
        for suffix in STOCK:
            f = fit(stock, stock, suffix)
            guess = [(s * a + t, s * b + t) for (a, b), (s, t) in zip(box(base + 'Hu' + suffix[2] + '.m2'), f)]
            off = max(abs(x - y) for g, o in zip(guess, box(base + suffix + '.m2')) for x, y in zip(g, o))
            print('%s off by %.3f' % (suffix, off))
        return
    whe = references(whe_dir)
    jobs = {k: (source, [(scale, 0)] * 3) for k, (source, scale) in COPIES.items()}
    jobs.update({k: ('Hu' + k[2], fit(stock, whe, k)) for k in FITTED})
    for suffix, (source, f) in jobs.items():
        if not os.path.exists(base + suffix + '.m2'):
            open(base + suffix + '.m2', 'wb').write(move(base + source + '.m2', f))
            shutil.copyfile(base + source + '00.skin', base + suffix + '00.skin')
            print(suffix, 'from', source, ' '.join('%.3f..%.3f' % x for x in box(base + suffix + '.m2')))


if __name__ == '__main__':
    main()
