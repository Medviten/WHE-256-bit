-- [F-004] monk: opens the shared skills to Monks. Stock rows meant for every class list the stock classes (1535 or
-- 1503), so class 10 got no language, racial, profession, Cloth or Unarmed. Wherever a Rogue has access, so does a Monk
-- (its racials' Energy versions, leather engineering goggles). A mask of 0 already means every class.

-- Categories: 9 racials and secondary skills, 10 languages, 11 professions, 12 generic. Skills: 43 Swords, 44 Axes,
-- 54 Maces, 95 Defense, 118 Dual Wield, 136 Staves, 162 Unarmed, 229 Polearms, 414 Leather, 415 Cloth, 473 Fist Weapons,
-- 769 Internal, 777 Mounts, 778 Companions. Rogues have no Staves or Polearms: those come from the Druid's rows.
UPDATE `skillraceclassinfo` SET `class_mask` = `class_mask` | @MonkMask
WHERE (`class_mask` & @RogueMask AND (`skill_id` IN (43, 44, 54, 95, 118, 162, 414, 415, 473, 769, 777, 778)
        OR `skill_id` IN (SELECT `id` FROM `skillline` WHERE `category` IN (9, 10, 11, 12))))
   OR (`class_mask` & @DruidMask AND `skill_id` IN (136, 229));
UPDATE `skilllineability` SET `required_classes` = `required_classes` | @MonkMask
WHERE (`required_classes` & @RogueMask AND (`skill_line` IN (43, 44, 54, 95, 118, 162, 414, 415, 473, 769, 777, 778)
        OR `skill_line` IN (SELECT `id` FROM `skillline` WHERE `category` IN (9, 10, 11, 12))))
   OR (`required_classes` & @DruidMask AND `skill_line` IN (136, 229));
