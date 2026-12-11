# mod-worgoblin-high-elf
## F-145_draenor

### Features
- Draenor (Warlords of Draenor's map 1116, `Draenor`) as a visitable continent, for the 1221 converted 3.3.5a tiles in `Patch-6.mpq` (from
  `D:\WoW\Continent Maps\3. Draenor (draenor) - Stable-ish`)
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags). Zone maps come with F-149
- Retail's loading screen (`[F-145]_loadingscreens.sql`; `LoadScreenDraenor.blp` and `LoadScreenDraenorWide.blp` in `patch-Draenor.MPQ`, made by
  `tools/models/retail_loading_screens.py`)
- `.tele` targets from TrinityCore's retail TDB (30), e.g. `.tele DraenorShadowmoonValley`, `.tele DraenorNagrand`, `.tele Stormshield`
- Terrain, its textures, the WMOs (buildings) and doodads (trees, rocks, props) in the tiles; no creatures, objects, quests, flight paths, graveyards, lights, music, world map or minimap
- Mage teleport and portal to Stormshield (Alliance) and Warspear (Horde): retail's spells, icons and ids, at Northrend Dalaran's levels (teleport 71, portal 74) from the portal trainers (Stormwind's for Alliance cities, Orgrimmar's for Horde ones, Dalaran's for neutral ones). Made by `tools/races/retail_mage_portals.py` (`dbc/[F-145]_mage_*.sql`, `[F-145]_mage_portals.sql`); the portal has stock Portal to Dalaran's look

### Setup
- Client: WHE-common's `patch-Draenor.MPQ` (tiles in `World/Maps/Draenor`, terrain textures and WMOs). Copy it into the client's
  Data folder as `patch-Draenor.MPQ`; don't link it (see F-134: reading art through a link from a USB disk hangs loads)
- Server: map 1116's `.map` files and an empty `1116.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 1116 <WHE-common>/patch-Draenor.MPQ/World/Maps/Draenor <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/1116*.map` and `vmaps/1116.vmtree` to the server. No mmaps
- Keep it after F-010 in the manifest: Open Azeroth's row for map 1116 is at expansion 5, which the core refuses to let a 3.3.5 account enter

### Considerations
- Art: retail 12.1.5.70961's terrain textures and WMOs, fetched and converted with
  `python -I tools/models/mop_assets.py modpaks/F-145_draenor <stage> --common-out <WHE-common>/patch-Draenor.MPQ --version 12.1.5.70961
  --tiles <WHE-common>/patch-Draenor.MPQ/World/Maps/<dir> --fetch --convert`, then
  `tools/models/wmo_mop_fixups.py <stage>-out`, then the first command again with `--install`; then
  `mop_m2_env.py` and `mop_m2_nobatch.py` over the patch folder (glow layers, doodad flicker), as for F-134.
  (Draenor places no WMO scaled, so the client's WMO scale support isn't needed here.)
- The tiles were checked on 2026-11-22: every MCIN/MCNK/MHDR offset is sound, and retail's .tele heights match the
  ground within a few yards wherever they stand on terrain; targets on buildings' floors were left out
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of 12.1.5.70961.
  The shipped tiles are `Patch-6.mpq`'s unchanged, retail's area ids included. Their area bits are above 4095, which
  only a core from 2026-11-23 on (16384 explored-zone bits) counts as explored
- Updating from the one-zone version (area 61145): copy the tiles again and rebuild the server's `.map` files
  (Setup), whose AREA section holds the tiles' area ids
- The vmtree is empty, so the buildings don't block line of sight or movement on the server yet
- Not ported to the 32-bit flavour
