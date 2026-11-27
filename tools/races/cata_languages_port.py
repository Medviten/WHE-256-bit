#!/usr/bin/env python3
"""Cataclysm's Gilnean and Goblin languages (F-151_cata-languages), from the 4.0.6a client DBCs.

  python -I cata_languages_port.py MODPAK_DIR [--cata DIR] [--stock DIR] [--base-dbc DIR] [--dbctool-meta DIR]

Writes, keeping Cataclysm's (and retail's) ids:
- Languages 39 Gilnean and 40 Goblin, and their LanguageWords (what the client turns speech it doesn't know into).
  DBCTool had no LanguageWords meta, so the baseline dump lacks the table: the file creates it and writes stock's
  words too, since the whole table is exported. --dbctool-meta writes the meta
- skills 791 Language: Gilnean and 792 Language: Goblin, their SkillLineAbility rows (the language spells 69270 and
  69269, learnt with the skill) and SkillRaceClassInfo rows: Worgen and Goblins speak them from the start
  (playercreateinfo_skills), the other Cataclysm races can be taught them (as Cataclysm's rows allow)
- the language spells and their icons (cata_archaeology_port.py's icon mapping)
Rows for a race whose modpak isn't built are skipped: a race mask of 0 would mean every race.

AzerothCore's languages are a table in the core: patches/core/cata-languages.patch adds the two."""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cata406_dbc_port as c406  # noqa: E402
import cata_archaeology_port as arch  # noqa: E402
from cata_items import sql_value  # noqa: E402

TAG = "F-151"
LANGUAGES = {39: (791, "Worgen"), 40: (792, "Goblin")}   # language -> (skill, race that speaks it)
OTHER_RACES = {965: 2047, 963: 2098943}                   # Cataclysm's "can be taught" rows: races 1-11 (+ Worgen)


def guarded(table, cols, values, race, comment):
    """INSERT ... SELECT that only runs when the race's modpak set its mask."""
    return "-- %s\nINSERT INTO `%s` (%s)\nSELECT %s FROM DUAL WHERE @%sMask <> 0 OR @%sMask_2 <> 0;\n" % (
        comment, table, ", ".join("`%s`" % c for c in cols), ", ".join(values), race, race)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modpak")
    p.add_argument("--cata", default=arch.CATA_DBC)
    p.add_argument("--stock", default=arch.STOCK_DBC)
    p.add_argument("--base-dbc", default=arch.BASE_DBC)
    p.add_argument("--dbctool-meta")
    a = p.parse_args()
    port = arch.Port(a)
    port.tag = TAG
    c, insert = port.c, arch.insert
    skills = [s for s, _ in LANGUAGES.values()]

    lang = c("Languages")
    port.free("Languages", list(LANGUAGES), "languages")
    port.write("languages", insert("languages", ["id", "name_enus", "name_flags"],
                                   [[i, lang.s(lang.get(i)[1]), arch.LOC_FLAGS] for i in LANGUAGES],
                                   "Gilnean and Goblin"))
    words, stock_words = c("LanguageWords"), arch.dbc(a.stock, "LanguageWords")
    new = [r for r in words.records if r[1] in LANGUAGES]
    port.free("LanguageWords", [r[0] for r in new], "Gilnean and Goblin words")
    rows = [[r[0], r[1], stock_words.s(r[2])] for r in stock_words.records] + [[r[0], r[1], words.s(r[2])] for r in new]
    port.write("languagewords", "-- LanguageWords.dbc: the baseline dump has no table for it, so stock's words come too\n"
               "CREATE TABLE IF NOT EXISTS `languagewords` (`id` INT UNSIGNED DEFAULT 0, `language_id` INT UNSIGNED "
               "DEFAULT 0, `word` TEXT, PRIMARY KEY(`id`));\n"
               + insert("languagewords", ["id", "language_id", "word"], rows,
                        "%d stock words, %d Gilnean and Goblin" % (len(stock_words.records), len(new))))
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
    port.free("SkillLine", skills, "languages")
    port.free("SkillLineAbility", [r[0] for r in sla], "languages")
    port.free("Spell", spells, "language spells")
    ns = argparse.Namespace(effect_name=[], no_sound=[], sound_map=[], sound_ext=None,
                            skip_kit=list(arch.dbc(a.stock, "SpellVisualKit").rows), skip_visual=[])
    sp = c406.Port(a.cata, a.stock, ns)
    sp.spells(spells)
    cols = {k: v for k, (v, _) in sp.out["spell"].items()}
    sl = c("SkillLine")
    icon = port.icons({v["spell_icon_id"] for v in cols.values()} | {sl.get(s)[5] for s in skills})
    for v in cols.values():
        v["spell_icon_id"] = icon.get(v["spell_icon_id"], 0)
    sp.write(os.path.join(a.modpak, "dbc"), "[%s]_cata" % TAG, "for F-151 by cata_languages_port.py")
    port.write("skillline", insert(
        "skillline", ["id", "category", "cost", "name_enus", "name_flags", "desc_flags", "icon_id", "verb_flags",
                      "can_link"],
        [[s, sl.get(s)[1], 0, sl.s(sl.get(s)[3]), arch.LOC_FLAGS, arch.LOC_FLAGS, icon[sl.get(s)[5]],
          arch.LOC_FLAGS, sl.get(s)[7]] for s in skills], "Language: Gilnean and Language: Goblin"))

    # SkillLineAbility: Cataclysm limits the Goblin spell to Goblins; the Gilnean one has no race limit
    out = ["DELETE FROM `skilllineability` WHERE `id` IN %s;\n" % arch.in_list(r[0] for r in sla)]
    sla_cols = ["id", "skill_line", "spell_id", "required_races", "required_races_2", "required_races_3",
                "required_races_4", "required_classes", "excluded_races", "excluded_classes", "min_skill_value",
                "spell_parent_id", "acquire_method", "skill_grey_level", "skill_yellow_level", "character_points_1",
                "character_points_2"]
    for r in sla:
        race = [race for s, race in LANGUAGES.values() if s == r[1]][0]
        masks = ["@%sMask" % race, "@%sMask_2" % race] if r[3] else ["0", "0"]
        values = [str(r[0]), str(r[1]), str(r[2])] + masks + ["0", "0", "0", "0", "0", str(r[7]), str(r[8]),
                                                               str(r[9]), str(r[10]), str(r[11]), "0", "0"]
        out.append(guarded("skilllineability", sla_cols, values, race, "the %s language spell" % race))
    port.write("skilllineability", "\n".join(out))

    # SkillRaceClassInfo: the speaking race's row, then Cataclysm's "can be taught" rows for races 1-11 (+ Worgen)
    srci = [r for r in c("SkillRaceClassInfo").records if r[1] in skills]
    port.free("SkillRaceClassInfo", [r[0] for r in srci], "languages")
    src_cols = ["id", "skill_id", "race_mask", "race_mask_2", "race_mask_3", "race_mask_4", "class_mask", "flags",
                "min_level", "skill_tier_id", "skill_cost_id"]
    out = ["DELETE FROM `skillraceclassinfo` WHERE `id` IN %s;\n" % arch.in_list(r[0] for r in srci)]
    for r in srci:
        tail = [str(arch.ALL_CLASSES), str(r[4]), str(r[6]), str(r[7]), str(r[8])]
        if r[0] in OTHER_RACES:
            out.append("-- races that can be taught it\nINSERT INTO `skillraceclassinfo` (%s) VALUES\n  (%s);\n" % (
                ", ".join("`%s`" % x for x in src_cols),
                ", ".join([str(r[0]), str(r[1]), str(OTHER_RACES[r[0]]), "0", "0", "0"] + tail)))
        else:
            race = [race for s, race in LANGUAGES.values() if s == r[1]][0]
            out.append(guarded("skillraceclassinfo", src_cols, [str(r[0]), str(r[1]), "@%sMask" % race,
                                                                "@%sMask_2" % race, "0", "0"] + tail,
                               race, "%s characters speak it" % race))
    port.write("skillraceclassinfo", "\n".join(out))

    out = ["DELETE FROM `playercreateinfo_skills` WHERE `classMask` = 0 AND `skill` IN %s;\n" % arch.in_list(skills)]
    for lid, (skill, race) in LANGUAGES.items():
        out.append("-- %s characters start with %s\nINSERT INTO `playercreateinfo_skills` (`raceMask`, `classMask`, `skill`, "
                   "`rank`, `comment`)\nSELECT @%sMask, 0, %d, 0, %s FROM DUAL WHERE @%sMask <> 0;\n" % (
                       race, lang.s(lang.get(lid)[1]), race, skill, sql_value("Language: " + lang.s(lang.get(lid)[1])),
                       race))
    port.write("playercreateinfo_skills", "\n".join(out), os.path.join("sql", "db-world", "base"))
    port.save(a.modpak)


if __name__ == "__main__":
    main()
