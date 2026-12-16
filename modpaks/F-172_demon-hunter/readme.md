# mod-worgoblin-high-elf
## F-172_demon-hunter

Work in progress: only the core and playerbots patches so far. The class data (ChrClasses, spells, talents, items, server SQL) and the
client files come next, ported from a Korean Demon Hunter package.

### Features
- The Demon Hunter as a playable class with retail's class id, 12
- A hero class like the Death Knight: it starts at a higher level (`StartDemonHunterPlayerLevel`, 55 for now) and follows
  the Death Knight's character creation rules
- Night Elves, Blood Elves and the other elf races can be Demon Hunters; with F-002_mod-arac, every race

### Core patch
`patches/core/demon-hunter.patch` needs F-171_custom-class-support's patch before it. build-patch.sh includes it in
combined-core.patch while F-172 is in the manifest.
- `CLASS_DEMON_HUNTER = 12` in F-171's custom class block, playable, a hero class, with the Rogue's dodge, parry and miss
  values
- A worldserver.conf setting `StartDemonHunterPlayerLevel`, default 55. The other hero class settings are shared with the
  Death Knight: `HeroicCharactersPerRealm` (counted per class), `CharacterCreating.MinLevelForHeroicCharacter`,
  `StartHeroicPlayerMoney`
- Retail's class colour (A330C9) in GM name tags, and the class name in `.pinfo`

### Playerbots patch
`patches/playerbots/demon-hunter.patch`: random bots are never created as Demon Hunters, since the bot AI has no
strategies for the class yet. Applies with or without F-100_hero_class's playerbots patch before it.

### Considerations
- Keep it after F-171_custom-class-support, the race modpaks and F-002_mod-arac in the manifest
