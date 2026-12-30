-- F-193: the world phases character creation offers (read at worldserver startup with TerrainPhasing.Enable = 1).
-- id is what the client sends (Phase_CharacterCreate.lua's CHARACTER_CREATE_PHASES has the same ids); 0 is the normal
-- world and has no row. aura_spell: the phase aura a new character has from its first login, until cancelled.
-- mirror_item: the item that turns that aura on and off, put in its bags (0 = none).
-- A row whose modpak is off is skipped, as its aura is not in the realm's Spell.dbc, so all of them can stay here.

CREATE TABLE IF NOT EXISTS `character_create_phase` (
  `id` TINYINT UNSIGNED NOT NULL,
  `aura_spell` INT UNSIGNED NOT NULL,
  `mirror_item` INT UNSIGNED NOT NULL DEFAULT 0,
  `comment` VARCHAR(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='WHE F-193 world phases offered at character creation';

DELETE FROM `character_create_phase` WHERE `id` IN (1, 2, 3);
INSERT INTO `character_create_phase` (`id`, `aura_spell`, `mirror_item`, `comment`) VALUES
(1, 14999017, 1619000, 'F-161 Turtle World, Turtle Mirror'),
(2, 153001, 1539000, 'F-153 Cataclysm World, Cataclysm Mirror'),
(3, 14999020, 1739000, 'F-173 Forever World, Forever Mirror');
