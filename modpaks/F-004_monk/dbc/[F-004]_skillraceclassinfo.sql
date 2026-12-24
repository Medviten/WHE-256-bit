-- [F-004] monk: skillraceclassinfo, generated from MoP 5.4.8's client data by tools/races/monk_class_port.py.
-- Regenerate it with the tool rather than editing it here.

DELETE FROM `skillraceclassinfo` WHERE `id` IN (1400, 1401, 1402, 1403);
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
(1400, 829, 0, 512, 1040, 0, 0, 0),
(1401, 9011, 0, 512, 1040, 0, 0, 0),
(1402, 9012, 0, 512, 1040, 0, 0, 0),
(1403, 9013, 0, 512, 1040, 0, 0, 0);
