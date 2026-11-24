-- F-137 Emergency First Aid (54951 Alliance, 59930 Horde): the survivors carry the spellclick npcflag and
-- npc_er_beach_survivor credits the click, but AC sends that flag only to players who fit an npc_spellclick_spells row
-- (Player::CanSeeSpellClickOn), so without one the client never offered the click. Each gets the stock Linen Bandage
-- (746), cast by the clicker (cast_flags 1) on the survivor, as retail's quest bandages them. Hand-written.
DELETE FROM `npc_spellclick_spells` WHERE `npc_entry` IN (156609, 156610, 156612, 166786, 166791, 166796);
INSERT INTO `npc_spellclick_spells` (`npc_entry`, `spell_id`, `cast_flags`, `user_type`) VALUES
  (156609, 746, 1, 0),
  (156610, 746, 1, 0),
  (156612, 746, 1, 0),
  (166786, 746, 1, 0),
  (166791, 746, 1, 0),
  (166796, 746, 1, 0);
