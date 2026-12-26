-- From TrinityCore retail TDB 1210.26091's game_tele rows 2134, 2135, 2136, 2137, 2138, 2139, 2140, 2141, 2142, 2143, 2144, 2145, 2146, 2147, 2148, 2149, 2150 (all of them on map 2374).
DELETE FROM `game_tele` WHERE `map` IN (2374);
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(183000, -4190.35, 99.54, -113.64, 6.26, 2374, 'ZerethMortis'),
(183001, -3985.07, 100.21, -128.15, 0.02, 2374, 'ForgeOfAfterlives'),
(183002, -4449.32, 351.83, -36.52, 4.62, 2374, 'GenesisFields'),
(183003, -3829.25, 621.38, -65.01, 4.69, 2374, 'TheGreatVeldt'),
(183004, -4464.38, 54.28, -83.04, 4.26, 2374, 'DimensionalFalls'),
(183005, -4959.15, -105.39, -20.12, 3.76, 2374, 'CatalystGardens'),
(183006, -3829.49, -1404.43, 120.54, 4.71, 2374, 'TheSepulcherOfTheFirstOnesArea'),
(183007, -3735.71, -590.55, -7.68, 0.52, 2374, 'PilgrimsGrace'),
(183008, -3113.38, -869.02, -114.82, 5.30, 2374, 'ArrangmentIndex'),
(183009, -3102.68, -374.19, -96.91, 5.37, 2374, 'DesertedOverlook'),
(183010, -2690.82, -573.66, -145.09, 0.54, 2374, 'TheDreadPortal'),
(183011, -3391.32, 526.83, -104.40, 6.03, 2374, 'TerraceOfFormation'),
(183012, -2506.55, 103.87, -85.79, 5.99, 2374, 'AntecedentIsle'),
(183013, -3573.12, 710.31, -45.22, 5.24, 2374, 'ExilesHollow'),
(183014, -3833.66, 1049.13, 15.41, 1.60, 2374, 'PathOfInception'),
(183015, -4235.67, 770.85, -43.55, 5.21, 2374, 'Haven'),
(183016, -3577.44, 631.64, -44.90, 1.25, 2374, 'FaithsRepose');
