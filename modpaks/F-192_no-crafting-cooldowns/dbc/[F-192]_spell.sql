-- Every profession recipe, other modpaks' included. 32 = SPELL_ATTR0_TRADESPELL: leaves out profession abilities
-- (Lifeblood, Basic Campfire, Wormhole: Gadgetzan...), which keep their cooldowns.
UPDATE `spell` SET `recovery_time` = 0, `category_recovery_time` = 0
WHERE (`attributes` & 32) <> 0
  AND (`recovery_time` <> 0 OR `category_recovery_time` <> 0)
  AND `id` IN (SELECT `spell_id` FROM `skilllineability` WHERE `skill_line` IN (
    129, -- First Aid
    164, -- Blacksmithing
    165, -- Leatherworking
    171, -- Alchemy
    182, -- Herbalism
    185, -- Cooking
    186, -- Mining
    197, -- Tailoring
    202, -- Engineering
    333, -- Enchanting
    356, -- Fishing
    393, -- Skinning
    755, -- Jewelcrafting
    773  -- Inscription
  ));
