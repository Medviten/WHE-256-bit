# mod-worgoblin-high-elf
## F-170_risen-depths

### Features
- The Risen Depths: Sirus's custom zone (their map 10001, tiles `Sirus2`), an archipelago of naga isles and a sunken
  temple, here as its own map 10001 (directory `RisenDepths`, `.tele RisenDepths`). Ported by
  `tools/models/risen_depths_port.py` from Kalibro's extract (`Risen_Depths_Extract_2026-10-04`, the newest copy of
  each file across Sirus's patch archives):
  - `dbc/[F-170]_map.sql`: the map (expansion 2, no loading screen)
  - `dbc/[F-170]_areatable.sql`: 27 areas (ids 30000 and up, explore bits 5938 and up), Sirus's Russian names
    translated (The Risen Depths, Bloodtide Island, Coralclaw Island, Telserai Temple, Shutter Island, ...); the tiles'
    area ids are renumbered to match
  - `dbc/[F-170]_worldmaparea.sql`, `dbc/[F-170]_worldmapoverlay.sql`: its zone map (30899) and 18 overlays
  - `sql/db-world/base/[F-170]_game_tele.sql`: `.tele RisenDepths`, `BloodtideIsland`, `CoralclawIsland`,
    `TelseraiTemple`
- In F-164's seamless ocean it lies in Kalimdor's empty north-eastern sea, where Sirus put it
- No creatures, objects, quests or flight paths: terrain, buildings and doodads only

### Setup
- Client: WHE-common's `patch-RisenDepths.MPQ` (the tiles, WMOs, models and textures, without Sirus's copies of stock
  files). Copy it into the client's Data folder as `patch-RisenDepths.MPQ`; don't link it (see F-134)
- Server: map 10001's `.map` files (from the tiles, as F-157's) in the worldserver's `maps/`
