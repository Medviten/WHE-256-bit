#!/usr/bin/env python3
"""F-178 Forever world content: WoW Forever's NPCs, objects and quests of the Eastern Kingdoms and Kalimdor that the
realm lacks, in F-173's Forever phase.

  python -I -X utf8 forever_world_port.py [--full PICKLE] [--snapshot DIR] [--csv DIR] [--modpak DIR]

PICKLE is forever_world.py's output over TrinityCore's TDB 1210 with every world table F-178 reads (see its TABLES;
D:/wow-scratch/forever-world-db/forever_full.pickle). SNAPSHOT is a realm snapshot as cata_world_port.py takes it
(cata_world_snapshot.sh): what stock and the modpaks already spawn and define. CSV holds wago.tools' exports of Forever
1.60.1.71139 (as for F-157, plus AreaTrigger; CreatureDisplayInfoGeosetData.csv from retail 12.1.5, Forever's has 8
rows); its BroadcastText.csv is rebuilt here from TrinityCore's hotfix dump and
TrinityCore-Forever's hotfix files (wago's has only the client's own rows).

Forever is Classic: most of its world is stock's. Players with F-173's Forever Mirror aura (spell 14999020, phase bit
0x10000000) also see what Forever adds; everyone keeps stock's world as it is:
- spawns: a Forever spawn whose creature or object the realm spawns within NEAR yards on the same continent is that
  NPC (sniffed a little elsewhere) and stays stock's. The others (NPCs and objects the realm has nowhere near) are
  added in the phase only (phaseMask). Nothing stock is hidden
- creatures and objects: legion_world_port.py's rules (retail ids another retail port defines are reused, ids a custom
  modpak uses are renumbered); Forever's levels (creature_classic_level), loot (no stock loot added), equipment as
  stock "Monster -" items, gossip, and vendors with the stock items they sell (no trainers, no flight paths: stock's
  stay)
- quests: those Forever's NPCs and objects give that the realm has no quest of that id for (the realm's same-id quests
  stay as they are, for everyone; Forever's own are 90000 and up), whose objectives work without scripts
  (world_extras.py's rules), given and taken by the ported NPCs or by the realm's own of the same name. Forever's quest
  level (quest_template_classic_level), from three levels below it, money as stock quests of that level and XP
  difficulty; offered only in the phase (CONDITION_PHASEMASK). Their drops from the realm's NPCs go into those NPCs'
  loot as quest drops
No SmartAI or C++ scripts, waypoint paths, creature texts or quest POIs come over (listed by legion_world_port.py's
report).
"""
import argparse, collections, math, os, pickle, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legion_world_port as L  # noqa: E402
import retail_world_port as rwp  # noqa: E402
import world_extras as W  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402
import forever_world as fw  # noqa: E402
from retail_world_port import n  # noqa: E402
from cata_world_port import Snapshot, norm  # noqa: E402
from cata_gilneas_port import insert, in_list  # noqa: E402

TAG = "F-178"
PHASE = 0x10000000                 # F-173's Forever phase bit (Forever Mirror, aura 14999020)
MAPS = (0, 1)
QUEST_BASE = 1780000                # Forever quests whose ids a modpak defines (F-175 copies at 1750000)
NEAR = 500.0                       # yards: the realm's spawn of the same creature / object this close is the same one
WORK = "D:/wow-scratch/forever-world-db"
TDB_HOTFIXES = "D:/wow-scratch/tdb/TDB_full_hotfixes_1210.26091_2026_09_09.sql"
FOREVER_HOTFIXES = "D:/GitHub/References/TrinityCore-Forever/sql/custom/hotfixes"
L.MAPS[0] = dict(source="TrinityCore-Forever", build="Forever 1.60", era="WoW Forever", cap=60, skip_zones=set(),
                 nodes={}, ores=set(), bonus=None, stock_objects=True, maps=MAPS, phase_mask=PHASE,
                 tag=TAG, name="Forever world", patch="patch-ForeverWorld.MPQ",
                 guid=17800000, path=17800000, display=1780000, go_display=178000, remap=17800000,
                 zone_levels={}, default_levels=(60, 60),
                 extras=dict(zone=None, world_map_area=0, menu=17800000, trainer=17800))   # zone None: no zone-wide quests
W.STOCK_LOOT, W.HUMANOID_LOOT = [], []        # Forever's loot is Classic's already


def broadcast_text(csv_dir):
    """BroadcastText.csv (the columns world_extras reads) from TDB's hotfixes and Forever's hotfix files."""
    out = os.path.join(csv_dir, "BroadcastText.csv")
    if os.path.exists(out + ".done"):
        return
    rows = {r["ID"]: r for r in rwp.tdb_tables(TDB_HOTFIXES, os.path.join(WORK, "tdb_broadcast.pickle"),
                                               {"broadcast_text"}).get("broadcast_text", [])}
    w = fw.World({})
    fw.TABLES["broadcast_text"] = ("ID",)
    w.rows["broadcast_text"] = rows and {(k,): r for k, r in rows.items()} or {}
    w.cols["broadcast_text"] = list(next(iter(rows.values()))) if rows else []
    for f in sorted(os.listdir(FOREVER_HOTFIXES)):
        if f.endswith(".sql"):
            w.vars = {}
            for s in fw.statements(open(os.path.join(FOREVER_HOTFIXES, f), encoding="utf8", errors="replace").read()):
                if "broadcast_text" in s[:60]:
                    w.apply(s)
    import csv
    with open(out, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["Text_lang", "Text1_lang", "ID"])
        for r in sorted(w.rows["broadcast_text"].values(), key=lambda r: n(r["ID"])):
            wr.writerow([r.get("Text") or "", r.get("Text1") or "", r["ID"]])
    open(out + ".done", "w").write(str(len(w.rows["broadcast_text"])))


def renumber_quests(T, qmap):
    """Quest ids rewritten in every table F-178 reads that names quests."""
    Q = lambda v: str(qmap.get(abs(n(v)), abs(n(v))) * (-1 if n(v) < 0 else 1)) if v not in (None, "") else v
    cols = {"quest_template": ("ID", "RewardNextQuest"), "quest_objectives": ("QuestID",),
            "quest_template_addon": ("ID", "PrevQuestID", "NextQuestID", "ExclusiveGroup", "BreadcrumbForQuestId"),
            "quest_offer_reward": ("ID",), "quest_request_items": ("ID",), "quest_details": ("ID",),
            "quest_template_classic_level": ("ID",), "creature_queststarter": ("quest",),
            "creature_questender": ("quest",), "gameobject_queststarter": ("quest",), "gameobject_questender": ("quest",)}
    for t, cs in cols.items():
        for r in T.get(t, []):
            for c in cs:
                if c in r and abs(n(r[c])) in qmap:
                    r[c] = Q(r[c])
    for r in T.get("conditions", []):
        if n(r["SourceTypeOrReferenceId"]) == 19 and n(r["SourceEntry"]) in qmap:
            r["SourceEntry"] = Q(r["SourceEntry"])
        if n(r["ConditionTypeOrReference"]) in W.QUEST_CONDITIONS and n(r["ConditionValue1"]) in qmap:
            r["ConditionValue1"] = Q(r["ConditionValue1"])


def stock_money():
    """{(level, xp difficulty): median RewardMoney} of AzerothCore's own quests, and {level: median} as a fallback."""
    by, lv = collections.defaultdict(list), collections.defaultdict(list)
    for r in W.ac_rows("quest_template"):
        lvl, xp, money = n(r["QuestLevel"]), n(r["RewardXPDifficulty"]), n(r["RewardMoney"])
        if 0 < lvl <= 60 and money > 0:
            by[(lvl, xp)].append(money)
            lv[lvl].append(money)
    return ({k: int(statistics.median(v)) for k, v in by.items()}, {k: int(statistics.median(v)) for k, v in lv.items()})


class ForeverPort(L.LegionPort):
    def quest_level(self, q, s):
        level = n(self.classic_level.get(q, {}).get("QuestLevel")) or 1
        sort = n(s["QuestSortID"])
        return level, max(1, level - 3), sort if sort in self.stock_sorts else 0

    def quest_money(self, q, s, xp, level):
        return self.money[0].get((level, xp)) or self.money[1].get(level, 0)

    def prepare_taxi(self):
        self.taxi_nodes, self.taxi_ok = {}, False      # stock's flight paths stay

    def write_taxi(self):
        pass

    def write_trainers(self):
        pass

    def role(self, e, rows):
        return "forever" if any(n(r["item"]) in self.stock_items for r in rows) else None

    def write_vendors(self):
        rows = []
        for r in self.x["npc_vendor"]:
            e, i = n(r["entry"]), n(r["item"])
            if self.vendor_role.get(e) and self.our("creature_template", e) in self.entries and i in self.stock_items \
                    and not n(r["ExtendedCost"]) and n(r["type"]) == 1:
                rows.append([self.our("creature_template", e), n(r["slot"]), i, n(r["maxcount"]), n(r["incrtime"]), 0, 0])
        rows = sorted({(r[0], r[2]): r for r in rows}.values())
        self.write("55_npc_vendor", insert(
            "npc_vendor", "entry slot item maxcount incrtime ExtendedCost VerifiedBuild".split(), rows,
            "DELETE FROM `npc_vendor` WHERE `entry` IN %s;" % in_list({r[0] for r in rows}) if rows else None,
            "Forever's vendors: the stock items they sell"))

    def write_loot(self):
        super().write_loot()
        # the quests' drops from the realm's own NPCs: quest-only rows in their loot (stock's loot id is the entry)
        rows = []
        for src, l in sorted(self.lootid.items()):
            if src in self.entries or src not in self.realm_loot:
                continue
            for r in self.cloot[l]:
                i = n(r["Item"])
                if n(r["QuestRequired"]) and i in self.objective_items and self.item(i):
                    rows.append("(%d, %d, 0, %s, 1, 1, 0, %d, %d, '%s: Forever quest drop')"
                                % (src, self.item(i), max(n(r["Chance"]), 0.01), max(1, n(r["MinCount"])),
                                   max(1, n(r["MaxCount"])), TAG))
        sql = "DELETE FROM `creature_loot_template` WHERE `Comment` = '%s: Forever quest drop';\n" % TAG
        if rows:
            sql += ("INSERT IGNORE INTO `creature_loot_template` (`Entry`, `Item`, `Reference`, `Chance`, `QuestRequired`, "
                    "`LootMode`, `GroupId`, `MinCount`, `MaxCount`, `Comment`) VALUES\n  %s;\n" % ",\n  ".join(rows))
        self.write("51_realm_quest_drops", sql)

    def write_quests(self):
        super().write_quests()
        groups = collections.defaultdict(set)
        for r in self.conditions:
            if r[0] == 19:
                groups[r[2]].add(r[4])
        self.conditions += [[19, 0, q, 0, g, 26, 0, PHASE, 0, 0, 0, 0, 0, "", "%s: Forever world phase only" % TAG]
                            for q in sorted(self.quests) for g in sorted(groups[q] or {0})]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--full", default=os.path.join(WORK, "forever_full.pickle"))
    p.add_argument("--snapshot", default="D:/wow-scratch/cata-world/snap256")
    p.add_argument("--csv", default=os.path.join(WORK, "db2"))
    p.add_argument("--modpak", default=os.path.join(HERE, "..", "..", "modpaks", "F-178_forever-world-content"))
    a = p.parse_args()
    modpaks = os.path.dirname(os.path.abspath(a.modpak))
    broadcast_text(a.csv)
    S = Snapshot(a.snapshot, modpaks, a.modpak)
    T = pickle.load(open(a.full, "rb"))
    report = collections.Counter()

    # spawns the realm has nowhere near: the phase's; NPCs / objects it spawns there under the same name: present
    names = {"creature": {n(r["entry"]): norm(r["name"]) for r in T["creature_template"]},
             "gameobject": {n(r["entry"]): norm(r["name"]) for r in T["gameobject_template"]}}
    realm = {"creature": S.ct, "gameobject": S.gt}
    present = {}
    for kind in ("creature", "gameobject"):
        near = collections.defaultdict(list)
        for g, e, m, x, y, z, ph in S.spawns[kind]:
            if m in MAPS:
                near[(e, m)].append((x, y))
        keep = []
        for r in T[kind]:
            m = n(r["map"])
            if m not in MAPS:
                continue
            x, y = n(r["position_x"]), n(r["position_y"])
            if any(math.hypot(px - x, py - y) < NEAR for px, py in near.get((n(r["id"]), m), ())):
                report["%s spawns the realm has (stay stock's)" % kind] += 1
            else:
                keep.append(r)
        T[kind] = keep
        report["%s spawns added in the phase" % kind] = len(keep)
        present[kind] = {e for e, m in near if e in names[kind] and realm[kind].get(e, ("",))[0] == names[kind][e]}
    # quests: ids the realm has stay its own; ids a modpak defines (not applied here) are left out
    skip = set()
    for r in T["quest_template"]:
        q = n(r["ID"])
        if q in S.qt:
            skip.add(q)
            report["quests the realm has under the id (%s)" % ("same title" if S.qt[q][0] == norm(r["LogTitle"])
                                                                 else "another title: left out")] += 1
        elif q in S.reserved["quest_template"] and q < 90000:
            skip.add(q)                                 # retail quests of other maps another port has
            report["retail quests on ids a modpak defines: left out"] += 1
    # Forever's own quests (90000 and up) on ids a modpak (F-161's Turtle quests) defines: copies on new ids
    clash = sorted(q for q in (n(r["ID"]) for r in T["quest_template"]) if q >= 90000 and q in S.reserved["quest_template"])
    renumber_quests(T, {q: QUEST_BASE + i for i, q in enumerate(clash)})
    report["Forever quests on ids a modpak defines (renumbered from %d)" % QUEST_BASE] = len(clash)
    # TDB 1210's loot marks references and currencies by ItemType; world_extras reads Dekk-Core's Reference column
    for t in ("creature_loot_template", "gameobject_loot_template", "reference_loot_template", "item_loot_template"):
        for r in T.get(t, []):
            r.setdefault("Reference", r["Item"] if n(r.get("ItemType")) else "0")
    ex = L.MAPS[0]["extras"]
    ex.update(present=present["creature"], present_gos=present["gameobject"], skip_quests=skip)

    # LegionPort reads its tables through pickle.load and its extras through heidi_tables: hand it T
    class Loaded:
        @staticmethod
        def load(fh):
            fh.close()
            return T
    L.pickle = Loaded
    L.heidi_tables = lambda path, cache, tables: {t: T.get(t, []) for t in tables}
    rwp.MODEL_BASE = rwp.DISPLAY_BASE = rwp.ITEM_DISPLAY_BASE = L.MAPS[0]["display"]
    rwp.GO_DISPLAY_BASE = L.MAPS[0]["go_display"]
    wi.TAG = TAG
    wi.SHARED_WITH = ()
    args = argparse.Namespace(lc_world=a.full, csv_dir=a.csv, modpak=a.modpak, cache=None, map=0, tdb="")
    port = ForeverPort.__new__(ForeverPort)
    port.classic_level = {n(r["ID"]): r for r in T.get("quest_template_classic_level", [])}
    port.money = stock_money()
    port.stock_sorts = wi.dbc_ids("AreaTable") | {-i for i in wi.dbc_ids("QuestSort")}
    port.realm_loot = S.loot["c"]
    ForeverPort.__init__(port, args)
    for k, v in sorted(report.items()):
        print("%s: %d" % (k, v))
    port.run()


if __name__ == "__main__":
    main()
