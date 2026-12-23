# mod-worgoblin-high-elf
## F-167_maelstrom

### Features
- Creatures and objects on the Maelstrom (map 1469, The Heart of Azeroth: Legion's shaman order hall, Open Azeroth's
  map in F-010, `.tele Maelstrom`) from LegionCore-Reforged's world database (Legion 7.3.5), made by
  `tools/races/legion_world_port.py none <retail CSVs> modpaks/F-167_maelstrom --cache <lc_world.pickle> --map 1469`
  (`zz_[AUTO,F-167]_world_*.sql`, `dbc/[F-167]_world_*.sql`), as F-146's: 71 creature spawns of 41 creatures (Thrall,
  Aggra, the Earthen Ring, Morgl the Oracle, Flamesmith Lanying, the shaman armor sets on display, elementals) and 13
  props (the order hall totems, Morgl's totems, the Doomhammer pedestal). Names are retail's (TrinityCore's TDB)
  - The hall's own phase (7606) is everyone's here; the order hall campaign's phased spawns are left out
  - levels: 80 (bosses up to 83); `sql/db-world/extra/[F-167]_retail_levels.sql` puts Legion's (100-113) back
  - Quests, gossip, vendor wares, trainers, flight masters, equipment, loot, SmartAI and creature texts: see Quests and scripts. Not the portals (Dalaran, Deepholm,
    Firelands, Vortex Pinnacle), the command table or the artifact forge. NPCs in retail's dressed (HD) looks show as a stock NPC of their race

### Quests and scripts
- `tools/races/legion_world_port.py`'s extras (`world_extras.py`, `world_smart.py`), from LegionCore-Reforged: 3
  quests whose objectives work here (kills, items and talk-to credits of spawned NPCs; level the top of the zone's
  band, min two below; POIs on the zone's WorldMapArea), and their givers' gossip, vendor wares, trainers, flight
  masters, equipment and loot where the source has them
- SmartAI: 107 rows, translated to AzerothCore's event/action/target ids. Rows needing retail-only spells, events,
  actions or targets, or action lists that weren't ported, are dropped. 31 creature texts, English only
  (BroadcastText, then TDB's creature_text, then the source's own)
- Not ported: C++ scripts (ScriptName), quest phases (a quest whose giver is only spawned in a phase is left out) and
  world quests. Untested in game

### Setup
- Client: WHE-common's `patch-Maelstrom.MPQ` (the creatures' and objects' models). Copy it into the client's Data
  folder as `patch-Maelstrom.MPQ`; don't link it (see F-134). Models the Broken Isles share may only be in
  `patch-BrokenIsles.MPQ`
- Needs F-010 (the map, its terrain and `.tele Maelstrom`) and the server's map 1469 files
