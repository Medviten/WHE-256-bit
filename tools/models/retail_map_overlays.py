#!/usr/bin/env python3
"""A retail-format zone map (UiMap art style 1) with its explored-area overlays, for a 3.3.5a map (F-157 Zephras Isle).

  python -I retail_map_overlays.py CSV_DIR MODPAK OUT --uimap 2521 --map 2991 --name ZephrasIsle --tag F-157
                                   [--version 1.60.1.71139]

CSV_DIR holds wago.tools' UiMapXMapArt, UiMapAssignment, WorldMapOverlay, WorldMapOverlayTile and AreaTable exports of
--version (named <table>-<version>.csv). The zone map's 12 tiles come from retail_map_art.py (run it first with the
same NAME and OUT); this writes:

- OUT/Interface/WorldMap/NAME/<Overlay><n>.blp: each WorldMapOverlay of the UiMap's art, its WorldMapOverlayTile
  pieces numbered as 3.3.5a's WorldMapFrame asks for them (row-major from 1). The client takes the last row's and
  column's file size as the smallest power of two, at least 16, holding the rest of the texture; retail stores
  them at least 32, so such pieces are cropped to the client's size (re-encoded as palettized BLP2).
- MODPAK/dbc/[TAG]_worldmaparea.sql: the zone's WorldMapArea row, id = the UiMap id (as F-149's), bounds from its
  UiMapAssignment on --map.
- MODPAK/dbc/[TAG]_worldmapoverlay.sql: the overlays, with retail's ids, sizes, offsets and hit rectangles (3.3.5a
  reads the same 1002 x 668 coordinates).

Ids taken by stock 3.3.5a or another modpak stop the script."""
import argparse, csv, glob, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retail_fetch import API, get  # noqa: E402
from maghar_modern_prep import write_blp  # noqa: E402
from mop_map_art import read_rgba  # noqa: E402
from retail_world_map import Dbc  # noqa: E402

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
    a = p.parse_args()

    art = next(r["UiMapArtID"] for r in table(a.csv_dir, "UiMapXMapArt", a.version)
               if r["UiMapID"] == a.uimap and r["PhaseID"] == "0")
    own = next(r for r in table(a.csv_dir, "UiMapAssignment", a.version)
               if r["UiMapID"] == a.uimap and int(r["MapID"]) == a.map and float(r["UiMin_0"]) == 0
               and float(r["UiMax_0"]) == 1)
    xmin, ymin, xmax, ymax = (float(own[k]) for k in ("Region_0", "Region_1", "Region_3", "Region_4"))
    overlays = sorted((r for r in table(a.csv_dir, "WorldMapOverlay", a.version) if r["UiMapArtID"] == art),
                      key=lambda r: int(r["ID"]))
    pieces = {}
    for r in table(a.csv_dir, "WorldMapOverlayTile", a.version):
        if r["LayerIndex"] == "0":
            pieces.setdefault(r["WorldMapOverlayID"], []).append(r)
    bare = [r["ID"] + " " + r["AreaID_0"] for r in overlays if r["ID"] not in pieces]
    if bare:
        print("overlays without pieces, left out:", ", ".join(bare))
    overlays = [r for r in overlays if r["ID"] in pieces]

    wma_id = int(a.uimap)
    if wma_id in taken("worldmaparea", a.tag, os.path.join(a.stock_dbc, "WorldMapArea.dbc")):
        sys.exit(f"WorldMapArea id {wma_id} is taken")
    busy = taken("worldmapoverlay", a.tag, os.path.join(a.stock_dbc, "WorldMapOverlay.dbc"))
    clash = [r["ID"] for r in overlays if int(r["ID"]) in busy]
    if clash:
        sys.exit(f"WorldMapOverlay ids {clash} are taken")

    areas = {r["ID"]: r["AreaName_lang"] for r in table(a.csv_dir, "AreaTable", a.version)}
    dest = os.path.join(a.out, "Interface", "WorldMap", a.name)
    os.makedirs(dest, exist_ok=True)
    sql, names, cropped = [], set(), 0
    for o in overlays:
        area = o["AreaID_0"]
        tex = "".join(ch for ch in areas.get(area, f"Overlay{o['ID']}") if ch.isalnum())
        assert tex.lower() not in names, tex
        names.add(tex.lower())
        w, h = int(o["TextureWidth"]), int(o["TextureHeight"])
        across = (w + 255) // 256
        for t in pieces[o["ID"]]:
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
            _, _, px = read_rgba(tmp)
            os.remove(tmp)
            crop = b"".join(bytes(px[y * fw * 4:(y * fw + cw) * 4]) for y in range(ch))
            write_blp(target, cw, ch, crop)
            cropped += 1
        sql.append(block("worldmapoverlay", {
            "id": int(o["ID"]), "map_area_id": wma_id, "area_id_1": int(o["AreaID_0"]), "area_id_2": int(o["AreaID_1"]),
            "area_id_3": int(o["AreaID_2"]), "area_id_4": int(o["AreaID_3"]), "map_point_x": 0, "map_point_y": 0,
            "texture_name": tex, "texture_width": w, "texture_height": h,
            "offset_x": int(o["OffsetX"]), "offset_y": int(o["OffsetY"]),
            "hit_rect_top": int(o["HitRectTop"]), "hit_rect_left": int(o["HitRectLeft"]),
            "hit_rect_bottom": int(o["HitRectBottom"]), "hit_rect_right": int(o["HitRectRight"])},
            areas.get(area, tex)))

    head = f"-- Generated by tools/models/retail_map_overlays.py from {a.version}'s UiMap {a.uimap}: change the script, not this file.\n"
    wma = block("worldmaparea", {
        "id": wma_id, "map_id": a.map, "area_id": int(own["AreaID"]), "area_name": a.name,
        "loc_left": round(ymax, 2), "loc_right": round(ymin, 2), "loc_top": round(xmax, 2),
        "loc_bottom": round(xmin, 2), "display_map_id": -1, "default_dungeon_floor": 0, "parent_world_map_id": 0},
        a.name)
    dbc = os.path.join(a.modpak, "dbc")
    open(os.path.join(dbc, f"[{a.tag}]_worldmaparea.sql"), "w", encoding="utf-8", newline="\n").write(head + wma)
    open(os.path.join(dbc, f"[{a.tag}]_worldmapoverlay.sql"), "w", encoding="utf-8", newline="\n").write(head + "".join(sql))
    print(f"{a.name}: WorldMapArea {wma_id}, {len(overlays)} overlays, {sum(len(pieces[o['ID']]) for o in overlays)} "
          f"pieces ({cropped} cropped to the client's size)")


if __name__ == "__main__":
    assert [client_size(302, i) for i in (0, 1)] == [256, 64] and client_size(265, 1) == 16 and client_size(256, 0) == 256
    main()
