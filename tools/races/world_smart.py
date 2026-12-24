"""SmartAI for world_extras.py: the source's smart_scripts of the creatures and objects a map ports (by entry and by
spawn), the timed action lists they call, and the ported creatures' texts (creature_text, English from retail's
BroadcastText). Retail TrinityCores number SmartAI like AzerothCore except the ids below (SmartScriptMgr.h of each
core compared by name); a row is left out when its event, action or target has no AzerothCore counterpart, or when
it names something 3.3.5a or the port lacks: a retail spell, emote, sound, faction, model, quest, item, creature,
object or menu. Waypoint movement (WP_START), phases, teleports, conversations and scenes are left out.
SMART_ACTION_CREDIT_QUEST_OBJECTIVE_TALK_TO (TrinityCore master) becomes a kill credit for the scripted creature.
"""
import collections, re

from retail_world_port import n, table  # noqa: E402
from cata_gilneas_port import insert  # noqa: E402
from mop_wandering_isle_port import dbc_ids  # noqa: E402

# source id -> AzerothCore id; None: no counterpart
_TC_EVENTS = {39: None, 40: 108, 55: None, 56: None, 57: None, 58: 109, 70: None,
              **{e: None for e in range(83, 100)}}
_LEGION_EVENTS = {39: None, 40: 108, 55: None, 56: None, 57: None, 58: 109, 66: None,
                  **{e: None for e in range(83, 100)}}
_TC_ACTIONS = {16: None, 44: None, 46: 224, 53: None, 54: None, 55: None, 60: None, 65: None, 70: None, 114: None,
               127: None, **{a: None for a in range(137, 161)}, 141: 207, 151: 223, 157: 203, 159: 210}
_LEGION_ACTIONS = {16: None, 27: None, 53: None, 54: None, 55: None, 63: None, 65: None, 85: 134,
                   **{a: None for a in range(137, 300)}}
DIALECTS = {
    # TrinityCore master (TDB 1210, Forever): 152 COMPLETE_QUEST, 153 CREDIT_QUEST_OBJECTIVE_TALK_TO
    "master": (_TC_EVENTS, {**_TC_ACTIONS, 153: "talk_to"}, {30: None, 31: None}),
    "tc": (_TC_EVENTS, _TC_ACTIONS, {30: None, 31: None}),           # Dekk-Core 9.x / 10.x, BfaCore 8.x
    "legion": (_LEGION_EVENTS, _LEGION_ACTIONS, {t: None for t in range(30, 300)}),
}
SOURCE_DIALECT = {"TrinityCore": "master", "TrinityCore-Forever": "master", "Dekk-Core": "tc",
                  "Shadowlands Dekk-Core": "tc", "BfaCore-Reforged": "tc", "LegionCore-Reforged": "legion"}
AC_EVENTS = set(range(0, 84)) | {108, 109}
AC_ACTIONS = set(range(0, 137)) | {142, 203, 207, 210, 223, 224}
AC_TARGETS = set(range(0, 30))
DROP_ACTIONS = {62, 71, 113, 115, 135}          # teleport, equip, start closest waypoint, random move, ...
SPELL_ACTIONS = {11, 75, 85, 86, 134}
SPELL_EVENTS = {8, 23, 24, 31}
QUEST_EVENTS = {19, 20}
QUEST_ACTIONS = {6, 7, 15, 26}
CREATURE_ACTIONS = {12, 33, 36}
EMOTE_ACTIONS = {5, 17}
LIST_ACTIONS = {80, 87, 88}
ENTRY_TARGETS = {9, 11, 19}                      # creature entry in target_param1
GO_ENTRY_TARGETS = {13, 15, 20}
KILL_CREDIT = 33


CYRILLIC = re.compile("[\u0400-\u04ff]")
MOJIBAKE = re.compile("[\u00d0\u00d1][\u0080-\u00bf\u0152-\u2122]|\u00c3[\u0090\u2018]")   # once / twice


def english(text):
    """text, or None when it's Russian (LegionCore's), also as UTF-8 read as cp1252 once or twice ("Ð¢Ð²...")."""
    if not text or CYRILLIC.search(text):
        return None if text else text
    if len(MOJIBAKE.findall(text)) >= 2:             # some bytes of it lost: no clean decode
        return None
    return text


class Smart:
    """Mixed into world_extras.Extras."""

    def sai_maps(self):
        return DIALECTS[SOURCE_DIALECT.get(self.m["source"], "tc")]

    def smart_extras(self, S):
        """Creatures the spawned creatures' SmartAI summons and items it gives or takes (ported with them)."""
        events, actions, _ = self.sai_maps()
        summons, items = set(), set()
        for r in self.x["smart_scripts"]:
            if n(r["source_type"]) == 0 and n(r["entryorguid"]) in S:
                a = actions.get(n(r["action_type"]), n(r["action_type"]))
                if a == 12 and n(r["action_param1"]):
                    summons.add(n(r["action_param1"]))
                elif a in (56, 57) and n(r["action_param1"]):
                    items.add(n(r["action_param1"]))
        return summons, items

    def smart_credits(self, S, G):
        """creature -> the spawned creatures / objects whose SmartAI gives its kill credit (quest selection)."""
        events, actions, _ = self.sai_maps()
        out = collections.defaultdict(set)
        spawned = {r["guid"]: n(r["id"]) for r in self.spawns}
        for r in self.x["smart_scripts"]:
            st, e = n(r["source_type"]), n(r["entryorguid"])
            src = spawned.get(str(-e)) if st == 0 and e < 0 else e
            if not ((st == 0 and src in S) or (st == 1 and e in G) or st == 9):
                continue
            ev, a = events.get(n(r["event_type"]), n(r["event_type"])), actions.get(n(r["action_type"]), n(r["action_type"]))
            if ev not in AC_EVENTS:
                continue
            if ev in SPELL_EVENTS and n(r["event_param1"]) and n(r["event_param1"]) not in self.stock_spells:
                continue
            if a == KILL_CREDIT and n(r["action_param1"]):
                out[n(r["action_param1"])].add(src if st != 9 else e // 100)
            elif a == "talk_to" and st == 0:
                out[src].add(src)
        return out

    def prepare_smart(self):
        """The rows to port (AzerothCore's columns, ids as written), decided once the ids are known."""
        if "smart_ai" in self.__dict__:
            return
        events, actions, targets = self.sai_maps()
        self.stock_sounds_all, self.stock_languages = dbc_ids("SoundEntries"), dbc_ids("Languages")
        self.guid_entry = {self.cguid[r["guid"]]: n(r["id"]) for r in self.spawns}
        self.gguid_entry = {self.gguid[r["guid"]]: n(r["id"]) for r in self.gspawns}
        dx, dy = (self.m["move"][1], self.m["move"][2]) if self.m.get("move") else (0.0, 0.0)
        ported = set(self.entries)
        gported = set(self.goentries)
        our_c = lambda e: self.our("creature_template", e)
        our_g = lambda e: self.our("gameobject_template", e)
        c_ok = lambda e: not e or our_c(e) in ported or e in self.stock_creatures
        g_ok = lambda e: not e or our_g(e) in gported or e in self.stock_gos
        by_key = collections.defaultdict(list)
        for r in self.x["smart_scripts"]:
            by_key[(n(r["source_type"]), n(r["entryorguid"]))].append(r)
        spawned = {r["guid"]: r for r in self.spawns}
        gspawned = {r["guid"]: r for r in self.gspawns}
        todo = []
        for (st, e) in by_key:
            if st == 0 and e > 0 and our_c(e) in ported:
                todo.append((st, e, our_c(e)))
            elif st == 0 and e < 0 and str(-e) in spawned and our_c(n(spawned[str(-e)]["id"])) in ported:
                todo.append((st, e, -self.cguid[str(-e)]))
            elif st == 1 and e > 0 and our_g(e) in gported:
                todo.append((st, e, our_g(e)))
            elif st == 1 and e < 0 and str(-e) in gspawned and our_g(n(gspawned[str(-e)]["id"])) in gported:
                todo.append((st, e, -self.gguid[str(-e)]))
        out, seen_lists, seen_rows = [], set(), set()
        self.smart_ai, self.smart_go_ai = set(), set()
        while todo:
            st, e, here = todo.pop()
            for r in sorted(by_key[(st, e)], key=lambda r: n(r["id"])):
                row, why = self.smart_row(r, here, events, actions, targets, c_ok, g_ok, our_c, our_g, dx, dy)
                if why:
                    self.dropped["SmartAI rows (%s)" % why].append("%d/%d/%s" % (e, st, r["id"]))
                    continue
                if (row[0], row[1], row[2]) in seen_rows:   # one per difficulty in the source (Difficulties)
                    continue
                seen_rows.add((row[0], row[1], row[2]))
                out.append(row)
                if row[14] in LIST_ACTIONS:             # the action lists it calls
                    p = row[15:21]
                    lists = range(p[0], min(p[1], p[0] + 20) + 1) if row[14] == 88 else [v for v in p if v]
                    for k in lists:
                        if k not in seen_lists and by_key.get((9, k)):
                            seen_lists.add(k)
                            todo.append((9, k, k))
        self.smart_texts = self.texts()
        spoken = {(r[0], r[1]) for r in self.smart_texts}
        entry_of = lambda r: r[0] if r[0] > 0 else self.guid_entry.get(-r[0]) if r[1] == 0 else None
        while True:                                     # rows whose texts or action lists didn't come over
            lists = {r[0] for r in out if r[1] == 9}
            keep = []
            for r in out:
                a, p, tt, tp = r[14], r[15:21], r[21], r[22:26]
                why = None
                if a in (1, 84):
                    who = tp[0] if tt in ENTRY_TARGETS else tp[1] if tt == 10 else entry_of(r)
                    if (who, p[0]) not in spoken:
                        why = "talk without an English text"
                elif a == 80 and p[0] not in lists:
                    why = "action lists not ported"
                elif a in (87, 88):
                    want = range(p[0], min(p[1], p[0] + 20) + 1) if a == 88 else [v for v in p if v]
                    if not any(k in lists for k in want):
                        why = "action lists not ported"
                if why:
                    self.dropped["SmartAI rows (%s)" % why].append("%d/%d/%d" % (r[0], r[1], r[2]))
                else:
                    keep.append(r)
            if len(keep) == len(out):
                break
            out = keep
        # links to rows left out: AzerothCore refuses a link to a missing row
        have = {(r[0], r[1], r[2]) for r in out}
        for r in out:
            if r[3] and (r[0], r[1], r[3]) not in have:
                r[3] = 0
        out += self.click_rows(out, our_c)
        self.smart_rows = sorted(out, key=lambda r: (r[1], r[0], r[2]))
        for r in self.smart_rows:
            if r[1] == 0:
                self.smart_ai.add(r[0] if r[0] > 0 else self.guid_entry[-r[0]])
            elif r[1] == 1:
                self.smart_go_ai.add(r[0] if r[0] > 0 else self.gguid_entry[-r[0]])

    def click_rows(self, out, our_c):
        """Stand-ins for credits C++ gave (world_extras' clicks): gossip hello on the NPC, for a player on the quest
        (condition 22), gives the objective's kill credit and closes the gossip; for a kill objective the NPC then
        despawns for 30 s, unless others need it (quests, menus, vendors, trainers). Rows from id 900 (above the source's), on the entry
        and on each spawn with its own guid script (AzerothCore runs a spawn's guid script instead of its entry's)."""
        self.click_sources = []
        guid_keys, top = collections.defaultdict(set), collections.Counter()
        for r in out:
            if r[1] == 0:
                top[r[0]] = max(top[r[0]], r[2])
                if r[0] < 0:
                    guid_keys[self.guid_entry[-r[0]]].add(r[0])
        rows = []
        for c, wants in sorted(getattr(self, "clicks", {}).items()):
            here = our_c(c)
            keeps = c in self.questgivers or c in self.creature_menu or self.vendor_role.get(c) or c in self.trainer_of
            for key in sorted({here} | guid_keys[here]):
                k = max(900, top[key] + 1)
                for oid, q, rescue in sorted(wants):
                    despawn = rescue and not keeps
                    name = "Stand-in for a C++ credit: quest %d, credit %d" % (q, our_c(oid))
                    base = [key, 0]
                    tail = [0, 0, 0, 0, 0, 0, 0, 0, name]
                    rows.append(base + [k, k + 1, 64, 0, 100, 0, 1, 0, 0, 0, 0, 0, KILL_CREDIT, our_c(oid), 0, 0, 0, 0, 0,
                                        7] + tail)
                    rows.append(base + [k + 1, k + 2 if despawn else 0, 61, 0, 100, 0, 0, 0, 0, 0, 0, 0, 72, 0, 0, 0, 0,
                                        0, 0, 7] + tail)
                    if despawn:
                        rows.append(base + [k + 2, 0, 61, 0, 100, 0, 0, 0, 0, 0, 0, 0, 41, 500, 30, 0, 0, 0, 0, 1] + tail)
                    self.conditions.append([22, k + 1, key, 0, 0, 9, 0, q, 0, 0, 0, 0, 0, "", name])
                    self.click_sources.append(key)
                    k += 3
        return rows

    def smart_row(self, r, here, events, actions, targets, c_ok, g_ok, our_c, our_g, dx, dy):
        v = lambda c: n(r.get(c))
        ev, a, tt = events.get(v("event_type"), v("event_type")), actions.get(v("action_type"), v("action_type")), \
            targets.get(v("target_type"), v("target_type"))
        ep = [v("event_param%d" % i) for i in range(1, 6)] + [0]
        p = [v("action_param%d" % i) for i in range(1, 7)]
        tp = [v("target_param%d" % i) for i in range(1, 5)]
        tx, ty, tz, to = v("target_x"), v("target_y"), v("target_z"), v("target_o")
        if ev is None or ev not in AC_EVENTS:
            return None, "event %s" % r["event_type"]
        if a == "talk_to":                              # the player talked to this creature: its kill credit
            a, p, tt, tp = KILL_CREDIT, [here if here > 0 else 0, 0, 0, 0, 0, 0], 7, [0, 0, 0, 0]
            if not p[0]:
                return None, "talk-to credits of guid scripts"
        if a is None or a not in AC_ACTIONS or a in DROP_ACTIONS:
            return None, "action %s" % r["action_type"]
        if tt is None or tt not in AC_TARGETS:
            return None, "target %s" % r["target_type"]
        if ev in SPELL_EVENTS and ep[0] and ep[0] not in self.stock_spells:
            return None, "retail spells"
        if ev in QUEST_EVENTS and ep[0] and ep[0] not in self.quests:
            return None, "quests not ported"
        if ev == 62:                                    # gossip select: menu, option
            if ep[0] not in self.menu_id:
                return None, "menus not ported"
            ep[0] = self.menu_id[ep[0]]
        if ev in (17, 35) and ep[0]:                    # summoned unit / summon despawned: entry
            if not c_ok(ep[0]):
                return None, "creatures not ported"
            ep[0] = our_c(ep[0])
        if ev == 75:                                    # distance to a creature: guid, entry
            return None, "event 75"
        if a in SPELL_ACTIONS and p[0] not in self.stock_spells:
            return None, "retail spells"
        if a == 28 and p[0] and p[0] not in self.stock_spells:
            return None, "retail spells"
        if a in QUEST_ACTIONS and p[0] not in self.quests:
            return None, "quests not ported"
        if a in CREATURE_ACTIONS:
            if a == KILL_CREDIT:
                if p[0] not in self.credits:
                    return None, "credits no ported quest asks for"
                p[0] = our_c(p[0])
            else:
                if not c_ok(p[0]) or not p[0]:
                    return None, "creatures not ported"
                p[0] = our_c(p[0])
        if a in (3, 43):                                # morph / mount: entry or model
            if p[1] and p[1] not in self.stock_cdisp:
                return None, "retail models"
            if p[0] and not c_ok(p[0]):
                return None, "creatures not ported"
            p[0] = our_c(p[0]) if p[0] else 0
        if a == 50:                                     # summon object
            if not g_ok(p[0]) or not p[0]:
                return None, "objects not ported"
            p[0] = our_g(p[0])
        if a in (56, 57):
            p[0] = self.item(p[0])
            if not p[0]:
                return None, "items not ported"
        if a in EMOTE_ACTIONS and p[0] not in self.stock_emotes:
            return None, "retail emotes"
        if a == 10:
            p = [x if x in self.stock_emotes else 0 for x in p]
            if not any(p):
                return None, "retail emotes"
        if a == 4 and p[0] not in self.stock_sounds_all:
            return None, "retail sounds"
        if a == 2 and p[0] and p[0] not in self.stock_ft:
            return None, "retail factions"
        if a == 98:                                     # send gossip menu: menu, npc_text
            if p[0] not in self.menu_id:
                return None, "menus not ported"
            p[0] = self.menu_id[p[0]]
            p[1] = ("text", p[1])                       # resolved in write_smart (npc_text ids come with the gossip)
        if tt in ENTRY_TARGETS and tp[0]:
            if not c_ok(tp[0]):
                return None, "creatures not ported"
            tp[0] = our_c(tp[0])
        if tt in GO_ENTRY_TARGETS and tp[0]:
            if not g_ok(tp[0]):
                return None, "objects not ported"
            tp[0] = our_g(tp[0])
        if tt == 10:                                    # creature guid, entry
            g = self.cguid.get(str(tp[0]))
            if not g:
                return None, "creature spawns not ported"
            tp[0], tp[1] = g, our_c(tp[1]) if tp[1] else 0
        if tt == 14:
            g = self.gguid.get(str(tp[0]))
            if not g:
                return None, "object spawns not ported"
            tp[0], tp[1] = g, our_g(tp[1]) if tp[1] else 0
        if tt == 8:
            tx, ty = tx + dx, ty + dy
        flags = v("event_flags") & 0x3FF
        return [here, v("source_type"), v("id"), v("link"), ev, v("event_phase_mask"), v("event_chance") or 100, flags]\
            + ep + [a] + p + [tt] + tp + [tx, ty, tz, to, (english(r.get("comment")) or "")[:255]], None

    def write_smart(self):
        self.prepare_smart()
        rows = []
        for r in self.smart_rows:
            if r[14] == 98:
                t = self.text_id.get(r[16][1])
                if not t:
                    self.dropped["SmartAI rows (npc texts not ported)"].append("%d/%d/%d" % (r[0], r[1], r[2]))
                    continue
                r = r[:16] + [t] + r[17:]
            rows.append(r)
        rows += getattr(self, "spot_rows", [])          # world_extras' stand-in area triggers
        keys = sorted({(r[0], r[1]) for r in rows})
        cols = ("entryorguid source_type id link event_type event_phase_mask event_chance event_flags event_param1 "
                "event_param2 event_param3 event_param4 event_param5 event_param6 action_type action_param1 "
                "action_param2 action_param3 action_param4 action_param5 action_param6 target_type target_param1 "
                "target_param2 target_param3 target_param4 target_x target_y target_z target_o comment").split()
        delete = "\n".join("DELETE FROM `smart_scripts` WHERE `entryorguid` = %d AND `source_type` = %d;" % k for k in keys)
        self.write("65_smart_scripts", insert("smart_scripts", cols, rows, delete or None,
                                              "%s's SmartAI (%s) where AzerothCore has the same events, actions and targets"
                                              % (self.m["source"], self.m["name"])))
        out = self.smart_texts
        self.write("66_creature_text", insert(
            "creature_text", "CreatureID GroupID ID Text Type Language Probability Emote Duration Sound BroadcastTextId "
            "TextRange comment".split(), out,
            "DELETE FROM `creature_text` WHERE `CreatureID` IN (%s);" % ", ".join(str(e) for e in sorted({r[0] for r in out}))
            if out else None, "Their texts, English from retail's broadcast texts"))

    def texts(self):
        """creature_text rows of the ported creatures (TALK needs them), English only."""
        if not getattr(self, "bt", None):
            from world_extras import broadcast_texts    # late: world_extras imports this module
            self.bt = broadcast_texts(self.a.csv_dir)
        bt = self.bt
        ported = set(self.entries)
        key = lambda r: (n(r["CreatureID"]), n(r["GroupID"]), n(r["ID"]))
        tdb = {key(r): r for r in getattr(self, "tdb_creature_text", ())}    # TDB's English where the source has none
        out, seen = [], set()
        for r in sorted(self.x["creature_text"], key=key):
            e = self.our("creature_template", n(r["CreatureID"]))
            if e not in ported or (e,) + key(r)[1:] in seen:
                continue
            seen.add((e,) + key(r)[1:])
            b = bt.get(str(n(r.get("BroadcastTextId")))) if n(r.get("BroadcastTextId")) else None
            t = tdb.get(key(r))
            text = (b and (b["Text_lang"] or b["Text1_lang"])) or (t and english(t["Text"])) or english(r["Text"])
            if not text:
                self.dropped["creature texts with no English"].append("%d/%s" % key(r)[:2])
                continue
            out.append([e, n(r["GroupID"]), n(r["ID"]), text, n(r["Type"]) if n(r["Type"]) in (12, 14, 15, 16, 41, 42) else 12,
                        n(r["Language"]) if n(r["Language"]) in self.stock_languages else 0, n(r["Probability"]) or 100,
                        n(r["Emote"]) if n(r["Emote"]) in self.stock_emotes else 0, n(r["Duration"]),
                        n(r["Sound"]) if n(r["Sound"]) in self.stock_sounds_all else 0, 0, n(r.get("TextRange")),
                        (english(r.get("comment")) or "")[:255]])
        return out
