DELETE FROM `skillraceclassinfo` WHERE `id` IN (962, 963, 964, 965);

-- Worgen characters speak it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`)
SELECT 964, 791, @WorgenMask, @WorgenMask_2, 0, 0, 4294967295, 128, 0, 0, 0 FROM DUAL WHERE @WorgenMask <> 0 OR @WorgenMask_2 <> 0;

-- races that can be taught it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (965, 791, 2047, 0, 0, 0, 4294967295, 160, 0, 21, 0);

-- Goblin characters speak it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`)
SELECT 962, 792, @GoblinMask, @GoblinMask_2, 0, 0, 4294967295, 128, 0, 0, 0 FROM DUAL WHERE @GoblinMask <> 0 OR @GoblinMask_2 <> 0;

-- races that can be taught it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (963, 792, 2098943, 0, 0, 0, 4294967295, 160, 0, 21, 0);
