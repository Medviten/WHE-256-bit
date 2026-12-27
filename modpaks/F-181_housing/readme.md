# mod-worgoblin-high-elf
## F-181_housing

### Features
- Kalibros's player housing (EsteriaWoW's mod-esteria-housing): a house of your own in a neighborhood, rooms you add
  and lay out, decor you place, plot exteriors and fixtures, neighborhoods, shops and commissions, adventure decor
  (training dummies, portals, meeting stones), collections (trophies, mounts, mannequins, library, pet habitats),
  household services (storage, crafting stations, the House Hearthstone) and homes in the open world. This modpak is
  its data; the code is the server module and the client (see Setup)
- Retail's housing maps as visitable maps, retail 12.1.5.70961's tiles converted to 3.3.5a (flight boxes off):
  Founder's Point (2735, Alliance, 210 tiles, `FoundersPoint`), Razorwind Shores (2736, Horde, 225 tiles,
  `RazorwindShores`) and Home Interior (2783, 25 flat tiles, `HomeInterior`), each an instance (`[F-181]_map.sql`,
  `[F-181]_mapdifficulty.sql`, `instance_template`)
- Retail's zones and subzones (`[F-181]_areatable.sql`: 3 zones, 17 subzones, retail's ids, which Kalibros's code and
  rows name) with his flags (`[F-181]_zones_flags.sql`: sanctuaries; a house also rests), WMO areas
  (`[F-181]_wmoareatable.sql`)
- Minimaps, and the neighborhoods' world maps (retail's UiMaps 2401 and 2402, no overlays); retail's loading screens
  (900-902, Kalibros's images)
- His world data, made by `tools/races/housing_port.py` (`zz_[AUTO,F-181]_*.sql`, `dbc/[F-181]_*.sql`): the decor
  catalog (2,866), room kits, kinds, themes and stairs, plot exteriors, styles and fixtures, the 110 plots and their
  cornerstones, portal destinations; 3,830 objects (decor and house pieces), 6,907 creature templates (the merchant
  and mannequin pools), the Housing Steward, the House Hearthstone and the three home spells

### Setup
- Server: the module `mod-esteria-housing` (Medviten's copy of Kalibros's, `D:\GitHub\Modules\mod-esteria-housing`)
  in the core's `modules/`, the core's housing hooks (azerothcore-wotlk-256-bit), and `EsteriaHousing.Enable = 1` in
  `esteria_housing.conf`. The module creates its character tables itself (its `data/sql/db-characters`) when the
  worldserver starts
- Server maps: maps 2735, 2736 and 2783's `.map` files and empty `.vmtree`s in the worldserver's DataDir (from the
  tiles: `python tools/models/swap_server_maps.py <map> <WHE-common>/patch-Housing.MPQ/World/Maps/<dir> <DATA_DIR> --new-map`). No vmaps or mmaps
- Client: wowdecomp-256-bit (its housing code; CVar `housingEnabled`), WHE-common's `AddOns/EsteriaHousing` and
  `patch-Housing.MPQ` (tiles, minimaps, models the tiles place, world maps, loading screens). Copy it into the
  client's Data folder; don't link it (see F-134). Some buildings the tiles place are in other modpaks' patch folders
  (Kul Tiras docks, Broken Isles shipwrecks: `patch-KulTiras.MPQ`, `patch-BrokenIsles.MPQ`) and aren't repeated here
- Decor and house pieces are retail's own models (`retail\<FileDataID>.m2` / `.wmo`), which the client reads at run
  time through its retail layer (`Data\Retail\RetailCasc.ini`: shipped files, its cache, then CASC or the CDN): where
  that has no copy of a piece, it doesn't show
- Turn it on in the manifest after F-010

### Considerations
- Ids moved off WHE's: his decor GameObjectDisplayInfo 60000-65999 is 134000-139999 here (F-161 Turtle World has
  51808-63187), his spawn guids 9500000+ are 15300001+ (F-161 again; AC stops the world past 0xFFFFFF). His template
  entries (9500000-9509999), spells (9500100-9500102), item (9500200), creature displays and models stay his
- Left out: his AreaTable rows (retail's are used, same ids), map 35 (his early phases' stand-in) and his GLB house
  styles (`housing_glb_houses_world.sql`: not in his stage order, and its `World\Esteria\Houses` models are built by
  his ArcadeProp tool, not shipped)
- Retail decor assets: Kalibros's docs keep them "dev-only until a distribution decision"; the same question stands
  here
- Area bits from `retail_zones_port.py` (above 4095: needs the 16384-bit explored-zones core)
- Untested in game; 256-bit flavour only
