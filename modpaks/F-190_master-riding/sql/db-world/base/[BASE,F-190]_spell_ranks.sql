-- Riding's rank chain (Apprentice 1 .. Artisan 4): Master is rank 5 and Legendary rank 6, so learning one replaces the
-- rank before it
DELETE FROM `spell_ranks` WHERE `spell_id` IN (@SpellMasterRiding, @SpellLegendaryRiding);
INSERT INTO `spell_ranks` (`first_spell_id`, `spell_id`, `rank`) VALUES
(@SpellApprenticeRiding, @SpellMasterRiding, 5),
(@SpellApprenticeRiding, @SpellLegendaryRiding, 6);
