-- [F-004] monk: charbaseinfo: MoP's Monk races (all but Goblin and Worgen, so not Gilnean either) and the Pandaren; with
-- F-002_mod-arac, every race (keep after the race modpaks and F-002)

DELETE FROM `charbaseinfo` WHERE `class` = @Monk;

-- F-002 lets every race be every class. A Human Druid only exists with it.
SET @MonkAnyRace = EXISTS (SELECT 1 FROM `charbaseinfo` WHERE `race` = @Human AND `class` = @Druid);

INSERT INTO `charbaseinfo` (`race`, `class`)
SELECT DISTINCT `race`, @Monk FROM `charbaseinfo`
WHERE @MonkAnyRace OR `race` IN (@Human, @Orc, @Dwarf, @NightElf, @Undead, @Tauren, @Gnome, @Troll, @BloodElf, @Draenei,
                                  @NeutralPandaren, @AlliancePandaren, @HordePandaren);
