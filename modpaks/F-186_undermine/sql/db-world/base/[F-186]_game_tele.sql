-- From TrinityCore retail TDB 1210.26091's game_tele rows 2255, 2257, 2259, 2273, 2274, 2275, 2276, 2277, 2278, 2279, 2280, 2281, 2282, 2283, 2284, 2285, 2286, 2287, 2288, 2289, 2290 (all of them on map 2706).
DELETE FROM `game_tele` WHERE `map` IN (2706);
INSERT INTO `game_tele` (`id`, `position_x`, `position_y`, `position_z`, `orientation`, `map`, `name`) VALUES
(186000, 570.09, 338.98, -6.26, 1.58, 2706, 'DemolitionDomeScenario'),
(186001, -23.61, 694.57, -19.55, 6.28, 2706, 'SidestreetSluice'),
(186002, 11.93, 556.65, 5.95, 3.94, 2706, 'LiberationOfUndermine'),
(186003, -0.22, 1061.57, 12.27, 1.57, 2706, 'UndermineEntrance'),
(186004, -0.23, 1009.16, 11.12, 1.57, 2706, 'SlamCentralStation'),
(186005, -486.92, 181.39, 15.49, 5.57, 2706, 'TheHeapsTWW'),
(186006, -486.92, 181.39, 15.49, 5.57, 2706, 'TheHeapsUndermine'),
(186007, -443.49, 384.94, 17.28, 3.97, 2706, 'VentureCoPayrollOffice'),
(186008, -318.56, 725.68, -17.13, 1.65, 2706, 'TheVatworks'),
(186009, -229.84, 508.75, 3.94, 0.25, 2706, 'Venturewood'),
(186010, -301.71, 338.03, 22.86, 1.30, 2706, 'VenturePlaza'),
(186011, -270.05, -108.56, 9.99, 0.24, 2706, 'EmeraldHillsGolfCourse'),
(186012, 86.65, 249.11, -15.27, 1.59, 2706, 'PublicParking'),
(186013, 362.73, 164.36, -15.88, 4.08, 2706, 'BlackwaterMarina'),
(186014, 371.80, -41.47, -8.71, 2.23, 2706, 'PlunderParty'),
(186015, 475.83, 119.52, -1.43, 6.25, 2706, 'PortAuthority'),
(186016, 87.70, 58.88, 11.46, 1.57, 2706, 'TheGallagio'),
(186017, -3.57, 529.80, 5.88, 3.92, 2706, 'TheIncontinentalHotel'),
(186018, 552.73, 359.87, 15.82, 3.09, 2706, 'DemolitionDome'),
(186019, 234.34, 744.99, 21.41, 5.97, 2706, 'HovelHill'),
(186020, 29.86, 564.18, 3.48, 0.82, 2706, 'Undermine');
