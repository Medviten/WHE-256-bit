DELETE FROM `playercreateinfo_skills` WHERE `classMask` = 0 AND `skill` IN (791, 792);

-- Worgen characters start with Gilnean
INSERT INTO `playercreateinfo_skills` (`raceMask`, `classMask`, `skill`, `rank`, `comment`)
SELECT @WorgenMask, 0, 791, 0, 'Language: Gilnean' FROM DUAL WHERE @WorgenMask <> 0;

-- Goblin characters start with Goblin
INSERT INTO `playercreateinfo_skills` (`raceMask`, `classMask`, `skill`, `rank`, `comment`)
SELECT @GoblinMask, 0, 792, 0, 'Language: Goblin' FROM DUAL WHERE @GoblinMask <> 0;
