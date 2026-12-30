-- F-161 Turtle World: the aura that puts a player in it. Phase aura (261) with phase 1 (everyone's, so the
-- world's NPCs stay visible) plus 0x20000000, the phase bit terrain_swap_phase swaps Turtle's terrain for and Turtle's
-- spawns are in. Lasts until cancelled (right-click) and is kept over logout.
-- attributes_ex_3: SPELL_ATTR3_ALLOW_AURA_WHILE_DEAD, so it is kept through death too.

DELETE FROM `spell` WHERE `id` = 14999017;
INSERT INTO `spell` SET
  `id` = 14999017,
  `attributes` = 0,
  `attributes_ex_3` = 1048576,
  `cast_time_index` = 1,
  `duration_index` = 21,
  `range_index` = 1,
  `spell_icon_id` = 1,
  `school_mask` = 1,
  `spell_name_enus` = 'Turtle World',
  `spell_name_flags` = 16712190,
  `spell_desc_enus` = 'You see the world as Turtle WoW made it.',
  `spell_desc_flags` = 16712190,
  `spell_tooltip_enus` = 'You see the world as Turtle WoW made it.',
  `spell_tooltip_flags` = 16712190,
  `proc_chance` = 101,
  `equipped_item_class` = -1,
  `damage_class` = 0,
  `effect_1` = 6,
  `effect_apply_aura_name_1` = 261,
  `effect_misc_value_a_1` = 536870913,
  `effect_implicit_target_a_1` = 1;
