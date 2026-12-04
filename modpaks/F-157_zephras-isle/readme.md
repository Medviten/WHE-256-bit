# mod-worgoblin-high-elf
## F-157_zephras-isle

### Features
- Zephras Isle (WoW Forever's map 2991, `ZephrasIsle`) as a visitable map: Forever 1.60.1.71139's 72 tiles,
  converted to 3.3.5a
- Forever's zone and subzones (Forever's AreaTable rows and ids, as the tiles name them: Valanaar, Thendal Village,
  Shen'dar Village, the Sanctum of Storms...): zone text, exploration and flying (F-006's flags)
- Forever's loading screen (`[F-157]_loadingscreens.sql`, id 687; `LoadScreenZephrasIsle.blp` and
  `LoadScreenZephrasIsleWide.blp` in `patch-ZephrasIsle.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Forever's minimap
- `.tele` targets (7): `.tele ZephrasIsle` (= Valanaar), `.tele ThendalVillage`, `.tele ShendarVillage`,
  `.tele FalaathVillage`, `.tele SanctumOfStorms`, `.tele RuinsOfBanaethal`
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no creatures, objects, quests, flight paths,
  graveyards, lights, music or world map

### Setup
- Client: WHE-common's `patch-ZephrasIsle.MPQ` (tiles in `World/Maps/ZephrasIsle`, minimap in
  `Textures/Minimap/ZephrasIsle`, art, loading screen). Copy it into the client's Data folder as
  `patch-ZephrasIsle.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2991's `.map` files and an empty `2991.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 2991 <WHE-common>/patch-ZephrasIsle.MPQ/World/Maps/ZephrasIsle <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/2991*.map` and `vmaps/2991.vmtree` to the server. No mmaps

### Considerations
- Tiles: Forever's map isn't in the community listfile, so its WDT (file 7198644, Map.WdtFileDataID) was read and
  each tile's root, `_obj0` and `_tex0` ADTs and minimap BLP were downloaded by their MAID file ids from wago.tools
  (product `wowf`, build 1.60.1.71139), then converted with `tools/models/cata_adt_to_wotlk.py` as F-155's
  (`--name ZephrasIsle`). Every texture, doodad and WMO the tiles name is in the community listfile
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-157_zephras-isle <stage> --common-out
  <WHE-common>/patch-ZephrasIsle.MPQ --version 1.60.1.71139 --tiles ...`, then the fix-ups and `--install`)
- Areas: `tools/races/retail_zones_port.py <Forever's AreaTable CSV> ... --map 2991 --tag F-157 --name "Zephras Isle"`
  (https://wago.tools/db2/AreaTable/csv?build=1.60.1.71139). Area bits above 4095 need a core from 2026-11-23 on to
  count as explored
- `.tele` targets: Forever has no server data, so they were placed on the terrain at the middle of each area; the
  Valanaar Skydocks and Rohashi Spires stand on floors or over holes and were left out
- The `2991.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors
- Forever's "Skycuter" maps (3217 Dalaran Skycuter, 3218 Mulgore Skycuter) have no terrain (transport maps) and
  aren't ported
- Not ported to the 32-bit flavour
