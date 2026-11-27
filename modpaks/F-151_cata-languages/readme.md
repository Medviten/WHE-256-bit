# mod-worgoblin-high-elf
## F-151_cata-languages

### Features
- Cataclysm's Gilnean and Goblin languages, ported from the 4.0.6a client DBCs by `tools/races/cata_languages_port.py`
  (regenerate the files with it rather than editing them): languages 39 and 40, skills 791 Language: Gilnean and 792
  Language: Goblin, and the spells 69270 and 69269 that come with them, all under Cataclysm's (and retail's) ids
- Worgen (F-024) start with Gilnean and Goblins (F-023) with Goblin, besides Common or Orcish. The other races
  Cataclysm let learn them (races 1-11, and Worgen for Goblin) can be taught them, e.g. with `.learn`
- Players who don't know a language see it garbled with Cataclysm's words for it (LanguageWords)
- A race whose modpak isn't built gets no rows (its race mask would be 0, which means every race)

### Requirements
- `patches/core/cata-languages.patch` and a recompile: AzerothCore's languages are a table in the core, and chat in a
  language it doesn't know is refused. The 256-bit core has it
- DBCTool with `meta/languagewords.meta.json` (2026-11-28 on). The baseline dump has no LanguageWords table, so this
  modpak creates it with stock's words in it
- F-005_mod-azerothcore-high-elf and F-007_mod-maghar from 2026-11-28 on: their racial skills moved from 791 and 792 to
  871 and 2598. Characters made before keep working: the server drops the old ids at login and gives them the new ones

### Known Issues
- Untested in game
- 256-bit only so far
