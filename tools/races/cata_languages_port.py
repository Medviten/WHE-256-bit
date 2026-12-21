#!/usr/bin/env python3
"""Cataclysm's and retail's languages (F-151_cata-languages), from the 4.0.6a client DBCs and retail's DB2 tables.

  python -I cata_languages_port.py MODPAK_DIR [--retail DIR] [--cata DIR] [--stock DIR] [--base-dbc DIR]
                                   [--dbctool-meta DIR]

--retail holds wago.tools' CSV exports of Languages and LanguageWords (https://wago.tools/db2/Languages/csv).
Writes, keeping Cataclysm's and retail's ids:
- Languages 39 Gilnean and 40 Goblin, retail's player languages (RETAIL) and its NPC ones (NPC_LANGUAGES), and their
  LanguageWords (what the client turns speech it doesn't know into). DBCTool had no LanguageWords meta, so the baseline
  dump lacks the table: the file creates it and writes stock's words too, since the whole table is exported.
  --dbctool-meta writes the meta
- the language skills, their SkillLineAbility rows (the language spells, learnt with the skill) and SkillRaceClassInfo
  rows. The races that speak a language start with it (playercreateinfo_skills, also given at login to characters made
  before); any race of Cataclysm's rows, or any race at all for retail's languages, can be taught it with .learn
- the language spells: Cataclysm's rows, and copies of Gilnean's for retail's (they differ in id, name and language)
- KIN: retail's allied races start with their kin's stock language
A race whose modpak isn't built has a mask of 0, which would mean every race, so its rows are skipped.

AzerothCore's languages are a table in the core: patches/core/cata-languages.patch adds them."""
import argparse, csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cata406_dbc_port as c406  # noqa: E402
import cata_archaeology_port as arch  # noqa: E402
from cata_items import sql_value  # noqa: E402

TAG = "F-151"
LANGUAGES = {39: (791, "Worgen"), 40: (792, "Goblin")}   # language -> (skill, race that speaks it)
OTHER_RACES = {965: 2047, 963: 2098943}                   # Cataclysm's "can be taught" rows: races 1-11 (+ Worgen)
# retail language -> (skill, SkillLineAbility, spell, SkillRaceClassInfo, name, races that start with it). Retail lets
# Furbolg and Earthen be learnt in game only, so no race starts with them
RETAIL = {
    42: (905, 25279, 108127, 1134, "Pandaren", ["AlliancePandaren", "HordePandaren"]),
    181: (2464, 38675, 262439, 2078, "Shalassian", ["Nightborne"]),
    285: (2776, 43242, 316614, 2362, "Vulpera", ["Vulpera"]),
    303: (2855, 48171, 400307, 2444, "Furbolg", []),
    304: (2884, 49111, 421782, 2471, "Earthen", []),
    309: (2987, 57177, 1282215, 2537, "Hara'ni", ["AllianceHaranir", "HordeHaranir"]),
}
# no skill: Alliance and Horde Pandaren and the Alliance's Thalassian (retail gives them to nobody any more), Sprite,
# Shath'Yar, Nerglish, Moonkin, Nerubian, Tongues of Sanctuary. Left out: the Zereth Mortis ciphers (retail draws
# them as pictures) and the internal ones
NPC_LANGUAGES = [43, 44, 168, 178, 179, 180, 182, 307, 308]
# retail draws these as glyphs and has no words for them, which would leave the chat line empty: they get copies of
# the Basic Cypher's (288: dots, colons and o's), under ids above retail's
GLYPHS, GLYPH_WORDS, GLYPH_WORD_ID = [303, 304], 288, 10001
# stock skill -> (its name, SkillLineAbility, speakers' and "can be taught" SkillRaceClassInfo rows, retail's races).
# A race may only be in one of the two rows: the server takes the first that matches. Draconic's and Titan's one row
# already covers every race
KIN = {
    111: ("Dwarven", 594, 44, 45, ["DarkIronDwarf"]),
    115: ("Taurahe", 598, 50, 51, ["HighmountainTauren"]),
    137: ("Thalassian", 727, 882, 91, ["VoidElf"]),
    138: ("Draconic", None, None, None, ["AllianceDracthyr", "HordeDracthyr"]),
    140: ("Titan", None, None, None, ["AllianceEarthen", "HordeEarthen"]),
    313: ("Gnomish", 4246, 46, 47, ["Mechagnome"]),
    315: ("Troll", 4247, 52, 53, ["ZandalariTroll"]),
    759: ("Draenei", 14260, 875, 876, ["LightforgedDraenei"]),
}


def guarded(table, cols, values, race, comment):
    """INSERT ... SELECT that only runs when the race's modpak set its mask."""
    return "-- %s\nINSERT INTO `%s` (%s)\nSELECT %s FROM DUAL WHERE @%sMask <> 0 OR @%sMask_2 <> 0;\n" % (
        comment, table, ", ".join("`%s`" % c for c in cols), ", ".join(values), race, race)


def masks(races):
    """The race-mask words of the races: 1-64 and 65-128."""
    return [" | ".join("@%sMask%s" % (r, w) for r in races) for w in ("", "_2")]


def speaks(skill, name, races):
    """playercreateinfo_skills: the races start with the language."""
    lo, hi = masks(races)
    return ("-- %s start with %s\nINSERT INTO `playercreateinfo_skills` (`raceMask`, `raceMask_2`, `classMask`, `skill`, "
            "`rank`, `comment`)\nSELECT %s, %s, 0, %d, 0, %s FROM DUAL WHERE (%s) <> 0 OR (%s) <> 0;\n" % (
                " and ".join(races), name, lo, hi, skill, sql_value("Language: " + name), lo, hi))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modpak")
    p.add_argument("--retail", default=r"D:\wow-scratch\retail-lang")
    p.add_argument("--cata", default=arch.CATA_DBC)
    p.add_argument("--stock", default=arch.STOCK_DBC)
    p.add_argument("--base-dbc", default=arch.BASE_DBC)
    p.add_argument("--dbctool-meta")
    a = p.parse_args()
    port = arch.Port(a)
    port.tag = TAG
    c, insert = port.c, arch.insert
    skills = [s for s, _ in LANGUAGES.values()]

    def retail(table):
        with open(os.path.join(a.retail, table + ".csv"), encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    lang = c("Languages")
    names = {int(r["ID"]): r["Name_lang"] for r in retail("Languages")}
    new_langs = sorted(list(RETAIL) + NPC_LANGUAGES)
    port.free("Languages", list(LANGUAGES) + new_langs, "languages")
    port.write("languages", insert("languages", ["id", "name_enus", "name_flags"],
                                   [[i, lang.s(lang.get(i)[1]), arch.LOC_FLAGS] for i in LANGUAGES]
                                   + [[i, names[i], arch.LOC_FLAGS] for i in new_langs],
                                   "Gilnean, Goblin and retail's"))
    words, stock_words = c("LanguageWords"), arch.dbc(a.stock, "LanguageWords")
    new = [r for r in words.records if r[1] in LANGUAGES]
    retail_words = [[int(r["ID"]), int(r["LanguageID"]), r["Word"]] for r in retail("LanguageWords")]
    glyphs = [w for _, l, w in retail_words if l == GLYPH_WORDS]
    ported = [r for r in retail_words if r[1] in new_langs]
    ported += [[GLYPH_WORD_ID + n, l, w] for n, (l, w) in enumerate((l, w) for l in GLYPHS for w in glyphs)]
    silent = set(new_langs) - {r[1] for r in ported}
    if silent:
        raise SystemExit("languages without words, their speech would show empty: %s" % sorted(silent))
    rows = ([[r[0], r[1], stock_words.s(r[2])] for r in stock_words.records] + [[r[0], r[1], words.s(r[2])] for r in new]
            + ported)
    if len({r[0] for r in rows}) != len(rows):
        raise SystemExit("LanguageWords: an id is used twice")
    port.write("languagewords", "-- LanguageWords.dbc: the baseline dump has no table for it, so stock's words come too\n"
               "CREATE TABLE IF NOT EXISTS `languagewords` (`id` INT UNSIGNED DEFAULT 0, `language_id` INT UNSIGNED "
               "DEFAULT 0, `word` TEXT, PRIMARY KEY(`id`));\n"
               + insert("languagewords", ["id", "language_id", "word"], rows,
                        "%d stock words, %d Gilnean and Goblin, %d retail" % (len(stock_words.records), len(new),
                                                                              len(ported))))
    if a.dbctool_meta:
        meta = {"file": "LanguageWords.dbc", "primaryKeys": ["id"], "sortOrder": [{"name": "id", "direction": "ASC"}],
                "fields": [{"name": "id", "type": "uint32"}, {"name": "language_id", "type": "uint32"},
                           {"name": "word", "type": "string"}], "tableName": "languagewords"}
        import json
        with open(os.path.join(a.dbctool_meta, "languagewords.meta.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(meta, f, indent=2)
            f.write("\n")

    sla = [r for r in c("SkillLineAbility").records if r[1] in skills]
    spells = [r[2] for r in sla]
    new_skills = [r[0] for r in RETAIL.values()]
    port.free("SkillLine", skills + new_skills, "languages")
    port.free("SkillLineAbility", [r[0] for r in sla] + [r[1] for r in RETAIL.values()], "languages")
    port.free("Spell", spells + [r[2] for r in RETAIL.values()], "language spells")
    ns = argparse.Namespace(effect_name=[], no_sound=[], sound_map=[], sound_ext=None,
                            skip_kit=list(arch.dbc(a.stock, "SpellVisualKit").rows), skip_visual=[])
    sp = c406.Port(a.cata, a.stock, ns)
    sp.spells(spells)
    cols = {k: v for k, (v, _) in sp.out["spell"].items()}
    sl = c("SkillLine")
    icon = port.icons({v["spell_icon_id"] for v in cols.values()} | {sl.get(s)[5] for s in skills})
    for v in cols.values():
        v["spell_icon_id"] = icon.get(v["spell_icon_id"], 0)
    for lid, (_, _, spell, _, name, _) in RETAIL.items():
        new_name = "Language " + name
        sp.out["spell"][spell] = (dict(cols[69270], id=spell, spell_name_enus=new_name, effect_misc_value_a_1=lid),
                                  "%s (retail's id, a copy of Language Gilnean)" % new_name)
    sp.write(os.path.join(a.modpak, "dbc"), "[%s]_cata" % TAG, "for F-151 by cata_languages_port.py")
    port.write("skillline", insert(
        "skillline", ["id", "category", "cost", "name_enus", "name_flags", "desc_flags", "icon_id", "verb_flags",
                      "can_link"],
        [[s, sl.get(s)[1], 0, sl.s(sl.get(s)[3]), arch.LOC_FLAGS, arch.LOC_FLAGS, icon[sl.get(s)[5]],
          arch.LOC_FLAGS, sl.get(s)[7]] for s in skills]
        + [[r[0], 10, 0, "Language: " + r[4], arch.LOC_FLAGS, arch.LOC_FLAGS, icon[sl.get(791)[5]], arch.LOC_FLAGS, 0]
           for r in RETAIL.values()], "the language skills"))

    # SkillLineAbility: no race limits (Cataclysm has one on Goblin, retail on most): who has the skill gets the spell,
    # and the client needs the row to match the race before it lets a taught character speak
    sla_cols = ["id", "skill_line", "spell_id", "min_skill_value", "acquire_method"]
    out = [insert("skilllineability", sla_cols, [[r[0], r[1], r[2], 1, 2] for r in sla]
                  + [[r[1], r[0], r[2], 1, 2] for r in RETAIL.values()], "the language spells come with the skills")]
    for skill, (name, ability, _, _, races) in KIN.items():
        if ability:
            lo, hi = masks(races)
            out.append("-- %s: %s\nUPDATE `skilllineability` SET `required_races` = `required_races` | %s,\n"
                       "    `required_races_2` = `required_races_2` | %s WHERE `id` = %d;\n" % (
                           name, ", ".join(races), lo, hi, ability))
    port.write("skilllineability", "\n".join(out))

    # SkillRaceClassInfo: the speaking race's row, then Cataclysm's "can be taught" rows for races 1-11 (+ Worgen).
    # Those have skill tier 21 in Cataclysm, but the server gives no skill for a tiered row without a rank, so .learn
    # did nothing: tier 0 gives 300 as the speakers' rows do. Retail's languages get one row for every race
    srci = [r for r in c("SkillRaceClassInfo").records if r[1] in skills]
    port.free("SkillRaceClassInfo", [r[0] for r in srci] + [r[3] for r in RETAIL.values()], "languages")
    src_cols = ["id", "skill_id", "race_mask", "race_mask_2", "race_mask_3", "race_mask_4", "class_mask", "flags",
                "min_level", "skill_tier_id", "skill_cost_id"]
    out = ["DELETE FROM `skillraceclassinfo` WHERE `id` IN %s;\n" % arch.in_list(r[0] for r in srci)]
    for r in srci:
        tail = [str(arch.ALL_CLASSES), str(r[4]), str(r[6]), "0", str(r[8])]
        if r[0] in OTHER_RACES:
            out.append("-- races that can be taught it\nINSERT INTO `skillraceclassinfo` (%s) VALUES\n  (%s);\n" % (
                ", ".join("`%s`" % x for x in src_cols),
                ", ".join([str(r[0]), str(r[1]), str(OTHER_RACES[r[0]]), "0", "0", "0"] + tail)))
        else:
            race = [race for s, race in LANGUAGES.values() if s == r[1]][0]
            out.append(guarded("skillraceclassinfo", src_cols, [str(r[0]), str(r[1]), "@%sMask" % race,
                                                                "@%sMask_2" % race, "0", "0"] + tail,
                               race, "%s characters speak it" % race))
    out.append(insert("skillraceclassinfo", src_cols, [[r[3], r[0], 0, 0, 0, 0, arch.ALL_CLASSES, 128, 0, 0, 0]
                                                       for r in RETAIL.values()], "retail's languages, any race"))
    for skill, (name, _, speakers, taught, races) in KIN.items():
        if speakers:
            lo, hi = masks(races)
            out.append("-- %s: %s speak it\nUPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | %s,\n"
                       "    `race_mask_2` = `race_mask_2` | %s WHERE `id` = %d;\nUPDATE `skillraceclassinfo` SET "
                       "`race_mask` = `race_mask` & ~(%s),\n    `race_mask_2` = `race_mask_2` & ~(%s) WHERE `id` = %d;\n"
                       % (name, ", ".join(races), lo, hi, speakers, lo, hi, taught))
    port.write("skillraceclassinfo", "\n".join(out))

    # stock's own rows for the KIN skills stay, so only rows with this file's masks go
    out = ["DELETE FROM `playercreateinfo_skills` WHERE `classMask` = 0 AND `skill` IN %s;\n"
           % arch.in_list(skills + new_skills)]
    out += [speaks(skill, lang.s(lang.get(lid)[1]), [race]) for lid, (skill, race) in LANGUAGES.items()]
    out += [speaks(r[0], r[4], r[5]) for r in RETAIL.values() if r[5]]
    for skill, (name, _, _, _, races) in KIN.items():
        lo, hi = masks(races)
        out.append("DELETE FROM `playercreateinfo_skills` WHERE `classMask` = 0 AND `skill` = %d AND `raceMask` = (%s) "
                   "AND `raceMask_2` = (%s);\n%s" % (skill, lo, hi, speaks(skill, name, races)))
    port.write("playercreateinfo_skills", "\n".join(out), os.path.join("sql", "db-world", "base"))
    port.save(a.modpak)


if __name__ == "__main__":
    main()
