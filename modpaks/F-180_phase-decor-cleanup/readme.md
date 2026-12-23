# mod-worgoblin-high-elf
## F-180_phase-decor-cleanup

### Features
- Removes the purely decorative creature spawns that F-175 (Cataclysm), F-161 (Turtle) and F-178 (Forever) add in
  their phases, to save worldserver memory: the server loads every spawn of a grid, whatever its phase, so phased
  content costs memory even when nobody is in the phase
- Decorative means both:
  - **no function**: no npcflag (vendor, trainer, gossip, flight master, ...), no C++ script, no loot, skinning or
    pickpocket loot, no vehicle, no guard flag, and nothing refers to it: no quest gives, takes or needs it (kill
    credit too), no SmartAI belongs to it or targets it, no condition, spell click, vehicle accessory, formation,
    pool, game event, linked respawn or spawn group names it
  - **not something players fight**: a critter, an invisible trigger, unattackable (NON_ATTACKABLE, IMMUNE_TO_PC,
    NOT_SELECTABLE), or of an Alliance or Horde faction (townsfolk, soldiers, festival crowds). Hostile and neutral
    mobs stay, loot or not, for their XP
- Only spawns in those phases and not in phase 1 are touched: stock spawns and anything everyone sees stay
- Removes the spawns' creature_addon rows with them

### Requirements
- Keep it after the modpaks it cleans (F-161, F-175, F-178) in the manifest; with none of them on it does nothing
- To keep one phase's spawns, drop its bit from `@DecorPhases` at the top of the SQL

### Known limits
- C++ scripts that look for a nearby creature by entry (not through SmartAI or conditions) aren't seen: such a
  creature in these phases would go. The three modpaks bring no C++ scripts of their own
- Waypoint paths of removed spawns stay in waypoint_data, unused
