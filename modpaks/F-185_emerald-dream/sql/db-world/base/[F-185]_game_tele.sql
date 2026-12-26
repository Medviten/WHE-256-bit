-- From TrinityCore retail TDB 1210.26091's game_tele rows 2151, 2152, 2153, 2154, 2155, 2156, 2157, 2158, 2159, 2160, 2161, 2162, 2163, 2164, 2165 (all of them on map 2548).
DELETE FROM `game_tele` WHERE `map` IN (2548);
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(185000, -1134.45, 7336.62, 132.69, 0.88, 2548, 'EmeraldDreamDragonflight'),
(185001, -2289.68, 6929.88, 66.09, 2.36, 2548, 'RootBoundSanctuary'),
(185002, -2048.04, 8300.77, 58.98, 5.03, 2548, 'WhorlwingBasin'),
(185003, -1619.93, 6259.64, 42.06, 4.72, 2548, 'ShorelineRoots'),
(185004, -1886.40, 7062.66, 156.97, 1.55, 2548, 'Amirdrassil'),
(185005, -995.70, 7057.50, 85.87, 5.77, 2548, 'LushdreamCrags'),
(185006, -952.52, 8026.15, 39.76, 1.42, 2548, 'TheSmolderingCopse'),
(185007, -175.22, 8669.53, 31.25, 1.45, 2548, 'WellspringOfLife'),
(185008, 358.47, 7849.75, 146.22, 0.69, 2548, 'ScorchingChasm'),
(185009, 372.97, 8307.67, 109.34, 3.83, 2548, 'PrimalistStronghold'),
(185010, -276.96, 8248.23, 103.48, 4.86, 2548, 'WellspringOverlook'),
(185011, -36.52, 6972.46, 144.84, 2.44, 2548, 'EyeOfYsera'),
(185012, -1100.05, 5335.86, 25.28, 2.41, 2548, 'AncientBough'),
(185013, -1331.98, 5743.55, 45.04, 1.97, 2548, 'VerdantLanding'),
(185014, -1690.83, 7151.72, 202.40, 3.94, 2548, 'CentralEncampment');
