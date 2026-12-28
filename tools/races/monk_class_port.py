#!/usr/bin/env python3
"""F-004_monk from Mists of Pandaria's 5.4.8 client data: writes the modpak's dbc/ and sql/db-world/base/ files.

  python monk_class_port.py [--data D:/wow-scratch/wi/db2] [--out modpaks/F-004_monk]

The Monk is class 10, retail's id (F-100's Hero moved to 15). Spells come from the 5.4.8 split spell tables through
mop_spells.MopSpells (English text from wago.tools' 5.5.4 SpellName.csv / Spell.csv in --data) and keep their MoP ids;
the helpers it splits off and the talent ranks made here take SPELL_BASE and up. What goes in:
- the class line (SkillLine 829): every SkillLineAbility row of it, the spells those trigger included. As in WotLK there
  is no class tab: each goes on its spec's spellbook tab (CLASS_SPEC, the user's choice, 2026-12-28)
- the three specs' SpecializationSpells and MoP's 18 Monk talents, which become three WotLK talent trees (the user's
  design, 2026-12-24): a spec's abilities are 1-point talents down its tree in MoP's level order, its passives get 2-5
  ranks (MoP's values split per rank, the full value at the top rank), and MoP's talents are spread over the trees by
  theme (TALENT_TREES). Hidden helpers come with the talent they serve (spell_learn_spell)
- costs from SpellPower.dbc: Energy stays power 3, Chi (MoP's power 12) is power 4, the player's unused Happiness slot
  (the user's choice, 2026-12-24). A spell with per-stance costs gets its Energy cost; Wise Serpent's mana costs are the
  core patch's job
- learn levels: MoP's 1-90 squashed to 1-80 (as is up to 10, the rest scaled)
Left out: drivers of MoP-only systems (SKIP), effects/targets 3.3.5a lacks (mop_spells' report), spell visuals and icon
art (listed in monk-assets.txt for WHE-common).
"""
import argparse, collections, csv, glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cata406_dbc_port as c406  # noqa: E402
import mop_spells as ms  # noqa: E402

REFS = os.path.join(HERE, "..", "..", "..", "References")
MOP_DBC = os.path.join(REFS, "MoP", "MoP_data", "dbc")
STOCK_DBC = os.path.join(REFS, "original-client-dbc")
MODPAKS = os.path.join(HERE, "..", "..", "modpaks")
TAG = "F-004"

CLASS, MASK = 10, 1 << 9
SPELL_BASE, SPELL_END = 14999600, 14999900     # F-004's block (config.sql)
SKILL_MONK = 829                               # retail's Monk class line, read from MoP only
# class-line spells -> the spec whose skill line (spellbook tab) they join, by theme; the rest go to Windwalker
CLASS_SPEC = dict.fromkeys((                   # Brewmaster: tanking, brews
    115546, 115543, 115203, 115176, 123725, 118022, 124507, 124334, 124335, 116812, 122281, 117368, 137562), 268)
CLASS_SPEC.update(dict.fromkeys((              # Mistweaver: heals, mists, Jade Lightning, Detox, Resuscitate
    116995, 123273, 115464, 135914, 125355, 119611, 132120, 132463, 132467, 130654, 124041, 135920, 136336, 125953,
    117895, 126890, 115450, 125170, 115178, 115072, 115612, 117952, 117959, 123332, 124040, 117993, 115921), 270))
SPECS = {268: ("Brewmaster", 9011, 415), 270: ("Mistweaver", 9012, 416), 269: ("Windwalker", 9013, 417)}
TALENT_BASE, SLA_BASE, SRCI_BASE = 2400, 52501, 1400
POINTS = 51
# MoP's talents -> the tree they join
TALENT_TREES = {
    268: (116844, 119392, 119381, 122280, 122278, 122783),   # Ring of Peace, Charging Ox Wave, Leg Sweep, Healing Elixirs, Dampen Harm, Diffuse Magic
    270: (115098, 124081, 123986, 115173, 115008, 116847),   # Chi Wave, Zen Sphere, Chi Burst, Celerity, Chi Torpedo, Rushing Jade Wind
    269: (116841, 115174, 121817, 115396, 115399, 123904),   # Tiger's Lust, Momentum, Power Strikes, Ascension, Chi Brew, Invoke Xuen
}
# MoP-only systems: Symbiosis (druid), the level-90 marker, hotfix passives, Vengeance (MoP tank scaling), the login
# weapon override
SKIP = {110500, 130610, 137022, 137023, 137024, 137025, 120267, 128678}
CLASS_EXTRA = {124146: "Dual Wield"}           # a spec passive every Monk gets
DROP_FROM_TREES = {120225, 120224, 120227, 124146, 120272}   # leather specializations, Dual Wield, Tiger Strikes copy
CHI, ENERGY, MANA = 4, 3, 0
MOP_CHI = 12
CHI_SCALE = 1000       # Chi is stored in thousandths: the client divides slot 4 (Happiness) by 1000 to show it
# effects and auras whose misc value A is a power type: MoP's Chi (12) becomes 4 there too
POWER_EFFECTS = {8, 30, 62, 137}               # power drain, energize, power burn, energize %
POWER_AURAS = {24, 35, 85, 110, 132, 162}      # periodic energize, max power, regen, regen %, max power %, power burn
FLAT_POWER = {("effect", 8), ("effect", 30), ("effect", 62), ("aura", 24), ("aura", 35), ("aura", 85), ("aura", 162)}
# spells only the core's Custom/spell_monk.cpp casts or checks (Stagger and its levels, Provoke's taunts, brew buffs and
# charges, the mists' heals, Chi Wave/Burst bolts, ...): ported after the rest so the helper ids above stay put, and they
# must keep their MoP ids (already ported ones are only checked)
SCRIPT_HELPER_BASE = 14999850
SCRIPT_SPELLS = (124255, 124273, 124274, 124275, 116189, 118635, 120954, 128939, 125195, 115867, 116768, 118864, 115307,
                 148135, 117667, 116995, 132120, 119611, 132463, 132467, 130654, 116330, 123725, 128531, 128591, 124280,
                 126896, 123586, 129914, 116680, 117967, 128595, 137384, 123980, 123766, 128938, 124040, 117993)
# MoP keeps many amounts in SpellEffectScaling (coefficient x gtSpellScaling's class row at the caster's level). The data
# gets the level-80 value; spell_monk_scaling scales it down by level. Measured against WotLK at 80, MoP's heals and
# absorbs run 4-5x high (Flash Heal 11002 vs 1886-2203, Greater Heal 18329 vs 3949-4590), damage about right (Fireball
# 1258 vs 898-1143) and spell power coefficients 1.4x (Flash Heal 1.314 vs 0.8057, Greater Heal 2.19 vs 1.611)
SCALE_LEVEL = 80
HEAL_SCALE, DAMAGE_SCALE, SP_SCALE = 0.2, 0.8, 0.67
# scripts that set the damage from the weapon themselves (no level scaling): MoP id -> script name
WEAPON_SCRIPTS = {100784: "spell_monk_blackout_kick", 107428: "spell_monk_rising_sun_kick",
                  117418: "spell_monk_fists_of_fury_damage", 121253: "spell_monk_keg_smash",
                  107270: "spell_monk_spinning_crane_kick_damage", 148187: "spell_monk_rushing_jade_wind_damage"}
# (MoP id, script name): a spell can carry several
SCRIPTS = [(115072, "spell_monk_expel_harm"), (119582, "spell_monk_purifying_brew"), (109132, "spell_monk_roll"),
           (115008, "spell_monk_chi_torpedo"), (101545, "spell_monk_flying_serpent_kick"),
           (115080, "spell_monk_touch_of_death"), (115546, "spell_monk_provoke"),
           (115203, "spell_monk_fortifying_brew"), (128938, "spell_monk_brewing_elusive_brew"),
           (115308, "spell_monk_elusive_brew"), (116670, "spell_monk_uplift"), (116740, "spell_monk_tigereye_brew"),
           (115294, "spell_monk_mana_tea"), (145640, "spell_monk_chi_brew"), (100780, "spell_monk_combo_breaker"),
           (100780, "spell_monk_power_strikes"), (115072, "spell_monk_power_strikes"),
           (117952, "spell_monk_power_strikes"), (115175, "spell_monk_soothing_mist"),
           (115151, "spell_monk_renewing_mist"), (116694, "spell_monk_surging_mist"),
           (124682, "spell_monk_enveloping_mist"), (119611, "spell_monk_renewing_mist_hot"),
           (115921, "spell_monk_legacy_of_the_emperor"), (115098, "spell_monk_chi_wave"),
           (123986, "spell_monk_chi_burst"), (121253, "spell_monk_keg_smash_extras"),
           (115181, "spell_monk_breath_of_fire"), (100784, "spell_monk_blackout_kick_extras"),
           (122470, "spell_monk_touch_of_karma"), (122278, "spell_monk_dampen_harm"),
           (116841, "spell_monk_tigers_lust"), (126892, "spell_monk_zen_pilgrimage")]
# Zen Pilgrimage's destination, the Peak of Serenity (F-133's Pandaria): spell -> (map, x, y, z, o)
TARGET_POSITIONS = {126892: (870, 3818.55, 1793.18, 950.35, 0.0)}
# MoP's $<low>..$<high> weapon range, which 3.3.5 shows as 0: spells whose effect carries the real (scaled) amount show
# $s1, the weapon-scripted ones "N% weapon damage"
DBC_AMOUNT_TOOLTIPS = {100780, 100787}      # Jab, Tiger Palm
WEAPON_RANGE = re.compile(r"\$\{([\d.]+)\*\$<low>\} to \$\{\1\*\$<high>\}( Physical)?( damage)?")
CLASS_ICON = 6340                           # MoP's SpellIcon Interface\Icons\classicon_monk (in WHE-common's F-004 icons)
# the stances' forms (aura 36): stock 3.3.5 rows are real shapeshifts (flags 0), so Jab's "not while shapeshifted"
# attribute blocked it; MoP's are stances like the warrior's (flags 7, no creature type)
STANCE_FORMS = {20: "Wise Serpent", 23: "Sturdy Ox", 24: "Fierce Tiger"}
STAGGER_STANCE = 115069        # its second part (a split helper) carries the absorb spell_monk_stagger turns into Stagger
# attack power coefficients MoP only gives in the tooltip ($m1 + AP x c): spell -> (ap_bonus, ap_dot_bonus)
AP_BONUS = {132463: (0.45, 0), 132467: (0.45, 0), 130654: (1.0, 0), 124081: (0, 0.104), 124040: (0.385, 0),
            148135: (1.21, 0)}


def squash(level):
    level = int(level or 1)
    return level if level <= 10 else min(80, int(10 + (level - 10) * 70 / 80 + 0.5))


def f32(bits):
    return struct.unpack("<f", struct.pack("<I", bits & 0xFFFFFFFF))[0]


def taken_spells():
    out = set()
    for path in glob.glob(os.path.join(MODPAKS, "*", "dbc", "*.sql")):
        if os.sep + TAG in path:
            continue
        text = open(path, encoding="utf8", errors="replace").read()
        out |= {int(m) for m in re.findall(r"INSERT INTO `spell` SET\s*`id` = (\d+)", text)}
        out |= {int(m) for m in re.findall(r"INSERT INTO `spell` \([^)]*\) VALUES\s*\((\d+),", text)}
    return out


def q(v):
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "''") + "'"
    return f"{v:g}" if isinstance(v, float) else str(v)


def insert(table, rows, key="id"):
    if not rows:
        return ""
    cols = list(rows[0])
    out = [f"DELETE FROM `{table}` WHERE `{key}` IN ({', '.join(str(r[key]) for r in rows)});",
           f"INSERT INTO `{table}` ({', '.join(f'`{c}`' for c in cols)}) VALUES"]
    out += [f"({', '.join(q(r[c]) for c in cols)}){';' if i == len(rows) - 1 else ','}" for i, r in enumerate(rows)]
    return "\n".join(out) + "\n"


class Port:
    def __init__(self, data):
        self.m = lambda n: c406.Dbc(os.path.join(MOP_DBC, n + ".dbc"))
        self.data = data
        csv.field_size_limit(1 << 24)
        self.names = {int(r["ID"]): r["Name_lang"] for r in
                      csv.DictReader(open(os.path.join(data, "SpellName.csv"), encoding="utf8", newline=""))}
        spell = {r[0]: r for r in self.m("Spell").records}
        levels = {r[0]: r for r in self.m("SpellLevels").records}    # id, spell, difficulty, base level, max, spell level
        misc = {r[0]: r for r in self.m("SpellMisc").records}
        self.level = {s: (levels[r[18]][3] if r[18] in levels else 0) for s, r in spell.items()}
        scaling = {r[0]: r[4] for r in self.m("SpellScaling").records}          # id, cast times, ..., class
        self.scaling_class = {s: scaling.get(r[9], 0) for s, r in spell.items()}
        gt = {r[0]: f32(r[1]) for r in self.m("gtSpellScaling").records}        # (class - 1) * 100 + level - 1
        self.gt_row = {c: gt[(c - 1) * 100 + SCALE_LEVEL - 1] for c in range(1, 18) if (c - 1) * 100 + SCALE_LEVEL - 1 in gt}
        # id, coefficient, variance, resource coefficient, ?, SpellEffect id
        self.effect_scaling = {r[5]: (f32(r[1]), f32(r[2])) for r in self.m("SpellEffectScaling").records}
        self.scaled = set()
        self.passive = {s: bool(misc.get(r[24], (0,) * 4)[3] & 0x40) for s, r in spell.items()}
        self.power = collections.defaultdict(list)
        for r in self.m("SpellPower").records:    # id, spell, difficulty, power, cost, ..., cost % (float), ..., aura
            self.power[r[1]].append((r[3], r[4], f32(r[9]), r[11]))
        self.sla = [r for r in self.m("SkillLineAbility").records if r[1] == SKILL_MONK and r[2] not in SKIP]
        self.spec = collections.defaultdict(list)
        for r in self.m("SpecializationSpells").records:
            if r[1] in SPECS and r[2] not in SKIP:
                self.spec[r[1]].append(r[2])
        self.talents = {r[4]: (r[2], r[3]) for r in self.m("Talent").records if r[8] == CLASS}
        self.dropped = collections.defaultdict(list)
        self.layout = []

    # --- spells ---------------------------------------------------------------------------------------------------
    def port_spells(self):
        stock = {r[0] for r in c406.Dbc(os.path.join(STOCK_DBC, "Spell.dbc")).records}
        ms.ICON_BASE = SPELL_BASE                  # icons stock lacks, in F-004's block (SpellIcon is its own table)
        self.sp = ms.MopSpells(MOP_DBC, STOCK_DBC, self.data, stock, taken_spells() - stock)
        self.sp.next_id = SPELL_BASE
        self.sp.taken_icons = set()
        self.sp.adjust = self.scale_effect
        wanted = {r[2] for r in self.sla} | {s for v in self.spec.values() for s in v} | set(self.talents)
        self.map = self.sp.port(sorted(wanted))
        main_next, self.sp.next_id = self.sp.next_id, SCRIPT_HELPER_BASE    # their helpers apart: the ids below stay put
        self.map = self.sp.port(SCRIPT_SPELLS)
        if self.sp.next_id > SPELL_END:
            sys.exit("the script helpers overran F-004's block (%d)" % self.sp.next_id)
        self.sp.next_id = main_next
        moved = [s for s in SCRIPT_SPELLS + tuple(WEAPON_SCRIPTS) + tuple(s for s, _ in SCRIPTS) + tuple(AP_BONUS)
                 + tuple(TARGET_POSITIONS) if self.map.get(s) != s]
        if moved:
            sys.exit("spells the core scripts name by MoP id got other ids or were left out: %s" % moved)
        self.class_icon = self.sp.icon(CLASS_ICON)
        self.weapon_tooltips()
        for mop, here in self.map.items():
            row = self.sp.rows.get(here)
            if row is None:
                continue
            row["base_level"] = row["spell_level"] = squash(self.level.get(mop))
            self.cost(mop, row)
        for row in self.sp.rows.values():           # helpers too
            for i in (1, 2, 3):
                if row.get(f"effect_misc_value_a_{i}") == MOP_CHI and (
                        row.get(f"effect_{i}") in POWER_EFFECTS or row.get(f"effect_apply_aura_name_{i}") in POWER_AURAS):
                    row[f"effect_misc_value_a_{i}"] = CHI
                    if ("effect", row.get(f"effect_{i}")) in FLAT_POWER or ("aura", row.get(f"effect_apply_aura_name_{i}")) in FLAT_POWER:
                        row[f"effect_base_points_{i}"] = row.get(f"effect_base_points_{i}", 0) * CHI_SCALE
        for k, v in self.sp.dropped.items():
            self.dropped[k].extend(v)

    def scale_effect(self, sid, e, d):
        """mop_spells' hook: SpellEffectScaling amounts at level 80, heals and damage brought to WotLK's size."""
        heal = d["effect"] == 10 or (d["effect"] == 6 and d["apply_aura_name"] in (8, 69))
        if not heal and not (d["effect"] == 2 or (d["effect"] == 6 and d["apply_aura_name"] == 3)):
            return
        d["bonus_multiplier"] = round(d["bonus_multiplier"] * SP_SCALE, 4)
        coef, var = self.effect_scaling.get(e[0], (0.0, 0.0))
        row = self.gt_row.get(self.scaling_class.get(sid, 0))
        if not coef or not row:
            return
        value = coef * row * (HEAL_SCALE if heal else DAMAGE_SCALE)
        # 3.3.5a rolls base + 1..die sides: centred on the value, MoP's variance wide
        d["die_sides"] = max(1, int(round(value * var)))
        d["base_points"] = max(0, int(round(value * (1 - var / 2))) - 1)
        d["real_points_per_level"] = 0.0
        self.scaled.add(sid)

    def weapon_tooltips(self):
        for sid, row in self.sp.rows.items():
            for k in ("spell_desc_enus", "spell_tooltip_enus"):
                text = row.get(k)
                if not text:
                    continue
                if sid in DBC_AMOUNT_TOOLTIPS:
                    text = WEAPON_RANGE.sub(lambda m: "$s1" + (m.group(2) or "") + (m.group(3) or ""), text)
                else:
                    text = WEAPON_RANGE.sub(lambda m: "%g%% weapon damage" % round(float(m.group(1)) * 100, 1), text)
                assert "$<low>" not in text and "$<high>" not in text, (sid, text)
                row[k] = text

    def cost(self, mop, row):
        rows = self.power.get(mop)
        if not rows:
            return
        pick = ([r for r in rows if not r[3]] or [r for r in rows if r[0] == ENERGY] or rows)[0]
        power, amount, pct, _ = pick
        row["power_type"] = CHI if power == MOP_CHI else power
        row["power_cost"] = amount * CHI_SCALE if power == MOP_CHI else amount
        row["power_cost_percentage"] = int(round(pct)) if power == MANA else 0

    def here(self, mop):
        return self.map.get(mop, 0)

    def name(self, mop):
        return self.names.get(mop, str(mop))

    def rank_spells(self, mop, ranks):
        """Rank spells for a passive: the top rank is the ported spell, lower ranks copies with the values split."""
        top = self.here(mop)
        row = self.sp.rows[top]
        out = []
        for k in range(1, ranks):
            r = dict(row)
            r["id"] = self.sp._new_id()
            for i in (1, 2, 3):
                bp = r.get(f"effect_base_points_{i}", 0)
                if r.get(f"effect_{i}") and abs(bp) > 1:
                    v = max(1, int(abs(bp) * k / ranks + 0.5))
                    r[f"effect_base_points_{i}"] = v if bp > 0 else -v
            r["spell_subtext_enus"] = "Rank %d" % k
            self.sp.rows[r["id"]] = r
            out.append(r["id"])
        row["spell_subtext_enus"] = "Rank %d" % ranks
        return out + [top]

    def wrap(self, spell, extra):
        """A talent rank that learns the spell and its helpers (SPELL_EFFECT_LEARN_SPELL, as stock talents do): the core
        learns a talent's learn-spell targets with it and drops them with it."""
        r = dict(self.sp.rows[spell])
        r["id"] = self.sp._new_id()
        for i in (1, 2, 3):
            for k in [k for k in r if k.startswith("effect_") and k.endswith("_%d" % i) and isinstance(r[k], (int, float))]:
                r[k] = 0
        for i, s in enumerate([spell] + extra[:2], 1):
            r[f"effect_{i}"], r[f"effect_trigger_spell_{i}"], r[f"effect_implicit_target_a_{i}"] = 36, s, 1
        if len(extra) > 2:
            self.dropped["helpers past a wrapper's two free effects"].extend(extra[2:])
        self.sp.rows[r["id"]] = r
        return r["id"]

    @staticmethod
    def flat_chi(row, i):
        """An effect giving, taking or raising Chi by a flat amount (in thousandths, see CHI_SCALE)."""
        return row.get(f"effect_misc_value_a_{i}") == CHI and (
            ("effect", row.get(f"effect_{i}")) in FLAT_POWER or ("aura", row.get(f"effect_apply_aura_name_{i}")) in FLAT_POWER)

    def max_ranks(self, mop):
        """A passive splits into as many ranks (up to 5) as its smallest value allows; abilities have one."""
        if not self.passive.get(mop):
            return 1
        row = self.sp.rows[self.here(mop)]
        vals = [abs(row.get(f"effect_base_points_{i}", 0)) // (CHI_SCALE if self.flat_chi(row, i) else 1)
                for i in (1, 2, 3)                                                # MopSpells keeps MoP's values as they are
                if row.get(f"effect_{i}") and row.get(f"effect_base_points_{i}", 0)]    # a value of 1 can't split
        return max(1, min([5] + vals)) if vals else 1

    # --- talents --------------------------------------------------------------------------------------------------
    def trees(self):
        """Talent rows per spec: abilities and MoP talents are 1 point, passives 2-5 ranks; four talents a tier in MoP's
        level order, a tier pulling in a rankable passive (and deepening ranks) when it can't unlock the next one
        (5 points a tier). Hidden helpers (drivers, triggers, "Brewing:" stacks) and second spells of a name are learned
        with the talent they serve (spell_learn_spell) instead of being talents."""
        out, self.tree_spells, self.ranks, self.learn = [], {}, {}, []
        tid = TALENT_BASE
        for spec, (label, skill, tab) in SPECS.items():
            spells = [s for s in self.spec[spec] if s not in DROP_FROM_TREES and self.here(s) in self.sp.rows]
            spells += [s for s in TALENT_TREES[spec] if self.here(s) in self.sp.rows]
            by_name, talents, helpers = {}, [], []
            for s in sorted(spells, key=lambda s: (self.passive.get(s, False), self.level.get(s, 1), s)):
                nm = self.name(s)
                base = re.sub(r"^Brewing: |^Mastery: | Driver.*$| <DND>$|^<DND> ", "", nm)
                if re.search(r"<DND>|Driver|Trigger|^Brewing: ", nm) or base in by_name:
                    helpers.append((s, base))
                else:
                    by_name[base] = s
                    talents.append(s)
            first = next(s for s in talents if not self.passive.get(s))
            for s, base in helpers:
                parent = by_name.get(base) or next((v for k, v in by_name.items() if k in base or base in k), first)
                self.learn.append((parent, s))
            level = lambda s: 15 + 15 * self.talents[s][0] if s in self.talents else self.level.get(s, 1)
            todo = sorted(talents, key=lambda s: (level(s), s))
            cap = {s: self.max_ranks(s) for s in talents}
            ranks = {s: min(2, cap[s]) for s in talents}
            tiers = []
            while todo:
                tier = [todo.pop(0) for _ in range(min(4, len(todo)))]
                need = 5 * (len(tiers) + 1)
                have = lambda: sum(ranks[x] for t in tiers + [tier] for x in t)
                while todo and have() < need:
                    deep = [x for t in tiers + [tier] for x in t if ranks[x] < cap[x]]
                    nxt = next((x for x in todo if cap[x] > 1), None)
                    if deep:
                        ranks[deep[0]] += 1
                    elif nxt is None:
                        break
                    else:                        # make room: a rankable passive takes the tier's last 1-point slot
                        todo.remove(nxt)
                        if len(tier) == 4:
                            todo.insert(0, tier.pop())
                        tier.append(nxt)
                if todo and have() < need:
                    self.dropped["tiers that can't unlock the next (%s)" % label].append(len(tiers) + 1)
                tiers.append(tier)
            spare = POINTS - sum(ranks.values())
            for x in [x for t in tiers for x in t]:
                add = min(cap[x] - ranks[x], max(0, spare))
                ranks[x] += add
                spare -= add
            for t, tier in enumerate(tiers):
                for c, s in enumerate(tier):
                    n = ranks[s]
                    spells_ = self.rank_spells(s, n) if n > 1 else [self.here(s)]
                    self.ranks[s] = spells_
                    extra = [self.here(h) for p, h in self.learn if p == s and self.here(h)]
                    if extra:
                        spells_ = [self.wrap(x, extra) for x in spells_]
                    self.tree_spells[self.here(s)] = skill
                    r = {"id": tid, "spec_id": tab, "tier_id": t, "column_index": c}
                    r.update({f"rank_{i}": (spells_[i - 1] if i <= len(spells_) else 0) for i in range(1, 10)})
                    r.update({f"pre_req_talent_{i}": 0 for i in (1, 2, 3)})
                    r.update({f"pre_req_rank_{i}": 0 for i in (1, 2, 3)})
                    r.update(flags=0, req_spell_id=0, allow_for_pet_flags_1=0, allow_for_pet_flags_2=0)
                    out.append(r)
                    self.layout.append("%s tier %d col %d: %s (%d)" % (label, t + 1, c + 1, self.name(s), n))
                    tid += 1
            self.layout.append("%s: %d points" % (label, sum(ranks.values())))
            for parent, s in self.learn:
                if parent in talents:
                    self.layout.append("%s: %s comes with %s" % (label, self.name(s), self.name(parent)))
        return out

    # --- DBC rows -------------------------------------------------------------------------------------------------
    @staticmethod
    def named(field, en):
        r = {f"{field}_{l}": "" for l in ("enus", "kokr", "frfr", "dede", "zhcn", "zhtw", "eses", "esmx", "ruru", "jajp",
                                          "ptpt", "itit", "unused_1", "unused_2", "unused_3", "unused_4")}
        r[f"{field}_enus"] = en
        r[f"{field}_flags"] = 16712190
        return r

    def class_rows(self):
        r = {"id": CLASS, "class": 0, "power_type": ENERGY, "pet_name_token": "PET"}
        for f in ("name", "name_female", "name_male"):
            r.update(self.named(f, "Monk"))
        r.update(file_name="MONK", spell_class_set=53, flags=0, intro_camera_id=0, req_expansion=2)
        return [r]

    def skill_rows(self):
        out = []
        for label, sid, _ in SPECS.values():
            r = {"id": sid, "category": 7, "cost": 0}
            r.update(self.named("name", label))
            r.update(self.named("desc", ""))
            r["icon_id"] = self.class_icon      # spec icons aren't fetched yet: the class icon on every tab
            r.update(self.named("verb", ""))
            r["can_link"] = 0
            out.append(r)
        return out

    @staticmethod
    def sla_row(i, skill, spell, acquire):
        return {"id": i, "skill_line": skill, "spell_id": spell, "required_races": 0, "required_classes": MASK,
                "excluded_races": 0, "excluded_classes": 0, "min_skill_value": 0, "spell_parent_id": 0,
                "acquire_method": acquire, "skill_grey_level": 0, "skill_yellow_level": 0, "character_points_1": 0,
                "character_points_2": 0}

    def in_trees(self):
        return set(self.tree_spells) | {s for v in self.ranks.values() for s in v} | {self.here(s) for _, s in self.learn}

    @staticmethod
    def class_skill(mop):
        return SPECS[CLASS_SPEC.get(mop, 269)][1]

    def sla_rows(self):
        out, n, tree = [], 0, self.in_trees()
        for r in sorted(self.sla, key=lambda r: r[0]):
            s = self.here(r[2])
            if not s or s not in self.sp.rows or s in tree:
                continue
            # MoP's acquire method 0 rows are helpers it never teaches (Dizzying Haze's debuff, Chi Wave's bolts...)
            start = (r[7] == 2 and squash(self.level.get(r[2])) <= 1) or s in self.class_helpers
            out.append(self.sla_row(SLA_BASE + n, self.class_skill(r[2]), s, 2 if start else 0))
            n += 1
        for mop in CLASS_EXTRA:
            if self.here(mop) in self.sp.rows:
                out.append(self.sla_row(SLA_BASE + n, self.class_skill(mop), self.here(mop), 2))
                n += 1
        for mop, spells in sorted(self.ranks.items()):
            for s in spells:
                out.append(self.sla_row(SLA_BASE + n, self.tree_spells[self.here(mop)], s, 0))
                n += 1
        return out

    def srci_rows(self):
        return [{"id": SRCI_BASE + n, "skill_id": skill, "race_mask": 0, "class_mask": MASK, "flags": 0x410,
                 "min_level": 0, "skill_tier_id": 0, "skill_cost_id": 0}
                for n, skill in enumerate(v[1] for v in SPECS.values())]

    def tab_rows(self):
        out = []
        for order, (label, skill, tab) in enumerate(SPECS.values()):
            r = {"id": tab}
            r.update(self.named("name", label))
            r.update(spell_icon=self.class_icon, race_mask=0, class_mask=MASK, creature_family=0, order_index=order,
                     background_file="Monk" + label)
            out.append(r)
        return out

    # --- world SQL ------------------------------------------------------------------------------------------------
    def trainer_sql(self):
        return ("DELETE FROM `trainer_spell` WHERE `TrainerId` = @MonkTrainerID;\n"
                "INSERT INTO `trainer_spell` (`TrainerId`, `SpellId`, `MoneyCost`, `ReqSkillLine`, `ReqSkillRank`, `ReqLevel`) VALUES\n"
                + self.trainer_body + "\n")

    def trainer_rows(self):
        """The trainer's list; its hidden helpers (drivers) are instead known from the start, with the class line."""
        rows, tree = [], self.in_trees()
        for r in sorted(self.sla, key=lambda r: r[0]):
            s = self.here(r[2])
            if not s or s not in self.sp.rows or s in tree or r[7] != 2:
                continue
            lvl = squash(self.level.get(r[2]))
            if lvl > 1:                         # level 1 ones are known from the start (acquire method 2)
                rows.append((s, lvl, self.sp.rows[s]["spell_name_enus"], r[2]))
        rows.sort(key=lambda r: (r[1], r[0]))
        for r in [r for r in rows if re.search(r"<DND>|Driver|Trigger", r[2])]:
            rows.remove(r)                    # drivers: known from the start, not trained
            self.class_helpers.add(r[0])
        self.trainer_body = "\n".join("(@MonkTrainerID, %d, %d, 0, 0, %d)%s -- %s" % (s, lvl * lvl * 10, lvl, ";" if i == len(rows) - 1
                                                                          else ",", n) for i, (s, lvl, n, _) in enumerate(rows))

    # --- output ---------------------------------------------------------------------------------------------------
    def run(self, out_dir):
        self.port_spells()
        talents = self.trees()
        self.class_helpers = set()
        self.trainer_rows()
        files = {"chrclasses": insert("chrclasses", self.class_rows()),
                 "skillline": insert("skillline", self.skill_rows()),
                 "skilllineability": insert("skilllineability", self.sla_rows()),
                 "skillraceclassinfo": insert("skillraceclassinfo", self.srci_rows()),
                 "talenttab": insert("talenttab", self.tab_rows()),
                 "talent": insert("talent", talents)}
        files["spellshapeshiftform"] = "".join(
            "UPDATE `spellshapeshiftform` SET `name_enus` = '%s', `creature_type_1` = 7, `creature_type_2` = -1 WHERE `id` = %d;\n"
            % (name, form) for form, name in sorted(STANCE_FORMS.items()))
        if self.sp.next_id > SPELL_END:
            sys.exit("more spells than F-004's block holds (%d)" % self.sp.next_id)
        head = ("-- [F-004] monk: {t}, generated from MoP 5.4.8's client data by tools/races/monk_class_port.py.\n"
                "-- Regenerate it with the tool rather than editing it here.\n\n")
        for t, body in files.items():
            self.write(out_dir, os.path.join("dbc", f"[{TAG}]_{t}.sql"), head.format(t=t) + body)
        for name, sql in self.sp.files(f"[{TAG}]_", "Monk spells from MoP 5.4.8 (tools/races/monk_class_port.py "
                                                    "through mop_spells.py), English text from wago.tools").items():
            self.write(out_dir, os.path.join("dbc", name), sql)
        self.write(out_dir, os.path.join("sql", "db-world", "base", f"[{TAG}]_monk_spells.sql"),
                   head.format(t="the Monk trainer's list (class abilities MoP gives at a level; tree abilities are "
                                 "talents)")
                   + self.trainer_sql())
        self.write(out_dir, os.path.join("sql", "db-world", "base", f"[{TAG}]_monk_spell_scripts.sql"),
                   head.format(t="spell script bindings for the core's Custom/spell_monk.cpp and attack power "
                                 "coefficients")
                   + self.script_sql())
        with open(os.path.join(out_dir, "talents.txt"), "w", encoding="utf8", newline="\n") as f:
            f.write("# tree, tier, column: talent (ranks), generated by monk_class_port.py\n" + "\n".join(self.layout) + "\n")
        with open(os.path.join(out_dir, "wi_assets.txt"), "w", encoding="utf8", newline="\n") as f:
            # icons the ported spells and the class button use; tools/models/mop_assets.py fetches the ones the client lacks
            f.write("\n".join(self.sp.icon_files() + ["INTERFACE\\ICONS\\ClassIcon_Monk"]) + "\n")
        for k, v in sorted(self.dropped.items()):
            print("%d %s: %s" % (len(v), k, " ".join(map(str, v[:15]))))

    def script_sql(self):
        part = self.sp.rows[self.map[STAGGER_STANCE]]["effect_trigger_spell_3"]
        assert self.sp.rows[part]["effect_apply_aura_name_1"] == 69, part      # the stance's physical absorb
        names = [(self.map[s], "spell_monk_scaling") for s in self.scaled - set(WEAPON_SCRIPTS)]
        names += list(WEAPON_SCRIPTS.items()) + SCRIPTS + [(part, "spell_monk_stagger")]
        names += [(s, "spell_monk_chi_spender") for s, r in self.sp.rows.items() if r.get("power_type") == CHI and r.get("power_cost", 0) > 0]
        names = sorted(set(names))
        out = ["DELETE FROM `spell_script_names` WHERE `spell_id` IN (%s);" % ", ".join(str(s) for s in sorted({s for s, _ in names})),
               "INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES"]
        out += ["(%d, '%s')%s" % (s, n, ";" if i == len(names) - 1 else ",") for i, (s, n) in enumerate(names)]
        bonus = [{"entry": s, "direct_bonus": self.sp.rows[s].get("effect_bonus_multiplier_1", 0.0),
                  "dot_bonus": self.sp.rows[s].get("effect_bonus_multiplier_1", 0.0), "ap_bonus": ap,
                  "ap_dot_bonus": ap_dot, "comments": "Monk - " + self.sp.rows[s]["spell_name_enus"]}
                 for s, (ap, ap_dot) in sorted(AP_BONUS.items())]
        pos = [{"ID": s, "EffectIndex": 0, "MapID": m, "PositionX": x, "PositionY": y, "PositionZ": z, "Orientation": o,
                "VerifiedBuild": 0} for s, (m, x, y, z, o) in sorted(TARGET_POSITIONS.items())]
        return ("\n".join(out) + "\n\n" + insert("spell_bonus_data", bonus, key="entry") + "\n"
                + insert("spell_target_position", pos, key="ID"))

    @staticmethod
    def write(out_dir, rel, text):
        path = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf8", newline="\n").write(text.replace("\r\n", "\n"))   # wago text has CRLFs
        print(path, text.count("INSERT INTO"), "inserts")


if __name__ == "__main__":
    assert squash(1) == 1 and squash(10) == 10 and squash(90) == 80 and squash(22) == 21
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="D:/wow-scratch/wi/db2")
    ap.add_argument("--out", default=os.path.join(MODPAKS, "F-004_monk"))
    a = ap.parse_args()
    Port(a.data).run(a.out)
