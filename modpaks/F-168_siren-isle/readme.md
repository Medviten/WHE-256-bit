# mod-worgoblin-high-elf
## F-168_siren-isle

### Features
- Siren Isle (The War Within's map 2127, retail directory `AbandonedMines`), placed on Khaz Algar's map (2552, F-156)
  north of the Isle of Dorn, six tile rows north of its own spot (X + 3200; three rows put its land on Dorn's west
  coast), as the Isle of Thunder on Pandaria (F-158). `.tele SirenIsle`
- Creatures and objects from TrinityCore's retail TDB (1210), which has only part of the island, made by
  `tools/races/legion_world_port.py <tdb pickle> <retail CSVs> modpaks/F-168_siren-isle --map 2127 --tdb ""` with the
  move above (`zz_[AUTO,F-168]_world_*.sql`, `dbc/[F-168]_world_*.sql`): 236 creature spawns of 31 creatures and 22
  object spawns of 4 objects
  - levels: 80
  - No scripts, quests, gossip, vendor wares or gathering nodes. NPCs in retail's dressed (HD) looks show as a stock
    NPC of their race

### Setup
- Client: the tiles are in WHE-common's `patch-KhazAlgar.MPQ` (with Khaz Algar's WDT and WDL listing them), the
  creatures' and objects' models too
- Needs F-156 (map 2552) and the server's map 2552 files with the island's tiles
