-- F-180: removes the purely decorative creature spawns of the content phases (critters, invisible triggers nothing
-- uses, unattackable extras and Alliance/Horde townsfolk) to save worldserver memory. A spawn stays if anything gives
-- it a function: see readme.md for the full list. Runs after the modpaks that add the spawns (manifest order).

-- Phases to clean: F-175 Cataclysm 0x40000000, F-161 Turtle 0x20000000, F-178 Forever 0x10000000. Spawns that are
-- also in phase 1 (seen by everyone) are never touched. Drop a bit to keep that phase's spawns.
SET @DecorPhases := 0x40000000 | 0x20000000 | 0x10000000;

-- Creatures something refers to by entry: quests, kill credit, SmartAI (own script, targets, distance events),
-- conditions, spell clicks, vehicle accessories.
DROP TEMPORARY TABLE IF EXISTS `_f180_keep_entry`;
CREATE TEMPORARY TABLE `_f180_keep_entry` (`entry` INT NOT NULL PRIMARY KEY);
INSERT IGNORE INTO `_f180_keep_entry` SELECT `id` FROM `creature_queststarter`;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `id` FROM `creature_questender`;
INSERT IGNORE INTO `_f180_keep_entry`
    SELECT `RequiredNpcOrGo1` FROM `quest_template` WHERE `RequiredNpcOrGo1` > 0
    UNION SELECT `RequiredNpcOrGo2` FROM `quest_template` WHERE `RequiredNpcOrGo2` > 0
    UNION SELECT `RequiredNpcOrGo3` FROM `quest_template` WHERE `RequiredNpcOrGo3` > 0
    UNION SELECT `RequiredNpcOrGo4` FROM `quest_template` WHERE `RequiredNpcOrGo4` > 0;
INSERT IGNORE INTO `_f180_keep_entry`
    SELECT `ct`.`entry` FROM `creature_template` AS `ct`
    JOIN (SELECT `RequiredNpcOrGo1` AS `r` FROM `quest_template`
          UNION SELECT `RequiredNpcOrGo2` FROM `quest_template`
          UNION SELECT `RequiredNpcOrGo3` FROM `quest_template`
          UNION SELECT `RequiredNpcOrGo4` FROM `quest_template`) AS `q`
      ON `q`.`r` > 0 AND `q`.`r` IN (`ct`.`KillCredit1`, `ct`.`KillCredit2`);
INSERT IGNORE INTO `_f180_keep_entry` SELECT `entryorguid` FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` > 0;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `target_param1` FROM `smart_scripts` WHERE `target_type` IN (9, 11, 19);
INSERT IGNORE INTO `_f180_keep_entry` SELECT `target_param2` FROM `smart_scripts` WHERE `target_type` = 10;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `event_param2` FROM `smart_scripts` WHERE `event_type` = 75;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `ConditionValue2` FROM `conditions` WHERE `ConditionTypeOrReference` = 31 AND `ConditionValue1` = 3;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `ConditionValue1` FROM `conditions` WHERE `ConditionTypeOrReference` = 29;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `npc_entry` FROM `npc_spellclick_spells`;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `entry` FROM `vehicle_template_accessory`;
INSERT IGNORE INTO `_f180_keep_entry` SELECT `accessory_entry` FROM `vehicle_template_accessory`;

-- Spawns something refers to by guid: SmartAI, formations, pools, events, linked respawns, spawn groups, conditions.
DROP TEMPORARY TABLE IF EXISTS `_f180_keep_guid`;
CREATE TEMPORARY TABLE `_f180_keep_guid` (`guid` INT NOT NULL PRIMARY KEY);
INSERT IGNORE INTO `_f180_keep_guid` SELECT -`entryorguid` FROM `smart_scripts` WHERE `source_type` = 0 AND `entryorguid` < 0;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `target_param1` FROM `smart_scripts` WHERE `target_type` = 10;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `event_param1` FROM `smart_scripts` WHERE `event_type` = 75;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `leaderGUID` FROM `creature_formations`;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `memberGUID` FROM `creature_formations`;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `guid` FROM `pool_creature`;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `guid` FROM `game_event_creature`;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `guid` FROM `linked_respawn` WHERE `linkType` IN (0, 1);
INSERT IGNORE INTO `_f180_keep_guid` SELECT `linkedGuid` FROM `linked_respawn` WHERE `linkType` IN (0, 3);
INSERT IGNORE INTO `_f180_keep_guid` SELECT `spawnId` FROM `spawn_group` WHERE `spawnType` = 0;
INSERT IGNORE INTO `_f180_keep_guid` SELECT `ConditionValue3` FROM `conditions` WHERE `ConditionTypeOrReference` = 31 AND `ConditionValue1` = 3 AND `ConditionValue3` > 0;

-- Decorative = no function (no npcflag, C++ script, loot, vehicle, guard flag or reference above) and not something
-- players fight: a critter, an invisible trigger, unattackable (unit_flags NON_ATTACKABLE, IMMUNE_TO_PC,
-- NOT_SELECTABLE), or of an Alliance/Horde faction group or friendly to all players. An unknown faction counts as
-- fightable.
DROP TEMPORARY TABLE IF EXISTS `_f180_decor`;
CREATE TEMPORARY TABLE `_f180_decor` (`guid` INT UNSIGNED NOT NULL PRIMARY KEY)
    SELECT `c`.`guid` FROM `creature` AS `c`
    JOIN `creature_template` AS `ct` ON `ct`.`entry` = `c`.`id`
    LEFT JOIN `dbc_db`.`factiontemplate` AS `ft` ON `ft`.`id` = `ct`.`faction`
    WHERE (`c`.`phaseMask` & @DecorPhases) <> 0 AND (`c`.`phaseMask` & 1) = 0
      AND `c`.`npcflag` = 0 AND `ct`.`npcflag` = 0
      AND `c`.`ScriptName` = '' AND `ct`.`ScriptName` = ''
      AND `ct`.`lootid` = 0 AND `ct`.`skinloot` = 0 AND `ct`.`pickpocketloot` = 0
      AND `ct`.`VehicleId` = 0 AND (`ct`.`flags_extra` & 0x8000) = 0
      AND NOT EXISTS (SELECT 1 FROM `_f180_keep_entry` AS `k` WHERE `k`.`entry` = `ct`.`entry`)
      AND NOT EXISTS (SELECT 1 FROM `_f180_keep_guid` AS `g` WHERE `g`.`guid` = `c`.`guid`)
      AND (`ct`.`type` = 8
           OR (`ct`.`flags_extra` & 0x80) <> 0
           OR (`ct`.`unit_flags` & (0x2 | 0x100 | 0x2000000)) <> 0
           OR (`ft`.`faction_group` & 6) <> 0
           OR (`ft`.`friend_group` & 1) <> 0);

DELETE `ca` FROM `creature_addon` AS `ca` JOIN `_f180_decor` AS `d` ON `d`.`guid` = `ca`.`guid`;
DELETE `c` FROM `creature` AS `c` JOIN `_f180_decor` AS `d` ON `d`.`guid` = `c`.`guid`;

DROP TEMPORARY TABLE `_f180_decor`;
DROP TEMPORARY TABLE `_f180_keep_guid`;
DROP TEMPORARY TABLE `_f180_keep_entry`;
