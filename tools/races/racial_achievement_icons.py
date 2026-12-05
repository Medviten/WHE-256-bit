#!/usr/bin/env python3
"""Icons for the races' "Realm First! Level 80 <race>" achievements, which mostly share a placeholder.

  python -I -X utf8 racial_achievement_icons.py BUILT_DBC_DIR [--common D:/GitHub/WHE-common] [--version 12.1.5.70961]

BUILT_DBC_DIR is a realm's built DBFilesClient (e.g. the client's Data/patch-WHE.256-bit.MPQ/DBFilesClient after
deploy-dbc.sh): its Achievement, SkillLine, SkillLineAbility, Spell and SpellIcon tell which race each achievement is
for and which spells are that race's racials. Only achievements whose icon is a placeholder change: stock's generic
level-80 icon (3323) or the Goblin and Worgen heads on other races (the Goblin's and Worgen's own keep theirs). In
order:
- retail's own achievement icon for the race: the allied races' achievement_alliedrace_* and the Pandaren's
- else the race's first active racial spell (its "Racial - <race>" skill line's spells) with an icon of its own
- else the first icon the race's own modpak adds (CoA-era races teach their racials server-side, so their skill lines
  have no spells in the client's DBCs)

Writes, into each race's modpak, dbc/[TAG]_achievement_icon.sql: an UPDATE of its achievement's spell_icon (after its
own [BASE,...]_achievement.sql, which sorts first) and the SpellIcon rows of retail icons the client lacks (WHE's
convention: retail's file id as the row id); their BLPs go into WHE-common's patch-A.MPQ/Interface/Icons."""
import argparse, collections, glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
import cata406_dbc_port as c406  # noqa: E402
from retail_fetch import API, get  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODPAKS = os.path.join(HERE, "..", "..", "modpaks")
LISTFILE = "D:/wow-scratch/listfile/community-listfile.csv"
PLACEHOLDERS = {3323, 463874, 463876}       # generic level 80; Goblin and Worgen heads
KEEP = {"Goblin", "Worgen"}                 # the heads are theirs
RETAIL = {"Kul Tiran": "achievement_alliedrace_kultiranhuman", "Void Elf": "achievement_alliedrace_voidelf",
          "Lightforged Draenei": "achievement_alliedrace_lightforgeddraenei",
          "Mechagnome": "achievement_alliedrace_mechagnome", "Mag'har": "achievement_alliedrace_magharorc",
          "Dark Iron Dwarf": "achievement_alliedrace_darkirondwarf",
          "Zandalari Troll": "achievement_alliedrace_zandalaritroll", "Vulpera": "achievement_alliedrace_vulpera",
          "Highmountain Tauren": "achievement_alliedrace_highmountaintauren",
          "Nightborne": "achievement_alliedrace_nightborne",
          "Pandaren (Horde)": "achievement_character_pandaren_female",
          "Pandaren (Alliance)": "achievement_character_pandaren_female"}
# races with no racial spells anywhere (cosmetic races): an icon named after the race (stock's or retail's)
BY_NAME = {"Slime Giant": "inv_misc_slime_01", "Arakkoa": "inv_staff_2h_arakkoa_c_01",
           "Quillboar": "inv_misc_head_quillboar_01", "Demon": "inv_misc_demonsoul",
           "Satyr": "trade_archaeology_bloodysatyrscepter", "Beholder": "inv_beholderwarlock",
           "Shivan": "achievement_shivan", "Kyrian": "ui_sigil_kyrian", "Venthyr": "ui_sigil_venthyr",
           "Cultist": "spell_shadow_ritualofsacrifice", "Man'ari": "spell_shadow_summonfelguard",
           "Haranir": "inv_12_haranir_ability_onewithnature", "Skyborne": "ability_druid_flightform",
           "Fungarian": "inv_fungarian_green", "Drakonid": "inv_drakonidpet", "Drakkin": "inv_misc_head_dragon_red"}
# Spell.dbc (3.3.5a): Attributes, SpellIconID, SpellName_enUS
ATTRIBUTES, ICON, NAME = 4, 133, 136


def norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def variables():
    """@name -> number from config.sql and the modpaks' variables.sql."""
    out = {}
    for p in [os.path.join(MODPAKS, "config.sql")] + glob.glob(os.path.join(MODPAKS, "*", "variables.sql")):
        for k, v in re.findall(r"SET @(\w+)\s*=\s*'?(\d+)'?;", open(p, encoding="utf-8", errors="replace").read()):
            out.setdefault(k, int(v))
    return out


def owners(var):
    """achievement id -> (modpak, the variable or literal its achievement SQL inserts it as)."""
    out = {}
    for p in glob.glob(os.path.join(MODPAKS, "*", "dbc", "*achievement.sql")):
        mod = os.path.basename(os.path.dirname(os.path.dirname(p)))
        text = open(p, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"INSERT INTO `achievement`\s*\([^)]*\)\s*VALUES\s*(.*?);", text, re.S):
            for first in re.findall(r"^\((@?\w+),", m.group(1), re.M):
                aid = var.get(first[1:]) if first.startswith("@") else int(first) if first.isdigit() else None
                if aid is not None:
                    out[aid] = (mod, first)
    return out


def modpak_icons(mod, var):
    """SpellIcon ids a modpak's dbc SQL adds, in order."""
    out = []
    for p in sorted(glob.glob(os.path.join(MODPAKS, mod, "dbc", "*spellicon.sql"))):
        text = open(p, encoding="utf-8", errors="replace").read()
        for first in re.findall(r"^\((@?\w+),", text, re.M):
            i = var.get(first[1:]) if first.startswith("@") else int(first) if first.isdigit() else None
            if i and i not in out:
                out.append(i)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("built")
    p.add_argument("--common", default="D:/GitHub/WHE-common")
    p.add_argument("--version", default="12.1.5.70961")
    a = p.parse_args()
    dbc = lambda n: c406.Dbc(os.path.join(a.built, n + ".dbc"))
    ach, sl, sla, sp, si = dbc("Achievement"), dbc("SkillLine"), dbc("SkillLineAbility"), dbc("Spell"), dbc("SpellIcon")
    have_icons = {r[0] for r in si.records}
    icon_name = {r[0]: re.split(r"[\\/]", si.s(r[1]))[-1] for r in si.records}
    skills = collections.defaultdict(list)
    for r in sl.records:
        m = r[1] == 9 and (re.match(r"Racial - (.+)$", sl.s(r[3])) or re.match(r"(.+?) Racial$", sl.s(r[3])))
        if m:
            skills[norm(m.group(1))].append(r[0])
    spells = {r[0]: r for r in sp.records}
    abilities = collections.defaultdict(list)
    for r in sla.records:
        abilities[r[1]].append(r[2])
    file_of = {}
    for line in open(LISTFILE, encoding="utf-8", errors="replace"):
        fid, _, path = line.rstrip("\n").partition(";")
        if fid.isdigit() and path.startswith("interface/icons/") and path.endswith(".blp"):
            file_of[os.path.basename(path)[:-4]] = int(fid)
    var = variables()
    owner = owners(var)
    stock_of = {n.lower(): i for i, n in icon_name.items()}

    def named(n):
        """(SpellIcon id, new row or None) of an icon by name: the client's own row, else retail's file id."""
        if n.lower() in stock_of:
            return stock_of[n.lower()], None
        if n not in file_of:
            sys.exit("icon %s: neither the client nor the listfile has it" % n)
        return file_of[n], (None if file_of[n] in have_icons else (file_of[n], n))

    out = collections.defaultdict(list)          # modpak -> (achievement id, variable, race, icon, how, new icon row)
    report = collections.Counter()
    for r in ach.records:
        name = ach.s(r[4])
        m = re.match(r"Realm First! Level 80 (.+)$", name)
        icon = r[42]
        if not m or icon not in PLACEHOLDERS:
            continue
        race = m.group(1).strip()
        if race in KEEP:
            continue
        if r[0] not in owner:
            report["no modpak defines it"] += 1
            print("skipped %d %s: no modpak's achievement SQL inserts it" % (r[0], race))
            continue
        mod, ref = owner[r[0]]
        new, how, row = None, None, None
        if race in RETAIL:
            (new, row), how = named(RETAIL[race]), "retail " + RETAIL[race]
        if new is None:
            k = norm(re.sub(r"\s*\(.*\)", "", race))
            sids = skills.get(k) or [v for n_, vs in skills.items() if n_.startswith(k) or k.startswith(n_) for v in vs]
            cands = [s for sid in sids for s in abilities.get(sid, []) if s in spells and spells[s][ICON] > 1]
            active = [s for s in cands if not spells[s][ATTRIBUTES] & 0x40]
            if cands:
                s = (active or cands)[0]
                new, how = spells[s][ICON], "racial %s (%s)" % (sp.s(spells[s][NAME]), icon_name.get(spells[s][ICON]))
        if new is None:
            own = [i for i in modpak_icons(mod, var) if i in have_icons and i not in PLACEHOLDERS]
            if own:
                new, how = own[0], "its modpak's first icon (%s)" % icon_name.get(own[0])
        if new is None and race in BY_NAME:
            (new, row), how = named(BY_NAME[race]), "named after the race: " + BY_NAME[race]
        if new is None:
            report["nothing found (kept)"] += 1
            print("kept %d %s: no racial icon found" % (r[0], race))
            continue
        out[mod].append((r[0], ref, race, new, how, row))
        report[how.split()[0]] += 1

    dest = os.path.join(a.common, "patch-A.MPQ", "Interface", "Icons")
    for mod, items in sorted(out.items()):
        tag = re.match(r"(F-\d+)", mod).group(1)
        lines = ["-- Generated by tools/races/racial_achievement_icons.py: change the script, not this file.\n"]
        for aid, ref, race, new, how, row in items:
            if row:
                path = os.path.join(dest, row[1] + ".blp")
                if not os.path.exists(path):
                    data = get("%s/casc/%d?download&version=%s" % (API, row[0], a.version))
                    if not data or data[:4] != b"BLP2":
                        sys.exit("icon %d %s: no BLP" % row)
                    open(path, "wb").write(data)
                lines.append("\n-- %s (retail's icon)\nDELETE FROM `spellicon` WHERE `id` = %d;\n"
                             "INSERT INTO `spellicon` (`id`, `name`) VALUES (%d, 'Interface\\\\Icons\\\\%s');\n"
                             % (row[1], row[0], row[0], row[1]))
            lines.append("\n-- Realm First! Level 80 %s: %s\nUPDATE `achievement` SET `spell_icon` = %d WHERE `id` = %s;\n"
                         % (race, how, new, ref))
        with open(os.path.join(MODPAKS, mod, "dbc", "[%s]_achievement_icon.sql" % tag), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write("".join(lines))
        for aid, ref, race, new, how, row in items:
            print("%-30s %5d %-22s -> %d %s" % (mod, aid, race, new, how))
    print(dict(report))


if __name__ == "__main__":
    assert norm("Mag'har Orc") == "magharorc"
    main()
