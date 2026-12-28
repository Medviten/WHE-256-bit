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
- Starts in MoP's Monk outfit (Trainee's Vest, Leggings, Cord and Wristwraps, Trainee's Staff) with F-134 on, which
  ports those items; Wandering Isle Pandaren get the staff from the Iron Bough quest and a Small Sugarcane Stalk, as in
  MoP. Without F-134, the race's Warrior outfit (else its Rogue one). Auto Attack and Jab on the bar

### Data
- `monk_class_port.py` writes the `[F-004]_` files of `dbc/` other than charbaseinfo, charstartoutfit, class_masks and
  game_tables, `sql/db-world/base/[F-004]_monk_spells.sql` (the trainer's list) and
  `sql/db-world/base/[F-004]_monk_spell_scripts.sql` (script bindings, attack power coefficients in spell_bonus_data).
  Regenerate rather than edit them.
  It reads `References/MoP/MoP_data/dbc` and wago.tools' MoP CSVs (`--data`, default `D:/wow-scratch/wi/db2`)
- Spells keep their MoP ids where 3.3.5 lacks them; rank copies, split helpers and talent wrappers take
  14999600-14999899 (the script-only helpers' split parts from 14999850). No class skill line: retail's 829 is split over the tree skill lines 9011-9013 (the spellbook's tabs, as in WotLK), TalentTab 415-417, Talent 2400+,
  SkillLineAbility 52501+, SkillRaceClassInfo 1400+, trainer and trainer NPC 190160, creature guids 40040001+
  (`config.sql` lists the blocks)
- A talent whose ability has hidden helpers (Elusive Brew's "Brewing:" stacks, Mana Tea's driver, ...) is a wrapper
  spell that learns the ability and its helpers, as stock talents such as Mangle do: the core learns and drops them
  with the talent. Drivers of trainer abilities are known from the start
- `[F-004]_class_masks.sql` opens the shared skills to the class as F-172's does (languages, racials, professions,
  Defense, Unarmed, Cloth) and its weapons: wherever a Rogue has access, plus the Druid's Staves and Polearms
- Amounts MoP keeps in SpellEffectScaling (most heals, HoTs, DoTs, absorbs and some damage) get their level-80 value:
  heals and absorbs x0.2, damage x0.8 and spell power coefficients x0.67, measured against WotLK's level-80 Flash
  Heal, Greater Heal and Fireball. `spell_monk_scaling` scales them down by the caster's level along MoP's Monk scaling
  row. Attack power coefficients MoP only states in tooltips (Chi Wave, Chi Burst, Zen Sphere, Chi Torpedo's heal) are
  spell_bonus_data rows

### Core patch
`patches/core/monk.patch` needs F-171_custom-class-support's patch before it, and applies with or without F-100's
and F-172's (tested in all four orders the manifest allows):
- `CLASS_MONK = 10` in the Classes enum (and its enum info), in `CLASSMASK_ALL_PLAYABLE`
- The per-class stat tables' class 10 slots (dodge, parry and miss limits, agility to dodge) get the Druid's values
- `GetCreatePowers(POWER_HAPPINESS)` gives a Monk 4000 Chi
- `scripts/Custom/spell_monk.cpp` (registered in `custom_script_loader.cpp`), damage formulas from TrinityCore MoP
  Classic's spell_monk.cpp, mechanics after DynastyCore's:
  - level scaling (above); weapon damage (multiplier x MoP's weapon-plus-AP/14 range) for Blackout Kick, Rising Sun
    Kick, Fists of Fury (split over its targets), Keg Smash, Spinning Crane Kick and Rushing Jade Wind; Expel Harm's
    heal and its half as Nature damage to an enemy within 10 yards
  - Stagger: Sturdy Ox's physical absorb holds back 20% of physical damage, dealt by 124255 over 10 seconds, with
    Light/Moderate/Heavy Stagger by what is left (3% / 6% of maximum health), 20% more with Shuffle and with
    Fortifying Brew under Brewmaster Training; Purifying Brew clears it
  - Roll (15 yards), Chi Torpedo (20, hitting enemies and healing allies on the path) and Flying Serpent Kick (40,
    landing with its area hit): a charge to the first obstacle, backward when walking backward
  - Touch of Death (targets with no more health than the Monk's maximum, players at 10%), Provoke (taunt, or every
    enemy at the Black Ox Statue), Fortifying Brew's buff, Elusive Brew's charges from auto-attack crits and its
    second per charge, Uplift only on Renewing Mist targets (refreshing them under Thunder Focus Tea)
  - Chi: every Chi spender adds a Tigereye Brew or Mana Tea charge per 4 Chi spent (with the matching Brewing
    passive); Tigereye Brew uses up to 10 charges, Mana Tea channels one tick per charge; Chi Brew's charges; Keg
    Smash's 2 Chi, Power Strikes' extra Chi, Soothing Mist's 30% Chi per tick
  - Combo Breaker from Jab; Keg Smash's Dizzying Haze and Breath of Fire's burn on hazed targets; Blackout Kick's
    Combat Conditioning (DoT from behind, heal otherwise) and Shuffle
  - Renewing Mist (jumping to the most hurt ally in 20 yards), Surging Mist, Enveloping Mist, Legacy of the Emperor
    on the target's group, Chi Wave (bounces), Chi Burst (a line to the target), Touch of Karma, Dampen Harm,
    Tiger's Lust's freedom, Zen Pilgrimage to the Peak of Serenity and back (cast it again)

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
- Scripts not written yet: the statues, Transcendence (needs npc 54569), Invoke Xuen, Storm, Earth and Fire,
  Healing and Chi spheres, Afterlife, Gift of the Ox, Spinning Crane Kick's Chi, Spear Hand Strike's silence,
  Disable's root; those do nothing or only their DBC part (the tool's report lists the dummy auras, effects and
  targets)
- Shortcuts: Chi Wave's bounces all land at once; the Chi spent towards the next brew charge is kept in memory, lost
  on a restart; Zen Pilgrimage's return point is lost on relog (it then takes the Monk home); Zen Pilgrimage needs
  F-133's Pandaria (map 870)
- The heal/damage calibration is two factors from three WotLK spells, not per-spell tuning; Stagger's DoT is
  physical, so armor and Sturdy Ox's 25% reduce it again
- The core with the scripts has not been compiled yet (no local Boost for a syntax check)
- The stance forms (20 Wise Serpent, 23 Sturdy Ox, 24 Fierce Tiger) are made stances in SpellShapeshiftForm (flags
  7, as MoP's); with the stock rows, the attacks' "not while shapeshifted" attribute blocked them in a stance
- Tooltips: MoP's weapon range (\$<low>..\$<high>, unknown to 3.3.5a) reads "N% weapon damage" for the
  weapon-scripted attacks; Jab and Tiger Palm show their level-80 amount (the script scales it down by level)
- Chi shows as four orbs under the player frame (WHE-common's FrameXML `MonkChi.lua`); the bar under energy is
  mana, the stock alternate bar
- Not enough Chi says "Not enough energy": the client names the player's bar, not the spell's power
- Spell descriptions that quote a Chi amount from an effect show it in thousandths
- Two trees together fit in 71 points, so a level 80 Monk can fill two of them
- No client patch for other clients (class 10's role and nameplate tables): F-100's client patch resizes the same
  tables
- No 32-bit port

### Considerations
- Keep it after F-171_custom-class-support, the race modpaks and F-002_mod-arac in the manifest
- On in the manifest since 2026-12-25, still untested
