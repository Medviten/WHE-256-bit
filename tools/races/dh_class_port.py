#!/usr/bin/env python3
"""F-172_demon-hunter from the koKR Demon Hunter package (References/DemonHunter-koKR): writes the modpak's dbc/ and
sql/db-world/base/ files.

  python dh_class_port.py <package> <patch-h> <stock DBFilesClient> <DBCTool meta> <F-172 folder>

<package> is the unpacked export (README.txt, server/sql). <patch-h> is its Data/patch-h.mpq extracted (DBFilesClient/
...): the client's DBCs are used, the server's copies lack the icons and visuals. English text comes from
dh_class_port_text.tsv next to this script. The package is built on class 10 with spell family 8 (Rogue); here the class
is 12 and every package id moves:
- spells: the 19 baseline abilities take retail's id (their first rank), the rest SPELL_BASE and up
- SkillLine 789 (the class) -> retail 1848, the three talent tree lines -> TREE_SKILLS; SkillLineAbility -> SLA_BASE,
  SkillRaceClassInfo -> SRCI_BASE; talents (2300-2360) and talent tabs (412-414) keep their ids
- icons: retail FileDataIDs where retail has the icon (their BLPs are under the same names)
- visuals, kits, effect names and sounds keep the package's ids (free here). Kit animations on the package's renamed
  AnimationData ids 342-372 are dropped: only its replacement Night Elf models have those sequences
Only the Demon Hunter's spells are taken: the closure of its SkillLineAbility rows (class mask 512), talents, trainer
list and action bar through the spells' trigger fields and the package's spell SQL. The package's other custom spells
and its characters-DB triggers (the server refused class mask 512) are left out.
"""
import json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_CLASS, CLASS = 10, 12
OLD_MASK, MASK = 1 << (OLD_CLASS - 1), 1 << (CLASS - 1)
SPELL_BASE = 14999100     # WHE's own spell ids (config.sql); 14999100-14999499 are F-172's
SLA_BASE = 52001
SRCI_BASE = 1300
SKILLS = {789: 1848, 790: 9001, 791: 9002, 792: 9003}
TABS = (412, 413, 414)
# The package keeps every baseline ability on the class line, so the spellbook had one tab. Here they go to the tree whose
# talents improve them; the class line keeps the class passives.
ABILITY_TREES = {"Demon's Bite": 9001, "Chaos Strike": 9001, "Eye Beam": 9001, "Metamorphosis": 9001, "Immolation Aura": 9001,
                 "Blade Dance": 9002, "Felblade": 9003, "Fel Rush": 9003, "Double Jump": 9003, "Glide": 9003}
# Known from the start (Demon's Bite, Fel Rush, Double Jump, Glide): learned with their skill line, as stock classes do
START_SPELLS = (162243, 195072, 196055, 131347)
CUSTOM_ICON_BASE = 14999100
# package spell (rank 1) -> retail spell
RETAIL = {90969: 162243, 90972: 162794, 90975: 232893, 90960: 188499, 90973: 195072, 90965: 198013, 90967: 191427,
          90961: 196055, 90962: 131347, 91500: 211881, 91501: 258860, 91502: 179057, 91503: 185123, 91504: 198589,
          91505: 198793, 91506: 217832, 91507: 196555, 91508: 188501, 90980: 258920}
# package icon -> retail FileDataID (the same BLP name in retail)
ICONS = {4376: 1305149, 4377: 1305155, 4378: 1305157, 4379: 1305156, 4380: 1247262, 4381: 1247261, 4382: 1344646,
         4383: 1305152, 4384: 1305159, 4385: 1305160, 4386: 1305150, 4387: 1305151, 4388: 1305154, 4389: 1247266,
         4390: 135561, 4392: 1344649}
DROPPED_ANIMS = range(342, 373)
# package creature the transform auras turn into -> its config.sql variable (the world SQL writes the creature)
MORPHS = {190100: "@DemonHunterMetamorphosisCreatureID"}
MORPH_DISPLAYS = (90010,)   # CreatureDisplayInfo and CreatureModelData rows, free here
LOCALES = ("enus", "kokr", "frfr", "dede", "zhcn", "zhtw", "eses", "esmx", "ruru", "jajp", "ptpt", "itit",
           "unused_1", "unused_2", "unused_3", "unused_4")


class Dbc:
    """A stock-layout 3.3.5a DBC read through DBCTool's meta: rows as {column: value}."""

    def __init__(self, path, meta):
        data = open(path, "rb").read()
        _, n, _, size, _ = struct.unpack_from("<4s4I", data)
        self.strings = data[20 + n * size:]
        self.fields = json.load(open(meta, encoding="utf-8"))["fields"]
        self.rows = {}
        for i in range(n):
            row = self.decode(data, 20 + i * size)
            self.rows[row[self.fields[0]["name"]]] = row

    def s(self, offset):
        return self.strings[offset:self.strings.index(b"\0", offset)].decode("utf-8")

    def decode(self, data, o):
        row = {}
        for f in self.fields:
            count = f.get("count", 1)
            for i in range(count):
                name = f["name"] if count == 1 else f"{f['name']}_{i + 1}"
                t = f["type"]
                if t == "uint8":
                    row[name] = data[o]; o += 1
                elif t == "Loc":
                    v = struct.unpack_from("<17I", data, o); o += 68
                    for lang, off in zip(LOCALES, v):
                        row[f"{name}_{lang}"] = self.s(off)
                    row[f"{name}_flags"] = v[16]
                elif t == "string":
                    row[name] = self.s(struct.unpack_from("<I", data, o)[0]); o += 4
                elif t == "float":
                    row[name] = float(f"{struct.unpack_from('<f', data, o)[0]:.7g}"); o += 4
                elif t == "int32":
                    row[name] = struct.unpack_from("<i", data, o)[0]; o += 4
                else:  # uint32, racemask (one field in the stock layout)
                    row[name] = struct.unpack_from("<I", data, o)[0]; o += 4
        return row


class Raw(str):
    """An SQL expression written as it is (a variable), not quoted."""


def q(v):
    if isinstance(v, Raw):
        return str(v)
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "''") + "'"
    return f"{v:g}" if isinstance(v, float) else str(v)


def insert(table, rows, key="id"):
    """DELETE + one INSERT for rows that all have the same columns."""
    if not rows:
        return ""
    cols = list(rows[0])
    out = [f"DELETE FROM `{table}` WHERE `{key}` IN ({', '.join(str(r[key]) for r in rows)});",
           f"INSERT INTO `{table}` ({', '.join(f'`{c}`' for c in cols)}) VALUES"]
    out += [f"({', '.join(q(r[c]) for c in cols)}){';' if i == len(rows) - 1 else ','}" for i, r in enumerate(rows)]
    return "\n".join(out) + "\n"


class Port:
    def __init__(self, package, patch_h, stock, meta):
        self.package = package
        self.dbc = lambda t: Dbc(os.path.join(patch_h, "DBFilesClient", t + ".dbc"), os.path.join(meta, t.lower() + ".meta.json"))
        self.stock = lambda t: Dbc(os.path.join(stock, t + ".dbc"), os.path.join(meta, t.lower() + ".meta.json"))
        self.sql = "".join(open(os.path.join(package, "server", "sql", f), encoding="utf-8").read()
                           for f in ("1_trainer_coach.sql", "2_world_dh.sql", "3_characters_dh.sql"))
        self.names, self.texts = {}, {}
        for line in open(os.path.join(HERE, "dh_class_port_text.tsv"), encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            kind, ko, en = line.rstrip("\n").split("\t")
            (self.names if kind == "name" else self.texts)[ko] = en
        self.warnings = []

    # --- text -----------------------------------------------------------------------------------------------------
    def name(self, ko):
        if not ko:
            return ""
        if ko not in self.names:
            raise SystemExit(f"no English name for {ko!r}: add it to dh_class_port_text.tsv")
        return self.names[ko]

    def text(self, ko):
        if not ko:
            return ""
        numbers = re.findall(r"(?<![$\w])\d+(?:\.\d+)?", ko)
        template = re.sub(r"(?<![$\w])\d+(?:\.\d+)?", "#", ko)
        if template not in self.texts:
            raise SystemExit(f"no English text for {template!r}: add it to dh_class_port_text.tsv")
        parts = self.texts[template].split("#")
        en = parts[0] + "".join(n + p for n, p in zip(numbers, parts[1:]))
        return re.sub(r"\$(\d+)([a-zA-Z])", lambda m: f"${self.spell_id(int(m.group(1)))}{m.group(2)}", en)

    # --- spells ---------------------------------------------------------------------------------------------------
    def closure(self):
        sla, talent, spell = self.sla, self.talent, self.spell
        roots = {r["spell_id"] for r in sla.values()}
        for t in talent.values():
            roots |= {t[f"rank_{i}"] for i in range(1, 10)} - {0}
        roots |= {int(m) for m in re.findall(r"npc_trainer` VALUES \(\d+,(\d+)", self.sql)}
        edges = {}
        for a, b in re.findall(r"spell_(?:linked_spell|ranks)` VALUES \((-?\d+),(-?\d+)", self.sql):
            a, b = abs(int(a)), abs(int(b))
            edges.setdefault(a, set()).add(b); edges.setdefault(b, set()).add(a)
        seen, todo = set(), list(roots)
        while todo:
            s = todo.pop()
            if s in seen or not s or s not in spell or s in self.stock_spells:
                continue
            seen.add(s)
            r = spell[s]
            nxt = set(edges.get(s, ())) | {r["caster_aura_spell"], r["target_aura_spell"], r["modal_next_spell"]}
            nxt |= {r[f"effect_trigger_spell_{i}"] for i in (1, 2, 3)}
            todo += [x for x in nxt if x and x not in seen]
        return seen

    def spell_id(self, old):
        return self.spell_map.get(old, old)

    def build_spell_map(self):
        ids = sorted(self.spell_ids)
        self.spell_map = {}
        n = 0
        for s in ids:
            if s in RETAIL:
                self.spell_map[s] = RETAIL[s]
            else:
                self.spell_map[s] = SPELL_BASE + n
                n += 1
        if SPELL_BASE + n > 14999500:
            raise SystemExit("more spells than F-172's id block holds")

    def spell_rows(self):
        out = []
        for old in sorted(self.spell_ids, key=self.spell_id):
            r = dict(self.spell[old])
            r["id"] = self.spell_id(old)
            for k in ("caster_aura_spell", "target_aura_spell", "excluded_caster_aura_spell", "excluded_target_aura_spell",
                      "modal_next_spell", "effect_trigger_spell_1", "effect_trigger_spell_2", "effect_trigger_spell_3"):
                r[k] = self.ref(r[k], old, k)
            if r["id"] == 196055:  # Double Jump: once per jump, blocked by its own Demon Wings aura until landing ends it
                r["excluded_caster_aura_spell"] = r["effect_trigger_spell_2"]
            for i in (1, 2, 3):
                v = r[f"effect_misc_value_a_{i}"]
                if v in self.spell_map and r[f"effect_apply_aura_name_{i}"] in (332, 333):
                    r[f"effect_misc_value_a_{i}"] = self.spell_id(v)
                if r[f"effect_apply_aura_name_{i}"] == 56:  # transform into a creature
                    if v not in MORPHS:
                        raise SystemExit(f"spell {old} transforms into creature {v}: add it to MORPHS")
                    r[f"effect_misc_value_a_{i}"] = Raw(MORPHS[v])
            for k in ("spell_icon_id", "active_icon_id"):
                r[k] = self.icon(r[k])
            for f in ("spell_name", "spell_subtext", "spell_desc", "spell_tooltip"):
                ko = r[f"{f}_kokr"]
                for lang in LOCALES:
                    r[f"{f}_{lang}"] = ""
                r[f"{f}_kokr"] = ko
                if f == "spell_name":
                    r[f"{f}_enus"] = self.name(ko)
                elif f == "spell_subtext":
                    r[f"{f}_enus"] = re.sub(r"^등급 (\d+)$", r"Rank \1", ko)
                else:
                    r[f"{f}_enus"] = self.text(ko)
                    r[f"{f}_kokr"] = re.sub(r"\$(\d+)([a-zA-Z])", lambda m: f"${self.spell_id(int(m.group(1)))}{m.group(2)}", ko)
                r[f"{f}_flags"] = 16712190 if r[f"{f}_enus"] else 0
            out.append(r)
        return out

    def ref(self, v, sid, field):
        if not v or v in self.stock_spells:
            return v
        if v in self.spell_map:
            return self.spell_map[v]
        self.warnings.append(f"spell {sid}: {field} {v} is another package spell, cleared")
        return 0

    def icon(self, v):
        if v in ICONS:
            return ICONS[v]
        if v and v not in self.stock_icons:
            if v not in self.custom_icons:
                self.custom_icons[v] = CUSTOM_ICON_BASE + len(self.custom_icons)
            return self.custom_icons[v]
        return v

    # --- class, skills, talents -----------------------------------------------------------------------------------
    def localized(self, r, field, en):
        for lang in LOCALES:
            r[f"{field}_{lang}"] = en if lang == "enus" else r[f"{field}_{lang}"] if lang == "kokr" else ""
        r[f"{field}_flags"] = 16712190

    def class_rows(self):
        r = dict(self.dbc("ChrClasses").rows[OLD_CLASS])
        r["id"] = CLASS
        for f in ("name", "name_female", "name_male"):
            self.localized(r, f, "Demon Hunter")
        r["file_name"] = "DEMONHUNTER"
        return [r]

    def skill_rows(self):
        sl = self.dbc("SkillLine").rows
        out = []
        for old, new in SKILLS.items():
            r = dict(sl[old])
            r["id"] = new
            self.localized(r, "name", self.name(r["name_kokr"]))
            self.localized(r, "desc", "")
            self.localized(r, "verb", "")
            r["icon_id"] = self.icon(r["icon_id"])
            out.append(r)
        return out

    def sla_rows(self):
        out = []
        for n, old in enumerate(sorted(self.sla)):
            r = dict(self.sla[old])
            r["id"] = SLA_BASE + n
            r["skill_line"] = ABILITY_TREES.get(self.name(self.spell[r["spell_id"]]["spell_name_kokr"]), SKILLS[r["skill_line"]])
            r["spell_id"] = self.spell_id(r["spell_id"])
            if r["spell_id"] in START_SPELLS:
                r["acquire_method"] = 2
            r["spell_parent_id"] = self.spell_id(r["spell_parent_id"])
            r["required_classes"] = MASK
            out.append(r)
        return out

    def srci_rows(self):
        out = []
        rows = [r for r in self.dbc("SkillRaceClassInfo").rows.values() if r["class_mask"] == OLD_MASK and r["skill_id"] in SKILLS]
        for n, r in enumerate(sorted(rows, key=lambda r: r["id"])):
            r = dict(r)
            r["id"] = SRCI_BASE + n
            r["skill_id"] = SKILLS[r["skill_id"]]
            r["race_mask"] = 0
            r["class_mask"] = MASK
            out.append(r)
        return out

    def tab_rows(self):
        tabs = self.dbc("TalentTab").rows
        out = []
        for t in TABS:
            r = dict(tabs[t])
            self.localized(r, "name", self.name(r["name_kokr"]))
            r["spell_icon"] = self.icon(r["spell_icon"])
            r["race_mask"] = 0
            r["class_mask"] = MASK
            out.append(r)
        return out

    def talent_rows(self):
        out = []
        for t in sorted(self.talent):
            r = dict(self.talent[t])
            for i in range(1, 10):
                r[f"rank_{i}"] = self.spell_id(r[f"rank_{i}"])
            r["req_spell_id"] = self.spell_id(r["req_spell_id"])
            out.append(r)
        return out

    # --- visuals --------------------------------------------------------------------------------------------------
    def visual_rows(self):
        V, K, E, S = (self.dbc(t).rows for t in ("SpellVisual", "SpellVisualKit", "SpellVisualEffectName", "SoundEntries"))
        sV, sK, sE, sS = (self.stock(t).rows for t in ("SpellVisual", "SpellVisualKit", "SpellVisualEffectName", "SoundEntries"))

        def new(rows, stock, i):
            if i not in rows:
                return False
            if i in stock:
                if {k: v for k, v in rows[i].items()} != stock[i]:
                    self.warnings.append(f"{i}: the package changes a stock visual row, kept stock")
                return False
            return True

        vis, kits, effects, sounds = {}, {}, {}, {}
        for s in self.spell_ids:
            for k in ("spell_visual_1", "spell_visual_2"):
                v = self.spell[s][k]
                if new(V, sV, v):
                    vis[v] = dict(V[v])
        for v in list(vis.values()):
            for k in ("precast_kit", "cast_kit", "impact_kit", "state_kit", "state_done_kit", "channel_kit",
                      "caster_impact_kit", "target_impact_kid", "missile_targeting_kit", "instant_area_kit",
                      "impact_area_kit", "persistent_area_kit"):
                if new(K, sK, v[k]):
                    kits[v[k]] = dict(K[v[k]])
            if new(E, sE, v["missile_model"]):
                effects[v["missile_model"]] = dict(E[v["missile_model"]])
            for k in ("missile_sound", "anim_event_sound_id"):
                if new(S, sS, v[k]):
                    sounds[v[k]] = dict(S[v[k]])
        for k in kits.values():
            for f in ("head_effect", "chest_effect", "base_effect", "left_hand_effect", "right_hand_effect",
                      "breath_effect", "left_weapon_effect", "right_weapon_effect", "special_effect_1",
                      "special_effect_2", "special_effect_3", "world_effect"):
                if new(E, sE, k[f]):
                    effects[k[f]] = dict(E[k[f]])
            if new(S, sS, k["sound_id"]):
                sounds[k["sound_id"]] = dict(S[k["sound_id"]])
            for f in ("start_anim_id", "anim_id"):
                if k[f] in DROPPED_ANIMS:
                    k[f] = 4294967295
        for sound in sounds.values():
            sound["advanced_id"] = 0
        rows = lambda d: [d[i] for i in sorted(d)]
        return rows(vis), rows(kits), rows(effects), rows(sounds)

    # --- server SQL -----------------------------------------------------------------------------------------------
    def values(self, table):
        return [m for m in re.findall(rf"INTO `{table}` VALUES \((.*)\);", self.sql)]

    def world_sql(self):
        def ids(text):
            return [v.strip() for v in re.split(r",(?=(?:[^']*'[^']*')*[^']*$)", text)]

        def ours(*spells):
            return any(abs(int(s)) in self.spell_map for s in spells)

        out = []
        rows = [ids(v) for v in self.values("player_class_stats") if ids(v)[0] == str(OLD_CLASS)]
        out.append("-- Base stats per level: the package's (class 10 there)\nDELETE FROM `player_class_stats` WHERE `Class` = @DemonHunter;\n"
                   "INSERT INTO `player_class_stats` (`Class`, `Level`, `BaseHP`, `BaseMana`, `Strength`, `Agility`, `Stamina`, `Intellect`, `Spirit`) VALUES\n"
                   + ",\n".join(f"(@DemonHunter, {', '.join(r[1:])})" for r in rows) + ";\n")
        ranks = [ids(v) for v in self.values("spell_ranks") if ours(ids(v)[0])]
        out.append("DELETE FROM `spell_ranks` WHERE `first_spell_id` IN (" + ", ".join(sorted({str(self.spell_id(int(r[0]))) for r in ranks})) + ");\n"
                   "INSERT INTO `spell_ranks` (`first_spell_id`, `spell_id`, `rank`) VALUES\n"
                   + ",\n".join(f"({self.spell_id(int(r[0]))}, {self.spell_id(int(r[1]))}, {r[2]})" for r in ranks) + ";\n")
        procs = [ids(v) for v in self.values("spell_proc") if ours(ids(v)[0])]
        out.append("DELETE FROM `spell_proc` WHERE `SpellId` IN (" + ", ".join(str(self.spell_id(int(r[0]))) for r in procs) + ");\n"
                   "INSERT INTO `spell_proc` (`SpellId`, `SchoolMask`, `SpellFamilyName`, `SpellFamilyMask0`, `SpellFamilyMask1`, `SpellFamilyMask2`, "
                   "`ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`, `HitMask`, `AttributesMask`, `DisableEffectsMask`, `ProcsPerMinute`, `Chance`, `Cooldown`, `Charges`) VALUES\n"
                   + ",\n".join(f"({self.spell_id(int(r[0]))}, {', '.join(r[1:11])}, 0, {', '.join(r[11:])})" for r in procs) + ";\n")
        bonus = [ids(v) for v in self.values("spell_bonus_data") if ours(ids(v)[0])]
        out.append("DELETE FROM `spell_bonus_data` WHERE `entry` IN (" + ", ".join(str(self.spell_id(int(r[0]))) for r in bonus) + ");\n"
                   "INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES\n"
                   + ",\n".join(f"({self.spell_id(int(r[0]))}, {', '.join(r[1:5])}, 'Demon Hunter')" for r in bonus) + ";\n")
        linked = [ids(v) for v in self.values("spell_linked_spell") if ours(ids(v)[0]) and ours(ids(v)[1])]
        if linked:
            sign = lambda v: ("-" if v.startswith("-") else "") + str(self.spell_id(abs(int(v))))
            out.append("DELETE FROM `spell_linked_spell` WHERE `spell_trigger` IN (" + ", ".join(sorted({sign(r[0]) for r in linked})) + ");\n"
                       "INSERT INTO `spell_linked_spell` (`spell_trigger`, `spell_effect`, `type`, `comment`) VALUES\n"
                       + ",\n".join(f"({sign(r[0])}, {sign(r[1])}, {r[2]}, {q(r[3].strip(chr(39)))})" for r in linked) + ";\n")
        attrs = [ids(v) for v in self.values("spell_custom_attr") if ours(ids(v)[0])]
        if attrs:
            out.append("DELETE FROM `spell_custom_attr` WHERE `spell_id` IN (" + ", ".join(str(self.spell_id(int(r[0]))) for r in attrs) + ");\n"
                       "INSERT INTO `spell_custom_attr` (`spell_id`, `attributes`) VALUES\n"
                       + ",\n".join(f"({self.spell_id(int(r[0]))}, {r[1]})" for r in attrs) + ";\n")
        # Talent-gated triggered spells (Demonic, Trail of Ruin): cast only while the talent's aura is on
        conds = [ids(v) for v in self.values("conditions") if ids(v)[14].startswith("'DH ") and ours(ids(v)[2], ids(v)[7])]
        out.append("DELETE FROM `conditions` WHERE `SourceTypeOrReferenceId` = 17 AND `SourceEntry` IN ("
                   + ", ".join(str(self.spell_id(int(r[2]))) for r in conds) + ");\n"
                   "INSERT INTO `conditions` (`SourceTypeOrReferenceId`, `SourceGroup`, `SourceEntry`, `SourceId`, `ElseGroup`, "
                   "`ConditionTypeOrReference`, `ConditionTarget`, `ConditionValue1`, `ConditionValue2`, `ConditionValue3`, "
                   "`NegativeCondition`, `ErrorType`, `ErrorTextId`, `ScriptName`, `Comment`) VALUES\n"
                   + ",\n".join(f"({r[0]}, {r[1]}, {self.spell_id(int(r[2]))}, {', '.join(r[3:7])}, {self.spell_id(int(r[7]))}, "
                                f"{', '.join(r[8:14])}, {q(r[14].strip(chr(39)).replace('DH ', 'Demon Hunter: '))})" for r in conds) + ";\n")
        trainer = [ids(v) for v in self.values("npc_trainer") if ours(ids(v)[1])]
        out.append("-- The trainer's list: the package's npc_trainer rows (cost, level; skill requirements on its skill lines)\n"
                   "DELETE FROM `trainer_spell` WHERE `TrainerId` = @DemonHunterTrainerID;\n"
                   "INSERT INTO `trainer_spell` (`TrainerId`, `SpellId`, `MoneyCost`, `ReqSkillLine`, `ReqSkillRank`, `ReqLevel`) VALUES\n"
                   + ",\n".join(f"(@DemonHunterTrainerID, {self.spell_id(int(r[1]))}, {r[2]}, {SKILLS.get(int(r[3]), r[3])}, {r[4]}, {r[5]})"
                                for r in trainer) + ";\n")
        # Auto Attack and the class's spells; the Night Elf's Shadowmeld is left to the racial bar logic
        actions = [ids(v) for v in self.values("playercreateinfo_action")
                   if ids(v)[1] == str(OLD_CLASS) and (ids(v)[3] == "6603" or ours(ids(v)[3]))]
        out.append("-- Action bar: the package's, for every race that can be a Demon Hunter\n"
                   "DELETE FROM `playercreateinfo_action` WHERE `class` = @DemonHunter;\n"
                   "INSERT INTO `playercreateinfo_action` (`race`, `class`, `button`, `action`, `type`)\n"
                   + "\nUNION ALL ".join(f"SELECT `race`, @DemonHunter, {r[2]}, {self.spell_id(int(r[3]))}, {r[4]} FROM `playercreateinfo` WHERE `class` = @DemonHunter"
                                         for r in actions) + ";\n")
        return out

    # --- output ---------------------------------------------------------------------------------------------------
    def run(self, out_dir):
        self.spell = self.dbc("Spell").rows
        stock_spell = self.stock("Spell").rows
        self.stock_spells = set(stock_spell)
        self.stock_icons = set(self.stock("SpellIcon").rows)
        self.custom_icons = {}
        self.sla = {k: r for k, r in self.dbc("SkillLineAbility").rows.items() if r["required_classes"] == OLD_MASK and r["skill_line"] in SKILLS}
        self.talent = {k: r for k, r in self.dbc("Talent").rows.items() if r["spec_id"] in TABS}
        self.spell_ids = self.closure()
        self.build_spell_map()

        files = {
            "chrclasses": insert("chrclasses", self.class_rows()),
            "skillline": insert("skillline", self.skill_rows()),
            "skilllineability": insert("skilllineability", self.sla_rows()),
            "skillraceclassinfo": insert("skillraceclassinfo", self.srci_rows()),
            "talenttab": insert("talenttab", self.tab_rows()),
            "talent": insert("talent", self.talent_rows()),
            "spell": insert("spell", self.spell_rows()),
        }
        vis, kits, effects, sounds = self.visual_rows()
        files.update({"spellvisual": insert("spellvisual", vis), "spellvisualkit": insert("spellvisualkit", kits),
                      "spellvisualeffectname": insert("spellvisualeffectname", effects),
                      "soundentries": insert("soundentries", sounds)})
        cdi, cmd = self.dbc("CreatureDisplayInfo").rows, self.dbc("CreatureModelData").rows
        displays = [dict(cdi[d]) for d in MORPH_DISPLAYS]
        files["creaturedisplayinfo"] = insert("creaturedisplayinfo", displays)
        files["creaturemodeldata"] = insert("creaturemodeldata", [dict(cmd[d["model_id"]]) for d in displays])
        icons = self.dbc("SpellIcon").rows
        icon_rows = [{"id": new, "name": icons[old]["name"]} for old, new in sorted(ICONS.items()) if old in icons]
        icon_rows += [{"id": new, "name": icons[old]["name"]} for old, new in sorted(self.custom_icons.items())]
        files["spellicon"] = insert("spellicon", icon_rows)

        head = ("-- [F-172] demon-hunter: {t}, generated from the koKR Demon Hunter package by tools/races/dh_class_port.py.\n"
                "-- Regenerate it with the tool rather than editing it here.\n\n")
        for t, body in files.items():
            path = os.path.join(out_dir, "dbc", f"[F-172]_{t}.sql")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8", newline="\n").write(head.format(t=t) + body)
            print(path, body.count("\n("), "rows")
        path = os.path.join(out_dir, "sql", "db-world", "base", "[F-172]_demon_hunter_spells.sql")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="\n").write(head.format(t="class stats, spell tables, trainer list, action bar")
                                                              + "\n".join(self.world_sql()))
        print(path)
        with open(os.path.join(out_dir, "spell-ids.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# package spell -> F-172 spell (English name)\n")
            for old in sorted(self.spell_map, key=self.spell_id):
                f.write(f"{old}\t{self.spell_map[old]}\t{self.name(self.spell[old]['spell_name_kokr'])}\n")
        for w in self.warnings:
            print("warning:", w)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    Port(*sys.argv[1:5]).run(sys.argv[5])
