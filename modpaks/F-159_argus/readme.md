# mod-worgoblin-high-elf
## F-159_argus

### Features
- Retail's zone music and ambience (`dbc/[F-159]_music_*.sql`, set on the areas in `[F-159]_areatable.sql`; the files in `patch-Argus.MPQ`), made by `tools/races/retail_music.py <retail 12.1.5.70961's CSVs> <modpak> --tags F-159 --standalone` (every row it needs written here, so it works without the other map modpaks), the files fetched with `tools/races/zep_goblin_sounds.py --sql dbc/[F-159]_music_soundentries.sql`
- Argus (Legion's map 1669, retail directory `Argus 1`, here `Argus` (no space)) as a visitable map: retail 12.1.5.70961's 272 tiles, converted to 3.3.5a
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags)
- Retail's loading screen (`[F-159]_loadingscreens.sql`; `LoadScreenArgus.blp` and `LoadScreenArgusWide.blp` in
  `patch-Argus.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMaps 830 Krokuun, 882 Eredath and 885 Antoran Wastes: WorldMapArea 830/882/885, their parchment art and 14 explored-area overlays. Retail's Argus map (UiMap 905, the three zones on a planet, reached from the Broken Isles map) is F-149's)
- `.tele` targets from TrinityCore's retail TDB: `.tele Krokuun`, `.tele MacAree`, `.tele Eredath`, `.tele AntoranWastes`, `.tele HopesLanding`... (19; TDB's TempleOfAnguish and EscapeFromArgus are off the map's terrain and left out)
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no lights
- Creatures, objects and gathering nodes from LegionCore-Reforged's world database (Legion 7.3.5), made by
  `tools/races/legion_world_port.py --map 1669` (`zz_[AUTO,F-159]_world_*.sql`, `dbc/[F-159]_world_*.sql`), as F-146's:
  the ~5,500 creature spawns retail shows everyone (no quest phases: Krokuun's story spawns are left out), with props,
  chairs and mailboxes. Names are retail's (TrinityCore's TDB; LegionCore's for 7.3 are machine translations). Quests, gossip, vendor wares, trainers, flight masters, equipment, loot, SmartAI and creature texts: see Quests and scripts; NPCs in retail's
  dressed (HD) looks show as a stock NPC of their race
  - levels: 80 in all three zones, after the Broken Shore (elites and bosses up to 83).
    `sql/db-world/extra/[F-159]_retail_levels.sql` puts retail's levels back
  - Empyrium and Astral Glory drop retail's materials at Northrend's top skill (450: Titanium's and Frost Lotus's
    locks); Fel-Encrusted Herbs drop one of the Broken Isles' herbs at 435. All drop Primal Sargerite at 4%.
    `sql/db-world/extra/[F-159]_retail_skills.sql` puts retail's (any skill) back. Nothing crafts from them yet
- `[F-159]_map.sql` replaces F-010's Map row with expansion 2 (F-010's says 6: the core refuses expansion 5+ to a 3.3.5
  account) and retail's loading screen
- Graveyards: retail's (TrinityCore's TDB `world_safe_locs`, field graveyards only) with retail's zone links and factions, every graveyard for a zone retail links none to (`[F-159]_graveyard.sql`, made by `tools/races/retail_graveyards.py <TDB world .sql> modpaks`)

### Quests and scripts
- `tools/races/legion_world_port.py`'s extras (`world_extras.py`, `world_smart.py`), from LegionCore-Reforged: 63
  quests whose objectives work here (level the top of the zone's band, min two below; POIs on the zone's
  WorldMapArea), and their givers' gossip, vendor wares, trainers, flight masters, equipment and loot where the source
  has them
- Stand-ins where the source lacks a giver or a script: a missing quest taker is the NPC at retail's turn-in marker
  that the quest text names (or the only quest NPC there), a missing giver the previous quest's taker; quest NPCs the
  source only spawns in a phase are spawned unphased; talk-to and rescue objectives that need a C++ script credit on
  the NPC's gossip (a rescued NPC then despawns); event and explore objectives credit on entering a box over retail's
  objective marker (14 area triggers, `38_areatrigger_scripts`)
- SmartAI: 179 rows, translated to AzerothCore's event/action/target ids. Rows needing retail-only spells, events,
  actions or targets, or action lists that weren't ported, are dropped. 172 creature texts, English only
  (BroadcastText, then TDB's creature_text, then the source's own)
- Not ported: 1 quests with no giver or taker found (no spawn, no turn-in marker match), C++ boss and vehicle scripts,
  phasing and world quests. Untested in game

### Setup
- Client: WHE-common's `patch-Argus.MPQ` (tiles in `World/Maps/Argus`, minimap in `Textures/Minimap/Argus`, art,
  loading screen, world map, the creatures' and objects' models). Models the Broken Isles share are only in
  `patch-BrokenIsles.MPQ` or `patch-MoP.MPQ`, so the client needs those too. Copy it into the client's Data folder as `patch-Argus.MPQ`; don't link it (see F-134:
  reading art through a link from a USB disk hangs loads)
- Server: map 1669's `.map` files and an empty `1669.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 1669 <WHE-common>/patch-Argus.MPQ/World/Maps/Argus <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/1669*.map` and `vmaps/1669.vmtree` to the server. Building collision (vmaps) and pathing (mmaps) come from
  vmap4_extractor and mmaps_generator run on the client data (War has both)
- Keep it after F-010 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: downloaded from wago.tools (`tools/models/wago_folder.py "world/maps/argus 1/" <dir> --version 12.1.5.70961`,
  without the `_obj1`/`_lod` ADTs) and converted with `tools/models/cata_adt_to_wotlk.py ... --name Argus --wdt` as
  F-155's. Minimap: `tools/models/mop_minimaps.py <tiles> Argus <WHE-common>/patch-Argus.MPQ --source "argus 1"
  --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-159_argus <stage> --common-out <WHE-common>/patch-Argus.MPQ
  --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`,
  `mop_m2_env.py`, `mop_m2_nobatch.py`)
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of
  12.1.5.70961. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py <csv dir> <UiMap> <name> <WHE-common>/patch-Argus.MPQ`, then
  `tools/models/retail_map_overlays.py` (its docstring lists the tables) for UiMap 830 Krokuun / 882 Eredath / 885 AntoranWastes
- The three zones lie far apart on one map with no terrain between them; retail moves players between them by ship
- Not ported to the 32-bit flavour
