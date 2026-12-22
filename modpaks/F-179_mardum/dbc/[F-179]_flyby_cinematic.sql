-- [F-179] Demon Hunter character-creation flyby over Mardum
--
-- ChrClasses 12 -> CinematicSequences 1540 -> CinematicCamera 1540 (Cameras\FlyByDemonHunter.m2): 30 s from over the
-- Fel Hammer and Inferno Peak north to the Illidari at the start spot, like the Death Knight's. A class cinematic comes
-- before the race's, so every Demon Hunter race gets it. Retail has none to port (Legion opens with a pre-rendered
-- movie), so the camera is made by tools/models/m2_flyby_camera.py from flyby.csv; its origin is the first key, on
-- map 1481. The file is in WHE-common's patch-Mardum.MPQ. No narration.

DELETE FROM `cinematiccamera` WHERE `id` = 1540;
INSERT INTO `cinematiccamera` SET
  `id` = 1540,
  `model` = 'Cameras\\FlyByDemonHunter.mdx',
  `sound_id` = 0,
  `origin_x` = 1950,
  `origin_y` = 1250,
  `origin_z` = 380,
  `origin_facing` = 0;

DELETE FROM `cinematicsequences` WHERE `id` = 1540;
INSERT INTO `cinematicsequences` SET
  `id` = 1540,
  `sound_id` = 0,
  `camera_1` = 1540,
  `camera_2` = 0,
  `camera_3` = 0,
  `camera_4` = 0,
  `camera_5` = 0,
  `camera_6` = 0,
  `camera_7` = 0,
  `camera_8` = 0;

UPDATE `chrclasses` SET `intro_camera_id` = 1540 WHERE `id` = @DemonHunter;
