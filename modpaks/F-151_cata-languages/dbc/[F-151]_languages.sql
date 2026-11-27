-- Gilnean and Goblin
DELETE FROM `languages` WHERE `id` IN (39, 40);
INSERT INTO `languages` (`id`, `name_enus`, `name_flags`) VALUES
  (39, 'Gilnean', 16712190),
  (40, 'Goblin', 16712190);
