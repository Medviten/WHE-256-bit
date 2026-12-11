#!/usr/bin/env python3
"""Populate a Legion map with LegionCore-Reforged's creatures, objects and gathering nodes: the Broken Isles (F-146,
map 1220) or Argus (F-159, map 1669), with their settings in MAPS.

  python -I -X utf8 legion_world_port.py LC_WORLD_DIR CSV_DIR MODPAK [--cache PICKLE] [--map 1220|1669]
                                         [--tdb PICKLE]

LC_WORLD_DIR is LegionCore-Reforged's sql/base/world (world_database_0*.sql, Legion 7.3.5's full world: TrinityCore's
retail TDB has 867 creatures here and no gathering nodes); --cache keeps the tables read in a pickle. CSV_DIR holds
wago.tools' 12.1.5.70961 exports retail_world_port.py reads (displays, models, factions, items). Writes
MODPAK/sql/db-world/base/zz_[AUTO,TAG]_world_*.sql, MODPAK/sql/db-world/extra/[TAG]_retail_*.sql, MODPAK/dbc/[TAG]_world_*.sql
and MODPAK/wi_assets.txt (models and icons for tools/models/mop_assets.py). Rerun after changing it; it replaces only
its own files. Built on retail_world_port.py (Exile's Reach): its displays, factions and items. --tdb is the pickle of
TrinityCore's retail TDB tables (retail_world_port.py's cache): LegionCore's names of 7.3's creatures (Argus) are
machine translations, so names and titles come from TDB's creature_template and gameobject_template where it has them.

- spawns: those retail shows everyone (no PhaseId), outside the order halls (Acherus, the Dreamgrove); trigger and
  helper creatures (flags_extra 0x80, bunnies, stalkers, credits) left out. Scripts (SmartAI, ScriptName), gossip,
  quests, trainers, vendors' wares, flight masters, equipment and creature loot are not ported (money is)
- levels: Legion's zones scale 98-110; here each zone gets a Northrend band in Legion's zone order (zone_levels),
  110 and below becoming the band, 111+ one level above the band per level (to 83). Critters and levels under 60
  keep theirs. extra/[TAG]_retail_levels.sql puts LegionCore's levels back
- gathering nodes (nodes): the Legion herbs and ores as 3.3.5a chests with a Northrend node's lock, mirroring
  Northrend's skill ladder (Aethril = Goldclover 350 .. Felslate Seam = Titanium 450; Argus's at its top), dropping
  Legion's materials (retail's items, icon-only displays; a Fel-Encrusted Herb one of the Broken Isles' herbs) and a
  bonus at 4% (Blood of Sargeras; Primal Sargerite on Argus). extra/[TAG]_retail_skills.sql puts retail's
  locks back (29 herbalism / 38 mining, any skill, the same rows as stock's)
- other objects: props, chairs, mailboxes and spell focuses (anvils, forges) 3.3.5a knows; the rest left out
"""
import argparse, collections, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import retail_world_port as rwp  # noqa: E402
from retail_world_port import n, table  # noqa: E402
from cata_gilneas_port import insert, in_list, go_rotation  # noqa: E402
from mop_wandering_isle_port import dbc_ids, taken, base_ids, config_range  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402

TABLES = ("creature", "gameobject", "creature_template", "creature_template_wdb", "gameobject_template",
          "creature_addon", "creature_template_addon", "creature_model_info", "waypoint_data",
          "gameobject_loot_template")
rwp.FALLBACK_DISPLAYS = {}
# per map: tag, name, client patch, id bases (creature/object guids, waypoint paths, displays, object displays, entries
# renumbered off retail ids a custom modpak uses), zones left out, zone -> Northrend level band, the band of spawns
# without a listed zone, gathering nodes (entry: (stock lock, its skill, material or materials (one of them), min,
# max)), the ores among them, the bonus material (4%)
LEGION_HERBS = (124101, 124102, 124103, 124104, 124105)   # Aethril, Dreamleaf, Foxflower, Fjarnskaggl, Starlight Rose
MAPS = {
    1220: dict(tag="F-146", name="Broken Isles", patch="patch-BrokenIsles.MPQ",
               guid=14600001, path=14600000, display=1460000, go_display=146000, remap=14600000,
               skip_zones={7679, 7846},          # Acherus: The Ebon Hold, the Dreamgrove (order halls)
               zone_levels={7334: (68, 72), 7578: (68, 72),                  # Azsuna, Eye of Azshara
                            7558: (71, 75), 7503: (74, 77), 7541: (76, 78),  # Val'sharah, Highmountain, Stormheim
                            7637: (78, 80), 7543: (80, 80), 7502: (80, 80)},  # Suramar, Broken Shore, Dalaran
               default_levels=(78, 80),          # the Great Sea's islands and ships, spawns without a zone
               nodes={241726: (1800, 350, 123918, 1, 2),     # Leystone Deposit = Cobalt Deposit
                      245324: (1782, 375, 123918, 2, 4),     # Rich Leystone Deposit = Rich Cobalt Deposit
                      253280: (1782, 375, 123918, 4, 6),     # Leystone Seam
                      241743: (1783, 400, 123919, 1, 2),     # Felslate Deposit = Saronite Deposit
                      245325: (1784, 425, 123919, 2, 4),     # Rich Felslate Deposit = Rich Saronite Deposit
                      255344: (1785, 450, 123919, 4, 6),     # Felslate Seam = Titanium Vein
                      244774: (1644, 350, 124101, 1, 3),     # Aethril = Goldclover
                      244775: (1646, 375, 124102, 1, 3),     # Dreamleaf = Tiger Lily
                      244776: (1646, 375, 124102, 1, 3),
                      241641: (1787, 385, 124103, 1, 3),     # Foxflower = Talandra's Rose
                      244777: (1788, 400, 124104, 1, 3),     # Fjarnskaggl = Adder's Tongue
                      244778: (1789, 425, 124105, 1, 3),     # Starlight Rose = Lichbloom
                      247608: (1790, 435, 124105, 2, 4)},    # Flourishing Starlight Rose = Icethorn
               ores={241726, 245324, 253280, 241743, 245325, 255344},
               bonus=(124124, "Blood of Sargeras")),
    1669: dict(tag="F-159", name="Argus", patch="patch-Argus.MPQ",
               guid=15900001, path=15900000, display=1590000, go_display=159000, remap=15900000,
               skip_zones=set(),
               # Krokuun, Eredath (Mac'Aree), Antoran Wastes: after the Broken Shore, Northrend's top as Icecrown
               zone_levels={8574: (80, 80), 8701: (80, 80), 8899: (80, 80)},
               default_levels=(80, 80),
               nodes={272768: (1785, 450, 151564, 1, 3),     # Empyrium Deposit = Titanium Vein
                      272778: (1785, 450, 151564, 2, 4),     # Rich Empyrium Deposit
                      272780: (1785, 450, 151564, 4, 6),     # Empyrium Seam
                      272782: (1792, 450, 151565, 1, 3),     # Astral Glory = Frost Lotus
                      273052: (1790, 435, LEGION_HERBS, 1, 3),   # Fel-Encrusted Herb = Icethorn: a Legion herb
                      273053: (1790, 435, LEGION_HERBS, 2, 5)},  # Fel-Encrusted Herb Cluster
               ores={272768, 272778, 272780},
               bonus=(151568, "Primal Sargerite")),
}
# whole words: "Invisible Stalker" is a helper, a Hillstalker Worg or a Voidstalker Runt isn't
HELPER = re.compile(r"\b(bunny|stalker|trigger|credit|controller|dummy|invisible|dnd)\b|\[dnt\]", re.I)
TRIGGER = 0x80
NPCFLAGS = 0x1 | 0x80 | 0x1000 | 0x4000 | 0x8000 | 0x10000 | 0x20000 | 0x200000 | 0x400000   # gossip, vendor, repair,
#                                     spirit healer / guide, innkeeper, banker, auctioneer, stable master
GO_KEEP = {5, 7, 8, 19}             # props, chairs, spell focuses, mailboxes
RETAIL_SOURCED = ("F-133", "F-134", "F-137", "F-158")   # their creatures / objects are retail's under retail's ids
# the Legion maps' creatures / objects are retail's too, but each map's modpak defines its own (either can be enabled
# alone): neither reused nor renumbered
SIBLINGS = tuple(m["tag"] for m in MAPS.values())


def taken_by(table, column, retail):
    """taken() split in two: ids retail-sourced modpaks insert (the same creature: reused), and the rest's."""
    same, other = set(), set()
    for d in sorted(glob.glob(os.path.join(wi.MODPAKS, "F-*"))):
        name = os.path.basename(d)
        if not name.startswith(wi.TAG) and not name.startswith(SIBLINGS):
            (same if name.startswith(retail) else other).update(taken_in(d, table, column))
    return same, other


def taken_in(modpak, table, column):
    out = set()
    for path in glob.glob(os.path.join(modpak, "**", "*.sql"), recursive=True):
        text = open(path, encoding="utf8", errors="replace").read()
        if "`%s`" % table not in text:
            continue
        for m in re.finditer(r"INSERT INTO `%s`\s*\(([^)]*)\)\s*VALUES(.*?);\s*$" % table, text, re.S | re.M):
            cols = [c.strip(" `") for c in m.group(1).split(",")]
            if cols and cols[0] == column:
                out |= {int(v) for v in re.findall(r"\(\s*(\d+)\s*,", m.group(2))}
    return out


def materials(item):
    return item if isinstance(item, tuple) else (item,)


def possessive(name):
    return "the %s'" % name if name.endswith("s") else "%s's" % name


class LegionPort(rwp.Port):
    def __init__(self, a):
        self.a, self.files, self.dropped = a, {}, collections.defaultdict(list)
        self.m = m = MAPS[a.map]
        a.tag, a.comment = m["tag"], m["name"]
        if not (a.cache and os.path.exists(a.cache)):
            joined = os.path.join(os.path.dirname(a.cache or "."), "lc_world_all.sql")
            with open(joined, "wb") as out:
                for f in sorted(glob.glob(os.path.join(a.lc_world, "world_database_0*.sql"))):
                    out.write(open(f, "rb").read())
            t = rwp.tdb_tables(joined, a.cache, TABLES)
            os.remove(joined)
        else:
            t = rwp.tdb_tables(None, a.cache, TABLES)
        self.t = t
        self.ct = {n(r["entry"]): r for r in t["creature_template"]}
        self.wdb = {n(r["Entry"]): r for r in t["creature_template_wdb"]}
        self.got = {n(r["entry"]): r for r in t["gameobject_template"]}
        if a.tdb:                                       # retail's names (LegionCore's 7.3 ones are machine translated)
            tdb = rwp.tdb_tables(None, a.tdb, ("creature_template", "gameobject_template"))
            for r in tdb["creature_template"]:
                w = self.wdb.get(n(r["entry"]))
                if w and r["name"]:
                    w["Name1"], w["Title"] = r["name"], r["subname"] or ""
            for r in tdb["gameobject_template"]:
                g = self.got.get(n(r["entry"]))
                if g and r["name"]:
                    g["name"] = r["name"]
        self.stock_creatures = base_ids("creature_template")
        self.stock_gos = base_ids("gameobject_template")
        self.stock_items = base_ids("item_template")
        self.stock_cdisp, self.stock_gdisp = dbc_ids("CreatureDisplayInfo"), dbc_ids("GameObjectDisplayInfo")
        self.stock_sounds, self.stock_ft = dbc_ids("CreatureSoundData"), dbc_ids("FactionTemplate")
        self.stock_spells, self.stock_emotes = dbc_ids("Spell"), dbc_ids("Emotes")
        self.stock_focus = dbc_ids("SpellFocusObject")
        self.cdi, self.cmd = table(a.csv_dir, "CreatureDisplayInfo"), table(a.csv_dir, "CreatureModelData")
        self.cdx = table(a.csv_dir, "CreatureDisplayInfoExtra")
        self.gdi, self.rft = table(a.csv_dir, "GameObjectDisplayInfo"), table(a.csv_dir, "FactionTemplate")
        self.assets, self.quests, self.conditions = set(), set(), []
        self.spawns, self.gspawns = [], []
        for r in t["creature"]:
            if n(r["map"]) != a.map or r["PhaseId"] or n(r["zoneId"]) in m["skip_zones"]:
                continue
            e = n(r["id"])
            c, w = self.ct.get(e), self.wdb.get(e)
            if not c or not w:
                self.dropped["spawns of creatures LegionCore doesn't define"].append(e)
            elif n(c["flags_extra"]) & TRIGGER or HELPER.search(w["Name1"] or ""):
                self.dropped["trigger and helper creatures"].append(e)
            elif not any(n(w["Displayid%d" % i]) for i in range(1, 5)):
                self.dropped["creatures without a display"].append(e)
            else:
                self.spawns.append(r)
        for r in t["gameobject"]:
            if n(r["map"]) != a.map or n(r["zoneId"]) in m["skip_zones"]:
                continue
            e, g = n(r["id"]), self.got.get(n(r["id"]))
            if e in m["nodes"]:                         # nodes whatever their phase (a few are in world events')
                self.gspawns.append(r)
            elif r["PhaseId"]:
                continue
            elif not g or n(g["type"]) not in GO_KEEP:
                self.dropped["objects of other types (quest objects, chests, doors, portals)"].append(
                    "%s type %s" % (e, g and g["type"]))
            elif n(g["type"]) == 8 and n(g["Data0"]) not in self.stock_focus:
                self.dropped["spell focuses 3.3.5a lacks"].append(e)
            else:
                self.gspawns.append(r)
        self.spawns.sort(key=lambda r: n(r["guid"]))
        self.gspawns.sort(key=lambda r: n(r["guid"]))
        self.cguid = {r["guid"]: m["guid"] + i for i, r in enumerate(self.spawns)}
        self.gguid = {r["guid"]: m["guid"] + i for i, r in enumerate(self.gspawns)}
        # retail ids another retail port already defines: the same creature, reused; ids a custom modpak (F-161)
        # gave something else: new entries from the map's remap base
        self.orig, self.reused = {}, collections.defaultdict(list)
        for kind, spawns, tmpl, extra in (("creature_template", self.spawns, self.ct, (self.wdb,)),
                                          ("gameobject_template", self.gspawns, self.got, ())):
            same, other = taken_by(kind, "entry", RETAIL_SOURCED)
            if kind == "creature_template":
                other |= config_range("NextCreatureID")
            remap = {}
            for r in spawns:
                e = n(r["id"])
                if e in other and e not in same:
                    remap.setdefault(e, m["remap"] + len(remap))
                    new = remap[e]
                    r["id"] = str(new)
                    self.orig[new] = e
                    tmpl[new] = tmpl[e]
                    for t2 in extra:
                        t2[new] = t2[e]
                elif e in same:
                    self.reused[kind].append(e)
            if kind == "creature_template":
                self.entries = sorted({n(r["id"]) for r in self.spawns} - self.stock_creatures - same)
            else:
                self.goentries = sorted({n(r["id"]) for r in self.gspawns} - self.stock_gos - same)
            for e in remap:
                self.dropped["%s ids a custom modpak uses (renumbered from %d)" % (kind, m["remap"])].append(e)
        for k, v in self.reused.items():
            self.dropped["%s rows another retail port defines (reused)" % k] += v
        self.wanted_items = {i for x in m["nodes"].values() for i in materials(x[2])} | {m["bonus"][0]}

    def write(self, name, sql, folder="base"):
        if sql:
            self.files[os.path.join("sql", "db-world", folder, "zz_[AUTO,%s]_world_%s.sql" % (self.a.tag, name)
                                    if folder == "base" else "[%s]_retail_%s.sql" % (self.a.tag, name))] = \
                "-- Generated by tools/races/legion_world_port.py: change the script, not this file.\n\n" + sql

    def write_dbc(self, name, data, comment):
        whose = possessive(self.m["name"])
        comment = comment.replace("the island's spawns", "%s spawns" % whose).replace(
            "WHE-common's patch-ER.MPQ", "WHE-common's %s" % self.m["patch"]).replace(
            "the island's objects", "%s objects" % whose).replace("the quest items", "the gathering materials")
        super().write_dbc(name, data, comment)
        key = os.path.join("dbc", "[%s]_world_%s.sql" % (self.a.tag, name))
        if key in self.files:
            self.files[key] = self.files[key].replace("retail_world_port.py", "legion_world_port.py")

    # ---- creatures ------------------------------------------------------------------------------------------------
    def levels(self, e, zones):
        r, w = self.ct[e], self.wdb[e]
        lo, hi = n(r["minlevel"], 1), n(r["maxlevel"], 1)
        if n(w["Type"]) == 8 or hi < 60:                # critters, low-level flavour NPCs
            return lo, hi
        default = self.m["default_levels"]
        bands = [self.m["zone_levels"].get(z, default) for z in zones] or [default]
        blo, bhi = min(b[0] for b in bands), max(b[1] for b in bands)
        if hi <= 110:
            return blo, bhi
        top = min(83, bhi + hi - 110)
        return top, top

    def creatures(self):
        zones = collections.defaultdict(set)
        for r in self.spawns:
            zones[n(r["id"])].add(n(r["zoneId"]))
        models = []
        for e in self.entries:
            w = self.wdb[e]
            models += [(e, i - 1, n(w["Displayid%d" % i])) for i in range(1, 5) if n(w["Displayid%d" % i])]
        disp = self.displays({d for _, _, d in models})
        tmpl, movement, retail = [], [], collections.defaultdict(list)
        for e in self.entries:
            r, w = self.ct[e], self.wdb[e]
            lo, hi = self.levels(e, zones[e])
            if (n(r["minlevel"]), n(r["maxlevel"])) != (lo, hi):
                retail[(n(r["minlevel"]), n(r["maxlevel"]))].append(e)
            if r["ScriptName"] or r["AIName"]:
                self.dropped["scripts not ported"].append("%d %s" % (e, r["ScriptName"] or r["AIName"]))
            tmpl.append([e, 0, 0, 0, 0, 0, w["Name1"], w["Title"] or None, w["CursorName"] or None, 0, lo, hi, 2,
                         self.faction(n(r["faction"])), n(r["npcflag"]) & NPCFLAGS, n(r["speed_walk"], 1) or 1,
                         n(r["speed_run"], 1.14286) or 1.14286, 1, 1, 18,
                         rwp.CLASSIFICATION.get(n(w["Classification"]), n(w["Classification"])), n(r["dmgschool"]),
                         n(r["dmg_multiplier"], 1) or 1, n(r["baseattacktime"], 2000) or 2000,
                         n(r["rangeattacktime"], 2000) or 2000, 1, 1, n(r["unit_class"], 1) or 1, n(r["unit_flags"]),
                         n(r["unit_flags2"]) & 0x3FFFF, 0, 0, n(w["Type"]), 0, 0, 0, 0, 0, 0,
                         n(r["mingold"]), n(r["maxgold"]), "", n(r["MovementType"]), n(r["HoverHeight"], 1) or 1,
                         n(w["HpMulti"], 1) or 1, n(w["PowerMulti"], 1) or 1, n(r["Armor_mod"], 1) or 1, 1,
                         n(w["Leader"]), 0, n(r["RegenHealth"], 1), 0, 0, "", 0])
            movement.append([e, 1, 1, 0])
        cols = ("entry difficulty_entry_1 difficulty_entry_2 difficulty_entry_3 KillCredit1 KillCredit2 name subname "
                "IconName gossip_menu_id minlevel maxlevel exp faction npcflag speed_walk speed_run speed_swim "
                "speed_flight detection_range rank dmgschool DamageModifier BaseAttackTime RangeAttackTime BaseVariance "
                "RangeVariance unit_class unit_flags unit_flags2 dynamicflags family type type_flags lootid "
                "pickpocketloot skinloot PetSpellDataId VehicleId mingold maxgold AIName MovementType HoverHeight "
                "HealthModifier ManaModifier ArmorModifier ExperienceModifier RacialLeader movementId RegenHealth "
                "CreatureImmunitiesId flags_extra ScriptName VerifiedBuild").split()
        ents = in_list(self.entries)
        self.write("10_creature_template", insert("creature_template", cols, tmpl,
                                                  "DELETE FROM `creature_template` WHERE `entry` IN %s;" % ents))
        self.write("11_creature_template_model", insert(
            "creature_template_model", "CreatureID Idx CreatureDisplayID DisplayScale Probability VerifiedBuild".split(),
            [[e, i, disp[d], 1, 1, 0] for e, i, d in models],
            "DELETE FROM `creature_template_model` WHERE `CreatureID` IN %s;" % ents))
        self.write("12_creature_template_movement", insert(
            "creature_template_movement", "CreatureId Ground Swim Flight".split(), movement,
            "DELETE FROM `creature_template_movement` WHERE `CreatureId` IN %s;" % ents))
        info = {n(r["DisplayID"]): r for r in self.t["creature_model_info"]}
        rows, seen = [], set()
        for old, here in sorted(disp.items()):
            if here in self.stock_cdisp or here in seen:
                continue
            seen.add(here)
            i = info.get(old, {})
            rows.append([here, n(i.get("BoundingRadius"), 0.5), n(i.get("CombatReach"), 1.5), self.gender.get(here, 2), 0, 0])
        self.write("13_creature_model_info", insert(
            "creature_model_info", "DisplayID BoundingRadius CombatReach Gender DisplayID_Other_Gender VerifiedBuild".split(),
            rows, "DELETE FROM `creature_model_info` WHERE `DisplayID` IN %s;" % in_list(r[0] for r in rows) if rows else None))
        addons = {n(r["entry"]): r for r in self.t["creature_template_addon"]}
        self.write("15_creature_template_addon", insert(
            "creature_template_addon", "entry path_id mount bytes1 bytes2 emote visibilityDistanceType auras".split(),
            [[e, 0, self.mount(a), n(a["bytes1"]), n(a["bytes2"]), self.emote(a), 0, self.auras(a)]
             for e in self.entries for a in [addons.get(self.orig.get(e, e))] if a],
            "DELETE FROM `creature_template_addon` WHERE `entry` IN %s;" % ents))
        self.write("levels", "-- LegionCore-Reforged's (retail 7.3.5) levels of %s creatures, in place of %s's Northrend "
                   "bands. Needs a server whose level cap and creature stats go that high.\n\n"
                   % (possessive(self.m["name"]), self.a.tag) +
                   "\n".join("UPDATE `creature_template` SET `minlevel` = %d, `maxlevel` = %d WHERE `entry` IN %s;"
                             % (lo, hi, in_list(es)) for (lo, hi), es in sorted(retail.items())) + "\n", "extra")

    def mount(self, a):
        m = n(a["mount"])
        return m if m in self.stock_cdisp else 0

    # ---- spawns ---------------------------------------------------------------------------------------------------
    def spawn_rows(self):
        tag = "[gen %s %s]" % (self.a.tag, self.a.comment)
        addon = {r["guid"]: r for r in self.t["creature_addon"]}
        paths, c, ca = {}, [], []
        GUID, PATH_BASE = self.m["guid"], self.m["path"]
        for r in self.spawns:
            guid, a = self.cguid[r["guid"]], addon.get(r["guid"])
            path = n(a["path_id"]) if a else 0
            if path:
                paths.setdefault(path, PATH_BASE + len(paths) + 1)
            move = n(r["MovementType"])
            if move == 2 and not path:
                move = 0
            c.append([guid, n(r["id"]), n(r["map"]), 0, 0, 1, 1, 0, n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"]), n(r["spawntimesecs"], 300) or 300, n(r["spawndist"]),
                      0, 1, 0, move, 0, 0, 0, "", 0, 1, tag])
            if a:
                ca.append([guid, paths.get(path, 0), self.mount(a), n(a["bytes1"]), n(a["bytes2"]), self.emote(a), 0,
                           self.auras(a), ""])
        self.write("40_creature", insert(
            "creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x position_y position_z "
            "orientation spawntimesecs wander_distance currentwaypoint curhealth curmana MovementType npcflag "
            "unit_flags dynamicflags ScriptName VerifiedBuild CreateObject Comment".split(), c,
            "DELETE FROM `creature` WHERE `Comment` = '%s';" % tag))
        self.write("41_creature_addon", insert(
            "creature_addon", "guid path_id mount bytes1 bytes2 emote visibilityDistanceType auras Comment".split(), ca,
            "DELETE FROM `creature_addon` WHERE `guid` BETWEEN %d AND %d;" % (GUID, GUID + 99998)))
        wp = [[paths[n(r["id"])], n(r["point"]), n(r["position_x"]), n(r["position_y"]), n(r["position_z"]),
               n(r["orientation"]) or None, "", n(r["delay"]), n(r["move_type"]), 0, 100, 0]
              for r in self.t["waypoint_data"] if n(r["id"]) in paths]
        self.write("44_waypoint_data", insert(
            "waypoint_data", "id point position_x position_y position_z orientation Comment delay move_type action "
            "action_chance wpguid".split(), sorted(wp, key=lambda w: (w[0], w[1])),
            "DELETE FROM `waypoint_data` WHERE `id` BETWEEN %d AND %d;" % (PATH_BASE, PATH_BASE + 99999)))
        g = []
        for r in self.gspawns:
            g.append([self.gguid[r["guid"]], n(r["id"]), n(r["map"]), 0, 0, 1, 1, n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"])]
                     + [n(x) for x in go_rotation(r["orientation"], r["rotation0"], r["rotation1"], r["rotation2"], r["rotation3"])]
                     + [n(r["spawntimesecs"], 300) or 300, 255, 1, "", 0, tag])
        self.write("42_gameobject", insert(
            "gameobject", "guid id map zoneId areaId spawnMask phaseMask position_x position_y position_z orientation "
            "rotation0 rotation1 rotation2 rotation3 spawntimesecs animprogress state ScriptName VerifiedBuild "
            "Comment".split(), g, "DELETE FROM `gameobject` WHERE `Comment` = '%s';" % tag))

    # ---- objects --------------------------------------------------------------------------------------------------
    def gameobjects(self):
        taken_g = taken("gameobjectdisplayinfo", "id")
        nodes, (bonus, bonus_name) = self.m["nodes"], self.m["bonus"]
        rows = [self.got[e] for e in self.goentries]
        new = sorted({n(r["displayId"]) for r in rows} - self.stock_gdisp - {0})
        files = self.paths([self.gdi[str(d)]["FileDataID"] for d in new if str(d) in self.gdi])
        disp, out = {}, []
        for d in new:
            x = self.gdi.get(str(d))
            path = files.get(x["FileDataID"]) if x else None
            if not path:
                self.dropped["object displays nothing names"].append(d)
                continue
            path = path.replace("/", rwp.B)
            disp[d] = d if d not in taken_g else rwp.GO_DISPLAY_BASE + len([v for v in disp.values() if v >= rwp.GO_DISPLAY_BASE])
            out.append(dict(id=disp[d], model_name=re.sub(r"\.m2$", ".mdx", path, flags=re.I),
                            **{"sound_%d" % (i + 1): 0 for i in range(10)},
                            **{"geo_box_%s_%s" % (mm, ax): float(x["GeoBox_%d" % (i * 3 + j)])
                               for i, mm in enumerate(("min", "max")) for j, ax in enumerate("xyz")}))
            self.assets.add(path.upper() if path.lower().endswith(".m2") else path)
        tmpl, loot = [], []
        for r in rows:
            e, d, typ = n(r["entry"]), n(r["displayId"]), n(r["type"])
            data = [n(r["Data%d" % i]) for i in range(24)]
            if e in nodes:
                lock, skill, item, lo, hi = nodes[e]
                typ, data = 3, [lock, e, 0, 1, 1, 1, 0, 0, 0, 80] + [0] * 14
                one_of = materials(item)                # several: one of them, an equal chance each (group 1)
                loot += [[e, self.item(i), 0, 100 if len(one_of) == 1 else 0, 0, 1, int(len(one_of) > 1), lo, hi,
                          "Legion material"] for i in one_of]
                loot.append([e, self.item(bonus), 0, 4, 0, 1, 0, 1, 1, bonus_name])
            elif typ == 7:                              # chair: slots, height
                data = data[:2] + [0] * 22
            elif typ == 8:                              # spell focus: focus, distance
                data = data[:2] + [0] * 22
            else:
                data = [0] * 24
            tmpl.append([e, typ, disp.get(d, d), r["name"], "", "", "", n(r["size"], 1) or 1] + data + ["", "", 0])
        cols = ("entry type displayId name IconName castBarCaption unk1 size " + " ".join("Data%d" % i for i in range(24))
                + " AIName ScriptName VerifiedBuild").split()
        gents = in_list(self.goentries)
        self.write("20_gameobject_template", insert("gameobject_template", cols, tmpl,
                                                    "DELETE FROM `gameobject_template` WHERE `entry` IN %s;" % gents))
        self.write("51_gameobject_loot_template", insert(
            "gameobject_loot_template", "Entry Item Reference Chance QuestRequired LootMode GroupId MinCount MaxCount "
            "Comment".split(), loot, "DELETE FROM `gameobject_loot_template` WHERE `Entry` IN %s;" % in_list(nodes)))
        self.write_dbc("gameobjectdisplayinfo", out, "Retail object displays (12.1.5) of the island's objects")
        herbs = sorted(e for e in nodes if e not in self.m["ores"] and e in self.goentries)
        ores = sorted(e for e in nodes if e in self.m["ores"] and e in self.goentries)
        self.write("skills", "-- Retail's (7.3.5) locks of the Legion gathering nodes: herbalism (29) and mining (38) at any "
                   "skill, in place of %s's Northrend-mirrored skill levels.\n\n"
                   "UPDATE `gameobject_template` SET `Data0` = 29 WHERE `entry` IN %s;\n"
                   "UPDATE `gameobject_template` SET `Data0` = 38 WHERE `entry` IN %s;\n" % (self.a.tag, in_list(herbs), in_list(ores)),
                   "extra")

    def run(self):
        self.port_items()
        f = self.files.get(os.path.join("sql", "db-world", "base", "zz_[AUTO,%s]_world_05_item_template.sql" % self.a.tag))
        if f:
            self.files[os.path.join("sql", "db-world", "base", "zz_[AUTO,%s]_world_05_item_template.sql" % self.a.tag)] = \
                f.replace("Retail's quest items", "Legion's gathering materials")
        dbc_item = os.path.join("dbc", "[%s]_world_item.sql" % self.a.tag)
        if dbc_item in self.files:
            self.files[dbc_item] = self.files[dbc_item].replace("quest items", "gathering materials").replace(
                "retail_world_port.py", "legion_world_port.py")
        self.creatures()
        self.gameobjects()
        self.spawn_rows()
        self.files["wi_assets.txt"] = "".join(p + "\n" for p in sorted(self.assets))
        prefix = ("zz_[AUTO,%s]_world_" % self.a.tag, "[%s]_world_" % self.a.tag, "[%s]_retail_" % self.a.tag)
        for sub in (os.path.join("sql", "db-world", "base"), os.path.join("sql", "db-world", "extra"), "dbc"):
            folder = os.path.join(self.a.modpak, sub)
            for f in os.listdir(folder) if os.path.isdir(folder) else ():
                if f.startswith(prefix):
                    os.remove(os.path.join(folder, f))
        for rel, text in sorted(self.files.items()):
            path = os.path.join(self.a.modpak, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        nodes = sum(1 for r in self.gspawns if n(r["id"]) in self.m["nodes"])
        print("%d creature spawns of %d new creatures, %d object spawns (%d gathering nodes) of %d objects, %d items, "
              "%d assets, %d files" % (len(self.spawns), len(self.entries), len(self.gspawns), nodes,
                                       len(self.goentries), len(self.item_map), len(self.assets), len(self.files)))
        for k, v in sorted(self.dropped.items()):
            print("%s: %d (%s)" % (k, len(v), ", ".join(str(x) for x in sorted(set(v), key=str)[:10])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lc_world")
    p.add_argument("csv_dir")
    p.add_argument("modpak")
    p.add_argument("--cache")
    p.add_argument("--map", type=int, default=1220, choices=sorted(MAPS))
    p.add_argument("--tdb", default="D:/wow-scratch/er/tdb_world5.pickle")
    a = p.parse_args()
    m = MAPS[a.map]
    rwp.MODEL_BASE = rwp.DISPLAY_BASE = rwp.ITEM_DISPLAY_BASE = m["display"]
    rwp.GO_DISPLAY_BASE = m["go_display"]
    wi.TAG = m["tag"]   # taken() leaves out the modpak's own files, and the other Legion maps' (the same materials)
    wi.SHARED_WITH = tuple(t for t in SIBLINGS if t != m["tag"])
    LegionPort(a).run()


if __name__ == "__main__":
    main()
