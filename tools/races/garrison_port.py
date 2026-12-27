"""Kalibros's Draenor garrison (mod-esteria-garrison: Lunarfall 1158/1331/1159, Frostwall 1152/1330/1153, buildings,
followers, missions, shipments) as WHE modpak F-182: world SQL and DBC rows from the module's SQL.

His three world files (garrison_world, garrison_dbc_world, garrison_worldmap_world; not garrison_draenor_frame: WHE
keeps Retail's frame) run in a scratch database (the local WSL Docker MySQL, `garrison_scratch`) whose AC tables are a
deployed realm's (--ddl: mysqldump --no-data of War's world tables). His DBC rows are then checked against every WHE
modpak's dbc/ SQL:
  - an id F-145 Draenor also defines: his row is dropped and F-145's used (F-182 needs F-145: Draenor is the garrison's
    outside, map 1116), so the garrison's NPCs and props look as they do on Draenor
  - an id any other modpak defines (retail ids those ports share, and custom ids such as F-161's): his row moves to a
    free F-182 block and every reference follows (gameobject_template, creature_template_model, creature_model_info,
    creaturedisplayinfo.ModelID)
  - his maps' directories: Retail's (F-010 Open Azeroth names them so too; the tiles are WHE-common's patch-Garrison.MPQ)
His spawn guids (5100000+), waypoints (51000000+) and custom entries (9601100+) are free in WHE and stay.
Rows are written as:
  - his own tables (db2_*, garrison_*): sql/db-world/base/zz_[AUTO,F-182]_<nn>_<table>.sql, CREATE TABLE IF NOT
    EXISTS, emptied, then the rows
  - AC world tables: zz_[AUTO,F-182]_<nn>_<table>.sql, DELETE by key, then the rows
  - DBC: dbc/[F-182]_<dbc>.sql in WHE's dbc tables (DBCTool's column names, same field order)
  (his characters schema is the module's own: data/sql/db-characters, applied by the worldserver)

  python -I garrison_port.py MODULE_DIR WHE_ROOT
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from housing_port import dbc_columns, write   # noqa: E402
from turtle_world_port import modpak_ids      # noqa: E402

TAG = "F-182"
MODPAK = "F-182_garrison"
NEEDS = "F-145_draenor"
CONTAINER = "wow-server-ac-database-1"
SCRATCH = "garrison_scratch"
FILES = ["sql/world/garrison_world.sql", "sql/world/garrison_dbc_world.sql", "sql/world/garrison_worldmap_world.sql"]
DIRS = {1152: "FWHordeGarrisonLevel1", 1153: "FWHordeGarrisonLevel2", 1158: "SMVAllianceGarrisonLevel1",
        1159: "SMVAllianceGarrisonLevel2", 1330: "FWHordeGarrisonLeve2new", 1331: "SMVAllianceGarrisonLevel2new"}
WORLD = {  # table: key column (DELETE ... WHERE key IN rows)
    "creature_template": "entry", "creature_template_addon": "entry", "creature_template_model": "CreatureID",
    "creature_template_movement": "CreatureId", "creature_model_info": "DisplayID",
    "creature_equip_template": "CreatureID", "creature_default_trainer": "CreatureId", "creature_text": "CreatureID",
    "gameobject_template": "entry", "gameobject_template_addon": "entry", "gossip_menu": "MenuID",
    "gossip_menu_option": "MenuID", "npc_text": "ID", "npc_vendor": "entry", "smart_scripts": "entryorguid",
    "waypoint_data": "id", "instance_template": "map", "creature": "guid", "creature_addon": "guid",
    "gameobject": "guid"}
DBC = ["map", "mapdifficulty", "areatable", "worldmaparea", "gameobjectdisplayinfo", "creaturedisplayinfo",
       "creaturemodeldata"]
# where a moved id goes: the first free run at or above this (WHE's ids checked, not assumed)
TEMP = 10000000   # above every id involved (his largest display is 860053)
BLOCK = {"gameobjectdisplayinfo": 140000, "creaturedisplayinfo": 140000, "creaturemodeldata": 14000}
# id column -> the columns that point at it
REFS = {
    "gameobjectdisplayinfo": [("gameobject_template", "displayId")],   # db2_game_objects.display_id: Retail's, unused
    "creaturedisplayinfo": [("creature_template_model", "CreatureDisplayID"), ("creature_model_info", "DisplayID")],
    "creaturemodeldata": [("creaturedisplayinfo_dbc", "ModelID")],
}


def mysql(sql, db=SCRATCH):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", "-i", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -N -B %s' % db],
                       input=sql.encode("utf8"), capture_output=True)
    if r.returncode:
        sys.exit("mysql failed: %s" % r.stderr.decode("utf8", "replace")[:2000])
    return r.stdout.decode("utf8")


def dump(table):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --default-character-set=utf8mb4 '
                        '--no-create-info --complete-insert --skip-extended-insert --skip-comments --compact '
                        '--order-by-primary %s %s' % (SCRATCH, table)], capture_output=True)
    if r.returncode:
        sys.exit("mysqldump %s failed: %s" % (table, r.stderr.decode()[:500]))
    return [l for l in r.stdout.decode("utf8").splitlines() if l.startswith("INSERT INTO")]


def ids(sql):
    return [int(v) for v in mysql(sql).split()]


def scratch(ddl_file, module):
    mysql("DROP DATABASE IF EXISTS %s; CREATE DATABASE %s;" % (SCRATCH, SCRATCH), db="")
    mysql("\n".join(l for l in open(ddl_file, encoding="utf8").read().splitlines() if not l.startswith("mysqldump:")))
    for f in FILES:
        mysql(open(os.path.join(module, f), encoding="utf8").read())
        print("ran", f)


def whe_dbc_ids(whe, cache):
    """{dbc: {modpak: set(id)}} of every modpak's dbc/ SQL but ours, file by file (some are large)."""
    if cache and os.path.exists(cache):
        return {t: {m: set(v) for m, v in d.items()} for t, d in json.load(open(cache)).items()}
    files = subprocess.run(["git", "-C", whe, "ls-files", "modpaks/*/dbc/*.sql"], capture_output=True,
                           text=True).stdout.split("\n")
    want = re.compile(r"_(%s)\.sql$" % "|".join(DBC), re.I)
    got = {t: {} for t in DBC}
    for rel in files:
        mod = rel.split("/")[1] if rel.count("/") > 2 else ""
        if not want.search(rel) or mod == MODPAK:
            continue
        d = tempfile.mkdtemp()
        try:
            shutil.copyfile(os.path.join(whe, rel), os.path.join(d, "x.sql"))
            for t, s in modpak_ids(d, None, set(DBC)).items():
                got[t].setdefault(mod, set()).update(s)
        finally:
            shutil.rmtree(d)
    if cache:
        json.dump({t: {m: sorted(v) for m, v in d.items()} for t, d in got.items()}, open(cache, "w"))
    return got


def resolve(whe_ids):
    for table in DBC:
        his = set(ids("SELECT ID FROM %s_dbc" % table))
        mods = whe_ids.get(table, {})
        drop = his & mods.get(NEEDS, set())
        others = set().union(*[s for m, s in mods.items() if m != NEEDS]) if mods else set()
        move = (his & others) - drop
        if table in ("map", "mapdifficulty", "worldmaparea"):
            # his maps are the very maps F-010 names (same ids, same directories): his rows win, nothing moves
            print("%-22s his %4d, also elsewhere %d (kept)" % (table, len(his), len(his & others)))
            continue
        if drop:
            mysql("DELETE FROM %s_dbc WHERE ID IN (%s);" % (table, ",".join(map(str, sorted(drop)))))
        if move:
            assert table in BLOCK, (table, sorted(move)[:10])
            taken = his | others | mods.get(NEEDS, set())
            new, at = {}, BLOCK[table]
            for old in sorted(move):
                while at in taken:
                    at += 1
                new[old] = at
                taken.add(at)
            # two passes through TEMP + id (some columns are unsigned), so a new id that is another row's old one
            # can't collide midway
            for old, n in new.items():
                stmts = ["UPDATE %s_dbc SET ID = %d WHERE ID = %d;" % (table, TEMP + n, old)]
                for t, col in REFS[table]:
                    stmts.append("UPDATE `%s` SET `%s` = %d WHERE `%s` = %d;" % (t, col, TEMP + n, col, old))
                mysql("\n".join(stmts))
            stmts = ["UPDATE %s_dbc SET ID = ID - %d WHERE ID >= %d;" % (table, TEMP, TEMP)]
            stmts += ["UPDATE `%s` SET `%s` = `%s` - %d WHERE `%s` >= %d;" % (t, c, c, TEMP, c, TEMP)
                      for t, c in REFS[table]]
            mysql("\n".join(stmts))
            print("%-22s his %4d, F-145's %3d (dropped), elsewhere %3d -> %d-%d"
                  % (table, len(his), len(drop), len(move), min(new.values()), max(new.values())))
        else:
            print("%-22s his %4d, F-145's %3d (dropped)" % (table, len(his), len(drop)))
    for mapid, d in DIRS.items():
        mysql("UPDATE map_dbc SET Directory = '%s' WHERE ID = %d;" % (d, mapid))
    assert sorted(ids("SELECT ID FROM map_dbc")) == sorted(DIRS)
    # every display his rows name must exist: his, or F-145's
    for table, refs in REFS.items():
        if table == "creaturemodeldata":
            continue
        for t, col in refs:
            left = ids("SELECT DISTINCT `%s` FROM `%s` WHERE `%s` <> 0 AND `%s` NOT IN (SELECT ID FROM %s_dbc)"
                       % (col, t, col, col, table))
            missing = set(left) - whe_ids.get(table, {}).get(NEEDS, set())
            assert not missing, (t, col, sorted(missing)[:10])


def world(out, header):
    base = os.path.join(out, "sql", "db-world", "base")
    if os.path.isdir(base):
        for old in os.listdir(base):
            if old.startswith("zz_[AUTO,%s]_" % TAG):
                os.remove(os.path.join(base, old))   # numbered by order: a table added or dropped renumbers the rest
    n = 10
    own = sorted(t for t in mysql("SHOW TABLES").split() if t.startswith(("db2_", "garrison_")))
    for table in own:   # his own tables first: created here, since the realm builds apply no module world SQL
        create = mysql("SHOW CREATE TABLE `%s`" % table).split("\t", 1)[1].replace("\\n", "\n").strip()
        create = create.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1)
        rows = dump(table)
        write(os.path.join(base, "zz_[AUTO,%s]_%02d_%s.sql" % (TAG, n, table)),
              header + create + ";\n\nDELETE FROM `%s`;\n" % table + "\n".join(rows) + "\n")
        print("%-38s %5d rows" % (table, len(rows)))
        n += 1
    for table, key in WORLD.items():
        rows = dump(table)
        if not rows:
            continue
        keys = sorted(set(mysql("SELECT DISTINCT `%s` FROM `%s`" % (key, table)).split()), key=int)
        write(os.path.join(base, "zz_[AUTO,%s]_%02d_%s.sql" % (TAG, n, table)),
              header + "DELETE FROM `%s` WHERE `%s` IN (%s);\n" % (table, key, ", ".join(keys))
              + "\n".join(rows) + "\n")
        print("%-38s %5d rows" % (table, len(rows)))
        n += 1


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
        print("%-38s %5d rows (dbc)" % (table, len(rows)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("module", help="mod-esteria-garrison checkout (D:/GitHub/Modules/mod-esteria-garrison)")
    ap.add_argument("whe")
    ap.add_argument("--ddl", default=r"D:\wow-scratch\garrison\ddl.sql",
                    help="CREATE TABLEs of the AC tables involved, from a deployed realm (mysqldump --no-data)")
    ap.add_argument("--columns", default=r"D:\wow-scratch\garrison\cols.out",
                    help="DBC column lists: lines 'DBC <table> cols' (dbc database) and 'AC <table> cols' (*_dbc)")
    ap.add_argument("--whe-ids", default=r"D:\wow-scratch\garrison\whe_dbc_ids.json",
                    help="cache of WHE's DBC ids (delete it after WHE's dbc/ SQL changes)")
    a = ap.parse_args()
    whe_ids = whe_dbc_ids(a.whe, a.whe_ids)
    scratch(a.ddl, a.module)
    resolve(whe_ids)
    out = os.path.join(a.whe, "modpaks", MODPAK)
    rev = subprocess.run(["git", "-C", a.module, "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    header = ("-- Generated by tools/races/garrison_port.py from mod-esteria-garrison %s (Kalibros's garrison): "
              "change the script, not this file.\n\n" % rev)
    world(out, header)
    dbc(out, header, dbc_columns(a.columns))


if __name__ == "__main__":
    main()
