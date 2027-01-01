# mod-worgoblin-high-elf
## F-138_gnomey-helper

### Features
- From [Project Neltharion](https://github.com/ProjectNeltharion)'s world database: Gnomey <Radioactive's Helper>, a level 85
  gnome vendor at the Merchant Square in Gilneas City who sells convenience items for free: Foror's Crate of Endless Resist
  Gear Storage (a 36-slot bag), food, drink, potions and more
- The props he stands on: a green glow (stock object 183812) and a half-size crate (205112), spawn guids 7900001-7900002
- The same at his nine other spots, in F-175's Cataclysm World phase (not the normal world): Northshire, Stormwind (with
  a second crate), Coldridge Valley, the Gnome start, Shadowglen, the Valley of Trials, the Echo Isles, Deathknell and
  Camp Narache. Spawn guids 13900002-13900010 and 7900003-7900021
- Also in Quel'thalas, same phase, where Neltharion had only the crate: Gnomey (13900011) and the glow (7900023) are
  added here, the crate is 7900022
- At the Goblin start on Kezan, where F-013 puts it on Kalimdor, in the normal phase (Neltharion's): 13900012 and
  7900024-7900025
- Not part of Cataclysm: Neltharion added him to their server. F-130 used to carry him; its port
  (`tools/races/cata_gilneas_port.py`, `NELTHARION_NPCS`) and F-175's
  (`tools/races/cata_world_port.py`, `GNOMEY_PROPS`) leave him out, and this modpak holds what they dropped, so he is
  there only if you want him

### Requirements
- None. He stands in Gilneas City (map 0), where F-130's start puts new Worgen, but works without it. His
  other spots show only in F-153's Cataclysm World phase, which F-175 fills, and Kezan
  needs F-010's map. Keep it after F-013 in the manifest, whose cleanup deletes Gnomey and his crate

### Known Issues
- The items and their displays are F-130's port of the 4.0.6a data, copied as they were (spawn guid 13900001)
- Neltharion's other server NPC, XP Rates, is left out entirely: it needs their `npc_xp_rates` script
