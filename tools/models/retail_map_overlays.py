#!/usr/bin/env python3
"""A retail-format zone map (UiMap art style 1) with its explored-area overlays, for a 3.3.5a map (F-157 Zephras Isle).

  python -I retail_map_overlays.py CSV_DIR MODPAK OUT --uimap 2521 --map 2991 --name ZephrasIsle --tag F-157
                                   [--version 1.60.1.71139] [--retail-map 2694 --shift 25 -15]

CSV_DIR holds wago.tools' UiMapXMapArt, UiMapAssignment, WorldMapOverlay, WorldMapOverlayTile and AreaTable exports of
--version (named <table>-<version>.csv). The zone map's 12 tiles come from retail_map_art.py (run it first with the
same NAME and OUT); this writes:

- OUT/Interface/WorldMap/NAME/<Overlay><n>.blp: each WorldMapOverlay of the UiMap's art, its WorldMapOverlayTile
  pieces numbered as 3.3.5a's WorldMapFrame asks for them (row-major from 1). The client takes the last row's and
  column's file size as the smallest power of two, at least 16, holding the rest of the texture; retail stores
  them at least 32, so such pieces are cropped to the client's size (re-encoded as palettized BLP2).
- MODPAK/dbc/[TAG]_NAME_worldmaparea.sql: the zone's WorldMapArea row, id = the UiMap id, or 20000 + it where that's taken
  (as F-149's), bounds from its
  UiMapAssignment on --map.
- MODPAK/dbc/[TAG]_NAME_worldmapoverlay.sql: the overlays, with retail's ids, sizes, offsets and hit rectangles (3.3.5a
  reads the same 1002 x 668 coordinates).

A larger layout (style 5, 3840 x 2560: Nazjatar, F-160) has its overlays, offsets and hit rectangles scaled to
1002 x 668 with the art (retail_map_art.py); retail leaves its hit rectangles 0, so the texture's rectangle is used
(also needs UiMapArt and UiMapArtStyleLayer CSVs).

Ids taken by stock 3.3.5a or another modpak stop the script."""
import argparse, collections, csv, glob, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retail_fetch import API, get  # noqa: E402
from maghar_modern_prep import write_blp  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "races"))
from mop_map_port import chunks  # noqa: E402
from retail_world_map import RETAIL_ID_SHIFT, Dbc, decode, fetch  # noqa: E402
from maghar_modern_prep import crop_scale  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def table(csv_dir, name, version):
    with open(os.path.join(csv_dir, f"{name}-{version}.csv"), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def client_size(total, index):
    """The file width (or height) 3.3.5a's WorldMapFrame expects for piece `index` of a texture `total` wide."""
    if index < (total - 1) // 256:
        return 256
    rest = total - index * 256
    size = 16
    while size < rest:
        size *= 2
    return size


def scaled_pieces(o, tiles, scale, dest, tex, version):
    """A larger layout's overlay: its retail pieces stitched, scaled by `scale` and cut as the client asks; returns the
    number of pieces written."""
    w, h = int(o["TextureWidth"]), int(o["TextureHeight"])
    full = bytearray(w * h * 4)
    for t in tiles:
        data = fetch(f"{API}/casc/{t['FileDataID']}?download&version={version}")
        if not data or data[:4] != b"BLP2":        # a file the build doesn't have (The Forbidden Reach): left clear
            print(f"overlay {o['ID']}: piece {t['FileDataID']} isn't a BLP at {version}, left transparent")
            continue
        path = os.path.join(dest, f"_{t['FileDataID']}.tmp")
        open(path, "wb").write(data)
        tw, th, px = decode(path)
        os.remove(path)
        x0, y0 = int(t["ColIndex"]) * 256, int(t["RowIndex"]) * 256
        for y in range(min(th, h - y0)):
            n = min(tw, w - x0) * 4
            full[((y0 + y) * w + x0) * 4:((y0 + y) * w + x0) * 4 + n] = px[y * tw * 4:y * tw * 4 + n]
    sw, sh = max(1, round(w * scale)), max(1, round(h * scale))
    small = crop_scale(full, w, 0, 0, w, h, sw, sh)
    across, down = (sw + 255) // 256, (sh + 255) // 256
    for row in range(down):
        for col in range(across):
            cw, ch = client_size(sw, col), client_size(sh, row)
            piece = bytearray(cw * ch * 4)  # transparent past the texture's edge
            x0, y0 = col * 256, row * 256
            n = min(cw, sw - x0) * 4
            for y in range(min(ch, sh - y0)):
                piece[y * cw * 4:y * cw * 4 + n] = small[((y0 + y) * sw + x0) * 4:((y0 + y) * sw + x0) * 4 + n]
            write_blp(os.path.join(dest, f"{tex}{row * across + col + 1}.blp"), cw, ch, piece)
    return across * down


def terrain_areas(terrain, ox, oy, w, h, bounds, zone):
    """Areas of the chunks under an overlay's rectangle (pixels of the 1002 x 668 map, whose top left is the zone map's
    xmax, ymax): the most common subzone, then any others with at least a quarter as many chunks, up to four."""
    xmin, ymin, xmax, ymax = bounds
    x_hi, x_lo = xmax - oy / 668 * (xmax - xmin), xmax - (oy + h) / 668 * (xmax - xmin)
    y_hi, y_lo = ymax - ox / 1002 * (ymax - ymin), ymax - (ox + w) / 1002 * (ymax - ymin)
    count = collections.Counter(area for area, x, y, _, _ in terrain
                                if x_lo <= x <= x_hi and y_lo <= y <= y_hi and area not in (0, zone))
    top = count.most_common(4)
    return [area for area, n in top if n * 4 >= top[0][1]] if top else []


def taken(table_name, own_tag, stock):
    ids = {r[0] for r in Dbc(stock).records}
    for f in glob.glob(os.path.join(HERE, "..", "..", "modpaks", "*", "dbc", f"*{table_name}*.sql")):
        if f"[{own_tag}]" not in os.path.basename(f):
            ids |= {int(i) for i in re.findall(r"`id` = (\d+),", open(f, encoding="utf-8").read())}
    return ids


def block(tbl, row, comment):
    cols = ",\n".join(f"  `{k}` = {v!r}" if isinstance(v, str) else f"  `{k}` = {v}" for k, v in row.items())
    return f"\n-- {comment}\nDELETE FROM `{tbl}` WHERE `id` = {row['id']};\nINSERT INTO `{tbl}` SET\n{cols};\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv_dir")
    p.add_argument("modpak")
    p.add_argument("out")
    p.add_argument("--uimap", required=True)
    p.add_argument("--map", type=int, required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--version", default="1.60.1.71139")
    p.add_argument("--stock-dbc", default=os.path.join(HERE, "..", "..", "..", "References", "original-client-dbc"))
    p.add_argument("--tiles", help="the map's converted tiles: overlays retail gives no area get the subzones there")
    p.add_argument("--wma-id", type=int, help="an existing WorldMapArea (F-149's zone maps): its overlays only, no row")
    p.add_argument("--retail-map", type=int, help="retail's map of the UiMap's assignment, when the tiles were moved to "
                   "--map (adt_move.py): F-162's Harandar, 2694 on 0")
    p.add_argument("--area", type=int, help="the zone's area where retail's assignment gives none (a floor such as "
                   "Oribos's UiMap 1670: area 0 would make the row a continent)")
    p.add_argument("--shift", type=int, nargs=2, default=(0, 0), metavar=("DCOL", "DROW"),
                   help="the tiles' move (adt_move.py's DCOL DROW): the bounds move with them")
    a = p.parse_args()

    art = next(r["UiMapArtID"] for r in table(a.csv_dir, "UiMapXMapArt", a.version)
               if r["UiMapID"] == a.uimap and r["PhaseID"] == "0")
    own = next((r for r in table(a.csv_dir, "UiMapAssignment", a.version)
                if r["UiMapID"] == a.uimap and int(r["MapID"]) == (a.retail_map or a.map) and float(r["UiMin_0"]) == 0
                and float(r["UiMax_0"]) == 1), None)
    if own is None and not a.wma_id:
        sys.exit(f"UiMap {a.uimap} has no whole-map assignment on map {a.map}")
    # the bounds only place overlays on the tiles (--tiles); an existing zone map (--wma-id) may lack them
    xmin, ymin, xmax, ymax = (float(own[k]) for k in ("Region_0", "Region_1", "Region_3", "Region_4")) if own else (0,) * 4
    # a tile is 1600 / 3 yards; a column east is Y down, a row south is X down
    dx, dy = -a.shift[1] * 1600 / 3, -a.shift[0] * 1600 / 3
    xmin, xmax, ymin, ymax = xmin + dx, xmax + dx, ymin + dy, ymax + dy
    terrain = chunks(a.tiles) if a.tiles and own else []
    derived = []
    style = next(r["UiMapArtStyleID"] for r in table(a.csv_dir, "UiMapArt", a.version) if r["ID"] == art)
    layer = next(r for r in table(a.csv_dir, "UiMapArtStyleLayer", a.version)
                 if r["UiMapArtStyleID"] == style and r["LayerIndex"] == "0")
    scale = 1002 / int(layer["LayerWidth"])  # 1 for style 1; a larger layout's overlays are scaled down with its art
    overlays = sorted((r for r in table(a.csv_dir, "WorldMapOverlay", a.version) if r["UiMapArtID"] == art),
                      key=lambda r: int(r["ID"]))
    pieces = {}
    for r in table(a.csv_dir, "WorldMapOverlayTile", a.version):
        if r["LayerIndex"] == "0" and r["FileDataID"] != "0":   # 0: no picture (hover-only)
            pieces.setdefault(r["WorldMapOverlayID"], []).append(r)
    bare = [r["ID"] + " " + r["AreaID_0"] for r in overlays if r["ID"] not in pieces]
    if bare:
        print("overlays without pieces, left out:", ", ".join(bare))
    overlays = [r for r in overlays if r["ID"] in pieces]

    # the UiMap id where free, else RETAIL_ID_SHIFT + it (F-149's rule)
    busy_wma = set() if a.wma_id else taken("worldmaparea", a.tag, os.path.join(a.stock_dbc, "WorldMapArea.dbc"))
    wma_id = a.wma_id or next((i for i in (int(a.uimap), RETAIL_ID_SHIFT + int(a.uimap)) if i not in busy_wma), None)
    if wma_id is None:
        sys.exit(f"WorldMapArea ids {a.uimap} and {RETAIL_ID_SHIFT + int(a.uimap)} are taken")
    busy = taken("worldmapoverlay", a.tag, os.path.join(a.stock_dbc, "WorldMapOverlay.dbc"))
    clash = [r["ID"] for r in overlays if int(r["ID"]) in busy]
    if clash:
        sys.exit(f"WorldMapOverlay ids {clash} are taken")

    areas = {r["ID"]: r["AreaName_lang"] for r in table(a.csv_dir, "AreaTable", a.version)}
    dest = os.path.join(a.out, "Interface", "WorldMap", a.name)
    os.makedirs(dest, exist_ok=True)
    sql, names, cropped = [], {a.name.lower()}, 0     # the zone art is <name>1..12: an overlay mustn't take that name (the Eye of Azshara)
    for o in overlays:
        area = o["AreaID_0"]
        tex = "".join(ch for ch in areas.get(area, f"Overlay{o['ID']}") if ch.isalnum())
        if tex.lower() in names:        # two overlays of one area (Thaldraszus' Temporal Conflux): the id tells them apart
            tex += o["ID"]
        names.add(tex.lower())
        w, h = int(o["TextureWidth"]), int(o["TextureHeight"])
        ox, oy = int(o["OffsetX"]), int(o["OffsetY"])
        hit = [int(o[k]) for k in ("HitRectTop", "HitRectLeft", "HitRectBottom", "HitRectRight")]
        if scale != 1:
            cropped += scaled_pieces(o, pieces[o["ID"]], scale, dest, tex, a.version)
            w, h, ox, oy = max(1, round(w * scale)), max(1, round(h * scale)), round(ox * scale), round(oy * scale)
            hit = [round(v * scale) for v in hit]
        if not any(hit):  # retail's newer maps leave them 0: the texture's rectangle, for the area name on hover
            hit = [oy, ox, oy + h, ox + w]
        across = (w + 255) // 256
        for t in pieces[o["ID"]] if scale == 1 else ():
            row, col = int(t["RowIndex"]), int(t["ColIndex"])
            target = os.path.join(dest, f"{tex}{row * across + col + 1}.blp")
            data = get(f"{API}/casc/{t['FileDataID']}?download&version={a.version}")
            fw, fh = struct.unpack_from("<II", data, 12)
            cw, ch = client_size(w, col), client_size(h, row)
            if (fw, fh) == (cw, ch):
                open(target, "wb").write(data)
                continue
            assert fw >= cw and fh >= ch, (o["ID"], row, col, fw, fh, cw, ch)
            tmp = target + ".src"
            open(tmp, "wb").write(data)
            # decode, not mop_map_art.read_rgba: that reads DXT1's 1-bit alpha as opaque, so the piece's transparent
            # pixels came out black (bars on Zephras Isle's map past ThendalGrove's and ShendarVillage's last pieces)
            _, _, px = decode(tmp)
            os.remove(tmp)
            crop = b"".join(bytes(px[y * fw * 4:(y * fw + cw) * 4]) for y in range(ch))
            write_blp(target, cw, ch, crop)
            cropped += 1
        ids = [int(o["AreaID_%d" % k]) for k in range(4)]
        if not any(ids) and terrain:   # retail names no area (the Isle of Thunder): the subzones the tiles put there
            ids = (terrain_areas(terrain, ox, oy, w, h, (xmin, ymin, xmax, ymax), int(own["AreaID"])) + [0] * 4)[:4]
            derived.append("%s %s" % (o["ID"], ids))
        sql.append(block("worldmapoverlay", {
            "id": int(o["ID"]), "map_area_id": wma_id, "area_id_1": ids[0], "area_id_2": ids[1],
            "area_id_3": ids[2], "area_id_4": ids[3], "map_point_x": 0, "map_point_y": 0,
            "texture_name": tex, "texture_width": w, "texture_height": h,
            "offset_x": ox, "offset_y": oy,
            "hit_rect_top": hit[0], "hit_rect_left": hit[1], "hit_rect_bottom": hit[2], "hit_rect_right": hit[3]},
            areas.get(area, tex)))

    head = f"-- Generated by tools/models/retail_map_overlays.py from {a.version}'s UiMap {a.uimap}: change the script, not this file.\n"
    dbc = os.path.join(a.modpak, "dbc")
    if not a.wma_id:
        wma = block("worldmaparea", {
            "id": wma_id, "map_id": a.map, "area_id": a.area or int(own["AreaID"]), "area_name": a.name,
            "loc_left": round(ymax, 2), "loc_right": round(ymin, 2), "loc_top": round(xmax, 2),
            "loc_bottom": round(xmin, 2), "display_map_id": -1, "default_dungeon_floor": 0, "parent_world_map_id": 0},
            a.name)
        open(os.path.join(dbc, f"[{a.tag}]_{a.name}_worldmaparea.sql"), "w", encoding="utf-8", newline="\n").write(head + wma)
    open(os.path.join(dbc, f"[{a.tag}]_{a.name}_worldmapoverlay.sql"), "w", encoding="utf-8", newline="\n").write(head + "".join(sql))
    print(f"{a.name}: WorldMapArea {wma_id}, {len(overlays)} overlays, {sum(len(pieces[o['ID']]) for o in overlays)} "
          f"pieces ({cropped} cropped or scaled to the client's size)")
    if derived:
        print(f"areas from the tiles for {len(derived)} overlays retail gives none: {'; '.join(derived)}")


if __name__ == "__main__":
    assert [client_size(302, i) for i in (0, 1)] == [256, 64] and client_size(265, 1) == 16 and client_size(256, 0) == 256
    main()
