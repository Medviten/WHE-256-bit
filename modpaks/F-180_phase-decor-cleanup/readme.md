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

### Lazy phase loading (core patch)
- `patches/core/lazy-phase-loading.patch` adds `Phasing.LazyLoadMask` to worldserver.conf: spawns all of whose phase
  bits are in the mask aren't loaded with their grid. They are spawned while a player in one of their phases (with the
  phase's aura, or a GM) is in the grid or a neighbouring one, checked every second, and removed again five minutes
  after no such player is near. Respawn times are kept, so a creature killed in the phase stays dead until its respawn
  is due. Respawns and spawn groups wait for the spawn's phase the same way
- This saves far more than the SQL: none of the three phases' spawns are in memory until someone in the phase comes by,
  where otherwise every grid that ever loaded (grids stay loaded until the map unloads) holds all of them
- The patch defaults the mask to 1879048192 (0x70000000: F-175 0x40000000, F-161 0x20000000, F-178 0x10000000); 0
  turns it off. It applies on the `whe-patch-base` tag; [azerothcore-wotlk-256-bit](https://github.com/Medviten/azerothcore-wotlk-256-bit)
  already has it, with the mask at 0 (off) by default
- Phased content may take up to a second to appear after entering the phase or a new area

### Requirements
- Keep it after the modpaks it cleans (F-161, F-175, F-178) in the manifest; with none of them on it does nothing
- To keep one phase's spawns, drop its bit from `@DecorPhases` at the top of the SQL

### Known limits
- C++ scripts that look for a nearby creature by entry (not through SmartAI or conditions) aren't seen: such a
  creature in these phases would go. The three modpaks bring no C++ scripts of their own
- Waypoint paths of removed spawns stay in waypoint_data, unused
