-- F-193: the flybys of the phases' own start positions (playercreateinfo_phase's `cinematic`), one id for the
-- SoundEntries, CinematicCamera and CinematicSequences row of each. The files are in WHE-common's F-193 folder.
-- 193001 Turtle WoW's Goblin (Blackstone Island) and 193002 its High Elf (Thalassian Highlands), its own cameras and
-- narrations; 193003 Cataclysm's Gnome (Gnomeregan, its camera 279) and 193004 Troll (Echo Isles, 251), with the
-- narrations it recorded for them (tools/models/m2_camera_to_wotlk.py). Sound settings: stock's race narrations'.

DELETE FROM `soundentries` WHERE `id` BETWEEN 193001 AND 193004;
INSERT INTO `soundentries` SET `id` = 193001, `sound_type` = 31, `name` = 'GoblinTurtleNarration', `file_1` = 'GoblinTurtleNarration.mp3', `frequency_1` = 1, `base_dir` = 'Sound\\CinematicVoices', `volume` = 0.6899999976158142, `flags` = 0, `min_distance` = 8.0, `distance_cutoff` = 45.0, `eax_def` = 0, `advanced_id` = 0;
INSERT INTO `soundentries` SET `id` = 193002, `sound_type` = 31, `name` = 'HighElfTurtleNarration', `file_1` = 'HighElfTurtleNarration.mp3', `frequency_1` = 1, `base_dir` = 'Sound\\CinematicVoices', `volume` = 0.6899999976158142, `flags` = 0, `min_distance` = 8.0, `distance_cutoff` = 45.0, `eax_def` = 0, `advanced_id` = 0;
INSERT INTO `soundentries` SET `id` = 193003, `sound_type` = 31, `name` = 'GnomeCataNarration', `file_1` = 'GnomeCataNarration.mp3', `frequency_1` = 1, `base_dir` = 'Sound\\CinematicVoices', `volume` = 0.6899999976158142, `flags` = 0, `min_distance` = 8.0, `distance_cutoff` = 45.0, `eax_def` = 0, `advanced_id` = 0;
INSERT INTO `soundentries` SET `id` = 193004, `sound_type` = 31, `name` = 'TrollCataNarration', `file_1` = 'TrollCataNarration.mp3', `frequency_1` = 1, `base_dir` = 'Sound\\CinematicVoices', `volume` = 0.6899999976158142, `flags` = 0, `min_distance` = 8.0, `distance_cutoff` = 45.0, `eax_def` = 0, `advanced_id` = 0;

DELETE FROM `cinematiccamera` WHERE `id` BETWEEN 193001 AND 193004;
INSERT INTO `cinematiccamera` SET `id` = 193001, `model` = 'Cameras\\FlyByGoblinTurtle.mdx', `sound_id` = 193001, `origin_x` = 189, `origin_y` = -8347, `origin_z` = 32, `origin_facing` = 0;
INSERT INTO `cinematiccamera` SET `id` = 193002, `model` = 'Cameras\\FlyByHighElfTurtle.mdx', `sound_id` = 193002, `origin_x` = 4929, `origin_y` = -3057, `origin_z` = 54, `origin_facing` = 0;
INSERT INTO `cinematiccamera` SET `id` = 193003, `model` = 'Cameras\\FlyByGnomeCata.mdx', `sound_id` = 193003, `origin_x` = -5183.4501953125, `origin_y` = 606.64801025391, `origin_z` = 410.02801513672, `origin_facing` = 1.48353004456;
INSERT INTO `cinematiccamera` SET `id` = 193004, `model` = 'Cameras\\FlyByTrollCata.mdx', `sound_id` = 193004, `origin_x` = -1085.8800048828, `origin_y` = -5513.4501953125, `origin_z` = 12.11100006104, `origin_facing` = 0;

DELETE FROM `cinematicsequences` WHERE `id` BETWEEN 193001 AND 193004;
INSERT INTO `cinematicsequences` SET `id` = 193001, `sound_id` = 0, `camera_1` = 193001, `camera_2` = 0, `camera_3` = 0, `camera_4` = 0, `camera_5` = 0, `camera_6` = 0, `camera_7` = 0, `camera_8` = 0;
INSERT INTO `cinematicsequences` SET `id` = 193002, `sound_id` = 0, `camera_1` = 193002, `camera_2` = 0, `camera_3` = 0, `camera_4` = 0, `camera_5` = 0, `camera_6` = 0, `camera_7` = 0, `camera_8` = 0;
INSERT INTO `cinematicsequences` SET `id` = 193003, `sound_id` = 0, `camera_1` = 193003, `camera_2` = 0, `camera_3` = 0, `camera_4` = 0, `camera_5` = 0, `camera_6` = 0, `camera_7` = 0, `camera_8` = 0;
INSERT INTO `cinematicsequences` SET `id` = 193004, `sound_id` = 0, `camera_1` = 193004, `camera_2` = 0, `camera_3` = 0, `camera_4` = 0, `camera_5` = 0, `camera_6` = 0, `camera_7` = 0, `camera_8` = 0;
