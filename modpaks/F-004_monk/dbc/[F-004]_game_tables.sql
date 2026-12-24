-- [F-004] monk: class 10's rows of the game tables (stock has them, unused) get the Druid's values: like the Druid, the
-- Monk is a leather hybrid on Agility or Intellect, and the core patch gives it the Druid's stat template. Rows are 100 per
-- class (32 per class for the rating scalars, one per class for the crit bases), in id order: class 10 is 901-1000, the
-- Druid 1001-1100.

UPDATE `gtchancetomeleecrit` m JOIN `gtchancetomeleecrit` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtchancetospellcrit` m JOIN `gtchancetospellcrit` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtoctregenhp` m JOIN `gtoctregenhp` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtoctregenmp` m JOIN `gtoctregenmp` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtregenhpperspt` m JOIN `gtregenhpperspt` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtregenmpperspt` m JOIN `gtregenmpperspt` d ON d.`auto_id` = m.`auto_id` + 100 SET m.`data` = d.`data` WHERE m.`auto_id` BETWEEN 901 AND 1000;
UPDATE `gtchancetomeleecritbase` m JOIN `gtchancetomeleecritbase` d ON d.`auto_id` = 11 SET m.`data` = d.`data` WHERE m.`auto_id` = 10;
UPDATE `gtchancetospellcritbase` m JOIN `gtchancetospellcritbase` d ON d.`auto_id` = 11 SET m.`data` = d.`data` WHERE m.`auto_id` = 10;
UPDATE `gtoctclasscombatratingscalar` m JOIN `gtoctclasscombatratingscalar` d ON d.`id` = m.`id` + 32 SET m.`data` = d.`data` WHERE m.`id` BETWEEN 289 AND 320;
