# mod-worgoblin-high-elf
## F-168_siren-isle

### Features
- Retail's zone music and ambience (`dbc/[F-168]_music_*.sql`, set on the areas in `[F-168]_areatable.sql`; the files in `patch-KhazAlgar.MPQ`), made by `tools/races/retail_music.py <retail 12.1.5.70961's CSVs> <modpak> --tags F-168 --standalone` (every row it needs written here, so it works without the other map modpaks), the files fetched with `tools/races/zep_goblin_sounds.py --sql dbc/[F-168]_music_soundentries.sql`
- Siren Isle (The War Within's map 2127, retail directory `AbandonedMines`), placed on Khaz Algar's map (2552, F-156)
  north of the Isle of Dorn, six tile rows north of its own spot (X + 3200; three rows put its land on Dorn's west
  coast), as the Isle of Thunder on Pandaria (F-158). `.tele SirenIsle`
- Creatures and objects from TrinityCore's retail TDB (1210), which has only part of the island, made by
  `tools/races/legion_world_port.py <tdb pickle> <retail CSVs> modpaks/F-168_siren-isle --map 2127 --tdb ""` with the
  move above (`zz_[AUTO,F-168]_world_*.sql`, `dbc/[F-168]_world_*.sql`): 236 creature spawns of 31 creatures and 22
  object spawns of 4 objects
  - levels: 80
  - Quests, gossip, vendor wares, trainers, flight masters, equipment, loot, SmartAI and creature texts: see Quests and scripts. NPCs in retail's dressed (HD) looks show as a stock
    NPC of their race
- Zones (`dbc/[F-168]_areatable.sql`, flyable): the island's subzones no other modpak has, made by `tools/races/retail_zones_port.py <AreaTable CSV>
  ../References/original-client-dbc <the 25 tiles as on map 2552> modpaks modpaks/F-168_siren-isle --map 2552
  --tag F-168 --name "Siren Isle"`. Retail reuses ids: the zone 10416 Siren Isle is F-145's (Draenor's tiles name it
  too) and 15539 Ghoststone Diggings F-147's; the subzones hang on 10416. Without these rows the island had no zone
  and couldn't be flown over
- The sea around the island: retail names it 16108 (The Great Sea), an id F-161 gives Turtle's Crumblepoint Tower,
  so its 4,023 chunks are retagged 10416 (Siren Isle) in the client tiles and the server's 2552 .map files (27 of them,
  1,633 area cells; backups in /games/wow/war/data/maps-backup-siren-20261216):
  `D:\wow-scratch\siren\retag_adt.py 16108 10416 <tiles>` and `retag_map.sh`
- Zone map: retail's UiMap 2369 (`dbc/[F-168]_SirenIsle_worldmaparea.sql`, art scaled from 3840 x 2560; retail has no
  explored-area overlays for it): `tools/models/retail_map_art.py <csv dir> 2369 SirenIsle
  <WHE-common>/patch-KhazAlgar.MPQ`, then `tools/models/retail_map_overlays.py <csv dir> modpaks/F-168_siren-isle
  <WHE-common>/patch-KhazAlgar.MPQ --uimap 2369 --map 2552 --name SirenIsle --tag F-168 --version 12.1.5.70961
  --retail-map 2127 --shift 0 -6`
- Minimap: retail's `world/minimaps/abandonedmines` tiles (`tools/models/mop_minimaps.py` with `--source
  abandonedmines`), renamed six rows north into Khaz Algar's `Textures/Minimap/KhazAlgar` in WHE-common's
  patch-KhazAlgar.MPQ (replacing its open-sea tiles there)

### Quests and scripts
- `tools/races/legion_world_port.py`'s extras (`world_extras.py`, `world_smart.py`), from TrinityCore's TDB 1210: 2
  quests whose objectives work here (level the top of the zone's band, min two below; POIs on the zone's
  WorldMapArea), and their givers' gossip, vendor wares, trainers, flight masters, equipment and loot where the source
  has them
- Stand-ins where the source lacks a giver or a script: a missing quest taker is the NPC at retail's turn-in marker
  that the quest text names (or the only quest NPC there), a missing giver the previous quest's taker; quest NPCs the
  source only spawns in a phase are spawned unphased; talk-to and rescue objectives that need a C++ script credit on
  the NPC's gossip (a rescued NPC then despawns); event and explore objectives credit on entering a box over retail's
  objective marker (3 area triggers, `38_areatrigger_scripts`)
- SmartAI: 7 rows, translated to AzerothCore's event/action/target ids. Rows needing retail-only spells, events,
  actions or targets, or action lists that weren't ported, are dropped. 3 creature texts, English only (BroadcastText,
  then TDB's creature_text, then the source's own)
- Not ported: 22 quests with no giver or taker found (no spawn, no turn-in marker match), C++ boss and vehicle
  scripts, phasing and world quests. Untested in game

### Setup
- Client: the tiles are in WHE-common's `patch-KhazAlgar.MPQ` (with Khaz Algar's WDT and WDL listing them), the
  creatures' and objects' models, the zone map and the minimap too
- Needs F-156 (map 2552) and the server's map 2552 files with the island's tiles
