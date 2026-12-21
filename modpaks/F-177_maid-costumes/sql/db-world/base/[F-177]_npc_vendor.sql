-- the maid costumes at Lisbeth Schneider (Stormwind's clothier, who already sells dresses) and
-- Qixdi Goodstitch (Booty Bay's cloth merchant, neutral, for the Horde)
DELETE FROM `npc_vendor` WHERE `entry` IN (1299, 2849) AND `item` IN (970500, 970501, 970502, 970503, 970510, 970511, 970512, 970513);
INSERT INTO `npc_vendor` (`entry`, `slot`, `item`, `maxcount`, `incrtime`, `ExtendedCost`) VALUES
  (1299, 0, 970500, 0, 0, 0), (1299, 0, 970501, 0, 0, 0), (1299, 0, 970502, 0, 0, 0), (1299, 0, 970503, 0, 0, 0),
  (1299, 0, 970510, 0, 0, 0), (1299, 0, 970511, 0, 0, 0), (1299, 0, 970512, 0, 0, 0), (1299, 0, 970513, 0, 0, 0),
  (2849, 0, 970500, 0, 0, 0), (2849, 0, 970501, 0, 0, 0), (2849, 0, 970502, 0, 0, 0), (2849, 0, 970503, 0, 0, 0),
  (2849, 0, 970510, 0, 0, 0), (2849, 0, 970511, 0, 0, 0), (2849, 0, 970512, 0, 0, 0), (2849, 0, 970513, 0, 0, 0);
