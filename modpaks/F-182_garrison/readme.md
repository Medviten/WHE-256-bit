# mod-worgoblin-high-elf
## F-182_garrison

### Features
- Kalibros's Draenor garrison (EsteriaWoW's mod-esteria-garrison, from UWoW's): every character owns one from
  creation. Alliance's Lunarfall (tiers 1158, 1331, 1159), Horde's Frostwall (1152, 1330, 1153). Plots and buildings,
  blueprints, construction, followers, missions, shipments and work orders, garrison resources, tier upgrades. Opened
  from the Housing UI's Neighborhood window (**Garrison** button) or `/garr`; `.garrison` commands. This modpak is its
  data; the code is the server module and the client (see Setup)
- Walking off the garrison's tile puts you on Draenor (F-145, map 1116) at the same spot, and the owner walking back
  onto it goes into their garrison: both in Retail's coordinates, so nothing moves
- Retail's six garrison maps, retail 12.1.5.70961's tiles converted to 3.3.5a (flight boxes off), one tile each, under
  Retail's directories (as F-010 names them): `SMVAllianceGarrisonLevel1`, `SMVAllianceGarrisonLevel2new`,
  `SMVAllianceGarrisonLevel2`, `FWHordeGarrisonLevel1`, `FWHordeGarrisonLeve2new`, `FWHordeGarrisonLevel2`;
  minimaps, WMO areas, and each tier's world map (retail UiMapArt 602-604, 613, 614, 626)
- His world data, made by `tools/races/garrison_port.py` (`zz_[AUTO,F-182]_*.sql`, `dbc/[F-182]_*.sql`): his 46
  `db2_*`/`garrison_*` tables (buildings, plots, followers, abilities, missions, encounters, shipments), 469 creature
  and 933 object templates, 684 + 759 spawns with their waypoints, trainers, vendors, gossip; maps, map difficulties,
  his zones and world maps, displays and models

### Setup
- Needs F-145 (Draenor): the garrison's outside, and the displays and zones both share come from it
- Server: the module `mod-esteria-garrison` (Medviten's copy of Kalibros's, `D:\GitHub\Modules\mod-esteria-garrison`)
  in the core's `modules/`, the core's garrison hooks (azerothcore-wotlk-256-bit: opcodes 0x54A-0x54C, the owner
  instance branch), and `EsteriaGarrison.Enable = 1` in `esteria_garrison.conf`. The module creates its character
  tables itself (its `data/sql/db-characters`) when the worldserver starts
- Server maps: the six maps' `.map` files and empty `.vmtree`s in the worldserver's DataDir (from the tiles:
  `python tools/models/swap_server_maps.py <map> <WHE-common>/patch-Garrison.MPQ/World/Maps/<dir> <DATA_DIR> --new-map`).
  No vmaps or mmaps
- Client: wowdecomp-256-bit (its garrison code; CVar `garrisonEnabled`), WHE-common's `AddOns/EsteriaGarrison` and
  `AddOns/Blizzard_GarrisonUI` (window art; keep its `Blizzard_GarrisonUI.toc.bak` as it is: a `.toc` would load an
  older architect window over his) and `patch-Garrison.MPQ`. Copy it into the client's Data folder; don't link it (see
  F-134)
- Creatures and objects are retail's own models (`retail\<FileDataID>.m2` / `.wmo`), which the client reads at run
  time through its retail layer (`Data\Retail\RetailCasc.ini`), as F-181's decor
- Turn it on in the manifest after F-145

### Considerations
- Ids: his custom entries (9601100-9604999), spawn guids (5100000-5100823) and waypoints (51000190+) are free in WHE
  and stay his. Displays and zones F-145 also has use F-145's rows (his dropped); those another modpak also has (retail
  ids other ports share, and custom ids such as F-161's) move: object displays to 140000+, creature displays to
  140000+, creature models to 14000+
- Kalibros keeps his garrisons in Draenor's own frame in a seamless sea (X - 14 tiles, Y - 11 tiles); here they keep
  Retail's frame (the module's `kGarrisonFrameX/Y` are 0, its Draenor is 1116) and his `garrison_draenor_frame*.sql`
  isn't applied
- His client spoke first (0x54A, which drops the connection on a server without the module); WHE's client sends
  nothing until the server has sent a state, which the module does at login
- Untested in game; 256-bit flavour only
