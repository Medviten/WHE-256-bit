DELETE FROM `skillraceclassinfo` WHERE `id` IN (962, 963, 964, 965);

-- Worgen characters speak it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`)
SELECT 964, 791, @WorgenMask, @WorgenMask_2, 0, 0, 4294967295, 128, 0, 0, 0 FROM DUAL WHERE @WorgenMask <> 0 OR @WorgenMask_2 <> 0;

-- races that can be taught it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (965, 791, 2047, 0, 0, 0, 4294967295, 160, 0, 0, 0);

-- Goblin characters speak it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`)
SELECT 962, 792, @GoblinMask, @GoblinMask_2, 0, 0, 4294967295, 128, 0, 0, 0 FROM DUAL WHERE @GoblinMask <> 0 OR @GoblinMask_2 <> 0;

-- races that can be taught it
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (963, 792, 2098943, 0, 0, 0, 4294967295, 160, 0, 0, 0);

-- retail's languages, any race
DELETE FROM `skillraceclassinfo` WHERE `id` IN (1134, 2078, 2362, 2444, 2471, 2537);
INSERT INTO `skillraceclassinfo` (`id`, `skill_id`, `race_mask`, `race_mask_2`, `race_mask_3`, `race_mask_4`, `class_mask`, `flags`, `min_level`, `skill_tier_id`, `skill_cost_id`) VALUES
  (1134, 905, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0),
  (2078, 2464, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0),
  (2362, 2776, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0),
  (2444, 2855, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0),
  (2471, 2884, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0),
  (2537, 2987, 0, 0, 0, 0, 4294967295, 128, 0, 0, 0);

-- Dwarven: DarkIronDwarf speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @DarkIronDwarfMask,
    `race_mask_2` = `race_mask_2` | @DarkIronDwarfMask_2 WHERE `id` = 44;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@DarkIronDwarfMask),
    `race_mask_2` = `race_mask_2` & ~(@DarkIronDwarfMask_2) WHERE `id` = 45;

-- Taurahe: HighmountainTauren speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @HighmountainTaurenMask,
    `race_mask_2` = `race_mask_2` | @HighmountainTaurenMask_2 WHERE `id` = 50;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@HighmountainTaurenMask),
    `race_mask_2` = `race_mask_2` & ~(@HighmountainTaurenMask_2) WHERE `id` = 51;

-- Thalassian: VoidElf speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @VoidElfMask,
    `race_mask_2` = `race_mask_2` | @VoidElfMask_2 WHERE `id` = 882;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@VoidElfMask),
    `race_mask_2` = `race_mask_2` & ~(@VoidElfMask_2) WHERE `id` = 91;

-- Gnomish: Mechagnome speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @MechagnomeMask,
    `race_mask_2` = `race_mask_2` | @MechagnomeMask_2 WHERE `id` = 46;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@MechagnomeMask),
    `race_mask_2` = `race_mask_2` & ~(@MechagnomeMask_2) WHERE `id` = 47;

-- Troll: ZandalariTroll speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @ZandalariTrollMask,
    `race_mask_2` = `race_mask_2` | @ZandalariTrollMask_2 WHERE `id` = 52;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@ZandalariTrollMask),
    `race_mask_2` = `race_mask_2` & ~(@ZandalariTrollMask_2) WHERE `id` = 53;

-- Draenei: LightforgedDraenei speak it
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` | @LightforgedDraeneiMask,
    `race_mask_2` = `race_mask_2` | @LightforgedDraeneiMask_2 WHERE `id` = 875;
UPDATE `skillraceclassinfo` SET `race_mask` = `race_mask` & ~(@LightforgedDraeneiMask),
    `race_mask_2` = `race_mask_2` & ~(@LightforgedDraeneiMask_2) WHERE `id` = 876;
