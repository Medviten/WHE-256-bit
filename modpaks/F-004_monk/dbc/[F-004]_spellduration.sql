-- Monk spells from MoP 5.4.8 (tools/races/monk_class_port.py through mop_spells.py), English text from wago.tools

-- 2250 ms
DELETE FROM `spellduration` WHERE `id` = 611;
INSERT INTO `spellduration` SET
  `id` = 611,
  `base_duration` = 2250,
  `per_level` = 0,
  `max_duration` = 2250;
