-- Written by hand (2026-12-24), as F-169's.

-- Emerald Dream (Dragonflight's map 2548, retail directory "2548", here `EmeraldDreamDF`; directory not `EmeraldDream`, stock map 169's): expansion 2, which a 3.3.5 account may
-- enter (the core refuses expansion 5+); retail's loading screen 612 ([F-185]_loadingscreens.sql)
DELETE FROM `map` WHERE `id` = 2548;
INSERT INTO `map` SET
  `id` = 2548,
  `directory` = 'EmeraldDreamDF',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Emerald Dream',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 612,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;

-- Emerald Dream: normal difficulty
DELETE FROM `mapdifficulty` WHERE `id` = 2548;
INSERT INTO `mapdifficulty` SET
  `id` = 2548,
  `map_id` = 2548,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';
