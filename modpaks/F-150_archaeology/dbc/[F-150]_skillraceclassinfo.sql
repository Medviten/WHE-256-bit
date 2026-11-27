-- Archaeology for every race and class
DELETE FROM `skillraceclassinfo` WHERE `id` IN (978);
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (978, 794, 18446744073709551615, 18446744073709551615, 18446744073709551615, 18446744073709551615, 4294967295, 128, 0, 224, 0);
