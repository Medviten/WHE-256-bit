# mod-worgoblin-high-elf
## F-178_forever-world-content

### Features
- F-173's Forever Mirror aura (spell 14999020, phase 0x10000000) now brings WoW Forever's NPCs, objects and quests
  along with its terrain: what Forever (TrinityCore-Forever's world database: TrinityCore's TDB 1210 with its Classic
  and Forever changes) adds to the Eastern Kingdoms and Kalimdor. Players without the aura keep the world as it is
- Forever is Classic, so most of it is stock's already: of its 70,000 creature and 54,000 object spawns on maps 0 and 1,
  64,000 and 46,000 have a spawn of the same creature or object within 500 yards on the realm. Those are that NPC
  (sniffed a little elsewhere) and stay stock's, for everyone. The rest (about 5,300 creature and 6,400 object
  spawns of 1,170 creatures and 1,550 objects the realm lacks there) are added in the phase. Nothing stock is hidden
- Quests: the realm's quests keep their ids and stay as they are (10,800 of Forever's have the same id and title).
  The 253 that Forever's NPCs give, the realm lacks and work without scripts (197 of them Forever's own, ids 90000
  and up) are offered only in the phase, at Forever's quest level (from three levels below it), with stock money for
  that level and XP difficulty. Their givers and takers are the new NPCs or the realm's own of the same name; the
  items they need from the realm's NPCs drop from those NPCs for players on the quest
- Creatures: Forever's levels (Classic's), loot, equipment (stock "Monster -" items), gossip and the stock items
  their vendors sell; displays and models from Forever 1.60.1 (art in WHE-common's `patch-ForeverWorld.MPQ`)

### Requirements
- F-173_forever-world (the Forever Mirror and its terrain) with what it needs: F-152_terrain-phasing, F-010
- The client files are in WHE-common's `patch-ForeverWorld.MPQ` (F-173's patch: copy it into the client again)
- Regenerate it when other modpaks add spawns on maps 0 and 1 or creatures, objects or quests: it compares Forever's
  rows with a snapshot of a realm (the SQL here comes from the 256-bit realm's snapshot of 2026-12-21, as F-175's)

### Ids
- Spawn guids 17800000+ (creatures and objects), gossip menus and npc_text 17800000+, displays 1780000+, object
  displays 178000+
- Creatures and objects keep Forever's ids, but for retail ids a custom modpak uses (renumbered from 17800000)
- Quests keep Forever's ids; Forever's own on ids another modpak defines (F-161's Turtle quests) move to 1780000+

### Building it
```
# Forever's world tables (TDB 1210 + TrinityCore-Forever's sql/custom/world), once
python -I -X utf8 tools/races/forever_world.py <TDB pickle with forever_world.TABLES> <TrinityCore-Forever>/sql/custom/world <forever_full.pickle>
# the realm's snapshot as for F-175 (tools/races/cata_world_snapshot.sh), then
python -I -X utf8 tools/races/forever_world_port.py --full <forever_full.pickle> --snapshot <snapshot dir> --csv <Forever 1.60.1.71139 CSVs>
# art: the files wi_assets.txt lists
python -I -X utf8 tools/models/mop_assets.py modpaks/F-178_forever-world-content <stage> --common-out <WHE-common>/patch-ForeverWorld.MPQ --version 1.60.1.71139 --fetch --convert
```
then the fix-ups (`mop_m2_env.py`, `mop_m2_nobatch.py`, `m2_retail_shaders.py --source <stage>`) and `--install`.

### Known Issues
- Not tried in game; the world SQL loads into an empty copy of the 256-bit schema without errors, the dbc/ SQL is
  untested
- No SmartAI or C++ scripts (90 creatures had SmartAI), waypoint paths, creature texts or quest POIs. Quests that need
  them are left out (the generator lists them: talk-to objectives, scripted credits, items given by scripts)
- No trainers or flight paths of Forever's: stock's stay
- The realm's NPCs that give a Forever quest keep their template: one without the quest giver flag shows no "!"
