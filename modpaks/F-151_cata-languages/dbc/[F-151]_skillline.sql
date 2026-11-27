-- Language: Gilnean and Language: Goblin
DELETE FROM `skillline` WHERE `id` IN (791, 792);
INSERT INTO `skillline` (`id`, `category`, `cost`, `name_enus`, `name_flags`, `desc_flags`, `icon_id`, `verb_flags`, `can_link`) VALUES
  (791, 10, 0, 'Language: Gilnean', 16712190, 16712190, 1, 16712190, 0),
  (792, 10, 0, 'Language: Goblin', 16712190, 16712190, 1, 16712190, 0);
