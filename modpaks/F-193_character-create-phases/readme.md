# mod-worgoblin-high-elf
## F-193_character-create-phases

### Features
- A phase row at the top of Character Creation: a new character can start in the normal world or in Turtle WoW's
  (F-161), the Cataclysm's (F-153) or WoW Forever's (F-173). Always unlocked, no mirror has to be bought first
- Only the phases the realm has (its Map.dbc has their terrain swap maps) and the client has the files of are offered.
  With none, or for race and faction changes, there is no row
- The character has the phase's aura from its first login, and that phase's mirror in its bags to turn it on and off
- Start positions by phase (`playercreateinfo_phase`), where the character is bound too. In the Cataclysm phase Gnomes
  and Mechagnomes start in Gnomeregan, Trolls and Zandalari Trolls on the Echo Isles, with F-175's quests; in Turtle WoW's, Goblins on Blackstone Island
  and High Elves in the Thalassian Highlands. Every other race starts where it does normally
- Those starts have the flyby and narration Cataclysm or Turtle WoW made for that start (`playercreateinfo_phase`'s
  `cinematic`, `dbc/[F-193]_phase_start_cinematics.sql`), each ending at it or just short of it
- Characters who start in Acherus, Kezan or Gilneas get the mirror but not the aura: quests there move the player out
  of phase 1, which the aura would keep visible. They use the mirror once they have left
- With F-141, Gnomes and Trolls have Cataclysm's creation scenes only while Cataclysm is chosen, and the Dwarf and Orc
  ones otherwise. The character select screen does not know a character's phase, so it always shows the Dwarf and Orc
  ones

### Requirements
- F-152_terrain-phasing with `TerrainPhasing.Enable = 1`, and at least one of F-153, F-161 and F-173
- `patches/core/character-create-phases.patch` (after F-013's and F-152's) and a recompile.
  [azerothcore-wotlk-256-bit](https://github.com/Medviten/azerothcore-wotlk-256-bit) already has it
- The wowdecomp client from 2026-12-29 on, or `patches/client/character-create-phases.patch`. Older clients show no row, and
  one without 2026-12-30's change can drop a new Cataclysm Gnome or Troll through the ground
- The four `Cameras/*.m2` also in the server's `Cameras/` folder, or creatures along the flights stay invisible
- The client files in WHE-common: this modpak's `Phase_CharacterCreate.lua`, `Cameras/` and `Sound/CinematicVoices/`, and the shared `patch-A.MPQ` with its line
  in `GlueXML.toc`

### How it works
The client sends the phase in `CMSG_CHAR_CREATE`'s outfit byte, which stock clients always send as 0 and the server
ignored. The server looks it up in `character_create_phase` and refuses a phase the realm lacks. The table is read at
startup.

To add a start position: a row in `playercreateinfo_phase`. Death Knights and Demon Hunters keep their own starts.

Cataclysm's cameras (file ids 116905 and 116911, `CinematicCamera` 279 and 251 of 4.4.2) were converted with
`tools/models/m2_camera_to_wotlk.py`; Turtle's are its 3.3.5 port's `flybygoblin.m2` and `flybyelf.m2` as they are.

To add a phase: a row in `character_create_phase` and a line in `Phase_CharacterCreate.lua`, with the same id.

### Known Issues
- Not tried in game yet
- Only the Eastern Kingdoms and Kalimdor differ between the phases, so other starts look the same until the character
  goes there
