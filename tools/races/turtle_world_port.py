#!/usr/bin/env python3
"""F-161 Turtle World: mod-turtle-content's NPCs, objects, quests, items and client tables for WHE, in their own phase.

  python -I -X utf8 turtle_world_port.py TURTLE_MODULE [--modpak modpaks/F-161_turtle-world] [--remap OUT.json]

TURTLE_MODULE is mod-turtle-content (the 2026-12-25 release: data/sql/db-world, client/Extracted MPQ files, unpacked
  from its patch-r, -y and -z with tools/models/mpq_unpack.py): Turtle
WoW's content converted for AzerothCore 3.3.5a by its own turtle2ac tool, as zone files that overwrite the Eastern
Kingdoms' and Kalimdor's terrain for everyone. Here the terrain is a terrain swap (F-152) behind an aura, like F-153:

- Every Turtle spawn on maps 0 and 1 goes into phase 0x20000000 (PHASE), which spell 14999017's aura adds to the
  player's phase 1: only players with the aura see them. Spawns on Turtle's own maps (802, 808, 815, 816, 818, 820,
  822, 35) and in stock dungeons stay in phase 1. Turtle quests get a CONDITION_PHASEMASK availability condition, so
  stock NPCs Turtle made quest givers only offer them in the phase
- Ids another modpak (or this one's DBCs) already uses are moved into F-161 blocks: creature entries 474 (MoP ids of
  F-133/F-134), items, creature loot ids, quest ids (retail's: the retail map ports keep theirs), area ids (Cataclysm ids of F-010/F-153, and every retail id: the retail map ports keep theirs), taxi nodes; WMOAreaTable rows,
  taxi paths and path nodes are all renumbered. Everything else keeps Turtle's id. Every area gets a new exploration
  bit (16100 and up: everything below 4096 is taken, so exploring them needs F-135's extended field)
- Turtle's *_dbc override tables become dbc/ SQL (WHE never uses AzerothCore's *_dbc tables); the client tables only
  patch-y has (Light, LoadingScreens, ...) come from its DBCs, rows stock 3.3.5a lacks
- Left out: Deadmines, Wailing Caverns and Zul'Farrak (map 36, 43, 209): Turtle changed their stock WMOs and tiles,
  which this modpak doesn't override for everyone; Turtle's height fixes and deletions of stock spawns (they'd apply
  without the aura too)

--remap writes the id moves the client tool (tools/models/turtle_client.py) needs: area ids for the tiles' MCNKs.
"""
import argparse, collections, csv, glob, json, os, re, shutil, sqlite3, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tc_sql_load as L  # noqa: E402
from mop_map_port import taken_ids  # noqa: E402

TAG = "F-161"
PHASE = 0x20000000
SPELL = 14999017
SWAP_MAPS = {0: (3161, "AzerothTurtle", "Eastern Kingdoms (Turtle)"), 1: (3162, "KalimdorTurtle", "Kalimdor (Turtle)")}
# Zones (Turtle's area ids) whose islands tools/models/turtle_islands.py takes out of the phase: Balor, Gillijim, Lapidis,
# Tel'Abim, Blackstone Island, Icepoint Rock. Their world maps show for everyone
ISLAND_ZONES = {5561, 408, 409, 5121, 5536, 5024}
SKIP_MAPS = {36, 43, 209}
CREATURE_BASE, LOOT_BASE, ITEM_BASE, QUEST_BASE = 1610000, 1615000, 1610000, 1610000
AREA_BASE, AREA_BIT_BASE = 30000, 16100   # areas above retail's ids (17798 in 12.1.5), below 32768 (quest_template.QuestSortID is a smallint)
RETAIL_AREAS = "D:/wow-scratch/er/db2/AreaTable.csv"   # retail 12.1.5.70961's AreaTable (wago.tools)
WMOAREA_BASE, PATHNODE_BASE, PATH_BASE = 1610000, 1610000, 16100
WMA_BASE, OVERLAY_BASE = 16100, 161000   # + Turtle's WorldMapArea / WorldMapOverlay ids
REP_INDEX_BASE = 189                   # WHE's race factions take 105-188 (config.sql)
FLYABLE = 0x4400                       # F-006's flags on every outdoor area
STOCK_DBC = os.path.join(HERE, "..", "..", "..", "References", "original-client-dbc")
AC_WORLD = os.path.join(HERE, "..", "..", "..", "azerothcore-wotlk-256-bit", "data", "sql", "base", "db_world")
META = os.path.join(HERE, "..", "..", "..", "DBCTool-256-bit", "meta")
LOC = ["enus", "kokr", "frfr", "dede", "zhcn", "zhtw", "eses", "esmx", "ruru", "jajp", "ptpt", "itit",
       "unused_1", "unused_2", "unused_3", "unused_4", "flags"]
# Turtle (stock 3.3.5a) faction race masks -> WHE's config variables (word 1, word 2)
# (the 2026-12-25 release adds its Goblin, race 9, to the Horde's and its High Elf, race 22, to the Alliance's)
_A, _H, _BOTH = ("@AllianceMask", "@AllianceMask_2"), ("@HordeMask", "@HordeMask_2"), \
    ("@AllianceMask | @HordeMask", "@AllianceMask_2 | @HordeMask_2")
RACE_MASKS = {1101: _A, 2098253: _A, 690: _H, 946: _H, 1791: _BOTH, 2099199: _BOTH, 0: ("0", "0"), -1: ("-1", "0")}
SINGLE_RACE = {1: "Human", 2: "Orc", 3: "Dwarf", 4: "NightElf", 5: "Undead", 6: "Tauren", 7: "Gnome", 8: "Troll",
               9: "Goblin", 10: "BloodElf", 11: "Draenei", 22: "HighElf"}   # Turtle's race 22: WHE's High Elf (38)
# client tables patch-y carries without a *_dbc table: new rows (ids stock lacks) are ported from its DBCs
DBC_ONLY = {"AreaTrigger": "areatrigger", "LoadingScreens": "loadingscreens", "GroundEffectTexture": "groundeffecttexture",
            "Light": "light", "LightParams": "lightparams", "LightIntBand": "lightintband",
            "LightFloatBand": "lightfloatband"}


# ---- reading -------------------------------------------------------------------------------------------------------
def load_turtle(module):
    """The module's world SQL replayed into sqlite (tc_sql_load plus the temporary-table copies its fix files use)."""
    db, tables = sqlite3.connect(":memory:"), set()
    for path in sorted(glob.glob(os.path.join(module, "data", "sql", "db-world", "*.sql"))):
        for s in L.statements(open(path, encoding="utf8").read()):
            s = re.sub(r"^DROP TEMPORARY TABLE", "DROP TABLE", s, flags=re.I)
            s = re.sub(r"^CREATE TEMPORARY TABLE (`?\w+`?) SELECT", r"CREATE TABLE \1 AS SELECT", s, flags=re.I)
            s = re.sub(r"\s+FROM DUAL\b", "", s, flags=re.I)   # INSERT ... SELECT ... FROM DUAL WHERE NOT EXISTS
            j = re.match(r"UPDATE `(\w+)` (\w+) JOIN `(\w+)` (\w+) ON \4\.`(\w+)` = \2\.`\5` SET \2\.(.*?) WHERE \4\.(.*)$",
                         s, re.I | re.S)
            if j:   # UPDATE a x JOIN b y ON y.k = x.k SET x.c = v WHERE y.cond
                s = "UPDATE `%s` SET %s WHERE `%s` IN (SELECT `%s` FROM `%s` WHERE %s)" % (
                    j.group(1), j.group(6), j.group(5), j.group(5), j.group(3), j.group(7))
            m = re.match(r"(INSERT INTO|DELETE FROM|UPDATE|CREATE TABLE|DROP TABLE(?: IF EXISTS)?)\s+`?(\w+)`?", s, re.I)
            if not m:
                continue
            kind, table = m.group(1).upper(), m.group(2)
            if kind.startswith(("DROP", "CREATE")):
                try:
                    db.execute(s)
                except sqlite3.OperationalError as e:
                    # MySQL-only DDL (the 950-951 race files' playercreateinfo and charsections_dbc copies)
                    print("skipped (%s): %s" % (e, s[:100]), file=sys.stderr)
                continue
            if kind == "INSERT INTO" and table not in tables:
                cols = re.match(r"INSERT INTO\s+`?\w+`?\s*\(([^)]*)\)", s, re.I)
                if not cols:
                    continue
                db.execute("CREATE TABLE `%s` (%s)" % (table, cols.group(1)))
                tables.add(table)
            if table not in tables and not table.startswith("tmp"):
                continue   # stock rows (height fixes, deletions): left out, see the docstring
            dup = re.search(r"\s+ON DUPLICATE KEY UPDATE\s+(.*)$", s, re.I | re.S)
            try:
                if dup:
                    L.upsert(db, table, s[:dup.start()], dup.group(1))
                else:
                    db.execute(s)
            except sqlite3.OperationalError as e:
                # FROM DUAL inserts and multi-table UPDATEs (a handful in the 91x fix files)
                print("skipped (%s): %s" % (e, s[:100]), file=sys.stderr)
    db.row_factory = sqlite3.Row
    return db


def rows(db, table, where="1"):
    try:
        return [dict(r) for r in db.execute("SELECT * FROM `%s` WHERE %s" % (table, where))]
    except sqlite3.OperationalError:
        return []


def modpak_ids(root, own, tables):
    """{table: set(first column)} of every INSERT in the other modpaks' SQL (VALUES rows or SET id/entry)."""
    ids = collections.defaultdict(set)
    ins = re.compile(rb"INSERT\s+(?:IGNORE\s+)?INTO\s+`?(\w+)`?\s*(?:\([^)]*\))?\s*VALUES\s*", re.I)
    setid = re.compile(rb"INSERT\s+(?:IGNORE\s+)?INTO\s+`?(\w+)`?\s+SET\s+`?(?:id|entry)`?\s*=\s*(\d+)", re.I)
    for dp, _, fn in os.walk(root):
        if own and os.path.normpath(own) in os.path.normpath(dp):
            continue
        for f in fn:
            if not f.endswith(".sql"):
                continue
            data = open(os.path.join(dp, f), "rb").read()
            for m in setid.finditer(data):
                if m.group(1).decode().lower() in tables:
                    ids[m.group(1).decode().lower()].add(int(m.group(2)))
            for m in ins.finditer(data):
                t = m.group(1).decode().lower()
                if t not in tables:
                    continue
                i, depth, q, n = m.end(), 0, False, len(data)
                while i < n:
                    c = data[i]
                    if q:
                        if c == 0x5C:
                            i += 2
                            continue
                        q = c != 0x27
                    elif c == 0x27:
                        q = True
                    elif c == 0x28:
                        if depth == 0:
                            mm = re.match(rb"\s*(-?\d+)", data[i + 1:i + 30])
                            if mm:
                                ids[t].add(int(mm.group(1)))
                        depth += 1
                    elif c == 0x29:
                        depth -= 1
                    elif c == 0x3B and depth == 0:
                        break
                    i += 1
    return ids


class Dbc:
    def __init__(self, path):
        data = open(path, "rb").read()
        _, n, self.fields, size, _ = struct.unpack("<4s4I", data[:20])
        self.strings = data[20 + n * size:]
        self.records = [struct.unpack_from("<%di" % self.fields, data, 20 + i * size) for i in range(n)]
        self.rows = {r[0]: r for r in self.records}

    def s(self, off):
        return self.strings[off:self.strings.index(b"\0", off)].decode("utf8", "replace")


def meta(table):
    """[(column, type)] in DBC field order, arrays and Loc expanded as DBCTool names them."""
    out = []
    for f in json.load(open(os.path.join(META, table + ".meta.json"), encoding="utf8"))["fields"]:
        n = f.get("count", 1)
        names = [f["name"] + ("_%d" % (i + 1) if n > 1 else "") for i in range(n)]
        for c in names:
            if f["type"] == "Loc":
                out += [(c + "_" + l, "string" if l != "flags" else "uint32") for l in LOC]
            else:
                out.append((c, f["type"]))
    return out


# ---- SQL -----------------------------------------------------------------------------------------------------------
class Expr(str):
    """SQL written as it is (config variables, race mask expressions); every other string is quoted."""


def val(v):
    if v is None:   # columns Turtle's partial INSERTs left out: the column's default, as MySQL gave them there
        return "DEFAULT"
    if isinstance(v, Expr):
        return v
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "''").replace("\n", "\\n").replace("\r", "\\r") + "'"
    if isinstance(v, float):
        return repr(float("%.7g" % v)) if v == v else "0"
    return str(v)


# tables where Turtle also adds rows to stock creatures/objects: (key of Turtle's own rows, full key)
STOCK_KEYS = {"creature_text": (("CreatureID",), ("CreatureID", "GroupID", "ID")),
              "smart_scripts": (("source_type", "entryorguid"), ("source_type", "entryorguid", "id", "link")),
              "creature_loot_template": (("Entry",), ("Entry", "Item")),
              "gameobject_loot_template": (("Entry",), ("Entry", "Item")),
              "npc_vendor": (("entry",), ("entry", "item", "ExtendedCost")),
              # Turtle adds quest options to stock flight masters' menus (6944 Darkshire, 4302): keep their stock options
              "gossip_menu_option": (("MenuID",), ("MenuID", "OptionID"))}


def tuple_in(cols, keys):
    if len(cols) == 1:
        return "`%s` IN (%s)" % (cols[0], ", ".join(val(k[0]) for k in keys))
    return "(%s) IN (%s)" % (", ".join("`%s`" % c for c in cols),
                             ", ".join("(" + ", ".join(val(x) for x in k) + ")" for k in keys))


def sql_rows(table, data, key, comment, where=None):
    """DELETE by key, then INSERT in blocks of 500 rows with the rows' own column list."""
    if not data:
        return ""
    cols = list(data[0])
    out = ["-- %s" % comment]
    if where:
        out.append("DELETE FROM `%s` WHERE %s;" % (table, where))
    else:
        keys = sorted({r[key] for r in data})
        for i in range(0, len(keys), 1000):
            out.append("DELETE FROM `%s` WHERE `%s` IN (%s);" % (table, key, ", ".join(val(k) for k in keys[i:i + 1000])))
    for i in range(0, len(data), 500):
        out.append("INSERT INTO `%s` (%s) VALUES\n%s;" % (table, ", ".join("`%s`" % c for c in cols), ",\n".join(
            "(" + ", ".join(val(r[c]) for c in cols) + ")" for r in data[i:i + 500])))
    return "\n".join(out) + "\n"


# ---- the port ------------------------------------------------------------------------------------------------------
class Port:
    def __init__(self, module, modpak):
        self.module, self.modpak = module, modpak
        self.client = os.path.join(module, "client", "Extracted MPQ files")
        self.db = load_turtle(module)
        self.files = {}
        whe = modpak_ids(os.path.dirname(os.path.abspath(modpak)), modpak, {
            "creature_template", "item_template", "item", "creature_loot_template", "areatable", "taxinodes",
            "taxipath", "map", "spell", "quest_template"})
        # AzerothCore's own rows count as taken too: Turtle reuses a few stock entries (19, 67, 82, 108)
        ac = modpak_ids(AC_WORLD, None, {"creature_template", "item_template", "creature_loot_template", "quest_template"})
        for t in ac:
            whe[t] |= ac[t]
        stock_area = Dbc(os.path.join(STOCK_DBC, "AreaTable.dbc"))
        stock_nodes = Dbc(os.path.join(STOCK_DBC, "TaxiNodes.dbc"))
        self.stock_map = Dbc(os.path.join(STOCK_DBC, "Map.dbc"))

        def plan(ids, taken, base, name):
            moved, nxt = {}, base
            for i in sorted(ids):
                if i in taken:
                    while nxt in taken or nxt in ids:
                        nxt += 1
                    moved[i] = nxt
                    nxt += 1
            print("%s: %d of %d moved to %d and up" % (name, len(moved), len(ids), base))
            return moved

        q = lambda sql: {r[0] for r in self.db.execute(sql)}
        self.C = plan(q("SELECT entry FROM creature_template"), whe["creature_template"], CREATURE_BASE, "creatures")
        self.I = plan(q("SELECT entry FROM item_template"), whe["item_template"] | whe["item"], ITEM_BASE, "items")
        self.Lt = plan(q("SELECT lootid FROM creature_template WHERE lootid > 0"), whe["creature_loot_template"], LOOT_BASE,
                       "creature loot ids")
        # Turtle reuses retail quest ids (Broken Isles' 39991.., Nazjatar's 55032): those stay the retail port's
        self.Q = plan(q("SELECT ID FROM quest_template"), whe["quest_template"], QUEST_BASE, "quests")
        # retail's ids count as taken too: the retail map ports keep them (Voidstorm's 16213.. were Turtle areas)
        retail_areas = {int(r["ID"]) for r in csv.DictReader(open(RETAIL_AREAS, encoding="utf-8"))}
        self.A = plan(q("SELECT ID FROM areatable_dbc"), whe["areatable"] | set(stock_area.rows) | retail_areas,
                      AREA_BASE, "areas")
        free_nodes = [n for n in range(1, 64 * 32) if n not in whe["taxinodes"] and n not in stock_nodes.rows]
        tw_nodes = q("SELECT ID FROM taxinodes_dbc")
        self.N, k = {}, 0
        for n in sorted(tw_nodes):
            if n in whe["taxinodes"] or n in stock_nodes.rows:
                while free_nodes[k] in tw_nodes:
                    k += 1
                self.N[n] = free_nodes[k]
                k += 1
        print("taxi nodes: %d moved (%s)" % (len(self.N), self.N))
        self.P = {p: PATH_BASE + i for i, p in enumerate(sorted(q("SELECT ID FROM taxipath_dbc")))}
        assert not (set(self.P.values()) & whe["taxipath"]), "taxi path block taken"
        assert not ({m for m, _, _ in SWAP_MAPS.values()} & whe["map"]), "swap map ids taken"
        assert SPELL not in whe["spell"], "spell id taken"
        # every Turtle area gets its own exploration bit
        self.bits = {a: AREA_BIT_BASE + i for i, a in enumerate(sorted(q("SELECT ID FROM areatable_dbc")))}
        self.quests = {self.Q.get(i, i) for i in q("SELECT ID FROM quest_template")}
        self.turtle_c = q("SELECT entry FROM creature_template")
        self.own_c = {self.C.get(e, e) for e in self.turtle_c}
        self.own_go = q("SELECT entry FROM gameobject_template")
        self.own_loot = {self.Lt.get(e, e) for e in q("SELECT lootid FROM creature_template") if e}
        self.own_goloot = q("SELECT data1 FROM gameobject_template WHERE type IN (3, 25)")
        self.own_guids = q("SELECT guid FROM creature") | q("SELECT guid FROM gameobject")
        self.own_menus = q("SELECT MenuID FROM gossip_menu")

    # id maps
    def c(self, v):
        return self.C.get(v, v) if isinstance(v, int) and v > 0 else v

    def i(self, v):
        return self.I.get(v, v) if isinstance(v, int) and v > 0 else v

    def a(self, v):
        return self.A.get(v, v) if isinstance(v, int) and v > 0 else v

    def qid(self, v):
        """A quest id; negative ones (PrevQuestID, NextQuestID, ExclusiveGroup, breadcrumbs) keep their sign."""
        if not isinstance(v, int) or not v:
            return v
        return self.Q.get(abs(v), abs(v)) * (1 if v > 0 else -1)

    def remap(self, r, cols, fn):
        for col in cols:
            if col in r:
                r[col] = fn(r[col])
        return r

    # ---- client tables ---------------------------------------------------------------------------------------
    def dbc_rows(self, actable, table, fix=None, where="1"):
        """A *_dbc table's rows as DBCTool rows (same field order; Loc columns 17 wide in both)."""
        cols = meta(table)
        out = []
        for r in rows(self.db, actable, where):
            v = list(r.values())
            assert len(v) == len(cols), (actable, len(v), len(cols))
            row = {c: (int(x) if t in ("uint32", "int32") and isinstance(x, float) else x) for (c, t), x in zip(cols, v)}
            out.append(fix(row) if fix else row)
        return [r for r in out if r]

    def write_dbc(self, table, data, comment):
        if data:
            self.files["dbc/[%s]_%s.sql" % (TAG, table)] = (
                "-- %s. Generated by tools/races/turtle_world_port.py: change the script, not this file.\n\n" % comment
                + sql_rows(table, data, "id", comment))

    def client_tables(self):
        def area(r):
            old = r["id"]
            r["id"], r["zone_id"] = self.a(old), self.a(r["zone_id"])
            r["area_bit"] = self.bits[old]
            if r["map_id"] in (0, 1):
                r["flags"] |= FLYABLE
            return r
        self.write_dbc("areatable", self.dbc_rows("areatable_dbc", "areatable", area),
                       "Turtle's areas (ids retail or another modpak uses moved to %d and up; exploration bits %d and up)" % (
                           AREA_BASE, AREA_BIT_BASE))

        def wmoarea(r):
            r["area_table_id"] = self.a(r["area_table_id"])
            return r
        wa = self.dbc_rows("wmoareatable_dbc", "wmoareatable", wmoarea)
        for k, r in enumerate(sorted(wa, key=lambda r: r["id"])):
            r["id"] = WMOAREA_BASE + k
        self.write_dbc("wmoareatable", wa, "Turtle's building areas (renumbered from %d)" % WMOAREA_BASE)

        def map_(r):
            r["area_table_id"] = self.a(r["area_table_id"])
            return r
        maps = self.dbc_rows("map_dbc", "map", map_)
        for m, (sid, d, name) in SWAP_MAPS.items():   # the swap maps: never entered, as F-153's
            base = {c: 0 for c, _ in meta("map")}
            base.update({"id": sid, "directory": d, "name_enus": name, "name_flags": 16712190, "desc_0_enus": "",
                         "desc_0_flags": 16712188, "desc_1_enus": "", "desc_1_flags": 16712188,
                         "minimap_icon_scale": 1.0, "corpse_map_id": -1, "time_override": -1})
            for c, t in meta("map"):
                if t == "string" and base[c] == 0:
                    base[c] = ""
            maps.append(base)
        self.write_dbc("map", maps, "Turtle's maps (Map 35 is stock's unused StormwindPrison) and the terrain swap maps "
                       "%s" % ", ".join("%d %s" % (s, d) for s, d, _ in SWAP_MAPS.values()))
        self.write_dbc("mapdifficulty", self.dbc_rows("mapdifficulty_dbc", "mapdifficulty"), "Turtle's map difficulties")

        def node(r):
            r["id"] = self.N.get(r["id"], r["id"])
            return r
        self.write_dbc("taxinodes", self.dbc_rows("taxinodes_dbc", "taxinodes", node),
                       "Turtle's flight masters (ids other modpaks use moved to free ids, up to TaxiMaskSize * 32)")

        def path(r):
            r["id"], r["from_taxi_node"], r["to_taxi_node"] = self.P[r["id"]], self.N.get(r["from_taxi_node"], r["from_taxi_node"]), self.N.get(r["to_taxi_node"], r["to_taxi_node"])
            return r
        self.write_dbc("taxipath", self.dbc_rows("taxipath_dbc", "taxipath", path), "Turtle's flight paths (renumbered from %d)" % PATH_BASE)

        def pnode(r):
            r["path_id"] = self.P[r["path_id"]]
            return r
        pn = self.dbc_rows("taxipathnode_dbc", "taxipathnode", pnode)
        for k, r in enumerate(sorted(pn, key=lambda r: r["id"])):
            r["id"] = PATHNODE_BASE + k
        self.write_dbc("taxipathnode", pn, "Turtle's flight path points (renumbered from %d)" % PATHNODE_BASE)
        self.write_dbc("gameobjectdisplayinfo", self.dbc_rows("gameobjectdisplayinfo_dbc", "gameobjectdisplayinfo"),
                       "Turtle's object models")
        self.write_dbc("soundentries", self.dbc_rows("soundentries_dbc", "soundentries"), "Turtle's sounds")

        def item(r):
            r["id"] = self.i(r["id"])
            return r
        self.write_dbc("item", self.dbc_rows("item_dbc", "item", item), "Turtle's items (ids other modpaks use moved "
                       "to %d and up)" % ITEM_BASE)

        def lock(r):
            for n in range(1, 9):
                if r["type_%d" % n] == 1:
                    r["index_%d" % n] = self.i(r["index_%d" % n])
            return r
        self.write_dbc("lock", self.dbc_rows("lock_dbc", "lock", lock), "Turtle's locks")
        self.factions()
        self.dbc_only()
        self.files["dbc/[%s]_spell.sql" % TAG] = """-- %s Turtle World: the aura that puts a player in it. Phase aura (261) with phase 1 (everyone's, so the
-- world's NPCs stay visible) plus 0x%08X, the phase bit terrain_swap_phase swaps Turtle's terrain for and Turtle's
-- spawns are in. Lasts until cancelled (right-click) and is kept over logout.
-- attributes_ex_3: SPELL_ATTR3_ALLOW_AURA_WHILE_DEAD, so it is kept through death too.

DELETE FROM `spell` WHERE `id` = %d;
INSERT INTO `spell` SET
  `id` = %d,
  `attributes` = 0,
  `attributes_ex_3` = 1048576,
  `cast_time_index` = 1,
  `duration_index` = 21,
  `range_index` = 1,
  `spell_icon_id` = 1,
  `school_mask` = 1,
  `spell_name_enus` = 'Turtle World',
  `spell_name_flags` = 16712190,
  `spell_desc_enus` = 'You see the world as Turtle WoW made it.',
  `spell_desc_flags` = 16712190,
  `spell_tooltip_enus` = 'You see the world as Turtle WoW made it.',
  `spell_tooltip_flags` = 16712190,
  `proc_chance` = 101,
  `equipped_item_class` = -1,
  `damage_class` = 0,
  `effect_1` = 6,
  `effect_apply_aura_name_1` = 261,
  `effect_misc_value_a_1` = %d,
  `effect_implicit_target_a_1` = 1;
""" % (TAG, PHASE, SPELL, SPELL, PHASE | 1)

    def factions(self):
        """Turtle's reputations: four stock factions made reputations, five new. Reputation indices 189 and up; the
        race masks of stock 3.3.5a's Alliance and Horde become WHE's (config.sql)."""
        out, idx = [], REP_INDEX_BASE
        stock = Dbc(os.path.join(STOCK_DBC, "Faction.dbc")).rows
        for r in rows(self.db, "faction_dbc"):
            if r["ID"] in stock and stock[r["ID"]][1] >= 0:
                continue   # stock reputations: the 2026-12-25 release adds its races to their masks (WHE's are its own)
            row = {"id": r["ID"], "reputation_index": idx}
            idx += 1
            for n in range(1, 5):
                m = r["ReputationRaceMask_%d" % n]
                if m in RACE_MASKS:
                    w1, w2 = RACE_MASKS[m]
                else:
                    names = [SINGLE_RACE[b + 1] for b in range(22) if m & (1 << b) and b + 1 in SINGLE_RACE]
                    w1 = " | ".join("@%sMask" % x for x in names) or "0"
                    w2 = " | ".join("@%sMask_2" % x for x in names) or "0"
                expr = lambda w: int(w) if w.lstrip("-").isdigit() else Expr("(%s)" % w if " " in w else w)
                row["reputation_race_mask_%d" % n] = expr(w1)
                row["reputation_race_mask_%d_2" % n] = expr(w2)
                row["reputation_class_mask_%d" % n] = r["ReputationClassMask_%d" % n]
                row["reputation_base_%d" % n] = r["ReputationBase_%d" % n]
                row["reputation_flags_%d" % n] = r["ReputationFlags_%d" % n]
            row.update(parent_faction_id=r["ParentFactionID"], parent_faction_mod_1=r["ParentFactionMod_1"],
                       parent_faction_mod_2=r["ParentFactionMod_2"], parent_faction_cap_1=r["ParentFactionCap_1"],
                       parent_faction_cap_2=r["ParentFactionCap_2"], name_enus=r["Name_Lang_enUS"],
                       name_flags=16712190, description_enus=r["Description_Lang_enUS"] or "",
                       description_flags=16712190)
            for col in ("name", "description"):
                for l in LOC[1:-1]:
                    row["%s_%s" % (col, l)] = ""
            out.append(row)
        self.write_dbc("faction", out, "Turtle's reputations (Dalaran, Theramore, Silvermoon Remnant and Revantusk "
                       "Trolls were factions without reputation in 3.3.5a); reputation indices %d-%d" % (
                           REP_INDEX_BASE, idx - 1))
        self.write_dbc("factiontemplate", self.dbc_rows("factiontemplate_dbc", "factiontemplate"),
                       "Turtle's faction templates")

    def dbc_only(self):
        """Rows of patch-y's other client tables that stock 3.3.5a doesn't have. Lights on maps 0 and 1 are left
        out: they would change the sky for players without the aura."""
        for name, table in DBC_ONLY.items():
            path = os.path.join(self.client, "DBFilesClient", name + ".dbc")
            tw, st = Dbc(path), Dbc(os.path.join(STOCK_DBC, name + ".dbc"))
            cols = meta(table)
            assert tw.fields == len(cols), (name, tw.fields, len(cols))
            data = []
            for rec in tw.records:
                if rec[0] in st.rows:
                    continue
                row = {}
                for (c, t), v in zip(cols, rec):
                    row[c] = struct.unpack("<f", struct.pack("<i", v))[0] if t == "float" else (
                        tw.s(v) if t == "string" else (v & 0xFFFFFFFF if t == "uint32" else v))
                data.append(row)
            if table == "light":
                data = [r for r in data if r["map_id"] not in (0, 1)]
                self.light_ids = {r[c] for r in data for c in r if c.startswith("params_")}
            if table == "lightparams":
                data = [r for r in data if r["id"] in self.light_ids]
                self.param_ids = {r["id"] for r in data}
            if table in ("lightintband", "lightfloatband"):   # 18 / 6 bands per params row, ids params*18-17...
                per = 18 if table == "lightintband" else 6
                data = [r for r in data if (r["id"] - 1) // per + 1 in self.param_ids]
            self.write_dbc(table, data, "Turtle's %s rows stock 3.3.5a lacks" % name)

    # ---- world ---------------------------------------------------------------------------------------------------
    def world(self):
        db, out = self.db, collections.OrderedDict()
        C, I, A = self.c, self.i, self.a
        keep_guid = lambda r: r["map"] not in SKIP_MAPS

        ct = rows(db, "creature_template")
        for r in ct:
            r["entry"] = C(r["entry"])
            for k in ("KillCredit1", "KillCredit2"):
                r[k] = C(r[k])
            r["lootid"] = self.Lt.get(r["lootid"], r["lootid"])
        out["creature_template"] = (ct, "entry")
        for t, col in (("creature_template_model", "CreatureID"), ("creature_template_resistance", "CreatureID"),
                       ("creature_template_movement", "CreatureId"), ("creature_template_addon", "entry"),
                       ("creature_equip_template", "CreatureID"), ("creature_onkill_reputation", "creature_id"),
                       ("creature_text", "CreatureID"), ("npc_vendor", "entry"),
                       ("creature_default_trainer", "CreatureId")):
            data = [self.remap(r, [col], C) for r in rows(db, t)]
            if t == "creature_equip_template":
                data = [self.remap(r, ["ItemID1", "ItemID2", "ItemID3"], I) for r in data]
            if t == "npc_vendor":
                data = [self.remap(r, ["item"], I) for r in data]
            out[t] = (data, col)

        cr = [r for r in rows(db, "creature") if keep_guid(r)]
        guids = {r["guid"] for r in cr}
        for r in cr:
            r["id"] = C(r["id"])
            r["zoneId"], r["areaId"] = A(r["zoneId"]), A(r["areaId"])
            if r["map"] in SWAP_MAPS:
                r["phaseMask"] = PHASE
        out["creature"] = (cr, "guid")
        out["creature_addon"] = ([r for r in rows(db, "creature_addon") if r["guid"] in guids], "guid")
        go = [r for r in rows(db, "gameobject") if keep_guid(r)]
        gguids = {r["guid"] for r in go}
        for r in go:
            r["zoneId"], r["areaId"] = A(r["zoneId"]), A(r["areaId"])
            if r["map"] in SWAP_MAPS:
                r["phaseMask"] = PHASE
        out["gameobject"] = (go, "guid")
        out["waypoint_data"] = (rows(db, "waypoint_data"), "id")
        out["pool_template"] = (rows(db, "pool_template"), "entry")
        out["pool_pool"] = (rows(db, "pool_pool"), "pool_id")
        out["pool_gameobject"] = ([r for r in rows(db, "pool_gameobject") if r["guid"] in gguids], "guid")
        got = rows(db, "gameobject_template")
        for r in got:
            k = {3: "Data8", 10: "Data1"}.get(r["type"])
            if k:
                r[k] = self.qid(r[k])
        out["gameobject_template"] = (got, "entry")
        for t, key in (("gameobject_template_addon", "entry"), ("npc_text", "ID"),
                       ("gossip_menu", "MenuID"), ("gossip_menu_option", "MenuID"), ("page_text", "ID"),
                       ("trainer", "Id"), ("trainer_spell", "TrainerId"), ("areatrigger", "entry"),
                       ("areatrigger_teleport", "ID"), ("areatrigger_tavern", "id"), ("instance_template", "map"),
                       ("dungeon_access_template", "id"), ("game_graveyard", "ID"), ("game_tele", "id")):
            out[t] = (rows(db, t), key)
        out["graveyard_zone"] = ([self.remap(r, ["GhostZone"], A) for r in rows(db, "graveyard_zone")], "ID")
        out["game_weather"] = ([self.remap(r, ["zone"], A) for r in rows(db, "game_weather")], "zone")

        it = rows(db, "item_template")
        for r in it:
            r["entry"] = I(r["entry"])
            r["AllowableRace"] = self.race_mask(r["AllowableRace"], item=True)
            r["AllowableRace_2"] = self.race_mask2(r["AllowableRace"])
            r["startquest"] = self.qid(r["startquest"])
        out["item_template"] = (it, "entry")

        for t in ("creature_loot_template", "gameobject_loot_template", "reference_loot_template", "item_loot_template",
                  "skinning_loot_template", "pickpocketing_loot_template", "fishing_loot_template"):
            data = rows(db, t)
            for r in data:
                if not r.get("Reference"):
                    r["Item"] = I(r["Item"])
                if t == "creature_loot_template":
                    r["Entry"] = self.Lt.get(r["Entry"], r["Entry"])
                if t == "item_loot_template":
                    r["Entry"] = I(r["Entry"])
            out[t] = (data, "Entry")

        qt = rows(db, "quest_template")
        Q = self.qid
        for r in qt:
            r["ID"], r["RewardNextQuest"] = Q(r["ID"]), Q(r["RewardNextQuest"])
            for n in range(1, 5):
                k = "RequiredNpcOrGo%d" % n
                if (r[k] or 0) > 0:
                    r[k] = C(r[k])
            for k in ["StartItem"] + ["RewardItem%d" % n for n in range(1, 5)] + \
                     ["RewardChoiceItemID%d" % n for n in range(1, 7)] + ["RequiredItemId%d" % n for n in range(1, 7)] + \
                     ["ItemDrop%d" % n for n in range(1, 5)]:
                r[k] = I(r[k])
            if (r["QuestSortID"] or 0) > 0:
                r["QuestSortID"] = A(r["QuestSortID"])
            mask = r["AllowableRaces"]
            r["AllowableRaces"] = self.race_mask(mask)
            r["AllowableRaces_2"] = self.race_mask2(mask)
        out["quest_template"] = (qt, "ID")
        out["quest_template_addon"] = ([self.remap(r, ["ID", "PrevQuestID", "NextQuestID", "ExclusiveGroup",
                                                       "BreadcrumbForQuestId"], Q) for r in rows(db, "quest_template_addon")], "ID")
        for t in ("quest_offer_reward", "quest_request_items"):
            out[t] = ([self.remap(r, ["ID"], Q) for r in rows(db, t)], "ID")
        for t in ("creature_queststarter", "creature_questender"):
            out[t] = ([self.remap(r, ["id"], C) and self.remap(r, ["quest"], Q) for r in rows(db, t)], "quest")
        for t in ("gameobject_queststarter", "gameobject_questender"):
            out[t] = ([self.remap(r, ["quest"], Q) for r in rows(db, t)], "quest")

        out["smart_scripts"] = (self.smart(rows(db, "smart_scripts")), None)
        out["conditions"] = (self.conditions(rows(db, "conditions")), None)
        self.write_world(out)

    def race_mask(self, m, item=False):
        if m in (0, -1, 1791, 2099199):
            return m if m in (0, -1) else (-1 if item else 0)
        if m in RACE_MASKS:
            return Expr(RACE_MASKS[m][0])
        names = [SINGLE_RACE[b + 1] for b in range(22) if m & (1 << b) and b + 1 in SINGLE_RACE]
        return Expr("(%s)" % " | ".join("@%sMask" % x for x in names)) if names else m

    def race_mask2(self, m):
        if not isinstance(m, Expr):
            return 0
        return Expr(m.replace("Mask", "Mask_2"))

    SMART_ACTION_CREATURE = {3, 12, 33, 36, 43}     # morph to / summon / killed monster / update template / mount to
    SMART_ACTION_ITEM = {56, 57}                     # add / remove item
    SMART_TARGET_CREATURE_P1 = {9, 11, 19}           # creature range / distance / closest creature
    SMART_EVENT_CREATURE_P1 = {17}                   # summoned unit
    SMART_EVENT_QUEST_P1 = {19, 20}                  # quest accepted / rewarded
    SMART_ACTION_QUEST = {6, 7, 15, 26}              # fail / add quest, area explored or event happens (single, group)

    def smart(self, data):
        C, I = self.c, self.i
        for r in data:
            if r["source_type"] == 0 and r["entryorguid"] > 0:
                r["entryorguid"] = C(r["entryorguid"])
            if r["action_type"] in self.SMART_ACTION_CREATURE:
                r["action_param1"] = C(r["action_param1"])
            if r["action_type"] in self.SMART_ACTION_ITEM:
                r["action_param1"] = I(r["action_param1"])
            if r["action_type"] == 71:                  # equip: param1 an equipment template, 3-5 items
                r["action_param1"] = C(r["action_param1"])
                for k in ("action_param3", "action_param4", "action_param5"):
                    r[k] = I(r[k])
            if r["action_type"] == 52:                  # activate taxi: a path
                r["action_param1"] = self.P.get(r["action_param1"], r["action_param1"])
            if r["target_type"] in self.SMART_TARGET_CREATURE_P1:
                r["target_param1"] = C(r["target_param1"])
            if r["target_type"] == 10:                  # creature guid: param2 the entry
                r["target_param2"] = C(r["target_param2"])
            if r["event_type"] in self.SMART_EVENT_CREATURE_P1:
                r["event_param1"] = C(r["event_param1"])
            if r["event_type"] in self.SMART_EVENT_QUEST_P1:
                r["event_param1"] = self.qid(r["event_param1"])
            if r["action_type"] in self.SMART_ACTION_QUEST:
                r["action_param1"] = self.qid(r["action_param1"])
        return data

    def conditions(self, data):
        C, I, A = self.c, self.i, self.a
        for r in data:
            st, ct = r["SourceTypeOrReferenceId"], r["ConditionTypeOrReference"]
            if st == 22 and r["SourceId"] == 0:
                r["SourceEntry"] = C(r["SourceEntry"])
            if st == 1:
                r["SourceGroup"] = self.Lt.get(r["SourceGroup"], r["SourceGroup"])
            if st in (1, 2, 3, 4, 5, 6, 9, 10, 11, 12):  # loot conditions: SourceEntry the item
                r["SourceEntry"] = I(r["SourceEntry"])
            if st in (16, 18):
                r["SourceGroup" if st == 18 else "SourceEntry"] = C(r["SourceGroup" if st == 18 else "SourceEntry"])
            if ct in (2, 3):
                r["ConditionValue1"] = I(r["ConditionValue1"])
            if ct in (4, 23):
                r["ConditionValue1"] = A(r["ConditionValue1"])
            if ct == 29:
                r["ConditionValue1"] = C(r["ConditionValue1"])
            if ct == 31 and r["ConditionValue1"] == 3:
                r["ConditionValue2"] = C(r["ConditionValue2"])
            if st in (19, 20):                           # quest available / show mark: SourceEntry the quest
                r["SourceEntry"] = self.qid(r["SourceEntry"])
            if ct in (8, 9, 14, 28, 43, 47):             # quest rewarded / taken / none / complete / daily / state
                r["ConditionValue1"] = self.qid(r["ConditionValue1"])
        # Turtle's quests: only in the phase (stock NPCs Turtle made quest givers would offer them to everyone)
        for qid in sorted(self.quests):
            data.append({"SourceTypeOrReferenceId": 19, "SourceGroup": 0, "SourceEntry": qid, "SourceId": 0,
                         "ElseGroup": 0, "ConditionTypeOrReference": 26, "ConditionTarget": 0,
                         "ConditionValue1": PHASE, "ConditionValue2": 0, "ConditionValue3": 0, "NegativeCondition": 0,
                         "ErrorType": 0, "ErrorTextId": 0, "ScriptName": "", "Comment": "F-161: Turtle quest, Turtle World phase only"})
        return data

    def owned(self, table, r):
        """Is the row on a creature / object / loot table of Turtle's own (else one Turtle adds to a stock one)?"""
        if table in ("creature_text", "npc_vendor"):
            return r["CreatureID" if table == "creature_text" else "entry"] in self.own_c
        if table == "creature_loot_template":
            return r["Entry"] in self.own_loot
        if table == "gameobject_loot_template":
            return r["Entry"] in self.own_goloot
        if table == "gossip_menu_option":
            return r["MenuID"] in self.own_menus
        e, st = r["entryorguid"], r["source_type"]
        if e < 0:
            return -e in self.own_guids
        if st == 0:
            return e in self.own_c
        if st == 1:
            return e in self.own_go
        if st == 9:
            return e // 100 in self.own_c or e // 100 in self.own_go
        return True

    def stock_updates(self):
        """Turtle's AIName / quest-giver flag changes to stock creatures (its scripts and quests on them), for the
        stock entries only: the same entry may be one of Turtle's moved ones here."""
        out = []
        for path in sorted(glob.glob(os.path.join(self.module, "data", "sql", "db-world", "*.sql"))):
            for s in L.statements(open(path, encoding="utf8").read()):
                m = re.match(r"UPDATE `creature_template` SET (.*?) WHERE `entry`\s*(?:=\s*(\d+)|IN \(([\d,\s]+)\))(.*)$",
                             s, re.S)
                if not m or not re.fullmatch(r"(?:\s*,?\s*`(?:AIName|ScriptName|npcflag)`\s*=\s*(?:'[^']*'|`npcflag`\|\d+))+",
                                             m.group(1)):
                    continue
                ids = [int(x) for x in (m.group(2) or m.group(3)).replace(",", " ").split()]
                stock = [i for i in ids if i not in self.turtle_c]
                if stock:
                    out.append("UPDATE `creature_template` SET %s WHERE `entry` IN (%s)%s;" % (
                        m.group(1), ", ".join(map(str, stock)), m.group(4)))
        return out

    def write_world(self, out):
        n = 0
        up = self.stock_updates()
        if up:
            self.files["sql/db-world/base/zz_[AUTO,%s]_99_stock_creature_template.sql" % TAG] = (
                "-- Generated by tools/races/turtle_world_port.py: Turtle's script and quest-giver changes to stock "
                "creatures (SmartAI where they had no AI, the quest-giver flag where they give Turtle quests).\n\n"
                + "\n".join(up) + "\n")
        for table, (data, key) in out.items():
            if not data:
                continue
            n += 1
            name = "sql/db-world/base/zz_[AUTO,%s]_%02d_%s.sql" % (TAG, n, table)
            head = "-- Generated by tools/races/turtle_world_port.py from mod-turtle-content (2026-10-14): change the script, not this file.\n\n"
            if table in STOCK_KEYS:
                # rows of Turtle's own creatures/objects replace by entry; rows Turtle adds to stock ones (quest drops,
                # hand-written texts and scripts) replace only themselves, so the stock rows stay
                own_key, full = STOCK_KEYS[table]
                own = [r for r in data if self.owned(table, r)]
                stock = [r for r in data if not self.owned(table, r)]
                text = head
                if own:
                    keys = sorted({tuple(r[k] for k in own_key) for r in own})
                    text += sql_rows(table, own, None, "Turtle's %s (%d rows)" % (table, len(own)),
                                     where=tuple_in(own_key, keys))
                if stock:
                    keys = sorted({tuple(r[k] for k in full) for r in stock})
                    text += "\n" + sql_rows(table, stock, None, "Turtle's additions to stock %s rows (%d)" % (
                        table, len(stock)), where=tuple_in(full, keys))
                self.files[name] = text
            elif table == "conditions":
                keys = sorted({"(%d, %d, %d)" % (r["SourceTypeOrReferenceId"], r["SourceGroup"], r["SourceEntry"]) for r in data})
                where = "(`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`) IN (%s)" % ", ".join(keys)
                self.files[name] = head + sql_rows(table, data, None, "Turtle's conditions", where=where)
            else:
                self.files[name] = head + sql_rows(table, data, key, "Turtle's %s (%d rows)" % (table, len(data)))
        self.files["sql/db-world/base/[%s]_terrain_swap_phase.sql" % TAG] = """-- %s Turtle World: phase 0x%08X (spell %d's aura) swaps the Eastern Kingdoms' and Kalimdor's tiles Turtle WoW
-- changed for Turtle's. Needs F-152 (its table and core patch) and TerrainPhasing.Enable = 1. Priority above F-153's
-- Cataclysm world (10), so a player with both auras sees Turtle's tiles where both have one.

DELETE FROM `terrain_swap_phase` WHERE `phasemask` = %d AND `terrainswapmap` IN (%d, %d);
INSERT INTO `terrain_swap_phase` (`map_id`, `phasemask`, `terrainswapmap`, `priority`, `comment`) VALUES
(0, %d, %d, 20, '%s Turtle World: Eastern Kingdoms'),
(1, %d, %d, 20, '%s Turtle World: Kalimdor');
""" % (TAG, PHASE, SPELL, PHASE, SWAP_MAPS[0][0], SWAP_MAPS[1][0], PHASE, SWAP_MAPS[0][0], TAG, PHASE,
       SWAP_MAPS[1][0], TAG)

    # ---- world maps --------------------------------------------------------------------------------------------
    def world_maps(self, art_out):
        """Phase versions (as F-153's: rows on the swap maps with display map 0 / 1, which the client shows while
        the swap is set) of the continents and of every zone Turtle redrew or added there; Turtle's own maps' rows
        as they are. Every Turtle row's id is WMA_BASE + Turtle's, every overlay's OVERLAY_BASE + Turtle's. With
        ART_OUT, the art: Interface/WorldMap/<name>/ -> <name>Turtle/ (files starting with the name renamed with
        it) for the phase versions, the continents' <name>.zmp with its area ids moved."""
        y = os.path.join(self.client, "DBFilesClient")
        wma, ovl = Dbc(os.path.join(y, "WorldMapArea.dbc")), Dbc(os.path.join(y, "WorldMapOverlay.dbc"))
        stock = Dbc(os.path.join(STOCK_DBC, "WorldMapArea.dbc"))
        art_dir = os.path.join(self.client, "Interface", "WorldMap")
        art = {f.lower(): f for f in os.listdir(art_dir) if os.path.isdir(os.path.join(art_dir, f))}
        new_id, phase = {}, set()
        for r in wma.records:
            name = wma.s(r[3])
            if r[2] in ISLAND_ZONES and r[0] >= 2000:
                pass                            # outside the phase: a zone of the continent like any other
            elif r[1] in SWAP_MAPS and r[8] == -1 and (r[0] >= 2000 or r[0] in stock.rows and name.lower() in art):
                phase.add(r[0])
            elif r[0] >= 2000:                  # Turtle's own maps (below 2000: the base client's rows)
                pass
            else:
                continue
            new_id[r[0]] = WMA_BASE + r[0]
        taken = taken_ids(os.path.dirname(os.path.abspath(self.modpak)), "worldmaparea", TAG) | set(stock.rows)
        assert not taken & set(new_id.values()), sorted(taken & set(new_id.values()))
        out = []
        for r in wma.records:
            if r[0] not in new_id:
                continue
            name = wma.s(r[3])
            f = lambda i: struct.unpack("<f", struct.pack("<i", r[i]))[0]
            ph = r[0] in phase
            out.append({"id": new_id[r[0]], "map_id": SWAP_MAPS[r[1]][0] if ph else r[1], "area_id": self.a(r[2]),
                        "area_name": name + "Turtle" if ph or r[2] in ISLAND_ZONES else name, "loc_left": f(4), "loc_right": f(5),
                        "loc_top": f(6), "loc_bottom": f(7), "display_map_id": r[1] if ph else r[8],
                        "default_dungeon_floor": r[9], "parent_world_map_id": new_id.get(r[10], 0)})
        self.write_dbc("worldmaparea", out, "Turtle's world maps: phase versions (maps %d/%d, display map 0/1) of the "
                       "continents and the zones Turtle redrew or added, and its own maps' (ids %d + Turtle's)" % (
                           SWAP_MAPS[0][0], SWAP_MAPS[1][0], WMA_BASE))
        ov = []
        for o in ovl.records:
            if o[1] not in new_id:
                continue
            row = {c: v for (c, _), v in zip(meta("worldmapoverlay"), o)}
            row.update(id=OVERLAY_BASE + o[0], map_area_id=new_id[o[1]], texture_name=ovl.s(o[8]),
                       **{"area_id_%d" % k: self.a(o[1 + k]) for k in range(1, 5)})
            row["map_point_x"] = struct.unpack("<f", struct.pack("<i", o[6]))[0]
            row["map_point_y"] = struct.unpack("<f", struct.pack("<i", o[7]))[0]
            ov.append(row)
        taken = taken_ids(os.path.dirname(os.path.abspath(self.modpak)), "worldmapoverlay", TAG)
        assert not taken & {r["id"] for r in ov}, "overlay ids taken"
        self.write_dbc("worldmapoverlay", ov, "Turtle's explored-area overlays of those maps (ids %d + Turtle's)" %
                       OVERLAY_BASE)
        if not art_out:
            return
        n = 0
        for r in wma.records:
            if r[0] not in new_id:
                continue
            name = wma.s(r[3])
            src = art.get(name.lower())
            if not src:
                continue
            renamed = r[0] in phase or r[2] in ISLAND_ZONES   # as area_name above
            dst_name = name + "Turtle" if renamed else name
            dst = os.path.join(art_out, "Interface", "WorldMap", dst_name)
            os.makedirs(dst, exist_ok=True)
            for f in os.listdir(os.path.join(art_dir, src)):
                g = dst_name + f[len(name):] if renamed and f.lower().startswith(name.lower()) else f
                shutil.copyfile(os.path.join(art_dir, src, f), os.path.join(dst, g))
                n += 1
            zmp = os.path.join(art_dir, name + ".zmp")
            if os.path.isfile(zmp):              # the continents' zone hover map: 128 x 128 area ids
                d = open(zmp, "rb").read()
                ids = struct.unpack("<%dI" % (len(d) // 4), d)
                open(os.path.join(art_out, "Interface", "WorldMap", dst_name + ".zmp"), "wb").write(
                    struct.pack("<%dI" % len(ids), *(self.A.get(i, i) for i in ids)))
                n += 1
        print("%d world map files -> %s" % (n, art_out))

    def run(self, remap_out, art_out=None):
        self.client_tables()
        self.world_maps(art_out)
        self.world()
        for rel, text in self.files.items():
            path = os.path.join(self.modpak, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf8", newline="\n").write(text)
        print("%d files written to %s" % (len(self.files), self.modpak))
        if remap_out:
            json.dump({"areas": self.A, "area_bits": self.bits, "creatures": self.C, "items": self.I,
                       "taxi_nodes": self.N, "taxi_paths": self.P}, open(remap_out, "w"), indent=1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("module")
    p.add_argument("--modpak", default=os.path.join(HERE, "..", "..", "modpaks", "F-161_turtle-world"))
    p.add_argument("--remap")
    p.add_argument("--art-out", help="WHE-common/patch-TurtleWorld.MPQ: writes the world map art there")
    a = p.parse_args()
    Port(a.module, a.modpak).run(a.remap, a.art_out)


if __name__ == "__main__":
    main()
