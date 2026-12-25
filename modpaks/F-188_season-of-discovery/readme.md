# mod-worgoblin-high-elf
## F-188_season-of-discovery

### Features
- Classic Era's zone music and ambience (`dbc/[F-188]_music_*.sql`, set on the areas in `[F-188]_areatable.sql`; the files in `patch-SeasonOfDiscovery.MPQ`), made by `tools/races/retail_music.py <Classic Era 1.15.9.71313's CSVs> <modpak> --tags F-188 --standalone` (every row it needs written here, so it works without the other map modpaks), the files fetched with `tools/races/zep_goblin_sounds.py --sql dbc/[F-188]_music_soundentries.sql`
- Season of Discovery's 15 new maps (Classic Era 1.15.9.71313's map ids) as visitable maps, terrain only: the tiles
  converted to 3.3.5a, with their terrain textures, WMOs (buildings) and doodads

  | Map | Directory | `.tele` | Tiles |
  |---|---|---|---|
  | 2720 The Searing Basin | `SearingBasin` | `SearingBasin` | 12 |
  | 2784 Demon Fall Canyon | `DemonFallCanyon` | `DemonFallCanyonSoD` | 9 |
  | 2789 The Tainted Scar | `TaintedScar` | `TaintedScar` | 9 |
  | 2791 Storm Cliffs | `StormCliffs` | `StormCliffs` | 20 |
  | 2804 The Crystal Vale | `CrystalVale` | `CrystalVale` | 9 |
  | 2806 Shadow Hold | `ShadowHold` | `ShadowHoldSoD` | 9 |
  | 2807 Burning of Andorhal | `BurningOfAndorhal` | `BurningOfAndorhal` | 25 |
  | 2817 Starfall Barrow Den | `StarfallBarrowDen` | `StarfallBarrowDen` | 9 |
  | 2832 Nightmare Grove | `NightmareGrove` | `NightmareGrove` | 36 |
  | 2853 Deadwind Pass | `DeadwindPassSoD` | `DeadwindPassSoD` | 12 |
  | 2856 Scarlet Enclave | `ScarletEnclaveRaid` | `ScarletEnclaveRaid` | 42 |
  | 2868 Eastern Plaguelands (Scarlet Raid Phase) | `EasternPlaguelandsScarlet` | `EasternPlaguelandsScarlet` | 15 |
  | 2875 Karazhan Crypts | `KarazhanCrypts` | `KarazhanCryptsSoD` | 12 |
  | 2902 The Scarab Dais | `ScarabDais` | `ScarabDais` | 25 |
  | 2921 Naxxramas | `NaxxramasSoD` | `NaxxramasSoD` | 24 |

- `dbc/[F-188]_map.sql`: the maps (and a normal-difficulty MapDifficulty row each), all open-world maps
  (instance_type 0) at expansion 2, which a 3.3.5 account may enter
- `dbc/[F-188]_areatable.sql`: Classic Era's zones and subzones as the tiles name them (125 areas, Classic Era's ids):
  zone text, exploration and flying. The Scarlet raid phase's copy of Eastern Plaguelands uses stock's areas (and
  F-173's New Avalon, 16335)
- `dbc/[F-188]_loadingscreens.sql`: Classic Era's own loading screens (630-632, 637, 639-641) for the seven maps that
  have one; the others show the stock screen Classic Era gives them (Kalimdor, Eastern Kingdoms, Ruined City,
  Naxxramas), The Scarab Dais none
- Classic Era's minimaps
- `sql/db-world/base/[F-188]_game_tele.sql`: one `.tele` target per map (ids 188000-188014), the land chunk nearest
  the middle of the map, 2 yd above the terrain. Names stock already gives the continent zones get `SoD` on the end
- No creatures, objects, quests, bosses, world map or lights: Classic Era has no server data any source here
  has (TrinityCore's TDB is retail's, vmangos is 1.12)

### Setup
- Client: WHE-common's `patch-SeasonOfDiscovery.MPQ` (tiles in `World/Maps/<directory>`, minimaps in
  `Textures/Minimap/<directory>`, the new WMOs, doodads and textures, loading screens). Copy it into the client's
  Data folder as `patch-SeasonOfDiscovery.MPQ`; don't link it (see F-134)
- Server: each map's `.map` files and an empty `<id>.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py <id> <WHE-common>/patch-SeasonOfDiscovery.MPQ/World/Maps/<directory> <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). No mmaps
- Keep it after F-001 and F-173 in the manifest (areas it leaves to them)

### Considerations
- Tiles: wago.tools' file search doesn't index Classic-only folders, so they were found in the community listfile:
  `tools/models/wago_folder.py world/maps/<id>/ <dir> --version 1.15.9.71313 --exclude "(_obj1|_lod)\.adt$"
  --listfile <community listfile>`, then converted with `tools/models/cata_adt_to_wotlk.py ... --name <directory>
  --wdt` as F-155's. Every texture and model id resolved; every WDT is tile-based (no WMO-only maps). The commands
  as run are in `D:/wow-scratch/sod/run.sh`
- Minimaps: the same, `world/minimaps/<id>/`, copied to `Textures/Minimap/<directory>/`
- Art: `python -I tools/models/mop_assets.py modpaks/F-188_season-of-discovery <stage> --common-out
  <WHE-common>/patch-SeasonOfDiscovery.MPQ --version 1.15.9.71313 --tiles "<WHE-common>/patch-SeasonOfDiscovery.MPQ/World/Maps/*"
  --fetch --convert` (1679 files with their dependencies), then `wmo_mop_fixups.py` and `wmo_collide_detail.py` as
  F-155's. Season of Discovery mostly reuses vanilla's art at stock paths, which the client already has: the 1492
  converted copies of stock paths were deleted from `<stage>-out` (`D:/wow-scratch/sod/drop_stock.py`, mop_assets'
  own check of what the client has) before `--install`, so the patch overrides nothing outside these maps and the
  maps show stock's versions of those files. 170 new files were installed (the Karazhan crypt and Scarlet Enclave
  WMOs, later expansions' doodads); then `mop_m2_env.py` and `mop_m2_nobatch.py` over the patch folder
- Areas: `tools/races/retail_zones_port.py <Classic Era's AreaTable CSV> ... --map 2720 --tag F-188 --name "Season of
  Discovery" --also <id>=<tiles> ...` (https://wago.tools/db2/AreaTable/csv?build=1.15.9.71313)
- Loading screens: `tools/models/retail_loading_screens.py modpaks <WHE-common> --build 1.15.9.71313 --maps
  2784,2789,2791,2804,2832,2856,2875`
- The dungeons and raids are open-world maps here, without instance_template rows, so they have no lockouts or
  difficulties. That changes once they get content
- The vmtrees are empty, so nothing blocks line of sight and the server doesn't know the buildings' floors
- Untested in game. Not ported to the 32-bit flavour
