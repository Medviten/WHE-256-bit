-- F-138: Project Neltharion's Gnomey, taken out of F-130's port (tools/races/cata_gilneas_port.py NELTHARION_NPCS).

DELETE FROM `item_template` WHERE `entry` IN (57192, 57194, 58085, 58086, 58087, 58088, 58091, 58145, 58146, 62649, 63388, 64670, 67438);
INSERT INTO `item_template` (`entry`, `class`, `subclass`, `SoundOverrideSubclass`, `name`, `displayid`, `Quality`, `Flags`, `FlagsExtra`, `BuyCount`, `BuyPrice`, `SellPrice`, `InventoryType`, `AllowableClass`, `AllowableRace`, `ItemLevel`, `RequiredLevel`, `RequiredSkill`, `RequiredSkillRank`, `requiredspell`, `requiredhonorrank`, `RequiredCityRank`, `RequiredReputationFaction`, `RequiredReputationRank`, `maxcount`, `stackable`, `ContainerSlots`, `stat_type1`, `stat_value1`, `stat_type2`, `stat_value2`, `stat_type3`, `stat_value3`, `stat_type4`, `stat_value4`, `stat_type5`, `stat_value5`, `stat_type6`, `stat_value6`, `stat_type7`, `stat_value7`, `stat_type8`, `stat_value8`, `stat_type9`, `stat_value9`, `stat_type10`, `stat_value10`, `ScalingStatDistribution`, `ScalingStatValue`, `dmg_min1`, `dmg_max1`, `dmg_type1`, `dmg_min2`, `dmg_max2`, `dmg_type2`, `armor`, `holy_res`, `fire_res`, `nature_res`, `frost_res`, `shadow_res`, `arcane_res`, `delay`, `ammo_type`, `RangedModRange`, `spellid_1`, `spelltrigger_1`, `spellcharges_1`, `spellppmRate_1`, `spellcooldown_1`, `spellcategory_1`, `spellcategorycooldown_1`, `spellid_2`, `spelltrigger_2`, `spellcharges_2`, `spellppmRate_2`, `spellcooldown_2`, `spellcategory_2`, `spellcategorycooldown_2`, `spellid_3`, `spelltrigger_3`, `spellcharges_3`, `spellppmRate_3`, `spellcooldown_3`, `spellcategory_3`, `spellcategorycooldown_3`, `spellid_4`, `spelltrigger_4`, `spellcharges_4`, `spellppmRate_4`, `spellcooldown_4`, `spellcategory_4`, `spellcategorycooldown_4`, `spellid_5`, `spelltrigger_5`, `spellcharges_5`, `spellppmRate_5`, `spellcooldown_5`, `spellcategory_5`, `spellcategorycooldown_5`, `bonding`, `description`, `PageText`, `LanguageID`, `PageMaterial`, `startquest`, `lockid`, `Material`, `sheath`, `RandomProperty`, `RandomSuffix`, `block`, `itemset`, `MaxDurability`, `area`, `Map`, `BagFamily`, `TotemCategory`, `socketColor_1`, `socketContent_1`, `socketColor_2`, `socketContent_2`, `socketColor_3`, `socketContent_3`, `socketBonus`, `GemProperties`, `ArmorDamageModifier`, `duration`, `ItemLimitCategory`, `HolidayId`, `ScriptName`, `FoodType`, `DisenchantID`, `RequiredDisenchantSkill`, `minMoneyLoot`, `maxMoneyLoot`, `flagsCustom`, `VerifiedBuild`) VALUES
  (57192, 0, 1, -1, 'Mythical Mana Potion', 75558, 1, 0, 8192, 1, 24000, 6000, 0, -1, -1, 81, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 78990, 0, -1, 0, 0, 4, 60000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (57194, 0, 1, -1, 'Potion of Concentration', 75959, 1, 64, 8192, 1, 20000, 5000, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 78993, 0, -1, 0, 0, 4, 60000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58085, 0, 3, -1, 'Flask of Steelskin', 75967, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79469, 0, -1, 0, 0, 79, 3000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58086, 0, 3, -1, 'Flask of the Draconic Mind', 75972, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79470, 0, -1, 0, 0, 79, 3000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58087, 0, 3, -1, 'Flask of the Winds', 75968, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79471, 0, -1, 0, 0, 79, 3000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58088, 0, 3, -1, 'Flask of Titanic Strength', 75973, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79472, 0, -1, 0, 0, 79, 3000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58091, 0, 1, -1, 'Volcanic Potion', 75963, 1, 0, 8192, 1, 20000, 5000, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79476, 0, -1, 0, 0, 4, 60000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58145, 0, 1, -1, 'Potion of the Tol''vir', 75964, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79633, 0, -1, 0, 0, 4, 60000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (58146, 0, 1, -1, 'Golemblood Potion', 75961, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 79634, 0, -1, 0, 0, 4, 60000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (62649, 0, 5, -1, 'Fortune Cookie', 75405, 1, 0, 8192, 1, 400, 100, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 87604, 0, -1, 0, 0, 11, 1000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (63388, 5, 0, -1, 'Dust of Disappearance', 74950, 1, 0, 8192, 1, 125000, 4500, 0, 262143, -1, 81, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 'Sold by inscription vendors and crafted by scribes, this fine dust is necessary to remove powerful glyphs so one may apply a new one.  Reserved for those level 81 or higher.', 0, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (64670, 5, 0, -1, 'Vanishing Powder', 6371, 1, 0, 8192, 1, 4000, 200, 0, 262143, -1, 25, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 'Sold by inscription vendors and crafted by scribes, this is a vital reagent necessary for erasing and reapplying glyphs in your spellbook.  This particular powder can only be used if you are level 80 or lower.', 0, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0),
  (67438, 0, 3, -1, 'Flask of Flowing Water', 75971, 1, 0, 8192, 1, 10000, 2500, 0, -1, -1, 85, 80, 0, 0, 0, 0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 94160, 0, -1, 0, 0, 79, 3000, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0, -1, 0, -1, 0, '', 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 0, -1, 0, 0, 0, 0);

DELETE FROM `creature_template` WHERE `entry` IN (1234567);
INSERT INTO `creature_template` (`entry`, `difficulty_entry_1`, `difficulty_entry_2`, `difficulty_entry_3`, `KillCredit1`, `KillCredit2`, `name`, `subname`, `IconName`, `gossip_menu_id`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `speed_swim`, `speed_flight`, `detection_range`, `rank`, `dmgschool`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `BaseVariance`, `RangeVariance`, `unit_class`, `unit_flags`, `unit_flags2`, `dynamicflags`, `family`, `type`, `type_flags`, `lootid`, `pickpocketloot`, `skinloot`, `PetSpellDataId`, `VehicleId`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HoverHeight`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RacialLeader`, `movementId`, `RegenHealth`, `CreatureImmunitiesId`, `flags_extra`, `ScriptName`, `VerifiedBuild`) VALUES
  (1234567, 0, 0, 0, 0, 0, 'Gnomey', 'Radioactive''s Helper', NULL, 0, 85, 85, 0, 35, 4225, 1, 1.1429, 1, 1.1429, 18, 3, 0, 1, 2000, 2000, 1, 1, 1, 0, 2048, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 1, 1, 0, 1, 1, 0, 0, 1, 0, 0, '', 0);

DELETE FROM `creature_template_model` WHERE `CreatureID` IN (1234567);
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`) VALUES
  (1234567, 0, 31020, 1, 1, 0);

DELETE FROM `creature_template_movement` WHERE `CreatureId` IN (1234567);
INSERT INTO `creature_template_movement` (`CreatureId`, `Ground`, `Swim`, `Flight`) VALUES
  (1234567, 1, 1, 0);

-- Gilneas City, then his spots in F-175's Cataclysm World phase (0x4000FFFE, F-175's mask for them: not the normal phase).
-- Quel'thalas (13900011) had only a crate in Neltharion's data: Gnomey and the glow there are ours.
-- Kezan (13900012): the normal phase, moved from Cataclysm's map 648 to Kalimdor as F-013 moves it (-533.3333, -12800)
DELETE FROM `creature` WHERE `guid` BETWEEN 13900001 AND 13900012;
INSERT INTO `creature` (`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `currentwaypoint`, `curhealth`, `curmana`, `MovementType`, `npcflag`, `unit_flags`, `dynamicflags`, `ScriptName`, `VerifiedBuild`, `CreateObject`, `Comment`) VALUES
  (13900001, 1234567, 0, 0, 0, 1, 65535, 0, -1457.11, 1410.62, 37.7549, 0.0356, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900002, 1234567, 0, 0, 0, 1, 1073807358, 0, -8907.29, -127.338, 83.0423, 3.0005, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900003, 1234567, 0, 0, 0, 1, 1073807358, 0, -8843.79, 655.761, 99.4964, 2.8801, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900004, 1234567, 0, 0, 0, 1, 1073807358, 0, -4988.09, 874.743, 276.354, 0.0239, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900005, 1234567, 1, 0, 0, 1, 1073807358, 0, 10329.1, 828.475, 1328.07, 3.0398, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900006, 1234567, 1, 0, 0, 1, 1073807358, 0, -607.716, -4265.74, 41.05, 2.2229, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900007, 1234567, 0, 0, 0, 1, 1073807358, 0, 1710.29, 1686.34, 136.631, 1.9991, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900008, 1234567, 1, 0, 0, 1, 1073807358, 0, -2916.87, -249.536, 61.8281, 4.9876, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900009, 1234567, 1, 0, 0, 1, 1073807358, 0, -1166.37, -5261.41, 2.70518, 3.244, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900010, 1234567, 0, 0, 0, 1, 1073807358, 0, -6218.1, 326.001, 385.017, 2.4075, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900011, 1234567, 0, 0, 0, 1, 1073741824, 0, 4268.89, -2835.68, 7.07, 0.8631, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]'),
  (13900012, 1234567, 1, 0, 0, 1, 1, 0, -8953.0433, -11433.17, 106.93, 4.1275, 300, 0, 0, 1, 0, 0, 0, 0, 0, '', 0, 1, '[F-138 Gnomey]');

DELETE FROM `npc_vendor` WHERE `entry` IN (1234567);
INSERT INTO `npc_vendor` (`entry`, `slot`, `item`, `maxcount`, `incrtime`, `ExtendedCost`, `VerifiedBuild`) VALUES
  (1234567, 0, 23162, 0, 0, 0, 0),
  (1234567, 0, 63388, 0, 0, 0, 0),
  (1234567, 0, 64670, 0, 0, 0, 0),
  (1234567, 0, 58087, 0, 0, 0, 0),
  (1234567, 0, 58088, 0, 0, 0, 0),
  (1234567, 0, 58086, 0, 0, 0, 0),
  (1234567, 0, 67438, 0, 0, 0, 0),
  (1234567, 0, 58085, 0, 0, 0, 0),
  (1234567, 0, 58146, 0, 0, 0, 0),
  (1234567, 0, 58145, 0, 0, 0, 0),
  (1234567, 0, 57192, 0, 0, 0, 0),
  (1234567, 0, 57194, 0, 0, 0, 0),
  (1234567, 0, 58091, 0, 0, 0, 0),
  (1234567, 0, 40211, 0, 0, 0, 0),
  (1234567, 0, 62649, 0, 0, 0, 0);


-- The props Gnomey stands on: a green glow (stock 183812) and a half-size crate (205112)
DELETE FROM `gameobject_template` WHERE `entry` IN (205112);
INSERT INTO `gameobject_template` (`entry`, `type`, `displayId`, `name`, `IconName`, `castBarCaption`, `unk1`, `size`, `Data0`, `Data1`, `Data2`, `Data3`, `Data4`, `Data5`, `Data6`, `Data7`, `Data8`, `Data9`, `Data10`, `Data11`, `Data12`, `Data13`, `Data14`, `Data15`, `Data16`, `Data17`, `Data18`, `Data19`, `Data20`, `Data21`, `Data22`, `Data23`, `AIName`, `ScriptName`, `VerifiedBuild`) VALUES
  (205112, 5, 31, 'Stormwind Crate (scale x0.5)', '', '', '', 0.5, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, '', '', 0);

DELETE FROM `gameobject_template_addon` WHERE `entry` IN (205112);
INSERT INTO `gameobject_template_addon` (`entry`, `faction`, `flags`) VALUES
  (205112, 114, 32);

DELETE FROM `gameobject` WHERE `guid` BETWEEN 7900001 AND 7900025;
INSERT INTO `gameobject` (`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, `position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, `animprogress`, `state`, `ScriptName`, `VerifiedBuild`, `Comment`) VALUES
  (7900001, 183812, 0, 0, 0, 1, 65535, -1457.11, 1410.62, 35.5569, 0.0356, 0, 0, 0.0178, 0.9998, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900002, 205112, 0, 0, 0, 1, 65535, -1457.11, 1410.62, 35.5569, 0.0356, 0, 0, 0.0178, 0.9998, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900003, 183812, 0, 0, 0, 1, 1073807358, -4988.09, 874.743, 274.31, 0.0239, 0, 0, 0.0119251, 0.9999289, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900004, 183812, 0, 0, 0, 1, 1073807358, -8907.29, -127.338, 81.3074, 3.0005, 0, 0, 0.9975131, 0.0704812, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900005, 183812, 0, 0, 0, 1, 1073807358, -6218.1, 326.001, 383.232, 2.4075, 0, 0, 0.9333963, 0.3588471, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900006, 183812, 1, 0, 0, 1, 1073807358, -607.716, -4265.74, 38.957, 2.2229, 0, 0, 0.896354, 0.443339, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900007, 183812, 0, 0, 0, 1, 1073807358, 1710.29, 1686.34, 133.593, 1.9991, 0, 0, 0.8412321, 0.5406741, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900008, 183812, 1, 0, 0, 1, 1073807358, -2916.87, -249.536, 59.6931, 4.9876, 0, 0, 0.6034448, -0.7974048, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900009, 183812, 1, 0, 0, 1, 1073807358, -1166.37, -5261.41, 0.6892, 3.2754, 0, 0, 0.9977631, -0.0668497, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900010, 183812, 0, 0, 0, 1, 1073807358, -8843.79, 655.761, 97.4244, 2.8801, 0, 0, 0.9914678, 0.130352, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900011, 183812, 1, 0, 0, 1, 1073807358, 10329.1, 828.475, 1326.37, 3.0398, 0, 0, 0.9987046, 0.050884, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900012, 205112, 0, 0, 0, 1, 1073807358, -8907.29, -127.338, 81.3074, 3.0005, 0, 0, 0.9975131, 0.0704812, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900013, 205112, 0, 0, 0, 1, 1073807358, -8845.49, 659.415, 97.4338, 3.3622, 0, 0, 0.9939214, -0.110092, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900014, 205112, 0, 0, 0, 1, 1073807358, -4988.09, 874.743, 274.31, 0.0239, 0, 0, 0.0119251, 0.9999289, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900015, 205112, 1, 0, 0, 1, 1073807358, -607.716, -4265.74, 38.957, 2.2229, 0, 0, 0.896354, 0.443339, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900016, 205112, 0, 0, 0, 1, 1073807358, 1710.29, 1686.34, 133.593, 1.9991, 0, 0, 0.8412321, 0.5406741, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900017, 205112, 1, 0, 0, 1, 1073807358, -2916.87, -249.536, 59.6931, 4.9876, 0, 0, 0.6034448, -0.7974048, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900018, 205112, 1, 0, 0, 1, 1073807358, -1166.37, -5261.41, 0.6892, 3.244, 0, 0, 0.99869, -0.0511693, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900019, 205112, 0, 0, 0, 1, 1073807358, -8843.79, 655.761, 97.4244, 2.8801, 0, 0, 0.9914678, 0.130352, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900020, 205112, 0, 0, 0, 1, 1073807358, -6218.1, 326.001, 383.232, 2.4075, 0, 0, 0.9333963, 0.3588471, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900021, 205112, 1, 0, 0, 1, 1073807358, 10329.1, 828.475, 1326.37, 3.0398, 0, 0, 0.9987046, 0.050884, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900022, 205112, 0, 0, 0, 1, 1073741824, 4268.89, -2835.68, 5.3364, 0.8631, 0, 0, 0.418261, 0.9083269, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900023, 183812, 0, 0, 0, 1, 1073741824, 4268.89, -2835.68, 5.3364, 0.8631, 0, 0, 0.418261, 0.9083269, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900024, 183812, 1, 0, 0, 1, 1, -8953.0433, -11433.17, 104.683, 4.1275, 0, 0, 0.88093, -0.473247, 300, 0, 1, '', 0, '[F-138 Gnomey]'),
  (7900025, 205112, 1, 0, 0, 1, 1, -8953.0433, -11433.17, 104.683, 4.1275, 0, 0, 0.88093, -0.473247, 300, 0, 1, '', 0, '[F-138 Gnomey]');
