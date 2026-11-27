DELETE FROM `skilllineability` WHERE `id` IN (21312, 21313);

-- the Worgen language spell
INSERT INTO `skilllineability` (`id`, `skill_line`, `spell_id`, `required_races`, `required_races_2`, `required_races_3`, `required_races_4`, `required_classes`, `excluded_races`, `excluded_classes`, `min_skill_value`, `spell_parent_id`, `acquire_method`, `skill_grey_level`, `skill_yellow_level`, `character_points_1`, `character_points_2`)
SELECT 21313, 791, 69270, 0, 0, 0, 0, 0, 0, 0, 1, 0, 2, 0, 0, 0, 0 FROM DUAL WHERE @WorgenMask <> 0 OR @WorgenMask_2 <> 0;

-- the Goblin language spell
INSERT INTO `skilllineability` (`id`, `skill_line`, `spell_id`, `required_races`, `required_races_2`, `required_races_3`, `required_races_4`, `required_classes`, `excluded_races`, `excluded_classes`, `min_skill_value`, `spell_parent_id`, `acquire_method`, `skill_grey_level`, `skill_yellow_level`, `character_points_1`, `character_points_2`)
SELECT 21312, 792, 69269, @GoblinMask, @GoblinMask_2, 0, 0, 0, 0, 0, 1, 0, 2, 0, 0, 0, 0 FROM DUAL WHERE @GoblinMask <> 0 OR @GoblinMask_2 <> 0;
