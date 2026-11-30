#!/usr/bin/env python3
"""Retail's loading screens for the retail continents (F-145..F-148), as 3.3.5a LoadingScreens rows and BLPs.

  python -I retail_loading_screens.py MODPAKS_DIR WHE_COMMON [--build 12.1.5.70961] [--cache DIR]

For each map: retail's Map.LoadingScreenID row (wago.tools DB2 CSVs) and its images. The client stretches
LoadingScreens.file_name over a 4:3 screen, and on wider screens <name>Wide.blp (has_wide_screen 1) over 16:10
(LoadingScreen.cpp's s_normalAspect / s_wideAspect). Retail's narrow (4:3) and wide (16:10) images are used when the
row has them; rows with only a 16:9 image get it centre-cropped to each aspect. Retail stores all of them
stretched, as stock does (4:3 and 16:10 in 1024x1024, 16:9 in 2048x1024). Both become 1024x1024 DXT1 with mips,
as the stock screens, in WHE_COMMON/<patch>/Interface/Glues/LoadingScreens. Writes [F-14x]_loadingscreens.sql into
each modpak's dbc folder with retail's LoadingScreens id (360, 411, 551, 552: free in stock and F-010); the modpak's
[F-14x]_map.sql points loading_screen_id at it."""
import argparse, csv, io, os, struct, sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retail_fetch import API, get  # noqa: E402
from retail_world_map import decode  # noqa: E402
from maghar_modern_prep import crop_scale  # noqa: E402

# map id: (modpak, tag, client patch folder, file stem)
MAPS = {1116: ("F-145_draenor", "F-145", "patch-Draenor.MPQ", "Draenor"),
        1220: ("F-146_broken-isles", "F-146", "patch-BrokenIsles.MPQ", "BrokenIsles"),
        1643: ("F-147_kul-tiras", "F-147", "patch-KulTiras.MPQ", "KulTiras"),
        1642: ("F-148_zandalar", "F-148", "patch-Zandalar.MPQ", "Zandalar")}
SIZE = 1024
NARROW, WIDE = 4 / 3, 1.6


def table(cache, name, build):
    path = os.path.join(cache, f"{name}-{build}.csv")
    if not os.path.exists(path):
        open(path, "wb").write(get(f"https://wago.tools/db2/{name}/csv?build={build}"))
    return {r["ID"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}


def image(cache, fdid):
    path = os.path.join(cache, f"{fdid}.blp")
    if not os.path.exists(path):
        data = get(f"{API}/casc/{fdid}?download")
        if not data or data[:4] != b"BLP2":
            raise SystemExit(f"file {fdid} isn't a BLP2")
        open(path, "wb").write(data)
    return decode(path)


def fit(img, shown, aspect):
    """Centre crop of (w, h, rgba), which is shown stretched to the aspect `shown` (retail stores its screens
    stretched, as stock: 4:3 and 16:10 in 1024x1024, 16:9 in 2048x1024), to the aspect, scaled to SIZE x SIZE."""
    w, h, px = img
    cw, ch = (round(w * aspect / shown), h) if shown > aspect else (w, round(h * shown / aspect))
    return crop_scale(px, w, (w - cw) // 2, (h - ch) // 2, cw, ch, SIZE, SIZE)


def rgb565(r, g, b):
    return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3


def expand(c):
    return ((c >> 11) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31)


def dxt1(px, w, h):
    """DXT1 (4-colour mode) of an opaque RGBA image: each block's colour bounding box as endpoints."""
    out = bytearray()
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            block = []
            for j in range(4):
                row = min(by + j, h - 1) * w
                for i in range(4):
                    k = (row + min(bx + i, w - 1)) * 4
                    block.append((px[k], px[k + 1], px[k + 2]))
            lo = [min(c[n] for c in block) for n in range(3)]
            hi = [max(c[n] for c in block) for n in range(3)]
            c0, c1 = rgb565(*hi), rgb565(*lo)
            if c0 < c1:
                c0, c1 = c1, c0
            bits = 0
            if c0 != c1:
                e0, e1 = expand(c0), expand(c1)
                pal = [e0, e1, tuple((2 * a + b) // 3 for a, b in zip(e0, e1)), tuple((a + 2 * b) // 3 for a, b in zip(e0, e1))]
                for n, c in enumerate(block):
                    best = min(range(4), key=lambda q: sum((c[t] - pal[q][t]) ** 2 for t in range(3)))
                    bits |= best << (2 * n)
            out += struct.pack("<HHI", c0, c1, bits)
    return bytes(out)


def write_blp(path, px):
    """BLP2 DXT1 without alpha, full mip chain: the stock loading screens' format."""
    levels, cur, size = [], px, SIZE
    while True:
        levels.append(dxt1(cur, size, size))
        if size == 1:
            break
        cur, size = crop_scale(cur, size, 0, 0, size, size, size // 2, size // 2), size // 2
    offs, sizes, at = [0] * 16, [0] * 16, 148 + 1024
    for i, level in enumerate(levels):
        offs[i], sizes[i] = at, len(level)
        at += len(level)
    head = b"BLP2" + struct.pack("<I4B2I", 1, 2, 0, 0, 1, SIZE, SIZE) + struct.pack("<16I", *offs) + struct.pack("<16I", *sizes)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(head + bytes(1024) + b"".join(levels))


def _job(job):
    path, px = job
    write_blp(path, px)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modpaks")
    ap.add_argument("common")
    ap.add_argument("--build", default="12.1.5.70961")
    ap.add_argument("--cache", default=os.path.join(os.environ.get("TEMP", "."), "retail-loadscreens"))
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    maps, screens = table(a.cache, "Map", a.build), table(a.cache, "LoadingScreens", a.build)

    jobs = []
    for map_id, (modpak, tag, patch, stem) in MAPS.items():
        sid = maps[str(map_id)]["LoadingScreenID"]
        row = {k: int(v) for k, v in screens[sid].items() if k.endswith("FileDataID")}
        wide169 = row["WideScreen169FileDataID"]
        narrow = row["NarrowScreenFileDataID"]
        wide = row["WideScreenFileDataID"]
        narrow = (image(a.cache, narrow), NARROW) if narrow else (image(a.cache, wide169), 16 / 9)
        wide = (image(a.cache, wide), WIDE) if wide else (image(a.cache, wide169), 16 / 9)
        folder = os.path.join(a.common, patch, "Interface", "Glues", "LoadingScreens")
        jobs += [(os.path.join(folder, f"LoadScreen{stem}.blp"), fit(*narrow, NARROW)),
                 (os.path.join(folder, f"LoadScreen{stem}Wide.blp"), fit(*wide, WIDE))]
        sql = os.path.join(a.modpaks, modpak, "dbc", f"[{tag}]_loadingscreens.sql")
        with open(sql, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"-- Generated by tools/models/retail_loading_screens.py from retail {a.build}'s Map {map_id} and LoadingScreens"
                    f" {sid}; images in WHE-common's {patch}\n")
            f.write(f"DELETE FROM `loadingscreens` WHERE `id` = {sid};\n")
            f.write("INSERT INTO `loadingscreens` (`id`, `name`, `file_name`, `has_wide_screen`) VALUES "
                    f"({sid}, '{stem}', 'Interface\\\\Glues\\\\LoadingScreens\\\\LoadScreen{stem}.blp', 1);\n")
        print(map_id, stem, "screen", sid, "->", sql)
    with Pool() as pool:
        for path in pool.imap_unordered(_job, jobs):
            print("wrote", path)

    # self-check: every written BLP decodes back at full size
    for path, _ in jobs:
        w, h, _ = decode(path)
        assert (w, h) == (SIZE, SIZE), path


if __name__ == "__main__":
    main()
