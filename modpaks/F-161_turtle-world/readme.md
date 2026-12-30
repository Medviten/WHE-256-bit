# mod-worgoblin-high-elf
## F-161_turtle-world

### Features
- The "Turtle World" aura (spell 14999017) shows the Eastern Kingdoms and Kalimdor as Turtle WoW made them: 336
  tiles (173 in the Eastern Kingdoms, 163 in Kalimdor) with Gilneas, Northwind, the Grim Reaches, the Thalassian
  Highlands, Mount Hyjal, Moonwhisper Coast and Turtle's changes to 30 other zones
- Turtle's whole new islands are there for everyone, with or without the aura, as they lie in open sea and change no
  land: Balor, Crown Island, Lapidis Isle, Kazon Island, Gillijim's Isle and the Southsea Sandbar off the Eastern
  Kingdoms (69 tiles), Blackstone Island, Tel'Abim with the Jagged Isles, and Icepoint Rock off Kalimdor (47 tiles).
  Their NPCs, objects and quests are still in the phase. Tyrandas and the Isle of Eternal Autumn stay in the phase:
  their tiles also hold changed mainland
- Turtle's NPCs, objects and quests (3473 creatures, 2648 objects, 1935 quests, 4022 items, from
  mod-turtle-content's 2026-12-25 release) are in their own phase on those continents: only players with
  the aura see them or can take Turtle's quests. Everyone with the aura still sees the rest of the world
- Turtle's own maps, for everyone: the Stormwrought Ruins (818), Gilneas City (815), Dragonmaw Retreat (816),
  Windhorn Canyon (820), Crescent Grove (802), Hateforge Quarry (808), Frostmane Hollow (822), the Emerald
  Sanctum (807) and the Stormwind Vault (35), entered by their area triggers
- The 2026-12-25 release's Goblin and High Elf start zones, Thalassian Highlands, Alah'Thalas and Blackstone Island,
  with their quests (in the phase, like the rest): Turtle's race 9 is WHE's Goblin and its race 22 WHE's High Elf
  (`@GoblinMask`, `@HighElfMask`). F-193 starts them there. Turtle's starting gear, racials and language spells are left out:
  WHE's races have their own (F-005, F-023)
- Turtle's reputations (Dalaran, Theramore, Silvermoon Remnant, Revantusk Trolls, Kul Tiras, Durotar Labor Union,
  Earthen Ring, Draenei Exiles, Wardens of Time, Steamwheedle Blood Ring), flight paths, area names, buildings, sounds and object models
- The world map changes with the phase: Turtle's maps of the Eastern Kingdoms and Kalimdor and of the zones it redrew
  or added (Arathi, Stonetalon, Tirisfal, ... and Northwind, Balor, Gilneas, Tel'Abim, Hyjal, ...), with their
  explored-area overlays. With F-149, the World map shows Turtle's Eastern Kingdoms and Kalimdor too (the other
  continents stay), with their highlights (WHE-common's F-149 `WorldTurtle` art; a client from 2026-12-17 on)
- Every phase's continent maps show every island it has: Turtle's islands on the normal maps and the Cata phase's
  (Balor, Gillijim, Lapidis, Tel'Abim, Blackstone Island), the normal maps' Harandar and Open Azeroth isles on the
  Turtle phase's, with their hover areas. The normal maps' islands drawn from zone map art (Harandar, Crestfall,
  Havenswood, the Lost Isles, Kezan) are redrawn in the continent maps' plainer style, and added to the Cata phase's
- The aura lasts until cancelled (right-click) and is kept over logout and death. The Turtle Mirror (item 1619000, 1 gold from
  Narkk, the goblin pirate-supplies vendor in Booty Bay; not bound) turns it on or off: a 2 s cast, not in combat, scripted in WHE's
  `src/magic_mirror.cpp`. GMs can still use `.aura 14999017`
- Turtle World and Cataclysm World exclude each other: a mirror that turns its world on removes the other's aura
  (together, Cataclysm's tiles would win where both have one, a patchwork with Turtle's)

### Requirements
- F-010_patch-open-azeroth (the tiles replace its Eastern Kingdoms and Kalimdor tiles)
- F-152_terrain-phasing (its core patch, table and a client that draws swaps), with `TerrainPhasing.Enable = 1`
- The client files: [WHE-common](https://github.com/Medviten/WHE-common)'s `patch-TurtleWorld.MPQ` (put it in the
  client's `Data`, as a folder or packed), and this modpak's own files there (the islands' tiles, minimaps, the
  two continents' horizon, and the normal and Cata continent maps with the islands), which `deploy-dbc.sh` copies into the realm's patch. `patch-TurtleWorld.MPQ`: the swap maps `World/Maps/AzerothTurtle` and `World/Maps/KalimdorTurtle`,
  Turtle's own maps, their minimaps, world map art, and the models, buildings, textures and sounds the client lacks
  - Also Turtle's Goblin character creation scene, `Interface/Glues/Models/UI_TurtleGoblin` (copied by hand from
    Turtle's client, renamed from `ui_goblin`; its 11 textures lie loose in `Interface/Glues/Models/`, where the M2
    looks for them), for character creation's Turtle phase
- For the world maps, a client from 2026-11-30 on (wowdecomp-256-bit: phase versions of WorldMapArea rows)
- The server's terrain in its `maps/`: the swap maps 3161 and 3162 and Turtle's maps (see below)
- The islands' terrain, collision and navmesh in the server's base maps 0 and 1. With F-164, its files from 2026-12-29
  on: older ones hand players near the islands over to the sea maps, where the phase's NPCs don't exist
- Exploring Turtle's areas needs F-135's extended explored-zones field (their area bits are 16100 and up)

### Building it
```
# releases from 2026-12-25 ship only client/patch-*.mpq: unpack them (in load order) where the tools look
python -I tools/models/mpq_unpack.py "<mod-turtle-content>/client/Extracted MPQ files" \
  <mod-turtle-content>/client/patch-r.mpq <mod-turtle-content>/client/patch-y.mpq <mod-turtle-content>/client/patch-z.mpq
# the module's SQL and client tables -> this modpak; the id moves for the client tool
python -I -X utf8 tools/races/turtle_world_port.py <mod-turtle-content> --remap D:/wow-scratch/turtle/remap.json \
  --art-out <WHE-common>/patch-TurtleWorld.MPQ                     # also the world map art
# F-149's World map with Turtle's continents (World art of the Turtle 3.3.5 port in References)
python -I tools/models/phase_world_map.py Turtle <WHE-common>/patch-TurtleWorld.MPQ
# every phase's continent maps with every island it has (after the port's --art-out): the Turtle phase's in
# patch-TurtleWorld.MPQ, the normal and Cata maps in WHE-common's modpaks/F-161_turtle-world (after F-153 and F-162)
python -I tools/models/phase_map_layers.py <WHE-common> <client Data>/enUS/patch-enUS-3.MPQ \
  <client Data>/patch-OA-maps.MPQ "<mod-turtle-content>/client/Extracted MPQ files/Interface/WorldMap" \
  D:/wow-scratch/turtle/remap.json "modpaks/F-161_turtle-world/dbc/[F-161]_worldmaparea.sql" --preview <dir>
# patch-y (extracted) -> WHE-common/patch-TurtleWorld.MPQ, minimap md5translate rows
python -I -X utf8 tools/models/turtle_client.py "<mod-turtle-content>/client/Extracted MPQ files" \
  <WHE-common>/patch-TurtleWorld.MPQ D:/wow-scratch/turtle/remap.json \
  --sql "modpaks/F-161_turtle-world/dbc/[F-161]_md5translate.sql"
# Turtle's tiles have 4-bit alpha maps; the swaps are read with Open Azeroth's WDT flags (0xe, big alpha)
python -I tools/models/adt_big_alpha.py <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/AzerothTurtle \
  <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/KalimdorTurtle
# Turtle's uniqueIds clash among its tiles and with the base map's (objects come and go as tiles stream): own range
python -I tools/models/adt_unique_ids.py 0x46100000 <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/AzerothTurtle \
  <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/KalimdorTurtle
python -I tools/models/adt_strip_empty_mcsh.py <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/<each map>
# the islands -> modpaks/F-161_turtle-world, for everyone; also cuts them out of F-153's and F-173's swap tiles
python -I tools/models/turtle_islands.py <WHE-common> <base dir, see the script> \
  "modpaks/F-161_turtle-world/dbc/[F-161]_md5translate.sql" "modpaks/F-153_cata-world-phase/dbc/[F-153]_md5translate.sql"
# last, as the WDTs list the swap maps' tiles. F-153's and F-173's change too, but keep their own flags (0x6)
python -I tools/models/swap_wdt.py <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/AzerothTurtle <Open Azeroth's Azeroth.wdt>
python -I tools/models/swap_wdt.py <WHE-common>/patch-TurtleWorld.MPQ/World/Maps/KalimdorTurtle <Open Azeroth's Kalimdor.wdt>
# server, in the worldserver's DataDir (reads the base map's .map files and dbc/LiquidType.dbc):
python3 swap_server_maps.py 3161 AzerothTurtle <DataDir> --base-map 0 --own-area
python3 swap_server_maps.py 3162 KalimdorTurtle <DataDir> --base-map 1 --own-area
python3 swap_server_maps.py 818 Balor <DataDir> --new-map        # and 815 Giln, 816 Dragonmaw, 820 MooCanyon,
                                                                  # 802 Grove, 808 Hateforge, 822 FrostmaneCaverns,
                                                                  # 807 EmeraldSanctum
python3 swap_server_maps.py 0 <the islands' Azeroth tiles> <DataDir> --new-map     # and 1 with Kalimdor's
# collision: vmap4_extractor and vmap4_assembler on a game folder with only these tiles, then for 000, 001, 3161, 3162:
python3 vmap_add_tile.py <old .vmtree> <new .vmtree> <out> <new .vmtile>...
# navmesh of each new or changed tile; also copy the .mmap of 3161 and 3162, whose tile limit grows
mmaps_generator <map> --tile <x>,<y>
```

### Ids
- Phase bit 0x20000000 (the aura's misc value 0x20000001 keeps phase 1); spell 14999017 "Turtle World"
- Turtle Mirror: item, Item.dbc display and SpellIcon 1619000, spell 14999018 (Highborne Soul Mirror icon)
- Maps 3161 `AzerothTurtle` and 3162 `KalimdorTurtle` (swap maps only, never entered); Turtle's maps keep their ids
- Turtle's ids stay where nothing else uses them. Moved: 613 creature entries F-133/F-134 use (to 1610000 and up),
  280 items (1610000 and up), 59 creature loot ids (1615000 and up), 287 quest ids the retail map ports use (1610000 and up), 204 area ids retail or another modpak uses (30000 and up: retail's ports keep retail's ids; below 32768 for quest_template.QuestSortID),
  18 flight masters (to free ids, past 448 too: WHE's core has room for 2048 nodes); renumbered: WMOAreaTable (1610000), taxi paths (16100), path points
  (1610000). Area exploration bits 16100 and up. Reputation indices 189-198
- Turtle's ranges as the module has them: spawn guids 9100001-9999999, quests 39001-80755, objects 12843-6000004,
  area triggers 5900-5932, graveyards 1900-1921

### Known Issues
- Not tried in game yet
- World maps as F-153's (WorldMapArea 16100 + Turtle's id, overlays 161000 + Turtle's id): only the continent the
  player is on shows Turtle's maps; Crescent Grove and Frostmane Hollow have no world map art in Turtle's patch
- `--new-map` writes an empty vmtree: a new Turtle map has no building collision until its vmaps are extracted
- Icepoint Rock lies north of Kalimdor's continent map, so no continent map shows it; its zone map works for everyone
- The continent maps' Open Azeroth and Harandar islands (in the Turtle phase, and redrawn plainer on the normal maps)
  are placed by hand-picked rectangles in `phase_map_layers.py`: if their art moves, the rectangles must too. The
  normal Eastern Kingdoms map is drawn on F-162's, so a realm with this modpak and without F-162 still shows Harandar
- Balor's pale ground on the continent maps is darkened toward its own land colour (`DIM` in `phase_map_layers.py`),
  so it doesn't look highlighted; the Turtle phase's Vashj'ir keeps a faint smudge where the normal map's label was
- Balor's terrain tiles (Azeroth 23–26 × 45–47) replace Open Azeroth's Vashj'ir seabed tiles for everyone: the south
  of Vashj'ir (Abyssal Depths, Shimmering Expanse, Kelp'thar) is open Turtle sea floor or Balor land
- Left out: Turtle's Deadmines, Wailing Caverns and Zul'Farrak changes (it changes their stock WMOs and tiles, which
  would apply to everyone), Turtle's height fixes and removals of stock spawns where its terrain differs (stock NPCs
  stand where Open Azeroth's ground is), its sky lights on the continents, and every client file the client already
  has under the same name (Turtle's changed stock WMOs and re-saved textures)
- Stock NPCs Turtle gives quests to get the quest-giver flag and SmartAI for everyone; the quests themselves are
  phase-only (CONDITION_PHASEMASK)
- Turtle's item and quest race masks are stock 3.3.5a's Alliance and Horde: they become WHE's `@AllianceMask` and
  `@HordeMask`
