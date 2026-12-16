-- F-161: the Magic Mirror, which turns the Turtle World aura (14999017) on or off. Every character gets one at login
-- while they have none (src/turtle_mirror.cpp); its spell 14999018 is scripted there too.
DELETE FROM `item_template` WHERE `entry` = 1619000;
INSERT INTO `item_template` SET
  `entry` = 1619000,
  `class` = 0,
  `subclass` = 8,
  `SoundOverrideSubclass` = -1,
  `name` = 'Magic Mirror',
  `displayid` = 1619000,
  `Quality` = 1,
  `ItemLevel` = 1,
  `maxcount` = 1,
  `stackable` = 1,
  `spellid_1` = 14999018,
  `spelltrigger_1` = 0,
  `spellcooldown_1` = 10000,
  `bonding` = 1,
  `description` = 'Gaze into it to step between Azeroth and the world Turtle WoW made.',
  `Material` = -1;

DELETE FROM `spell_script_names` WHERE `spell_id` = 14999018;
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (14999018, 'spell_whe_magic_mirror');
