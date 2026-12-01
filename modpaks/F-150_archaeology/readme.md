# mod-worgoblin-high-elf
## F-150_archaeology

### Features
- Cataclysm's Archaeology, ported from the 4.0.6a client DBCs by `tools/races/cata_archaeology_port.py` (regenerate
  the files with it rather than editing them): so far the client data only, the first part of the port
- The research tables 3.3.5a doesn't have, in Cataclysm's layout: 9 races (ResearchBranch), 133 artifacts
  (ResearchProject, 32 rare) and 184 dig sites (ResearchSite) with their outlines (QuestPOIBlob / QuestPOIPoint)
- Skill 794 Archaeology, a secondary skill every race and class can learn, ranks 75 to 525; the seven Archaeology rank
  spells, Survey and the 133 solve spells
- The nine fragment currencies (category 82, Archaeology). 3.3.5a currencies are items, so each has one: items
  190384-190401 (190000 + the currency id), known-currency bits 30-38
- The artifacts and keystones: 141 Cataclysm items (item_template and Item.dbc), with their displays
- Cataclysm's ids throughout, except spell icons: other modpaks use Cataclysm's SpellIcon ids for other icons, so the
  new ones are 15000001 and up

### Requirements
- DBCTool with the research tables' metas (`meta/research*.meta.json`, `meta/questpoi*.meta.json`) and a
  `build-dbc.sh` that exports tables 3.3.5a lacks (2026-11-27 on)
- F-016_mod-dark-iron-dwarf from 2026-11-27 on: its racial skill moved from 794 to 2597. Dark Iron characters made
  before get their racials back at login and keep 794 as Archaeology (it can be unlearnt)
- WHE-common's icons (`patch-A.MPQ/Interface/Icons`, from the Cataclysm client)

### Core patch
`patches/core/item-required-skill.patch`: AzerothCore takes an item's `RequiredSkill` only below `MAX_SKILL_TYPE`
(789), so it dropped Archaeology (794) from the MoP and Cataclysm items that need it, with an error each. The patch
checks that SkillLine.dbc has the skill instead. No setting; build-patch.sh includes it while F-150 is in the manifest.

### Known Issues
- Not playable yet: no server side (dig sites, Survey, finds, solving) and no client UI (Archaeology frame, dig sites
  on the world map)
- Survey's effect is a dummy: Cataclysm's effect 105 (survey) summons a gameobject in 3.3.5a
- The rewards' mount, pet and toy spells aren't ported (nor their creatures), so those items don't do anything yet
- The 7 dig sites in Southern Barrens and the Cape of Stranglethorn are on the Barrens and Stranglethorn maps (no
  modpak has those Cataclysm zones)
- Terrain (checked 2026-11-28 against the test client's Eastern Kingdoms and Kalimdor tiles, a 15-yard grid inside
  each outline; Outland and Northrend are stock, as in Cataclysm): all 126 sites there have ground, mostly in their
  zone. Partly under water: lake, swamp and shore sites (Sunken Temple, Misty Reed, Nazj'vel, Ruins of Stardust, Ruins of
  Arkkoran, Ethel Rethor, Oneiros, River Delta and others), and Slitherblade Shore entirely (stock's Desolace coast
  there is sea too). The three Vashj'ir sites are on the sea floor, as in Cataclysm. Grim Batol's ground has Wetlands'
  area ids, not Twilight Highlands'. The server side has to put finds on dry ground (or under water in Vashj'ir)
- The archaeology frame's art (`Interface\Archeology`: race badges, rare artifact sketches) isn't in WHE-common yet;
  it comes with the UI
- 256-bit only so far
