-- the language spells come with the skills
DELETE FROM `skilllineability` WHERE `id` IN (21312, 21313, 25279, 38675, 43242, 48171, 49111, 57177);
INSERT INTO `skilllineability` (`id`, `skill_line`, `spell_id`, `min_skill_value`, `acquire_method`) VALUES
  (21313, 791, 69270, 1, 2),
  (21312, 792, 69269, 1, 2),
  (25279, 905, 108127, 1, 2),
  (38675, 2464, 262439, 1, 2),
  (43242, 2776, 316614, 1, 2),
  (48171, 2855, 400307, 1, 2),
  (49111, 2884, 421782, 1, 2),
  (57177, 2987, 1282215, 1, 2);

-- Dwarven: DarkIronDwarf
UPDATE `skilllineability` SET `required_races` = `required_races` | @DarkIronDwarfMask,
    `required_races_2` = `required_races_2` | @DarkIronDwarfMask_2 WHERE `id` = 594;

-- Taurahe: HighmountainTauren
UPDATE `skilllineability` SET `required_races` = `required_races` | @HighmountainTaurenMask,
    `required_races_2` = `required_races_2` | @HighmountainTaurenMask_2 WHERE `id` = 598;

-- Thalassian: VoidElf
UPDATE `skilllineability` SET `required_races` = `required_races` | @VoidElfMask,
    `required_races_2` = `required_races_2` | @VoidElfMask_2 WHERE `id` = 727;

-- Gnomish: Mechagnome
UPDATE `skilllineability` SET `required_races` = `required_races` | @MechagnomeMask,
    `required_races_2` = `required_races_2` | @MechagnomeMask_2 WHERE `id` = 4246;

-- Troll: ZandalariTroll
UPDATE `skilllineability` SET `required_races` = `required_races` | @ZandalariTrollMask,
    `required_races_2` = `required_races_2` | @ZandalariTrollMask_2 WHERE `id` = 4247;

-- Draenei: LightforgedDraenei
UPDATE `skilllineability` SET `required_races` = `required_races` | @LightforgedDraeneiMask,
    `required_races_2` = `required_races_2` | @LightforgedDraeneiMask_2 WHERE `id` = 14260;
