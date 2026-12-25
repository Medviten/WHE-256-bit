-- [F-190] master-riding: skilltiers: 0 inserts, 1 update, 0 deletes

-- Riding's ranks (SkillRaceClassInfo tier 223): stock stops at Artisan's 300; add Master (375) and Legendary (450).
-- The core reads a ranked skill's maximum per step from here, and the client draws the skill bar from it.
UPDATE `skilltiers` SET `value_5` = 375, `value_6` = 450 WHERE `id` = 223;
