-- Wherever Artisan Riding is taught, teach Master Riding (needs Riding 300) and Legendary Riding (needs Riding 375)
DELETE FROM `trainer_spell` WHERE `SpellId` IN (@SpellMasterRiding, @SpellLegendaryRiding);
INSERT INTO `trainer_spell` (`TrainerId`, `SpellId`, `MoneyCost`, `ReqSkillLine`, `ReqSkillRank`, `ReqAbility1`, `ReqAbility2`, `ReqAbility3`, `ReqLevel`, `VerifiedBuild`)
SELECT `TrainerId`, @SpellMasterRiding, @MasterRidingCost, @RidingSkill, 300, 0, 0, 0, @MasterRidingLevel, 0
FROM `trainer_spell` WHERE `SpellId` = @SpellArtisanRiding;
INSERT INTO `trainer_spell` (`TrainerId`, `SpellId`, `MoneyCost`, `ReqSkillLine`, `ReqSkillRank`, `ReqAbility1`, `ReqAbility2`, `ReqAbility3`, `ReqLevel`, `VerifiedBuild`)
SELECT `TrainerId`, @SpellLegendaryRiding, @LegendaryRidingCost, @RidingSkill, 375, 0, 0, 0, @LegendaryRidingLevel, 0
FROM `trainer_spell` WHERE `SpellId` = @SpellArtisanRiding;
