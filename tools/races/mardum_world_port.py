#!/usr/bin/env python3
"""Populate Mardum (map 1481) and the Vault of the Wardens (map 1468), the Demon Hunter's opening (F-179), from
LegionCore-Reforged's world database: legion_world_port.py with its spawns, gossip, vendors, loot and quests
(world_extras.py), plus what the opening needs beyond the other Legion maps:

- phases: LegionCore's own rules (phase_definitions + conditions source 23) as visibility conditions (source 30) on
  the spawns: a spawn shows when any definition naming one of its phases is active; definitions without conditions
  ("Legion. Global") show always. Condition types AzerothCore lacks make their group never pass
- quests: the Demon Hunter's (AllowableClasses 2048 = class 12 here), levels 55-58 in place of the Legion maps' 80
- extras: LegionCore's tables in the shape world_extras.py reads (TrinityCore 10.x's): gossip menus and loot ids
  from creature_template, kill credits from creature_template_wdb, no trainers

  python -I -X utf8 mardum_world_port.py LC_WORLD CSV_DIR MODPAK --cache D:/wow-scratch/legion/lc_world.pickle
      --quests D:/wow-scratch/mardum/lc_quests.pickle --loot D:/wow-scratch/mardum/lc_loot.pickle [--tdb PICKLE]

LC_WORLD, CSV_DIR, --cache, --tdb as legion_world_port.py's. --quests / --loot are LegionCore's quest, phase, gossip
and loot tables read once (D:/wow-scratch/mardum/load_lc_quests.py, load_lc_loot.py). Scripts (mardum.cpp,
warden_prison.cpp, SmartAI) are not ported: the opening's chain is mostly scripted credits, so most of its quests are
left out until they are (the run lists them).
"""
import argparse, collections, os, pickle, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legion_world_port as lwp  # noqa: E402
import retail_world_port as rwp  # noqa: E402
import world_extras  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402
from retail_world_port import n  # noqa: E402
from cata_gilneas_port import insert, in_list  # noqa: E402

MAP, MAPS = 1481, (1481, 1468)
ZONES = (7705, 7814, 8457)              # Mardum; the Vault of the Wardens' two
DEMON_HUNTER = 1 << 11                  # class 12, retail's bit too
LEVELS = {7705: (55, 57), 7814: (57, 58), 8457: (58, 58)}
lwp.MAPS[MAP] = dict(source="LegionCore-Reforged", build="7.3.5", era="Legion", cap=110, skip_zones=set(),
                     nodes={}, ores=set(), bonus=None, maps=MAPS,
                     tag="F-179", name="Mardum", patch="patch-Mardum.MPQ",
                     guid=15400001, path=15400000, display=1540000, go_display=154000, remap=15400000,
                     zone_levels=LEVELS, default_levels=(55, 58),
                     extras=dict(zone=7705, world_map_area=672, menu=1540000, trainer=15400))
# the opening's chain, whose credits AzerothCore's Custom/mardum.cpp gives (gossip, object use, kills, places);
# not ported: Assault on Mardum and Their Numbers Are Legion (retail bonus objectives), 39687 (no texts anywhere)
CHAIN = (40077, 40378, 40379, 39049, 38759, 39050, 38765, 38766, 38813, 39262, 39495, 38727, 38725, 40222, 40051,
         39515, 39516, 39663, 38728, 38729,                                         # Mardum
         38668, 38669, 38672, 38689, 38690, 38723, 39682, 39683, 39684, 39685, 39686, 40373, 39688, 39694,
         39689, 39690)                                                              # the Vault of the Wardens
SPEC_CHOICE = (39515, 39516)            # Vengeance or Havoc: one of them (an exclusive group)
# mardum.cpp's NPCs (gossip credits; their retail spell clicks become gossip) and objects
SCRIPTED_NPCS = (94410, 99914, 99915, 96654, 90247, 93693, 94435, 96436, 96655, 96420, 93127, 99045, 96652, 96653,
                 103655, 103658, 96659, 99709, 99731, 99732, 96675, 97644, 97978)
SCRIPTED_GOS = (241751, 241756, 241757, 242987, 242989, 242990, 244916, 243335, 243965, 243967, 243968, 245728,
                241553, 244588, 244455)
BALEFUL = (93105, 15400000)             # Inquisitor Baleful's retail id is a custom modpak's: mardum.cpp uses the new one
CREDIT_LIKE = 99303                     # "Kill Credit: Enter the Chamber": the stand-in of credits LegionCore lacks


def phase_rules(q):
    """{phase: [(zone, entry)]}, {(zone, entry): {else group: [condition rows]}} for the opening's zones."""
    by_phase, conds = collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(list))
    for r in q["phase_definitions"]:
        if n(r["zoneId"]) in ZONES:
            for p in (r["phaseId"] or "").split():
                by_phase[int(p)].append((n(r["zoneId"]), n(r["entry"])))
    for r in q["conditions"]:
        if n(r["SourceTypeOrReferenceId"]) == 23 and n(r["SourceGroup"]) in ZONES:
            conds[(n(r["SourceGroup"]), n(r["SourceEntry"]))][n(r["ElseGroup"])].append(r)
    return by_phase, conds


class MardumPort(lwp.LegionPort):
    def __init__(self, a):
        q = pickle.load(open(a.quests, "rb"))
        loot = pickle.load(open(a.loot, "rb"))
        self.by_phase, self.phase_conds = phase_rules(q)
        lwp.MAPS[MAP]["phases"] = set(self.by_phase)    # spawns in phases no definition names never show
        x = {k: q.get(k) or loot.get(k) or [] for k in world_extras.EXTRA_TABLES}
        for o in x["quest_objectives"]:
            o.setdefault("Order", "0")
        lc = pickle.load(open(a.cache, "rb"))["creature_template"]
        x["creature_template_gossip"] = [dict(CreatureID=r["entry"], MenuID=r["gossip_menu_id"])
                                         for r in lc if n(r.get("gossip_menu_id"))]
        heidi = lwp.heidi_tables
        lwp.heidi_tables = lambda path, cache, tables: x if tables is world_extras.EXTRA_TABLES else heidi(path, cache, tables)
        super().__init__(a)

    def select_lc(self, x, tdb):
        # LegionCore keeps loot ids in creature_template and kill credits in creature_template_wdb
        self.t["creature_template_difficulty"] = [dict(Entry=str(e), DifficultyID="0", LootID=c.get("lootid"))
                                                  for e, c in self.ct.items()]
        for e, c in self.ct.items():
            w = self.wdb.get(e, {})
            c["KillCredit1"], c["KillCredit2"] = w.get("KillCredit1"), w.get("KillCredit2")
        return super().select(x, tdb)

    def select(self, x, tdb):
        keep = self.select_lc(x, tdb)
        # the chain, whatever its objectives need: its kill, object and item objectives; the rest (retail's player
        # choice, progress bars) left out. Kill objectives of creatures nothing spawns get templates (credits)
        qt = {n(r["ID"]): r for r in x["quest_template"]}
        objs = collections.defaultdict(list)
        for o in sorted(x["quest_objectives"], key=lambda o: (n(o["QuestID"]), n(o["StorageIndex"]))):
            objs[n(o["QuestID"])].append(o)
        for q in CHAIN:
            self.quests[q] = qt[q]
            self.objectives[q] = [o for o in objs[q] if n(o["Type"]) in (0, 1, 2)]
            for o in self.objectives[q]:
                e = n(o["ObjectID"])
                if n(o["Type"]) == 0 and e not in self.S:
                    self.extra_creatures.add(e)
                    if e not in self.ct or e not in self.wdb:    # a credit LegionCore lacks: an invisible stand-in
                        self.ct[e] = dict(self.ct[CREDIT_LIKE], entry=str(e))
                        self.wdb[e] = dict(self.wdb[CREDIT_LIKE], Entry=str(e),
                                           Name1=o["Description"] or "Quest credit %d" % e)
                elif n(o["Type"]) == 2:
                    keep.add(n(o["ObjectID"]))
        for k, v in list(self.dropped.items()):
            if k.startswith("quests: "):
                self.dropped[k] = [q for q in v if q not in CHAIN]
        keep |= set(SCRIPTED_GOS)
        rel = {}
        for k in ("creature_queststarter", "creature_questender", "gameobject_queststarter", "gameobject_questender"):
            rel[k] = collections.defaultdict(set)
            for r in x[k]:
                if n(r["quest"]) in self.quests:
                    rel[k][n(r["quest"])].add(n(r["id"]))
        self.rel = rel
        self.credits = {n(o["ObjectID"]) for q in self.quests for o in self.objectives[q] if n(o["Type"]) in (0, 3)}
        self.extra_creatures -= self.S
        for q in self.quests:                           # the Demon Hunter's alone; one specialization
            a = self.qaddon.setdefault(q, {"ID": str(q)})
            a["AllowableClasses"] = str(DEMON_HUNTER)
            if q in SPEC_CHOICE:
                a["ExclusiveGroup"] = str(SPEC_CHOICE[0])
        self.prepare_npcs()
        return keep

    def convert_conditions(self, rows, source_type, group, entry, source_id, what):
        """LegionCore's (TrinityCore 7.x's) condition types: 41 (quest, objective's object, count) becomes 48 (quest,
        objective slot, count) for ported quests; its 47 (terrain swap) and 48 (stand state) aren't AzerothCore's."""
        keep, out, slots = [], [], self.slot_of()
        for r in rows:
            ct = n(r["ConditionTypeOrReference"])
            if ct == 41:
                q, slot = n(r["ConditionValue1"]), slots.get((n(r["ConditionValue1"]), n(r["ConditionValue2"])))
                if slot is None:
                    self.dropped["objective conditions of quests not ported"].append("%s %d" % (what, q))
                    continue
                out.append([source_type, group, entry, source_id, n(r["ElseGroup"]), 48, n(r["ConditionTarget"]), q,
                            slot, max(n(r["ConditionValue3"]), 1), n(r["NegativeCondition"]), 0, 0, "",
                            r["Comment"] or what])
            elif ct in (47, 48):
                self.dropped["condition types not mapped"].append("%s type %d" % (what, ct))
            else:
                keep.append(r)
        return super().convert_conditions(keep, source_type, group, entry, source_id, what) + out

    def slot_of(self):
        """(quest, objective's creature or object) -> its slot among RequiredNpcOrGo (write_quests' order)."""
        out = {}
        for q in self.quests:
            slot = 0
            for o in self.objectives[q]:
                if n(o["Type"]) in (0, 2, 3):
                    out[(q, n(o["ObjectID"]))] = slot
                    slot += 1
        return out

    def quest_level(self, q, s):
        """(QuestLevel, MinLevel, QuestSortID): Mardum's quests 55-57, the Vault's 58, by their givers' zones."""
        zones = {n(r["zoneId"]) for r in self.spawns if n(r["id"]) in self.rel["creature_queststarter"].get(q, ())}
        lo = min((LEVELS.get(z, (55, 58))[0] for z in zones), default=55)
        return (58, 57, 7814) if lo >= 57 else (56, 55, 7705)

    def quest_money(self, q, s, xp, level):
        return world_extras.QUEST_MONEY[xp] * level // 200   # shortcut: about stock's level-55 rewards, not measured

    def write_extras(self):
        super().write_extras()
        self.phase_conditions_lc()
        assert self.renamed["creature_template"].get(BALEFUL[0]) == BALEFUL[1], "mardum.cpp's Inquisitor Baleful moved"
        npcs = [self.our("creature_template", e) for e in SCRIPTED_NPCS + (BALEFUL[0],)]
        self.write("70_scripts", "-- mardum.cpp (AzerothCore's Custom scripts) gives the opening's credits: gossip in place of "
                   "retail's spell clicks\nUPDATE `creature_template` SET `ScriptName` = 'npc_mardum', `npcflag` = "
                   "(`npcflag` | 1) & ~0x1000000 WHERE `entry` IN %s;\nUPDATE `gameobject_template` SET `ScriptName` = "
                   "'go_mardum' WHERE `entry` IN %s;\n" % (in_list(npcs),
                                                          in_list(SCRIPTED_GOS)))

    def phase_conditions_lc(self):
        rows, hidden = [], 0
        for kind, spawns, guid in ((0, self.spawns, self.cguid), (1, self.gspawns, self.gguid)):
            for r in spawns:
                phases = [int(p) for p in str(r["PhaseId"] or "").split()]
                if not phases:
                    continue
                zone = n(r["zoneId"])
                defs = {d for p in phases for d in self.by_phase.get(p, ()) if d[0] == zone} or \
                    {d for p in phases for d in self.by_phase.get(p, ())}
                if any(not self.phase_conds.get(d) for d in defs):
                    continue                            # a global definition: always shown
                g = 0
                for d in sorted(defs):
                    for _, src in sorted(self.phase_conds[d].items()):
                        out = self.convert_conditions(src, 30, kind, n(r["id"]), guid[r["guid"]],
                                                      "phase %d/%d" % d)
                        if len(out) != len(src):        # a condition AzerothCore lacks: the group never passes
                            continue
                        rows += [x[:4] + [g] + x[5:] for x in out]
                        g += 1
                if not g:
                    hidden += 1
                    rows.append([30, kind, n(r["id"]), guid[r["guid"]], 0, 8, 0, 1, 0, 0, 0, 0, 0, "",
                                 "phase rules AzerothCore can't follow: hidden (quest 1 is never rewarded)"])
        G = self.m["guid"]
        self.write("43_conditions_phases", insert(
            "conditions", ("SourceTypeOrReferenceId SourceGroup SourceEntry SourceId ElseGroup ConditionTypeOrReference "
                           "ConditionTarget ConditionValue1 ConditionValue2 ConditionValue3 NegativeCondition ErrorType "
                           "ErrorTextId ScriptName Comment").split(), rows,
            "DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 30 AND `SourceId` BETWEEN %d AND %d;"
            % (G, G + 99998), "LegionCore's phases of the spawns, as visibility conditions"))
        self.dropped["spawns hidden: phase rules AzerothCore can't follow"] += [hidden]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lc_world")
    p.add_argument("csv_dir")
    p.add_argument("modpak")
    p.add_argument("--cache", required=True)
    p.add_argument("--quests", required=True)
    p.add_argument("--loot", required=True)
    p.add_argument("--tdb", default="D:/wow-scratch/er/tdb_world5.pickle")
    a = p.parse_args()
    a.map = MAP
    m = lwp.MAPS[MAP]
    rwp.MODEL_BASE = rwp.DISPLAY_BASE = rwp.ITEM_DISPLAY_BASE = m["display"]
    rwp.GO_DISPLAY_BASE = m["go_display"]
    rwp.CLASS_MASK |= DEMON_HUNTER
    wi.TAG = m["tag"]
    wi.SHARED_WITH = lwp.SIBLINGS
    MardumPort(a).run()


if __name__ == "__main__":
    main()
