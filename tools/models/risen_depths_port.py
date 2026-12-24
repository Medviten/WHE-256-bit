#!/usr/bin/env python3
"""The Risen Depths (F-170): Sirus's custom zone (its map 10001, tiles `Sirus2`) from Kalibros's extract, as map 10001
`RisenDepths`. Its tiles are 3.3.5a already; Sirus's area ids (10004-10465) clash with retail's (Nazjatar is 10052),
so areas become 30000 + (id - 10000) and explore bits 5938 + (bit - 2980), in the tiles' MCNK headers too.

  python -I risen_depths_port.py ASSEMBLED SIRUS_DBC_DIR WHE_COMMON MODPAK STOCK

STOCK: References/WotLK_stock_patch_files (every stock file, extracted): Sirus's copies of stock paths (131: barrels,
rocks, Stormwind trim) are left out, so the patch overrides nothing outside the zone.

ASSEMBLED: the extract's files, newest copy over Sirus's patches, tiles renamed (D:/wow-scratch/risen/assemble.py);
SIRUS_DBC_DIR: its ruRU DBFilesClient (patch-ruRU-4). Writes WHE_COMMON/patch-RisenDepths.MPQ (tiles with the new
area ids, the models, textures and world map art the tiles use) and the modpak's Map, AreaTable, WorldMapArea,
WorldMapOverlay SQL and .tele targets. Names are Sirus's Russian ones in English (its overlay textures give most).
Sirus's sounds, zone music and lights are its own ids: left out (0, the default light)."""
import os, shutil, struct, sys

MAP, DIRECTORY, TAG = 10001, "RisenDepths", "F-170"
AREA_BASE, BIT_BASE = 30000, 5938
NAMES = {10004: "Shelter", 10050: "The Risen Depths", 10051: "The Flooded Ruins", 10052: "Murloc Spawning Grounds",
         10053: "Charybdis' Lair", 10054: "Pearlfin Lands", 10055: "Rusty Gorge", 10056: "Ammonite Reef",
         10058: "Lightning Lagoon", 10059: "Foggy Shoal", 10060: "Shutter Island", 10061: "Bloodtide Island",
         10062: "Heart of the Mist", 10064: "Aquarion Ridge", 10065: "The Abyss", 10066: "Coralclaw Island",
         10067: "Station of the Elementals", 10068: "Witch Isle", 10069: "The Cursed Ship", 10070: "Predatory Reef",
         10071: "Kalo'thera Memorial", 10072: "Tel'serai Temple", 10073: "Viceroy Nezhar's Headquarters",
         10074: "Kraken's Tomb", 10075: "Khajiri Ruins", 10433: "The Endless Depths", 10465: "Cultist Lair"}
FLAGS = 0x4440          # Nazjatar's: Sirus's 0x40 plus F-006's flying flags
WMA = {899: 30899}      # Sirus's zone map (its continent row 966 isn't ported: no continent map)
OVERLAY_BASE = 30600    # Sirus's overlay ids 3610-3627 -> 30610-30627
TELES = {10073: "RisenDepths", 10061: "BloodtideIsland", 10066: "CoralclawIsland", 10072: "TelseraiTemple"}


def dbc(path):
    d = open(path, "rb").read()
    n, f, rs, ss = struct.unpack_from("<4I", d, 4)
    strs = d[20 + n * rs:]
    s = lambda o: strs[o:strs.index(b"\0", o)].decode("utf8", "replace") if 0 < o < len(strs) else ""
    return [struct.unpack_from("<%dI" % f, d, 20 + i * rs) for i in range(n)], s


def fl(v):
    return round(struct.unpack("<f", struct.pack("<I", v))[0], 4)


def area(a):
    return AREA_BASE + a - 10000 if a else 0


def chunks(d):
    """(offset of each MCNK's header data, its MCVT data) in a 3.3.5a ADT."""
    i = 0
    while i < len(d):
        tag, size = d[i:i + 4], struct.unpack_from("<I", d, i + 4)[0]
        if tag == b"KNCM":
            yield i + 8, size
        i += 8 + size


def retile(src, dst):
    """Copy the map's tiles with the new area ids; {old area: [(x, y, z) of each chunk's middle]} for the teles."""
    os.makedirs(dst, exist_ok=True)
    where = {}
    for f in sorted(os.listdir(src)):
        d = bytearray(open(os.path.join(src, f), "rb").read())
        if f.endswith(".adt"):
            for h, size in chunks(d):
                a = struct.unpack_from("<I", d, h + 0x34)[0]
                struct.pack_into("<I", d, h + 0x34, area(a))
                x, y, z = struct.unpack_from("<3f", d, h + 0x68)    # MCNK position: world X, Y (its corner), base height
                mcvt = h + struct.unpack_from("<I", d, h + 0x14)[0] - 8 + 8
                hs = struct.unpack_from("<145f", d, mcvt)
                where.setdefault(a, []).append((x - 16.67, y - 16.67, z + sorted(hs)[72]))
        open(os.path.join(dst, f), "wb").write(d)
    return where


def sets(table, key, rows):
    out = []
    for r in rows:
        out.append("DELETE FROM `%s` WHERE `%s` = %s;\nINSERT INTO `%s` SET\n%s;\n" % (
            table, key, r[key], table, ",\n".join("  `%s` = %s" % (k, q(v)) for k, v in r.items())))
    return "\n".join(out)


def q(v):
    return "'%s'" % v.replace("'", "''") if isinstance(v, str) else str(v)


def main():
    assembled, dbcdir, common, modpak = sys.argv[1:5]
    out = os.path.join(common, "patch-RisenDepths.MPQ")
    stock = set()
    for sub in ("patch-3_extracted", "patch-enUS-3_extracted"):
        root = os.path.join(sys.argv[5], sub)
        for d, _, fs in os.walk(root):
            stock |= {os.path.relpath(os.path.join(d, f), root).replace("\\", "/").lower() for f in fs}
    for d, _, fs in os.walk(assembled):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), assembled)
            key = rel.replace("\\", "/").lower()
            if key.startswith("world/maps/risendepths/") or key in stock:
                continue
            t = os.path.join(out, rel)
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copyfile(os.path.join(d, f), t)
    where = retile(os.path.join(assembled, "World", "Maps", DIRECTORY), os.path.join(out, "World", "Maps", DIRECTORY))

    A, _ = dbc(os.path.join(dbcdir, "AreaTable.dbc"))
    areas = [dict(id=area(r[0]), map_id=MAP, zone_id=area(r[2]), area_bit=BIT_BASE + r[3] - 2980 if r[3] else 0,
                  flags=FLAGS, sound_provider_pref=0, sound_provider_pref_underwater=0, ambience=0, zone_music=0,
                  zone_music_intro=0, exploration_level=80, name_enus=NAMES[r[0]], name_flags=16712190,
                  faction_group=0, liquid_type_1=0, liquid_type_2=0, liquid_type_3=0, liquid_type_4=0,
                  min_elevation=-500, light_ambient_multiplier=0, light_id=0) for r in A if r[1] == MAP]
    assert len(areas) == len(NAMES), len(areas)
    W, ws = dbc(os.path.join(dbcdir, "WorldMapArea.dbc"))
    wma = [dict(id=WMA[r[0]], map_id=MAP, area_id=area(r[2]), area_name=ws(r[3]), loc_left=fl(r[4]),
                loc_right=fl(r[5]), loc_top=fl(r[6]), loc_bottom=fl(r[7]), display_map_id=-1, default_dungeon_floor=0,
                parent_world_map_id=0) for r in W if r[0] in WMA]
    O, os_ = dbc(os.path.join(dbcdir, "WorldMapOverlay.dbc"))
    ov = [dict(id=OVERLAY_BASE + r[0] - 3600, map_area_id=WMA[r[1]], area_id_1=area(r[2]), area_id_2=area(r[3]),
               area_id_3=area(r[4]), area_id_4=area(r[5]), map_point_x=r[6], map_point_y=r[7], texture_name=os_(r[8]),
               texture_width=r[9], texture_height=r[10], offset_x=r[11], offset_y=r[12], hit_rect_top=r[13],
               hit_rect_left=r[14], hit_rect_bottom=r[15], hit_rect_right=r[16]) for r in O if r[1] in WMA]
    head = "-- Generated by tools/models/risen_depths_port.py from Sirus's DBCs: change the script, not this file.\n\n"
    os.makedirs(os.path.join(modpak, "dbc"), exist_ok=True)
    files = {
        "dbc/[%s]_map.sql" % TAG: head + "-- The Risen Depths (Sirus's map 10001, tiles `Sirus2`, here `RisenDepths`): expansion 2, which a "
        "3.3.5 account may enter\n" + sets("map", "id", [dict(
            id=MAP, directory=DIRECTORY, instance_type=0, flags=0, pvp=0, name_enus="The Risen Depths",
            name_flags=16712190, area_table_id=0, desc_0_enus="", desc_0_flags=16712188, desc_1_enus="",
            desc_1_flags=16712188, loading_screen_id=0, minimap_icon_scale=1, corpse_map_id=-1, corpse_x=0,
            corpse_y=0, time_override=-1, expansion=2, raid_offset=0, max_players=0)]) + "\n" + sets(
            "mapdifficulty", "id", [dict(id=MAP, map_id=MAP, difficulty=0, message_enus="", message_flags=16712188,
                                         lockout_duration=0, max_players=0, difficulty_string="")]),
        "dbc/[%s]_areatable.sql" % TAG: head + sets("areatable", "id", areas),
        "dbc/[%s]_worldmaparea.sql" % TAG: head + sets("worldmaparea", "id", wma),
        "dbc/[%s]_worldmapoverlay.sql" % TAG: head + sets("worldmapoverlay", "id", ov),
    }
    tele = []
    for i, (a, name) in enumerate(sorted(TELES.items())):
        pts = sorted(where[a], key=lambda p: p[2])
        x, y, z = pts[len(pts) // 2]                     # the chunk of median height: on the area's ground
        tele.append("(%d, %.2f, %.2f, %.2f, 0, %d, '%s')" % (170000 + i, x, y, z + 2, MAP, name))
    os.makedirs(os.path.join(modpak, "sql", "db-world", "base"), exist_ok=True)
    files["sql/db-world/base/[%s]_game_tele.sql" % TAG] = (
        head.replace("from Sirus's DBCs", "from the tiles") + "-- .tele targets: the middle of a chunk of median "
        "height in each area\nDELETE FROM `game_tele` WHERE `map` = %d;\nINSERT INTO `game_tele` (`id`, `position_x`, "
        "`position_y`, `position_z`, `orientation`, `map`, `name`) VALUES\n%s;\n" % (MAP, ",\n".join(tele)))
    for rel, text in files.items():
        open(os.path.join(modpak, rel), "w", encoding="utf8", newline="\n").write(text)
    print("%d areas, %d overlays, %d teles; tiles and %s" % (len(areas), len(ov), len(tele), out))


if __name__ == "__main__":
    main()
