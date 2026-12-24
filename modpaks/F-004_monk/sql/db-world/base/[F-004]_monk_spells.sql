-- [F-004] monk: the Monk trainer's list (class abilities MoP gives at a level; tree abilities are talents), generated from MoP 5.4.8's client data by tools/races/monk_class_port.py.
-- Regenerate it with the tool rather than editing it here.

DELETE FROM `trainer_spell` WHERE `TrainerId` = @MonkTrainerID;
INSERT INTO `trainer_spell` (`TrainerId`, `SpellId`, `MoneyCost`, `ReqSkillLine`, `ReqSkillRank`, `ReqLevel`) VALUES
(@MonkTrainerID, 100787, 90, 0, 0, 3), -- Tiger Palm
(@MonkTrainerID, 109132, 250, 0, 0, 5), -- Roll
(@MonkTrainerID, 100784, 490, 0, 0, 7), -- Blackout Kick
(@MonkTrainerID, 115546, 1960, 0, 0, 14), -- Provoke
(@MonkTrainerID, 115178, 2890, 0, 0, 17), -- Resuscitate
(@MonkTrainerID, 115450, 3610, 0, 0, 19), -- Detox
(@MonkTrainerID, 126892, 3610, 0, 0, 19), -- Zen Pilgrimage
(@MonkTrainerID, 115080, 4410, 0, 0, 21), -- Touch of Death
(@MonkTrainerID, 115921, 4410, 0, 0, 21), -- Legacy of the Emperor
(@MonkTrainerID, 124334, 4410, 0, 0, 21), -- Swift Reflexes
(@MonkTrainerID, 115203, 4840, 0, 0, 22), -- Fortifying Brew
(@MonkTrainerID, 115072, 5760, 0, 0, 24), -- Expel Harm
(@MonkTrainerID, 116095, 6760, 0, 0, 26), -- Disable
(@MonkTrainerID, 137562, 7840, 0, 0, 28), -- Nimble Brew
(@MonkTrainerID, 116705, 8410, 0, 0, 29), -- Spear Hand Strike
(@MonkTrainerID, 117959, 12960, 0, 0, 36), -- Crackling Jade Lightning
(@MonkTrainerID, 115078, 16000, 0, 0, 40), -- Paralysis
(@MonkTrainerID, 101546, 17640, 0, 0, 42), -- Spinning Crane Kick
(@MonkTrainerID, 117952, 24010, 0, 0, 49), -- Crackling Jade Lightning
(@MonkTrainerID, 117368, 37210, 0, 0, 61), -- Grapple Weapon
(@MonkTrainerID, 115176, 53290, 0, 0, 73), -- Zen Meditation
(@MonkTrainerID, 101643, 59290, 0, 0, 77), -- Transcendence
(@MonkTrainerID, 119996, 59290, 0, 0, 77); -- Transcendence: Transfer
