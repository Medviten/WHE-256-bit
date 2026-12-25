#!/usr/bin/env python3
"""Stand-ins for what scripts did in a modpak's quests, from a realm dump and TrinityCore's retail TDB (its quest
map markers), the way tools/races/world_extras.py does it for the retail map ports:

  python -I -X utf8 quest_standins.py CACHE MODPAK [MODPAK ...] [--tdb TDB_full_world.sql]

CACHE is a realm dump of tools/checks/quest_check.py (--refresh). Each of the modpak's quests is checked as
quest_check.py checks it, but with every phase visible (the stand-ins don't follow phases either), and for its blockers:

- a kill or talk-to credit nothing gives, an item nothing hands out, an exploration objective nothing completes: a box
  area trigger at retail's map marker for the objective (quest_poi, 30-150 yards a side, 120 high) gives the credit
  (as many as the objective asks), the items, or completes the exploration, for a player on the quest. The marker
  must lie where the realm spawns something within 150 yards on the same map, else there's no stand-in; the box's
  height is the median of those spawns'
- a source item (ItemDrop) nothing hands out: the quest hands it out on accept (StartItem), when it has no StartItem
- nobody gives the quest: the previous quest's taker gives it, else its own taker
- nobody takes the quest: the NPC within 40 yards of retail's turn-in marker whose name the quest's texts name, else
  the nearest quest giver within 15 yards

Writes dbc/[<tag>]_quest_standins_areatrigger.sql (AreaTrigger.dbc, ids 1000000 + tag x 2000 and up: retail's own ids and
the retail ports' stand-ins (tag x 2000) stay clear) and sql/db-world/base/zz_[AUTO,<tag>]_95_quest_standins.sql. The file's own rows don't count when checking, so a
rerun after a deploy writes the same stand-ins. Left alone: objects that aren't there, spells or creatures missing from
the DBCs or DB, C++-only credits (quest_check.py's warnings), quests a race or class can't take, and quests nobody
was meant to get (deprecated, placeholder or unused titles, QuestType other than 2).
"""
import argparse, collections, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "checks"))
import quest_check as qc  # noqa: E402
from tdb_quest_relations import modpak_quests, TDB  # noqa: E402
from mop_map_port import taken_ids  # noqa: E402

KILL_CREDIT, ADD_ITEM = 33, 56                          # SmartAI actions
EV_AREATRIGGER, TARGET_INVOKER = 46, 7
BLOCK_BASE = 1000000                                   # + tag x 2000: clear of retail's ids and the retail ports' blocks
MAX_CREDITS = 25                                        # rows per trigger for a "kill N" objective
SCRIPT_ROOTS = [os.path.join(HERE, "..", "..", "..", "azerothcore-wotlk-256-bit", "src", "server", "scripts"),
                os.path.join(HERE, "..", "..", "..", "azerothcore-wotlk-256-bit", "modules"),
                os.path.join(HERE, "..", "..", "..", "mod-playerbots-256-bit")]
TEXT_COLS = ("LogTitle", "LogDescription", "QuestDescription", "QuestCompletionLog", "AreaDescription",
             "ObjectiveText1", "ObjectiveText2", "ObjectiveText3", "ObjectiveText4")
GENERIC = {"with", "from", "that", "this", "your", "have", "will", "they", "them", "their", "there", "into", "here",
           "back", "about", "must", "when", "what", "were", "been", "some", "more", "speak", "talk", "return", "report"}
# source quests nobody was meant to get (titles), left alone
JUNK = re.compile(r"deprecated|unused|not used|\bnyi\b|<ph>|\[ph\]|placeholder|useless quest|\btest\b|\bzz|<txt>|\bdnt\b",
                  re.I)
REL = ("creature_queststarter", "creature_questender", "gameobject_queststarter", "gameobject_questender")
n = qc.n


def tdb_pois(path, quests):
    """quest -> [poi rows], (quest, Idx1) -> [(x, y, z)] for the given quests, from the TDB dump."""
    cols, cur = {}, None
    tup = re.compile(r"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)")
    val = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|([^,]+)")
    poi, pts = collections.defaultdict(list), collections.defaultdict(list)
    for line in open(path, encoding="utf8", errors="replace"):
        m = re.match(r"CREATE TABLE `(\w+)`", line)
        if m:
            cur = m.group(1)
            cols[cur] = []
            continue
        if cur:
            if line.startswith("  `"):
                cols[cur].append(line.split("`")[1])
            elif line.startswith(")"):
                cur = None
            continue
        m = re.match(r"INSERT INTO `(quest_poi|quest_poi_points)` VALUES", line)
        if not m:
            continue
        c = cols[m.group(1)]
        for t in tup.finditer(line, m.end()):
            v = [x.group(1) if x.group(1) is not None else x.group(3) for x in val.finditer(t.group(1))]
            r = dict(zip(c, (s.strip() if s else s for s in v)))
            q = n(r["QuestID"])
            if q not in quests:
                continue
            if m.group(1) == "quest_poi":
                poi[q].append({k: r[k] for k in ("Idx1", "ObjectiveIndex", "QuestObjectID", "MapID")})
            else:
                pts[(q, n(r["Idx1"]))].append((float(r["X"]), float(r["Y"]), float(r["Z"] or 0)))
    return poi, pts


def relation_rows(path):
    """(table, id, quest) of the quest giver and taker rows a generated file inserts."""
    rows, table = set(), None
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"(?:INSERT INTO|DELETE FROM) `(\w+_quest(?:starter|ender))`", line)
            table = m.group(1) if m else (table if line.startswith("(") else None)
            if table:
                rows |= {(table, int(e), int(q)) for e, q in re.findall(r"\((\d+), (\d+)\)", line)}
    return rows


class Standins:
    def __init__(self, a):
        self.a = a
        self.skip = {int(x) for x in open(a.skip).read().split()} if a.skip else set()
        names, numbers = qc.script_index(SCRIPT_ROOTS, a.cache)
        self.world = qc.World(a.cache, names, numbers)
        qc.prepare(self.world)
        qc.phase = lambda world, player: 0xFFFFFFFF      # every phase: stand-ins are for everyone on the quest
        self.grid = collections.defaultdict(list)        # (map, x // 150, y // 150) -> (x, y, z, kind, entry)
        for kind, spawns in (("c", self.world.cspawns), ("g", self.world.gspawns)):
            for e, rows in spawns.items():
                for r in rows:
                    x, y = float(r["position_x"]), float(r["position_y"])
                    self.grid[(n(r["map"]), int(x // 150), int(y // 150))].append(
                        (x, y, float(r["position_z"]), kind, e))

    def near(self, mp, x, y, radius):
        out = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for p in self.grid[(mp, int(x // 150) + i, int(y // 150) + j)]:
                    d = math.hypot(p[0] - x, p[1] - y)
                    if d <= radius:
                        out.append((d,) + p)
        return sorted(out)

    def forget(self, block, own):
        """Leave this tool's earlier rows (in the dump after a deploy) out of the world."""
        w = self.world
        mine = lambda r: n(r["source_type"]) == 2 and block <= n(r["entryorguid"]) < block + 2000
        w.smart = [r for r in w.smart if not mine(r)]
        for k in list(w.triggers):
            w.triggers[k] = [t for t in w.triggers[k] if not block <= t < block + 2000]
        d = dict(zip(REL, (w.c_start, w.c_end, w.g_start, w.g_end)))
        for table, e, q in own:
            if e in d[table].get(q, []):
                d[table][q] = [x for x in d[table][q] if x != e]
        w._index()
        qc.prepare(w)

    def spot(self, q, poi_rows, pts):
        """(map, x, y, z, length, width) of the first of poi_rows with points where the realm has spawns."""
        side = lambda d: min(max(d + 20, 30), 150)
        for r in sorted(poi_rows, key=lambda r: n(r["Idx1"])):
            p = pts.get((q, n(r["Idx1"])))
            if not p:
                continue
            xs, ys = [a for a, _, _ in p], [b for _, b, _ in p]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            mp = n(r["MapID"])
            close = self.near(mp, cx, cy, 150)
            if not close:
                continue
            zs = sorted(c[3] for c in close)               # the ground: the spawns around it (retail's marker z is rough)
            z = zs[len(zs) // 2]
            return (mp, round(cx, 2), round(cy, 2), round(z, 2), round(side(max(xs) - min(xs)), 1),
                    round(side(max(ys) - min(ys)), 1))
        return None

    def taker(self, q, turn_in, pts):
        """The NPC at retail's turn-in marker the quest names, else the nearest quest giver there."""
        qt = self.world.quests[q]
        said = " ".join(qt.get(c) or "" for c in TEXT_COLS).lower()
        words = lambda s: set(re.findall(r"[a-z'-]{4,}", s.lower())) - GENERIC
        for r in turn_in:
            p = pts.get((q, n(r["Idx1"])))
            if not p:
                continue
            xs, ys = [a for a, _, _ in p], [b for _, b, _ in p]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            best = None
            for d, x, y, z, kind, e in self.near(n(r["MapID"]), cx, cy, 40):
                if kind != "c" or e not in self.world.ct:
                    continue
                name = self.world.ct[e]["name"] or ""
                named = bool(name) and (name.lower() in said or bool(words(name) & words(said)))
                if named or (d <= 15 and n(self.world.ct[e]["npcflag"]) & 2):
                    rank = (not named, d)
                    if best is None or rank < best[0]:
                        best = (rank, e)
            if best:
                return best[1]
        return None

    def run(self, modpak, poi, pts):
        tag = re.match(r"(F-(\d+))", os.path.basename(os.path.normpath(modpak)))
        tag, num = tag.group(1), int(tag.group(2))
        block = BLOCK_BASE + num * 2000
        sql = os.path.join(modpak, "sql", "db-world", "base", "zz_[AUTO,%s]_95_quest_standins.sql" % tag)
        dbc = os.path.join(modpak, "dbc", "[%s]_quest_standins_areatrigger.sql" % tag)
        taken = {i for i in taken_ids(os.path.dirname(os.path.abspath(modpak)), "areatrigger", tag)
                 if block <= i < block + 2000}
        own = relation_rows(sql)
        self.forget(block, own)
        w = self.world
        # tdb_quest_relations.py's rows count, deployed or not
        d = dict(zip(REL, (w.c_start, w.c_end, w.g_start, w.g_end)))
        for table, e, q in relation_rows(os.path.join(modpak, "sql", "db-world", "base",
                                                     "zz_[AUTO,%s]_49_tdb_quest_relations.sql" % tag)):
            if e not in d[table].get(q, []):
                d[table].setdefault(q, []).append(e)
        quests = sorted(q for q in modpak_quests(modpak) & set(w.quests) - self.skip
                        if not JUNK.search(w.quests[q]["LogTitle"] or "") and n(w.quests[q]["QuestType"]) == 2)
        triggers, smart, conds, explore, start_item = [], [], [], [], []
        rel = collections.defaultdict(list)
        k, counts = block, collections.Counter()

        def trigger(where, comment):
            nonlocal k
            while k in taken:
                k += 1
            if k >= block + 2000:
                sys.exit("%s: area trigger block %d is full" % (tag, block))
            triggers.append((k,) + where + (comment,))
            k += 1
            return k - 1

        def spawned_takers(q):
            return [("creature_questender", c) for c in w.c_end.get(q, []) if w.cspawns.get(c)] + \
                   [("gameobject_questender", g) for g in w.g_end.get(q, []) if w.gspawns.get(g)]

        for q in quests:
            qt = w.quests[q]
            _, rep = qc.check_quest(w, qc.Player(1, 1), q)
            for b in rep.block:
                m = re.match(r"objective (\d) .*(?:no way to get credit|nothing casts it)", b)
                if m:
                    e, cnt = n(qt["RequiredNpcOrGo%s" % m.group(1)]), n(qt["RequiredNpcOrGoCount%s" % m.group(1)])
                    where = e in w.ct and self.spot(q, [r for r in poi[q] if n(r["QuestObjectID"]) == e], pts)
                    if where:
                        c = "Stand-in at retail's map marker: quest %d, credit %d" % (q, e)
                        at = trigger(where, c)
                        smart += [(at, i, KILL_CREDIT, e, 0, c) for i in range(min(cnt, MAX_CREDITS))]
                        conds.append((at, q, c))
                        counts["credits"] += 1
                    continue
                m = re.match(r"item .* \((\d+)\): nothing gives it", b)
                if m:
                    item = int(m.group(1))
                    cnt = next((n(qt["RequiredItemCount%d" % i]) for i in range(1, 7)
                                if n(qt["RequiredItemId%d" % i]) == item), 1)
                    where = self.spot(q, [r for r in poi[q] if n(r["QuestObjectID"]) == item], pts)
                    if where:
                        c = "Stand-in at retail's map marker: quest %d, item %d" % (q, item)
                        at = trigger(where, c)
                        smart.append((at, 0, ADD_ITEM, item, cnt or 1, c))
                        conds.append((at, q, c))
                        counts["items"] += 1
                    continue
                m = re.match(r"source item .* \((\d+)\): nothing gives it", b)
                if m:
                    if not n(qt["StartItem"]):
                        start_item.append((q, int(m.group(1))))
                        counts["start items"] += 1
                    continue
                if b.startswith("event/exploration objective"):
                    ids = {abs(n(qt["RequiredNpcOrGo%d" % i])) for i in range(1, 5)} | \
                          {n(qt["RequiredItemId%d" % i]) for i in range(1, 7)}
                    where = self.spot(q, [r for r in poi[q] if n(r["ObjectiveIndex"]) >= 0
                                          and n(r["QuestObjectID"]) not in ids], pts)
                    if where:
                        explore.append((trigger(where, "Stand-in at retail's map marker: quest %d, exploration" % q), q))
                        counts["explorations"] += 1
            takers = spawned_takers(q)
            if any(b.startswith("no ender") for b in rep.block):
                c = self.taker(q, [r for r in poi[q] if n(r["ObjectiveIndex"]) == -1], pts)
                if c:
                    rel["creature_questender"].append((c, q))
                    takers = [("creature_questender", c)]
                    counts["takers"] += 1
            if any(b.startswith("no giver") for b in rep.block):
                prev = n(w.addon.get(q, {}).get("PrevQuestID"))
                via = spawned_takers(prev) if prev > 0 else []
                for t, e in via or takers:
                    rel[t.replace("questender", "queststarter")].append((e, q))
                if via or takers:
                    counts["givers"] += 1
        self.write(tag, block, dbc, sql, triggers, smart, conds, explore, start_item, rel)
        print("%s: %s" % (tag, ", ".join("%d %s" % (v, c) for c, v in counts.items()) or "nothing to stand in"),
              flush=True)

    @staticmethod
    def write(tag, block, dbc, sql, triggers, smart, conds, explore, start_item, rel):
        q = lambda s: "'%s'" % s.replace("'", "''")
        head = "-- Generated by tools/races/quest_standins.py: change the script, not this file.\n"
        if triggers:
            out = [head + "-- Box area triggers at retail's quest map markers, stand-ins for what scripts did (%s's block "
                   "from %d).\n" % (tag, block),
                   "DELETE FROM `areatrigger` WHERE `id` BETWEEN %d AND %d;" % (block, block + 1999)]
            for at, mp, x, y, z, length, width, comment in triggers:
                out.append("-- %s\nINSERT INTO `areatrigger` SET `id` = %d, `map_id` = %d, `x` = %s, `y` = %s, `z` = %s, "
                           "`radius` = 0, `box_length` = %s, `box_width` = %s, `box_height` = 120, `box_yaw` = 0;"
                           % (comment, at, mp, x, y, z, length, width))
            open(dbc, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
        elif os.path.exists(dbc):
            os.remove(dbc)
        if not (triggers or start_item or any(rel.values())):
            if os.path.exists(sql):
                os.remove(sql)
            return
        hi = block + 1999
        out = [head + "-- Stand-ins for what scripts did in %s's quests: area triggers at retail's map markers give "
               "credits and items or complete explorations, quests hand out their source items, and givers or takers "
               "where the quest had none.\n" % tag,
               "DELETE FROM `smart_scripts` WHERE `source_type` = 2 AND `entryorguid` BETWEEN %d AND %d;" % (block, hi),
               "DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 22 AND `SourceId` = 2 AND `SourceEntry` "
               "BETWEEN %d AND %d;" % (block, hi),
               "DELETE FROM `areatrigger_scripts` WHERE `entry` BETWEEN %d AND %d;" % (block, hi),
               "DELETE FROM `areatrigger_involvedrelation` WHERE `id` BETWEEN %d AND %d;\n" % (block, hi)]
        scripted = sorted({at for at, *_ in smart})
        if scripted:
            out.append("INSERT INTO `areatrigger_scripts` (`entry`, `ScriptName`) VALUES\n%s;\n" % ",\n".join(
                "(%d, 'SmartTrigger')" % at for at in scripted))
            out.append("INSERT INTO `smart_scripts` (`entryorguid`, `source_type`, `id`, `link`, `event_type`, "
                       "`event_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, "
                       "`event_param4`, `event_param5`, `event_param6`, `action_type`, `action_param1`, `action_param2`, "
                       "`action_param3`, `action_param4`, `action_param5`, `action_param6`, `target_type`, `target_param1`, "
                       "`target_param2`, `target_param3`, `target_param4`, `target_x`, `target_y`, `target_z`, `target_o`, "
                       "`comment`) VALUES\n%s;\n" % ",\n".join(
                           "(%d, 2, %d, 0, %d, 0, 100, 0, 0, 0, 0, 0, 0, 0, %d, %d, %d, 0, 0, 0, 0, %d, 0, 0, 0, 0, 0, 0, "
                           "0, 0, %s)" % (at, i, EV_AREATRIGGER, act, p1, p2, TARGET_INVOKER, q(c))
                           for at, i, act, p1, p2, c in smart))
            # each of the trigger's rows (SourceGroup = row id + 1) only for a player on the quest
            ids = collections.defaultdict(list)
            for at, i, *_ in smart:
                ids[at].append(i)
            rows = ["(22, %d, %d, 2, 0, 9, 0, %d, 0, 0, 0, 0, 0, '', %s)" % (i + 1, at, quest, q(c))
                    for at, quest, c in conds for i in ids[at]]
            out.append("INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, "
                       "`ElseGroup`, `ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, "
                       "`ConditionValue3`, `NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES\n"
                       "%s;\n" % ",\n".join(rows))
        if explore:
            out.append("INSERT INTO `areatrigger_involvedrelation` (`id`, `quest`) VALUES\n%s;\n" % ",\n".join(
                "(%d, %d)" % e for e in explore))
        for quest, item in start_item:
            out.append("UPDATE `quest_template` SET `StartItem` = %d WHERE `ID` = %d AND `StartItem` = 0;" % (item, quest))
        if start_item:
            out.append("")
        for t in REL:
            rows = sorted(set(rel[t]))
            if rows:
                out.append("DELETE FROM `%s` WHERE (`id`, `quest`) IN (%s);" % (t, ", ".join("(%d, %d)" % r for r in rows)))
                out.append("INSERT INTO `%s` (`id`, `quest`) VALUES\n%s;\n" % (t, ",\n".join("(%d, %d)" % r for r in rows)))
        open(sql, "w", encoding="utf-8", newline="\n").write("\n".join(out))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cache")
    p.add_argument("modpaks", nargs="+")
    p.add_argument("--tdb", default=TDB)
    p.add_argument("--skip", help="a file of quest ids to leave alone (the dump has another modpak's quest under the id)")
    a = p.parse_args()
    s = Standins(a)
    poi, pts = tdb_pois(a.tdb, set().union(*(modpak_quests(m) for m in a.modpaks)))
    for m in a.modpaks:
        s.run(m, poi, pts)


if __name__ == "__main__":
    main()
