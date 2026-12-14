# mod-worgoblin-high-elf
## F-160_nazjatar

### Features
- Nazjatar (Battle for Azeroth's map 1718, `Nazjatar`) as a visitable map: retail 12.1.5.70961's 220 tiles, converted to 3.3.5a
- Retail's zones and subzones (retail's AreaTable rows and ids, as the tiles name them): zone text, exploration and
  flying (F-006's flags)
- Retail's loading screen (`[F-160]_loadingscreens.sql`; `LoadScreenNazjatar.blp` and `LoadScreenNazjatarWide.blp` in
  `patch-Nazjatar.MPQ`, made by `tools/models/retail_loading_screens.py`)
- Retail's minimap, and its zone map (UiMap 1355: WorldMapArea 1355, the art and its 18 explored-area overlays. Retail draws it at 3840 x 2560 (art style 5); it was scaled to 3.3.5a's 1002 x 668 with its overlays)
- `.tele` targets from TrinityCore's retail TDB: `.tele Nazjatar`, `.tele NewHome`, `.tele Mezzamere`, `.tele ZinAzshari`... (19)
- Creatures, objects and gathering nodes from Dekk-Core's world database (devovh/Dragonflight_Dekk-Core, 10.1; twice
  BfaCore's spawns here), made by `tools/races/legion_world_port.py --map 1718` (`zz_[AUTO,F-160]_world_*.sql`,
  `dbc/[F-160]_world_*.sql`): the ~6,400
  creature spawns retail shows everyone (retail's names, from TrinityCore's TDB) (no quest phases), with props, chairs,
  mailboxes and anvils/forges. No scripts, quests, gossip, trainers, vendor wares, flight masters, equipment or creature
  loot yet; NPCs in retail's dressed (HD) looks show as a stock NPC of their race; the expansion's own factions are
  hostile (14) or friendly to all (35)
  - all level 80 (bosses 83), Northrend's top like Argus: Nazjatar comes after Kul Tiras and Zandalar. Dekk-Core's
    creatures scale (no levels of their own), so `sql/db-world/extra/[F-160]_retail_levels.sql` only sets them to 70 / 73
  - Osmenite (450) and Zin'anthid (435) drop their materials, with Anchor Weed (herbs) or Platinum Ore (ores) at 4%.
    `sql/db-world/extra/[F-160]_retail_skills.sql` puts retail's (any skill) back. Nothing crafts from them yet
- Terrain, its textures, the WMOs (buildings) and doodads in the tiles; no quests, flight paths,
  lights or music
- `[F-160]_map.sql` replaces F-010's Map row with expansion 2 (F-010's says 7: the core refuses expansion 5+ to a 3.3.5
  account) and retail's loading screen
- Graveyards: retail's (TrinityCore's TDB `world_safe_locs`, field graveyards only) with retail's zone links and factions, every graveyard for a zone retail links none to (`[F-160]_graveyard.sql`, made by `tools/races/retail_graveyards.py <TDB world .sql> modpaks`)

### Setup
- Client: WHE-common's `patch-Nazjatar.MPQ` (the creatures' and objects' models, tiles in `World/Maps/Nazjatar`, minimap in `Textures/Minimap/Nazjatar`, art,
  loading screen, world map). Copy it into the client's Data folder as `patch-Nazjatar.MPQ`; don't link it (see F-134:
  reading art through a link from a USB disk hangs loads)
- Server: map 1718's `.map` files and an empty `1718.vmtree` in the worldserver's DataDir, built from those tiles:
  `python tools/models/swap_server_maps.py 1718 <WHE-common>/patch-Nazjatar.MPQ/World/Maps/Nazjatar <DATA_DIR> --new-map`
  (`<DATA_DIR>/dbc` holds `LiquidType.dbc`). Copy `maps/1718*.map` and `vmaps/1718.vmtree` to the server. No mmaps
- Keep it after F-010 in the manifest (its Map row replaces F-010's)

### Considerations
- Tiles: downloaded from wago.tools (`tools/models/wago_folder.py "world/maps/nazjatar/" <dir> --version 12.1.5.70961`,
  without the `_obj1`/`_lod` ADTs) and converted with `tools/models/cata_adt_to_wotlk.py ... --name Nazjatar --wdt` as
  F-155's. Minimap: `tools/models/mop_minimaps.py <tiles> Nazjatar <WHE-common>/patch-Nazjatar.MPQ --source "nazjatar"
  --version 12.1.5.70961`
- Art: as F-155's (`tools/models/mop_assets.py modpaks/F-160_nazjatar <stage> --common-out <WHE-common>/patch-Nazjatar.MPQ
  --version 12.1.5.70961 --tiles ... --fetch --convert`, `wmo_mop_fixups.py`, `wmo_collide_detail.py`, `--install`,
  `mop_m2_env.py`, `mop_m2_nobatch.py`)
- Areas: `tools/races/retail_zones_port.py` (its docstring has the command), from wago.tools' AreaTable of
  12.1.5.70961. Area bits above 4095 need a core from 2026-11-23 on to count as explored
- World map: `tools/models/retail_map_art.py <csv dir> <UiMap> <name> <WHE-common>/patch-Nazjatar.MPQ`, then
  `tools/models/retail_map_overlays.py` (its docstring lists the tables) for UiMap 1355 Nazjatar
- 10 file ids the tiles name (doodads) aren't in the listfile or downloadable at 12.1.5.70961; they're written as `unknown\<id>` and not drawn
- Most of the zone is under water: 3.3.5a swims there, there's no breathing aura
- The `1718.vmtree` is empty, so nothing blocks line of sight and the server doesn't know the buildings' floors: a
  creature or `.tele` target on a floor stands on it only client-side
- Not ported to the 32-bit flavour
