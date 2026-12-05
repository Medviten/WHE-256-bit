# mod-worgoblin-high-elf
## F-158_isle-of-thunder

### Features
- The Isle of Thunder (Mists of Pandaria's map 1064, `MoguIslandDailyArea`) as a visitable map: retail 12.1.5.70961's 64 tiles, converted to 3.3.5a
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags)
- Retail's loading screen (`[F-158]_loadingscreens.sql`; `LoadScreenIsleOfThunder.blp` and `LoadScreenIsleOfThunderWide.blp` in
  `patch-IsleOfThunder.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 504: WorldMapArea 20504 (504 is stock Dalaran's), the parchment art and its 12 explored-area overlays)
- `.tele` targets from TrinityCore's retail TDB: `.tele IsleOfThunder`, `.tele TheThunderForges`, `.tele StormseaLanding`, `.tele ZaTual`... (15)
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles
- NPCs and quests from DynastyCore's world database (WoD 6.2.3; SkyFire and the TrinityCore TDB have next to nothing
  on this map): 3,474 spawns of 331 creatures, their models, displays, equipment, texts and vendors, loot (DynastyCore's
  where it has some, else generated as F-133's), and the 104 quests they give and end (the island's other quests start
  in Pandaria and are F-133's). Levels 90 become 80 as F-133's; Kirin Tor Offensive / Sunreaver Onslaught reputation,
  currency rewards and vendor extended costs are dropped (3.3.5a has none of them)
- No gameobjects (none of the three sources has the island's quest objects or chests), flight paths, graveyards,
  lights or music; SmartAI (12 creatures) and C++ scripts (3, the world boss Nalak among them) are left out
- `[F-158]_map.sql` replaces F-010's Map row with expansion 2 (F-010's says 4: the core refuses expansion 5+ to a 3.3.5
  account) and retail's loading screen

### Setup
- Client: WHE-common's `patch-IsleOfThunder.MPQ` (tiles in `World/Maps/MoguIslandDailyArea`, minimap in `Textures/Minimap/MoguIslandDailyArea`, art,
  loading screen, world map). Copy it into the client's Data folder as `patch-IsleOfThunder.MPQ`; don't link it (see F-134:
  reading art through a link from a USB disk hangs loads)
- Server: map 1064's `.map` files and an empty `1064.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 1064 <WHE-common>/patch-IsleOfThunder.MPQ/World/Maps/MoguIslandDailyArea <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/1064*.map` and `vmaps/1064.vmtree` to the server. No mmaps
- Needs F-133 (Pandaria): the Pandaria NPCs and quests the island shares, and the MoP NPC art in `patch-MoP.MPQ`.
  Keep it after F-010 and F-133 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: downloaded from wago.tools (`tools/models/wago_folder.py "world/maps/moguislanddailyarea/" <dir> --version 12.1.5.70961`,
  without the `_obj1`/`_lod` ADTs) and converted with `tools/models/cata_adt_to_wotlk.py ... --name MoguIslandDailyArea --wdt` as
  F-155's. Minimap: `tools/models/mop_minimaps.py <tiles> MoguIslandDailyArea <WHE-common>/patch-IsleOfThunder.MPQ --source "moguislanddailyarea"
  --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-158_isle-of-thunder <stage> --common-out <WHE-common>/patch-IsleOfThunder.MPQ
  --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`,
  `mop_m2_env.py`, `mop_m2_nobatch.py`)
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of
  12.1.5.70961. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py <csv dir> <UiMap> <name> <WHE-common>/patch-IsleOfThunder.MPQ`, then
  `tools/models/retail_map_overlays.py` (its docstring lists the tables) for UiMap 504 IsleoftheThunderKing
- The `1064.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a
  creature or `.tele` target on a floor stands on it only client-side
- NPCs: `python -I -X utf8 tools/races/mop_isle_of_thunder_port.py <DynastyDBv1.sql>`
  (https://github.com/TheGhostGroup/DynastyCore/releases, 1.0): mop_pandaria_port.py (F-133) with a DynastyCore reader;
  its docstring lists the column renames. The NPC models and bakes it lists in `wi_assets.txt` come from
  `tools/models/mop_assets.py modpaks/F-158_isle-of-thunder <stage> --common-out <WHE-common>/patch-IsleOfThunder.MPQ
  --fetch --convert`, then `--install`, `mop_m2_env.py` and `mop_m2_nobatch.py` (MoP Classic's build, as F-133's)
- DynastyCore phases spawns by phaseMask; every spawn goes into the default phase, so NPCs of different stages of the
  island's story can stand together
- Not ported to the 32-bit flavour
