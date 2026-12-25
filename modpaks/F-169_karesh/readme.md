# mod-worgoblin-high-elf
## F-169_karesh

### Features
- Retail's loading screen (643, `[F-169]_loadingscreens.sql`; `LoadScreen<name>.blp` and `LoadScreen<name>Wide.blp` for Karesh in `patch-Karesh.MPQ`, made by `tools/models/retail_loading_screens.py`); it had none before
- K'aresh (The War Within's map 2738) as its own map, directory `Karesh` (`dbc/[F-169]_map.sql`: expansion 2), `.tele Karesh`
- Creatures from TrinityCore's retail TDB (1210), which has only a handful there, made by
  `tools/races/legion_world_port.py <tdb pickle> <retail CSVs> modpaks/F-169_karesh --map 2738 --tdb ""`
  (`zz_[AUTO,F-169]_world_*.sql`, `dbc/[F-169]_world_*.sql`): 15 creature spawns (the Tazavesh town services, Om,
  Zo, Warpweaver Lo, Slateback Alpha, Thorntail Matriarch, ...)
  - levels: 80
  - Quests, gossip, vendor wares, trainers, flight masters, equipment, loot, SmartAI and creature texts: see Quests and scripts. NPCs in retail's dressed (HD) looks show as a stock NPC of their race

### Quests and scripts
- `tools/races/legion_world_port.py`'s extras (`world_extras.py`, `world_smart.py`), from TrinityCore's TDB 1210: 17
  quests whose objectives work here (level the top of the zone's band, min two below; POIs on the zone's
  WorldMapArea), and their givers' gossip, vendor wares, trainers, flight masters, equipment and loot where the source
  has them
- Stand-ins where the source lacks a giver or a script: a missing quest taker is the NPC at retail's turn-in marker
  that the quest text names (or the only quest NPC there), a missing giver the previous quest's taker; quest NPCs the
  source only spawns in a phase are spawned unphased; talk-to and rescue objectives that need a C++ script credit on
  the NPC's gossip (a rescued NPC then despawns); event and explore objectives credit on entering a box over retail's
  objective marker (0 area triggers, `38_areatrigger_scripts`)
- SmartAI: 8 rows, translated to AzerothCore's event/action/target ids. Rows needing retail-only spells, events,
  actions or targets, or action lists that weren't ported, are dropped. 1 creature texts, English only (BroadcastText,
  then TDB's creature_text, then the source's own)
- Not ported: 0 quests with no giver or taker found (no spawn, no turn-in marker match), C++ boss and vehicle scripts,
  phasing and world quests. Untested in game

### Setup
- Client: WHE-common's `patch-Karesh.MPQ` (tiles, models). Copy it into the client's Data folder as
  `patch-Karesh.MPQ`; don't link it (see F-134)
- Server: map 2738's `.map` files (from the tiles, `swap_server_maps.py 2738 ... --new-map`) in the worldserver's
  `maps/`
- K'aresh is not in F-164's seamless ocean: it is another world
