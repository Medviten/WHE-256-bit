#!/usr/bin/env python3
"""Cataclysm's Archaeology (F-150_archaeology): the client DBC rows and items, from the 4.0.6a client DBCs.

  python -I cata_archaeology_port.py MODPAK_DIR [--cata DIR] [--stock DIR] [--base-dbc DIR] [--dbctool-meta DIR]

--base-dbc is a built client DBC folder with every other modpak in it (default: the test client's 256-bit realm
patch); its ids count as taken, as stock's do. --dbctool-meta writes DBCTool's *.meta.json for the new tables.

What it writes, keeping Cataclysm's ids (all of them are free here; a taken one stops the port):
- the research tables 3.3.5a lacks, in their 4.0.6a layout (single strings, as Cataclysm's DBCs have them):
  ResearchField, ResearchBranch, ResearchProject, ResearchSite and the QuestPOIBlob / QuestPOIPoint shapes of the
  dig sites. Their dbc/ files create the tables, since the baseline dump has none. Left out: branch 29 "Other" and
  its test projects, and the three TEMPLATE sites without a shape. Dig sites in Southern Barrens and the Cape of
  Stranglethorn (Cataclysm-only zones) are drawn on the Barrens and Stranglethorn maps (WORLD_MAP_AREA)
- skill 794 Archaeology (secondary, all races and classes, SkillTiers 224 = 75 .. 525), its SkillLineAbility rows
  (the seven Archaeology ranks, Survey and the 133 solve spells), and those spells with their icons
- the nine fragment currencies (CurrencyCategory 82 "Archaeology"): 3.3.5a currencies are items in the currency bag,
  so each gets an item, FRAGMENT_ITEM + the currency id, and a free known-currency bit (Cataclysm's overlap stock's)
- the solve spells' items and the keystones, as item_template rows (cata_items.py) and Item.dbc rows

Not ported: Survey Mastery, Searching for Artifacts and Track Archaeology Chests (unused in 4.0.6a), the spells the
reward items use (mounts, pets, toys: their creatures are missing too; listed at the end).

The server side is azerothcore-wotlk-256-bit's Skills/Archaeology: this fills its archaeology_* world tables (from the
4.3.4 TDB's archaeology_sites and _projects; the four sites Cataclysm never used are left out), the find chests and
survey tools (gameobject_template, loot, GameObjectDisplayInfo; models in WHE-common) and Survey's script name.

The trainers: Cataclysm's archaeology trainer 373 (its seven learn spells go into Spell.dbc) and the NPCs teaching it,
with their menus, gear and spawns (TRAINER_SPOTS moves three into WotLK's cities), and their displays
(CreatureDisplayInfo / -Extra; the baked skins go in WHE-common, the run lists them)."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cata406_dbc_port as c406  # noqa: E402
from cata_items import CataItems, ITEM_TEMPLATE_COLUMNS, DISPLAY_COLUMNS, sql_value  # noqa: E402

TAG = "F-150"
CATA_DBC = r"D:\GitHub\References\Cataclysm\Cataclysm_data\dbc"
STOCK_DBC = r"D:\GitHub\References\original-client-dbc"
BASE_DBC = r"C:\Users\Medviten\Desktop\WowSquished-256-bit\Data\patch-WHE.256-bit.MPQ\DBFilesClient"

SKILL, SKILL_RACE_CLASS, SKILL_TIER = 794, 978, 224
ARCHAEOLOGY_CATEGORY = 82
RANKS = [78670, 88961, 89718, 89719, 89720, 89721, 89722]
SURVEY = 80451
TEST_BRANCH = 29
FRAGMENT_ITEM = 190000                   # + currency id: the item behind each fragment currency
FIRST_CURRENCY_BIT = 30                  # stock's known-currency bits stop at 29; the field has 64
FRAGMENT_CAP = 200                       # Cataclysm's fragment cap (CurrencyTypes field 7)
WORLD_MAP_AREA = {607: 11, 673: 37}      # Southern Barrens -> The Barrens, Cape of Stranglethorn -> Stranglethorn
ALL_RACES = 18446744073709551615         # every bit of each race-mask word, so races added later can learn it
ALL_CLASSES = 4294967295
LOC_FLAGS = 16712190                     # stock's flags word on a SkillLine / CurrencyCategory name
# ids that a base DBC built before 2026-11-27 still has, moved for Cataclysm's: the Dark Iron Dwarf racials 794 ->
# 2597, High Elf 791 -> 871, Mag'har 792 -> 2598 (Cataclysm's Archaeology and Gilnean and Goblin languages)
MOVED = {"SkillLine": {SKILL, 791, 792}}
ICON_BASE = 15000001                     # new SpellIcon ids, as F-134's 13400001 and up
TDB = r"D:\GitHub\References\Cataclysm\Cataclysm_DB\TDB_full_world_434.22011_2022_01_09.sql"
# branch -> its find chest (the 4.3.4 TrinityCore's FindObject); the survey tools, red, yellow and green
FIND_OBJECTS = {1: 204282, 2: 207188, 3: 206836, 4: 203071, 5: 203078, 6: 207187, 7: 207190, 8: 202655, 27: 207189}
SURVEY_TOOLS = (206590, 206589, 204272)
FIND_LOCK = 1691                         # stock Lock.dbc: Open, no skill (165 stock chests use it)
# Cataclysm's archaeology trainers (4.3.4 TDB trainer 373): its learn spells teach the ranks
TRAINER = 373
TRAINER_SPELLS = [80836, 89129, 89723, 89724, 89725, 89726, 89727]
TRAINER_GUID = 15000001
LEARN_VISUAL = 107
# entry -> (map, x, y, z, o) where the Cataclysm spot doesn't fit WotLK's city: Harrison Jones to Stormwind's Royal
# Library (Old Town's Cata spot), Belloc to Makaru in the Drag (Cata's Orgrimmar floor is 35 yd lower), Stephanie
# Krutsick to Archaeologist Hollee in Auberdine (Lor'danel is Cataclysm's)
TRAINER_SPOTS = {44238: (0, -8346.2, 388.0, 122.374, 2.242), 47571: (1, 2026.5, -4703.0, 27.13, 3.351),
                 51997: (1, 6508.5, 486.5, 6.82, 4.311)}
TRAINER_FACTION = {2163: 80}             # Gilneas (Cataclysm's) -> Darnassus
SKIP_TRAINERS = {53421}                  # Faena Woolybush: her display 38328 is newer than 4.0.6a
# the city guards' "Archaeology" option, as Cataclysm's guards have it: (their profession menus: stock's and
# F-029's 932xxx; the trainer the map point marks; the follow-up menu (Cataclysm's id); its text: AzerothCore's
# npc_text of Cataclysm's id, or our own where Cataclysm's names another spot or trainer; the point's name).
# The option goes last (GUARD_OPTION), not alphabetical as in Cataclysm, so F-029's option ids stay as they are.
# Exodar has no archaeology trainer and Auberdine no guards: neither gets one.
# Open Azeroth (F-010's [F-036]_quelthalas_move.sql) moves Quel'Thalas from Outland's map to Eastern Kingdoms before
# this modpak loads: its bounds on map 530 and its shift (-4 and +4 ADTs); its moved Silvermoon teleport tells
QUEL_THALAS = (4800, 13866.666, -9566.661, -4266.666)
QUEL_THALAS_SHIFT = 4 * 533.33333
GUARD_OPTION = 20
GUARD_IDS = 15000001                     # our npc_text, gossip_menu (Shattrath's) and points_of_interest ids
GUARDS = [
    ((421, 932011), 44238, 11866, 16628, "Stormwind Archaeology"),
    ((2168, 932036), 39718, 12306, 17299, "Ironforge Archaeology"),
    ((2351, 932061), 47569, 12323, "There is a scholar, Hammon the Jaded, who can assist you.  You will find "
                                   "Hammon in the Temple of the Moon.", "Darnassus Archaeology"),
    ((1942, 932111), 47571, 12308, "There is a blood elf in the Drag, part of a delegation from Silvermoon: Belloc "
                                   "Brightblade.  He is who you want.", "Orgrimmar Archaeology"),
    ((751, 932136), 47572, 12327, 17323, "Thunder Bluff Archaeology"),
    ((2847, 932211, 10767, 932161), 47382, 12255, 17216, "Undercity Archaeology"),   # 10767: the Kor'kron's
    ((7667, 932186), 47346, 12248, "Elynara teaches archaeology here in Silvermoon.  I have marked the spot on "
                                   "your map.", "Silvermoon City, Archaeology"),
    ((8326, 8403, 8424), 47575, None, "Boduro the Seeker teaches archaeology here in Shattrath.  I have marked the "
                                      "spot on your map.", "Shattrath Archaeology"),
    ((10078,), 47579, 12340, 17336, "Dalaran Archaeology Trainer"),
]
# the core's tables (azerothcore-wotlk-256-bit data/sql/updates/pending_db_world): columns, primary key
SERVER_TABLES = {
    "archaeology_branches": ([("Id", "SMALLINT UNSIGNED NOT NULL"), ("FragmentItem", "INT UNSIGNED NOT NULL"),
                              ("KeystoneItem", "INT UNSIGNED NOT NULL DEFAULT 0"),
                              ("FindObject", "INT UNSIGNED NOT NULL")], ["Id"]),
    "archaeology_projects": ([("Id", "SMALLINT UNSIGNED NOT NULL"), ("Branch", "SMALLINT UNSIGNED NOT NULL"),
                              ("Rarity", "TINYINT UNSIGNED NOT NULL DEFAULT 0"),
                              ("ReqSkill", "SMALLINT UNSIGNED NOT NULL DEFAULT 0"),
                              ("Fragments", "INT UNSIGNED NOT NULL"),
                              ("Keystones", "TINYINT UNSIGNED NOT NULL DEFAULT 0"),
                              ("Spell", "INT UNSIGNED NOT NULL")], ["Id"]),
    "archaeology_sites": ([("Id", "SMALLINT UNSIGNED NOT NULL"), ("MapId", "INT UNSIGNED NOT NULL"),
                           ("ReqSkill", "SMALLINT UNSIGNED NOT NULL DEFAULT 0"),
                           ("MinLevel", "TINYINT UNSIGNED NOT NULL DEFAULT 0"),
                           ("Branch", "SMALLINT UNSIGNED NOT NULL")], ["Id"]),
    "archaeology_site_points": ([("SiteId", "SMALLINT UNSIGNED NOT NULL"), ("Idx", "TINYINT UNSIGNED NOT NULL"),
                                 ("X", "FLOAT NOT NULL"), ("Y", "FLOAT NOT NULL")], ["SiteId", "Idx"]),
}

# name -> [(column, DBCTool type)] in the 4.0.6a field order
NEW_TABLES = {
    "ResearchField": [("id", "uint32"), ("name", "string"), ("slot", "uint32")],
    "ResearchBranch": [("id", "uint32"), ("name", "string"), ("research_field_id", "uint32"),
                       ("currency_id", "uint32"), ("texture", "string"), ("item_id", "uint32")],
    "ResearchProject": [("id", "uint32"), ("name", "string"), ("description", "string"), ("rarity", "uint32"),
                        ("research_branch_id", "uint32"), ("spell_id", "uint32"), ("num_sockets", "uint32"),
                        ("texture", "string"), ("required_weight", "uint32")],
    "ResearchSite": [("id", "uint32"), ("map_id", "uint32"), ("quest_poi_blob_id", "uint32"), ("name", "string"),
                     ("area_poi_icon_enum", "uint32")],
    "QuestPOIBlob": [("id", "uint32"), ("num_points", "uint32"), ("map_id", "uint32"),
                     ("world_map_area_id", "uint32")],
    "QuestPOIPoint": [("id", "uint32"), ("x", "int32"), ("y", "int32"), ("quest_poi_blob_id", "uint32")],
}
SQL_TYPE = {"uint32": "INT UNSIGNED DEFAULT 0", "int32": "INT DEFAULT 0", "string": "TEXT"}  # as DBCTool's import


def dbc(folder, name, fallback=None):
    path = os.path.join(folder, name + ".dbc")
    if fallback and not os.path.exists(path):
        path = os.path.join(fallback, name + ".dbc")
    return c406.Dbc(path)


def in_list(ids):
    return "(" + ", ".join(str(i) for i in sorted(ids)) + ")"


def insert(table, cols, rows, comment, key="id"):
    return "-- %s\nDELETE FROM `%s` WHERE `%s` IN %s;\nINSERT INTO `%s` (%s) VALUES\n%s;\n" % (
        comment, table, key, in_list(r[0] for r in rows), table, ", ".join("`%s`" % c for c in cols),
        ",\n".join("  (" + ", ".join(sql_value(v) for v in r) + ")" for r in rows))


class Port:
    def __init__(self, a):
        self.a = a
        self.c = lambda n: dbc(a.cata, n)
        self.taken = lambda n: set(dbc(a.base_dbc, n, a.stock).rows) | set(dbc(a.stock, n).rows)
        self.files = {}
        self.tag = TAG
        self.notes = []

    def write(self, name, text, folder="dbc"):
        self.files[os.path.join(folder, "[%s]_%s.sql" % (self.tag, name))] = text

    def free(self, table, ids, what):
        clash = sorted(set(ids) & self.taken(table) - MOVED.get(table, set()))
        if clash:
            raise SystemExit("%s %s: %s already used here; give them new ids" % (table, what, clash[:20]))

    # ---- research tables ------------------------------------------------------------------------------------
    def research(self):
        t = {n: self.c(n) for n in NEW_TABLES}
        s = lambda n, v: t[n].s(v)
        branches = [r for r in t["ResearchBranch"].records if r[0] != TEST_BRANCH]
        projects = [r for r in t["ResearchProject"].records if r[4] != TEST_BRANCH]
        blobs = t["QuestPOIBlob"]
        shaped = {r[3] for r in t["QuestPOIPoint"].records}
        sites = [r for r in t["ResearchSite"].records if r[2] in shaped and blobs.get(r[2])]
        used = {r[2] for r in sites}
        points = [r for r in t["QuestPOIPoint"].records if r[3] in used]
        rows = {
            "ResearchField": [[r[0], s("ResearchField", r[1]), r[2]] for r in t["ResearchField"].records],
            "ResearchBranch": [[r[0], s("ResearchBranch", r[1]), r[2], r[3], s("ResearchBranch", r[4]), r[5]]
                               for r in branches],
            "ResearchProject": [[r[0], s("ResearchProject", r[1]), s("ResearchProject", r[2]), r[3], r[4], r[5],
                                 r[6], s("ResearchProject", r[7]), r[8]] for r in projects],
            "ResearchSite": [[r[0], r[1], r[2], s("ResearchSite", r[3]), r[4]] for r in sites],
            "QuestPOIBlob": [[b[0], b[1], b[2], WORLD_MAP_AREA.get(b[3], b[3])] for b in map(blobs.get, sorted(used))],
            "QuestPOIPoint": [list(r) for r in points],
        }
        moved = sum(1 for b in rows["QuestPOIBlob"] if blobs.get(b[0])[3] in WORLD_MAP_AREA)
        self.notes.append("%d dig sites drawn on the Barrens / Stranglethorn maps (Cataclysm-only zones)" % moved)
        for name, cols in NEW_TABLES.items():
            table = name.lower()
            create = "CREATE TABLE IF NOT EXISTS `%s` (%s, PRIMARY KEY(`id`));\n" % (
                table, ", ".join("`%s` %s" % (c, SQL_TYPE[k]) for c, k in cols))
            self.write(table, "-- %s.dbc (new in 4.0.6a; Cataclysm's layout), generated by cata_archaeology_port.py\n"
                       % name + create + insert(table, [c for c, _ in cols], rows[name], "%d rows" % len(rows[name])))
        self.projects, self.branches = projects, branches
        self.solves = [r[5] for r in projects]

    def metas(self, folder):
        for name, cols in NEW_TABLES.items():
            meta = {"file": name + ".dbc", "primaryKeys": ["id"],
                    "sortOrder": [{"name": "id", "direction": "ASC"}],
                    "fields": [{"name": c, "type": k} for c, k in cols], "tableName": name.lower()}
            path = os.path.join(folder, name.lower() + ".meta.json")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(meta, f, indent=2)
                f.write("\n")
            print(path)

    # ---- skill --------------------------------------------------------------------------------------------------
    def skill(self):
        sl = self.c("SkillLine").get(SKILL)
        self.free("SkillLine", [SKILL], "Archaeology")
        names = self.c("SkillLine")
        self.skill_icon = sl[5]
        self.skill_row = [SKILL, sl[1], 0, names.s(sl[3]), LOC_FLAGS, names.s(sl[4]), LOC_FLAGS, sl[5], LOC_FLAGS,
                          sl[7]]              # its icon is set by spells()
        sr = [r for r in self.c("SkillRaceClassInfo").records if r[1] == SKILL][0]
        self.free("SkillRaceClassInfo", [sr[0]], "Archaeology")
        self.write("skillraceclassinfo", insert(
            "skillraceclassinfo", ["id", "skill_id", "race_mask", "race_mask_2", "race_mask_3", "race_mask_4",
                                   "class_mask", "flags", "min_level", "skill_tier_id", "skill_cost_id"],
            [[sr[0], SKILL, ALL_RACES, ALL_RACES, ALL_RACES, ALL_RACES, ALL_CLASSES, sr[4], sr[6], sr[7], sr[8]]],
            "Archaeology for every race and class"))
        tier = self.c("SkillTiers").get(SKILL_TIER)
        self.free("SkillTiers", [SKILL_TIER], "Archaeology")
        self.write("skilltiers", insert(
            "skilltiers", ["id"] + ["cost_%d" % i for i in range(1, 17)] + ["value_%d" % i for i in range(1, 17)],
            [list(tier)], "Archaeology's ranks: 75 .. 525"))
        keep = set(RANKS + [SURVEY] + self.solves)
        sla = [r for r in self.c("SkillLineAbility").records if r[1] == SKILL and r[2] in keep]
        missing = keep - {r[2] for r in sla}
        if missing:
            raise SystemExit("no SkillLineAbility row for spells %s" % sorted(missing))
        self.free("SkillLineAbility", [r[0] for r in sla], "Archaeology")
        # 4.0.6a field 12 is the solve's skill-ups (5 or 15) and 13 a unique bit; 3.3.5a has character points there
        self.write("skilllineability", insert(
            "skilllineability", ["id", "skill_line", "spell_id", "required_races", "required_races_2",
                                 "required_races_3", "required_races_4", "required_classes", "excluded_races",
                                 "excluded_classes", "min_skill_value", "spell_parent_id", "acquire_method",
                                 "skill_grey_level", "skill_yellow_level", "character_points_1",
                                 "character_points_2"],
            [[r[0], SKILL, r[2], 0, 0, 0, 0, 0, 0, 0, r[7], r[8], r[9], r[10], r[11], 0, 0] for r in sla],
            "the Archaeology ranks, Survey and the solve spells"))
        self.spell_ids = sorted(keep | set(TRAINER_SPELLS))   # the trainer's learn spells: no SkillLineAbility row

    # ---- spells ---------------------------------------------------------------------------------------------------
    def spells(self, out):
        self.free("Spell", self.spell_ids, "Archaeology")
        # the visuals are new (Survey 19438, solving 19444) but use old kits Cataclysm reworked: keep stock's
        ns = argparse.Namespace(effect_name=[], no_sound=[], sound_map=[], sound_ext=None,
                                skip_kit=list(dbc(self.a.stock, "SpellVisualKit").rows),
                                skip_visual=[LEARN_VISUAL])
        port = c406.Port(self.a.cata, self.a.stock, ns)
        port.spells(self.spell_ids)
        spells = {k: c for k, (c, _) in port.out["spell"].items()}
        for k, c in spells.items():              # Cataclysm's learn visual is another one in stock: none
            if LEARN_VISUAL in (c["spell_visual_1"], c["spell_visual_2"]):
                assert k in TRAINER_SPELLS and c["spell_visual_2"] == 0, k
                c["spell_visual_1"] = 0
        # 4.x's effect 105 is Survey; in 3.3.5a it summons a gameobject (slot 2). The server script does the survey
        assert spells[SURVEY]["effect_1"] == 105
        spells[SURVEY]["effect_1"], spells[SURVEY]["effect_misc_value_a_1"] = 3, 0
        icon = self.icons({c["spell_icon_id"] for c in spells.values()} | {self.skill_icon})
        for c in spells.values():
            c["spell_icon_id"] = icon.get(c["spell_icon_id"], 0)
        self.skill_row[7] = icon[self.skill_icon]
        self.write("skillline", insert("skillline", ["id", "category", "cost", "name_enus", "name_flags",
                                                     "desc_enus", "desc_flags", "icon_id", "verb_flags", "can_link"],
                                       [self.skill_row], "Archaeology (secondary skill)"))
        port.write(os.path.join(out, "dbc"), "[%s]_cata" % TAG, "for F-150 by cata_archaeology_port.py")

    def icons(self, cata_ids):
        """Cataclysm SpellIcon id -> id here. Other modpaks use Cataclysm's ids for other icons, so an icon is the
        row here with the same file, or a new one at ICON_BASE and up."""
        si = self.c("SpellIcon")
        here = {}
        for d in (dbc(self.a.stock, "SpellIcon"), dbc(self.a.base_dbc, "SpellIcon", self.a.stock)):
            for r in d.records:
                here.setdefault(d.s(r[1]).lower(), r[0])
        taken, out, new = self.taken("SpellIcon"), {}, []
        for i in sorted(cata_ids - {0}):
            name = si.s(si.get(i)[1])
            if name.lower() in here:
                out[i] = here[name.lower()]
                continue
            out[i] = ICON_BASE + len(new)
            if out[i] in taken:
                raise SystemExit("SpellIcon %d is taken: move ICON_BASE" % out[i])
            new.append([out[i], name])
        if new:
            self.write("spellicon", insert("spellicon", ["id", "name"], new,
                                           "the Cataclysm icons of the skill and its spells (files: WHE-common)"))
        self.icon_files = [n for _, n in new]
        return out

    # ---- currencies and items -------------------------------------------------------------------------------------
    def items(self):
        items = CataItems(self.a.cata, self.a.stock)
        spell, effects = self.c("Spell"), self.c("SpellEffect")
        made = {}
        for e in effects.records:
            if e[c406.EFFECT["spell"]] in self.solves and e[c406.EFFECT["effect"]] == 24:
                made[e[c406.EFFECT["item_type"]]] = e[c406.EFFECT["spell"]]
        keystones = [r[5] for r in self.branches if r[5]]
        ids = sorted(set(made) | set(keystones))
        self.free("Item", ids, "rewards and keystones")
        tmpl = [items.template(i, i) for i in ids]
        for t in tmpl:
            if t["AllowableRace"] not in (-1, 0, 0x7FFFFFFF):          # all of these mean every race
                raise SystemExit("item %d is race-limited (%d): map its mask to config.sql's" % (
                    t["entry"], t["AllowableRace"]))
            t["AllowableRace"] = -1

        cur, cat = self.c("CurrencyTypes"), self.c("CurrencyCategory")
        frags = [r for r in cur.records if r[1] == ARCHAEOLOGY_CATEGORY]
        self.free("CurrencyTypes", [r[0] for r in frags], "fragments")
        self.free("CurrencyCategory", [ARCHAEOLOGY_CATEGORY], "Archaeology")
        self.free("Item", [FRAGMENT_ITEM + r[0] for r in frags], "fragment items")
        self.free("ItemDisplayInfo", [FRAGMENT_ITEM + r[0] for r in frags], "fragment icons")
        name = [cat.s(r[2]) for r in cat.records if r[0] == ARCHAEOLOGY_CATEGORY][0]
        flags = [r[1] for r in cat.records if r[0] == ARCHAEOLOGY_CATEGORY][0]
        self.write("currencycategory", insert("currencycategory", ["id", "flags", "name_enus", "name_flags"],
                                              [[ARCHAEOLOGY_CATEGORY, flags, name, LOC_FLAGS]], "Archaeology"))
        self.write("currencytypes", insert(
            "currencytypes", ["id", "item", "category", "bit_index"],
            [[r[0], FRAGMENT_ITEM + r[0], ARCHAEOLOGY_CATEGORY, FIRST_CURRENCY_BIT + i] for i, r in enumerate(frags)],
            "the fragment currencies, each an item in the currency bag; bits after stock's"))
        display = []
        for r in frags:
            row = dict.fromkeys(DISPLAY_COLUMNS, 0)
            row.update({k: "" for k in DISPLAY_COLUMNS if k.endswith(("model", "texture")) or k.startswith("icon")})
            row.update(id=FRAGMENT_ITEM + r[0], icon_1=cur.s(r[3]))
            display.append(list(row.values()))
            t = dict.fromkeys(ITEM_TEMPLATE_COLUMNS, 0)
            t.update({"entry": FRAGMENT_ITEM + r[0], "class": 10, "SoundOverrideSubclass": -1, "name": cur.s(r[2]),
                      "displayid": FRAGMENT_ITEM + r[0], "Quality": 1, "Flags": 2048, "BuyCount": 1,
                      "AllowableClass": -1, "AllowableRace": -1, "stackable": FRAGMENT_CAP, "bonding": 1,
                      "Material": -1, "BagFamily": 8192, "RequiredDisenchantSkill": -1, "ScriptName": "",
                      "description": ""})
            for k in range(1, 6):
                t["spellcooldown_%d" % k] = t["spellcategorycooldown_%d" % k] = -1
            tmpl.append(t)
        self.write("fragment_itemdisplayinfo", insert("itemdisplayinfo", DISPLAY_COLUMNS, display,
                                                      "fragment currency icons"))
        self.write("item_template", insert(
            "item_template", ITEM_TEMPLATE_COLUMNS, [[t[c] for c in ITEM_TEMPLATE_COLUMNS] for t in tmpl],
            "solve rewards and keystones (Cataclysm items, cata_items.py) and the fragment currency items",
            key="entry"), os.path.join("sql", "db-world", "base"))
        self.write("item", insert(
            "item", "id class subclass sound_override_subclass material display_id inventory_type sheath".split(),
            [[t["entry"], t["class"], t["subclass"], t["SoundOverrideSubclass"], t["Material"], t["displayid"],
              t["InventoryType"], t["sheath"]] for t in tmpl], "Item.dbc rows of the items above"))
        self.items = items                       # trainers() adds the displays of their gear; item_displays() writes
        self.item_spells = sorted(items.spells_used)
        self.notes.append("%d items (%d solve rewards, %d keystones), %d fragment items" % (
            len(ids) + len(frags), len(made), len(keystones), len(frags)))

    # ---- server side ----------------------------------------------------------------------------------------------
    def server(self):
        """The core's archaeology_* tables (azerothcore-wotlk-256-bit Skills/Archaeology.h) from the 4.3.4 TDB's
        archaeology_sites / archaeology_projects and the DBCs, the find chests and survey tools with their loot and
        displays, and Survey's script."""
        tdb = {"archaeology_sites": [], "archaeology_projects": [], "gameobject_template": []}
        with open(self.a.tdb, encoding="utf-8", errors="replace") as f:
            for line in f:
                for table in tdb:
                    if line.startswith("INSERT INTO `%s` VALUES" % table):
                        tdb[table] += re.findall(r"\((\d+),((?:'(?:[^'\\]|\\.)*'|[^()'])*)\)", line)
        tdb_sites = {int(k): [int(v) for v in rest.split(",")] for k, rest in tdb["archaeology_sites"]}
        tdb_projects = {int(k): [int(v) for v in rest.split(",")] for k, rest in tdb["archaeology_projects"]}
        tdb_objects = {int(k): rest for k, rest in tdb["gameobject_template"] if int(k) in FIND_OBJECTS.values()
                       or int(k) in SURVEY_TOOLS}
        object_branch = {o: b for b, o in FIND_OBJECTS.items()}

        branches = [r for r in self.branches if r[0] in FIND_OBJECTS]
        if len(branches) != len(self.branches):
            raise SystemExit("branches without a find object: %s" % sorted({r[0] for r in self.branches} - set(FIND_OBJECTS)))
        rows_b = [[r[0], FRAGMENT_ITEM + r[3], r[5], FIND_OBJECTS[r[0]]] for r in branches]
        rows_p = [[r[0], r[4], r[3], tdb_projects.get(r[0], [0, 0, 0])[2], r[8], r[6], r[5]] for r in self.projects]
        t = {n: self.c(n) for n in ("ResearchSite", "QuestPOIPoint")}
        shaped = {r[3] for r in t["QuestPOIPoint"].records}
        rows_s, rows_pt, unused = [], [], []
        for r in t["ResearchSite"].records:
            if r[2] not in shaped:
                continue
            if r[0] not in tdb_sites:
                unused.append("%d %s" % (r[0], t["ResearchSite"].s(r[3])))
                continue
            _, _, req_skill, min_level, obj = tdb_sites[r[0]]
            rows_s.append([r[0], r[1], req_skill, min_level, object_branch[obj]])
            points = sorted(p for p in t["QuestPOIPoint"].records if p[3] == r[2])
            rows_pt += [[r[0], i, p[1], p[2]] for i, p in enumerate(points)]
        self.notes.append("dig sites Cataclysm never used (not in the 4.3.4 TDB), left out of archaeology_sites: "
                          + ", ".join(unused))

        sql = ["-- Archaeology's server data, generated by tools/races/cata_archaeology_port.py: change the script, "
               "not this file.\n-- The core creates these tables too (data/sql/updates); they are created here as "
               "well because the world SQL runs before the worldserver's first start.\n"]
        for table, cols in SERVER_TABLES.items():
            sql.append("CREATE TABLE IF NOT EXISTS `%s` (%s, PRIMARY KEY (%s)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;\n"
                       % (table, ", ".join("`%s` %s" % c for c in cols[0]), ", ".join("`%s`" % k for k in cols[1])))
        sql.append("DELETE FROM `archaeology_site_points`;\nDELETE FROM `archaeology_sites`;\n"
                   "DELETE FROM `archaeology_projects`;\nDELETE FROM `archaeology_branches`;\n")
        for table, rows, comment in (
                ("archaeology_branches", rows_b, "the races: fragment item, keystone, find chest"),
                ("archaeology_projects", rows_p, "the artifacts: rarity, skill, fragments, keystone sockets, solve spell"),
                ("archaeology_sites", rows_s, "the dig sites (4.3.4 TDB: skill, level, race)"),
                ("archaeology_site_points", rows_pt, "their outlines (QuestPOIPoint)")):
            cols = [c for c, _ in SERVER_TABLES[table][0]]
            sql.append("-- %s\nINSERT INTO `%s` (%s) VALUES\n%s;\n" % (comment, table, ", ".join("`%s`" % c for c in cols),
                       ",\n".join("  (" + ", ".join(str(v) for v in r) + ")" for r in rows)))

        # the find chests and the survey tools, with Cataclysm's displays. 3.3.5a has no Archaeology lock type (22), so
        # the finds get FIND_LOCK, a stock Open lock: clicking casts Opening, which loots (AzerothCore's GameObject::Use
        # doesn't open a chest without a lock); the core lets only the surveyor loot it
        go_rows, loot, displays = [], [], []
        disp = self.c("GameObjectDisplayInfo")
        branch_by_id = {r[0]: r for r in branches}
        for entry in sorted(tdb_objects):
            vals = [v.strip() for v in re.findall(r"'(?:[^'\\]|\\.)*'|[^,]+", tdb_objects[entry])]
            gtype, display, size = int(vals[0]), int(vals[1]), float(vals[6])
            name = vals[2][1:-1].replace("\\'", "'")
            data = [0] * 24
            if entry in object_branch:
                data[0], data[1], data[3] = FIND_LOCK, entry, 1    # lock, loot id, consumable
                b = branch_by_id[object_branch[entry]]
                loot.append([entry, FRAGMENT_ITEM + b[3], 0, 100, 0, 1, 0, 4, 9, "'fragments'"])
                if b[5]:
                    loot.append([entry, b[5], 0, 4, 0, 1, 0, 1, 1, "'keystone'"])
            go_rows.append([entry, gtype, display, name, "", "", "", size] + data + ["", "", 0])
            r = disp.get(display)
            displays.append([display, disp.s(r[1])] + list(r[2:12]) + [c406.f32(v) for v in r[12:18]] + [0])
        self.free("GameObjectDisplayInfo", [d[0] for d in displays], "survey tools and finds")
        self.model_files = sorted({d[1] for d in displays})
        go_cols = ["entry", "type", "displayId", "name", "IconName", "castBarCaption", "unk1", "size"] + \
            ["Data%d" % i for i in range(24)] + ["AIName", "ScriptName", "VerifiedBuild"]
        sql.append(insert("gameobject_template", go_cols, go_rows, "the find chests and survey tools", key="entry"))
        sql.append("-- fragments 4-9 (the 4.3.4 TDB), a keystone 4%% of the time\nDELETE FROM `gameobject_loot_template` "
                   "WHERE `Entry` IN %s;\nINSERT INTO `gameobject_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, "
                   "`QuestRequired`, `LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n%s;\n" % (
                       in_list(FIND_OBJECTS.values()),
                       ",\n".join("  (" + ", ".join(str(v) for v in r) + ")" for r in loot)))
        sql.append("-- Survey (its effect is a dummy here): azerothcore-wotlk-256-bit's spell_generic.cpp\n"
                   "DELETE FROM `spell_script_names` WHERE `spell_id` = %d;\nINSERT INTO `spell_script_names` "
                   "(`spell_id`, `ScriptName`) VALUES (%d, 'spell_archaeology_survey');\n" % (SURVEY, SURVEY))
        self.write("archaeology", "\n".join(sql), os.path.join("sql", "db-world", "base"))
        self.write("gameobjectdisplayinfo", insert(
            "gameobjectdisplayinfo", ["id", "model_name"] + ["sound_%d" % i for i in range(1, 11)] +
            ["geo_box_min_x", "geo_box_min_y", "geo_box_min_z", "geo_box_max_x", "geo_box_max_y", "geo_box_max_z",
             "object_effect_package_id"], displays, "the survey tools and finds (models: WHE-common)"))
        self.notes.append("%d branches, %d projects, %d dig sites (%d outline points), %d objects" % (
            len(rows_b), len(rows_p), len(rows_s), len(rows_pt), len(go_rows)))

    def item_displays(self):
        if self.items.added:
            self.write("cata_itemdisplayinfo", insert("itemdisplayinfo", DISPLAY_COLUMNS,
                                                      [list(row.values()) for _, row in self.items.display_rows()],
                                                      "Cataclysm item displays the rewards and trainers' looks use"))
        self.item_icons = sorted({row["icon_1"] for _, row in self.items.display_rows()} - {""})

    # ---- trainers -----------------------------------------------------------------------------------------------
    def trainers(self):
        """Cataclysm's archaeology trainers (trainer 373) with their gossip, looks and spawns, from the 4.3.4 TDB.
        Their npc_text rows are in AzerothCore's world already (same ids and text)."""
        want = ("creature_template", "creature", "creature_template_addon", "creature_equip_template",
                "creature_model_info", "creature_trainer", "gossip_menu", "gossip_menu_option", "trainer",
                "trainer_spell")
        tdb = {t: [] for t in want}
        tup = re.compile(r"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)")
        with open(self.a.tdb, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"INSERT INTO `(\w+)` VALUES ", line)
                if m and m.group(1) in tdb:
                    tdb[m.group(1)] += [[v.strip() for v in re.findall(r"'(?:[^'\\]|\\.)*'|[^,]+", t)]
                                        for t in tup.findall(line[m.end():])]
        num = lambda v: float(v) if "." in v or "e" in v.lower() else int(v)
        text = lambda v: v[1:-1].replace("\\'", "'") if v.startswith("'") else ""
        entries = sorted({int(r[0]) for r in tdb["creature_trainer"] if int(r[1]) == TRAINER} - SKIP_TRAINERS)
        tmpl = {int(r[0]): r for r in tdb["creature_template"] if int(r[0]) in entries}
        menus = {int(tmpl[e][14]) for e in entries} - {0}

        trainer = [r for r in tdb["trainer"] if int(r[0]) == TRAINER][0]
        spells = [r for r in tdb["trainer_spell"] if int(r[0]) == TRAINER]
        if sorted(int(r[1]) for r in spells) != sorted(TRAINER_SPELLS):
            raise SystemExit("trainer %d teaches %s, not TRAINER_SPELLS" % (TRAINER, [r[1] for r in spells]))
        sql = ["-- Cataclysm's archaeology trainers (4.3.4 TDB trainer %d), generated by "
               "tools/races/cata_archaeology_port.py: change the script, not this file.\n" % TRAINER]
        sql.append(insert("trainer", ["Id", "Type", "Requirement", "Greeting", "VerifiedBuild"],
                          [[TRAINER, int(trainer[1]), int(trainer[2]), text(trainer[3]), 0]], "the trainer", key="Id"))
        sql.append(insert("trainer_spell", ["TrainerId", "SpellId", "MoneyCost", "ReqSkillLine", "ReqSkillRank",
                                            "ReqAbility1", "ReqAbility2", "ReqAbility3", "ReqLevel", "VerifiedBuild"],
                          [[int(v) for v in r[:9]] + [0] for r in spells], "the learn spells of the seven ranks",
                          key="TrainerId"))

        rows, models, addon, equip, ctrain, spawns = [], [], [], [], [], []
        displays = set()
        for e in entries:
            r = tmpl[e]
            faction = TRAINER_FACTION.get(int(r[19]), int(r[19]))
            rows.append([e, text(r[10]), text(r[12]) or None, text(r[13]) or None, int(r[14]), int(r[15]), int(r[16]),
                         faction, int(r[20]), float(r[21]), float(r[22]), int(r[30]) or 1,
                         int(r[31]), int(r[32]), int(r[38]), "", 0])
            for i, d in enumerate(int(v) for v in r[6:10] if int(v)):
                models.append([e, i, d, float(r[23]) or 1, 1, 0])
                displays.add(d)
            ctrain.append([e, TRAINER])
        for r in tdb["creature_template_addon"]:
            if int(r[0]) in entries:
                addon.append([int(r[0]), 0, int(r[3]), int(r[4]), int(r[5]), int(r[6]), 0, text(r[11])])
        for r in tdb["creature_equip_template"]:
            if int(r[0]) in entries:
                equip.append([int(v) for v in r[:5]] + [0])
        placed = set()
        for r in tdb["creature"]:
            e = int(r[1])
            if e not in entries:
                continue
            if e in placed:
                raise SystemExit("trainer %d is spawned twice in the TDB" % e)
            placed.add(e)
            m, x, y, z, o = TRAINER_SPOTS.get(e, (int(r[2]), num(r[13]), num(r[14]), num(r[15]), num(r[16])))
            gear = 1 if any(q[0] == e for q in equip) else 0
            spawns.append([TRAINER_GUID + len(spawns), e, m, 0, 0, 1, 1, gear, x, y, z, o, 300, 0, 0, 1, 0, 0, 0, 0, 0,
                           "", 0, 1, "[gen F-150 archaeology trainer]"])
        info = {int(r[0]): r for r in tdb["creature_model_info"]}
        model_info = [[d, float(info[d][1]), float(info[d][2]), int(info[d][3]), 0, 0] for d in sorted(displays)
                      if d in info]

        tc = "entry name subname IconName gossip_menu_id minlevel maxlevel faction npcflag speed_walk speed_run " \
             "unit_class unit_flags unit_flags2 type AIName VerifiedBuild".split()
        sql.append(insert("creature_template", tc, rows, "the trainers", key="entry"))
        sql.append(insert("creature_template_model", "CreatureID Idx CreatureDisplayID DisplayScale Probability "
                          "VerifiedBuild".split(), models, "their looks", key="CreatureID"))
        sql.append(insert("creature_model_info", "DisplayID BoundingRadius CombatReach Gender DisplayID_Other_Gender "
                          "VerifiedBuild".split(), model_info, "the looks' sizes", key="DisplayID"))
        sql.append(insert("creature_template_addon", "entry path_id mount bytes1 bytes2 emote visibilityDistanceType "
                          "auras".split(), addon, "stance and auras", key="entry"))
        sql.append(insert("creature_equip_template", "CreatureID ID ItemID1 ItemID2 ItemID3 VerifiedBuild".split(),
                          equip, "their gear", key="CreatureID"))
        sql.append(insert("creature_default_trainer", ["CreatureId", "TrainerId"], ctrain, "each teaches trainer %d"
                          % TRAINER, key="CreatureId"))
        sql.append(insert("creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x "
                          "position_y position_z orientation spawntimesecs wander_distance currentwaypoint curhealth "
                          "curmana MovementType npcflag unit_flags dynamicflags ScriptName VerifiedBuild CreateObject "
                          "Comment".split(), spawns, "one in each capital (Cataclysm's spots, except TRAINER_SPOTS)",
                          key="guid"))
        gm = [[int(r[0]), int(r[1])] for r in tdb["gossip_menu"] if int(r[0]) in menus]
        sql.append("-- their menus (the npc_text rows are AzerothCore's)\nDELETE FROM `gossip_menu` WHERE `MenuID` IN "
                   "%s;\nINSERT INTO `gossip_menu` (`MenuID`, `TextID`) VALUES\n%s;\n" % (
                       in_list(menus), ",\n".join("  (%d, %d)" % (a, b) for a, b in gm)))
        go = []
        for r in tdb["gossip_menu_option"]:
            if int(r[0]) in menus and int(r[5]) == 5:            # the train option (12850's vendor is Faena's)
                go.append([int(r[0]), int(r[1]), int(r[2]), text(r[3]), 0, 5, 16, 0, 0, 0, 0, "", 0])
        sql.append("DELETE FROM `gossip_menu_option` WHERE `MenuID` IN %s;\nINSERT INTO `gossip_menu_option` "
                   "(`MenuID`, `OptionID`, `OptionIcon`, `OptionText`, `OptionBroadcastTextID`, `OptionType`, "
                   "`OptionNpcFlag`, `ActionMenuID`, `ActionPoiID`, `BoxCoded`, `BoxMoney`, `BoxText`, "
                   "`BoxBroadcastTextID`) VALUES\n%s;\n" % (
                       in_list(menus), ",\n".join("  (" + ", ".join(sql_value(v) for v in o) + ")" for o in go)))
        sql.append(self.guards({s[1]: (s[8], s[9]) for s in spawns}))
        sql.append(self.quel_thalas(spawns))
        self.write("archaeology_trainers", "\n".join(sql), os.path.join("sql", "db-world", "base"))
        self.trainer_displays(displays)
        self.notes.append("%d trainers (%s), %d spawns; skipped %s" % (
            len(rows), ", ".join(r[1] for r in rows), len(spawns), sorted(SKIP_TRAINERS)))

    def guards(self, spots):
        """The city guards' Archaeology option (GUARDS): a map point on the trainer's spawn and a follow-up text."""
        texts, follow, pois, options = [], [], [], []
        for i, (guard_menus, trainer, menu, text, name) in enumerate(GUARDS):
            if isinstance(text, str):
                texts.append([GUARD_IDS + len(texts), text, text, 1])
                text = texts[-1][0]
            menu = menu or GUARD_IDS
            x, y = spots[trainer]
            follow.append([menu, text])
            pois.append([GUARD_IDS + i, x, y, 7, 99, 0, name])
            options += [[m, GUARD_OPTION, 0, "Archaeology", 0, 1, 1, menu, GUARD_IDS + i, 0, 0, "", 0]
                        for m in guard_menus]
        assert len({o[0] for o in options}) == len(options) and len({f[0] for f in follow}) == len(follow)
        sql = ["-- the city guards' Archaeology option (GUARDS): it marks the trainer on the map"]
        sql.append(insert("npc_text", "ID text0_0 text0_1 Probability0".split(), texts,
                          "our texts, where Cataclysm's names another spot or trainer", key="ID"))
        sql.append(insert("gossip_menu", ["MenuID", "TextID"], follow, "the follow-up menus", key="MenuID"))
        sql.append(insert("points_of_interest", "ID PositionX PositionY Icon Flags Importance Name".split(), pois, "the map points, on the trainers' spawns", key="ID"))
        sql.append("DELETE FROM `gossip_menu_option` WHERE `OptionID` = %d AND `MenuID` IN %s;\n" % (
            GUARD_OPTION, in_list(o[0] for o in options)) + "INSERT INTO `gossip_menu_option` (`MenuID`, `OptionID`, "
            "`OptionIcon`, `OptionText`, `OptionBroadcastTextID`, `OptionType`, `OptionNpcFlag`, `ActionMenuID`, "
            "`ActionPoiID`, `BoxCoded`, `BoxMoney`, `BoxText`, `BoxBroadcastTextID`) VALUES\n%s;\n" % ",\n".join(
                "  (" + ", ".join(sql_value(v) for v in o) + ")" for o in options))
        self.notes.append("guard Archaeology option in %d menus of %d cities" % (len(options), len(GUARDS)))
        return "\n".join(sql)

    def quel_thalas(self, spawns):
        """Follow Open Azeroth's Quel'Thalas move (QUEL_THALAS) for our spawns and map points there, when it's on."""
        x0, x1, y0, y1 = QUEL_THALAS
        inside = lambda x, y: x0 <= x <= x1 and y0 <= y <= y1
        guids = [s[0] for s in spawns if s[2] == 530 and inside(s[8], s[9])]
        pois = [GUARD_IDS + i for i, g in enumerate(GUARDS) if any(
            s[1] == g[1] and s[2] == 530 and inside(s[8], s[9]) for s in spawns)]
        assert guids and pois, "nothing of ours in Quel'Thalas: drop quel_thalas()"
        shift = "%s = %s - %.5f, %s = %s + %.5f" % ("%s", "%s", QUEL_THALAS_SHIFT, "%s", "%s", QUEL_THALAS_SHIFT)
        return ("-- Open Azeroth (F-010) has moved Quel'Thalas to Eastern Kingdoms before this loads: follow it\n"
                "SET @quel_thalas_moved = (SELECT COUNT(*) FROM `game_tele` WHERE `name` = 'SilvermoonCity' AND "
                "`map` = 0);\nUPDATE `creature` SET `map` = 0, %s WHERE `guid` IN %s AND `map` = 530 AND "
                "@quel_thalas_moved > 0;\nUPDATE `points_of_interest` SET %s WHERE `ID` IN %s AND "
                "@quel_thalas_moved > 0;\n" % (
                    shift % ("`position_x`", "`position_x`", "`position_y`", "`position_y`"), in_list(guids),
                    shift % ("`PositionX`", "`PositionX`", "`PositionY`", "`PositionY`"), in_list(pois)))

    def trainer_displays(self, ids):
        """CreatureDisplayInfo / -Extra rows of the trainers' looks (stock models, Cataclysm's baked NPC skins)."""
        cd, ce = self.c("CreatureDisplayInfo"), self.c("CreatureDisplayInfoExtra")
        self.free("CreatureDisplayInfo", ids, "trainer looks")
        disp, extra, self.bakes = [], [], []
        for d in sorted(ids):
            r = cd.get(d)
            if r[1] not in self.taken("CreatureModelData"):
                raise SystemExit("display %d: model %d isn't in stock" % (d, r[1]))
            disp.append([d, r[1], 0, r[3], c406.f32(r[4]), r[5], cd.s(r[6]), cd.s(r[7]), cd.s(r[8]), cd.s(r[9]),
                         r[10], r[11], r[12], r[13], r[14], 0])
            if r[3]:
                x = ce.get(r[3])
                gear = [self.items.display_id(v) if v > 0 else 0 for v in x[8:19]]
                extra.append([r[3]] + list(x[1:8]) + gear + [x[19], ce.s(x[20])])
                self.bakes.append(ce.s(x[20]))
        self.free("CreatureDisplayInfoExtra", [x[0] for x in extra], "trainer looks")
        self.write("trainer_creaturedisplayinfo", insert(
            "creaturedisplayinfo", "id model_id sound_id extended_display_info_id creature_model_scale "
            "creature_model_alpha texture_variation_1 texture_variation_2 texture_variation_3 portrait_texture_name "
            "blood_level blood_id npc_sound_id praticle_color_id creature_geoset_data obj_effect_package_id".split(),
            disp, "the archaeology trainers' looks (4.0.6a)"))
        self.write("trainer_creaturedisplayinfoextra", insert(
            "creaturedisplayinfoextra", "id race gender skin_color face_type hair_style hair_color facial_hair helm_id "
            "shoulders_id shirt_id chest_id belt_id legs_id boots_id wrists_id gloves_id tabard_id cape_id can_equip "
            "texture".split(), extra, "their NPC looks; the bakes are Textures\\BakedNpcTextures\\<texture> "
            "(WHE-common modpaks/F-150_archaeology)"))

    def save(self, out):
        for rel, text in sorted(self.files.items()):
            path = os.path.join(out, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modpak")
    p.add_argument("--cata", default=CATA_DBC)
    p.add_argument("--stock", default=STOCK_DBC)
    p.add_argument("--base-dbc", default=BASE_DBC)
    p.add_argument("--dbctool-meta")
    p.add_argument("--tdb", default=TDB, help="the 4.3.4 TDB world dump (archaeology_sites, _projects, objects)")
    a = p.parse_args()
    port = Port(a)
    port.research()
    if a.dbctool_meta:
        port.metas(a.dbctool_meta)
    port.skill()
    port.spells(a.modpak)
    port.items()
    port.server()
    port.trainers()
    port.item_displays()
    port.save(a.modpak)
    for n in port.notes:
        print(n)
    print("new SpellIcon rows:", len(port.icon_files), "(icon files: WHE-common patch-A.MPQ/Interface/Icons)")
    print("object models (WHE-common patch-A.MPQ):", ", ".join(port.model_files))
    print("trainer bakes (WHE-common modpaks/F-150_archaeology/Textures/BakedNpcTextures):", ", ".join(port.bakes))
    if port.item_spells:
        print("reward item spells not ported (mounts, pets, toys):", port.item_spells)


if __name__ == "__main__":
    main()
