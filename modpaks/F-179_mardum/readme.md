# mod-worgoblin-high-elf
## F-179_mardum

The Demon Hunter's retail opening (Legion): Mardum, the Shattered Abyss (map 1481) and the Vault of the Wardens
(map 1468), for F-172_demon-hunter's class. Work in progress, untested.

### Features
- Retail's loading screen (378 (Mardum) and 398 (Vault of the Wardens), `[F-179]_loadingscreens.sql`; `LoadScreen<name>.blp` and `LoadScreen<name>Wide.blp` for Mardum, VaultOfTheWardens in `patch-Mardum.MPQ`, made by `tools/models/retail_loading_screens.py`), in place of Kalimdor's
- New Demon Hunters start on Mardum among Kayn Sunfury's demon hunters (The Invasion Begins), levels 55-58: Mardum's
  quests up to Return to the Black Temple, then the Vault's from Breaking Out to Illidari, We Are Leaving, which ends
  in Shattrath (bound there), ready for Outland
- A character-creation flyby over Mardum to the start, as the Death Knight's (retail has none: Legion opens with a
  movie)
- Graveyards on both maps and retail's zone music
- Mardum (retail's map 1481, `.tele MardumtheShatteredAbyss` and a target per subarea) and the Vault of the
  Wardens (1468, `.tele VaultoftheWardens`): terrain from retail (12.1.5), their areas with retail's English names
  (zone text, exploration bits 6260 and up), lights and single-zone world maps
- Retail's map ids, as Open Azeroth's placeholder rows (F-010) have them: these rows replace OA's
- LegionCore-Reforged's (7.3.5) creatures, objects, gossip, vendors, loot and equipment on both maps, retail's phases
  as per-spawn visibility conditions (LegionCore's phase definitions and their conditions)
- The opening's quests (36): the Demon Hunter's only; Vengeance or Havoc (one of them). Retail's scenes, vehicles and
  spell clicks become talking to an NPC, using an object, killing or reaching a place; the felbat rides and the
  elevator are teleports (AzerothCore's `src/server/scripts/Custom/mardum.cpp`)

### Data
- `dbc/[F-179]_*` and `dbc/[F-179,VW]_*` (Mardum, the Vault) and their `game_tele` rows come from
  `tools/races/retail_map_port.py` (`--map 1481 --tag F-179 --directory Mardum`, `--map 1468 --tag F-179,VW
  --directory WardenPrison`, CSVs of 12.1.5.70961)
- `dbc/[F-179]_music_*.sql` from `tools/races/retail_music.py`, `[F-179]_graveyard.sql` from
  `tools/races/retail_graveyards.py`
- `dbc/[F-179]_flyby_cinematic.sql`: the flyby's camera rows; the camera, `Cameras\FlyByDemonHunter.m2`, is made by
  `tools/models/m2_flyby_camera.py` from `flyby.csv` (keys in world coordinates) and the stock FlyByDeathKnight.M2
- `sql/db-world/base/zz_[AUTO,F-179]_world_*.sql` and `dbc/[F-179]_world_*.sql` come from
  `tools/races/mardum_world_port.py` (legion_world_port.py and world_extras.py on LegionCore's world database; ids
  from 154xxxxx: guids 15400001, displays 1540000, object displays 154000, gossip 1540000)
- `[F-179]_demon_hunter_start.sql` moves F-172's start (Shattrath) to Mardum (z 60: retail's 52.6 is below the
  converted ground)
- Client files: WHE-common's `patch-Mardum.MPQ` (tiles converted by `tools/models/cata_adt_to_wotlk.py`, flight boxes
  dropped, art by mop_assets.py)
- Server files: the maps' grids, vmaps and mmaps (built 2026-12-22 into War's data dir)

### Known Issues
- Untested in game. The flyby's path is from height samples of the terrain, not seen yet; creature texts and spells of retail's scripts not ported
- Not ported: Assault on Mardum and Their Numbers Are Legion (retail's bonus objectives), the choice of Kayn or Altruis
  changes nothing, the specialization quests don't change talents
- Exploration bits are above 4095: they need the explored-zones extension (client and core since 2026-11-23)
- Needs the core with `Custom/mardum.cpp` (`patches/core/mardum.patch`; azerothcore-wotlk-256-bit has it): without it
  the quests can't be finished and Demon Hunters stay on Mardum. The phased NPCs show as quests change only with F-137's
  `quest-visibility-refresh.patch` (or the 256-bit core); otherwise after moving

### Considerations
- Keep it after F-010_patch-open-azeroth (its map rows) and F-172_demon-hunter in the manifest
