# mod-worgoblin-high-elf
## F-184_zaralek-cavern

### Features
- Zaralek Cavern (Dragonflight's map 2454, retail directory "2454", here `ZaralekCavern`) as a visitable map: retail 12.1.5.70961's 132 tiles, converted to 3.3.5a (`dbc/[F-184]_map.sql`: expansion 2, normal difficulty)
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them, `[F-184]_areatable.sql`) and WMO areas (`[F-184]_wmoareatable.sql`): zone text, exploration and flying (F-006's flags)
- Left to F-155, which has the same ids: area 14022 (Zaralek Cavern itself). Turn F-155 on for their names, or the tiles show no zone there
- Retail's zone music and ambience (`dbc/[F-184]_music_*.sql`, set on the areas; the files in `patch-ZaralekCavern.MPQ`), made by `tools/races/retail_music.py`
- Retail's loading screen (`[F-184]_loadingscreens.sql`; `LoadScreenZaralekCavern.blp` and `LoadScreenZaralekCavernWide.blp` in `patch-ZaralekCavern.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 2133: WorldMapArea 2133, the art and its 8 explored-area overlays, scaled to 3.3.5a's 1002 x 668)
- `.tele` targets from TrinityCore's retail TDB: `.tele ZaralekCavern` (1)
- No graveyards: TrinityCore's retail TDB has no field graveyard on this map (`tools/races/retail_graveyards.py` finds none), so a ghost here goes wherever the core falls back to
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no lights
- Creatures from Dekk-Core's world database (devovh/Dragonflight_Dekk-Core, 10.1, which has only a few here),
  made by `tools/races/legion_world_port.py --map 2454` (`zz_[AUTO,F-184]_world_*.sql`, `dbc/[F-184]_world_*.sql`;
  guids 15200001-15200347): 347 creature spawns, no objects. Levels: `sql/db-world/extra/[F-184]_retail_levels.sql`
- 1 quest, 3 SmartAI rows and 6 flight masters' taxi nodes and paths (`dbc/[F-184]_world_taxi*.sql`) from the same
  database (`world_extras.py`, `world_smart.py`). Untested in game

### Setup
- Client: WHE-common's `patch-ZaralekCavern.MPQ` (tiles in `World/Maps/ZaralekCavern`, minimap, models, art, loading screen, world map, music). Copy it into the client's Data folder as `patch-ZaralekCavern.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2454's `.map` files and an empty `2454.vmtree` in the worldserver's DataDir, built from those tiles: `python tools/models/swap_server_maps.py 2454 <WHE-common>/patch-ZaralekCavern.MPQ/World/Maps/ZaralekCavern <DATA_DIR> --new-map`. No mmaps
- Keep it after F-010 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: the WDT's file ids fetched from wago.tools at 12.1.5.70961 and converted with `tools/models/cata_adt_to_wotlk.py ... --name ZaralekCavern --wdt` as F-155's; the tiles' flight boxes turned off (`tools/models/adt_drop_flight_box.py`). Minimap: `tools/models/mop_minimaps.py <tiles> ZaralekCavern <WHE-common>/patch-ZaralekCavern.MPQ --source 2454 --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-184_zaralek-cavern <stage> --common-out <WHE-common>/patch-ZaralekCavern.MPQ --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`, `mop_m2_env.py`, `mop_m2_nobatch.py`, `blp_pad_small_mips.py`)
- Areas: `tools/races/retail_zones_port.py`, then `tools/races/retail_wmoarea_port.py`, from wago.tools' 12.1.5.70961 tables. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py` and `tools/models/retail_map_overlays.py` for UiMap 2133
- The `2454.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a creature or `.tele` target on a floor stands on it only client-side
- Not in F-164's seamless ocean: its own map. Not ported to the 32-bit flavour
