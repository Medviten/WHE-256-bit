#!/usr/bin/env python3
"""Retail's loading screens for the retail continents (F-145..F-148, F-155, F-156, F-158..F-160, F-162, F-166, F-183..F-187; F-157 from Forever), as 3.3.5a LoadingScreens rows and BLPs.

  python -I retail_loading_screens.py MODPAKS_DIR WHE_COMMON [--build 12.1.5.70961] [--cache DIR] [--maps 2444,2552]

For each map: retail's Map.LoadingScreenID row (wago.tools DB2 CSVs) and its images. The client stretches
LoadingScreens.file_name over a 4:3 screen, and on wider screens <name>Wide.blp (has_wide_screen 1) over 16:10
(LoadingScreen.cpp's s_normalAspect / s_wideAspect). Retail's narrow (4:3) and wide (16:10) images are used when the
row has them; rows with only a 16:9 image get it centre-cropped to each aspect. Skinned rows (603, 626: a main
picture and a logo, no plain images) are composited (skin()) and fitted whole into each aspect, black-padded. Retail stores all of them
stretched, as stock does (4:3 and 16:10 in 1024x1024, 16:9 in 2048x1024). Both become 1024x1024 DXT1 with mips,
as the stock screens, in WHE_COMMON/<patch>/Interface/Glues/LoadingScreens. Writes [F-14x]_loadingscreens.sql into
each modpak's dbc folder with retail's LoadingScreens id (360, 411, 551, 552, 603, 626, 346, 432, 571, 660, 576, 593, 612, 634, 676, Forever's 687, 289, 327, 378, 398, 584, 589, 643, Season of Discovery's 630-632, 637, 639-641: free in stock and F-010); the modpak's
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
        1642: ("F-148_zandalar", "F-148", "patch-Zandalar.MPQ", "Zandalar"),
        2444: ("F-155_dragon-isles", "F-155", "patch-DragonIsles.MPQ", "DragonIsles"),
        # Khaz Algar's surface and underground maps share retail's screen 626 (one row, one pair of images)
        2552: ("F-156_khaz-algar", "F-156", "patch-KhazAlgar.MPQ", "KhazAlgar"),
        2601: ("F-156_khaz-algar", "F-156", "patch-KhazAlgar.MPQ", "KhazAlgar"),
        1064: ("F-158_isle-of-thunder", "F-158", "patch-MoP.MPQ", "IsleOfThunder"),   # the island is on Pandaria's map 870
        1669: ("F-159_argus", "F-159", "patch-Argus.MPQ", "Argus"),
        1718: ("F-160_nazjatar", "F-160", "patch-Nazjatar.MPQ", "Nazjatar"),
        2694: ("F-162_harandar", "F-162", "patch-Harandar.MPQ", "Harandar"),
        2222: ("F-166_shadowlands", "F-166", "patch-Shadowlands.MPQ", "Shadowlands"),
        2374: ("F-183_zereth-mortis", "F-183", "patch-ZerethMortis.MPQ", "ZerethMortis"),
        # Zaralek Cavern shows Dragon Isles' screen 603 in retail too: its own copy of the row and images
        2454: ("F-184_zaralek-cavern", "F-184", "patch-ZaralekCavern.MPQ", "ZaralekCavern"),
        2548: ("F-185_emerald-dream", "F-185", "patch-EmeraldDreamDF.MPQ", "EmeraldDreamDF"),
        2706: ("F-186_undermine", "F-186", "patch-Undermine.MPQ", "Undermine"),
        2771: ("F-187_voidstorm", "F-187", "patch-Voidstorm.MPQ", "Voidstorm"),
        # maps that showed Kalimdor's screen (3) or none; mop_map_port.py's LOADING_SCREENS points their map rows here
        860: ("F-134_mop-wandering-isle", "F-134", "patch-MoP.MPQ", "WanderingIsle"),
        870: ("F-133_mop-pandaria", "F-133", "patch-MoP.MPQ", "Pandaria"),
        1468: ("F-179_mardum", "F-179", "patch-Mardum.MPQ", "VaultOfTheWardens"),
        1481: ("F-179_mardum", "F-179", "patch-Mardum.MPQ", "Mardum"),
        2175: ("F-137_exiles-reach", "F-137", "patch-ER.MPQ", "ExilesReach"),
        2236: ("F-137_exiles-reach", "F-137", "patch-ER.MPQ", "DarkmaulCitadel"),
        2738: ("F-169_karesh", "F-169", "patch-Karesh.MPQ", "Karesh"),
        # Forever's (wowf), not retail's: run with --build 1.60.1.71139 --maps 2991
        2991: ("F-157_zephras-isle", "F-157", "patch-ZephrasIsle.MPQ", "ZephrasIsle"),
        # Season of Discovery's (wow_classic_era): run with --build 1.15.9.71313 --maps 2784,2789,2791,2804,2832,2856,2875.
        # Its other maps show stock screens (3, 4, 42, 197) or none, which [F-188]_map.sql names directly
        2784: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "DemonFallCanyon"),
        2789: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "TaintedScar"),
        2791: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "StormCliffs"),
        2804: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "CrystalVale"),
        2832: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "NightmareGrove"),
        2856: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "ScarletEnclaveRaid"),
        2875: ("F-188_season-of-discovery", "F-188", "patch-SeasonOfDiscovery.MPQ", "KarazhanCrypts")}
SIZE = 1024
BUILD = None  # --build: images are fetched at it (Forever's aren't in retail)
NARROW, WIDE = 4 / 3, 1.6


def table(cache, name, build):
    path = os.path.join(cache, f"{name}-{build}.csv")
    if not os.path.exists(path):
        open(path, "wb").write(get(f"https://wago.tools/db2/{name}/csv?build={build}"))
    return {r["ID"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}


def image(cache, fdid):
    path = os.path.join(cache, f"{fdid}.blp")
    if not os.path.exists(path):
        data = get(f"{API}/casc/{fdid}?download&version={BUILD}")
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


def skin(cache, row):
    """A skinned screen (Dragonflight on: no plain images, LoadingScreenSkinID set): MainImageFileDataID, a 16:9
    picture with transparent letterbox bars, over black, and LogoFileDataID fitted into the rect the four unnamed
    fields give as left, top, right, bottom fractions of the picture (checked by eye on 603 and 626)."""
    w, h, px = image(cache, int(row["MainImageFileDataID"]))
    px = bytearray(px)
    for k in range(0, len(px), 4):
        a = px[k + 3]
        px[k], px[k + 1], px[k + 2], px[k + 3] = px[k] * a // 255, px[k + 1] * a // 255, px[k + 2] * a // 255, 255
    logo = int(row["LogoFileDataID"])
    if logo:
        lw, lh, lpx = image(cache, logo)
        left, top, right, bottom = (float(row[k]) for k in sorted(k for k in row if k.startswith("Field_")))
        bw, bh = (right - left) * w, (bottom - top) * h
        scale = min(bw / lw, bh / lh)
        tw, th = int(lw * scale), int(lh * scale)
        x0, y0 = int(left * w + (bw - tw) / 2), int(top * h + (bh - th) / 2)
        lpx = crop_scale(lpx, lw, 0, 0, lw, lh, tw, th)
        for y in range(max(0, -y0), min(th, h - y0)):
            for x in range(max(0, -x0), min(tw, w - x0)):
                s, d = (y * tw + x) * 4, ((y0 + y) * w + x0 + x) * 4
                a = lpx[s + 3]
                for c in range(3):
                    px[d + c] = (lpx[s + c] * a + px[d + c] * (255 - a)) // 255
    return w, h, bytes(px)


def contain(img, aspect):
    """The whole of (w, h, rgba), a 16:9 picture, fitted by width into a black `aspect` frame, scaled to SIZE x SIZE
    (cropping a skinned screen would cut its logo off)."""
    w, h, px = img
    th = round(SIZE * aspect * h / w)  # the picture's height in the stretched SIZE x SIZE image
    out = bytearray(SIZE * SIZE * 4)
    out[3::4] = b"\xff" * (SIZE * SIZE)
    y0 = (SIZE - th) // 2
    out[y0 * SIZE * 4:(y0 + th) * SIZE * 4] = crop_scale(px, w, 0, 0, w, h, SIZE, th)
    return bytes(out)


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
    ap.add_argument("--maps", help="comma-separated map ids (default: all of MAPS)")
    a = ap.parse_args()
    global BUILD
    BUILD = a.build
    os.makedirs(a.cache, exist_ok=True)
    maps, screens = table(a.cache, "Map", a.build), table(a.cache, "LoadingScreens", a.build)
    wanted = {int(m) for m in a.maps.split(",")} if a.maps else set(MAPS)

    jobs, sqls = {}, {}
    for map_id, (modpak, tag, patch, stem) in MAPS.items():
        if map_id not in wanted:
            continue
        sid = maps[str(map_id)]["LoadingScreenID"]
        row = {k: int(v) for k, v in screens[sid].items() if k.endswith("FileDataID")}
        wide169 = row["WideScreen169FileDataID"]
        narrow = row["NarrowScreenFileDataID"]
        wide = row["WideScreenFileDataID"]
        folder = os.path.join(a.common, patch, "Interface", "Glues", "LoadingScreens")
        # keyed by path: maps sharing a screen (Khaz Algar's two) write its images once
        if not (narrow or wide or wide169):
            picture = skin(a.cache, screens[sid])
            jobs[os.path.join(folder, f"LoadScreen{stem}.blp")] = contain(picture, NARROW)
            jobs[os.path.join(folder, f"LoadScreen{stem}Wide.blp")] = contain(picture, WIDE)
        else:
            narrow = (image(a.cache, narrow), NARROW) if narrow else (image(a.cache, wide169), 16 / 9)
            # older screens (346) has only the 4:3 image: the wide one is cropped from it
            wide = ((image(a.cache, wide), WIDE) if wide else (image(a.cache, wide169), 16 / 9) if wide169
                    else narrow)
            jobs[os.path.join(folder, f"LoadScreen{stem}.blp")] = fit(*narrow, NARROW)
            jobs[os.path.join(folder, f"LoadScreen{stem}Wide.blp")] = fit(*wide, WIDE)
        sql = os.path.join(a.modpaks, modpak, "dbc", f"[{tag}]_loadingscreens.sql")
        # a modpak with several maps (F-188) gets one row per screen; maps sharing one (Khaz Algar's) keep the last
        sqls.setdefault(sql, {})[sid] = (
            f"-- Generated by tools/models/retail_loading_screens.py from retail {a.build}'s Map {map_id} and LoadingScreens"
            f" {sid}; images in WHE-common's {patch}\n"
            f"DELETE FROM `loadingscreens` WHERE `id` = {sid};\n"
            "INSERT INTO `loadingscreens` (`id`, `name`, `file_name`, `has_wide_screen`) VALUES "
            f"({sid}, '{stem}', 'Interface\\\\Glues\\\\LoadingScreens\\\\LoadScreen{stem}.blp', 1);\n")
        print(map_id, stem, "screen", sid, "->", sql)
    for sql, rows in sqls.items():
        with open(sql, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(rows.values()))
    with Pool() as pool:
        for path in pool.imap_unordered(_job, jobs.items()):
            print("wrote", path)

    # self-check: every written BLP decodes back at full size
    for path in jobs:
        w, h, _ = decode(path)
        assert (w, h) == (SIZE, SIZE), path


if __name__ == "__main__":
    main()
