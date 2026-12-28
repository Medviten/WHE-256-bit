-- These would win over Spell.dbc: the recipe cooldowns F-076's restore_crafting_cd_timers adds.
DELETE FROM `spell_cooldown_overrides` WHERE `Id` IN (
  11479, 11480, 17187, 17559, 17560, 17561, 17562, 17563, 17564, 17565, 17566, 18560, 25146,
  26751, 28566, 28567, 28568, 28569, 29688, 31373, 32765, 32766, 36686);
