"""Kalibros's ship game (mod-seamless-ocean's SeamlessShips: hulls, Shipwright, pirates and navies, salvage, cannons,
fishing at sea) as WHE modpak F-189: world SQL and DBC rows from his EsteriaWow world SQL.

His SQL builds rows through temporary tables and his own database names, so it is run, in the order his server
applied it, in a scratch database (the local WSL Docker MySQL, `ship_scratch`) whose tables are a deployed realm's
(--ddl: mysqldump --no-data of War's world tables; our base SQL is an older schema); the rows left there are written out:
  - world tables: sql/db-world/base/zz_[AUTO,F-189]_<nn>_<table>.sql, DELETE by key, then the rows
  - AC *_dbc override tables: dbc/[F-189]_<dbc>.sql in WHE's dbc tables (DBCTool's column names, same field order)
Left out: his sea maps, handoff rules, island moves and graveyards (his atlas; ours is WHE F-164), and creature spawns
on his sea maps (the fleets and wreck sites: regenerated for our seas by --fleet, see fleet()).

  python -I seamless_ships_port.py KALIBROS_SERVER_REPO WHE_ROOT
"""
import argparse
import glob
import math
import os
import random
import re
import subprocess
import sys

TAG = "F-189"
MODPAK = "F-189_seamless-ships"
CONTAINER = "wow-server-ac-database-1"
SCRATCH = "ship_scratch"
MOD = "modules/mod-seamless-ocean/data/sql/db-world/"
REVS = "data/sql/updates/pending_db_world/"
# The order his dev server applied them in: the test ship (Dec 1), the module's ship files (Dec 2, then 03434dbd's,
# which the core updates copy hulls 9610009-12 and pirate 9610050 from), then 03434dbd's core updates.
FILES = [MOD + f for f in ("seamless_test_ship.sql", "seamless_ship_vehicles.sql", "seamless_ship_spells.sql",
                           "seamless_ships.sql", "seamless_ships_dbc.sql", "seamless_ships_game.sql",
                           "seamless_shipwright_tele.sql")] + \
        [REVS + "rev_%s.sql" % r for r in ("1797433720100145000", "1797462387747985200", "1797466241608965500",
                                           "1797468820566644300", "1797473050458611700", "1797476257011144400",
                                           "1797523123000000000", "1797529923000000000", "1797531160000000000")]
WORLD = {  # table: key column (DELETE ... WHERE key IN rows)
    "creature_template": "entry", "creature_template_model": "CreatureID", "creature_template_spell": "CreatureID",
    "npc_spellclick_spells": "npc_entry", "creature_model_info": "DisplayID", "item_template": "entry",
    "spell_script_names": "spell_id", "npc_text": "ID", "achievement_reward": "ID",
    "skill_fishing_base_level": "entry", "fishing_loot_template": "Entry",
    "creature": "guid", "game_tele": "id"}  # those two: only the Shipwrights on stock maps (sea maps dropped first)
DBC = ["vehicleseat", "vehicle", "creaturemodeldata", "creaturedisplayinfo", "spell", "achievement", "spellvisual",
       "chartitles", "achievement_category"]
# Tables his files also write that stay out (his atlas, his characters) but must exist for the files to run.
# Stock rows his SQL copies (CREATE TEMPORARY TABLE ... SELECT): seeded from a realm (--seed), not written out.
SEED = {"creature_template": ("entry", (26548, 27587, 34929)), "item_template": ("entry", (31350,))}
ASIDE = ["map_dbc", "game_graveyard", "graveyard_zone", "waypoint_data", "creature_addon",
         "seamless_ocean_boundary", "characters",
         # his sea maps 1461-1471 (the fishing rows stay: area 214 is the core's fallback loot on any sea map)
         "mapdifficulty_dbc"]


def mysql(sql, db=SCRATCH, capture=True):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", "-i", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -N -B %s' % db],
                       input=sql.encode("utf8"), capture_output=capture)
    if r.returncode:
        sys.exit("mysql failed: %s" % r.stderr.decode("utf8", "replace")[:2000])
    return r.stdout.decode("utf8") if capture else ""


def dump(table):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --default-character-set=utf8mb4 '
                        '--no-create-info --complete-insert --skip-extended-insert --skip-comments --compact '
                        '--order-by-primary %s %s' % (SCRATCH, table)], capture_output=True)
    if r.returncode:
        sys.exit("mysqldump %s failed: %s" % (table, r.stderr.decode()[:500]))
    return [l for l in r.stdout.decode("utf8").splitlines() if l.startswith("INSERT INTO")]


def scratch(ddl_file, seed_file, kalibros):
    mysql("DROP DATABASE IF EXISTS %s; CREATE DATABASE %s;" % (SCRATCH, SCRATCH), db="")
    ddl = [open(ddl_file, encoding="utf8").read()]
    ddl.append("CREATE TABLE seamless_ocean_boundary (map INT, tile_x INT, tile_y INT, min_x FLOAT, max_x FLOAT, "
               "min_y FLOAT, max_y FLOAT, to_map INT, dx FLOAT, dy FLOAT, PRIMARY KEY (map, tile_x, tile_y));")
    ddl.append("CREATE TABLE characters (guid INT PRIMARY KEY, map INT, position_x FLOAT, position_y FLOAT);")
    mysql("\n".join(ddl))
    mysql(open(seed_file, encoding="utf8").read())
    for f in FILES:
        text = open(os.path.join(kalibros, f), encoding="utf8").read()
        text = re.sub(r"`?housing_dev_(world|characters)`?\.", "", text)
        mysql(text)
        print("ran", f)
    for table, (key, ids) in SEED.items():
        mysql("DELETE FROM `%s` WHERE `%s` IN (%s);" % (table, key, ", ".join(map(str, ids))))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf8", newline="\n").write(text)


def world(out, header):
    for old in glob.glob(os.path.join(out, "sql/db-world/base", "zz_[[]AUTO,%s]_*.sql" % TAG)):
        os.remove(old)   # numbered by WORLD's order: a table added or dropped renumbers the rest
    for i, (table, key) in enumerate(WORLD.items()):
        rows = dump(table)
        path = os.path.join(out, "sql/db-world/base", "zz_[AUTO,%s]_%02d_%s.sql" % (TAG, 10 + i, table))
        if not rows:
            if os.path.exists(path):
                os.remove(path)
            continue
        keys = sorted(set(mysql("SELECT DISTINCT `%s` FROM `%s`" % (key, table)).split()), key=int)
        write(path, header + "DELETE FROM `%s` WHERE `%s` IN (%s);\n" % (table, key, ", ".join(keys))
              + "\n".join(rows) + "\n")
        print("%-26s %5d rows" % (table, len(rows)))


def dbc_columns(cols_file):
    """{table: (AC names, WHE names)} from `DBC <t> a,b,...` / `AC  <t> A,B,...` lines (fetched by --columns)."""
    got = {}
    for line in open(cols_file, encoding="utf8"):
        kind, table, names = line.split(None, 2)
        got.setdefault(table, {})[kind] = names.strip().split(",")
    return {t: (v["AC"], v["DBC"]) for t, v in got.items()}


def retail_paths(listfiles, fdids):
    """{fdid: client path} from listfiles ("fdid;path"), a later one's name winning (retail_fetch.py's, which has
    wago's current names, after the community listfile)."""
    want = {"%d;" % f for f in fdids}
    found = {}
    for listfile in listfiles:
        for line in open(listfile, encoding="utf8", errors="replace"):
            if line[:line.find(";") + 1] in want:
                fdid, path = line.strip().split(";", 1)
                found[int(fdid)] = path.replace("/", "\\")
    missing = set(fdids) - set(found)
    assert not missing, "not in %s: %s" % (listfiles, sorted(missing))
    return found


# The two destroyers (9610076/9610077) draw these map objects over their invisible hull: the client's ship code
# (wowdecomp-256-bit Housing.cpp's shipyard part) names them by path.
DESTROYERS = [1699814, 1699695]


def hull_models(out, listfiles):
    """His hulls name retail\\<fdid>.m2, which his client reads from a Retail install; ours gets 3.3.5 copies under
    the files' own paths (tools/models/cata_world_assets.py --assets ships_assets.txt): CreatureModelData names those."""
    fdids = sorted({int(f) for f in mysql("SELECT ModelName FROM creaturemodeldata_dbc").split()
                    for f in re.findall(r"^retail\\\\(\d+)\.m2$", f)})
    paths = retail_paths(listfiles, fdids + DESTROYERS)
    for fdid in DESTROYERS:
        fdids.append(fdid)
    for fdid, path in paths.items():
        mysql("UPDATE creaturemodeldata_dbc SET ModelName = '%s' WHERE ModelName = 'retail\\\\%d.m2';"
              % (path.replace("\\", "\\\\"), fdid))
    write(os.path.join(out, "ships_assets.txt"), "".join(paths[f] + "\n" for f in fdids))
    print("hull models               %5d (ships_assets.txt)" % len(paths))


def dbc(out, header, columns):
    for table in DBC:
        rows = dump(table + "_dbc")
        path = os.path.join(out, "dbc", "[%s]_%s.sql" % (TAG, table))
        if not rows:
            if os.path.exists(path):
                os.remove(path)
            continue
        ac, whe = columns[table]
        assert len(ac) == len(whe), table
        rename = dict(zip(ac, whe))
        text = [header]
        for row in rows:
            m = re.match(r"INSERT INTO `(\w+)` \(([^)]*)\) VALUES \((.*)\);$", row)
            names = [c.strip("` ") for c in m.group(2).split(",")]
            assert names == ac, (table, names[:5])
            ident = re.match(r"\s*(-?\d+)", m.group(3)).group(1)
            text.append("DELETE FROM `%s` WHERE `id` = %s;\nINSERT INTO `%s` (%s) VALUES (%s);\n" % (
                table, ident, table, ", ".join("`%s`" % rename[n] for n in names), m.group(3)))
        write(path, "\n".join(text))
        print("%-26s %5d rows (dbc)" % (table, len(rows)))


# The fleets and wreck sites (his make_ocean_fleets.py): salvage, pirates and navy patrols on open-ocean tiles.
NODE, PIRATE, ALLIANCE, HORDE = 9610041, 9610050, 9610058, 9610059
FLEET_GUIDS = (9900000, 9949999)
TILE = 1600.0 / 3.0


def ocean_tiles(atlas_path, land_path):
    """{(sea map, x, y)}: open-sea tiles of our sea maps, in the frame that owns them, for his "flat ocean template"
    test: seamless_seas.py's 'ocean' (a copy of a continent's deepest open-sea tile) and 'sea' (a continent's own tile
    without land, all the Eastern Kingdoms' and Kalimdor's seas have)."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
    import seamless_seas as ss
    atlas, tiles = ss.load(atlas_path, land_path)
    owner, box, land, open_frames = ss.ownership(atlas, tiles)
    frames = ss.frames_for(atlas, open_frames)
    ss.plan_frames(atlas, tiles, owner, land, frames, box)
    return {(f.map_id, x, y) for f in frames for (x, y), kind in f.plan.items() if kind in ("ocean", "sea")}


def spawns(tiles):
    """His make_ocean_fleets.spawns, unchanged: per-tile rolls, so one island moved keeps the other routes."""
    for frame, x, y in sorted(tiles):
        rng = random.Random((frame << 12) | (y << 6) | x)
        north, west = (31.5 - y) * TILE, (31.5 - x) * TILE
        if rng.randrange(3) == 0:
            kind = rng.choices(range(3), [55, 35, 10])[0]
            yield (NODE + kind, frame, north + rng.uniform(-165, 165), west + rng.uniform(-165, 165),
                   rng.random() * math.tau, (480, 720, 1200)[kind])
            continue
        if rng.randrange(8):
            continue
        # lane endpoints and both escorts' beams stay inside open water
        axes = [axis for axis in (0, 1) if all(
            (frame, x + axis * step, y + (1 - axis) * step) in tiles for step in (-1, 1))]
        if not axes:
            continue
        axis = rng.choice(axes)
        heading = axis * math.pi / 2 + rng.randrange(2) * math.pi
        side = rng.choices([PIRATE, ALLIANCE, HORDE], [50, 25, 25])[0]
        if side == PIRATE:
            side += rng.choices(range(8), [22, 4, 22, 18, 14, 10, 7, 3])[0]
        offsets = (-53, 53) if side >= ALLIANCE and rng.randrange(3) == 0 else (0,)
        for offset in offsets:
            yield side, frame, north + offset * axis, west + offset * (1 - axis), heading, 900


def fleet(out, header, atlas_path, land_path):
    rows = list(spawns(ocean_tiles(atlas_path, land_path)))
    assert rows and len(rows) <= FLEET_GUIDS[1] - FLEET_GUIDS[0] + 1, len(rows)
    ids = ", ".join(str(i) for i in [NODE, NODE + 1, NODE + 2] + list(range(PIRATE, PIRATE + 8)) + [ALLIANCE, HORDE])
    text = [header, "-- %d salvage sites, pirates and navy patrols on the open ocean of the sea maps\n" % len(rows),
            "DELETE FROM `creature` WHERE `guid` BETWEEN %d AND %d AND `id` IN (%s);\n" % (*FLEET_GUIDS, ids)]
    for n in range(0, len(rows), 1000):
        text.append("INSERT INTO `creature` (`guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, "
                    "`orientation`, `spawntimesecs`, `curhealth`) VALUES\n" + ",\n".join(
                        "(%d,%d,%d,%.2f,%.2f,0,%.5f,%d,1)" % (guid, *row)
                        for guid, row in enumerate(rows[n:n + 1000], FLEET_GUIDS[0] + n)) + ";\n")
    write(os.path.join(out, "sql/db-world/base", "zz_[AUTO,%s]_30_fleet.sql" % TAG), "".join(text))
    print("fleet                     %6d spawns" % len(rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kalibros")
    ap.add_argument("whe")
    ap.add_argument("--ddl", default=r"D:\wow-scratch\sail\war_ddl.sql",
                    help="CREATE TABLEs of the world tables involved, from a deployed realm (mysqldump --no-data)")
    ap.add_argument("--seed", default=r"D:\wow-scratch\sail\war_seed.sql",
                    help="INSERTs of the stock rows in SEED, from a deployed realm (mysqldump --where)")
    ap.add_argument("--columns", default=r"D:\wow-scratch\sail\cols.txt",
                    help="DBC column lists: lines 'DBC <table> cols' (dbc database) and 'AC <table> cols' (*_dbc)")
    ap.add_argument("--fleet", nargs=2, metavar=("ATLAS", "LANDTILES"),
                    default=[r"D:\wow-scratch\seamless\atlas.json", r"D:\wow-scratch\seamless\landtiles.json"],
                    help="seamless_seas.py's atlas and land tiles (F-164), for the fleet spawns")
    ap.add_argument("--listfile", nargs="+", default=[r"D:\wow-scratch\listfile\community-listfile.csv",
                                                      r"D:\wow-scratch\sail\retail-src\listfile.csv"],
                    help="listfiles (fdid;path) for the hulls' model paths, a later one's name winning: the community "
                         "listfile, then retail_fetch.py's for the hulls only Retail has")
    a = ap.parse_args()
    scratch(a.ddl, a.seed, a.kalibros)
    out = os.path.join(a.whe, "modpaks", MODPAK)
    rev = subprocess.run(["git", "-C", a.kalibros, "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    header = ("-- Generated by tools/races/seamless_ships_port.py from Kalibros's EsteriaWow %s (mod-seamless-ocean "
              "ships): change the script, not this file.\n\n" % rev)
    print("aside on his maps:", mysql("SELECT COUNT(*) FROM creature WHERE map >= 1461").strip(), "creature spawns,",
          mysql("SELECT COUNT(*) FROM game_tele WHERE map >= 1461").strip(), "teleports")
    mysql("DELETE FROM creature WHERE map >= 1461; DELETE FROM game_tele WHERE map >= 1461;")
    world(out, header)
    hull_models(out, a.listfile)
    dbc(out, header, dbc_columns(a.columns))
    fleet(out, header, *a.fleet)


if __name__ == "__main__":
    main()
