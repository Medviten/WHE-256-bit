-- F-193: where a race starts (and is bound) when created in a phase, instead of playercreateinfo's place. phase is
-- character_create_phase's id. Races without a row start where they do in the normal world, and so do Death Knights and
-- Demon Hunters.
-- Every other class of the race uses the row. cinematic is the CinematicSequences id of its flyby, 0 = the race's own.
-- Read at worldserver startup. The table is this file's alone, so it is rebuilt: older versions lack columns.

DROP TABLE IF EXISTS `playercreateinfo_phase`;
CREATE TABLE `playercreateinfo_phase` (
  `phase` TINYINT UNSIGNED NOT NULL,
  `race` TINYINT UNSIGNED NOT NULL,
  `map` INT UNSIGNED NOT NULL,
  `zone` INT UNSIGNED NOT NULL,
  `position_x` FLOAT NOT NULL,
  `position_y` FLOAT NOT NULL,
  `position_z` FLOAT NOT NULL,
  `orientation` FLOAT NOT NULL,
  `cinematic` INT UNSIGNED NOT NULL DEFAULT 0,
  `comment` VARCHAR(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`phase`, `race`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='WHE F-193 start positions by phase and race';

INSERT INTO `playercreateinfo_phase` (`phase`, `race`, `map`, `zone`, `position_x`, `position_y`, `position_z`, `orientation`, `cinematic`, `comment`) VALUES
(1, @Goblin, @Kalimdor, 30114, -233, -7177, 16.52, 1.76, 193001, 'Turtle: Goblin, Blackstone Island'),
(1, @HighElf, @EasternKingdoms, 5225, 3212.63, -2501.44, 111.71, 0.79, 193002, 'Turtle: High Elf, Thalassian Highlands'),
(2, @Gnome, @EasternKingdoms, @DunMorogh, -4983.42, 877.7, 274.31, 3.06393, 193003, 'Cataclysm: Gnome, Gnomeregan (Pinned Down)'),
(2, @Troll, @Kalimdor, @Durotar, -1171.45, -5263.65, 0.847728, 5.78945, 193004, 'Cataclysm: Troll, Echo Isles (The Rise of the Darkspear)'),
(2, @Mechagnome, @EasternKingdoms, @DunMorogh, -4983.42, 877.7, 274.31, 3.06393, 193003, 'Cataclysm: Mechagnome, with the Gnomes'),
(2, @ZandalariTroll, @Kalimdor, @Durotar, -1171.45, -5263.65, 0.847728, 5.78945, 193004, 'Cataclysm: Zandalari Troll, with the Darkspear');
