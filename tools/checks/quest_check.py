#!/usr/bin/env python3
"""Walk a zone's quests for one race and class and report what would stop a player, without playing.

    python quest_check.py --zone 4737 --race 9 --class 1            # Kezan, goblin warrior
    python quest_check.py --zone 4737 --race 9 --refresh            # fetch the realm's tables again first
    python quest_check.py --zone 4755,4714 --race 22                # Gilneas City + Gilneas, one chain, Worgen
    python quest_check.py --zone 12 --race 1 --world war_world --aura 153001   # Elwynn in the Cataclysm phase
    python quest_check.py --selftest

Reads a realm's deployed data: its world DB and the built `dbc` database (Spell, AreaTable) on gai1gai1, fetched once
over SSH (through WSL's ssh-agent, as deploy-dbc.sh does) into --cache as TSV; and the script names the core registers,
scanned from local checkouts (--core, --module). The server's own checkout may differ from these.

The walk starts with the zone's quests (quest_template.QuestSortID) whose prerequisites are met and takes them one at a
time, as if only that quest were in the log. For each quest it checks, in the player's phase at that step (spell_area
PHASE auras and object-visibility conditions evaluated on quest states):
  - a giver and an ender the player can see (or an item, a spell, SmartAI or auto-complete that does their job)
  - every objective: kill/use targets spawned, summoned or credited (KillCredit, SmartAI, spells, C++ scripts),
    items that drop or are given somewhere, exploration/event credit
  - the spells involved exist in the built Spell.dbc, their triggers, transforms and summons exist, and their
    spell scripts, the quest NPCs' C++ scripts and SmartAI rows are really there
A quest with a blocker is still counted as done, so what follows it is checked too. Quests of the zone the walk never
reaches are listed at the end.

The player's phase is the zone's phase_definitions (PhaseMgr, GoblinStartZone.Enable assumed on) plus PHASE auras of
spell_area rows in the zone's areas and the quest's on-accept spell. Quests are taken in the order they become available.

Limits: one quest at a time (no state of other active quests, items or auras beyond the above), spawn positions aren't
matched to areas, level and reputation aren't checked, condition kinds not modelled count as met, and C++ scripts only
count as "mentions the id" (not verified). Behaviour (whether an aura sticks, a script fires) needs a real run."""
import argparse, collections, csv, gzip, io, json, os, re, subprocess, sys, tarfile

HOST = "medviten@100.110.63.66"
CONF = "/games/wow/software/256-scripts/build-dbc.conf"
TABLES = {  # table -> columns ('*' = all)
    "quest_template": "*", "quest_template_addon": "*", "creature_queststarter": "*", "creature_questender": "*",
    "gameobject_queststarter": "*", "gameobject_questender": "*",
    "creature": "guid,id,map,phaseMask,position_x,position_y,position_z",
    "gameobject": "guid,id,map,phaseMask,position_x,position_y,position_z",
    "creature_template": "entry,name,KillCredit1,KillCredit2,npcflag,lootid,VehicleId,AIName,ScriptName,unit_flags,faction",
    "gameobject_template": "*", "creature_loot_template": "Entry,Item,Reference,Chance,QuestRequired",
    "gameobject_loot_template": "Entry,Item,Reference,Chance,QuestRequired",
    "item_loot_template": "Entry,Item,Reference,Chance,QuestRequired",
    "reference_loot_template": "Entry,Item,Reference,Chance,QuestRequired",
    "item_template": "entry,name,startquest,ScriptName,spellid_1,spellid_2,spellid_3,spellid_4,spellid_5",
    "smart_scripts": "*", "conditions": "*", "spell_area": "*", "spell_script_names": "*", "spell_linked_spell": "*",
    "areatrigger_involvedrelation": "*", "npc_spellclick_spells": "*", "npc_vendor": "entry,item",
    "event_scripts": "*", "spell_scripts": "*", "creature_template_spell": "*", "phase_definitions": "*",
}
DBC_TABLES = {"spell": "id,spell_name_enus," + ",".join(
    "%s_%d" % (c, i) for c in ("effect", "effect_apply_aura_name", "effect_misc_value_a", "effect_trigger_spell",
                               "effect_item_type") for i in (1, 2, 3)),
    "areatable": "id,map_id,zone_id,name_enus"}

# AzerothCore constants (QuestDef.h, SmartScriptMgr.h, SharedDefines.h, SpellAuraDefines.h, ScriptMgr)
QF_AUTOCOMPLETE, QF_TRACKING = 0x10000, 0x400
QSF_EVENT = 0x2
SA_OFFER_QUEST, SA_CAST, SA_SUMMON, SA_EXPLORED, SA_GROUPEVENT, SA_KILLED, SA_SUMMON_GO, SA_ADD_ITEM = 7, 11, 12, 15, 26, 33, 50, 56
SA_CASTS = (11, 75, 85, 86, 134)
SE_QUEST_COMPLETE, SE_CREATE_ITEM, SE_SUMMON, SE_TRANS_DOOR, SE_CREATE_RANDOM, SE_SEND_EVENT = 16, 24, 28, 50, 59, 61
SE_TRIGGER, SE_SUMMON_GO_WILD, SE_KILL_CREDIT, SE_KILL_CREDIT2, SE_FORCE_CAST, SE_QUEST_START = 64, 76, 90, 134, 140, 150
SE_CREATE_ITEM_2, SE_APPLY_AURA, SE_TRIGGER_MISSILE = 157, 6, 32
AURA_PERIODIC_TRIGGER, AURA_PROC_TRIGGER, AURA_TRANSFORM, AURA_PHASE = 23, 42, 56, 261
EV_QUEST_EXPLORED, EV_KILL_CREDIT, EV_SUMMON, EV_CAST, EV_CREATE_ITEM = 7, 8, 10, 15, 17
# quest status as spell_area and CONDITION_QUESTSTATE see it: bit (1 << status)
ST_NONE, ST_COMPLETE, ST_INCOMPLETE, ST_REWARDED = 0, 1, 3, 6
COND_AURA, COND_REWARDED, COND_TAKEN, COND_NONE, COND_CLASS, COND_RACE, COND_COMPLETE, COND_QUESTSTATE = 1, 8, 9, 14, 15, 16, 28, 47
CS_QUEST_AVAILABLE, CS_PHASE, CS_VISIBILITY = 19, 26, 30
COND_ITEM = 2
PHASE_OVERWRITE, PHASE_LAST, PHASE_NEGATE = 0x1, 0x2, 0x4
TYPEID_UNIT, TYPEID_GAMEOBJECT = 3, 5


def n(v):
    try:
        return int(v)                           # exact: race masks are 64-bit
    except (TypeError, ValueError):
        try:
            return int(float(v))
        except (TypeError, ValueError):
            return 0


# --------------------------------------------------------------------------------------------- fetching
def fetch(cache, world):
    """Dump the tables on the server and unpack them into cache/<table>.tsv."""
    lines = ['set -e', 'P=$(grep MYSQL_PASSWORD %s | cut -d\\" -f2)' % CONF,
             'M="mysql -h127.0.0.1 -P63306 -uacore -p$P -B --quick"', 'D=$(mktemp -d)']
    for db, tables in ((world, TABLES), ("dbc", DBC_TABLES)):
        for t, cols in tables.items():
            lines.append('$M %s -e "SELECT %s FROM %s" > $D/%s.tsv 2>$D/%s.err || echo "%s" >> $D/missing.txt'
                         % (db, cols, t, t, t, t))
    lines += ['tar czf - -C $D .', 'rm -rf $D']
    cmd = ["wsl", "-e", "bash", "-lc", "export SSH_AUTH_SOCK=~/.ssh/agent.sock; ssh -o BatchMode=yes %s bash -s" % HOST]
    out = subprocess.run(cmd, input="\n".join(lines).encode(), capture_output=True, check=True,
                         env=dict(os.environ, MSYS_NO_PATHCONV="1")).stdout
    os.makedirs(cache, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(out), mode="r:gz") as tar:
        for m in tar.getmembers():
            if m.isfile() and re.fullmatch(r"\./?[a-z_]+\.(tsv|txt)", m.name):
                with open(os.path.join(cache, os.path.basename(m.name)), "wb") as f:
                    f.write(tar.extractfile(m).read())
    missing = os.path.join(cache, "missing.txt")
    if os.path.exists(missing):
        print("tables the server doesn't have:", open(missing).read().split(), file=sys.stderr)


def load(cache, table):
    path = os.path.join(cache, table + ".tsv")
    if not os.path.exists(path) or not os.path.getsize(path):
        return []
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def script_index(roots, cache):
    """Registered C++ script names and, per number, the source files mentioning it (cached by file sizes)."""
    files = []
    for root in roots:
        for d, _, names in os.walk(root):
            files += [os.path.join(d, x) for x in names if x.endswith((".cpp", ".h"))]
    files = [f for f in files if os.path.isfile(f)]
    stamp = sum(os.path.getsize(f) for f in files if os.path.isfile(f))
    path = os.path.join(cache, "scripts.json")
    if os.path.exists(path):
        data = json.load(open(path))
        if data.get("stamp") == stamp:
            return set(data["names"]), {int(k): v for k, v in data["numbers"].items()}
    names, numbers = set(), collections.defaultdict(set)
    reg = re.compile(r'\b(?:Register\w*(?:Script|AI)\w*)\(\s*(\w+)|\b\w*Script\(\s*"(\w+)"|ScriptLoaderEx<[^>]*>\("(\w+)"')
    for f in files:
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError:                             # the checkout changed under us (a pull or checkout)
            continue
        for m in reg.finditer(text):
            names.add(next(g for g in m.groups() if g))
        if "/Custom/" in f.replace("\\", "/") or "modules" in f.replace("\\", "/").lower():
            for num in set(re.findall(r"\b\d{3,7}\b", text)):
                numbers[int(num)].add(os.path.basename(f))
    json.dump({"stamp": stamp, "names": sorted(names), "numbers": {k: sorted(v) for k, v in numbers.items()}},
              open(path, "w"))
    return names, {k: sorted(v) for k, v in numbers.items()}


# --------------------------------------------------------------------------------------------- the data
class World:
    def __init__(self, cache, script_names, script_numbers):
        self.scripts, self.mentions = script_names, script_numbers
        L = lambda t: load(cache, t)
        self.quests = {n(r["ID"]): r for r in L("quest_template")}
        self.addon = {n(r["ID"]): r for r in L("quest_template_addon")}
        rel = lambda t: self._group(L(t), "quest", "id")
        self.c_start, self.c_end = rel("creature_queststarter"), rel("creature_questender")
        self.g_start, self.g_end = rel("gameobject_queststarter"), rel("gameobject_questender")
        self.cspawns, self.gspawns = self._group(L("creature"), "id", None), self._group(L("gameobject"), "id", None)
        self.ct = {n(r["entry"]): r for r in L("creature_template")}
        self.gt = {n(r["entry"]): r for r in L("gameobject_template")}
        self.items = {n(r["entry"]): r for r in L("item_template")}
        self.loot = {t: self._group(L(t + "_loot_template"), "Entry", None)
                     for t in ("creature", "gameobject", "item", "reference")}
        self.smart = L("smart_scripts")
        self.conds = collections.defaultdict(list)
        for r in L("conditions"):
            self.conds[(n(r["SourceTypeOrReferenceId"]), n(r["SourceGroup"]), n(r["SourceEntry"]))].append(r)
        self.spell_area = L("spell_area")
        self.spell_scripts = collections.defaultdict(list)
        for r in L("spell_script_names"):
            self.spell_scripts[n(r["spell_id"])].append(r["ScriptName"])
        self.linked = self._group(L("spell_linked_spell"), "spell_trigger", "spell_effect")
        self.triggers = self._group(L("areatrigger_involvedrelation"), "quest", "id")
        self.spellclick = self._group(L("npc_spellclick_spells"), "npc_entry", "spell_id")
        self.vendor = self._group(L("npc_vendor"), "item", "entry")
        self.script_rows = [("event", r) for r in L("event_scripts")] + [("spell script", r) for r in L("spell_scripts")]
        self.ctspells = self._group(L("creature_template_spell"), "CreatureID", "Spell")
        self.spells = {n(r["id"]): r for r in L("spell")}
        self.areas = {n(r["id"]): r for r in L("areatable")}
        self.phase_defs = self._group(sorted(L("phase_definitions"), key=lambda r: n(r["entry"])), "zoneId", None)
        self._index()

    @staticmethod
    def _group(rows, key, val):
        out = collections.defaultdict(list)
        for r in rows:
            out[n(r[key])].append(n(r[val]) if val else r)
        return out

    def effects(self, spell):
        r = self.spells.get(spell)
        for i in (1, 2, 3):
            if r and n(r["effect_%d" % i]):
                yield (n(r["effect_%d" % i]), n(r["effect_apply_aura_name_%d" % i]), n(r["effect_misc_value_a_%d" % i]),
                       n(r["effect_trigger_spell_%d" % i]), n(r["effect_item_type_%d" % i]))

    def _index(self):
        """Who gives, credits, summons and casts what, over the whole world DB."""
        self.sa_by = collections.defaultdict(list)              # (action, param1) -> smart rows
        for r in self.smart:
            self.sa_by[(n(r["action_type"]), n(r["action_param1"]))].append(r)
        self.ev_by = collections.defaultdict(list)               # (command, datalong) -> "event 123" / "spell script 123"
        for kind, r in self.script_rows:                         # same commands (a goober door's spell gives credit)
            self.ev_by[(n(r["command"]), n(r["datalong"]))].append("%s %d" % (kind, n(r["id"])))
        roots = set()                                            # spells something in the world can cast
        for it in self.items.values():
            roots |= {n(it["spellid_%d" % i]) for i in range(1, 6)}
        for (a, p), rows in self.sa_by.items():
            if a in SA_CASTS:
                roots.add(p)
        for l in (self.spellclick, self.ctspells):
            for v in l.values():
                roots |= set(v)
        roots |= {n(r["spell"]) for r in self.spell_area}
        for q in self.quests.values():
            roots |= {n(q["RewardSpell"]), n(q["RewardDisplaySpell"])}
        roots |= {n(a["SourceSpellID"]) for a in self.addon.values()}
        for g in self.gt.values():
            t = n(g["type"])
            if t == 22:
                roots.add(n(g["Data0"]))
            elif t == 10:
                roots.add(n(g["Data10"]))
        for (c, d), _ in self.ev_by.items():
            if c == EV_CAST:
                roots.add(d)
        roots.discard(0)
        self.castable, todo = set(), list(roots)
        while todo:
            s = todo.pop()
            if s in self.castable:
                continue
            self.castable.add(s)
            for eff, aura, misc, trig, item in self.effects(s):
                if trig:
                    todo.append(trig)
            todo += self.linked.get(s, []) + [abs(x) for x in self.linked.get(s, [])]
        self.by_effect = collections.defaultdict(set)            # (effect, misc or item) -> castable spells
        for s in self.castable:
            for eff, aura, misc, trig, item in self.effects(s):
                self.by_effect[(eff, misc)].add(s)
                if item:
                    self.by_effect[(eff, "item", item)].add(s)
                if eff == SE_SEND_EVENT:
                    self.by_effect[("event", misc)].add(s)
        self.any_effect = collections.defaultdict(set)           # (effect, misc) -> every spell, castable or not
        for s in self.spells:
            for eff, aura, misc, trig, item in self.effects(s):
                self.any_effect[(eff, misc)].add(s)
        self.item_sources = collections.defaultdict(set)         # item -> loot table owners
        for t, table in self.loot.items():
            for entry, rows in table.items():
                for r in rows:
                    if n(r["Item"]) and not n(r["Reference"]) and (float(r["Chance"] or 0) > 0 or n(r["QuestRequired"])):
                        self.item_sources[n(r["Item"])].add((t, entry))
                    elif n(r["Reference"]):
                        self.item_sources[("ref", n(r["Reference"]))].add((t, entry))


# --------------------------------------------------------------------------------------------- the player
class Player:
    def __init__(self, race, cls):
        self.race, self.cls, self.status, self.zone, self.active = race, cls, {}, 0, 0
        self.held = set()                       # auras the player always has (--aura: F-153's Cataclysm World)

    def st(self, q):
        return self.status.get(q, ST_NONE)


def race_bit(race, words):
    """Whether race (1-256) is in a 256-bit mask given as up to four 64-bit words (0 = all)."""
    words = [n(w) for w in words]
    if not any(words):
        return True
    w = (race - 1) // 64
    return w < len(words) and bool(words[w] >> ((race - 1) % 64) & 1)


def cond_ok(world, player, rows):
    """A conditions group list: ElseGroups are ORed, rows inside one are ANDed. Unknown kinds count as true."""
    groups = collections.defaultdict(list)
    for r in rows:
        groups[n(r["ElseGroup"])].append(r)
    if not groups:
        return True
    for rs in groups.values():
        ok = True
        for r in rs:
            t, v1, v2 = n(r["ConditionTypeOrReference"]), n(r["ConditionValue1"]), n(r["ConditionValue2"])
            s = player.st(v1)
            if t == COND_REWARDED:
                res = s == ST_REWARDED
            elif t == COND_TAKEN:
                res = s in (ST_INCOMPLETE, ST_COMPLETE)
            elif t == COND_COMPLETE:
                res = s == ST_COMPLETE
            elif t == COND_NONE:
                res = s == ST_NONE
            elif t == COND_QUESTSTATE:
                bit = {ST_NONE: 1, ST_COMPLETE: 2, ST_INCOMPLETE: 8, ST_REWARDED: 64}[s]
                res = bool(v2 & bit)
            elif t == COND_RACE:
                res = race_bit(player.race, [r.get("ConditionValue%d" % i, 0) for i in (1, 2, 3, 4)])
            elif t == COND_CLASS:
                res = bool(v1 & (1 << (player.cls - 1)))
            elif t == COND_AURA:
                res = v1 in auras(world, player)
            elif t == COND_ITEM:
                res = False                          # the walk holds no items
            else:
                continue                             # not modelled: counts as met either way
            if n(r["NegativeCondition"]):
                res = not res
            if not res:
                ok = False
                break
        if ok:
            return True
    return False


def area_spell_on(r, player):
    """spell_area row r applies to the player in this quest state (area ignored)."""
    if n(r["racemask"]) and not race_bit(player.race, [r["racemask"]]):
        return False
    for q, col in ((n(r["quest_start"]), "quest_start_status"), (n(r["quest_end"]), "quest_end_status")):
        if q and not (1 << player.st(q)) & n(r[col]):
            return False
    return True


def in_zone(world, area, zone):
    a = world.areas.get(area)
    return not area or area == zone or bool(a and n(a["zone_id"]) == zone)


def auras(world, player):
    out = {n(r["spell"]) for r in world.spell_area if in_zone(world, n(r["area"]), player.zone) and area_spell_on(r, player)}
    out |= player.held
    if player.active and player.st(player.active) in (ST_INCOMPLETE, ST_COMPLETE):
        out.add(n(world.addon.get(player.active, {}).get("SourceSpellID")))
    return out


def phase(world, player):
    """PhaseMgr::Recalculate for the zone (phase_definitions, GoblinStartZone.Enable assumed on) | phase auras."""
    zone_mask = 0
    for d in world.phase_defs.get(player.zone, []):
        if not cond_ok(world, player, world.conds.get((CS_PHASE, player.zone, n(d["entry"])), [])):
            continue
        f, m = n(d["flags"]), n(d["phaseMask"])
        if f & PHASE_OVERWRITE:
            zone_mask = m
        elif f & PHASE_NEGATE:
            zone_mask &= ~m
        elif not n(d["terrainswapmap"]):
            zone_mask |= m
        if f & PHASE_LAST:
            break
    aura_mask = 0
    for s in auras(world, player):
        for eff, aura, misc, trig, item in world.effects(s):
            if eff == SE_APPLY_AURA and aura == AURA_PHASE:
                aura_mask |= misc
    if world.phase_defs.get(player.zone):
        return (zone_mask or 1) | aura_mask
    return aura_mask or 1


def visible_spawns(world, player, kind, entry):
    spawns = (world.cspawns if kind == "c" else world.gspawns).get(entry, [])
    ph = phase(world, player)
    out = [s for s in spawns if n(s["phaseMask"]) & ph]
    typeid = TYPEID_UNIT if kind == "c" else TYPEID_GAMEOBJECT
    rows = world.conds.get((CS_VISIBILITY, typeid, entry)) or []
    if rows and not cond_ok(world, player, rows):
        return [], spawns
    return out, spawns


# --------------------------------------------------------------------------------------------- the checks
class Report:
    def __init__(self):
        self.block, self.warn, self.note = [], [], []


def spawn_desc(spawns):
    return ", ".join(sorted({"phase %d" % n(s["phaseMask"]) for s in spawns})) or "no spawns"


def mentions(world, num):
    return world.mentions.get(num, [])


def check_spell(world, spell, why, rep, seen):
    if not spell or spell in seen:
        return
    seen.add(spell)
    if spell not in world.spells:
        rep.block.append("spell %d (%s) is not in the built Spell.dbc" % (spell, why))
        return
    name = world.spells[spell]["spell_name_enus"]
    for sname in world.spell_scripts.get(spell, []) + world.spell_scripts.get(-spell, []):
        if sname not in world.scripts:
            rep.block.append("spell %d %s: script %s is not registered in the core" % (spell, name, sname))
    for eff, aura, misc, trig, item in world.effects(spell):
        if trig:
            check_spell(world, trig, "triggered by %d" % spell, rep, seen)
        if eff == SE_APPLY_AURA and aura == AURA_TRANSFORM and misc not in world.ct:
            rep.block.append("spell %d %s transforms into creature %d, which doesn't exist" % (spell, name, misc))
        if eff == SE_SUMMON and misc and misc not in world.ct:
            rep.block.append("spell %d %s summons creature %d, which doesn't exist" % (spell, name, misc))
        if eff in (SE_TRANS_DOOR, SE_SUMMON_GO_WILD) and misc and misc not in world.gt:
            rep.block.append("spell %d %s summons object %d, which doesn't exist" % (spell, name, misc))
        if eff in (SE_CREATE_ITEM, SE_CREATE_ITEM_2) and item and item not in world.items:
            rep.block.append("spell %d %s creates item %d, which doesn't exist" % (spell, name, item))
    for l in world.linked.get(spell, []):
        check_spell(world, abs(l), "linked to %d" % spell, rep, seen)


def check_npc(world, entry, why, rep, seen):
    if entry in seen:
        return
    seen.add(entry)
    t = world.ct.get(entry)
    if not t:
        rep.block.append("%s: creature %d doesn't exist" % (why, entry))
        return
    if t["ScriptName"] and t["ScriptName"] not in world.scripts:
        rep.block.append("%s: %s (%d) has ScriptName %s, not registered in the core" % (why, t["name"], entry, t["ScriptName"]))
    if t["AIName"] == "SmartAI" and not any(n(r["entryorguid"]) == entry and n(r["source_type"]) == 0 for r in world.smart_by_owner.get(entry, [])):
        guids = {n(s["guid"]) for s in world.cspawns.get(entry, [])}
        if not any(-g in world.smart_by_owner for g in guids):
            rep.warn.append("%s: %s (%d) is SmartAI but has no smart_scripts rows" % (why, t["name"], entry))
    for s in world.spellclick.get(entry, []):
        check_spell(world, s, "spell click on %s" % t["name"], rep, world.seen_spells)


def summoned(world, entry):
    """How creature entry gets summoned, or '' if nothing does."""
    how = ["spell %d" % x for x in sorted(world.by_effect.get((SE_SUMMON, entry), ()))]
    how += ["SmartAI of %d" % n(r["entryorguid"]) for r in world.sa_by.get((SA_SUMMON, entry), [])[:2]]
    how += world.ev_by.get((EV_SUMMON, entry), [])[:2]
    return ", ".join(how[:3])


def credit_for_npc(world, player, q, entry, rep, label):
    """Where kill/talk credit for creature entry can come from while quest q is in progress."""
    vis, allsp = visible_spawns(world, player, "c", entry)
    src = []
    if vis:
        src.append("spawned")
    for e, t in world.ct.items():
        if entry in (n(t["KillCredit1"]), n(t["KillCredit2"])) and visible_spawns(world, player, "c", e)[0]:
            src.append("kill credit from %s (%d)" % (t["name"], e))
            break
    for r in world.sa_by.get((SA_KILLED, entry), []):
        owner = n(r["entryorguid"])
        src.append("SmartAI of %s %d" % ({0: "npc", 1: "object", 9: "action list"}.get(n(r["source_type"]), "?"), owner))
        break
    for eff in (SE_KILL_CREDIT, SE_KILL_CREDIT2):
        for s in world.by_effect.get((eff, entry), ()):
            src.append("spell %d" % s)
            check_spell(world, s, label, rep, world.seen_spells)
    if world.sa_by.get((SA_SUMMON, entry)) or world.by_effect.get((SE_SUMMON, entry)) or world.ev_by.get((EV_SUMMON, entry)):
        src.append("summoned")
    for eid in world.ev_by.get((EV_KILL_CREDIT, entry), []):
        src.append(eid)
    uncast = sorted(set().union(*(world.any_effect.get((e, entry), set()) for e in (SE_KILL_CREDIT, SE_KILL_CREDIT2)))
                    - world.castable)
    cpp = mentions(world, entry) or mentions(world, q) or [f for s in uncast for f in mentions(world, s)]
    if not src and cpp:
        rep.warn.append("%s: credit for %d only from C++ (%s)%s; unverified" % (
            label, entry, ", ".join(sorted(set(cpp))[:3]), ", spell %s" % "/".join(map(str, uncast)) if uncast else ""))
        return
    if not src and uncast:
        rep.block.append("%s: credit spell %s for %d exists, but nothing casts it" % (label, "/".join(map(str, uncast)), entry))
        return
    if not src:
        what = world.ct.get(entry, {}).get("name", "?")
        rep.block.append("%s: no way to get credit for %s (%d): %s in the player's phase %d" % (
            label, what, entry, spawn_desc(allsp) if allsp else "no spawns", phase(world, player)))
    elif "spawned" in src:
        check_npc(world, entry, label, rep, world.seen_npcs)


def credit_for_go(world, player, q, entry, rep, label):
    vis, allsp = visible_spawns(world, player, "g", entry)
    g = world.gt.get(entry)
    if not g:
        rep.block.append("%s: object %d doesn't exist" % (label, entry))
        return
    if g["ScriptName"] and g["ScriptName"] not in world.scripts:
        rep.block.append("%s: object %s (%d) has ScriptName %s, not registered" % (label, g["name"], entry, g["ScriptName"]))
    if vis or world.sa_by.get((SA_SUMMON_GO, entry)) or world.by_effect.get((SE_SUMMON_GO_WILD, entry)) \
            or world.by_effect.get((SE_TRANS_DOOR, entry)):
        if n(g["type"]) == 10 and n(g["Data10"]):
            check_spell(world, n(g["Data10"]), label, rep, world.seen_spells)
        return
    rep.block.append("%s: object %s (%d) isn't there: %s in the player's phase %d" % (
        label, g["name"], entry, spawn_desc(allsp), phase(world, player)))


def item_sources(world, player, item, seen=None):
    """Ways to get item (strings); loot counts only when its owner can be met."""
    seen = seen or set()
    out = []
    owners = set(world.item_sources.get(item, ()))
    todo = [o for o in owners]
    while todo:                                    # loot through reference tables
        t, e = todo.pop()
        if t == "reference":
            if ("ref", e) in seen:
                continue
            seen.add(("ref", e))
            todo += list(world.item_sources.get(("ref", e), ()))
            continue
        if t == "creature":
            for c, ct in world.ct_by_loot.get(e, []):
                if visible_spawns(world, player, "c", c)[0] or world.sa_by.get((SA_SUMMON, c)) or world.by_effect.get((SE_SUMMON, c)):
                    out.append("drops from %s (%d)" % (ct["name"], c))
                    break
            else:
                if world.ct_by_loot.get(e):
                    out.append("?loot of unspawned %s" % world.ct_by_loot[e][0][1]["name"])
        elif t == "gameobject":
            for g in world.go_by_loot.get(e, []):
                if visible_spawns(world, player, "g", g)[0] or world.sa_by.get((SA_SUMMON_GO, g)) \
                        or world.by_effect.get((SE_SUMMON_GO_WILD, g)):
                    out.append("in object %s (%d)" % (world.gt[g]["name"], g))
                    break
        elif t == "item":
            out.append("inside item %d" % e)
    for eff in (SE_CREATE_ITEM, SE_CREATE_ITEM_2, SE_CREATE_RANDOM):
        for s in world.by_effect.get((eff, "item", item), ()):
            out.append("spell %d" % s)
    if world.sa_by.get((SA_ADD_ITEM, item)):
        out.append("SmartAI")
    if world.ev_by.get((EV_CREATE_ITEM, item)):
        out.append("event script")
    if world.vendor.get(item):
        out.append("vendor")
    for qid, qq in world.quests.items():
        if item in (n(qq["StartItem"]), n(qq["RewardItem1"]), n(qq["RewardItem2"]), n(qq["RewardItem3"]), n(qq["RewardItem4"])) \
                or item in [n(qq["RewardChoiceItemID%d" % i]) for i in range(1, 7)]:
            out.append("quest %d" % qid)
            break
    return out


def check_quest(world, player, qid):
    q, a, rep = world.quests[qid], world.addon.get(qid, {}), Report()
    player.active = qid
    world.seen_spells, world.seen_npcs = set(), set()
    title = q["LogTitle"]
    # -- giver, in the state before the quest is taken
    givers = []
    for c in world.c_start.get(qid, []):
        vis, allsp = visible_spawns(world, player, "c", c)
        if vis:
            givers.append("npc %d" % c)
            check_npc(world, c, "giver", rep, world.seen_npcs)
        elif summoned(world, c):
            givers.append("summoned npc %d" % c)
            rep.warn.append("giver %s (%d) has no spawn; only %s" % (world.ct.get(c, {}).get("name", "?"), c, summoned(world, c)))
            check_npc(world, c, "giver", rep, world.seen_npcs)
        else:
            rep.note.append("giver %s (%d): %s, player phase %d" % (world.ct.get(c, {}).get("name", "?"), c,
                                                                      spawn_desc(allsp), phase(world, player)))
    for g in world.g_start.get(qid, []):
        if visible_spawns(world, player, "g", g)[0]:
            givers.append("object %d" % g)
    for it in world.items.values():
        if n(it["startquest"]) == qid:
            if item_sources(world, player, n(it["entry"])):
                givers.append("item %d" % n(it["entry"]))
    if world.sa_by.get((SA_OFFER_QUEST, qid)):
        givers.append("SmartAI")
    if world.by_effect.get((SE_QUEST_START, qid)):
        givers.append("spell")
    for p, pq in world.quests.items():
        if n(pq["RewardNextQuest"]) == qid and world.c_end.get(p):
            givers.append("follow-up of %d" % p)
    if not givers:
        if mentions(world, qid):
            rep.warn.append("giver: only C++ mentions the quest (%s); unverified" % ", ".join(mentions(world, qid)[:3]))
        else:
            rep.block.append("no giver the player can see (%s)" % ("; ".join(rep.note) or "no quest starter at all"))
    rep.note = []
    # -- objectives, while it's in progress
    player.status[qid] = ST_INCOMPLETE
    check_spell(world, n(a.get("SourceSpellID")), "cast on accept", rep, world.seen_spells)
    for i in range(1, 5):
        e, cnt = n(q["RequiredNpcOrGo%d" % i]), n(q["RequiredNpcOrGoCount%d" % i])
        if not e or not cnt:
            continue
        label = "objective %d (%s)" % (i, q["ObjectiveText%d" % i] or "x%d" % cnt)
        (credit_for_npc if e > 0 else credit_for_go)(world, player, qid, abs(e), rep, label)
    for i in list(range(1, 7)) + ["drop%d" % j for j in range(1, 5)]:
        item = n(q["RequiredItemId%d" % i]) if isinstance(i, int) else n(q["ItemDrop%s" % i[4:]])
        if not item:
            continue
        label = "item %s" % (world.items.get(item, {}).get("name", item))
        if item not in world.items:
            rep.block.append("%s: item %d doesn't exist" % (label, item))
            continue
        if isinstance(i, str) or item == n(q["StartItem"]):
            src = ["given on accept"] if item in (n(q["StartItem"]),) else item_sources(world, player, item)
        else:
            src = item_sources(world, player, item)
        real = [s for s in src if not s.startswith("?")]
        if not real:
            if mentions(world, item):
                rep.warn.append("%s (%d): only C++ mentions it (%s)" % (label, item, ", ".join(mentions(world, item)[:3])))
            elif isinstance(i, str):                # ItemDrop = RequiredSourceItemId: AC doesn't hand these out
                objectives = any(n(q["RequiredNpcOrGo%d" % k]) for k in range(1, 5)) or any(
                    n(q["RequiredItemId%d" % k]) for k in range(1, 7)) or n(a.get("SpecialFlags")) & QSF_EVENT
                (rep.block if objectives else rep.warn).append(
                    "source item %s (%d): nothing gives it (ItemDrop isn't handed out on accept; StartItem is)" % (
                        world.items[item]["name"], item))
            else:
                rep.block.append("%s (%d): nothing gives it%s" % (label, item, " (" + "; ".join(src)[1:] + ")" if src else ""))
        it = world.items[item]
        for k in range(1, 6):
            check_spell(world, n(it["spellid_%d" % k]), "used by %s" % it["name"], rep, world.seen_spells)
    if n(a.get("SpecialFlags")) & QSF_EVENT:
        src = []
        if world.triggers.get(qid):
            src.append("area trigger")
        if world.sa_by.get((SA_EXPLORED, qid)) or world.sa_by.get((SA_GROUPEVENT, qid)):
            src.append("SmartAI")
        if world.by_effect.get((SE_QUEST_COMPLETE, qid)):
            src.append("spell")
        if world.ev_by.get((EV_QUEST_EXPLORED, qid)):
            src.append("event script")
        if not src:
            if mentions(world, qid):
                rep.warn.append("event objective: only C++ mentions the quest (%s); unverified" % ", ".join(mentions(world, qid)[:3]))
            else:
                rep.block.append("event/exploration objective: nothing completes it")
    for r in world.spell_area:                              # area auras while in progress (e.g. disguises)
        if qid in (n(r["quest_start"]), n(r["quest_end"])) and area_spell_on(r, player):
            area = world.areas.get(n(r["area"]))
            if n(r["area"]) and not area:
                rep.block.append("spell_area %d: area %d isn't in the built AreaTable" % (n(r["spell"]), n(r["area"])))
            check_spell(world, n(r["spell"]), "area aura in %s" % (area["name_enus"] if area else r["area"]), rep, world.seen_spells)
    # -- ender, once complete
    player.status[qid] = ST_COMPLETE
    enders = [c for c in world.c_end.get(qid, []) if visible_spawns(world, player, "c", c)[0]]
    for c in world.c_end.get(qid, []):
        if c not in enders and summoned(world, c):
            enders.append(c)
            rep.warn.append("ender %s (%d) has no spawn; only %s" % (world.ct.get(c, {}).get("name", "?"), c, summoned(world, c)))
    enders += [g for g in world.g_end.get(qid, []) if visible_spawns(world, player, "g", g)[0]]
    if not enders and not n(q["Flags"]) & (QF_AUTOCOMPLETE | QF_TRACKING):
        hidden = [(c, visible_spawns(world, player, "c", c)[1]) for c in world.c_end.get(qid, [])]
        rep.block.append("no ender the player can see (%s)" % ("; ".join(
            "%s (%d): %s, player phase %d" % (world.ct.get(c, {}).get("name", "?"), c, spawn_desc(sp), phase(world, player))
            for c, sp in hidden) or "no quest ender at all"))
    for c in world.c_end.get(qid, []):
        check_npc(world, c, "ender", rep, world.seen_npcs)
    player.status[qid] = ST_REWARDED
    check_spell(world, n(q["RewardSpell"]), "reward", rep, world.seen_spells)
    return title, rep


def prereqs(world, qid):
    prev = [n(world.addon.get(qid, {}).get("PrevQuestID"))] + world.next_of.get(qid, [])
    return [p for p in prev if p and abs(p) in world.quests]


def prev_ok(world, player, qid):
    """Player::SatisfyQuestPreviousQuest: prevQuests = PrevQuestID + every quest whose NextQuestID is qid; any one
    rewarded (or, if negative, active) is enough, unless its exclusive group is < 0 (then the whole group)."""
    prev = prereqs(world, qid)
    if not prev:
        return True
    for p in prev:
        if not has_starter(world, abs(p)):
            continue                             # nothing gives it (Cata beta leftovers): never done, as in the core
        if abs(p) not in player.walked:
            return True                          # earlier zones count as done, so a zone can be walked alone
        grp = n(world.addon.get(abs(p), {}).get("ExclusiveGroup"))
        if p > 0 and player.st(p) == ST_REWARDED:
            if grp >= 0 or all(player.st(x) == ST_REWARDED for x in world.groups.get(grp, [])):
                return True
        if p < 0 and player.st(-p) != ST_NONE:
            if grp >= 0 or all(player.st(x) == ST_NONE for x in world.groups.get(grp, []) if x != -p):
                return True
    return False


def available(world, player, qid):
    q, a = world.quests[qid], world.addon.get(qid, {})
    if player.st(qid) != ST_NONE:
        return False
    if not race_bit(player.race, [q.get("AllowableRaces%s" % s, 0) for s in ("", "_2", "_3", "_4")]):
        return False
    if n(a.get("AllowableClasses")) and not n(a["AllowableClasses"]) & (1 << (player.cls - 1)):
        return False
    if not prev_ok(world, player, qid):
        return False
    grp = n(a.get("ExclusiveGroup"))
    if grp > 0 and any(n(pa.get("ExclusiveGroup")) == grp and player.st(p) != ST_NONE for p, pa in world.addon.items() if p != qid):
        return False
    rows = world.conds.get((CS_QUEST_AVAILABLE, 0, qid))
    return not rows or cond_ok(world, player, rows)


def has_starter(world, qid, _seen=None):
    """Anything at all can give the quest (tracking events and unused copies have nothing)."""
    _seen = _seen or set()
    _seen.add(qid)
    return bool(world.c_start.get(qid) or world.g_start.get(qid) or world.sa_by.get((SA_OFFER_QUEST, qid))
                or world.by_effect.get((SE_QUEST_START, qid)) or qid in world.item_starts or mentions(world, qid)
                or any(p not in _seen and has_starter(world, p, _seen) for p in world.reward_next_of.get(qid, [])))


def quest_zone(world, player, q, zones):
    z = n(world.quests[q]["QuestSortID"])
    return z if z in player.zones else player.zone or zones[0]   # a pulled-in link: where the chain is


def giver_seen(world, player, q, zones):
    if not world.c_start.get(q) and not world.g_start.get(q):
        return True
    keep, player.zone = player.zone, quest_zone(world, player, q, zones)
    seen = any(visible_spawns(world, player, "c", c)[0] for c in world.c_start.get(q, [])) or \
        any(visible_spawns(world, player, "g", g)[0] for g in world.g_start.get(q, []))
    player.zone = keep
    return seen


def walk(world, zones, race, cls, held=()):
    """zones: one chain may cross zones (Gilneas City and Gilneas); the player stands in each quest's own zone."""
    player = Player(race, cls)
    player.held = set(held)
    player.zones = set(zones)
    zone_q = {q for q, r in world.quests.items() if n(r["QuestSortID"]) in player.zones and has_starter(world, q)}
    while True:                                 # a link sorted elsewhere (Alas, Gilneas! is QuestSortID 0) stays in
        more = {abs(p) for q in zone_q for p in prereqs(world, q) if abs(p) not in zone_q
                and has_starter(world, abs(p)) and any(abs(x) in zone_q for x in prereqs(world, abs(p)))}
        if not more:
            break
        zone_q |= more
    zone_q = sorted(zone_q)
    player.walked = set(zone_q)
    done, results, offered = [], [], []         # offered: in the order they first became available
    while True:
        offered += [q for q in zone_q if q not in offered and available(world, player, q)]
        nxt = [q for q in offered if available(world, player, q)]
        if not nxt:
            break
        # a quest the phase gates instead of a prerequisite (14375 after Last Stand) waits until its giver shows
        q = next((q for q in nxt if giver_seen(world, player, q, zones)), nxt[0])
        player.zone = quest_zone(world, player, q, zones)
        results.append((q,) + check_quest(world, player, q))
        done.append(q)
    never = [q for q in zone_q if q not in done]
    return results, never, player


def prepare(world):
    world.seen_spells, world.seen_npcs = set(), set()
    world.smart_by_owner = collections.defaultdict(list)
    for r in world.smart:
        if n(r["source_type"]) == 0:
            world.smart_by_owner[n(r["entryorguid"])].append(r)
    world.next_of, world.groups = collections.defaultdict(list), collections.defaultdict(list)
    for q, a in world.addon.items():
        if n(a.get("NextQuestID")) and q in world.quests:
            world.next_of[n(a["NextQuestID"])].append(q)
        if n(a.get("ExclusiveGroup")):
            world.groups[n(a["ExclusiveGroup"])].append(q)
    world.reward_next_of = collections.defaultdict(list)
    for p, pq in world.quests.items():
        if n(pq["RewardNextQuest"]):
            world.reward_next_of[n(pq["RewardNextQuest"])].append(p)
    world.item_starts = {n(it["startquest"]) for it in world.items.values() if n(it["startquest"])}
    world.ct_by_loot = collections.defaultdict(list)
    for e, t in world.ct.items():
        if n(t["lootid"]):
            world.ct_by_loot[n(t["lootid"])].append((e, t))
    world.go_by_loot = collections.defaultdict(list)
    for e, g in world.gt.items():
        if n(g["type"]) == 3 and n(g["Data1"]):
            world.go_by_loot[n(g["Data1"])].append(e)


def report(world, results, never, zones, race, cls):
    out = ["# Quest check: zone %s, race %d, class %d" % (", ".join("%d (%s)" % (z, world.areas.get(z, {}).get(
        "name_enus", "?")) for z in zones), race, cls), ""]
    blockers = sum(1 for *_, r in results if r.block)
    out.append("%d quests walked, %d with blockers, %d never offered." % (len(results), blockers, len(never)))
    out.append("")
    for q, title, r in results:
        mark = "BLOCKED" if r.block else ("check" if r.warn else "ok")
        out.append("## %d %s: %s" % (q, title, mark))
        out += ["- **blocker:** " + b for b in r.block] + ["- warning: " + w for w in r.warn]
        out.append("")
    dead = sorted(q for q, r in world.quests.items() if n(r["QuestSortID"]) in zones and not has_starter(world, q))
    if dead:
        out.append("## Nothing gives these (tracking events, unused copies)")
        out += ["- %d %s" % (q, world.quests[q]["LogTitle"]) for q in dead]
        out.append("")
    if never:
        out.append("## Never offered on this walk")
        for q in never:
            a = world.addon.get(q, {})
            out.append("- %d %s (prev %s, races %s)" % (q, world.quests[q]["LogTitle"], a.get("PrevQuestID", "-"),
                                                        world.quests[q]["AllowableRaces"]))
    return "\n".join(out) + "\n"


def selftest():
    assert race_bit(9, [256]) and not race_bit(8, [256]) and race_bit(200, [0])
    assert race_bit(70, [0, 1 << 5]) and not race_bit(70, [1 << 5])
    assert race_bit(9, ["9223372036841666559"]) and n("9223372036841666559") == 0x7FFFFFFFFF37F7FF
    p = Player(9, 1)
    p.status[100] = ST_INCOMPLETE
    row = {"racemask": "0", "quest_start": "100", "quest_start_status": str((1 << 3) | (1 << 1)),
           "quest_end": "100", "quest_end_status": str((1 << 3) | (1 << 1))}
    assert area_spell_on(row, p)
    p.status[100] = ST_REWARDED
    assert not area_spell_on(row, p)

    class W:
        spell_area = []
    c = [{"ElseGroup": "0", "ConditionTypeOrReference": "8", "ConditionValue1": "100", "ConditionValue2": "0",
          "NegativeCondition": "0"}, {"ElseGroup": "1", "ConditionTypeOrReference": "9", "ConditionValue1": "5",
                                      "ConditionValue2": "0", "NegativeCondition": "1"}]
    assert cond_ok(W, p, c)                     # group 0 true (100 rewarded)
    p.status[100] = ST_NONE
    assert cond_ok(W, p, c)                     # group 1: quest 5 not taken
    p.status[5] = ST_INCOMPLETE
    assert not cond_ok(W, p, c)
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zone", type=lambda v: [int(z) for z in v.split(",")],
                    help="QuestSortID; several, comma-separated, walk one chain across zones (4755,4714)")
    ap.add_argument("--race", type=int)
    ap.add_argument("--class", dest="cls", type=int, default=1)
    ap.add_argument("--world", default="256_world", help="world database (256_world, war_world)")
    ap.add_argument("--cache", default=r"D:\wow-scratch\questcheck")
    ap.add_argument("--core", default=r"D:\GitHub\azerothcore-wotlk-256-bit")
    ap.add_argument("--module", action="append", default=[r"D:\GitHub\mod-playerbots-256-bit"])
    ap.add_argument("--aura", type=lambda v: [int(x) for x in v.split(",")], default=[],
                    help="auras the player always has, comma-separated (153001: F-153's Cataclysm World)")
    ap.add_argument("--refresh", action="store_true", help="fetch the tables again")
    ap.add_argument("--out", help="write the report here (default: cache/<zone>-<race>-<class>.md)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.zone or not a.race:
        ap.error("--zone and --race are needed")
    cache = os.path.join(a.cache, a.world)
    if a.refresh or not os.path.exists(os.path.join(cache, "quest_template.tsv")):
        print("fetching %s ..." % a.world, file=sys.stderr)
        fetch(cache, a.world)
    roots = [os.path.join(a.core, "src", "server", "scripts"), os.path.join(a.core, "modules")] + a.module
    names, numbers = script_index([r for r in roots if os.path.isdir(r)], cache)
    world = World(cache, names, numbers)
    prepare(world)
    results, never, _ = walk(world, a.zone, a.race, a.cls, a.aura)
    text = report(world, results, never, a.zone, a.race, a.cls)
    out = a.out or os.path.join(cache, "%s-%d-%d.md" % ("+".join(map(str, a.zone)), a.race, a.cls))
    open(out, "w", encoding="utf-8").write(text)
    print(text)
    print("written to", out, file=sys.stderr)


if __name__ == "__main__":
    main()
