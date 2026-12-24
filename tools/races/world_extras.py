"""legion_world_port.py's extras for a map whose MAPS entry has `extras` (all of them): what makes its NPCs work
beyond standing there, from the same world database (legion_world_port.load_extras puts LegionCore's, BfaCore's and the
Dekk-Cores' tables in Dekk-Core's columns) and TrinityCore's retail TDB (English texts, quest POIs). Retail's looks give way to stock 3.3.5a's where there is a choice.

- quests: the map's zones' (QuestSortID) and those its spawned NPCs give, normal and daily ones (QuestInfoID 0, 266;
  no world quests), whose every objective works with what's ported: kills of spawned creatures (or their KillCredit),
  kill and talk-to credits the ported SmartAI gives, spawned objects, items a spawned creature or chest drops, area
  triggers retail places; given and taken by spawned NPCs or objects. Where C++ did the work there are stand-ins:
  - the phased spawns (retail's quest-progress phases) of the givers, takers and targets with no unphased spawn come
    in for everyone (one per spot)
  - a quest nobody gives (scripts, scenes, auto-accepted after the last quest) is given by the previous quest's
    taker, else by its own
  - a kill or talk-to credit C++ gave (rescues, using an item on an NPC): talking to the friendly NPC (or one whose
    KillCredit it is) gives it, for players on the quest; for kill credits the NPC then despawns for 30 seconds
    unless it gives quests or gossip (world_smart.click_rows)
  - targets C++ held unattackable (flags) can be fought
  Chains skip the quests left out. Texts from TDB
  where it has them (Dekk-Core's are partly Spanish). Level: the top of the quest's zone's band (its QuestSortID's, or
  where its givers stand), min two below the band; money as stock's level-80 quests of the same XP difficulty, no
  retail reputation or currency.
  Gear rewards are left out; the rest of the quests' items come over (icon-only displays)
- creature loot: retail's quest drops and non-gear (trade goods, reagents, grey junk), plus a stock level-80 Northrend
  humanoid's (Icecrown's Ymirheim Defender: world-drop reference, food, cloth scraps; Frostweave for humanoids)
- equipment: each retail weapon / shield becomes a stock "Monster -" item of the same class, subclass and slot
- gossip: menus, options (retail's option kinds as 3.3.5a's) and NPC texts (retail's broadcast texts, English), under
  the map's own ids (menu / text base); retail's conditions where 3.3.5a has the condition type
- vendors: stock Northrend vendors' wares by role (innkeeper, food, general goods, trade supplies, blacksmithing);
  vendors of retail currency gear keep their gossip but sell nothing
- trainers: profession trainers teach stock's Grand Master lists (Dalaran's trainers) of their professions, one combined
  trainer per set of professions (AzerothCore has one trainer per creature)
- flight paths: retail's TaxiNodes / TaxiPath / TaxiPathNode on the map, under free ids below 2048 (the core's taxi
  masks), with stock mounts (wind rider, gryphon)
- SmartAI and creature texts: world_smart.py
Not ported: C++ scripts (Dekk-Core scripts most of its maps in C++) beyond those stand-ins, phases (every ported spawn
is everyone's), items only scripts give, skinning, pickpocketing.
"""
import collections, glob, hashlib, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import retail_world_port as rwp  # noqa: E402
from retail_world_port import n, table  # noqa: E402
import world_smart  # noqa: E402
from cata_gilneas_port import insert, in_list  # noqa: E402
from mop_wandering_isle_port import dbc_ids  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402


def taken(table, column):
    """wi.taken() counting the sibling map modpaks too: flight nodes, paths and area triggers aren't shared."""
    keep, wi.SHARED_WITH = wi.SHARED_WITH, ()
    try:
        return wi.taken(table, column)
    finally:
        wi.SHARED_WITH = keep

AC_WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "azerothcore-wotlk-256-bit", "data", "sql", "base", "db_world"))
EXTRA_TABLES = ("creature_loot_template", "npc_vendor", "gossip_menu", "gossip_menu_option", "npc_text",
                "quest_template", "quest_objectives", "creature_queststarter", "creature_questender",
                "gameobject_queststarter", "gameobject_questender", "quest_offer_reward", "quest_request_items",
                "quest_template_addon", "creature_equip_template", "trainer_spell", "creature_trainer", "conditions",
                "creature_template_gossip", "gameobject_loot_template", "smart_scripts", "creature_text")
TDB_TABLES = ("quest_template", "quest_objectives", "quest_offer_reward", "quest_request_items", "quest_details",
              "quest_poi", "quest_poi_points")
QUEST_INFO = {0, 266}                   # normal and daily quests; world quests and the like need retail's systems
ALLIANCE, HORDE = 469, 67
HUMAN, ORC = 1 << 0, 1 << 1             # retail race mask bits that tell the factions' quests apart
QUEST_MONEY = {0: 0, 1: 7400, 2: 19000, 3: 37000, 4: 58000, 5: 74000, 6: 148000, 7: 222000}   # stock level-80 quests
QUEST_GO_TYPES = {2, 3, 5, 10}
UNATTACKABLE = 0x2 | 0x100 | 0x200 | 0x2000000   # non attackable, immune to players / NPCs, not selectable          # quest giver, chest, generic, goober
QUEST_CONDITIONS = {8, 9, 14, 28, 47}   # condition types whose first value is a quest
# the stock level-80 loot every creature with retail loot gets (Ymirheim Defender's, Icecrown), and humanoids' cloth
STOCK_LOOT = [(0, 1200180, 0, 5, 1, 1), (33445, 0, 2, 0, 1, 1), (33454, 0, 4.8, 0, 1, 1), (0, 1270001, 25, 0, 1, 1),
              (43851, 0, 15.6, 0, 1, 1), (43852, 0, 12.6, 0, 1, 1)]
HUMANOID_LOOT = [(33470, 0, 30, 0, 1, 3)]                 # Frostweave Cloth
VENDOR_ROLES = {"innkeeper": 27042, "food": 29205, "general": 28807, "trade": 28692, "smith": 28716}
# skill line -> stock trainer (Dalaran's Grand Masters)
TRAINER_SKILLS = {171: 122, 164: 59, 333: 114, 202: 89, 182: 71, 773: 119, 755: 111, 165: 64, 186: 78, 393: 102,
                  197: 72, 185: 75}
# retail GossipOptionNpc -> 3.3.5a (OptionIcon, OptionType, OptionNpcFlag)
OPTION_NPC = {0: (0, 1, 1), 1: (1, 3, 0x80), 2: (2, 4, 0x2000), 3: (3, 5, 0x10), 4: (0, 6, 0x4000), 5: (5, 8, 0x10000),
              6: (6, 9, 0x20000), 7: (0, 10, 0x200), 8: (8, 11, 0x80000), 9: (9, 12, 0x100000),
              10: (0, 13, 0x200000), 12: (0, 14, 0x400000)}
HORDE_MOUNT, ALLIANCE_MOUNT = 2224, 541       # stock wind rider, gryphon
TAXI_LIMIT = 2048
WOWHEAD_TODO = "D:/wow-scratch/wowhead-q/todo"   # select's lists of the quests only a missing giver or taker keeps out
# words too common in names and quest texts to tell an NPC by
GENERIC_WORDS = {"the", "and", "with", "from", "that", "this", "your", "have", "will", "they", "them", "their",
                 "here", "there", "what", "when", "into", "about", "guard", "soldier", "scout", "worker", "citizen",
                 "villager", "captain", "commander", "keeper", "master", "elder", "warden", "agent", "lord", "lady"}
WHE_COMMON = os.path.normpath(os.path.join(HERE, "..", "..", "..", "WHE-common"))
# map -> its tiles' folder in its WHE-common patch (World/Maps/<folder>), for the heights of the stand-in area triggers
TILE_DIRS = {1220: "Troll Raid", 1669: "Argus", 1643: "KulTiras", 1642: "Zandalar", 1116: "Draenor", 2444: "DragonIsles",
             1718: "Nazjatar", 2222: "Shadowlands", 2552: "KhazAlgar", 2601: "KhazAlgarUnderground", 2694: "Harandar",
             2738: "Karesh"}
VAL = re.compile(r"\s*('(?:[^'\\]|\\.)*'|NULL|[^,]+)\s*(?:,|$)")


def ac_rows(name):
    """AzerothCore's own world table (its data/sql/base dump, one row per line) as dicts of strings."""
    txt = open(os.path.join(AC_WORLD, name + ".sql"), encoding="utf8", errors="replace").read()
    cols = re.findall(r"^\s+`(\w+)`", txt[txt.find("CREATE TABLE"):txt.find("ENGINE=")], re.M)
    out = []
    for line in txt.splitlines():
        if line.startswith("(") and line.rstrip().endswith(("),", ");")):
            vals = [v.group(1) for v in VAL.finditer(line.rstrip()[1:-2])]
            vals = [None if v == "NULL" else v[1:-1].replace("\\'", "'") if v.startswith("'") else v for v in vals]
            if len(vals) == len(cols):
                out.append(dict(zip(cols, vals)))
    return out


TDB_HOTFIXES = "D:/wow-scratch/tdb/TDB_full_hotfixes_1210.26091_2026_09_09.sql"
TDB_BROADCAST = "D:/wow-scratch/forever-world-db/tdb_broadcast.pickle"   # forever_world_port.py's cache of it


def broadcast_texts(csv_dir):
    """ID -> BroadcastText row: the CSV export (wago.tools stops at ~10,000 rows) and TDB's hotfixes' broadcast_text."""
    out = dict(table(csv_dir, "BroadcastText"))
    for r in rwp.tdb_tables(TDB_HOTFIXES, TDB_BROADCAST, {"broadcast_text"}).get("broadcast_text", []):
        out.setdefault(r["ID"], dict(Text_lang=r["Text"] or "", Text1_lang=r["Text1"] or "", ID=r["ID"]))
    return out


def world_map_areas():
    """(map, zone) -> WorldMapArea id from the modpaks' worldmaparea rows (F-149's retail maps; zone 0 = continent)."""
    out = {}
    for path in glob.glob(os.path.join(HERE, "..", "..", "modpaks", "F-*", "dbc", "*worldmaparea*.sql")):
        for m in re.finditer(r"`id` = (\d+),\s*`map_id` = (\d+),\s*`area_id` = (\d+)", open(path, encoding="utf8").read()):
            out.setdefault((int(m.group(2)), int(m.group(3))), int(m.group(1)))
    return out


def pick(candidates, key):
    """A stable choice among candidates for a retail id (the same retail item, the same stock item)."""
    return candidates[int(hashlib.md5(str(key).encode()).hexdigest(), 16) % len(candidates)]


class Extras(world_smart.Smart):
    """Mixed into LegionPort: select() runs in __init__ between the creature and object spawns, write_extras() last."""

    # ---- selection (before the object spawns and the items) --------------------------------------------------------
    def select(self, x, tdb):
        m, ex = self.m, self.m["extras"]
        self.x, self.tq = x, tdb
        self.csv_item = table(self.a.csv_dir, "Item")
        self.csv_sparse = table(self.a.csv_dir, "ItemSparse")
        S = {n(r["id"]) for r in self.spawns}
        # phased spawns (retail's quest-progress phases) of NPCs nothing unphased spawns: those the quests need come in
        phased = collections.defaultdict(list)
        for r in getattr(self, "phased_spawns", ()):
            if n(r["id"]) not in S:
                phased[n(r["id"])].append(r)
        P = set(phased)
        # NPCs and objects the realm already spawns there (F-178: quests of stock NPCs): givers, takers, kills
        present, present_g = ex.get("present", set()), ex.get("present_gos", set())
        credit = collections.defaultdict(set)
        for e in S | P:
            for k in ("KillCredit1", "KillCredit2"):
                if n(self.ct[e].get(k)):
                    credit[n(self.ct[e][k])].add(e)
        maps = m.get("maps", (self.a.map,))
        G = {n(r["id"]) for r in self.t["gameobject"] if n(r["map"]) in maps and n(r["zoneId"]) not in m["skip_zones"]}
        G |= present_g
        diff = {n(r["Entry"]): r for r in self.t["creature_template_difficulty"] if r["DifficultyID"] == "0"}
        self.lootid = {e: n(diff[e]["LootID"]) for e in S | P | present if e in diff and n(diff[e]["LootID"])}
        self.cloot = collections.defaultdict(list)
        for r in x["creature_loot_template"]:
            self.cloot[n(r["Entry"])].append(r)
        self.gloot = collections.defaultdict(list)
        for r in x["gameobject_loot_template"]:
            self.gloot[n(r["Entry"])].append(r)
        drops = collections.defaultdict(set)              # item -> ('c', creature) / ('g', chest object)
        for e, l in self.lootid.items():
            for r in self.cloot[l]:
                drops[n(r["Item"])].add(("c", e))
        for g in G:
            t = self.got.get(g)
            if t and n(t["type"]) == 3:
                for r in self.gloot[n(t["Data1"])]:
                    drops[n(r["Item"])].add(("g", g))
        rel = {}
        for k in ("creature_queststarter", "creature_questender", "gameobject_queststarter", "gameobject_questender"):
            rel[k] = collections.defaultdict(set)
            for r in x[k]:
                rel[k][n(r["quest"])].add(n(r["id"]))
        qt = {n(r["ID"]): r for r in x["quest_template"]}
        self.qaddon = {n(r["ID"]): r for r in x["quest_template_addon"]}
        objs = collections.defaultdict(list)
        for o in sorted(x["quest_objectives"], key=lambda o: (n(o["QuestID"]), n(o["StorageIndex"]), n(o["Order"]))):
            objs[n(o["QuestID"])].append(o)
        at = table(self.a.csv_dir, "AreaTrigger")
        attackable = lambda e: not n(self.ct[e]["unit_flags"]) & UNATTACKABLE

        def friendly(e):
            """friendly to players as ported: 35, or a stock faction friendly to a player group."""
            ft = rwp.FACTIONS.get(n(self.ct[e]["faction"]), n(self.ct[e]["faction"]))
            r = self.rft.get(str(ft))
            if ft not in self.stock_ft:
                return not (r and n(r["EnemyGroup"]) & 1)
            return bool(r and n(r["FriendGroup"]) & 7)
        smart = self.smart_credits(S | P | present, G)   # SmartAI kill credits (ported with the scripts)
        named = lambda g: world_smart.english(self.got[g]["name"])   # LegionCore's own objects: Russian names
        here_g = lambda ids: {g for g in ids & G if n(self.got[g]["type"]) in QUEST_GO_TYPES and named(g)} if ids else set()
        zones = set(m["zone_levels"]) | ({ex["zone"]} if ex.get("zone") else set())
        shown = lambda e: e in self.ct and e in self.wdb and any(n(self.wdb[e]["Displayid%d" % i]) for i in range(1, 5))
        self.spot_of = self.objective_spots(tdb, maps)
        self.infer_takers(rel, qt, objs, zones, maps, tdb, phased)
        self.spot_base, self.spot_ids, self.spot_rows = ex["trainer"] * 20, [], []   # the map's trigger block: tag x 2000
        portable = lambda i: i in self.stock_items or (str(i) in self.csv_item and str(i) in self.csv_sparse)

        def judge(S):
            """quest -> (template, objects, credit-only creatures, click credits, givers, takers, NPCs it uses), and
            quest -> why for the rest, with S the spawned creatures."""
            here_c = lambda ids: ids & (S | present)
            # the core gives kill credit only for kills: our NPCs that aren't friendly (their unattackable flags go,
            # C++ held them), the realm's own that aren't scripted or unattackable
            killable = lambda e: (e in S and not friendly(e)) or (
                e in present and not self.ct[e]["ScriptName"] and attackable(e))
            cand = {q for q, r in qt.items() if n(r["QuestSortID"]) in zones}
            cand |= {q for q in rel["creature_queststarter"] if rel["creature_queststarter"][q] & (S | present)}
            cand -= ex.get("skip_quests", set())
            kept, why_of = {}, {}
            for q in sorted(cand):
                r = qt.get(q)
                why = None
                if not r:
                    why = "quests Dekk-Core has no template for"
                elif n(r["QuestInfoID"]) not in QUEST_INFO:
                    why = "world quests and other retail-only kinds (QuestInfoID %s)" % r["QuestInfoID"]
                elif n(r["QuestType"]) > 2:
                    why = "world quests (QuestType 3)"
                elif n(self.qaddon.get(q, {}).get("AllowableClasses")) and \
                        not n(self.qaddon[q]["AllowableClasses"]) & rwp.CLASS_MASK:
                    why = "quests only for classes 3.3.5a lacks"
                gos, creatures, clicks, uses, spots = set(), set(), set(), set(), set()
                npc = items = 0
                for o in objs[q] if not why else ():
                    t, oid = n(o["Type"]), n(o["ObjectID"])
                    if t in (0, 3):
                        npc += 1
                        if t == 0 and oid in S | present and killable(oid):
                            uses.add(oid)
                            continue
                        src = {c for c in credit.get(oid, ()) if killable(c)} if t == 0 else set()
                        if src and shown(oid):
                            creatures.add(oid)
                            uses |= src
                            continue
                        if smart.get(oid) and (oid in S or shown(oid)):
                            if oid not in S:
                                creatures.add(oid)      # a credit-only creature: its template comes along
                            uses |= smart[oid] & S
                            continue
                        # C++ gave the credit (rescues, talk-to, use an item on): talking to the NPC gives it here
                        click = ({oid} if oid in S else set()) | (credit.get(oid, set()) & S)
                        if click and (oid in S or shown(oid)):
                            if oid not in S:
                                creatures.add(oid)
                            clicks |= {(c, oid, t == 0) for c in click}
                            uses |= click
                            continue
                        if (q, oid) in self.spot_of and shown(oid):     # retail's map marks the spot: reach it
                            if oid not in S:
                                creatures.add(oid)
                            spots.add(oid)
                            continue
                        why = "kill objectives nothing spawned gives (credit-only creatures)" if t == 0 else \
                            "talk-to objectives of NPCs not spawned"
                    elif t == 2:
                        npc += 1
                        if oid in G and oid in self.got and named(oid):
                            gos.add(oid)
                            continue
                        why = "object objectives of objects not spawned (or without an English name)"
                    elif t == 1:
                        items += 1
                        src = {(k, g) for k, g in drops.get(oid, set()) if (k == "c" and g in S | present) or
                               (k == "g" and named(g))}
                        if src and portable(oid):
                            gos |= {g for k, g in src if k == "g"}
                            uses |= {g for k, g in src if k == "c"}
                            continue
                        if (q, oid) in self.spot_of and portable(oid):  # a script gave it there: reaching it does
                            spots.add(oid)
                            continue
                        why = "item objectives nothing spawned drops (scripted or given)"
                    elif t == 19:
                        if str(oid) in at:
                            continue
                        why = "area triggers retail doesn't place"
                    else:
                        why = "objective types 3.3.5a lacks (criteria trees, progress bars, pet battles, ...)"
                    if why:
                        break
                if not why and (npc > 4 or items > 6):
                    why = "quests with more objectives than 3.3.5a holds"
                giver_c, giver_g = here_c(rel["creature_queststarter"][q]), here_g(rel["gameobject_queststarter"][q])
                taker_c, taker_g = here_c(rel["creature_questender"][q]), here_g(rel["gameobject_questender"][q])
                if not why and not giver_c | giver_g:
                    # a script, scene or the last quest's completion gave it: the previous quest's taker gives it
                    # here, else its own taker
                    prev = n(self.qaddon.get(q, {}).get("PrevQuestID"))
                    if prev > 0:
                        giver_c = here_c(rel["creature_questender"][prev])
                        giver_g = here_g(rel["gameobject_questender"][prev])
                    if not giver_c | giver_g:
                        giver_c, giver_g = set(taker_c), set(taker_g)
                if not why and not giver_c | giver_g:
                    why = "quests nobody spawned gives or takes"
                elif not why and not taker_c | taker_g:
                    why = "quests nobody spawned takes"
                if why:
                    why_of[q] = why
                else:
                    kept[q] = (r, gos, creatures, clicks, (giver_c, giver_g), (taker_c, taker_g),
                               uses | giver_c | taker_c, spots)
            return kept, why_of
        # first with every phased NPC, then only with those the quests it keeps use
        kept, _ = judge(S | P)
        need = set().union(*(k[6] for k in kept.values())) & P if kept else set()
        for e in sorted(need):
            here = []
            for r in phased[e]:                 # one spawn per spot: retail repeats NPCs per quest phase
                xy = (n(r["position_x"]), n(r["position_y"]))
                if all((xy[0] - a) ** 2 + (xy[1] - b) ** 2 > 15 ** 2 for a, b in here):
                    here.append(xy)
                    self.spawns.append(r)
        if need:
            self.dropped["phased spawns brought in for the quests (entries)"] += sorted(need)
        S |= need
        self.S = S
        kept, why_of = judge(S)
        for q, why in why_of.items():
            self.dropped["quests: " + why].append(q)
        # the quests only a giver or taker keeps out: Wowhead links, for saving the pages by hand
        os.makedirs(WOWHEAD_TODO, exist_ok=True)
        with open(os.path.join(WOWHEAD_TODO, "%s.txt" % self.m["tag"]), "w", encoding="utf8") as f:
            f.writelines("https://www.wowhead.com/quest=%d\n" % q for q, why in sorted(why_of.items())
                         if why.startswith("quests nobody spawned"))
        self.quests, self.keep_gos, self.credits, self.objectives = {}, set(), set(), {}
        self.extra_creatures, self.clicks, self.unflag, self.spots = set(), collections.defaultdict(set), set(), {}
        for q, (r, gos, creatures, clicks, (gc, gg), (tc, tg), uses, spots) in kept.items():
            if spots:
                self.spots[q] = spots
            self.quests[q] = r
            self.objectives[q] = objs[q]
            self.keep_gos |= gos | gg | tg
            self.extra_creatures |= creatures
            rel["creature_queststarter"][q] |= gc     # the stand-in givers too
            rel["gameobject_queststarter"][q] |= gg
            for c, oid, rescue in clicks:
                self.clicks[c].add((oid, q, rescue))
            self.unflag |= {e for e in uses if e in S and not friendly(e) and not attackable(e)}
        if self.clicks:
            self.dropped["NPCs that give a C++ script's credit when talked to here"] += sorted(self.clicks)
        if self.unflag:
            self.dropped["quest NPCs C++ held unattackable, attackable here"] += sorted(self.unflag)
        if self.spots:
            self.dropped["quests with objectives done by reaching retail's map marker (area trigger)"] += sorted(self.spots)
        self.rel = {k: {q: v for q, v in d.items() if q in self.quests} for k, d in rel.items()}
        # each quest's zone: its own QuestSortID when that's one of the map's zones, else where most of its givers stand
        spawn_zone = collections.defaultdict(collections.Counter)
        for r in self.spawns:
            spawn_zone[n(r["id"])][n(r["zoneId"])] += 1
        self.quest_zone = {}
        for q, r in self.quests.items():
            z = n(r["QuestSortID"])
            if z not in zones:
                c = sum((spawn_zone[e] for e in rel["creature_queststarter"][q]), collections.Counter())
                z = next((z for z, _ in c.most_common() if z in zones), ex.get("zone") or 0)
            self.quest_zone[q] = z
        # objective id -> (quest, slot), as write_quests numbers them (gossip conditions, written first, need them)
        self.objective_slot = {}
        for q in self.quests:
            k = 0
            for o in self.objectives[q]:
                if n(o["Type"]) in (0, 2, 3):
                    self.objective_slot[n(o["ID"])], k = (q, k), k + 1
        # kill credits: the credit targets ported quests ask for
        targets = {n(o["ObjectID"]) for q in self.quests for o in self.objectives[q] if n(o["Type"]) in (0, 3)}
        self.credits = targets
        summons, self.smart_items = self.smart_extras(S | present)
        self.extra_creatures |= {e for e in summons if e in self.ct and e in self.wdb and e not in self.stock_creatures
                                 and any(n(self.wdb[e]["Displayid%d" % i]) for i in range(1, 5))}
        self.extra_creatures -= S
        self.prepare_npcs()
        return self.keep_gos

    def objective_spots(self, tq, maps):
        """(quest, objective's creature or item) -> (map, x, y, z, length, width): a box around retail's quest POI blob
        for it (30-150 yards a side), z the terrain's at its middle (TILE_DIRS), else the nearest source spawn's within 150 yards (none: no
        spot)."""
        pts = collections.defaultdict(list)
        for r in tq.get("quest_poi_points", []):
            pts[(n(r["QuestID"]), n(r["Idx1"]))].append((n(r["X"]), n(r["Y"])))
        grid = collections.defaultdict(list)
        for r in self.t["creature"] + self.t["gameobject"]:
            if n(r["map"]) in maps:
                x, y = n(r["position_x"]), n(r["position_y"])
                grid[(n(r["map"]), int(x // 150), int(y // 150))].append((x, y, n(r["position_z"])))
        side = lambda d: min(max(d + 20, 30), 150)
        out = {}
        for r in sorted(tq.get("quest_poi", []), key=lambda r: (n(r["QuestID"]), n(r["Idx1"]))):
            mp, key = n(r["MapID"]), (n(r["QuestID"]), n(r["QuestObjectID"]))
            p = pts.get((key[0], n(r["Idx1"])))
            if mp not in maps or not key[1] or key in out or not p:
                continue
            xs, ys = [a for a, _ in p], [b for _, b in p]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            near = [((x - cx) ** 2 + (y - cy) ** 2, z) for i in (-1, 0, 1) for j in (-1, 0, 1)
                    for x, y, z in grid[(mp, int(cx // 150) + i, int(cy // 150) + j)]]
            d, z = min(near) if near else (None, None)
            ground = self.ground_at(mp, cx, cy)
            z = ground if ground is not None else z if d is not None and d <= 150 ** 2 else None
            if z is not None:
                out[key] = (mp, cx, cy, z, side(max(xs) - min(xs)), side(max(ys) - min(ys)))
        return out

    def infer_takers(self, rel, qt, objs, zones, maps, tq, phased):
        """Takers for the map's quests the source names none for (TDB's Khaz Algar, Harandar, ...): the NPC standing
        within 40 yards of the middle of retail's turn-in marker (quest POI, objective -1) whose name the quest's texts
        name, else the nearest quest giver (npcflag 2) within 15 yards. Added to rel; the givers then follow from the
        chain (select's stand-in givers)."""
        pts = collections.defaultdict(list)
        for r in tq.get("quest_poi_points", []):
            pts[(n(r["QuestID"]), n(r["Idx1"]))].append((n(r["X"]), n(r["Y"])))
        turn_in = {}
        for r in sorted(tq.get("quest_poi", []), key=lambda r: (n(r["QuestID"]), n(r["Idx1"]))):
            k = (n(r["QuestID"]), n(r["Idx1"]))
            if n(r["ObjectiveIndex"]) == -1 and n(r["MapID"]) in maps and k in pts and k[0] not in turn_in:
                xs, ys = [a for a, _ in pts[k]], [b for _, b in pts[k]]
                turn_in[k[0]] = (n(r["MapID"]), (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        grid = collections.defaultdict(list)
        for r in self.spawns + [r for rs in phased.values() for r in rs]:
            e = n(r["id"])
            grid[(n(r["map"]), int(n(r["position_x"]) // 40), int(n(r["position_y"]) // 40))].append(
                (n(r["position_x"]), n(r["position_y"]), e))
        texts = collections.defaultdict(str)
        for k, cols in (("quest_template", ("LogTitle", "LogDescription", "QuestDescription", "QuestCompletionLog",
                                            "AreaDescription")),
                        ("quest_offer_reward", ("RewardText",)), ("quest_request_items", ("CompletionText",))):
            for r in list(self.x.get(k, [])) + list(tq.get(k, [])):
                texts[n(r["ID"])] += " " + " ".join(r.get(c) or "" for c in cols)
        for q, o in objs.items():
            texts[q] += " " + " ".join(x["Description"] or "" for x in o)
        words = lambda s: {w for w in re.findall(r"[A-Za-z'-]{4,}", s.lower())} - GENERIC_WORDS
        inferred = []
        for q, r in sorted(qt.items()):
            if n(r["QuestSortID"]) not in zones or n(r["QuestInfoID"]) not in QUEST_INFO or n(r["QuestType"]) > 2:
                continue
            if not rel["creature_questender"][q] and not rel["gameobject_questender"][q] and q in turn_in:
                mp, cx, cy = turn_in[q]
                said = texts[q].lower()
                best = None
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        for x, y, e in grid[(mp, int(cx // 40) + i, int(cy // 40) + j)]:
                            d = math.hypot(x - cx, y - cy)
                            name = (self.wdb.get(e) or {}).get("Name1") or ""
                            named = bool(name) and (name.lower() in said or words(name) & words(said))
                            if d <= 40 and (named or (d <= 15 and n(self.ct[e]["npcflag"]) & 2)):
                                rank = (not named, d)
                                if best is None or rank < best[0]:
                                    best = (rank, e)
                if best:
                    rel["creature_questender"][q].add(best[1])
                    inferred.append(q)
        if inferred:
            self.dropped["quest takers inferred from retail's turn-in marker and the quest's texts"] += inferred

    def ground_at(self, mp, x, y):
        """The tiles' ground height at (x, y) on map mp, or on the map a moved island went to (Siren Isle), or None."""
        if not hasattr(self, "adt"):
            self.adt = {}
        to, dx, dy = self.m.get("move") or (mp, 0.0, 0.0)
        for m, px, py in ((mp, x, y), (to, x + dx, y + dy)):
            for d in glob.glob(os.path.join(WHE_COMMON, "patch-*.MPQ", "World", "Maps", TILE_DIRS.get(m, "-"))):
                z = self.terrain_z(px, py, d)
                if z is not None:
                    return z
        return None

    def portable(self, i):
        """Items that work without retail's systems: stock ones, trade goods, reagents, quest items, grey junk."""
        if i in self.stock_items:
            return True
        r = self.csv_item.get(str(i))
        if not r or n(r["InventoryType"]):
            return False
        c, s = n(r["ClassID"]), n(r["SubclassID"])
        return c in (5, 7, 12) or (c == 15 and s == 0)

    def extra_items(self):
        """Retail items the quests, loot and chests use (port_items gives them icon-only displays)."""
        out = set()
        self.objective_items = {n(o["ObjectID"]) for q in self.quests for o in self.objectives[q] if n(o["Type"]) == 1}
        for q, s in self.quests.items():
            out |= {n(s[k]) for k in ["StartItem"] + ["RewardItem%d" % i for i in range(1, 5)]
                    + ["ItemDrop%d" % i for i in range(1, 5)] + ["RewardChoiceItemID%d" % i for i in range(1, 7)]}
        out = {i for i in out if i and self.portable(i)} | self.objective_items
        out |= {i for i in getattr(self, "smart_items", ()) if self.portable(i)}
        for rows in [self.cloot[l] for l in self.lootid.values()] + \
                [self.gloot[n(self.got[g]["Data1"])] for g in self.keep_gos if n(self.got[g]["type"]) == 3]:
            for r in rows:
                i = n(r["Item"])
                if n(r["Reference"]) or not i:
                    continue
                if n(r["QuestRequired"]) and i not in self.objective_items:
                    continue
                if i in self.objective_items or self.portable(i):
                    out.add(i)
        return out - self.stock_items

    # ---- NPC roles (before the templates are written) -------------------------------------------------------------
    def prepare_npcs(self):
        x, ex = self.x, self.m["extras"]
        # gossip: the spawned NPCs' menus and every menu their options lead to
        first = {}
        for r in sorted(x["creature_template_gossip"], key=lambda r: n(r["MenuID"])):
            if n(r["CreatureID"]) in self.S:
                first.setdefault(n(r["CreatureID"]), n(r["MenuID"]))
        options = collections.defaultdict(list)
        for r in x["gossip_menu_option"]:
            options[n(r["MenuID"])].append(r)
        menus, todo = set(), list(first.values())
        while todo:
            mid = todo.pop()
            if mid in menus:
                continue
            menus.add(mid)
            todo += [n(o["ActionMenuID"]) for o in options[mid] if n(o["ActionMenuID"])]
        self.menu_id = {mid: ex["menu"] + k for k, mid in enumerate(sorted(menus))}
        self.creature_menu = {e: self.menu_id[mid] for e, mid in first.items()}
        self.options = options
        # vendors and trainers
        self.vendor_role, self.trainer_of = {}, {}
        wares = collections.defaultdict(list)
        for r in x["npc_vendor"]:
            if n(r["entry"]) in self.S:
                wares[n(r["entry"])].append(r)
        for e, rows in wares.items():
            self.vendor_role[e] = self.role(e, rows)
        skills = collections.defaultdict(collections.Counter)
        for r in x["trainer_spell"]:
            skills[n(r["TrainerId"])][n(r["ReqSkillLine"])] += 1
        by_creature = collections.defaultdict(set)
        for r in x["creature_trainer"]:
            if n(r["CreatureID"]) in self.S:
                top = [s for s, _ in skills[n(r["TrainerID"])].most_common() if s in TRAINER_SKILLS]
                if top:
                    by_creature[n(r["CreatureID"])].add(top[0])
        sets = sorted({tuple(sorted(v)) for v in by_creature.values()})
        self.trainer_sets = {s: ex["trainer"] + k for k, s in enumerate(sets)}
        self.trainer_of = {e: self.trainer_sets[tuple(sorted(v))] for e, v in by_creature.items()}
        # quest givers
        self.questgivers = set().union(*self.rel["creature_queststarter"].values(), *self.rel["creature_questender"].values()) \
            if self.quests else set()

    def role(self, e, rows):
        c = self.ct[e]
        sub = (c.get("subname") or "")
        if n(c["npcflag"]) & 0x10000 or "Innkeeper" in sub:
            return "innkeeper"
        gold = [n(r["item"]) for r in rows if not n(r["ExtendedCost"]) and n(r["type"]) == 1]
        cls = collections.Counter((n(self.csv_item[str(i)]["ClassID"]), n(self.csv_item[str(i)]["SubclassID"]))
                                  for i in gold if str(i) in self.csv_item)
        if "Blacksmithing" in sub:
            return "smith"
        if "General Goods" in sub:
            return "general"
        if "Food" in sub or "Brew" in sub or (cls and cls.most_common(1)[0][0] == (0, 5)):
            return "food"
        if "Profession" in sub or (cls and cls.most_common(1)[0][0][0] == 7):
            return "trade"
        return None

    def template_extra(self, e, row):
        """creature_template row: kill credits, gossip menu, npc flags, loot id."""
        src = self.orig.get(e, e)
        c = self.ct[src]
        credits = [n(c.get(k)) for k in ("KillCredit1", "KillCredit2")]
        row[4], row[5] = [k if k in self.credits else 0 for k in credits]
        row[9] = self.creature_menu.get(src, 0)
        flags = row[14]
        if src in self.questgivers:
            flags |= 0x2
        if src in self.trainer_of:
            flags |= 0x10 | 0x40
        if n(c["npcflag"]) & 0x2000 and self.taxi_ok:
            flags |= 0x2000
        if not self.vendor_role.get(src):
            flags &= ~0x80
        if src in self.clicks:
            flags |= 0x1                                # gossip: talking to it gives the credit (world_smart)
            row[28] &= ~0x2000000
        if src in self.unflag:
            row[28] &= ~UNATTACKABLE
        row[14] = flags
        if src in self.lootid:
            row[34] = e
        self.prepare_smart()
        if e in self.smart_ai:
            row[41] = "SmartAI"

    def equipment_of(self, e):
        return 1 if self.equip.get(self.orig.get(e, e)) else 0

    # ---- writing --------------------------------------------------------------------------------------------------
    def our(self, kind, retail):
        return self.renamed[kind].get(retail, retail)

    def write_extras(self):
        self.write_equipment()
        self.write_loot()
        self.write_gossip()
        self.write_vendors()
        self.write_trainers()
        self.write_quests()
        self.write_smart()
        self.write_taxi()
        cols = ("SourceTypeOrReferenceId SourceGroup SourceEntry SourceId ElseGroup ConditionTypeOrReference "
                "ConditionTarget ConditionValue1 ConditionValue2 ConditionValue3 NegativeCondition ErrorType ErrorTextId "
                "ScriptName Comment").split()
        ex = self.m["extras"]
        seen = set()     # AzerothCore's key: the first ten columns
        self.conditions = [r for r in self.conditions if tuple(r[:10]) not in seen and not seen.add(tuple(r[:10]))]
        self.write("60_conditions", insert("conditions", cols, self.conditions,
                                           "DELETE FROM `conditions` WHERE (`SourceTypeOrReferenceId` = 19 AND `SourceEntry` IN %s)"
                                           " OR (`SourceTypeOrReferenceId` IN (14, 15) AND `SourceGroup` BETWEEN %d AND %d)"
                                           " OR (`SourceTypeOrReferenceId` = 22 AND `SourceId` = 0 AND `SourceGroup` > 900"
                                           " AND `SourceEntry` IN %s)"
                                           " OR (`SourceTypeOrReferenceId` = 22 AND `SourceId` = 2 AND `SourceEntry` BETWEEN %d AND %d);"
                                           % (in_list(self.quests or [0]), ex["menu"], ex["menu"] + 99999,
                                              in_list(sorted(set(getattr(self, "click_sources", ()))) or [0]),
                                              self.spot_base, self.spot_base + 1999),
                                           "The quests' availability (19, team and retail's), the gossip's (14, 15) and the stand-in credits' (22)"))

    def prepare_equipment(self):
        """retail equipment -> stock "Monster -" items of the same class, subclass and slot."""
        stock = dbc_ids("Item")
        cand = collections.defaultdict(list)
        loose = collections.defaultdict(list)
        for r in ac_rows("item_template"):
            if (r["name"] or "").startswith("Monster - ") and int(r["entry"]) in stock:
                k = (int(r["class"]), int(r["subclass"]))
                cand[k + (int(r["InventoryType"]),)].append(int(r["entry"]))
                loose[k].append(int(r["entry"]))
        def stock_item(i):
            if not i:
                return 0
            if i in self.stock_items and i in stock:
                return i
            r = self.csv_item.get(str(i))
            if not r:
                return 0
            k = (n(r["ClassID"]), n(r["SubclassID"]))
            c = cand.get(k + (n(r["InventoryType"]),)) or loose.get(k)
            return pick(sorted(c), i) if c else 0
        self.equip = {}
        for r in self.x["creature_equip_template"]:
            e = n(r["CreatureID"])
            if e in self.S and n(r["ID"]) == 1:
                items = [stock_item(n(r["ItemID%d" % k])) for k in (1, 2, 3)]
                if any(items):
                    self.equip[e] = items

    def write_equipment(self):
        rows = [[self.our("creature_template", e), 1] + items + [0] for e, items in sorted(self.equip.items())]
        self.write("16_creature_equip_template", insert(
            "creature_equip_template", "CreatureID ID ItemID1 ItemID2 ItemID3 VerifiedBuild".split(), rows,
            "DELETE FROM `creature_equip_template` WHERE `CreatureID` IN %s;" % in_list(r[0] for r in rows) if rows else None,
            "Retail's weapons and shields as stock \"Monster -\" items of the same kind"))

    def loot_rows(self, entry, rows, comment):
        out = []
        for r in rows:
            i = n(r["Item"])
            if n(r["Reference"]) or not i:
                continue
            if n(r["QuestRequired"]) and i not in self.objective_items:
                continue
            here = self.item(i)
            if not here:
                continue
            out.append([entry, here, 0, max(n(r["Chance"]), 0.01) if not n(r["GroupId"]) else n(r["Chance"]),
                        int(bool(n(r["QuestRequired"]))), 1, n(r["GroupId"]), max(1, n(r["MinCount"])),
                        max(1, n(r["MaxCount"])), comment])
        return out

    def write_loot(self):
        rows = []
        for src, l in sorted(self.lootid.items()):
            e = self.our("creature_template", src)
            if e not in self.entries:
                continue
            name = self.wdb[src]["Name1"]
            mine = self.loot_rows(e, self.cloot[l], name)
            have = {r[1] for r in mine}
            for item, ref, chance, group, lo, hi in STOCK_LOOT + (HUMANOID_LOOT if n(self.wdb[src]["Type"]) == 7 else []):
                if item not in have:
                    mine.append([e, item or ref, ref, chance, 0, 1, group, lo, hi, "%s (stock level-80 loot)" % name])
            rows += mine
        self.write("50_creature_loot_template", insert(
            "creature_loot_template", "Entry Item Reference Chance QuestRequired LootMode GroupId MinCount MaxCount "
            "Comment".split(), rows,
            "DELETE FROM `creature_loot_template` WHERE `Entry` IN %s;" % in_list({r[0] for r in rows}) if rows else None,
            "Retail's quest drops and non-gear loot, and a stock level-80 Northrend creature's"))

    def go_extra(self, e, typ, data):
        """A quest object's template data (3.3.5a's layout) and its chest loot."""
        src = self.orig.get(e, e)
        lock = data[0] if data[0] in self.stock_locks else 0
        loot = []
        if typ == 3:
            loot = self.loot_rows(e, self.gloot[data[1]], self.got[src]["name"])
            data = [lock, e if loot else 0] + data[2:6] + [0, 0, data[8] if data[8] in self.quests else 0] \
                + data[9:14] + [0] + data[15:17] + [0] * 7
        elif typ == 10:
            data = [lock, data[1] if data[1] in self.quests else 0, 0, data[3], 0, data[5], data[6], 0, 0, 0,
                    data[10] if data[10] in self.stock_spells else 0, data[11]] + [0] * 12
        else:
            data = [lock] + [0] * 23
        return typ, data, loot

    def menu_text(self, bt_id, fallback):
        b = self.bt.get(str(bt_id)) if bt_id else None
        return (b and (b["Text_lang"] or b["Text1_lang"])) or world_smart.english(fallback) or ""

    def write_gossip(self):
        x, ex = self.x, self.m["extras"]
        self.bt = getattr(self, "bt", None) or broadcast_texts(self.a.csv_dir)
        texts = {n(r["ID"]): r for r in x["npc_text"]}
        menus, npc_text, opts = [], [], []
        text_id = self.text_id = {}
        for r in sorted(x["gossip_menu"], key=lambda r: (n(r["MenuID"]), n(r["TextID"]))):
            mid = n(r["MenuID"])
            if mid not in self.menu_id or n(r["TextID"]) not in texts:
                continue
            t = n(r["TextID"])
            if t not in text_id:
                text_id[t] = ex["menu"] + len(text_id)
                row = [text_id[t]]
                tr = texts[t]
                for k in range(8):
                    b = self.bt.get(tr["BroadcastTextID%d" % k]) if n(tr["BroadcastTextID%d" % k]) else None
                    male = b and (b["Text_lang"] or b["Text1_lang"]) or ""
                    female = b and (b["Text1_lang"] or b["Text_lang"]) or ""
                    row += [male or None, female or None, 0, 0, n(tr["Probability%d" % k]) if b else 0] + [0] * 6
                npc_text.append(row + [0])
            menus.append([self.menu_id[mid], text_id[t]])
        for mid in sorted(self.menu_id):
            seen = set()  # retail repeats options per faction behind conditions this port drops
            for o in sorted(self.options[mid], key=lambda o: n(o["OptionID"])):
                key = (o.get("OptionNpc", o.get("OptionType")), o["OptionText"], o["ActionMenuID"])
                if key in seen:
                    continue
                seen.add(key)
                kind = (n(o["OptionIcon"]), n(o["OptionType"]), n(o["OptionNpcFlag"])) if "OptionType" in o \
                    and n(o["OptionType"]) <= 19 else OPTION_NPC.get(n(o.get("OptionNpc")))
                if not kind:
                    self.dropped["gossip options of kinds 3.3.5a lacks"].append("%d %s" % (mid, o.get("OptionNpc", o.get("OptionType"))))
                    continue
                to = n(o["ActionMenuID"])
                opts.append([self.menu_id[mid], n(o["OptionID"]), kind[0],
                             self.menu_text(n(o["OptionBroadcastTextID"]), o["OptionText"]), 0, kind[1], kind[2],
                             self.menu_id.get(to, 0), 0, n(o["BoxCoded"]), n(o["BoxMoney"]),
                             self.menu_text(n(o["BoxBroadcastTextID"]), o["BoxText"]) or None, 0, 0])
        lo, hi = ex["menu"], ex["menu"] + 99999
        self.write("17_gossip_menu", insert("gossip_menu", ["MenuID", "TextID"], menus,
                                            "DELETE FROM `gossip_menu` WHERE `MenuID` BETWEEN %d AND %d;" % (lo, hi),
                                            "Retail's gossip menus of the NPCs, under %s's ids" % self.a.tag))
        cols = ["ID"] + sum((["text%d_0" % k, "text%d_1" % k, "BroadcastTextID%d" % k, "lang%d" % k, "Probability%d" % k]
                             + ["em%d_%d" % (k, j) for j in range(6)] for k in range(8)), []) + ["VerifiedBuild"]
        self.write("18_npc_text", insert("npc_text", cols, npc_text,
                                         "DELETE FROM `npc_text` WHERE `ID` BETWEEN %d AND %d;" % (lo, hi),
                                         "Their texts: retail's broadcast texts (12.1.5)"))
        self.write("19_gossip_menu_option", insert(
            "gossip_menu_option", "MenuID OptionID OptionIcon OptionText OptionBroadcastTextID OptionType OptionNpcFlag "
            "ActionMenuID ActionPoiID BoxCoded BoxMoney BoxText BoxBroadcastTextID VerifiedBuild".split(), opts,
            "DELETE FROM `gossip_menu_option` WHERE `MenuID` BETWEEN %d AND %d;" % (lo, hi)))
        for r in x["conditions"]:
            st = n(r["SourceTypeOrReferenceId"])
            if st not in (14, 15) or n(r["SourceGroup"]) not in self.menu_id:
                continue
            entry = text_id.get(n(r["SourceEntry"])) if st == 14 else n(r["SourceEntry"])
            if not entry:
                continue
            self.conditions += self.quest_safe(self.convert_conditions(
                [r], st, self.menu_id[n(r["SourceGroup"])], entry, 0, "gossip %s" % r["SourceGroup"]))

    def quest_safe(self, rows):
        """Conditions on quests that weren't ported would never change: left out."""
        out = []
        for r in rows:
            if r[5] in QUEST_CONDITIONS and r[7] not in self.quests:
                self.dropped["conditions on quests not ported"].append("%d %d" % (r[2], r[7]))
                continue
            out.append(r)
        return out

    def write_vendors(self):
        stock = collections.defaultdict(list)
        for r in ac_rows("npc_vendor"):
            if int(r["entry"]) in VENDOR_ROLES.values():
                stock[int(r["entry"])].append(r)
        rows = []
        for src, role in sorted(self.vendor_role.items()):
            e = self.our("creature_template", src)
            if not role or e not in self.entries:
                if not role:
                    self.dropped["vendors of retail currency gear (no wares)"].append(src)
                continue
            for r in sorted(stock[VENDOR_ROLES[role]], key=lambda r: int(r["slot"])):
                rows.append([e, int(r["slot"]), int(r["item"]), int(r["maxcount"]), int(r["incrtime"]), 0, 0])
        self.write("21_npc_vendor", insert(
            "npc_vendor", "entry slot item maxcount incrtime ExtendedCost VerifiedBuild".split(), rows,
            "DELETE FROM `npc_vendor` WHERE `entry` IN %s;" % in_list({r[0] for r in rows}) if rows else None,
            "Stock Northrend vendors' wares by role (%s)" % ", ".join("%s %d" % kv for kv in VENDOR_ROLES.items())))

    def write_trainers(self):
        if not self.trainer_sets:
            return
        spells = collections.defaultdict(list)
        greet = {int(r["Id"]): r["Greeting"] for r in ac_rows("trainer")}
        for r in ac_rows("trainer_spell"):
            if int(r["TrainerId"]) in TRAINER_SKILLS.values():
                spells[int(r["TrainerId"])].append(r)
        for skill, tid in TRAINER_SKILLS.items():   # the table above names the right trainers
            assert collections.Counter(int(r["ReqSkillLine"]) for r in spells[tid]).most_common(1)[0][0] in (skill, 0), (skill, tid)
        tr, ts, ct = [], [], []
        for skills, tid in sorted(self.trainer_sets.items(), key=lambda kv: kv[1]):
            tr.append([tid, 2, 0, greet.get(TRAINER_SKILLS[skills[0]]) or "", 0])
            seen = set()
            for s in skills:
                for r in spells[TRAINER_SKILLS[s]]:
                    if int(r["SpellId"]) not in seen:
                        seen.add(int(r["SpellId"]))
                        ts.append([tid] + [int(r[c]) for c in ("SpellId", "MoneyCost", "ReqSkillLine", "ReqSkillRank",
                                                               "ReqAbility1", "ReqAbility2", "ReqAbility3", "ReqLevel")] + [0])
        for src, tid in sorted(self.trainer_of.items()):
            e = self.our("creature_template", src)
            if e in self.entries:
                ct.append([e, tid])
        ids = in_list(self.trainer_sets.values())
        self.write("22_trainer", insert("trainer", "Id Type Requirement Greeting VerifiedBuild".split(), tr,
                                        "DELETE FROM `trainer` WHERE `Id` IN %s;" % ids,
                                        "Profession trainers: stock's Grand Master lists (Dalaran's) of their professions"))
        self.write("23_trainer_spell", insert(
            "trainer_spell", "TrainerId SpellId MoneyCost ReqSkillLine ReqSkillRank ReqAbility1 ReqAbility2 ReqAbility3 "
            "ReqLevel VerifiedBuild".split(), ts, "DELETE FROM `trainer_spell` WHERE `TrainerId` IN %s;" % ids))
        self.write("24_creature_default_trainer", insert(
            "creature_default_trainer", ["CreatureId", "TrainerId"], ct,
            "DELETE FROM `creature_default_trainer` WHERE `CreatureId` IN %s;" % in_list(r[0] for r in ct)))

    # ---- quests ---------------------------------------------------------------------------------------------------
    def quest_level(self, q, s):
        """(QuestLevel, MinLevel, QuestSortID): the top of the quest's zone's level band, two below its bottom."""
        z = self.quest_zone[q]
        lo, hi = self.m["zone_levels"].get(z, self.m["default_levels"])
        return hi, max(1, lo - 2), z

    def quest_money(self, q, s, xp, level):
        return QUEST_MONEY[xp]

    def text(self, kind, key, col, fallback):
        r = self.tdb_rows[kind].get(key)
        return (r and r.get(col)) or world_smart.english(fallback) or ""

    def write_quests(self):
        if not self.quests:
            return
        ex = self.m["extras"]
        self.tdb_rows = {k: {n(r["ID"]): r for r in self.tq.get(k, [])} for k in
                         ("quest_template", "quest_objectives", "quest_offer_reward", "quest_request_items", "quest_details")}
        dekk_offer = {n(r["ID"]): r for r in self.x["quest_offer_reward"]}
        dekk_req = {n(r["ID"]): r for r in self.x["quest_request_items"]}
        at = table(self.a.csv_dir, "AreaTrigger")
        taken_at = taken("areatrigger", "id") | dbc_ids("AreaTrigger")
        stock_factions = dbc_ids("Faction")
        prev_of = {q: n(self.qaddon.get(q, {}).get("PrevQuestID")) for q in self.qaddon}
        def ported_prev(q, depth=0):
            p = prev_of.get(q, 0)
            while p and abs(p) not in self.quests and depth < 20:
                p, depth = prev_of.get(abs(p), 0), depth + 1
            return p if p and abs(p) in self.quests else 0
        self.objective_slot = {}
        qt, qa, triggers, involved, offer, req, det = [], [], [], [], [], [], []
        for q, s in sorted(self.quests.items()):
            npc, items, texts = [], [], []
            for o in self.objectives[q]:
                t, oid = n(o["Type"]), n(o["ObjectID"])
                desc = self.text("quest_objectives", n(o["ID"]), "Description", o["Description"])
                if t in (0, 3):
                    self.objective_slot[n(o["ID"])] = (q, len(npc))
                    one = oid in self.spots.get(q, ())             # an area trigger credits once
                    npc.append((self.our("creature_template", oid), 1 if one else min(n(o["Amount"]) or 1, 65535)))   # smallint columns
                    texts.append(desc)
                elif t == 2:
                    self.objective_slot[n(o["ID"])] = (q, len(npc))
                    npc.append((-self.our("gameobject_template", oid), min(n(o["Amount"]) or 1, 65535)))
                    texts.append(desc)
                elif t == 1:
                    items.append((self.item(oid), min(n(o["Amount"]) or 1, 65535)))
                elif t == 19:
                    r = at[str(oid)]
                    if oid in taken_at:
                        sys.exit("area trigger %d is another modpak's" % oid)
                    involved.append([oid, q])
                    if oid not in {x["id"] for x in triggers}:
                        mp, dx, dy = self.m.get("move") or (n(r["ContinentID"]), 0.0, 0.0)   # moved islands
                        triggers.append(dict(id=oid, map_id=mp, x=float(r["Pos_0"]) + dx, y=float(r["Pos_1"]) + dy,
                                             z=float(r["Pos_2"]), radius=float(r["Radius"]),
                                             box_length=float(r["Box_length"]), box_width=float(r["Box_width"]),
                                             box_height=float(r["Box_height"]), box_yaw=float(r["Box_yaw"])))
            npc, items, texts = (npc + [(0, 0)] * 4)[:4], (items + [(0, 0)] * 6)[:6], (texts + [""] * 4)[:4]
            nxt = n(s["RewardNextQuest"])
            xp = min(n(s["RewardXPDifficulty"]), 7)
            level, min_level, sort = self.quest_level(q, s)
            row = [q, 2, level, min_level, sort, n(s["QuestInfoID"]) if n(s["QuestInfoID"]) in self.stock_qinfo else 0,
                   n(s["SuggestedGroupNum"]), 0, 0, 0, 0, nxt if nxt in self.quests else 0, xp, self.quest_money(q, s, xp, level), 0,
                   0, n(s["RewardSpell"]) if n(s["RewardSpell"]) in self.stock_spells else 0, 0, 0, self.item(s["StartItem"]),
                   n(s["Flags"]) & 0xFFFFF, 0]
            gear = lambda i: self.item(i) if self.item(i) and self.portable(n(i)) else 0
            for i in range(1, 5):
                row += [gear(s["RewardItem%d" % i]), n(s["RewardAmount%d" % i]) if gear(s["RewardItem%d" % i]) else 0]
            for i in range(1, 5):
                row += [self.item(s["ItemDrop%d" % i]), n(s["ItemDropQuantity%d" % i]) if self.item(s["ItemDrop%d" % i]) else 0]
            for i in range(1, 7):
                row += [gear(s["RewardChoiceItemID%d" % i]),
                        n(s["RewardChoiceItemQuantity%d" % i]) if gear(s["RewardChoiceItemID%d" % i]) else 0]
            row += [0, 0, 0, 0, 0, 0, 0]
            for i in range(1, 6):
                f = n(s["RewardFactionID%d" % i])
                f = f if f in stock_factions else 0
                row += [f, n(s["RewardFactionValue%d" % i]) if f else 0, n(s["RewardFactionOverride%d" % i]) if f else 0]
            amounts = [n(o["Amount"]) or 1 for o in self.objectives[q]]
            fix = lambda text: re.sub(r"\$(\d)oa", lambda m: str(amounts[int(m.group(1)) - 1])
                                      if int(m.group(1)) <= len(amounts) else m.group(0), text or "")
            row += [n(s["TimeAllowed"]), 0, 0] + [fix(self.text("quest_template", q, c, s[c])) for c in
                                                  ("LogTitle", "LogDescription", "QuestDescription", "AreaDescription",
                                                   "QuestCompletionLog")]
            for e, c in npc:
                row += [e, c]
            for i, c in items:
                row += [i, c]
            row += [0] + texts + [0]
            qt.append(row)
            a = self.qaddon.get(q, {})
            link = lambda k: n(a.get(k)) if abs(n(a.get(k))) in self.quests else 0
            qa.append([q, n(a.get("MaxLevel")), n(a.get("AllowableClasses")) & rwp.CLASS_MASK, 0, ported_prev(q),
                       link("NextQuestID"), n(a.get("ExclusiveGroup")), link("BreadcrumbForQuestId"), 0, 0, 0, 0, 0, 0, 0,
                       0, n(a.get("ProvidedItemCount")), (n(a.get("SpecialFlags")) & 0xF) | (2 if any(
                           n(o["Type"]) == 19 for o in self.objectives[q]) else 0)])
            o = self.tdb_rows["quest_offer_reward"].get(q) or dekk_offer.get(q)
            if o:
                offer.append([q] + [self.emote(o["Emote%d" % i]) for i in range(1, 5)]
                             + [n(o["EmoteDelay%d" % i]) for i in range(1, 5)] + [o["RewardText"] or "", 0])
            r = self.tdb_rows["quest_request_items"].get(q) or dekk_req.get(q)
            if r:
                req.append([q, self.emote(r["EmoteOnComplete"]), self.emote(r["EmoteOnIncomplete"]),
                            r["CompletionText"] or "", 0])
            d = self.tdb_rows["quest_details"].get(q)
            if d:
                det.append([q] + [self.emote(d["Emote%d" % i]) for i in range(1, 5)]
                           + [n(d["EmoteDelay%d" % i]) for i in range(1, 5)] + [0])
            # who: the quest's team (retail's race mask) and retail's own conditions
            races = n(s["AllowableRaces"])
            team = ALLIANCE if races & HUMAN and not races & ORC else HORDE if races & ORC and not races & HUMAN else 0
            retail = [r for r in self.x["conditions"] if n(r["SourceTypeOrReferenceId"]) == 19 and n(r["SourceEntry"]) == q]
            rows = self.quest_safe(self.convert_conditions(retail, 19, 0, q, 0, "quest %d" % q))
            groups = sorted({r[4] for r in rows}) or [0]
            self.conditions += rows + ([[19, 0, q, 0, g, 6, 0, team, 0, 0, 0, 0, 0, "",
                                         "quest %d: %s only" % (q, "Horde" if team == HORDE else "Alliance")]
                                        for g in groups] if team else [])
        cols = ("ID QuestType QuestLevel MinLevel QuestSortID QuestInfoID SuggestedGroupNum RequiredFactionId1 "
                "RequiredFactionId2 RequiredFactionValue1 RequiredFactionValue2 RewardNextQuest RewardXPDifficulty "
                "RewardMoney RewardMoneyDifficulty RewardDisplaySpell RewardSpell RewardHonor RewardKillHonor StartItem "
                "Flags RequiredPlayerKills").split()
        cols += sum((["RewardItem%d" % i, "RewardAmount%d" % i] for i in range(1, 5)), [])
        cols += sum((["ItemDrop%d" % i, "ItemDropQuantity%d" % i] for i in range(1, 5)), [])
        cols += sum((["RewardChoiceItemID%d" % i, "RewardChoiceItemQuantity%d" % i] for i in range(1, 7)), [])
        cols += "POIContinent POIx POIy POIPriority RewardTitle RewardTalents RewardArenaPoints".split()
        cols += sum((["RewardFactionID%d" % i, "RewardFactionValue%d" % i, "RewardFactionOverride%d" % i]
                     for i in range(1, 6)), [])
        cols += ("TimeAllowed AllowableRaces AllowableRaces_2 LogTitle LogDescription QuestDescription AreaDescription "
                 "QuestCompletionLog").split()
        cols += sum((["RequiredNpcOrGo%d" % i, "RequiredNpcOrGoCount%d" % i] for i in range(1, 5)), [])
        cols += sum((["RequiredItemId%d" % i, "RequiredItemCount%d" % i] for i in range(1, 7)), [])
        cols += ["Unknown0"] + ["ObjectiveText%d" % i for i in range(1, 5)] + ["VerifiedBuild"]
        qs = in_list(self.quests)
        self.write("30_quest_template", insert("quest_template", cols, qt, "DELETE FROM `quest_template` WHERE `ID` IN %s;" % qs,
                                               "Retail's %s quests that work without scripts (texts from TrinityCore's TDB)"
                                               % self.m["name"]))
        self.write("31_quest_template_addon", insert(
            "quest_template_addon", "ID MaxLevel AllowableClasses SourceSpellID PrevQuestID NextQuestID ExclusiveGroup "
            "BreadcrumbForQuestId RewardMailTemplateID RewardMailDelay RequiredSkillID RequiredSkillPoints "
            "RequiredMinRepFaction RequiredMaxRepFaction RequiredMinRepValue RequiredMaxRepValue ProvidedItemCount "
            "SpecialFlags".split(), qa, "DELETE FROM `quest_template_addon` WHERE `ID` IN %s;" % qs))
        self.write("32_quest_offer_reward", insert(
            "quest_offer_reward", "ID Emote1 Emote2 Emote3 Emote4 EmoteDelay1 EmoteDelay2 EmoteDelay3 EmoteDelay4 "
            "RewardText VerifiedBuild".split(), offer, "DELETE FROM `quest_offer_reward` WHERE `ID` IN %s;" % qs))
        self.write("33_quest_request_items", insert(
            "quest_request_items", "ID EmoteOnComplete EmoteOnIncomplete CompletionText VerifiedBuild".split(), req,
            "DELETE FROM `quest_request_items` WHERE `ID` IN %s;" % qs))
        self.write("34_quest_details", insert(
            "quest_details", "ID Emote1 Emote2 Emote3 Emote4 EmoteDelay1 EmoteDelay2 EmoteDelay3 EmoteDelay4 "
            "VerifiedBuild".split(), det, "DELETE FROM `quest_details` WHERE `ID` IN %s;" % qs))
        self.write_poi(qs)
        triggers += self.spot_triggers(taken_at)
        self.write("37_areatrigger_involvedrelation", insert(
            "areatrigger_involvedrelation", "id quest".split(), involved,
            "DELETE FROM `areatrigger_involvedrelation` WHERE `quest` IN %s;" % qs))
        self.write_dbc("areatrigger", triggers, "Retail's area triggers of the quests' exploration objectives, and the "
                       "stand-ins at retail's map markers from %d" % self.spot_base)
        self.write("38_areatrigger_scripts", insert(
            "areatrigger_scripts", "entry ScriptName".split(), [[k, "SmartTrigger"] for k in self.spot_ids],
            "DELETE FROM `areatrigger_scripts` WHERE `entry` BETWEEN %d AND %d;" % (self.spot_base, self.spot_base + 1999)))
        for k, (t, kind) in enumerate((("creature_queststarter", "creature_template"),
                                       ("creature_questender", "creature_template"),
                                       ("gameobject_queststarter", "gameobject_template"),
                                       ("gameobject_questender", "gameobject_template"))):
            have = self.S | ex.get("present", set()) if kind == "creature_template" else self.keep_gos
            rows = sorted({(self.our(kind, e), q) for q, es in self.rel[t].items() for e in es if e in have})
            self.write("%d_%s" % (45 + k, t), insert(t, ["id", "quest"], [list(r) for r in rows],
                                                    "DELETE FROM `%s` WHERE `quest` IN %s;" % (t, qs)))

    def spot_triggers(self, taken_at):
        """Box area triggers (AreaTrigger.dbc) at the spots of select()'s spot objectives, from the map's own block
        (spot_base); their SmartAI (SmartTrigger, written by write_smart) gives the kill credit or the items to a
        player on the quest."""
        out = []
        dx, dy = (self.m["move"][1], self.m["move"][2]) if self.m.get("move") else (0.0, 0.0)
        k = self.spot_base
        for q in sorted(self.spots):
            for o in self.objectives[q]:
                oid = n(o["ObjectID"])
                if oid not in self.spots[q] or (q, oid) not in self.spot_of:
                    continue
                if k in taken_at or k >= self.spot_base + 2000:
                    sys.exit("area trigger %d is another modpak's (or the block is full)" % k)
                mp, x, y, z, length, width = self.spot_of[(q, oid)]
                out.append(dict(id=k, map_id=self.m["move"][0] if self.m.get("move") else mp, x=x + dx, y=y + dy, z=z,
                                radius=0.0, box_length=length, box_width=width, box_height=120.0, box_yaw=0.0))
                item = n(o["Type"]) == 1
                act = [56, self.item(oid), n(o["Amount"]) or 1] if item else [world_smart.KILL_CREDIT,
                                                                             self.our("creature_template", oid), 0]
                name = "Stand-in at retail's map marker: quest %d, %s %d" % (q, "item" if item else "credit", act[1])
                self.spot_rows.append([k, 2, 0, 0, 46, 0, 100, 0, 0, 0, 0, 0, 0, 0] + act + [0, 0, 0, 0, 7, 0, 0, 0, 0,
                                                                                            0, 0, 0, 0, name])
                self.conditions.append([22, 1, k, 2, 0, 9, 0, q, 0, 0, 0, 0, 0, "", name])
                self.spot_ids.append(k)
                k += 1
        return out

    def write_poi(self, qs):
        ex = self.m["extras"]
        slot = {}
        for q, objs in self.objectives.items():
            k_npc = k_item = 0
            for o in objs:
                if n(o["Type"]) in (0, 2, 3):
                    slot[n(o["ID"])], k_npc = k_npc, k_npc + 1
                elif n(o["Type"]) == 1:
                    slot[n(o["ID"])], k_item = 4 + k_item, k_item + 1
        poi, seen = [], set()
        maps = self.m.get("maps", (self.a.map,))
        wma = world_map_areas()
        for r in sorted(self.tq.get("quest_poi", []), key=lambda r: (n(r["QuestID"]), n(r["Idx1"]), n(r["BlobIndex"]))):
            q = n(r["QuestID"])
            if q in self.quests and n(r["MapID"]) in maps and not self.m.get("move") and (q, n(r["Idx1"])) not in seen:
                idx = n(r["ObjectiveIndex"])
                if idx >= 0:
                    if n(r["QuestObjectiveID"]) not in slot:
                        continue
                    idx = slot[n(r["QuestObjectiveID"])]
                seen.add((q, n(r["Idx1"])))
                mp = n(r["MapID"])
                area = wma.get((mp, self.quest_zone[q])) or ex.get("world_map_area") or wma.get((mp, 0), 0)
                poi.append([q, n(r["Idx1"]), idx, mp, area, 0, n(r["Priority"]), n(r["Flags"]), 0])
        pts = [[n(r["QuestID"]), n(r["Idx1"]), n(r["Idx2"]), n(r["X"]), n(r["Y"]), 0] for r in self.tq.get("quest_poi_points", [])
               if (n(r["QuestID"]), n(r["Idx1"])) in seen]
        self.write("35_quest_poi", insert("quest_poi", "QuestID id ObjectiveIndex MapID WorldMapAreaId Floor Priority "
                                          "Flags VerifiedBuild".split(), poi,
                                          "DELETE FROM `quest_poi` WHERE `QuestID` IN %s;" % qs))
        self.write("36_quest_poi_points", insert("quest_poi_points", "QuestID Idx1 Idx2 X Y VerifiedBuild".split(), pts,
                                                 "DELETE FROM `quest_poi_points` WHERE `QuestID` IN %s;" % qs))

    # ---- flight paths ---------------------------------------------------------------------------------------------
    def prepare_taxi(self):
        csvd = self.a.csv_dir
        maps = self.m.get("maps", (self.a.map,))
        if not os.path.exists(os.path.join(csvd, "TaxiNodes.csv")):     # Forever's CSVs: no flight paths fetched
            self.taxi_nodes, self.taxi_ok = {}, False
            return
        retail = [r for r in table(csvd, "TaxiNodes").values() if n(r["ContinentID"]) in maps
                  and (n(r["MountCreatureID_0"]) or n(r["MountCreatureID_1"]))]
        used = dbc_ids("TaxiNodes") | taken("taxinodes", "id")
        free = (i for i in range(1, TAXI_LIMIT) if i not in used)
        self.taxi_nodes = {n(r["ID"]): (next(free), r) for r in sorted(retail, key=lambda r: n(r["ID"]))}
        self.taxi_ok = bool(self.taxi_nodes)

    def write_taxi(self):
        if not self.taxi_nodes:
            return
        csvd = self.a.csv_dir
        nodes = []
        for rid, (i, r) in sorted(self.taxi_nodes.items()):
            h, al = n(r["MountCreatureID_0"]), n(r["MountCreatureID_1"])
            mp, dx, dy = self.m.get("move") or (n(r["ContinentID"]), 0.0, 0.0)   # moved islands
            nodes.append(dict(id=i, map=mp, x=round(float(r["Pos_0"]) + dx, 4), y=round(float(r["Pos_1"]) + dy, 4),
                              z=round(float(r["Pos_2"]), 4), name_enus=r["Name_lang"], name_flags=16712190,
                              mount_creature_id_1=HORDE_MOUNT if h else 0, mount_creature_id_2=ALLIANCE_MOUNT if al else 0))
        used = dbc_ids("TaxiPath") | taken("taxipath", "id")
        free = (i for i in range(1, 1 << 16) if i not in used)
        paths, pid = [], {}
        for r in sorted(table(csvd, "TaxiPath").values(), key=lambda r: n(r["ID"])):
            a, b = n(r["FromTaxiNode"]), n(r["ToTaxiNode"])
            if a in self.taxi_nodes and b in self.taxi_nodes:
                pid[n(r["ID"])] = next(free)
                paths.append(dict(id=pid[n(r["ID"])], from_taxi_node=self.taxi_nodes[a][0],
                                  to_taxi_node=self.taxi_nodes[b][0], cost=n(r["Cost"])))
        mv = self.m.get("move")
        points = sorted((pid[n(r["PathID"])], n(r["NodeIndex"]), mv[0] if mv else n(r["ContinentID"]),
                         round(float(r["Loc_0"]) + (mv[1] if mv else 0), 4), round(float(r["Loc_1"]) + (mv[2] if mv else 0), 4),
                         round(float(r["Loc_2"]), 4), n(r["Flags"]) & 0x3, n(r["Delay"]))
                        for r in table(csvd, "TaxiPathNode").values() if n(r["PathID"]) in pid)
        assert all(nd["id"] < TAXI_LIMIT for nd in nodes)
        self.write_dbc("taxinodes", nodes, "Retail's taxi nodes of %s under free ids (the core's masks end at %d)"
                       % (self.m["name"], TAXI_LIMIT))
        self.write_dbc("taxipath", paths, "Retail's flight paths between them")
        self.files[os.path.join("dbc", "[%s]_world_taxipathnode.sql" % self.a.tag)] = (
            "-- The points of those paths (retail's). Generated by tools/races/legion_world_port.py.\n\n"
            "DELETE FROM `taxipathnode` WHERE `path_id` IN %s;\n"
            "SET @TaxiPathNodeID = (SELECT COALESCE(MAX(id), 0) FROM `taxipathnode`);\n"
            "INSERT INTO `taxipathnode` (`id`, `path_id`, `node_index`, `map`, `x`, `y`, `z`, `flags`, `delay`, "
            "`arrival_event_id`, `departure_event_id`) VALUES\n%s;\n" % (
                in_list(p["id"] for p in paths),
                ",\n".join("  (@TaxiPathNodeID := @TaxiPathNodeID + 1, %d, %d, %d, %s, %s, %s, %d, %d, 0, 0)" % q
                           for q in points)))
