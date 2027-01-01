# mod-worgoblin-high-elf
## F-175_cata-world-content

### Features
- F-153's "Cataclysm World" aura (spell 153001) now brings Cataclysm's NPCs, objects and quests along with its
  terrain: the old world's zones of the Eastern Kingdoms and Kalimdor as Cataclysm 4.3.4 had them (Project
  Neltharion's world database), in phase 0x40000000. Players without the aura keep WotLK's world, unchanged
- 72 zones: every zone of maps 0 and 1 Cataclysm has spawns in, from Elwynn Forest, Durotar and the capitals to the
  Barrens (and the Southern Barrens), flooded Thousand Needles, Azshara, Darkshore, Desolace, Stranglethorn (and the
  Cape), the Ruins of Gilneas and Silithus, and Cataclysm's new zones Open Azeroth has the terrain of: Mount Hyjal,
  Uldum, the Twilight Highlands and Vashj'ir (Kelp'thar Forest, the Shimmering Expanse, the Abyssal Depths). Left
  out: Gilneas (F-130, on map 654) and GM Island
- Vashj'ir is for everyone, not only the phase: its story (the naga, Ozumat, Neptulon) never needs Deathwing. Its
  NPCs, objects, quests and quest phases, the two "Call of Duty" quests that lead there (Recruiter Burns in Stormwind,
  Commander Thorak in Orgrimmar) and those two NPCs are seen without the aura. Mount Hyjal (Deathwing's Twilight's
  Hammer and Ragnaros), Uldum (the Neferset serve Deathwing) and the Twilight Highlands (the Worldbreaker) stay in
  the phase (`OPEN_ZONES` in the generator)
- Neltharion's vendor Gnomey, with his green glow and crates in the starting zones, is in F-138_gnomey-helper instead
- Graveyards of the new zones: Cataclysm's 33 (Neltharion's zone links, 4.0.6a's places) on ids 1750000 + Cataclysm's
  id, for everyone, with their spirit healers' spawns; the 11 with no healer in Neltharion's data (Vashj'ir's 10 among
  them) get one each (Mount Hyjal's two Turtle graveyards from F-161 keep their phase-only healers)
- Spawns: a Cataclysm NPC or object with a stock (or WHE) spawn of the same entry within 10 yards is that spawn, and
  stays for everyone. Cataclysm's other spawns (about 93,000 creatures and 44,000 objects) are added in the phase;
  the stock spawns of those zones Cataclysm has nothing at (about 33,000 creatures and 19,000 objects) are hidden from
  players with the aura (object visibility conditions: a hidden creature can't see, aggro or attack them either).
  WHE's own spawns are never hidden
- **Spells:** a spell stock has target or cast conditions for keeps them. Only this modpak's own creatures are added to
  them (`75_stock_spell_targets`)
- Quests: a quest stock has under the same id and title stays stock's, for everyone (about 3300). Cataclysm's new
  quests (about 4500, 261 of them Vashj'ir's, for everyone) and the ones it rewrote under a stock id (about 300, as copies on new ids) are offered only in
  the phase; the stock quests of those zones Cataclysm dropped or rewrote (300) are not offered there
- Creatures and objects stock has under the same id and name keep stock's template and get Cataclysm's quests;
  Cataclysm's own come with their SmartAI, texts, gossip, loot, vendors, trainers, vehicles and spell clicks.
  Cataclysm's spells (3211), items (5776) and their displays and NPC voices stock lacks come from the 4.0.6a client
  data, creature and object displays from 4.3.4's
- Cataclysm's in-zone quest phases (phase_definitions in 23 zones) apply only with the aura

### Requirements
- F-153_cata-world-phase (the aura and its terrain) with what it needs: F-152_terrain-phasing, F-010
- The client files are in WHE-common's `patch-CataWorld.MPQ` (F-153's patch: copy it into the client again)
- F-013's core patch (PhaseMgr, the `phase_definitions` table) with `GoblinStartZone.Enable = 1`: it reads the zones'
  phase definitions only then
- Regenerate it when other modpaks add spawns on maps 0 and 1 or creatures, objects or quests: the generator compares
  Cataclysm's rows with a snapshot of a realm that has them (the SQL here comes from the 256-bit realm's snapshot of
  2026-12-21)

### Ids
- Spawn guids 17500000-17999999 (creatures and objects), waypoint paths 175000000+, gossip menus and npc_text
  17500000+
- Creatures, objects and quests whose ids stock or another modpak has for something else: copies on 1750000+.
  Everything else keeps Cataclysm's id
- Vehicles another modpak has under the same id are that vehicle (retail ids); others keep Cataclysm's

### Building it
```
# on the server, read-only: what the realm already has (stock + its modpaks)
bash tools/races/cata_world_snapshot.sh /games/wow/256-bit-ac/etc/worldserver.conf /tmp/cwsnap
# back on the PC (the dump is Project Neltharion's source/sql/base/world.zip, unpacked)
python -I -X utf8 tools/races/cata_world_port.py <snapshot dir> --world <world.sql> --cache <pickle>
```
Then `python -I -X utf8 tools/models/cata_world_assets.py --copy --convert` copies or converts the client files the
displays and items name (`cata_assets.txt` and the item displays) into WHE-common. When that added creature models, run
the generator again: a display whose model neither WHE-common nor the stock client has falls back to 646.

The generator replaces `dbc/` and `sql/` here and prints what it left out (spells, items, displays, scripts nothing has). The
snapshot may come from a realm F-175 is already applied to: the ids this modpak's own SQL defines don't count as
existing.

### Known Issues
- Not tried in game; the world SQL loads into an empty copy of the 256-bit schema without errors, the dbc/ SQL is
  untested
- No C++ scripts come over: Neltharion's scripted quests (escorts, event controllers, vehicles with scripts: 226
  script names) are listed by the generator, not fixed, and those quests may not complete
- The converted models are checked for missing textures and skins, not looked at in game. The Sunwell fire barrier lost
  its Cataclysm shaders (default combiner)
- 23 armour textures and icons the item displays name are in no client (mostly one-sex textures)
- 1909 items 4.0.6a doesn't have (4.1-4.3 items) are left out, with the loot, vendor and reward rows that name them;
  632 spells neither stock nor 4.0.6a has (Neltharion's server spells, 4.1+ spells) likewise, with the SmartAI,
  auras and conditions that use them
- Cataclysm's world drops (loot references) aren't ported; stock's references stay where stock's templates are used
- Creatures path on the base navmesh (F-153 has no swap navmesh): where the ground changed a lot, NPCs walk on what
  the phase shows as water or air
- GMs see every phase in the 23 zones with phase definitions (PhaseMgr gives them all), the stock and Cataclysm
  versions at once
- "Call of Duty" is a scripted boat ride in Cataclysm (the kraken pulls the ship down); without the script, get to
  Erunak Stonespeaker in Kelp'thar Forest yourself (Open Azeroth's Vashj'ir is reachable by flying and swimming)
- Open Azeroth edited some of the new zones' terrain; spawns there are Cataclysm's positions, not checked against it
- Cities whose buildings Cataclysm changed but F-153's tiles don't (they only swap where the terrain differs) may
  show Cataclysm's NPCs at WotLK's buildings
