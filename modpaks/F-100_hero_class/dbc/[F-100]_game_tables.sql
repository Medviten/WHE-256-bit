-- [F-100] hero_class: the game tables end at class 11 (12 with F-172), and both the client and the core read a Hero's
-- (class 15) rows. A Hero uses Paladin's. Rows are 100 per class (32 per class for the rating scalars, one per class for
-- the crit bases), in id order, so classes 12-14 need rows too: they get Paladin's unless a modpak made its own (INSERT
-- IGNORE; F-172's Demon Hunter rows replace them either way). `auto_id` and `id` start at 1.

INSERT IGNORE INTO `gtchancetomeleecrit` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtchancetomeleecrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtchancetomeleecrit` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtchancetomeleecrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtchancetomeleecrit` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtchancetomeleecrit` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtchancetomeleecrit` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtchancetomeleecrit` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtchancetomeleecrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtchancetospellcrit` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtchancetospellcrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtchancetospellcrit` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtchancetospellcrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtchancetospellcrit` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtchancetospellcrit` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtchancetospellcrit` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtchancetospellcrit` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtchancetospellcrit` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenhp` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtoctregenhp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenhp` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtoctregenhp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenhp` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtoctregenhp` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtoctregenhp` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtoctregenhp` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtoctregenhp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenmp` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtoctregenmp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenmp` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtoctregenmp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtoctregenmp` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtoctregenmp` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtoctregenmp` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtoctregenmp` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtoctregenmp` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenhpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtregenhpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenhpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtregenhpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenhpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtregenhpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtregenhpperspt` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtregenhpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtregenhpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenmpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1000, `data` FROM `gtregenmpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenmpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1100, `data` FROM `gtregenmpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
INSERT IGNORE INTO `gtregenmpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1200, `data` FROM `gtregenmpperspt` WHERE `auto_id` BETWEEN 101 AND 200;
DELETE FROM `gtregenmpperspt` WHERE `auto_id` BETWEEN 1401 AND 1500;
INSERT INTO `gtregenmpperspt` (`auto_id`, `data`) SELECT `auto_id` + 1300, `data` FROM `gtregenmpperspt` WHERE `auto_id` BETWEEN 101 AND 200;

INSERT IGNORE INTO `gtchancetomeleecritbase` (`auto_id`, `data`) SELECT 12, `data` FROM `gtchancetomeleecritbase` WHERE `auto_id` = 2;
INSERT IGNORE INTO `gtchancetomeleecritbase` (`auto_id`, `data`) SELECT 13, `data` FROM `gtchancetomeleecritbase` WHERE `auto_id` = 2;
INSERT IGNORE INTO `gtchancetomeleecritbase` (`auto_id`, `data`) SELECT 14, `data` FROM `gtchancetomeleecritbase` WHERE `auto_id` = 2;
DELETE FROM `gtchancetomeleecritbase` WHERE `auto_id` = 15;
INSERT INTO `gtchancetomeleecritbase` (`auto_id`, `data`) SELECT 15, `data` FROM `gtchancetomeleecritbase` WHERE `auto_id` = 2;
INSERT IGNORE INTO `gtchancetospellcritbase` (`auto_id`, `data`) SELECT 12, `data` FROM `gtchancetospellcritbase` WHERE `auto_id` = 2;
INSERT IGNORE INTO `gtchancetospellcritbase` (`auto_id`, `data`) SELECT 13, `data` FROM `gtchancetospellcritbase` WHERE `auto_id` = 2;
INSERT IGNORE INTO `gtchancetospellcritbase` (`auto_id`, `data`) SELECT 14, `data` FROM `gtchancetospellcritbase` WHERE `auto_id` = 2;
DELETE FROM `gtchancetospellcritbase` WHERE `auto_id` = 15;
INSERT INTO `gtchancetospellcritbase` (`auto_id`, `data`) SELECT 15, `data` FROM `gtchancetospellcritbase` WHERE `auto_id` = 2;

INSERT IGNORE INTO `gtoctclasscombatratingscalar` (`id`, `data`) SELECT `id` + 320, `data` FROM `gtoctclasscombatratingscalar` WHERE `id` BETWEEN 33 AND 64;
INSERT IGNORE INTO `gtoctclasscombatratingscalar` (`id`, `data`) SELECT `id` + 352, `data` FROM `gtoctclasscombatratingscalar` WHERE `id` BETWEEN 33 AND 64;
INSERT IGNORE INTO `gtoctclasscombatratingscalar` (`id`, `data`) SELECT `id` + 384, `data` FROM `gtoctclasscombatratingscalar` WHERE `id` BETWEEN 33 AND 64;
DELETE FROM `gtoctclasscombatratingscalar` WHERE `id` BETWEEN 449 AND 480;
INSERT INTO `gtoctclasscombatratingscalar` (`id`, `data`) SELECT `id` + 416, `data` FROM `gtoctclasscombatratingscalar` WHERE `id` BETWEEN 33 AND 64;
