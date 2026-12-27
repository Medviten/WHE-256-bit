"""Kalibros's player housing (mod-esteria-housing: houses, decor, neighborhoods, shops, adventure, collections,
household) as WHE modpak F-181: world SQL, character SQL and DBC rows from the module's SQL.

His files are run, in his stage order (tools/stage.py), in a scratch database (the local WSL Docker MySQL,
`housing_scratch`) whose AC tables are a deployed realm's (--ddl: mysqldump --no-data of War's world tables), seeded
with the stock rows his SQL copies from (--seed). Then the ids that clash with WHE move:
  - his decor GameObjectDisplayInfo 60000-65999 -> 134000-139999 (F-161 Turtle World has 51808-63187)
  - his static spawn guids 9500000+ -> GO_GUID / CREATURE_GUID (F-161 again; AC stops the world past 0xFFFFFF)
  - his maps' directories ('2735', ...) -> ours (the tiles in WHE-common's patch-Housing.MPQ)
and the rows are written out:
  - world tables: sql/db-world/base/zz_[AUTO,F-181]_<nn>_<table>.sql, DELETE by key, then the rows
  - his housing_* world tables: CREATE TABLE IF NOT EXISTS, emptied, then the rows
  - AC *_dbc override tables: dbc/[F-181]_<dbc>.sql in WHE's dbc tables (DBCTool's column names, same field order)
  (his characters schema is the module's own: data/sql/db-characters, applied by the worldserver)
  - his loading screens 900-902 (retail's images): dbc/[F-181]_loadingscreens.sql, BLPs into patch-Housing.MPQ
Left out: his AreaTable rows (retail_zones_port.py writes retail's for the three maps), map 35 (his early phases'
stand-in, only deleted), and housing_glb_houses_world.sql (not in his stage order; its World\\Esteria\\Houses models
are built by his ArcadeProp tool, not shipped).

  python -I housing_port.py MODULE_DIR WHE_ROOT WHE_COMMON
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

TAG = "F-181"
MODPAK = "F-181_housing"
CONTAINER = "wow-server-ac-database-1"
SCRATCH = "housing_scratch"
FILES = ["sql/world/housing_world.sql", "sql/world/housing_commerce_world.sql", "sql/world/housing_adventure_world.sql",
         "sql/world/housing_collections_world.sql", "sql/world/housing_household_world.sql"]
DISPLAY_SHIFT, DISPLAY_RANGE = 74000, (60000, 65999)   # -> 134000-139999, free in WHE (F-160 has 159000-160010)
GO_GUID, CREATURE_GUID, HIS_GUID = 15300001, 15300001, 9500000   # F-181's block (free in WHE, under 0xFFFFFF)
DIRS = {2735: "FoundersPoint", 2736: "RazorwindShores", 2783: "HomeInterior"}
WORLD = {  # table: key column (DELETE ... WHERE key IN rows)
    "gameobject_template": "entry", "creature_template": "entry", "creature_template_model": "CreatureID",
    "creature_model_info": "DisplayID", "item_template": "entry", "spell_script_names": "spell_id",
    "instance_template": "map", "gameobject": "guid", "creature": "guid"}
DBC = ["gameobjectdisplayinfo", "map", "mapdifficulty", "creaturemodeldata", "creaturedisplayinfo", "spell"]
SEED = {"creature_template_model": ("CreatureID", (6740,)), "item_template": ("entry", (6948,))}


def mysql(sql, db=SCRATCH):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", "-i", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -N -B %s' % db],
                       input=sql.encode("utf8"), capture_output=True)
    if r.returncode:
        sys.exit("mysql failed: %s" % r.stderr.decode("utf8", "replace")[:2000])
    return r.stdout.decode("utf8")


def dump(table, extra=""):
    r = subprocess.run(["wsl.exe", "-e", "docker", "exec", CONTAINER, "sh", "-c",
                        'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --default-character-set=utf8mb4 '
                        '--no-create-info --complete-insert --skip-extended-insert --skip-comments --compact '
                        '--order-by-primary %s %s %s' % (extra, SCRATCH, table)], capture_output=True)
    if r.returncode:
        sys.exit("mysqldump %s failed: %s" % (table, r.stderr.decode()[:500]))
    return [l for l in r.stdout.decode("utf8").splitlines() if l.startswith("INSERT INTO")]


def scratch(ddl_file, seed_file, module):
    mysql("DROP DATABASE IF EXISTS %s; CREATE DATABASE %s;" % (SCRATCH, SCRATCH), db="")
    mysql(open(ddl_file, encoding="utf8").read())
    mysql(open(seed_file, encoding="utf8").read())
    for f in FILES:
        mysql(open(os.path.join(module, f), encoding="utf8").read())
        print("ran", f)
    for table, (key, ids) in SEED.items():
        mysql("DELETE FROM `%s` WHERE `%s` IN (%s);" % (table, key, ", ".join(map(str, ids))))


def renumber():
    lo, hi = DISPLAY_RANGE
    taken = mysql("SELECT COUNT(*) FROM gameobjectdisplayinfo_dbc WHERE ID BETWEEN %d AND %d"
                  % (lo + DISPLAY_SHIFT, hi + DISPLAY_SHIFT)).strip()
    assert taken == "0", taken
    mysql("UPDATE gameobjectdisplayinfo_dbc SET ID = ID + {s} WHERE ID BETWEEN {lo} AND {hi};"
          "UPDATE gameobject_template SET displayId = displayId + {s} WHERE displayId BETWEEN {lo} AND {hi};"
          "UPDATE housing_decor_catalog SET display_id = display_id + {s} WHERE display_id BETWEEN {lo} AND {hi};"
          .format(s=DISPLAY_SHIFT, lo=lo, hi=hi))
    # every guid his files place, in order, from F-181's block
    for table, base in (("gameobject", GO_GUID), ("creature", CREATURE_GUID)):
        guids = [int(g) for g in mysql("SELECT guid FROM %s ORDER BY guid" % table).split()]
        assert all(g >= HIS_GUID for g in guids), table
        mysql("UPDATE %s SET guid = guid + %d ORDER BY guid DESC;" % (table, base - HIS_GUID))
        print("%-26s %5d spawns -> guids %d+" % (table, len(guids), base))
    for mapid, d in DIRS.items():
        mysql("UPDATE map_dbc SET Directory = '%s' WHERE ID = %d;" % (d, mapid))
    left = mysql("SELECT ID FROM map_dbc").split()
    assert sorted(map(int, left)) == sorted(DIRS), left


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf8", newline="\n").write(text)


def world(out, header):
    base = os.path.join(out, "sql", "db-world", "base")
    if os.path.isdir(base):
        for old in os.listdir(base):
            if old.startswith("zz_[AUTO,%s]_" % TAG):
                os.remove(os.path.join(base, old))   # numbered by order: a table added or dropped renumbers the rest
    n = 10
    tables = sorted(t for t in mysql("SHOW TABLES LIKE 'housing\\_%'").split())
    for table in tables:   # his own tables first: created here, since AC applies no module SQL of his
        create = mysql("SHOW CREATE TABLE `%s`" % table).split("\t", 1)[1].replace("\\n", "\n").strip()
        create = create.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1)
        rows = dump(table)
        write(os.path.join(base, "zz_[AUTO,%s]_%02d_%s.sql" % (TAG, n, table)),
              header + create + ";\n\nDELETE FROM `%s`;\n" % table + "\n".join(rows) + "\n")
        print("%-30s %5d rows" % (table, len(rows)))
        n += 1
    for table, key in WORLD.items():
        rows = dump(table)
        if not rows:
            continue
        keys = sorted(set(mysql("SELECT DISTINCT `%s` FROM `%s`" % (key, table)).split()), key=int)
        write(os.path.join(base, "zz_[AUTO,%s]_%02d_%s.sql" % (TAG, n, table)),
              header + "DELETE FROM `%s` WHERE `%s` IN (%s);\n" % (table, key, ", ".join(keys))
              + "\n".join(rows) + "\n")
        print("%-30s %5d rows" % (table, len(rows)))
        n += 1


def dbc_columns(cols_file):
    """{table: (AC names, WHE names)} from `DBC <t> a,b,...` / `AC  <t> A,B,...` lines."""
    got = {}
    for line in open(cols_file, encoding="utf8"):
        kind, table, names = line.split(None, 2)
        got.setdefault(table, {})[kind] = names.strip().split(",")
    return {t: (v["AC"], v["DBC"]) for t, v in got.items()}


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
        print("%-30s %5d rows (dbc)" % (table, len(rows)))




LOADING = {900: "FoundersPoint", 901: "HomeInterior", 902: "RazorwindShores"}   # his Map rows' LoadingScreenID


def loading_screens(out, module, common, header):
    """His LoadingScreens rows (retail's images, his make_loadscreen.py) and their BLPs, normal and Wide."""
    dst = os.path.join(common, "patch-Housing.MPQ", "Interface", "Glues", "LoadingScreens")
    os.makedirs(dst, exist_ok=True)
    text = [header]
    for ident, name in LOADING.items():
        for suffix in ("", "Wide"):
            blp = "LoadScreen%s%s.blp" % (name, suffix)
            shutil.copyfile(os.path.join(module, "data", "loadscreens", blp), os.path.join(dst, blp))
        text.append("DELETE FROM `loadingscreens` WHERE `id` = %d;\nINSERT INTO `loadingscreens` (`id`, `name`, "
                    "`file_name`, `has_wide_screen`) VALUES (%d, '%s', 'Interface\\\\Glues\\\\LoadingScreens\\\\"
                    "LoadScreen%s.blp', 1);\n" % (ident, ident, name, name))
    write(os.path.join(out, "dbc", "[%s]_loadingscreens.sql" % TAG), "\n".join(text))
    print("%-30s %5d rows (dbc), images in %s" % ("loadingscreens", len(LOADING), dst))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("module", help="mod-esteria-housing checkout (D:/GitHub/Modules/mod-esteria-housing)")
    ap.add_argument("whe")
    ap.add_argument("common", help="WHE-common checkout (patch-Housing.MPQ)")
    ap.add_argument("--ddl", default=r"D:\wow-scratch\housing\ddl.sql",
                    help="CREATE TABLEs of the AC tables involved, from a deployed realm (mysqldump --no-data)")
    ap.add_argument("--seed", default=r"D:\wow-scratch\housing\seed.out",
                    help="INSERTs of the stock rows in SEED, from a deployed realm (mysqldump --where)")
    ap.add_argument("--columns", default=r"D:\wow-scratch\housing\cols.out",
                    help="DBC column lists: lines 'DBC <table> cols' (dbc database) and 'AC <table> cols' (*_dbc)")
    a = ap.parse_args()
    scratch(a.ddl, a.seed, a.module)
    print("his areas, left out:", mysql("SELECT GROUP_CONCAT(ID) FROM areatable_dbc").strip())
    mysql("DELETE FROM areatable_dbc;")
    renumber()
    out = os.path.join(a.whe, "modpaks", MODPAK)
    rev = subprocess.run(["git", "-C", a.module, "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip()
    header = ("-- Generated by tools/races/housing_port.py from mod-esteria-housing %s (Kalibros's housing): "
              "change the script, not this file.\n\n" % rev)
    world(out, header)
    dbc(out, header, dbc_columns(a.columns))
    loading_screens(out, a.module, a.common, header)


if __name__ == "__main__":
    main()
