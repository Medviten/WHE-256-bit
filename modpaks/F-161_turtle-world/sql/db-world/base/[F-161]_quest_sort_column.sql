-- Turtle areas have ids of 61000 and up (turtle_world_port.py), above SMALLINT: widen QuestSortID before the
-- quest_template rows. The core reads the column as int32 since azerothcore-wotlk-256-bit 2afcaf86f, whose
-- pending_db_world update makes the same change; this file is for the deploy, which runs before the core starts.
ALTER TABLE `quest_template` MODIFY COLUMN `QuestSortID` INT NOT NULL DEFAULT 0;
