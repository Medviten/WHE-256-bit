-- [F-004] monk: the class's start, skills, base stats and trainers. Keep after the race modpaks and F-002.
-- [F-004]_monk_spells.sql (generated) holds the trainer's list.

-- A level 1 class that starts where its race does (the race's first stock class's spot, as F-100's Hero). Pandaren go
-- to the Wandering Isle with F-134's WanderingIsleStartZone.Enable, which moves every Pandaren but Death Knights.
DELETE FROM `playercreateinfo` WHERE `class` = @Monk;
INSERT INTO `playercreateinfo` (`race`, `class`, `map`, `zone`, `position_x`, `position_y`, `position_z`, `orientation`)
SELECT p.`race`, @Monk, p.`map`, p.`zone`, p.`position_x`, p.`position_y`, p.`position_z`, p.`orientation`
FROM `playercreateinfo` p
INNER JOIN (SELECT `race`, MIN(`class`) AS `first_class` FROM `playercreateinfo`
            WHERE `class` NOT IN (@DeathKnight, @Monk) GROUP BY `race`) f ON p.`race` = f.`race` AND p.`class` = f.`first_class`
WHERE p.`race` IN (SELECT `race` FROM `dbc_db`.`charbaseinfo` WHERE `class` = @Monk);

-- Auto Attack and Jab; the rest comes from the trainer and talents
DELETE FROM `playercreateinfo_action` WHERE `class` = @Monk;
INSERT INTO `playercreateinfo_action` (`race`, `class`, `button`, `action`, `type`)
SELECT `race`, @Monk, @Row1Button1, @SpellAutoAttack, @ActionbarSpell FROM `playercreateinfo` WHERE `class` = @Monk
UNION ALL
SELECT `race`, @Monk, @Row1Button1 + 1, 100780, @ActionbarSpell FROM `playercreateinfo` WHERE `class` = @Monk;

-- The talent tree skill lines (the spellbook's tabs: no class line, as in WotLK), and MoP's Monk weapons and armor.
-- Its starting spells come with these skills
-- (SkillLineAbility acquire method 2, see dbc/).
DELETE FROM `playercreateinfo_skills` WHERE `classMask` = @MonkMask;
INSERT INTO `playercreateinfo_skills` (`raceMask`, `classMask`, `skill`, `rank`, `comment`) VALUES
(0, @MonkMask, 9011, 0, 'Monk - Brewmaster'),
(0, @MonkMask, 9012, 0, 'Monk - Mistweaver'),
(0, @MonkMask, 9013, 0, 'Monk - Windwalker'),
(0, @MonkMask,  473, 0, 'Monk - Fist Weapons'),
(0, @MonkMask,   54, 0, 'Monk - Maces'),
(0, @MonkMask,   43, 0, 'Monk - Swords'),
(0, @MonkMask,  136, 0, 'Monk - Staves'),
(0, @MonkMask,  414, 0, 'Monk - Leather');

-- Base stats per level: the Druid's (a leather hybrid on Agility or Intellect)
DELETE FROM `player_class_stats` WHERE `Class` = @Monk;
INSERT INTO `player_class_stats` (`Class`, `Level`, `BaseHP`, `BaseMana`, `Strength`, `Agility`, `Stamina`, `Intellect`, `Spirit`)
SELECT @Monk, `Level`, `BaseHP`, `BaseMana`, `Strength`, `Agility`, `Stamina`, `Intellect`, `Spirit`
FROM `player_class_stats` WHERE `Class` = @Druid;

-- Items every stock class can use, listed class by class (1535, 2047) instead of -1
UPDATE `item_template` SET `AllowableClass` = `AllowableClass` | @MonkMask
WHERE `AllowableClass` != -1 AND `AllowableClass` & 1503 = 1503;

-- The trainer: a class trainer for class 10. Its spell list is in [F-004]_monk_spells.sql.
DELETE FROM `trainer` WHERE `Id` = @MonkTrainerID;
INSERT INTO `trainer` (`Id`, `Type`, `Requirement`, `Greeting`) VALUES
(@MonkTrainerID, 0, @Monk, 'Balance in all things, $c. What would you learn today?');

DELETE FROM `npc_text` WHERE `ID` = @MonkTrainerID;
INSERT INTO `npc_text` (`ID`, `text0_0`, `text0_1`, `Probability0`) VALUES
(@MonkTrainerID, 'The body is a weapon, and the mind is its master. Train both.',
 'The body is a weapon, and the mind is its master. Train both.', 1);

DELETE FROM `gossip_menu` WHERE `MenuID` = @MonkTrainerID;
INSERT INTO `gossip_menu` (`MenuID`, `TextID`) VALUES (@MonkTrainerID, @MonkTrainerID);

-- The stock class trainers' options (training, talent reset, dual specialization), without their class conditions:
-- a trainer of another class turns the player away itself.
DELETE FROM `gossip_menu_option` WHERE `MenuID` = @MonkTrainerID;
INSERT INTO `gossip_menu_option` (`MenuID`, `OptionID`, `OptionIcon`, `OptionText`, `OptionBroadcastTextID`, `OptionType`, `OptionNpcFlag`) VALUES
(@MonkTrainerID, 0, 3, 'I seek training.', 35062, 5, 16),
(@MonkTrainerID, 1, 0, 'I wish to unlearn my talents.', 62295, 16, 16),
(@MonkTrainerID, 2, 0, 'I wish to know about Dual Talent Specialization.', 33762, 20, 1);

-- The trainer NPC: Ander Germaine, Stormwind's warrior trainer, with its own name, menu and trainer, friendly to everyone
DELETE FROM `creature_template` WHERE `entry` = @MonkTrainerCreatureID;
DROP TEMPORARY TABLE IF EXISTS `monk_trainer`;
CREATE TEMPORARY TABLE `monk_trainer` SELECT * FROM `creature_template` WHERE `entry` = 914;
UPDATE `monk_trainer` SET `entry` = @MonkTrainerCreatureID, `name` = 'Monk Instructor', `subname` = 'Monk Trainer',
    `gossip_menu_id` = @MonkTrainerID, `faction` = 35;
INSERT INTO `creature_template` SELECT * FROM `monk_trainer`;
DROP TEMPORARY TABLE `monk_trainer`;

DELETE FROM `creature_template_model` WHERE `CreatureID` = @MonkTrainerCreatureID;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`)
SELECT @MonkTrainerCreatureID, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability` FROM `creature_template_model` WHERE `CreatureID` = 914;

DELETE FROM `creature_default_trainer` WHERE `CreatureId` = @MonkTrainerCreatureID;
INSERT INTO `creature_default_trainer` (`CreatureId`, `TrainerId`) VALUES (@MonkTrainerCreatureID, @MonkTrainerID);

-- A Monk trainer two yards to the right of every stock warrior trainer spawn (start zones and capitals)
DELETE FROM `creature` WHERE `guid` BETWEEN @MonkGUID + 1 AND @MonkGUID + 999;
SET @MonkSpawn = @MonkGUID;
INSERT INTO `creature` (`guid`, `id`, `map`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `MovementType`, `Comment`)
SELECT (@MonkSpawn := @MonkSpawn + 1), @MonkTrainerCreatureID, c.`map`, c.`spawnMask`, c.`phaseMask`, 0,
       c.`position_x` + 2 * SIN(c.`orientation`), c.`position_y` - 2 * COS(c.`orientation`), c.`position_z`, c.`orientation`,
       300, 0, 0, '[F-004] Monk trainer'
FROM `creature` c
WHERE c.`guid` < @MonkGUID AND c.`id` IN (SELECT d.`CreatureId` FROM `creature_default_trainer` d
                     INNER JOIN `trainer` t ON t.`Id` = d.`TrainerId` WHERE t.`Type` = 0 AND t.`Requirement` = @Warrior)
ORDER BY c.`guid`
LIMIT 999;
