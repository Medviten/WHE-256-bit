# mod-worgoblin-high-elf
## F-162_harandar

### Features
- Harandar (Midnight's map 2694, retail directory `2694`, here `Harandar`) as a visitable map: retail 12.1.5.70961's 1,116
  tiles, converted to 3.3.5a
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags)
- Retail's loading screen (`[F-162]_loadingscreens.sql`, id 660; `LoadScreenHarandar.blp` and `LoadScreenHarandarWide.blp`
  in `patch-Harandar.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 2413: WorldMapArea 2413, the art scaled from retail's 3840 x 2560 and its 13
  explored-area overlays), with retail's Explore Harandar achievement (`[F-162]_explore_*.sql`; The Midnight Explorer
  isn't ported, its other zones are missing)
- `.tele Harandar` (TrinityCore's retail TDB has this one target for the map)
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no creatures, objects, quests, flight paths,
  graveyards, lights or music
- `[F-162]_map.sql`: map 2694 with expansion 2 (the core refuses expansion 5+ to a 3.3.5 account)

### Setup
- Client: WHE-common's `patch-Harandar.MPQ` (tiles in `World/Maps/Harandar`, minimap in `Textures/Minimap/Harandar`,
  art, loading screen, world map). Copy it into the client's Data folder as `patch-Harandar.MPQ`; don't link it (see
  F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2694's `.map` files and an empty `2694.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 2694 <WHE-common>/patch-Harandar.MPQ/World/Maps/Harandar <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/2694*.map` and `vmaps/2694.vmtree` to the server. No mmaps

### Considerations
- Tiles: downloaded from wago.tools (`tools/models/wago_folder.py world/maps/2694/ <dir> --version 12.1.5.70961`,
  without the `_obj1`/`_lod` ADTs) and converted with `tools/models/cata_adt_to_wotlk.py ... --name Harandar --wdt` as
  F-155's. Minimap: `tools/models/mop_minimaps.py <tiles> Harandar <WHE-common>/patch-Harandar.MPQ --source 2694`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-162_harandar <stage> --common-out
  <WHE-common>/patch-Harandar.MPQ --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`,
  `wmo_collide_detail.py`, `--install`, `mop_m2_env.py`, `mop_m2_nobatch.py`)
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of
  12.1.5.70961. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py <csv dir> 2413 Harandar <WHE-common>/patch-Harandar.MPQ`, then
  `tools/models/retail_map_overlays.py` (its docstring lists the tables). Retail files Harandar under Quel'Thalas
  (UiMap 2537); with F-149 it's a painted continent on the World map (a disk off the Eastern Kingdoms' north
  coast), so zooming out goes there
- The `2694.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors
- Not ported to the 32-bit flavour
