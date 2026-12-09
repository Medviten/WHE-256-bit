-- World DB export for questie_whe.py --world: run against the realm's world database in batch mode, e.g.
--   mysql -B acore_world < questie_world.sql > questie_world.tsv
-- Every result set starts with a header row whose first column is `t`; the script splits on that.
-- 256-bit schema (AllowableRaces_2.._4); on a 32-bit server replace those three columns with 0.

SELECT 'q' AS t, q.ID, q.LogTitle, q.QuestLevel, q.MinLevel, q.QuestSortID, q.Flags, q.StartItem,
    q.AllowableRaces, q.AllowableRaces_2, q.AllowableRaces_3, q.AllowableRaces_4,
    q.RequiredFactionId1, q.RequiredFactionValue1,
    q.RequiredNpcOrGo1, q.RequiredNpcOrGo2, q.RequiredNpcOrGo3, q.RequiredNpcOrGo4,
    q.RequiredItemId1, q.RequiredItemId2, q.RequiredItemId3, q.RequiredItemId4, q.RequiredItemId5, q.RequiredItemId6,
    q.ObjectiveText1, q.ObjectiveText2, q.ObjectiveText3, q.ObjectiveText4, q.LogDescription, q.RewardNextQuest,
    a.AllowableClasses, a.PrevQuestID, a.ExclusiveGroup, a.RequiredSkillID, a.RequiredSkillPoints,
    a.RequiredMinRepFaction, a.RequiredMinRepValue, a.RequiredMaxRepFaction, a.RequiredMaxRepValue, a.SpecialFlags,
    a.MaxLevel
FROM quest_template q LEFT JOIN quest_template_addon a ON a.ID = q.ID;

SELECT 'cs' AS t, id, quest FROM creature_queststarter;
SELECT 'ce' AS t, id, quest FROM creature_questender;
SELECT 'gs' AS t, id, quest FROM gameobject_queststarter;
SELECT 'ge' AS t, id, quest FROM gameobject_questender;

SELECT 'c' AS t, id, map, zoneId, position_x, position_y FROM creature;
SELECT 'ct' AS t, entry, name, subname, minlevel, maxlevel, `rank`, faction, npcflag, lootid, KillCredit1, KillCredit2
FROM creature_template;
SELECT 'g' AS t, id, map, zoneId, position_x, position_y FROM gameobject;
SELECT 'gt' AS t, entry, name, type, Data1 FROM gameobject_template;

-- Items and loot only for what quests ask for or start from. The loot queries read the item list from a derived
-- table: a bare IN (... UNION ...) is rerun for every loot row (hours on a full world DB), the derived one is built once
SELECT 'i' AS t, entry, name, class, subclass, Flags, ItemLevel, RequiredLevel, startquest FROM item_template
WHERE startquest > 0 OR entry IN (SELECT StartItem FROM quest_template)
    OR entry IN (SELECT RequiredItemId1 FROM quest_template) OR entry IN (SELECT RequiredItemId2 FROM quest_template)
    OR entry IN (SELECT RequiredItemId3 FROM quest_template) OR entry IN (SELECT RequiredItemId4 FROM quest_template)
    OR entry IN (SELECT RequiredItemId5 FROM quest_template) OR entry IN (SELECT RequiredItemId6 FROM quest_template);
SELECT 'cl' AS t, Entry, Item FROM creature_loot_template WHERE Reference = 0 AND Item IN (SELECT item FROM (
    SELECT RequiredItemId1 AS item FROM quest_template UNION SELECT RequiredItemId2 FROM quest_template
    UNION SELECT RequiredItemId3 FROM quest_template UNION SELECT RequiredItemId4 FROM quest_template
    UNION SELECT RequiredItemId5 FROM quest_template UNION SELECT RequiredItemId6 FROM quest_template) AS q);
SELECT 'gl' AS t, Entry, Item FROM gameobject_loot_template WHERE Reference = 0 AND Item IN (SELECT item FROM (
    SELECT RequiredItemId1 AS item FROM quest_template UNION SELECT RequiredItemId2 FROM quest_template
    UNION SELECT RequiredItemId3 FROM quest_template UNION SELECT RequiredItemId4 FROM quest_template
    UNION SELECT RequiredItemId5 FROM quest_template UNION SELECT RequiredItemId6 FROM quest_template) AS q);
