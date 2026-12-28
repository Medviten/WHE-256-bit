# mod-worgoblin-high-elf
## F-192_no-crafting-cooldowns

### Features
- No cooldown on any profession recipe: Minor and Northrend Inscription Research, Northrend Alchemy Research, the
  Alchemy transmutes, Brilliant Glass, Icy Prism, Glacial Bag, Prismatic Sphere and Void Sphere
- Recipes from other modpaks are covered too, if this modpak comes after them in the manifest
- Profession abilities that aren't recipes keep their cooldowns (Lifeblood, Basic Campfire, Wormhole: Gadgetzan), and so
  do items you use
- No core or client patch, but the client needs the new `Spell.dbc`: it keeps its own cooldown timers

### Notes
- Keep it after F-076, whose `restore_crafting_cd_timers` puts Vanilla and TBC cooldowns back on some recipes
- A cooldown already running on a character is saved with it and still runs out normally

### Known Issues
- Untested
