-- Written once by a scratch script (2026-12-24) for Season of Discovery's maps, terrain only; edit by hand.
-- Classic Era 1.15.9.71313's map ids, numbered directories renamed. All open-world (instance_type 0) for now, as
-- the server has no instance_template for them; expansion 2, which a 3.3.5 account may enter. Loading screens 630+
-- are Classic Era's ([F-188]_loadingscreens.sql), the rest stock's (3 Kalimdor, 4 Eastern Kingdoms, 42, 197).

-- The Searing Basin
DELETE FROM `map` WHERE `id` = 2720;
INSERT INTO `map` SET
  `id` = 2720,
  `directory` = 'SearingBasin',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'The Searing Basin',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 4,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2720;
INSERT INTO `mapdifficulty` SET
  `id` = 2720,
  `map_id` = 2720,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Demon Fall Canyon
DELETE FROM `map` WHERE `id` = 2784;
INSERT INTO `map` SET
  `id` = 2784,
  `directory` = 'DemonFallCanyon',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Demon Fall Canyon',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 630,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2784;
INSERT INTO `mapdifficulty` SET
  `id` = 2784,
  `map_id` = 2784,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- The Tainted Scar
DELETE FROM `map` WHERE `id` = 2789;
INSERT INTO `map` SET
  `id` = 2789,
  `directory` = 'TaintedScar',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'The Tainted Scar',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 632,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2789;
INSERT INTO `mapdifficulty` SET
  `id` = 2789,
  `map_id` = 2789,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Storm Cliffs
DELETE FROM `map` WHERE `id` = 2791;
INSERT INTO `map` SET
  `id` = 2791,
  `directory` = 'StormCliffs',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Storm Cliffs',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 631,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2791;
INSERT INTO `mapdifficulty` SET
  `id` = 2791,
  `map_id` = 2791,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- The Crystal Vale
DELETE FROM `map` WHERE `id` = 2804;
INSERT INTO `map` SET
  `id` = 2804,
  `directory` = 'CrystalVale',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'The Crystal Vale',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 640,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2804;
INSERT INTO `mapdifficulty` SET
  `id` = 2804,
  `map_id` = 2804,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Shadow Hold
DELETE FROM `map` WHERE `id` = 2806;
INSERT INTO `map` SET
  `id` = 2806,
  `directory` = 'ShadowHold',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Shadow Hold',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 3,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2806;
INSERT INTO `mapdifficulty` SET
  `id` = 2806,
  `map_id` = 2806,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Burning of Andorhal
DELETE FROM `map` WHERE `id` = 2807;
INSERT INTO `map` SET
  `id` = 2807,
  `directory` = 'BurningOfAndorhal',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Burning of Andorhal',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 42,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2807;
INSERT INTO `mapdifficulty` SET
  `id` = 2807,
  `map_id` = 2807,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Starfall Barrow Den
DELETE FROM `map` WHERE `id` = 2817;
INSERT INTO `map` SET
  `id` = 2817,
  `directory` = 'StarfallBarrowDen',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Starfall Barrow Den',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 3,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2817;
INSERT INTO `mapdifficulty` SET
  `id` = 2817,
  `map_id` = 2817,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Nightmare Grove
DELETE FROM `map` WHERE `id` = 2832;
INSERT INTO `map` SET
  `id` = 2832,
  `directory` = 'NightmareGrove',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Nightmare Grove',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 641,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2832;
INSERT INTO `mapdifficulty` SET
  `id` = 2832,
  `map_id` = 2832,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Deadwind Pass
DELETE FROM `map` WHERE `id` = 2853;
INSERT INTO `map` SET
  `id` = 2853,
  `directory` = 'DeadwindPassSoD',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Deadwind Pass',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 4,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2853;
INSERT INTO `mapdifficulty` SET
  `id` = 2853,
  `map_id` = 2853,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Scarlet Enclave
DELETE FROM `map` WHERE `id` = 2856;
INSERT INTO `map` SET
  `id` = 2856,
  `directory` = 'ScarletEnclaveRaid',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Scarlet Enclave',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 637,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2856;
INSERT INTO `mapdifficulty` SET
  `id` = 2856,
  `map_id` = 2856,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Eastern Plaguelands (Scarlet Raid Phase)
DELETE FROM `map` WHERE `id` = 2868;
INSERT INTO `map` SET
  `id` = 2868,
  `directory` = 'EasternPlaguelandsScarlet',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Eastern Plaguelands (Scarlet Raid Phase)',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 4,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2868;
INSERT INTO `mapdifficulty` SET
  `id` = 2868,
  `map_id` = 2868,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Karazhan Crypts
DELETE FROM `map` WHERE `id` = 2875;
INSERT INTO `map` SET
  `id` = 2875,
  `directory` = 'KarazhanCrypts',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Karazhan Crypts',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 639,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2875;
INSERT INTO `mapdifficulty` SET
  `id` = 2875,
  `map_id` = 2875,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- The Scarab Dais
DELETE FROM `map` WHERE `id` = 2902;
INSERT INTO `map` SET
  `id` = 2902,
  `directory` = 'ScarabDais',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'The Scarab Dais',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 0,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2902;
INSERT INTO `mapdifficulty` SET
  `id` = 2902,
  `map_id` = 2902,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';

-- Naxxramas
DELETE FROM `map` WHERE `id` = 2921;
INSERT INTO `map` SET
  `id` = 2921,
  `directory` = 'NaxxramasSoD',
  `instance_type` = 0,
  `flags` = 0,
  `pvp` = 0,
  `name_enus` = 'Naxxramas',
  `name_flags` = 16712190,
  `area_table_id` = 0,
  `desc_0_enus` = '',
  `desc_0_flags` = 16712188,
  `desc_1_enus` = '',
  `desc_1_flags` = 16712188,
  `loading_screen_id` = 197,
  `minimap_icon_scale` = 1,
  `corpse_map_id` = -1,
  `corpse_x` = 0,
  `corpse_y` = 0,
  `time_override` = -1,
  `expansion` = 2,
  `raid_offset` = 0,
  `max_players` = 0;
-- normal difficulty: without a row the core logs every spawn on it as a wrong spawn mask
DELETE FROM `mapdifficulty` WHERE `id` = 2921;
INSERT INTO `mapdifficulty` SET
  `id` = 2921,
  `map_id` = 2921,
  `difficulty` = 0,
  `message_enus` = '',
  `message_flags` = 16712188,
  `lockout_duration` = 0,
  `max_players` = 0,
  `difficulty_string` = '';
