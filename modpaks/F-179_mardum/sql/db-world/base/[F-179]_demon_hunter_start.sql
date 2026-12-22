-- [F-179] mardum: Demon Hunters start on Mardum, among Kayn Sunfury's demon hunters at the Illidari Foothold (The
-- Invasion Begins), in place of F-172's Shattrath start. The opening ends in Shattrath, bound there (Illidari, We Are
-- Leaving: AzerothCore's Custom/mardum.cpp). Keep after F-172.
UPDATE `playercreateinfo` SET `map` = 1481, `zone` = 7705, `position_x` = 1175.5, `position_y` = 3208.0,
       `position_z` = 52.6, `orientation` = 4.87
WHERE `class` = @DemonHunter;
