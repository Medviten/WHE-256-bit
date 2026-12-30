-- The Turtle Mirror's spell (item 1619000): a 2 s cast that turns the Turtle World aura on or off (WHE's
-- src/magic_mirror.cpp does the toggling on its dummy effect). Hearthstone's cast visual, not in combat.
-- In a file of its own: turtle_world_port.py rewrites [F-161]_spell.sql.
DELETE FROM `spell` WHERE `id` = 14999018;
INSERT INTO `spell` SET
  `id` = 14999018,
  `attributes` = 268435456,
  `interrupt_flags` = 15,
  `cast_time_index` = 5,
  `duration_index` = 0,
  `range_index` = 1,
  `spell_visual_1` = 220,
  `spell_icon_id` = 1619000,
  `school_mask` = 1,
  `spell_name_enus` = 'Turtle Mirror',
  `spell_name_flags` = 16712190,
  `spell_desc_enus` = 'Step between Azeroth and the world Turtle WoW made.',
  `spell_desc_flags` = 16712190,
  `spell_tooltip_flags` = 16712190,
  `proc_chance` = 101,
  `equipped_item_class` = -1,
  `damage_class` = 0,
  `effect_1` = 3,
  `effect_implicit_target_a_1` = 1;
