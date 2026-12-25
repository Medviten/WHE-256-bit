-- [F-004] monk: talenttab, generated from MoP 5.4.8's client data by tools/races/monk_class_port.py.
-- Regenerate it with the tool rather than editing it here.

DELETE FROM `talenttab` WHERE `id` IN (415, 416, 417);
INSERT INTO `talenttab` (`id`, `name_enus`, `name_kokr`, `name_frfr`, `name_dede`, `name_zhcn`, `name_zhtw`, `name_eses`, `name_esmx`, `name_ruru`, `name_jajp`, `name_ptpt`, `name_itit`, `name_unused_1`, `name_unused_2`, `name_unused_3`, `name_unused_4`, `name_flags`, `spell_icon`, `race_mask`, `class_mask`, `creature_family`, `order_index`, `background_file`) VALUES
(415, 'Brewmaster', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 16712190, 6340, 0, 512, 0, 0, 'MonkBrewmaster'),
(416, 'Mistweaver', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 16712190, 6340, 0, 512, 0, 1, 'MonkMistweaver'),
(417, 'Windwalker', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 16712190, 6340, 0, 512, 0, 2, 'MonkWindwalker');
