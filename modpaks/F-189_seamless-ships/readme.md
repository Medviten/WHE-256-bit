# mod-worgoblin-high-elf
## F-189_seamless-ships

### Features
- Kalibros's ship game from EsteriaWoW (mod-seamless-ocean's SeamlessShips) on F-164's seamless ocean: buy a hull from a
  Shipwright, whistle it up at sea (Ship's Whistle, 961050), steer it, walk its deck while someone else sails, fit
  cannons and fight pirates, the Alliance and Horde navies and other captains, salvage wreckage and fish from the deck
- Five tiers of hulls (creatures 9610001-9610012 and 9610060-9610077: rowboats and canoes up to the Kul Tiran and
  Forsaken battleships), each a driveable vehicle (Vehicle/VehicleSeat 914600-914864) with its crew seats and guns
- Shipwrights (9610100) at Stormwind Harbor, Booty Bay, Ratchet, Valiance Keep and Vengeance Landing, with teleports
  (`.tele Shipwright`, `ShipwrightBootyBay`, `ShipwrightRatchet`, `ShipwrightValianceKeep`,
  `ShipwrightVengeanceLanding`)
- 25,578 fixed spawns on the open sea of every sea map (9000-9032): drifting timber, floating cargo and lost
  strongboxes (9610041-9610043), pirate ships (9610050-9610057) and navy patrols (9610058/9610059). They are rolled per
  tile as in his make_ocean_fleets.py, on the tiles F-164's seamless_seas.py plans as open sea
- Cannon, broadside, boarding, hold and hearth spells 962001-962021, Salvaged Timber, Pirate Doubloons and the Ship
  Hearth (961051-961053), 40 Sailing achievements (9700-9739, category 15302) and four titles (180-183)
- Fishing at sea: area 214 (The Great Sea) is the fallback fishing loot on every sea map
- The Shipyard: decor on a ship's deck, the helm stance and the cannons' places a captain fits (the client's housing
  code: decor previews need the retail build, as housing's do)

### Needs
- F-164 (the sea maps)
- On the server: mod-seamless-ocean with its ship code and core patch (`patches/core/seamless-ships.patch` in the
  module), and `SeamlessOcean.Ships.Enable = 1` in `mod_seamless_ocean.conf`. It is off by default
- On the client: the wowdecomp-256-bit ship code (deck collision, hull and passenger poses, cannon shots) and the
  EsteriaShips addon (WHE-common `AddOns/EsteriaShips`, `/ship`); the hull models are in WHE-common's patch-A.MPQ

### Made by
- `tools/races/seamless_ships_port.py`: runs his world SQL in a scratch database and writes this modpak (world SQL,
  DBC rows, the fleet, `ships_assets.txt`). Change the script, not the generated files
- `tools/models/cata_world_assets.py --assets ships_assets.txt --dest WHE-common/patch-A.MPQ --copy`: the hull models,
  copied from the Cataclysm and Open Azeroth extracts; the two only Retail has (10ts_tuskarr_boat03,
  11xp_vrykulboat01) were fetched with `tools/models/retail_fetch.py` and converted with wotlkconv

### Left out
- His underwater terrain (a raised sea floor baked for his atlas) and his horizon ocean: they need rebaking for ours
- His Esteria-only systems: the digital inventory (stowing from it) and the shop's Esteria currency

### Untested
- Nothing of this has run in game yet
