# mod-worgoblin-high-elf
## F-004_monk

Work in progress, untested in game. The Monk from Mists of Pandaria 5.4.8's client data, fitted to 3.3.5: written by
`tools/races/monk_class_port.py` (through `mop_spells.py`), plus the hand-written files below. F-004 was the old
Worgoblin modpak's id (now in `legacy/`).

### Features
- The Monk as a playable class with MoP's class id, 10 (F-100's Hero moved to 15 for it)
- A level 1 class that starts in its race's own start zone (the spot of the race's first stock class). Pandaren start
  on the Wandering Isle when F-134's `WanderingIsleStartZone.Enable` is on
- MoP's Monk races: Human, Orc, Dwarf, Night Elf, Undead, Tauren, Gnome, Troll, Blood Elf, Draenei and the Pandaren;
  with F-002_mod-arac, every race
- Energy and Chi: Chi lives in the player's power slot 4 (Happiness on hunter pets). The client shows that slot divided
  by 1000, so the server keeps it in thousandths: 4 Chi (5 with Ascension), Tiger Palm costs 1000, Jab gives 1000. It
  does not regenerate or decay. Mistweaver spells cost mana, which every player has, so no stance has to swap the bar
- Three WotLK-style trees, Brewmaster, Mistweaver and Windwalker (`talents.txt` has the layout). A spec's abilities
  are 1-point talents down its tree, its passives take 2-5 ranks (the values split per rank), and MoP's 18 talents
  are spread over the trees by theme. Trees fill 26, 31 and 27 points. Class abilities (Jab, Tiger Palm, Roll, Blackout
  Kick, ...) come from the Monk trainer at MoP's levels squashed to 1-80
- Monk trainers (`Monk Instructor`, friendly to everyone) two yards to the right of every stock warrior trainer
- Leather, fist weapons, maces, swords, staves (axes and polearms from weapon masters), the Druid's base stats and game
  table rows, dual wield
- Starts in the race's Warrior outfit (else its Rogue one) with Auto Attack and Jab on the bar

### Data
- `monk_class_port.py` writes the `[F-004]_` files of `dbc/` other than charbaseinfo, charstartoutfit, class_masks and
  game_tables, and `sql/db-world/base/[F-004]_monk_spells.sql` (the trainer's list). Regenerate rather than edit them.
  It reads `References/MoP/MoP_data/dbc` and wago.tools' MoP CSVs (`--data`, default `D:/wow-scratch/wi/db2`)
- Spells keep their MoP ids where 3.3.5 lacks them; rank copies, split helpers and talent wrappers take
  14999600-14999899. Class skill line: retail's 829. Tree skill lines 9011-9013, TalentTab 415-417, Talent 2400+,
  SkillLineAbility 52501+, SkillRaceClassInfo 1400+, trainer and trainer NPC 190160, creature guids 40040001+
  (`config.sql` lists the blocks)
- A talent whose ability has hidden helpers (Elusive Brew's "Brewing:" stacks, Mana Tea's driver, ...) is a wrapper
  spell that learns the ability and its helpers, as stock talents such as Mangle do: the core learns and drops them
  with the talent. Drivers of trainer abilities are known from the start
- `[F-004]_class_masks.sql` opens the shared skills to the class as F-172's does (languages, racials, professions,
  Defense, Unarmed, Cloth) and its weapons: wherever a Rogue has access, plus the Druid's Staves and Polearms

### Core patch
`patches/core/monk.patch` needs F-171_custom-class-support's patch before it, and applies with or without F-100's
and F-172's (tested in all four orders the manifest allows):
- `CLASS_MONK = 10` in the Classes enum (and its enum info), in `CLASSMASK_ALL_PLAYABLE`
- The per-class stat tables' class 10 slots (dodge, parry and miss limits, agility to dodge) get the Druid's values
- `GetCreatePowers(POWER_HAPPINESS)` gives a Monk 4000 Chi

The stock Hero hunks for those slots are gone from F-100's patch: the Hero (class 15) uses the Warrior's, through
F-171's `GetStatTemplateClass`.

`patches/playerbots/monk.patch`: random bots are never created as Monks, since the bot AI has no strategies for the
class yet. Applies with or without F-100's and F-172's playerbots patches.

### Client files
- `interface/Interface`: copy it into your patch folder, or client root for the addon, then add this line to
  `Interface/GlueXML/GlueXML.toc`, above the `GlueLocalizationPost.xml` line and after F-100's and F-172's lines if
  you have them:

```text
Monk_CharacterCreate.lua
```

  - `Interface/GlueXML/Monk_CharacterCreate.lua`: the class's button and texts in Character Creation. It goes above
    the top row's middle; the file lays out F-100's Hero and F-172's Demon Hunter buttons too
  - `Interface/AddOns/MonkClass`: the class colour and icon cell the stock frames look up, "Chi" for slot 4 spell
    costs, and Chi orbs under the player frame
- `monk-assets.txt` lists the icons the ported spells use; WHE-common has to carry those the client lacks (not done
  yet, so those spells show a question mark)
- The wowdecomp client (from the commit that adds this modpak) gives class 10 every Dungeon Finder role and its
  nameplate colour. Other clients show Monks with no role and black nameplates

### Known Issues
- Untested in game
- No spell scripts: Stagger, Roll's movement, Transcendence, statues, Zen Pilgrimage, Touch of Karma and other MoP
  mechanics built on C++ scripts or effects 3.3.5 lacks do nothing or only their DBC part (the tool's report lists the
  dummy auras, effects and targets)
- Not enough Chi says "Not enough energy": the client names the player's bar, not the spell's power
- Spell descriptions that quote a Chi amount from an effect show it in thousandths
- Two trees together fit in 71 points, so a level 80 Monk can fill two of them
- No client patch for other clients (class 10's role and nameplate tables): F-100's client patch resizes the same
  tables
- No 32-bit port

### Considerations
- Keep it after F-171_custom-class-support, the race modpaks and F-002_mod-arac in the manifest
- On in the manifest since 2026-12-25, still untested
