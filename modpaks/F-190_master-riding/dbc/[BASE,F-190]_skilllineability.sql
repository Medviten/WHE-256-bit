-- [F-190] master-riding: skilllineability: 4 inserts, 1 update, 0 deletes

-- Master and Legendary Riding in the Riding skill line, as copies of Artisan Riding's row. Each rank replaces the one
-- before it in the spellbook (spell_parent_id is the spell that supersedes this one, as Expert Riding's row has it).
DROP TEMPORARY TABLE IF EXISTS `f190_sla`;
CREATE TEMPORARY TABLE `f190_sla` LIKE `skilllineability`;
INSERT INTO `f190_sla` SELECT * FROM `skilllineability` WHERE `skill_line` = @RidingSkill AND `spell_id` = @SpellArtisanRiding LIMIT 1;
UPDATE `f190_sla` SET `id` = @MasterRidingSkillLineAbility, `spell_id` = @SpellMasterRiding, `spell_parent_id` = @SpellLegendaryRiding;
INSERT INTO `f190_sla` SELECT * FROM `skilllineability` WHERE `skill_line` = @RidingSkill AND `spell_id` = @SpellArtisanRiding LIMIT 1;
UPDATE `f190_sla` SET `id` = @LegendaryRidingSkillLineAbility, `spell_id` = @SpellLegendaryRiding, `spell_parent_id` = 0
WHERE `id` <> @MasterRidingSkillLineAbility;

DELETE FROM `skilllineability` WHERE `id` IN (@MasterRidingSkillLineAbility, @LegendaryRidingSkillLineAbility,
    @RidingSkill310SkillLineAbility, @RidingSkill420SkillLineAbility);
INSERT INTO `skilllineability` SELECT * FROM `f190_sla`;
DROP TEMPORARY TABLE `f190_sla`;

UPDATE `skilllineability` SET `spell_parent_id` = @SpellMasterRiding
WHERE `skill_line` = @RidingSkill AND `spell_id` = @SpellArtisanRiding;

-- The flying speed passives: learned automatically once Riding reaches 375 / 450 and unlearned below it (acquire
-- method 1 = learned on skill value), the way F-015's Journeyman and Artisan passives are
INSERT INTO `skilllineability` (`id`, `skill_line`, `spell_id`, `required_races`, `required_classes`, `excluded_races`, `excluded_classes`, `min_skill_value`, `spell_parent_id`, `acquire_method`, `skill_grey_level`, `skill_yellow_level`, `character_points_1`, `character_points_2`) VALUES
(@RidingSkill310SkillLineAbility, @RidingSkill, @RidingSkill310, 0, 0, 0, 0, 375, 0, 1, 0, 0, 0, 0),
(@RidingSkill420SkillLineAbility, @RidingSkill, @RidingSkill420, 0, 0, 0, 0, 450, 0, 1, 0, 0, 0, 0);
