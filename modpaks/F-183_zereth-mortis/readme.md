# mod-worgoblin-high-elf
## F-183_zereth-mortis

### Features
- Zereth Mortis (Shadowlands' map 2374, retail directory "2374", here `ZerethMortis`) as a visitable map: retail 12.1.5.70961's 255 tiles, converted to 3.3.5a (`dbc/[F-183]_map.sql`: expansion 2, normal difficulty)
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them, `[F-183]_areatable.sql`) and WMO areas (`[F-183]_wmoareatable.sql`): zone text, exploration and flying (F-006's flags)
- Retail's zone music and ambience (`dbc/[F-183]_music_*.sql`, set on the areas; the files in `patch-ZerethMortis.MPQ`), made by `tools/races/retail_music.py`
- Retail's loading screen (`[F-183]_loadingscreens.sql`; `LoadScreenZerethMortis.blp` and `LoadScreenZerethMortisWide.blp` in `patch-ZerethMortis.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 1970: WorldMapArea 1970, the art and its 17 explored-area overlays, scaled to 3.3.5a's 1002 x 668)
- `.tele` targets from TrinityCore's retail TDB: `.tele ZerethMortis`, `.tele ForgeOfAfterlives`, `.tele GenesisFields`... (17)
- No graveyards: TrinityCore's retail TDB has no field graveyard on this map (`tools/races/retail_graveyards.py` finds none), so a ghost here goes wherever the core falls back to
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no lights
- Creatures, objects and gathering nodes from Shadowlands Dekk-Core's world database, made by
  `tools/races/legion_world_port.py --map 2374` (`zz_[AUTO,F-183]_world_*.sql`, `dbc/[F-183]_world_*.sql`; guids
  15100001-15117339): 17,339 creature spawns and 758 objects, retail's names (TrinityCore's TDB). NPCs in retail's
  dressed (HD) looks show as a stock NPC of their race; the expansion's own factions are hostile (14) or friendly to
  all (35). Levels: `sql/db-world/extra/[F-183]_retail_levels.sql`; retail's gathering skills:
  `[F-183]_retail_skills.sql`

### Quests and scripts
- `legion_world_port.py`'s extras (`world_extras.py`, `world_smart.py`), from the same database: 91 quests whose
  objectives work here (texts from TrinityCore's TDB), their givers' gossip (63 menus), vendor wares, 8 flight
  masters' taxi nodes and paths (`dbc/[F-183]_world_taxi*.sql`), equipment and chest loot
- Stand-ins as F-160's: missing takers and givers, talk-to and rescue credit on gossip, event and explore objectives
  on area triggers (92, `38_areatrigger_scripts`)
- SmartAI: 161 rows translated to AzerothCore's ids; 145 creature texts, English only
- Not ported: C++ boss and vehicle scripts, phasing, world quests. Untested in game

### Setup
- Client: WHE-common's `patch-ZerethMortis.MPQ` (tiles in `World/Maps/ZerethMortis`, minimap, models, art, loading screen, world map, music). Copy it into the client's Data folder as `patch-ZerethMortis.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2374's `.map` files and an empty `2374.vmtree` in the worldserver's DataDir, built from those tiles: `python tools/models/swap_server_maps.py 2374 <WHE-common>/patch-ZerethMortis.MPQ/World/Maps/ZerethMortis <DATA_DIR> --new-map`. No mmaps
- Keep it after F-010 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: the WDT's file ids fetched from wago.tools at 12.1.5.70961 and converted with `tools/models/cata_adt_to_wotlk.py ... --name ZerethMortis --wdt` as F-155's; the tiles' flight boxes turned off (`tools/models/adt_drop_flight_box.py`). Minimap: `tools/models/mop_minimaps.py <tiles> ZerethMortis <WHE-common>/patch-ZerethMortis.MPQ --source 2374 --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-183_zereth-mortis <stage> --common-out <WHE-common>/patch-ZerethMortis.MPQ --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`, `mop_m2_env.py`, `mop_m2_nobatch.py`, `blp_pad_small_mips.py`)
- Areas: `tools/races/retail_zones_port.py`, then `tools/races/retail_wmoarea_port.py`, from wago.tools' 12.1.5.70961 tables. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py` and `tools/models/retail_map_overlays.py` for UiMap 1970
- The `2374.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a creature or `.tele` target on a floor stands on it only client-side
- Not in F-164's seamless ocean: its own map. Not ported to the 32-bit flavour
