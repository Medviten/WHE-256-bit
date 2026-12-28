# mod-worgoblin-high-elf
## F-003_mod-faction-free

### Features
- Enables cross-faction questing
- Opt-in mechanism
- No PvP flagging in enemy capitals (core patch; `AllowTwoSide.EnemyTerritory = 0` turns it off)
- Quests reward reputation with opposing factions (core patch; `AllowTwoSide.QuestReputation = 0` turns it off)
- Team-dependent kills reward both teams' factions (core patch; `AllowTwoSide.KillReputation = 0` turns it off)
- Friendly or hostile with each team as a whole: `.friendlyalliance on|off` and `.friendlyhorde on|off`, also checkboxes in the WHE Options add-on (WHE-common). Off: all of that team's factions start from Hated and are at war with you, so you can attack its NPCs and they attack you. On: they start from Faction.dbc's base reputation. Reputation you have earned is kept either way. New characters are friendly with their own team and hostile with the other (core patch; `AllowTwoSide.TeamWar = 0` and `AllowTwoSide.TeamWarDefault = 0` turn it off)
- Kill targets from other modpaks whose faction it makes friendly to all players get faction 14 instead (`[F-003]_creature_template.sql`; so far the Lost Isles' SI:7 Assassins)
- Both teams can enter the Silver Enclave and Sunreaver's Sanctuary in Dalaran: the guards no longer teleport the other team out (`[F-003]_dalaran_guards.sql`; delete the file for stock behaviour)
- Empties AzerothCore's `factiontemplate_dbc` table, whose stock rows would otherwise override the changed FactionTemplate.dbc on the server (`[F-003]_factiontemplate_dbc.sql`)

### Teleport network (optional)
NPCs in the capitals that teleport players to cities and instances, with their decorations. To use it:
- Add `sql/db-world/extra/*F-003*_teleport_network.sql` to `EXTRA_SQL_PATTERNS` in build-dbc.conf, and your world database to `EXTRA_SQL_DATABASES` at the same position
- Have mod-ale installed, which runs the menus in `lua_scripts/faction-free/`. Those scripts do nothing without the NPCs

From [mod-Faction-Free](https://github.com/gitdalisar/mod-Faction-Free) by gitdalisar.

### Core patch
`patches/core/faction-free.patch` adds five worldserver.conf settings, all with default 1. Set one to 0 for stock behaviour. build-patch.sh includes the patch in combined-core.patch while F-003 is in the manifest.
- `AllowTwoSide.EnemyTerritory` stops the other faction's zones from counting as hostile territory, so entering an enemy capital (or, on PvP realms, any enemy zone) no longer flags players for PvP.
- `AllowTwoSide.QuestReputation` skips the core's check that withholds quest reputation from factions hostile to the player's team.
- `AllowTwoSide.KillReputation` makes kills that reward reputation by team (`TeamDependent` rows in `creature_onkill_reputation`, e.g. Honor Hold/Thrallmar) reward both teams' factions. While championing a faction, kills keep rewarding it once.
- `AllowTwoSide.TeamWar` makes being friendly or hostile a choice per character and team. A faction's team is the group of its NPC faction templates, or else its parent faction's team (Stormwind, Honor Hold, The Frostborn, ... are Alliance; Booty Bay, Argent Dawn, ... neither, and keep stock behaviour). Besides the commands, ticking or unticking "At War" on any faction of a team switches the whole team, the player's own race and capital factions included. While hostile, reputation can still be earned, but losses stop at the base. The choice is saved in `character_reputation`, as the at-war flag of the team's own faction (469 Alliance, 67 Horde). Read at startup.
- `AllowTwoSide.TeamWarDefault` makes new characters hostile with the other team. Characters that exist already keep their state.
