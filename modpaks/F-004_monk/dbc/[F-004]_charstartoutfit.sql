-- [F-004] monk: charstartoutfit: a copy of the race's Warrior outfit (Recruit's set, a sword), else its Rogue one, for
-- every race that can be a Monk (keep after the race modpaks and F-002). MoP gave Monks the Trainee's set; F-134's
-- Pandaren outfits have no Monk row.

SET @CharStartOutfitID = (SELECT COALESCE(MAX(id), 0) FROM `charstartoutfit`);
DELETE FROM `charstartoutfit` WHERE `class` = @Monk;

DROP TEMPORARY TABLE IF EXISTS `monk_outfit`;
CREATE TEMPORARY TABLE `monk_outfit` SELECT o.* FROM `charstartoutfit` o
INNER JOIN (SELECT DISTINCT `race` FROM `charbaseinfo` WHERE `class` = @Monk) b ON b.`race` = o.`race`
WHERE o.`class` = (SELECT MIN(CASE WHEN p.`class` = @Warrior THEN 0 WHEN p.`class` = @Rogue THEN 1 ELSE 2 END * 100 + p.`class`) % 100
                   FROM `charstartoutfit` p WHERE p.`race` = o.`race` AND p.`gender` = o.`gender` AND p.`class` != @DeathKnight);
UPDATE `monk_outfit` SET `id` = (@CharStartOutfitID := @CharStartOutfitID + 1), `class` = @Monk;
INSERT INTO `charstartoutfit` SELECT * FROM `monk_outfit`;
DROP TEMPORARY TABLE `monk_outfit`;
