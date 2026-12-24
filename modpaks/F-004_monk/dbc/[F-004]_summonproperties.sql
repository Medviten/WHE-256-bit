-- Monk spells from MoP 5.4.8 (tools/races/monk_class_port.py through mop_spells.py), English text from wago.tools

-- summon properties
DELETE FROM `summonproperties` WHERE `id` = 3216;
INSERT INTO `summonproperties` SET
  `id` = 3216,
  `control` = 1,
  `faction` = 0,
  `title` = 16,
  `slot` = 0,
  `flags` = 4096;

-- summon properties
DELETE FROM `summonproperties` WHERE `id` = 3223;
INSERT INTO `summonproperties` SET
  `id` = 3223,
  `control` = 1,
  `faction` = 0,
  `title` = 16,
  `slot` = 1,
  `flags` = 4096;

-- summon properties
DELETE FROM `summonproperties` WHERE `id` = 3234;
INSERT INTO `summonproperties` SET
  `id` = 3234,
  `control` = 1,
  `faction` = 0,
  `title` = 17,
  `slot` = 0,
  `flags` = 68157952;

-- summon properties
DELETE FROM `summonproperties` WHERE `id` = 3262;
INSERT INTO `summonproperties` SET
  `id` = 3262,
  `control` = 2,
  `faction` = 0,
  `title` = 1,
  `slot` = 0,
  `flags` = 16898;
