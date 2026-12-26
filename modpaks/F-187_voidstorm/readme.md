# mod-worgoblin-high-elf
## F-187_voidstorm

### Features
- Voidstorm (Midnight's map 2771, retail directory "2771", here `Voidstorm`) as a visitable map: retail 12.1.5.70961's 256 tiles, converted to 3.3.5a (`dbc/[F-187]_map.sql`: expansion 2, normal difficulty)
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them, `[F-187]_areatable.sql`) and WMO areas (`[F-187]_wmoareatable.sql`): zone text, exploration and flying (F-006's flags)
- Left to F-155, which has the same ids: area 15458, 15965 and 16648 (Voidstorm's zone among them). Turn F-155 on for their names, or the tiles show no zone there
- Retail's zone music and ambience (`dbc/[F-187]_music_*.sql`, set on the areas; the files in `patch-Voidstorm.MPQ`), made by `tools/races/retail_music.py`
- Retail's loading screen (`[F-187]_loadingscreens.sql`; `LoadScreenVoidstorm.blp` and `LoadScreenVoidstormWide.blp` in `patch-Voidstorm.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 2405: WorldMapArea 2405, the art and its 10 explored-area overlays, scaled to 3.3.5a's 1002 x 668)
- `.tele` targets from TrinityCore's retail TDB: `.tele Voidstorm` (1)
- Graveyards: retail's (TrinityCore's TDB `world_safe_locs`, field graveyards only), `[F-187]_graveyard.sql`, made by `tools/races/retail_graveyards.py`; where it has none, mod-seamless-ocean's nearest graveyard
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no lights
- No creatures or objects: no server database we have spawns this map. Untested in game

### Setup
- Client: WHE-common's `patch-Voidstorm.MPQ` (tiles in `World/Maps/Voidstorm`, minimap, models, art, loading screen, world map, music). Copy it into the client's Data folder as `patch-Voidstorm.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2771's `.map` files and an empty `2771.vmtree` in the worldserver's DataDir, built from those tiles: `python tools/models/swap_server_maps.py 2771 <WHE-common>/patch-Voidstorm.MPQ/World/Maps/Voidstorm <DATA_DIR> --new-map`. No mmaps
- Keep it after F-010 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: the WDT's file ids fetched from wago.tools at 12.1.5.70961 and converted with `tools/models/cata_adt_to_wotlk.py ... --name Voidstorm --wdt` as F-155's; the tiles' flight boxes turned off (`tools/models/adt_drop_flight_box.py`). Minimap: `tools/models/mop_minimaps.py <tiles> Voidstorm <WHE-common>/patch-Voidstorm.MPQ --source 2771 --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-187_voidstorm <stage> --common-out <WHE-common>/patch-Voidstorm.MPQ --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`, `mop_m2_env.py`, `mop_m2_nobatch.py`, `blp_pad_small_mips.py`)
- Areas: `tools/races/retail_zones_port.py`, then `tools/races/retail_wmoarea_port.py`, from wago.tools' 12.1.5.70961 tables. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py` and `tools/models/retail_map_overlays.py` for UiMap 2405
- The `2771.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a creature or `.tele` target on a floor stands on it only client-side
- Not in F-164's seamless ocean: its own map. Not ported to the 32-bit flavour
