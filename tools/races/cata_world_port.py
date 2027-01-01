"""F-175 Cataclysm world content: Cataclysm's NPCs, objects and quests of the old world, in F-153's phase.

  python -I -X utf8 cata_world_port.py SNAPSHOT_DIR [--modpak modpaks/F-175_cata-world-content]
                                       [--world WORLD_SQL] [--cache PICKLE]

WORLD_SQL is Project Neltharion's 4.3.4 world dump (`source/sql/base/world.zip` unpacked, as for cata_zone_extract.py);
its tables, with spawns on maps 0 and 1 only, are cached in PICKLE (reading the dump takes minutes). SNAPSHOT_DIR holds
what the realm already has: tab-separated dumps of a world database with every modpak applied (see the readme for the
queries), so Cataclysm's rows are compared with stock's *and* WHE's.

Players with F-153's "Cataclysm World" aura (spell 153001, phase bit 0x40000000) see the Eastern Kingdoms and
Kalimdor as the Cataclysm left them, NPCs and quests included; everyone else keeps WotLK's:
- zones: every zone of maps 0 and 1 Cataclysm has spawns in, its new 80-85 zones included, except the ones other
  modpaks own (EXCLUDED_ZONES). OPEN_ZONES (Vashj'ir) are for everyone, not only the phase: their spawns, quests and
  quest phases, the quests that lead into them and those quests' givers
- spawns: a Cataclysm spawn with an existing spawn of the same entry within MATCH_DIST yards (and MATCH_DZ in height) is
  the same NPC or object, and stays as it is, for everyone. Cataclysm's other spawns are added in the phase; the
  stock spawns of those zones Cataclysm has nothing at are hidden from players with the aura (object visibility
  conditions, which also keep a hidden creature from seeing them). WHE's own spawns (guids >= STOCK_GUID_MAX) stay
- creatures and objects: an id stock or another modpak has is the same thing when the names match (its template stays
  stock's, it only gets Cataclysm's quests); otherwise Cataclysm's is a copy on a new id (NEW_ID+). Ids nothing has
  keep Cataclysm's
- quests: a quest stock has under the same id and title stays stock's, for everyone. The others (new, or rewritten
  under a stock id: those get NEW_ID+) are offered only in the phase (CONDITION_PHASEMASK); stock quests of those
  zones that Cataclysm dropped or rewrote are not offered in the phase
- conditions on spells: a spell stock has rules for keeps them; only targets that are this modpak's own creatures and
  objects are added to them
- everything else (SmartAI, texts, gossip, loot, spells, items, displays) goes through cata_gilneas_port.Port, after
  the ids above are rewritten in Neltharion's rows; rows naming things nothing has are dropped and listed

No C++ scripts come over: quests that need Neltharion's scripts are listed, not fixed.
"""
import argparse, collections, copy, glob, math, os, pickle, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cata_zone_extract as X  # noqa: E402
import cata_gilneas_port as G  # noqa: E402
import cata406_dbc_port as c406  # noqa: E402
from turtle_world_port import modpak_ids  # noqa: E402
sys.path[:0] = [os.path.join(HERE, "..", "checks"), os.path.join(HERE, "..", "models")]
from check_f013_assets import Archive  # noqa: E402
from cata_world_assets import STOCK_MPQS  # noqa: E402

TAG = "F-175"
PHASE = 0x40000000                 # F-153's phase bit
AURA = 153001                      # F-153's "Cataclysm World" aura
MAPS = (0, 1)
# Gilneas (F-130 on 654); GM Island
EXCLUDED_ZONES = {4714, 876}
# zones whose spawns and quests are for everyone, not only the phase: Vashj'ir (Kelp'thar Forest, the Shimmering
# Expanse, the Abyssal Depths), whose story (the naga, Ozumat, Neptulon) never needs Deathwing. Mount Hyjal, Uldum and
# the Twilight Highlands do (Deathwing's Twilight's Hammer and Ragnaros, the Neferset's master, the Worldbreaker), so
# they stay in the phase. The quests that lead into an open zone's chains and their givers are open too
OPEN_ZONES = {4815, 5144, 5145, 5146}
# Cataclysm's new zones: their graveyards (Neltharion's game_graveyard_zone, places from 4.0.6a's WorldSafeLocs) come
# over on GRAVEYARD_BASE + Cataclysm's id (WHE uses some of those ids for other graveyards), for everyone, and so do
# their spirit healers' spawns; a graveyard Neltharion has no healer at (Vashj'ir's) gets one
NEW_ZONES = {616, 5034, 4922} | OPEN_ZONES
GRAVEYARD_BASE = 1750000
SPIRIT_HEALER = 6491
HEALER_REACH = 60.0                # a healer this close (2D) to a graveyard is its own
MATCH_DIST, MATCH_DZ = 10.0, 4.0
STOCK_GUID_MAX = 1500000           # stock AzerothCore's spawn guids are below this, WHE's above
STOCK_QUEST_MAX = 30000            # likewise quest ids
NEW_ID = 1750000                   # copies of creatures, objects and quests whose ids stock or a modpak has
CREATURE_GUID = GAMEOBJECT_GUID = 17500000
PATH_BASE = 175000000
MENU_BASE = TEXT_BASE = 17500000
# Project Neltharion's own server NPCs (solo queue, account manager, tournament vendors, its dev team, a French custom
# event) are 99000 and up, but for three quest credit / trigger bunnies; 60000-60399 are its archaeology dig-site
# markers (F-150 has its own) but for the two Captain's Logs triggers
QUEST_HELPERS = {208829, 208880, 282280, 60011, 60014}
NELTHARION_SERVER = lambda e: e not in QUEST_HELPERS and (e >= 99000 or 60000 <= e < 60400)
# Gnomey's glow and crates go with him to F-138 (Stormwind has a second crate 4 yards off); others of the crate stay
GNOMEY, GNOMEY_PROPS, GNOMEY_REACH = 1234567, {183812, 205112}, 5.0
SUMMON_EFFECTS = (28, 56, 90, 134)   # summon, summon pet, kill credit, kill credit 2: their misc value is a creature
GO_SUMMON_EFFECTS = (50, 76, 104, 105, 106, 107)   # trans door, summon object wild, object slots 1-4: an object
# 4.3.4's CreatureDisplayInfo(Extra), CreatureModelData and GameObjectDisplayInfo, extracted from the 4.3.4 client's
# locale-enGB.MPQ and wow-update-enGB-*.MPQ (layouts as 4.0.6a's; CreatureModelData appends one field)
DBC434 = "D:/wow-scratch/cata-world/dbc434"
COMMON = "D:/GitHub/WHE-common"
CLIENT = "C:/Users/Medviten/Desktop/WowSquished-256-bit/Data"
COMMON_ROOTS = ("patch-A.MPQ", "patch-CataWorld.MPQ")   # where a converted Cataclysm model counts as present
ASSET_LIST = "cata_assets.txt"     # in the modpak: the client files its new displays name, for cata_world_assets.py
ZONE_CELL = 50.0                   # grid for "which zone is this stock spawn in" (the nearest Cataclysm spawn's)

# SmartAI params that name creatures / objects / quests (TrinityCore 4.3.4 numbering, before the port remaps opcodes)
SAI_ACTION_CREATURE = {12, 36, 43, 33}       # summon, update template, mount to entry, killed monster credit
SAI_ACTION_GO = {50}                         # summon gameobject
SAI_ACTION_QUEST = {7, 15, 26}               # add quest, area explored / event happens, group event happens
SAI_ACTION_LIST = {80}
SAI_ACTION_RANDOM_LISTS = {87}
SAI_ACTION_LIST_RANGE = {88}
SAI_TARGET_CREATURE = {9, 11, 19}            # creature range / distance / closest
SAI_TARGET_GO = {13, 15, 20}
# conditions on spells' targets (13) and casts (17). Neltharion's differ from AzerothCore's on 400 spells its scripts
# use, so a spell stock has rules for keeps those
AC_SQL = os.path.join(HERE, "..", "..", "..", "azerothcore-wotlk-256-bit", "data", "sql")
SPELL_RULES = (13, 17)
OWN_GROUP = 100                    # the first ElseGroup of this modpak's rules beside stock's
# spells without a stock rule whose rule from Neltharion isn't wanted either. Its contradictory double rules, for spells
# nothing here casts: the firework launchers' purple rockets, Vem's Vengeance, Finger of Death, Energy Field Modulator,
# Totemic Beacon, Varos' Arcane Beam, Kill Tribunal Add; Clean Up Stink Bomb, aimed at Neltharion's own object; and two
# F-013 has rules for
STOCK_ONLY_SPELLS = {25790, 26346, 26353, 32111, 35772, 47129, 51022, 51288, 24973, 66137, 73425}
SAI_EVENT_QUEST = {19, 20}                   # accepted / rewarded quest
QUEST_CONDITIONS = {8, 9, 14, 28, 47}        # rewarded, taken, not taken, complete, quest state


def tsv(snap, name):
    out = []
    for line in open(os.path.join(snap, name + ".tsv"), encoding="utf8", errors="replace"):
        out.append(line.rstrip("\n").split("\t"))
    return out


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\\'", "'")).strip().lower()


def own_rules_delete(rows):
    return "\n".join("DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = %d AND `SourceGroup` = %d AND "
                     "`SourceEntry` = %d AND `SourceId` = %d AND `ElseGroup` >= " % k + "%d;" % OWN_GROUP
                     for k in sorted({tuple(r[:4]) for r in rows}))


class Snapshot:
    """What the realm has: stock + every applied modpak."""

    def __init__(self, snap, modpaks, own):
        self.ct = {int(r[0]): (norm(r[1]), int(r[4] or 0)) for r in tsv(snap, "creature_template")}
        self.gt = {int(r[0]): (norm(r[1]), int(r[2])) for r in tsv(snap, "gameobject_template")}
        self.qt = {int(r[0]): (norm(r[1]), int(r[2])) for r in tsv(snap, "quest_template")}
        self.items = {int(r[0]) for r in tsv(snap, "item_template")}
        self.spawns = {}
        for kind in ("creature", "gameobject"):
            self.spawns[kind] = [(int(r[0]), int(r[1]), int(r[2]), float(r[3]), float(r[4]), float(r[5]), int(r[6]))
                                 for r in tsv(snap, kind)]
        self.loot = collections.defaultdict(set)
        for k, e in tsv(snap, "loot"):
            self.loot[k].add(int(e))
        self.cond = collections.defaultdict(set)          # (source, group, entry, id) -> else groups
        for st, g, e, i, eg in tsv(snap, "conditions"):
            self.cond[(int(st), int(g), int(e), int(i))].add(int(eg))
        self.sai9 = {int(r[0]) for r in tsv(snap, "sai9")}
        # a snapshot of a realm F-175 is already applied to has its rows: what this modpak's own SQL defines is not
        # "existing"
        if os.path.isdir(own):
            mine = modpak_ids(own, None, {"creature_template", "gameobject_template", "quest_template",
                                          "creature_loot_template", "gameobject_loot_template",
                                          "pickpocketing_loot_template", "skinning_loot_template"})
            for e in mine["creature_template"]:
                self.ct.pop(e, None)
            for e in mine["gameobject_template"]:
                self.gt.pop(e, None)
            for q in mine["quest_template"]:
                self.qt.pop(q, None)
            for k, t in (("c", "creature_loot_template"), ("g", "gameobject_loot_template"),
                         ("p", "pickpocketing_loot_template"), ("s", "skinning_loot_template")):
                self.loot[k] -= mine[t]
            for kind in ("creature", "gameobject"):
                self.spawns[kind] = [s for s in self.spawns[kind]
                                     if not CREATURE_GUID <= s[0] < CREATURE_GUID + 500000]
        # ids the modpaks' SQL defines, applied here or not: never handed out again
        self.reserved = modpak_ids(modpaks, own, {"creature_template", "gameobject_template", "quest_template",
                                                  "item_template", "creature", "gameobject", "waypoint_data",
                                                  "gossip_menu", "npc_text"})


class Plan:
    """The id decisions: which Cataclysm rows come over, under which ids."""

    def __init__(self, T, S):
        self.T, self.S = T, S
        self.zones = {r["zone"] for r in T["creature"] if r["map"] in MAPS} - EXCLUDED_ZONES - {0}
        self.zones |= {r["zone"] for r in T["gameobject"] if r["map"] in MAPS} - EXCLUDED_ZONES - {0}
        self.next_id = collections.defaultdict(lambda: NEW_ID)
        self.cmap, self.gmap, self.qmap = {}, {}, {}      # Cataclysm id -> id here (own, copy or reused stock)
        self.reuse_c, self.reuse_g, self.keep_q = set(), set(), set()
        self.report = collections.defaultdict(int)

    def new_id(self, kind, taken):
        while True:
            i = self.next_id[kind]
            self.next_id[kind] += 1
            if i not in taken:
                return i

    # ---- spawns --------------------------------------------------------------------------------------------------
    def match(self, kind):
        """(Cataclysm spawns to port, existing stock guids to hide in the phase)."""
        grid = collections.defaultdict(list)
        for g, e, m, x, y, z, ph in self.S.spawns[kind]:
            if m in MAPS and ph & 1:
                grid[(m, int(x // 20), int(y // 20))].append((g, e, x, y, z))
        matched, port = set(), []
        cata = [r for r in self.T[kind] if r["map"] in MAPS and r["zone"] in self.zones
                and r["id"] not in G.NELTHARION_NPCS and not (kind == "creature" and NELTHARION_SERVER(r["id"]))]
        if kind == "gameobject":
            spots = [r for r in self.T["creature"] if r["id"] == GNOMEY]
            cata = [r for r in cata if r["id"] not in GNOMEY_PROPS or not any(
                s["map"] == r["map"] and math.hypot(s["position_x"] - r["position_x"],
                                                    s["position_y"] - r["position_y"]) < GNOMEY_REACH for s in spots)]
        for r in cata:
            m, x, y, z = r["map"], r["position_x"], r["position_y"], r["position_z"]
            best = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for g, e, sx, sy, sz in grid.get((m, int(x // 20) + dx, int(y // 20) + dy), ()):
                        if e == r["id"] and g not in matched and abs(sz - z) < MATCH_DZ:
                            d = math.hypot(sx - x, sy - y)
                            if d < MATCH_DIST and (best is None or d < best[0]):
                                best = (d, g)
            if best:
                matched.add(best[1])
            else:
                port.append(r)
        # the zone of a stock spawn: the nearest Cataclysm spawn's (any, matched or not)
        zgrid = collections.defaultdict(list)
        for r in self.T["creature"] + self.T["gameobject"]:
            if r["map"] in MAPS:
                zgrid[(r["map"], int(r["position_x"] // ZONE_CELL), int(r["position_y"] // ZONE_CELL))].append(
                    (r["position_x"], r["position_y"], r["zone"]))
        hide = []
        for g, e, m, x, y, z, ph in self.S.spawns[kind]:
            if m not in MAPS or not ph & 1 or g >= STOCK_GUID_MAX or g in matched:
                continue
            best = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for cx, cy, zone in zgrid.get((m, int(x // ZONE_CELL) + dx, int(y // ZONE_CELL) + dy), ()):
                        d = math.hypot(cx - x, cy - y)
                        if best is None or d < best[0]:
                            best = (d, zone)
            if best and best[1] in self.zones:
                hide.append((g, e))
        self.report["%s: Cataclysm spawns in the zones" % kind] = len(cata)
        self.report["%s: same as an existing spawn (kept for everyone)" % kind] = len(matched)
        self.report["%s: added in the phase" % kind] = len(port)
        self.report["%s: stock spawns hidden in the phase" % kind] = len(hide)
        return port, hide

    # ---- templates -----------------------------------------------------------------------------------------------
    def creature_closure(self, seeds, quests):
        """Creatures the ported spawns, their SmartAI, vehicles and the quests need."""
        T = self.T
        tmpl = {r["entry"]: r for r in T["creature_template"]}
        sai = collections.defaultdict(list)
        for r in T["smart_scripts"]:
            sai[(r["source_type"], r["entryorguid"])].append(r)
        acc = collections.defaultdict(list)
        for r in T["vehicle_template_accessory"]:
            acc[r["entry"]].append(r["accessory_entry"])
        summons = self.spell_summons()
        self.spells_used = set()                           # spells the creatures and quests cast: their objects come too
        want = set(seeds)
        for q in quests:
            want |= {q["RequiredNpcOrGo%d" % i] for i in range(1, 5) if q["RequiredNpcOrGo%d" % i] > 0}
            for k in ("RewardSpell", "RewardSpellCast", "SourceSpellId", "RequiredSpellCast1", "RequiredSpellCast2",
                      "RequiredSpellCast3", "RequiredSpellCast4"):
                want |= summons.get(q[k], set())
                self.spells_used.add(q[k])
        todo, done = list(want), set()
        lists = set()
        while todo:
            e = todo.pop()
            if e in done or e not in tmpl:
                continue
            done.add(e)
            t = tmpl[e]
            nxt = [t["KillCredit1"], t["KillCredit2"], t["difficulty_entry_1"]] + acc[e]
            for i in range(1, 9):
                nxt += summons.get(t["spell%d" % i], ())
                self.spells_used.add(t["spell%d" % i])
            rows = list(sai[(0, e)])
            for l in range(e * 100, e * 100 + 100):
                rows += sai.get((9, l), [])
            for r in rows:
                a = r["action_type"]
                if a in (12, 36, 43):
                    nxt.append(r["action_param1"])
                if a in G.SAI_SPELL_ACTIONS:
                    nxt += summons.get(r["action_param1"], ())
                    self.spells_used.add(r["action_param1"])
            todo += [n for n in nxt if n and n not in done and not NELTHARION_SERVER(n)]
        return done

    def spell_summons(self, effects=SUMMON_EFFECTS):
        """{spell: creatures (or, with GO_SUMMON_EFFECTS, objects) it summons or credits}, following triggered spells
        (4.0.6a's SpellEffect)."""
        direct, trig = collections.defaultdict(set), collections.defaultdict(set)
        for e in c406.Dbc(os.path.join(G.CATA_DBC, "SpellEffect.dbc")).records:
            sid = e[c406.EFFECT["spell"]]
            if e[c406.EFFECT["effect"]] in effects and e[c406.EFFECT["misc_a"]] > 0:
                direct[sid].add(e[c406.EFFECT["misc_a"]])
            if e[c406.EFFECT["trigger"]]:
                trig[sid].add(e[c406.EFFECT["trigger"]])
        out = {}
        for sid in set(direct) | set(trig):
            seen, todo, got = set(), [sid], set()
            while todo:
                x = todo.pop()
                if x in seen:
                    continue
                seen.add(x)
                got |= direct.get(x, set())
                todo += trig.get(x, ())
            if got:
                out[sid] = got
        return out

    def decide_creatures(self, entries):
        tmpl = {r["entry"]: r for r in self.T["creature_template"]}
        taken = set(self.S.ct) | self.S.reserved["creature_template"]
        for e in sorted(entries):
            name = norm(tmpl[e]["name"])
            if e in self.S.ct and self.S.ct[e][0] == name:
                self.cmap[e] = e
                self.reuse_c.add(e)
            elif e in taken:
                self.cmap[e] = self.new_id("creature", taken | set(self.cmap.values()))
            else:
                self.cmap[e] = e
        self.report["creature templates: existing ones reused"] = len(self.reuse_c)
        self.report["creature templates: copies on new ids"] = sum(1 for k, v in self.cmap.items() if k != v)
        self.report["creature templates: Cataclysm's own"] = sum(1 for k, v in self.cmap.items()
                                                                 if k == v and k not in self.reuse_c)

    def decide_objects(self, entries):
        tmpl = {r["entry"]: r for r in self.T["gameobject_template"]}
        taken = set(self.S.gt) | self.S.reserved["gameobject_template"]
        for e in sorted(entries):
            if e not in tmpl:
                continue
            key = (norm(tmpl[e]["name"]), tmpl[e]["type"])
            if e in self.S.gt and self.S.gt[e] == key:
                self.gmap[e] = e
                self.reuse_g.add(e)
            elif e in taken:
                self.gmap[e] = self.new_id("gameobject", taken | set(self.gmap.values()))
            else:
                self.gmap[e] = e
        self.report["object templates: existing ones reused"] = len(self.reuse_g)
        self.report["object templates: copies on new ids"] = sum(1 for k, v in self.gmap.items() if k != v)

    def select_quests(self, creatures, objects):
        """Quests of the zones: sorted under one of them, or given / ended by what comes over; plus their chains."""
        T = self.T
        qs = {r["Id"]: r for r in T["quest_template"]}
        want = {q for q, r in qs.items() if r["ZoneOrSort"] in self.zones}
        for t, ents in (("creature_questrelation", creatures), ("creature_involvedrelation", creatures),
                        ("gameobject_questrelation", objects), ("gameobject_involvedrelation", objects)):
            want |= {r["quest"] for r in T[t] if r["id"] in ents and r["quest"] in qs
                     and qs[r["quest"]]["ZoneOrSort"] not in EXCLUDED_ZONES}
        todo = list(want)
        while todo:
            q = qs[todo.pop()]
            for k in ("PrevQuestId", "NextQuestId", "NextQuestIdChain"):
                n = abs(q[k] or 0)
                if n in qs and n not in want and qs[n]["ZoneOrSort"] not in EXCLUDED_ZONES:
                    want.add(n)
                    todo.append(n)
        return want

    def open_quests(self, quests):
        """Quests of OPEN_ZONES and those chained straight to them (the breadcrumbs that lead in): Cataclysm ids."""
        qs = {r["Id"]: r for r in self.T["quest_template"] if r["Id"] in quests}
        inside = {q for q, r in qs.items() if r["ZoneOrSort"] in OPEN_ZONES}
        linked = set()
        for q, r in qs.items():
            for k in ("PrevQuestId", "NextQuestId", "NextQuestIdChain"):
                n = abs(r[k] or 0)
                if n in qs and (q in inside) != (n in inside):
                    linked.add(n if q in inside else q)
        self.report["quests: open to everyone (Vashj'ir)"] = len(inside | linked)
        return inside | linked

    def decide_quests(self, quests):
        qs = {r["Id"]: r for r in self.T["quest_template"]}
        taken = set(self.S.qt) | self.S.reserved["quest_template"]
        for q in sorted(quests):
            title = norm(qs[q]["Title"])
            if q in self.S.qt and self.S.qt[q][0] == title:
                self.keep_q.add(q)
                self.qmap[q] = q
            elif q in taken:
                self.qmap[q] = self.new_id("quest", taken | set(self.qmap.values()))
            else:
                self.qmap[q] = q
        self.report["quests: stock's kept (same id and title)"] = len(self.keep_q)
        self.report["quests: rewritten under a stock id (copies on new ids)"] = sum(1 for k, v in self.qmap.items()
                                                                                    if k != v)
        self.report["quests: Cataclysm's own ids"] = sum(1 for k, v in self.qmap.items()
                                                         if k == v and k not in self.keep_q)


def remap(T, P, spawns_c, spawns_g):
    """Neltharion's rows cut down to what comes over, with creature / object / quest ids rewritten."""
    C = lambda e: P.cmap.get(e, e) if e and e > 0 else e
    O = lambda e: P.gmap.get(e, e) if e and e > 0 else e
    Q = lambda q: (P.qmap.get(abs(q), abs(q)) * (1 if q > 0 else -1)) if q else q
    own_c = {e for e in P.cmap if e not in P.reuse_c}
    own_g = {e for e in P.gmap if e not in P.reuse_g}
    port_q = {q for q in P.qmap if q not in P.keep_q}
    list_id = lambda l: C(l // 100) * 100 + l % 100
    out = collections.defaultdict(list)
    cguids = {r["guid"] for r in spawns_c}
    gguids = {r["guid"] for r in spawns_g}
    for r in spawns_c:
        r = dict(r)
        r["id"] = C(r["id"])
        out["creature"].append(r)
    for r in spawns_g:
        r = dict(r)
        r["id"] = O(r["id"])
        out["gameobject"].append(r)
    # loot ids: a copy's loot moves with it, other loot ids keep theirs unless the realm uses them
    loot_maps = {}
    for kind, col in (("c", "lootid"), ("p", "pickpocketloot"), ("s", "skinloot")):
        m = {}
        for r in T["creature_template"]:
            if r["entry"] in own_c and r[col]:
                l = r[col]
                if l in P.S.loot[kind] or P.cmap[r["entry"]] != r["entry"]:
                    m[l] = P.cmap[r["entry"]] if P.cmap[r["entry"]] not in P.S.loot[kind] else None
        loot_maps[kind] = m
    gloot = {}
    for r in T["gameobject_template"]:
        if r["entry"] in own_g and r["type"] == 3 and r["data1"]:
            l = r["data1"]
            if l in P.S.loot["g"] or P.gmap[r["entry"]] != r["entry"]:
                gloot[l] = P.gmap[r["entry"]] if P.gmap[r["entry"]] not in P.S.loot["g"] else None
    for r in T["creature_template"]:
        if r["entry"] not in own_c:
            continue
        r = dict(r)
        r["entry"] = C(r["entry"])
        for k in ("KillCredit1", "KillCredit2"):
            r[k] = C(r[k])
        for k in ("difficulty_entry_1", "difficulty_entry_2", "difficulty_entry_3"):
            r[k] = 0                                      # old world: no heroic versions
        for kind, col in (("c", "lootid"), ("p", "pickpocketloot"), ("s", "skinloot")):
            if r[col] in loot_maps[kind]:
                r[col] = loot_maps[kind][r[col]] or 0
        out["creature_template"].append(r)
    for r in T["gameobject_template"]:
        if r["entry"] not in own_g:
            continue
        r = dict(r)
        r["entry"] = O(r["entry"])
        if r["type"] == 3:
            if r["data1"] in gloot:
                r["data1"] = gloot[r["data1"]] or 0
            r["data8"] = Q(r["data8"])                    # chest: quest
        elif r["type"] == 10:
            r["data1"] = Q(r["data1"])                    # goober: quest
        elif r["type"] == 2:
            pass                                          # questgiver: data3 is the gossip menu (the port maps it)
        out["gameobject_template"].append(r)
    for t, key in (("creature_template_addon", "entry"), ("creature_text", "entry"), ("npc_vendor", "entry"),
                   ("npc_spellclick_spells", "npc_entry"), ("vehicle_template_accessory", "entry")):
        for r in T[t]:
            if r[key] in own_c:
                r = dict(r)
                r[key] = C(r[key])
                if t == "vehicle_template_accessory":
                    r["accessory_entry"] = C(r["accessory_entry"])
                out[t].append(r)
    equip = {P.T_equip.get(r["entry"]) for r in T["creature_template"] if r["entry"] in own_c} | \
            {r["equipment_id"] for r in spawns_c if r["equipment_id"] > 0}
    out["creature_equip_template"] = [r for r in T["creature_equip_template"] if r["entry"] in equip]
    out["creature_model_info"] = T["creature_model_info"]
    out["creature_addon"] = [r for r in T["creature_addon"] if r["guid"] in cguids]
    paths = {r["path_id"] for r in out["creature_addon"] + out["creature_template_addon"] if r["path_id"]}
    out["waypoint_data"] = [r for r in T["waypoint_data"] if r["id"] in paths]
    # quests
    qrows = {r["Id"]: r for r in T["quest_template"]}
    for q in sorted(port_q):
        r = dict(qrows[q])
        r["Id"] = Q(q)
        r["MinLevel"] = max(0, r["MinLevel"] or 0)        # TrinityCore's -1; AzerothCore's column is unsigned
        for k in ("PrevQuestId", "NextQuestId", "NextQuestIdChain", "ExclusiveGroup"):
            r[k] = Q(r[k]) if abs(r[k] or 0) in P.qmap else (r[k] if k == "ExclusiveGroup" and r[k] else r[k])
        for i in range(1, 5):
            v = r["RequiredNpcOrGo%d" % i]
            r["RequiredNpcOrGo%d" % i] = C(v) if v > 0 else (-O(-v) if v < 0 else 0)
        out["quest_template"].append(r)
    for t in ("quest_poi", "quest_poi_points"):
        out[t] = [dict(r, questId=Q(r["questId"])) for r in T[t] if r["questId"] in port_q]
    for t, ents, M in (("creature_questrelation", P.cmap, C), ("creature_involvedrelation", P.cmap, C),
                       ("gameobject_questrelation", P.gmap, O), ("gameobject_involvedrelation", P.gmap, O)):
        out[t] = [dict(r, id=M(r["id"]), quest=Q(r["quest"])) for r in T[t] if r["quest"] in port_q and r["id"] in ents]
    # SmartAI: own creatures / objects / their spawns / their action lists / ported quests
    lists = set()
    for r in T["smart_scripts"]:
        if r["action_type"] in SAI_ACTION_LIST:
            lists.add(r["action_param1"])
    for r in T["smart_scripts"]:
        st, e = r["source_type"], r["entryorguid"]
        ok = ((st == 0 and (e in own_c or -e in cguids)) or (st == 1 and (e in own_g or -e in gguids))
              or (st == 9 and e // 100 in own_c) or (st == 5 and e in port_q))
        if not ok:
            continue
        gos = P.go_summons.get(r["action_param1"]) if r["action_type"] in G.SAI_SPELL_ACTIONS else None
        if gos and not any(g in P.gmap or g in P.S.gt for g in gos):
            P.report["SmartAI casts of spells summoning an object nothing has (left out)"] += 1
            continue
        r = dict(r)
        if st == 0 and e > 0:
            r["entryorguid"] = C(e)
        elif st == 1 and e > 0:
            r["entryorguid"] = O(e)
        elif st == 9:
            r["entryorguid"] = list_id(e)
        elif st == 5:
            r["entryorguid"] = Q(e)
        a = r["action_type"]
        if a in SAI_ACTION_CREATURE:
            r["action_param1"] = C(r["action_param1"])
        elif a in SAI_ACTION_GO:
            r["action_param1"] = O(r["action_param1"])
        elif a in SAI_ACTION_QUEST:
            r["action_param1"] = Q(r["action_param1"])
        elif a in SAI_ACTION_LIST:
            r["action_param1"] = list_id(r["action_param1"]) if r["action_param1"] // 100 in own_c else 0
        elif a in SAI_ACTION_RANDOM_LISTS:
            for i in range(1, 7):
                v = r["action_param%d" % i]
                r["action_param%d" % i] = list_id(v) if v and v // 100 in own_c else 0
        elif a in SAI_ACTION_LIST_RANGE:
            if not (r["action_param1"] // 100 in own_c and r["action_param2"] // 100 in own_c):
                continue
            r["action_param1"], r["action_param2"] = list_id(r["action_param1"]), list_id(r["action_param2"])
        if a in SAI_ACTION_LIST and not r["action_param1"]:
            continue
        if r["target_type"] in SAI_TARGET_CREATURE:
            r["target_param1"] = C(r["target_param1"])
        elif r["target_type"] in SAI_TARGET_GO:
            r["target_param1"] = O(r["target_param1"])
        if r["event_type"] in SAI_EVENT_QUEST:
            r["event_param1"] = Q(r["event_param1"])
        out["smart_scripts"].append(r)
    # conditions on what comes over
    for r in T["conditions"]:
        st, g, e, sid = r["SourceTypeOrReferenceId"], r["SourceGroup"], r["SourceEntry"], r["SourceId"]
        if st == 19 and e not in port_q:
            continue
        if st == 22 and not ((sid == 0 and (e in own_c or -e in cguids)) or (sid == 1 and (e in own_g or -e in gguids))
                             or (sid == 9 and e // 100 in own_c)):
            continue
        if st in (16,) and e not in own_c:
            continue
        if st == 18 and g not in own_c:
            continue
        if st == 25 and g not in P.zones:
            continue
        if st not in (13, 14, 15, 16, 17, 18, 19, 22, 23, 25):
            continue                                      # loot and other sources: not ported
        r = dict(r)
        if st == 19:
            r["SourceEntry"] = Q(e)
        elif st == 22 and e > 0:
            r["SourceEntry"] = C(e) if sid == 0 else (O(e) if sid == 1 else list_id(e))
        elif st == 16:
            r["SourceEntry"] = C(e)
        elif st == 18:
            r["SourceGroup"] = C(g)
        ct = r["ConditionTypeOrReference"]
        if ct in QUEST_CONDITIONS:
            r["ConditionValue1"] = Q(r["ConditionValue1"])
        elif ct == 29:
            r["ConditionValue1"] = C(r["ConditionValue1"])
        elif ct == 30:
            r["ConditionValue1"] = O(r["ConditionValue1"])
        elif ct == 31 and r["ConditionValue1"] == 3:
            r["ConditionValue2"] = C(r["ConditionValue2"])
        elif ct == 31 and r["ConditionValue1"] == 5:
            r["ConditionValue2"] = O(r["ConditionValue2"])
        out["conditions"].append(r)
    # gossip: the menus the creatures, objects and SmartAI use, and the menus their options lead to
    menus = {r["gossip_menu_id"] for r in out["creature_template"] if r["gossip_menu_id"]}
    menus |= {r["data3"] for r in out["gameobject_template"] if r["type"] == 2 and r["data3"]}
    menus |= {r["action_param1"] for r in out["smart_scripts"] if r["action_type"] == 98}
    menus |= {r["SourceGroup"] for r in out["conditions"] if r["SourceTypeOrReferenceId"] in (14, 15)}
    opts = collections.defaultdict(list)
    for r in T["gossip_menu_option"]:
        opts[r["menu_id"]].append(r)
    todo = list(menus)
    while todo:
        for o in opts[todo.pop()]:
            if o["action_menu_id"] and o["action_menu_id"] not in menus:
                menus.add(o["action_menu_id"])
                todo.append(o["action_menu_id"])
    out["gossip_menu"] = [r for r in T["gossip_menu"] if r["entry"] in menus]
    out["gossip_menu_option"] = [r for r in T["gossip_menu_option"] if r["menu_id"] in menus]
    texts = {r["text_id"] for r in out["gossip_menu"]} | {r["action_param2"] for r in out["smart_scripts"]
                                                          if r["action_type"] == 98}
    out["npc_text"] = [r for r in T["npc_text"] if r["ID"] in texts]
    out["conditions"] = [r for r in out["conditions"] if r["SourceTypeOrReferenceId"] not in (14, 15)
                         or r["SourceGroup"] in menus]
    # loot of the ported templates
    want = collections.defaultdict(set)
    for r in out["creature_template"]:
        want["creature_loot_template"].add(r["lootid"])
        want["pickpocketing_loot_template"].add(r["pickpocketloot"])
        want["skinning_loot_template"].add(r["skinloot"])
    want["gameobject_loot_template"] = {r["data1"] for r in out["gameobject_template"] if r["type"] == 3}
    back = {"creature_loot_template": {v: k for k, v in loot_maps["c"].items() if v},
            "pickpocketing_loot_template": {v: k for k, v in loot_maps["p"].items() if v},
            "skinning_loot_template": {v: k for k, v in loot_maps["s"].items() if v},
            "gameobject_loot_template": {v: k for k, v in gloot.items() if v}}
    for t, ids in want.items():
        src = {back[t].get(i, i): i for i in ids if i}
        out[t] = [dict(r, entry=src[r["entry"]]) for r in T[t] if r["entry"] in src]
    # zone phases and area auras of the zones (Cataclysm's in-zone quest phases)
    out["phase_definitions"] = [r for r in T["phase_definitions"] if r["zoneId"] in P.zones]
    out["spell_area"] = [dict(r, quest_start=Q(r["quest_start"]), quest_end=Q(r["quest_end"])) for r in T["spell_area"]
                         if r["area"] in P.zones and (not r["quest_start"] or r["quest_start"] in port_q)
                         and (not r["quest_end"] or r["quest_end"] in port_q)]
    # SmartAI waypoint paths (WP_START's second param) the ported scripts walk
    wps = {r["action_param2"] for r in out["smart_scripts"] if r["action_type"] == 53}
    out["waypoints"] = [r for r in T["waypoints"] if r["entry"] in wps]
    for t in ("spell_target_position", "spell_scripts"):
        out[t] = T[t]                                     # cut to the ported spells in Port.phasing
    return out


def stock_spell_rules():
    """{(source, effect mask, spell, id)} of the spell conditions (SPELL_RULES) of the core's world database."""
    row = re.compile(r"\s*(?:INSERT INTO.*VALUES\s*)?\((\d+),\s*(\d+),\s*(-?\d+),\s*(\d+),")
    out = set()
    for path in [os.path.join(AC_SQL, "base", "db_world", "conditions.sql")] + sorted(
            glob.glob(os.path.join(AC_SQL, "updates", "db_world", "*.sql"))):
        inside = False
        with open(path, encoding="utf8", errors="replace") as f:
            for line in f:
                if line.startswith(("INSERT", "REPLACE")):
                    inside = "`conditions`" in line
                m = row.match(line) if inside else None
                if m and int(m[1]) in SPELL_RULES:
                    out.add(tuple(map(int, m.groups())))
                if line.rstrip().endswith(";"):
                    inside = False
    if not out:
        sys.exit("%s: no spell conditions" % AC_SQL)
    return out


def scripted_spells():
    """The spells of the core's spell_script_names: their scripts pick the targets."""
    with open(os.path.join(AC_SQL, "base", "db_world", "spell_script_names.sql"), encoding="utf8") as f:
        return {int(s) for s in re.findall(r"^\(-?(\d+),", f.read(), re.M)}


def leave_to_stock(rows, stock, creatures, objects, stock_spells, scripted):
    """(rows without the rules of spells stock has rules for, or that are STOCK_ONLY_SPELLS, without cast rules on
    `stock_spells` (stock allows those casts) and without target rules on those that are `scripted`. Target rules on
    the other stock spells stay: without one the core takes any target near;
    the rules among those that aim a stock rule's effects at `creatures` or `objects`, which only this modpak has, as
    ElseGroups from OWN_GROUP on, beside stock's)."""
    spells = {(k[0], k[2]) for k in stock}
    kept, groups = [], collections.defaultdict(list)
    for r in rows:
        if r[0] in SPELL_RULES and ((r[0], r[2]) in spells or r[2] in STOCK_ONLY_SPELLS
                                    or (r[2] in stock_spells and (r[0] == 17 or r[2] in scripted))):
            groups[tuple(r[:5])].append(r)
        else:
            kept.append(r)
    own, last = [], collections.Counter()
    for k, group in groups.items():
        if k[:4] in stock and any(r[5] == 31 and not r[10] and r[8] in {3: creatures, 5: objects}.get(r[7], ())
                                  for r in group):
            own += [r[:4] + [OWN_GROUP + last[k[:4]]] + r[5:] for r in group]
            last[k[:4]] += 1
    return kept, own


class Port(G.Port):
    """cata_gilneas_port.Port over the remapped rows, with F-175's ids and the phase."""

    def __init__(self, t, dest, plan, hide):
        self.x, self.dest, self.files = None, dest, {}
        self.plan, self.hide = plan, hide
        self.t = collections.defaultdict(list, t)
        self.stock_spells = G.dbc_ids("Spell") | G.modpak_spells()
        self.stock_sounds = G.dbc_ids("SoundEntries")
        self.stock_cdisp = G.dbc_ids("CreatureDisplayInfo")
        self.stock_extra = G.dbc_ids("CreatureDisplayInfoExtra")
        self.stock_models = G.dbc_ids("CreatureModelData")
        self.stock_gdisp = G.dbc_ids("GameObjectDisplayInfo")
        self.stock_ft = G.dbc_ids("FactionTemplate")
        self.stock_npcsounds = G.dbc_ids("NPCSounds")
        self.stock_soundData = G.dbc_ids("CreatureSoundData")
        self.items = G.CataItems(G.CATA_DBC, G.STOCK_DBC)
        self.items.stock_items |= plan.S.items
        self.entries = {r["entry"] for r in self.t["creature_template"]}
        self.goentries = {r["entry"] for r in self.t["gameobject_template"]}
        self.quests = {r["Id"] for r in self.t["quest_template"]}
        self.known_creatures = self.entries | {plan.cmap[e] for e in plan.reuse_c}
        G.STOCK_CREATURES.clear()
        G.STOCK_CREATURES.update(plan.cmap[e] for e in plan.reuse_c)
        G.STOCK_GAMEOBJECTS.clear()
        G.STOCK_GAMEOBJECTS.update(plan.gmap[e] for e in plan.reuse_g)
        self.cguid = {r["guid"]: CREATURE_GUID + i for i, r in enumerate(sorted(self.t["creature"],
                                                                                 key=lambda r: r["guid"]))}
        self.gguid = {r["guid"]: GAMEOBJECT_GUID + i for i, r in enumerate(sorted(self.t["gameobject"],
                                                                                  key=lambda r: r["guid"]))}
        self.paths = {}
        menus = sorted({r["entry"] for r in self.t["gossip_menu"]} | {r["menu_id"] for r in self.t["gossip_menu_option"]})
        self.menu = {m: MENU_BASE + i for i, m in enumerate(menus)}
        self.text = {t: TEXT_BASE + i for i, t in enumerate(sorted({r["ID"] for r in self.t["npc_text"]}))}
        self.item_ids, self.spells = {}, set()
        self.assets = set()

    def spell_rules(self, rows):
        rows, self.own_rules = leave_to_stock(rows, stock_spell_rules(), self.entries, self.goentries,
                                              G.dbc_ids("Spell"), scripted_spells())
        return rows

    def neltharion_spells(self):
        pass                                              # Gilneas' server spells: F-130's

    def port_displays(self, ids):
        """Displays from 4.3.4's DBCs (4.0.6a lacks 4.1-4.3's); a model id stock lacks counts when WHE-common has its
        converted file (tools/models/cata_world_assets.py) or the stock client has the file. Every file the new displays name goes to ASSET_LIST."""
        cd, ce, cm = (c406.Dbc(os.path.join(DBC434, n + ".dbc")) for n in
                      ("CreatureDisplayInfo", "CreatureDisplayInfoExtra", "CreatureModelData"))
        have, stock = common_files(), [Archive(os.path.join(CLIENT, p)) for p in STOCK_MPQS]
        m2 = lambda p: re.sub(r"\.(mdx|mdl)$", ".m2", p, flags=re.I)  # noqa: E731
        present = lambda p: p.upper() in have or any(a.has(p) for a in stock)  # noqa: E731
        G.CATA_MODELS = {r[0] for r in cm.records if r[0] not in self.stock_models and present(m2(cm.s(r[2])))}
        for d in ids - self.stock_cdisp:
            r = cd.get(d)
            if not r:
                continue
            model = cm.get(r[1])
            if model and r[1] not in self.stock_models:
                self.assets.add(m2(cm.s(model[2])))
            folder = (m2(cm.s(model[2])) if model else "").rpartition("\\")[0]
            for o in r[6:9]:
                if o and folder and cd.s(o):
                    self.assets.add(folder + "\\" + cd.s(o) + ".blp")
            x = ce.get(r[3]) if r[3] and r[3] not in self.stock_extra else None
            if x and ce.s(x[20]):
                self.assets.add("Textures\\BakedNpcTextures\\" + ce.s(x[20]))
        old, G.CATA_DBC = G.CATA_DBC, DBC434
        try:
            return super().port_displays(ids)
        finally:
            G.CATA_DBC = old

    def npc_sounds(self, ids):
        known = c406.Dbc(os.path.join(G.CATA_DBC_406, "NPCSounds.dbc")).rows
        old, G.CATA_DBC = G.CATA_DBC, G.CATA_DBC_406      # 4.3.4's sound DBCs aren't extracted: 4.0.6a's voices only
        try:
            return super().npc_sounds({i for i in ids if i in known})
        finally:
            G.CATA_DBC = old

    def gameobjects(self):
        gd = c406.Dbc(os.path.join(DBC434, "GameObjectDisplayInfo.dbc"))
        for r in self.t["gameobject_template"]:
            x = gd.get(r["displayId"]) if r["displayId"] not in self.stock_gdisp else None
            if x and gd.s(x[1]):
                self.assets.add(re.sub(r"\.(mdx|mdl)$", ".m2", gd.s(x[1]), flags=re.I))
        old, G.CATA_DBC = G.CATA_DBC, DBC434
        try:
            return super().gameobjects()
        finally:
            G.CATA_DBC = old

    def vehicle(self, vid):
        """Stock's or another modpak's vehicle as it is (vehicle ids are retail's: the same vehicle), else the 4.0.6a
        row and its seats under Cataclysm's ids."""
        import mop_wandering_isle_port as wi
        if not hasattr(self, "vdbc"):
            self.vdbc = c406.Dbc(os.path.join(G.CATA_DBC, "Vehicle.dbc"))
            self.sdbc = c406.Dbc(os.path.join(G.CATA_DBC, "VehicleSeat.dbc"))
            self.stock_vehicles, self.stock_seats, self.vehicles = G.dbc_ids("Vehicle"), G.dbc_ids("VehicleSeat"), {}
            self.out_vehicles, self.out_seats, self.seat_map = [], [], {}
            wi.TAG = TAG
            self.other_vehicles, self.other_seats = wi.taken("vehicle", "id"), wi.taken("vehicleseat", "id")
            self.taken_vehicles, self.taken_seats = set(), set()
            self.stock_seats |= self.other_seats
        if vid in self.other_vehicles:
            return vid
        return wi.Port.vehicle(self, vid)

    def spawns(self):
        c, a = [], []
        walkers = self.walkers()
        # spawns of OPEN_ZONES and the givers / enders of their quests elsewhere keep their phase (seen by everyone)
        givers = {k: {r["id"] for t in ("questrelation", "involvedrelation") for r in self.t["%s_%s" % (k, t)]
                      if r["quest"] in self.plan.open_q} for k in ("creature", "gameobject")}
        opened = collections.Counter()

        def phase_of(kind, r):
            m = r["phaseMask"]
            if (r["zone"] in OPEN_ZONES or r["id"] in givers[kind]
                    or (kind == "creature" and r["zone"] in NEW_ZONES and r["id"] == SPIRIT_HEALER)):
                opened[kind] += 1
                return m
            return (m & ~1) | (PHASE if m & 1 else 0)
        for r in sorted(self.t["creature"], key=lambda r: r["guid"]):
            e = r["id"]
            if e not in self.known_creatures:
                continue
            q = r["equipment_id"]
            eq = 0 if q < 0 or e in G.STOCK_CREATURES else (self.equip_ids.get((e, q), 0) if q > 0 else
                                                            (1 if any(k[0] == e for k in self.equip_ids) else 0))
            mt = r["MovementType"]
            if mt == 2 and r["guid"] not in walkers[0] and e not in walkers[1]:
                mt = 0
            c.append([self.cguid[r["guid"]], e, r["map"], 0, 0, 1, phase_of("creature", r), eq,
                      r["position_x"], r["position_y"], r["position_z"], r["orientation"], r["spawntimesecs"],
                      r["spawndist"], 0, 1, 0, mt, 0, 0, 0, "", 0, 1, "[gen %s]" % TAG])
        for r in self.t["creature_addon"]:
            g = self.cguid.get(r["guid"])
            if g:
                a.append([g, self.path(r["path_id"]), r["mount"], r["bytes1"], r["bytes2"], r["emote"], 0,
                          self.auras(r["auras"], "spawn %d" % r["guid"])])
        g = [[self.gguid[r["guid"]], r["id"], r["map"], 0, 0, 1, phase_of("gameobject", r),
              r["position_x"], r["position_y"], r["position_z"], r["orientation"]]
             + G.go_rotation(r["orientation"], r["rotation0"], r["rotation1"], r["rotation2"], r["rotation3"])
             + [r["spawntimesecs"], r["animprogress"], r["state"], "", 0, "[gen %s]" % TAG]
             for r in sorted(self.t["gameobject"], key=lambda r: r["guid"]) if r["id"] in self.goentries
             or r["id"] in G.STOCK_GAMEOBJECTS]
        for kind, n in opened.items():
            self.plan.report["%s: open to everyone (Vashj'ir)" % kind] = n
        self.write("40_creature", G.insert(
            "creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x position_y position_z "
            "orientation spawntimesecs wander_distance currentwaypoint curhealth curmana MovementType npcflag "
            "unit_flags dynamicflags ScriptName VerifiedBuild CreateObject Comment".split(), c,
            "DELETE FROM `creature` WHERE `guid` BETWEEN %d AND %d;" % (CREATURE_GUID, CREATURE_GUID + 499999)))
        self.write("41_creature_addon", G.insert(
            "creature_addon", "guid path_id mount bytes1 bytes2 emote visibilityDistanceType auras".split(), a,
            "DELETE FROM `creature_addon` WHERE `guid` BETWEEN %d AND %d;" % (CREATURE_GUID, CREATURE_GUID + 499999)))
        self.write("42_gameobject", G.insert(
            "gameobject", "guid id map zoneId areaId spawnMask phaseMask position_x position_y position_z orientation "
            "rotation0 rotation1 rotation2 rotation3 spawntimesecs animprogress state ScriptName VerifiedBuild "
            "Comment".split(), g,
            "DELETE FROM `gameobject` WHERE `guid` BETWEEN %d AND %d;" % (GAMEOBJECT_GUID, GAMEOBJECT_GUID + 499999)))
        wp = [[self.paths[r["id"]], r["point"], r["position_x"], r["position_y"], r["position_z"], r["orientation"], "",
               r["delay"], r["move_flag"], 0, 100, 0] for r in self.t["waypoint_data"] if r["id"] in self.paths]
        self.write("43_waypoint_data", G.insert(
            "waypoint_data", "id point position_x position_y position_z orientation Comment delay move_type action "
            "action_chance wpguid".split(), wp,
            "DELETE FROM `waypoint_data` WHERE `id` BETWEEN %d AND %d;" % (PATH_BASE, PATH_BASE + 999999)))

    def path(self, p):
        if not p:
            return 0
        if p not in self.paths:
            self.paths[p] = PATH_BASE + len(self.paths) + 1
        return self.paths[p]

    def phasing(self):
        # spell positions and scripts only of the spells this port adds: stock's own rows stay stock's
        for t in ("spell_target_position", "spell_scripts"):
            self.t[t] = [r for r in self.t[t] if r["id"] in self.spells]
        fixes, G.FIXES_DIR = G.FIXES_DIR, os.path.join(HERE, "cata_gilneas_fixes")   # phase_definitions_table.sql
        try:
            super().phasing()
        finally:
            G.FIXES_DIR = fixes

    def extras(self):
        """The phase: Cataclysm's quests only there, stock's replaced ones not there, stock spawns hidden there."""
        S = self.plan.S
        cond = []
        for q in sorted(self.quests - self.plan.open_q):
            groups = S.cond.get((19, 0, q, 0), {0}) | {r["ElseGroup"] for r in self.t["conditions"]
                                                       if r["SourceTypeOrReferenceId"] == 19 and r["SourceEntry"] == q}
            for eg in sorted(groups):
                cond.append([19, 0, q, 0, eg, 26, 0, PHASE, 0, 0, 0, 0, 0, "", "F-175: Cataclysm World phase only"])
        stock = sorted(q for q, (title, sort) in S.qt.items() if q < STOCK_QUEST_MAX and sort in self.plan.zones
                       and q not in self.plan.keep_q)
        for q in stock:
            for eg in sorted(S.cond.get((19, 0, q, 0), {0})):
                cond.append([19, 0, q, 0, eg, 26, 0, PHASE, 0, 1, 0, 0, 0, "",
                             "F-175: Cataclysm replaced it, not offered in the Cataclysm World phase"])
        # Cataclysm's in-zone quest phases: only with the aura. A zone with phase definitions is PhaseMgr's (F-013), which
        # ORs the aura's phase onto what the definitions give, so the aura's bit stays
        phase_groups = collections.defaultdict(set)
        for r in self.t["conditions"]:
            if r["SourceTypeOrReferenceId"] == G.CONDITION_PHASE_SOURCE[0]:
                phase_groups[(r["SourceGroup"], r["SourceEntry"])].add(r["ElseGroup"])
        pcond = []
        for r in self.t["phase_definitions"]:
            if r["zoneId"] in OPEN_ZONES:
                continue                                  # an open zone's quest phases are everyone's
            for eg in sorted(phase_groups.get((r["zoneId"], r["entry"]), {0})):
                pcond.append([G.CONDITION_PHASE_SOURCE[1], r["zoneId"], r["entry"], 0, eg, 1, 0, AURA, 0, 0, 0, 0, 0,
                              "", "F-175: Cataclysm World phase only"])
        vis = []
        for kind, rows_ in (("creature", self.hide["creature"]), ("gameobject", self.hide["gameobject"])):
            for g, e in rows_:
                if (30, 0 if kind == "creature" else 1, e, g) in S.cond:
                    continue                              # has visibility rules of its own
                vis.append([30, 0 if kind == "creature" else 1, e, g, 0, 1, 0, AURA, 0, 0, 1, 0, 0, "",
                            "F-175: hidden in the Cataclysm World phase"])
        cols = ("SourceTypeOrReferenceId SourceGroup SourceEntry SourceId ElseGroup ConditionTypeOrReference "
                "ConditionTarget ConditionValue1 ConditionValue2 ConditionValue3 NegativeCondition ErrorType ErrorTextId "
                "ScriptName Comment").split()
        self.write("71_phase_quests", G.insert(
            "conditions", cols, cond, "DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 19 AND "
            "`ConditionTypeOrReference` = 26 AND `ConditionValue1` = %d AND `Comment` LIKE 'F-175:%%';" % PHASE))
        self.write("73_phase_definition_aura", G.insert(
            "conditions", cols, pcond, "DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = %d AND "
            "`ConditionTypeOrReference` = 1 AND `ConditionValue1` = %d AND `Comment` LIKE 'F-175:%%';"
            % (G.CONDITION_PHASE_SOURCE[1], AURA)))
        self.write("72_hidden_stock_spawns", G.insert(
            "conditions", cols, vis, "DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 30 AND "
            "`ConditionTypeOrReference` = 1 AND `ConditionValue1` = %d AND `Comment` LIKE 'F-175:%%';" % AURA))
        self.write("75_stock_spell_targets", G.insert("conditions", cols, self.own_rules, own_rules_delete(self.own_rules)))
        self.plan.report["quests: stock ones not offered in the phase"] = len(stock)
        self.plan.report["visibility conditions written"] = len(vis)
        self.graveyards()

    def graveyards(self):
        """NEW_ZONES' graveyards, and a spirit healer at those no ported healer is near."""
        links, locs = self.plan.graveyards
        healers = [(r["map"], r["position_x"], r["position_y"]) for r in self.t["creature"] if r["id"] == SPIRIT_HEALER]
        gy, gz, add = [], [], []
        for i in sorted({i for i, _, _ in links}):
            if i not in locs:
                continue                                  # not in 4.0.6a (or on another map)
            m, x, y, z, name = locs[i]
            gy.append([GRAVEYARD_BASE + i, m, x, y, z, name + " (F-175)"])
            for _, zone, faction in sorted(l for l in links if l[0] == i):
                gz.append([GRAVEYARD_BASE + i, zone, faction, name + " (F-175)"])
            if not any(hm == m and math.hypot(hx - x, hy - y) < HEALER_REACH for hm, hx, hy in healers):
                add.append([CREATURE_GUID + 499000 + len(add), SPIRIT_HEALER, m, 0, 0, 1, 1, 0, x, y, z, 0.0, 60,
                            0, 0, 1, 0, 0, 0, 0, 0, "", 0, 1, "[gen %s] spirit healer of graveyard %d" % (TAG, i)])
        ids = "%d AND %d" % (GRAVEYARD_BASE, GRAVEYARD_BASE + 99999)
        sql = (G.insert("game_graveyard", "ID Map x y z Comment".split(), gy,
                        "DELETE FROM `game_graveyard` WHERE `ID` BETWEEN %s;" % ids)
               + G.insert("graveyard_zone", "ID GhostZone Faction Comment".split(), gz,
                          "DELETE FROM `graveyard_zone` WHERE `ID` BETWEEN %s;" % ids)
               + G.insert("creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x position_y "
                          "position_z orientation spawntimesecs wander_distance currentwaypoint curhealth curmana "
                          "MovementType npcflag unit_flags dynamicflags ScriptName VerifiedBuild CreateObject "
                          "Comment".split(), add))
        self.write("74_graveyards", sql)
        self.plan.report["graveyards of the new zones"] = len(gy)
        self.plan.report["spirit healers added at graveyards without one"] = len(add)

    def run(self):
        super().run()
        self.extras()
        with open(os.path.join(self.dest, ASSET_LIST), "w", encoding="utf8", newline="\n") as f:
            f.writelines(p + "\n" for p in sorted(self.assets))
        for name in ("71_phase_quests", "72_hidden_stock_spawns", "73_phase_definition_aura", "74_graveyards",
                     "75_stock_spell_targets"):
            sql = self.files.get(os.path.join(G.SQL_DIR, "zz_[AUTO,%s]_%s.sql" % (TAG, name)))
            if not sql:
                continue
            path = os.path.join(self.dest, G.SQL_DIR, "zz_[AUTO,%s]_%s.sql" % (TAG, name))
            with open(path, "w", encoding="utf8", newline="\n") as f:
                f.write("-- Generated by tools/races/cata_world_port.py: change the script, not this file.\n\n" + sql)


def common_files():
    """Upper-case client paths of WHE-common's COMMON_ROOTS."""
    out = set()
    for root in COMMON_ROOTS:
        base = os.path.join(COMMON, root)
        for dirpath, _, names in os.walk(base):
            rel = os.path.relpath(dirpath, base).replace(os.sep, "\\")
            out.update(((rel + "\\" + n) if rel != "." else n).upper() for n in names)
    return out


def configure_base_port():
    """cata_gilneas_port's module settings, for the world instead of Gilneas."""
    G.TAG = TAG
    G.SOURCE_MAPS = ()
    G.CREATURE_GUID, G.GAMEOBJECT_GUID, G.PATH_BASE = CREATURE_GUID, GAMEOBJECT_GUID, PATH_BASE
    G.MENU_BASE, G.TEXT_BASE = MENU_BASE, TEXT_BASE
    G.SCRIPTS = set()                                     # no C++ scripts come over
    G.SCRIPT_CREATURES, G.SCRIPT_SPELLS = set(), set()
    G.FIXED_SPELLS = set()
    G.FACTION_FIX, G.SAI_ROW_DROP, G.SAI_ROW_PARAMS = {}, set(), {}
    G.FIXES_DIR = os.path.join(HERE, "cata_world_fixes")
    G.CATA_DBC_406 = G.CATA_DBC


def load(world, cache):
    if cache and os.path.exists(cache) and (not world or os.path.getmtime(cache) > os.path.getmtime(world)):
        return pickle.load(open(cache, "rb"))
    tabs = X.read_dump(world, set(MAPS))
    t = {n: [r for r, _ in tabs[n].rows()] for n in X.TABLES}
    if cache:
        pickle.dump(t, open(cache, "wb"))
    return t


def cata_graveyards(world):
    """([(Cataclysm graveyard id, zone, faction)] of NEW_ZONES from the dump's game_graveyard_zone,
    {id: (map, x, y, z, name)} from 4.0.6a's WorldSafeLocs.dbc)."""
    links, inside = [], False
    with open(world, encoding="utf8", errors="replace") as f:
        for line in f:
            if line.startswith("REPLACE INTO `game_graveyard_zone`") or line.startswith("INSERT INTO `game_graveyard_zone`"):
                inside = True
                continue
            if inside:
                m = re.match(r"\s*\((\d+), (\d+), (\d+)\)([,;])", line)
                if not m:
                    break
                if int(m.group(2)) in NEW_ZONES:
                    links.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
                if m.group(4) == ";":
                    break
    if not links:
        sys.exit("%s: no game_graveyard_zone rows of the new zones" % world)
    d = open(os.path.join(G.CATA_DBC, "WorldSafeLocs.dbc"), "rb").read()
    _, n, _, size, _ = struct.unpack_from("<4s4I", d)
    strings = 20 + n * size
    locs = {}
    for i in range(n):
        o = 20 + i * size
        gid, m = struct.unpack_from("<2I", d, o)
        x, y, z = struct.unpack_from("<3f", d, o + 8)
        s = strings + struct.unpack_from("<I", d, o + 20)[0]
        if m in MAPS:
            locs[gid] = (m, round(x, 3), round(y, 3), round(z, 3), d[s:d.index(b"\0", s)].decode("utf8", "replace"))
    return links, locs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("snapshot")
    ap.add_argument("--modpak", default=os.path.join(HERE, "..", "..", "modpaks", "F-175_cata-world-content"))
    ap.add_argument("--world", default="D:/wow-scratch/neltharion-world/world.sql")
    ap.add_argument("--cache", default="D:/wow-scratch/cata-world/nelth01.pickle")
    ap.add_argument("--out", help="write dbc/ and sql/ here instead of into --modpak (which still counts as this "
                    "modpak's own ids), so the checkout keeps its files while it runs")
    ap.add_argument("--plan-only", action="store_true", help="print the id decisions and counts, write nothing")
    a = ap.parse_args()
    configure_base_port()
    T = load(a.world, a.cache)
    S = Snapshot(a.snapshot, os.path.join(HERE, "..", "..", "modpaks"), a.modpak)
    P = Plan(T, S)
    P.T_equip = {r["entry"]: r["equipment_id"] for r in T["creature_template"]}
    port_c, hide_c = P.match("creature")
    port_g, hide_g = P.match("gameobject")
    seeds_c = {r["id"] for r in port_c}
    seeds_g = {r["id"] for r in port_g}
    # quest givers / enders among the kept (matched) spawns count too: they get the phase's quests
    in_zone_c = {r["id"] for r in T["creature"] if r["map"] in MAPS and r["zone"] in P.zones}
    in_zone_g = {r["id"] for r in T["gameobject"] if r["map"] in MAPS and r["zone"] in P.zones}
    quests = P.select_quests(in_zone_c, in_zone_g)
    qrows = [r for r in T["quest_template"] if r["Id"] in quests]
    P.go_summons = P.spell_summons(GO_SUMMON_EFFECTS)
    P.decide_creatures(P.creature_closure(seeds_c | {r["id"] for r in T["creature_questrelation"]
                                                     + T["creature_involvedrelation"] if r["quest"] in quests
                                                     and r["id"] in in_zone_c}, qrows))
    P.decide_objects(seeds_g | {-r["RequiredNpcOrGo%d" % i] for r in qrows for i in range(1, 5)
                                if r["RequiredNpcOrGo%d" % i] < 0}
                     | {r["id"] for r in T["gameobject_questrelation"] + T["gameobject_involvedrelation"]
                        if r["quest"] in quests and r["id"] in in_zone_g}
                     | {g for s, gs in P.go_summons.items() if s in P.spells_used for g in gs})
    P.decide_quests(quests)
    P.open_q = {P.qmap[q] for q in P.open_quests(quests)}
    P.graveyards = cata_graveyards(a.world)
    print("zones (%d): %s" % (len(P.zones), " ".join(map(str, sorted(P.zones)))))
    for k, v in sorted(P.report.items()):
        print("  %s: %d" % (k, v))
    if a.plan_only:
        return
    t = remap(T, P, port_c, port_g)
    for sub in ("dbc", "sql"):
        import shutil
        shutil.rmtree(os.path.join(a.out or a.modpak, sub), ignore_errors=True)
    port = Port(t, a.out or a.modpak, P, {"creature": hide_c, "gameobject": hide_g})
    port.run()
    for k, v in sorted(P.report.items()):
        print("  %s: %d" % (k, v))


if __name__ == "__main__":
    main()
