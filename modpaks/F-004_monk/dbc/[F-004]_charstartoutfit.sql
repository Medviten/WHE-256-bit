-- [F-004] monk: charstartoutfit: a copy of the race's Warrior outfit (Recruit's set) with a staff, else its Rogue one, for
-- every race that can be a Monk (keep after the race modpaks and F-002). With F-134 on, MoP's own Monk outfit instead
-- (below): F-134 ports its Trainee's items.

SET @CharStartOutfitID = (SELECT COALESCE(MAX(id), 0) FROM `charstartoutfit`);
DELETE FROM `charstartoutfit` WHERE `class` = @Monk;

DROP TEMPORARY TABLE IF EXISTS `monk_outfit`;
CREATE TEMPORARY TABLE `monk_outfit` SELECT o.* FROM `charstartoutfit` o
INNER JOIN (SELECT DISTINCT `race` FROM `charbaseinfo` WHERE `class` = @Monk) b ON b.`race` = o.`race`
WHERE o.`class` = (SELECT MIN(CASE WHEN p.`class` = @Warrior THEN 0 WHEN p.`class` = @Rogue THEN 1 ELSE 2 END * 100 + p.`class`) % 100
                   FROM `charstartoutfit` p WHERE p.`race` = o.`race` AND p.`gender` = o.`gender` AND p.`class` != @DeathKnight);
-- Monks know none of the Warriors' two-handed swords, axes and maces: a Bent Staff instead (InventoryType 17 too), and
-- no throwing axe for Trolls (25). Warrior outfits have their weapon in slot 1, 4 or 5
UPDATE `monk_outfit` SET
    `item_1` = IF(`inventory_type_1` = 17, @BentStaffItem, `item_1`), `display_item_1` = IF(`inventory_type_1` = 17, @BentStaffItemDisplay, `display_item_1`),
    `item_4` = IF(`inventory_type_4` = 17, @BentStaffItem, `item_4`), `display_item_4` = IF(`inventory_type_4` = 17, @BentStaffItemDisplay, `display_item_4`),
    `item_5` = IF(`inventory_type_5` = 17, @BentStaffItem, `item_5`), `display_item_5` = IF(`inventory_type_5` = 17, @BentStaffItemDisplay, `display_item_5`),
    `item_7` = IF(`inventory_type_7` = 25, 0, `item_7`), `display_item_7` = IF(`inventory_type_7` = 25, -1, `display_item_7`),
    `inventory_type_7` = IF(`inventory_type_7` = 25, -1, `inventory_type_7`);
UPDATE `monk_outfit` SET `id` = (@CharStartOutfitID := @CharStartOutfitID + 1), `class` = @Monk;
INSERT INTO `charstartoutfit` SELECT * FROM `monk_outfit`;
DROP TEMPORARY TABLE `monk_outfit`;

-- MoP's Monk outfit (5.4.8 CharStartOutfit class 10: Trainee's Vest, Leggings, Cord and Wristwraps, Trainee's Staff,
-- Hearthstone) while F-134's ports of its items are in Item.dbc. MoP's Worgen row (two pieces F-134 lacks) is left out:
-- every race takes the common one. Pandaren who start on the Wandering Isle (the races F-134 gave its Trainee's
-- outfits) get the staff from "The Lesson of the Iron Bough", so their slot only shows it, as F-134 does for its
-- classes; they also get MoP's Small Sugarcane Stalk.
SET @MonkMoPOutfit = (SELECT COUNT(*) FROM `item` WHERE `id` IN (72019, 72020, 77509, 77526, 73209, 77272)) = 6;
DROP TEMPORARY TABLE IF EXISTS `monk_wi_race`;
-- shortcut: F-134's generated rows put the Trainee's Vest in item_2; check every slot if that tool's order changes
CREATE TEMPORARY TABLE `monk_wi_race` SELECT DISTINCT `race` FROM `charstartoutfit` WHERE `item_2` = 72019 AND `class` != @Monk;
UPDATE `charstartoutfit` o LEFT JOIN `monk_wi_race` w ON w.`race` = o.`race` SET
    o.`item_1` = 72019, o.`display_item_1` = 105341, o.`inventory_type_1` = 5,
    o.`item_2` = 72020, o.`display_item_2` = 105342, o.`inventory_type_2` = 7,
    o.`item_3` = 77509, o.`display_item_3` = 105152, o.`inventory_type_3` = 6,
    o.`item_4` = 77526, o.`display_item_4` = 105156, o.`inventory_type_4` = 9,
    o.`item_5` = IF(w.`race` IS NOT NULL, 0, 73209), o.`display_item_5` = 104627, o.`inventory_type_5` = 17,
    o.`item_6` = 6948, o.`display_item_6` = 6418, o.`inventory_type_6` = 0,
    o.`item_7` = IF(w.`race` IS NOT NULL, 77272, 0), o.`display_item_7` = IF(w.`race` IS NOT NULL, 105391, -1), o.`inventory_type_7` = IF(w.`race` IS NOT NULL, 0, -1),
    o.`item_8` = 0, o.`display_item_8` = -1, o.`inventory_type_8` = -1,
    o.`item_9` = 0, o.`display_item_9` = -1, o.`inventory_type_9` = -1,
    o.`item_10` = 0, o.`display_item_10` = -1, o.`inventory_type_10` = -1,
    o.`item_11` = 0, o.`display_item_11` = -1, o.`inventory_type_11` = -1,
    o.`item_12` = 0, o.`display_item_12` = -1, o.`inventory_type_12` = -1,
    o.`item_13` = 0, o.`display_item_13` = -1, o.`inventory_type_13` = -1,
    o.`item_14` = 0, o.`display_item_14` = -1, o.`inventory_type_14` = -1,
    o.`item_15` = 0, o.`display_item_15` = -1, o.`inventory_type_15` = -1,
    o.`item_16` = 0, o.`display_item_16` = -1, o.`inventory_type_16` = -1,
    o.`item_17` = 0, o.`display_item_17` = -1, o.`inventory_type_17` = -1,
    o.`item_18` = 0, o.`display_item_18` = -1, o.`inventory_type_18` = -1,
    o.`item_19` = 0, o.`display_item_19` = -1, o.`inventory_type_19` = -1,
    o.`item_20` = 0, o.`display_item_20` = -1, o.`inventory_type_20` = -1,
    o.`item_21` = 0, o.`display_item_21` = -1, o.`inventory_type_21` = -1,
    o.`item_22` = 0, o.`display_item_22` = -1, o.`inventory_type_22` = -1,
    o.`item_23` = 0, o.`display_item_23` = -1, o.`inventory_type_23` = -1,
    o.`item_24` = 0, o.`display_item_24` = -1, o.`inventory_type_24` = -1
WHERE o.`class` = @Monk AND @MonkMoPOutfit;
DROP TEMPORARY TABLE `monk_wi_race`;
