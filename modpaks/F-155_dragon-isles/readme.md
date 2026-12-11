# mod-worgoblin-high-elf
## F-155_dragon-isles

### Features
- The Dragon Isles (Dragonflight's map 2444, `DragonIsles`) as a visitable continent: retail 12.1.5.70961's 1634
  tiles, converted to 3.3.5a
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags)
- Retail's loading screen (`[F-155]_loadingscreens.sql`; `LoadScreenDragonIsles.blp` and `LoadScreenDragonIslesWide.blp` in
  `patch-DragonIsles.MPQ`, made by `tools/models/retail_loading_screens.py`, which composites retail's picture and logo)
- `.tele` targets from TrinityCore's retail TDB (6): `.tele Valdrakken`, `.tele WakingShores`, `.tele OhnahranPlains`,
  `.tele AzureSpan`, `.tele Thaldraszus`, `.tele ForbiddenReach`
- Terrain, its textures, the WMOs (buildings) and doodads (trees, rocks, props) in the tiles; no creatures, objects,
  quests, flight paths, graveyards, lights, music, world map or minimap
- Mage teleport and portal to Valdrakken: retail's spells, icons and ids, at Northrend Dalaran's levels (teleport 71, portal 74) from the portal trainers (Stormwind's for Alliance cities, Orgrimmar's for Horde ones, Dalaran's for neutral ones). Made by `tools/races/retail_mage_portals.py` (`dbc/[F-155]_mage_*.sql`, `[F-155]_mage_portals.sql`); the portal has stock Portal to Dalaran's look

### Setup
- Client: WHE-common's `patch-DragonIsles.MPQ` (tiles in `World/Maps/DragonIsles`, terrain textures, WMOs and doodads). Copy it into
  the client's Data folder as `patch-DragonIsles.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 2444's `.map` files and an empty `2444.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 2444 <WHE-common>/patch-DragonIsles.MPQ/World/Maps/DragonIsles <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/2444*.map` and `vmaps/2444.vmtree` to the server. No mmaps
- Keep it after F-010 in the manifest, as F-145..F-148

### Considerations
- Tiles: downloaded from wago.tools (`tools/models/wago_folder.py world/maps/2444/ <dir> --version 12.1.5.70961`,
  without the `_obj1`/`_lod` ADTs) and converted with
  `python -I tools/models/cata_adt_to_wotlk.py <dir>/world/maps/2444 <WHE-common>/patch-DragonIsles.MPQ/World/Maps/DragonIsles
  --name DragonIsles --wdt --cata-dbc <MoP DBCs> --stock-dbc <stock DBCs> --effects <stock GroundEffectTexture.dbc>
  --listfile <community listfile>`. Every texture and model id resolved; retail's ground effect ids, which 3.3.5a
  lacks, are cleared. `D:\WoW\Continent Maps`' Patch-D holds the same tiles (checked: identical chunk positions and
  heights), converted elsewhere; these are converted here so all the retail continents come from one converter
- Art: retail 12.1.5.70961's terrain textures, WMOs and doodads, fetched and converted with
  `python -I tools/models/mop_assets.py modpaks/F-155_dragon-isles <stage> --common-out <WHE-common>/patch-DragonIsles.MPQ
  --version 12.1.5.70961 --tiles <WHE-common>/patch-DragonIsles.MPQ/World/Maps/DragonIsles --fetch --convert`, then
  `tools/models/wmo_mop_fixups.py <stage>-out` and `wmo_collide_detail.py`, then the first command again with
  `--install`; then `mop_m2_env.py` and `mop_m2_nobatch.py` over the patch folder (glow layers, doodad flicker), as for
  F-147. The client needs the WMO scale support (wowdecomp-256-bit's CMap::CreateMapObjDef)
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of
  12.1.5.70961. Their area bits are above 4095, which only a core from 2026-11-23 on (16384 explored-zone bits)
  counts as explored
- The `2444.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a
  creature or `.tele` target on a floor stands on it only client-side
- Not ported to the 32-bit flavour
