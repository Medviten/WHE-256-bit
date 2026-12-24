#!/usr/bin/env python3
"""Port a retail map's spawns and quests (Exile's Reach, F-137) from TrinityCore's retail TDB to AzerothCore.

  python -I -X utf8 retail_world_port.py TDB_WORLD_SQL CSV_DIR MODPAK [--map 2175] [--zone 10424] [--tag F-137]
                                         [--extra-maps 2261,2369,2236] [--world-map-area 1409] [--cache PICKLE]

TDB_WORLD_SQL is TrinityCore's TDB_full_world_*.sql (1210.26091 for F-137); --cache keeps the tables it reads in a
pickle, so later runs skip the 600 MB parse (delete it after changing TABLES). CSV_DIR holds wago.tools' exports of
the retail build the map's art comes from (12.1.5.70961): CreatureDisplayInfo, CreatureDisplayInfoExtra,
CreatureModelData, GameObjectDisplayInfo, FactionTemplate, Item, ItemSparse, ItemModifiedAppearance, ItemAppearance,
AreaTrigger, TaxiPathNode; file ids are named through the community listfile at LISTFILE. Writes
MODPAK/sql/db-world/base/zz_[AUTO,TAG]_world_*.sql, MODPAK/dbc/[TAG]_world_*.sql and MODPAK/wi_assets.txt (the models
and icons tools/models/mop_assets.py fetches and converts). Rerun after changing it; it replaces only its own files.

Spawns:
- every creature and object spawn on --map and --extra-maps: the island, the two ships' decks (transport maps 2261,
  2369: their crews are the ships' passengers, in deck coordinates) and Darkmaul Citadel (2236). Retail's phases become object visibility conditions (conditions source
  type 30, SourceId = the spawn's guid) carrying the phase's own conditions (quest states, team, auras): the island
  has more phases than a phasemask has bits. The core rechecks them on quest changes (F-137's core patch).
  Trigger creatures (flags_extra 0x80, the scripts' helpers) and object types 3.3.5a lacks are left out
- levels: retail scales them (ContentTuning), so a creature gets the level band of the areas it spawns in, along
  the island's quest route (AREA_LEVELS); critters level 1
- displays: stock ids are kept (the stock model, not retail's newer one); the rest are retail's rows with their
  models and textures (all in the model's folder), the model rows numbered from MODEL_BASE (retail's model ids mean
  other models than stock's or MoP's), displays another modpak uses moved to DISPLAY_BASE and up. Dressed NPCs
  (CreatureDisplayInfoExtra: HD bakes on retail race models) get a stock display of their race and sex: when the port
  sets display_names (legion_world_port.py), one whose stock NPCs share words of the name (Death Knight Vanguard ->
  Death Knight Initiate; another race only on two words), else the race's lowest
- factions 3.3.5a lacks: retail's hostile ones (enemy group has players) become 14, the rest 35
- scripts (ScriptName, SmartAI) are dropped, except the creatures the core's exiles_reach.cpp scripts (SCRIPTED);
  texts: TrinityCore's creature_text and the broadcast texts of those and of the scripts' conversations (--hotfixes)
- equipment: retail item ids, none in 3.3.5a: left out

Ships (the intro): TrinityCore's `transports` whose object carries a map of --extra-maps: the Alliance Ship and the
Horde Transport, continent transports on the island's map (guids TRANSPORT_GUIDS, which the core's
exiles_reach_start.cpp boards new characters on), with their retail paths (TaxiPath / TaxiPathNode, the loop padded
so AzerothCore's and the client's last-to-first teleport lands where the ship already is) and Map.dbc rows for the
decks (as stock's transport maps). The hunters' pets on deck, the boats and the invisible helpers are left out.

Darkmaul Citadel: the dungeon's MapDifficulty and instance_template, and area triggers in and out at its portals
(DUNGEON_TRIGGERS: TrinityCore enters it through the group finder only). Its map rows come from retail_map_port.py
(--tag F-137,DC).

Wowhead (--wowhead DIR: wowhead_givers.txt and wowhead_points.txt, read from saved Wowhead quest pages): its quest
givers and enders replace the inferred ones, and the NPCs and objects the quests need that TrinityCore only summons
(the Darkmaul gate's leaders, the class quests' trainers and ghosts, catapults, runestones) are spawned at its map
points (zone %, through retail's UiMapAssignment), on the nearest island spawn's height or the terrain's (--tiles),
each visible to its quests' faction until those quests are rewarded. CAPITAL_SPAWNS place the enders of An End to
Beginnings in Stormwind and Orgrimmar (3.3.5a's cities, not retail's Orgrimmar of Wowhead's points).

Quests (QuestSortID --zone, both factions' chains, class versions, the dungeon's):
- the Alliance and Horde chains share races (retail starts them from the faction's ship), so each quest gets a team
  condition (conditions source type 19) on top of retail's own; HORDE_QUESTS lists the Horde ones
- objectives: kill / talk (0, 3) and object (2) -> RequiredNpcOrGo, items (1) -> RequiredItem, area triggers (19) ->
  AreaTrigger.dbc rows, areatrigger_involvedrelation and the exploration flag. Criteria trees (14) have no 3.3.5a
  counterpart and are dropped (listed)
- class masks keep the 3.3.5a classes (CLASS_MASK); quests only for Monk, Demon Hunter or Evoker are left out
- QuestLevel -1 (the player's level), MinLevel 1; RewardMoney 0 (retail's comes from a table by level); gear comes
  from retail's quest packages (QuestPackageID), not ported yet
- quest items: retail's rows (names, stacks, bonding) with icon-only displays (ITEM_DISPLAY_BASE and up), Item.dbc rows
- objects the quests use keep their type (chests, goobers with the quest in data1, quest givers); the rest are props
"""
import argparse, collections, csv, glob, math, os, pickle, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cata_items import sql_value, ITEM_TEMPLATE_COLUMNS  # noqa: E402
from cata_gilneas_port import insert, in_list, go_rotation  # noqa: E402
from mop_wandering_isle_port import dbc_ids, taken, base_ids, config_range, pet_family, STOCK_DBC  # noqa: E402
import cata406_dbc_port as c406  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402

LISTFILE = "D:/wow-scratch/listfile/community-listfile.csv"
TABLES = ("creature", "gameobject", "creature_template", "creature_template_model", "creature_template_addon",
          "creature_addon", "creature_model_info", "creature_template_difficulty", "gameobject_template",
          "gameobject_addon", "gameobject_template_addon", "waypoint_path", "waypoint_path_node", "quest_template",
          "quest_template_addon", "quest_objectives", "quest_offer_reward", "quest_request_items", "quest_details",
          "creature_queststarter", "creature_questender", "gameobject_queststarter", "gameobject_questender",
          "conditions", "phase_area", "creature_loot_template", "gameobject_loot_template", "gameobject_questitem",
          "quest_poi", "quest_poi_points", "transports", "creature_text", "conversation_template",
          "conversation_line_template", "smart_scripts")
CREATURE_GUID = GAMEOBJECT_GUID = 13700001
TRANSPORT_GUIDS = {333479: 13701, 349879: 13702}    # Alliance Ship, Horde Transport: exiles_reach_start.cpp's
PATH_NODE_BASE = 137000                             # TaxiPathNode ids (stock's end at 46874, F-076's at 50000+)
# The scouting flights (The Scout-o-Matic 5000, The Choppy Booster Mk. 5): retail flies the copter (a vehicle) along
# TrinityCore's paths 15652600 / 15652601 out to the ogre ruins and back; here a taxi flight on the copter
# (exiles_reach.cpp's npc_er_scout_copter): TaxiPath id -> (from node, to node, mount creature). Free node ids under
# the taxi mask's 448 (stock and F-010 use the rest)
SCOUT_FLIGHTS = {13710: (429, 430, 156518), 13711: (431, 432, 167027)}
SCOUT_PATH = [(107.872, -2414.18, 95.6877), (115.21, -2420.22, 135.1), (156.118, -2398.14, 138.275),
              (182.069, -2381.79, 138.275), (211.519, -2379.63, 138.275),
              (236.5, -2360.0, 140.0), (211.5, -2335.0, 140.0), (186.5, -2360.0, 140.0),   # a turn over the ruins
              (174.542, -2386.82, 124.667), (140.0, -2405.0, 110.0), (107.872, -2414.18, 95.6877)]
# the dungeon's portals: (trigger id, map, x, y, z, radius) -> (map, x, y, z, orientation); the targets are
# TrinityCore's world_safe_locs 100096 (entrance) and 100097 (exit), the triggers at its Instance Portal objects
DUNGEON = 2236
DUNGEON_TRIGGERS = {(13700, 2175, 733.179, -1802.69, 191.606, 4.0): (2236, 911.153, -1765.64, 181.19, 3.6743),
                    (13701, 2236, 914.804, -1762.2, 184.382, 2.5): (2175, 721.7, -1838.4, 186.5, 4.3266)}
DUNGEON_DIFFICULTY_ID = 1370       # MapDifficulty row of the dungeon (normal, 5 players)
# on the decks: the hunters' class pets (retail shows the one your hunter has), the boat of the crash scene and the
# invisible helpers of TrinityCore's scripts
DROP_ENTRIES = {167337, 167342, 167345, 167347, 167348, 167352, 167375, 167343, 167344, 167346, 167349, 167350, 167351,
                156403, 155125, 168236,
                # Emergency First Aid's standing survivors: TrinityCore's templates of personal clones, never shown;
                # npc_er_beach_survivor stands the lying ones up instead
                151088, 151089, 154170, 166787, 166792, 166797}
KILL_CREDITS = {160737: 174954,    # Combat Dummy: Warming Up's credit (retail casts a credit spell on death)
                157091: 165150}    # Monstrous Cadaver: the boar ride's skeleton army
# Custom spells (3.3.5a has no retail counterpart), cloned from a stock spell: id -> (donor, name, changes). The core's
# exiles_reach.cpp scripts them (SPELL_SCRIPTS). Ids 137xxxxx (F-134 has 134xxxxx)
SPELL_RE_SIZER, SPELL_RIDE_BOAR, SPELL_RIDE_COPTER, SPELL_COPTER_BOMB = 13700001, 13700002, 13700003, 13700004
CUSTOM_SPELLS = {
    # Re-Sizer v9.0.1 (Re-sizing the Situation): a dummy on the targeted boar, from Inoculate Nestlewood Owlkin
    SPELL_RE_SIZER: (29528, "Re-Sizer v9.0.1", dict(effect_1=3, effect_apply_aura_name_1=0, effect_amplitude_1=0,
                                                   effect_trigger_spell_1=0, duration_index=0)),
    # Riding the Giant Boar (Ride of the Scientifically Enhanced Boar) / the Choppy Booster (The Re-Deather): Brown
    # Horse's mount for two minutes, instant, with a trample (Trample, 5568) or a bomb (SPELL_COPTER_BOMB) each 1.5
    # seconds around the rider: the skeleton army falls under it. The boar runs (ground speed +100%), the copter
    # flies (aura 207, mounted flight speed +100%, which lets its rider fly anywhere: no flying-area attribute)
    SPELL_RIDE_BOAR: (458, "Giant Boar", dict(effect_misc_value_a_1=156595, effect_base_points_2=99, cast_time_index=1,
                                              duration_index=4, effect_3=6, effect_apply_aura_name_3=23,
                                              effect_amplitude_3=1500, effect_trigger_spell_3=5568,
                                              effect_implicit_target_a_3=1)),
    SPELL_RIDE_COPTER: (458, "Choppy Booster Mk. 5", dict(effect_misc_value_a_1=167142, effect_apply_aura_name_2=207,
                                                          effect_base_points_2=99, cast_time_index=1, duration_index=4,
                                                          effect_3=6, effect_apply_aura_name_3=23,
                                                          effect_amplitude_3=1500,
                                                          effect_trigger_spell_3=SPELL_COPTER_BOMB,
                                                          effect_implicit_target_a_3=1)),
    # the Re-Deather's bombs: Fire Nova (about 100 fire damage to the enemies around), reaching 20 yards so it hits
    # the ground from the air
    SPELL_COPTER_BOMB: (11969, "Re-Deather Bomb", dict(effect_radius_index_1=9, cast_time_index=1)),
}
# TrinityCore's SmartAI of the island's creatures and the timed action lists they call, kept where AzerothCore's
# SmartAI does the same: these actions (talk, emote, emote state, orientation / look at, timed list, stand state,
# casts of spells stock has); the rest (animkits, retail spells, morphs) is left out. Waypoint chains (reached the
# end of path A -> start path B) become one looping path (creatures())
SMART_ACTIONS = {1, 5, 11, 17, 66, 80, 85, 90, 91}
# casters retail scripts in C++ or not at all: a stock caster's SmartAI of their level (AzerothCore's), as
# (event, event params, action, action params, target): Frostmane Shadowcaster's (1124) for the ogre and Darkmaul
# shadowcasters, Windfury Wind Witch's (2963) for the harpy boltcallers. Casters without mana get the mage class
SHADOWCASTER = [(1, (1000, 1000, 1800000, 1800000), 11, (20798, 1), 1, "Out of combat - Cast Demon Skin"),
                (0, (500, 500, 3400, 6400), 11, (20791, 64), 2, "In combat (at range) - Cast Shadow Bolt"),
                (0, (0, 0, 180000, 186200), 11, (11980, 0), 2, "In combat - Cast Curse of Weakness"),
                (2, (0, 15, 0, 0), 25, (1, 0), 1, "At 15% health - Flee for assist")]
BOLTCALLER = [(0, (1700, 3700, 4800, 7900), 11, (9532, 64), 2, "In combat (at range) - Cast Lightning Bolt"),
              (2, (5, 30, 0, 0), 11, (6982, 0), 2, "At 30% health - Cast Gust of Wind")]
CASTERS = {153242: SHADOWCASTER, 161006: SHADOWCASTER, 156821: SHADOWCASTER, 152843: BOLTCALLER}
SPELL_SCRIPTS = {SPELL_RE_SIZER: "spell_er_re_sizer", SPELL_RIDE_BOAR: "spell_er_ride", SPELL_RIDE_COPTER: "spell_er_ride"}
ITEM_SPELLS = {170557: SPELL_RE_SIZER, 178051: SPELL_RE_SIZER}    # the Re-Sizers, both factions
WOWHEAD_GUID = 13790001            # creature / object guids of the spawns placed at Wowhead's points
# An End to Beginnings' enders, at the cities' arrival points (exiles_reach_start.cpp's Kalecgos sends players there):
# entry -> (map, x, y, z, orientation, quest)
CAPITAL_SPAWNS = {154169: (0, -8829.6, 632.6, 94.2, 4.2, 55991),      # Captain Garrick, Stormwind Trade District
                  168431: (1, 1638.2, -4436.4, 15.6, 3.6, 59985)}     # Warlord Breka Grimaxe, Valley of Strength
# objectives a creature kill stands in for: quest objective id or (quest, credit creature) -> creature
OBJECTIVE_KILLS = {394065: 156814, 397381: 156814,   # "Gor'groth's final ritual stopped": Gor'groth
                   (55639, 156929): 156900, (59949, 167254): 156900,   # the ride out of Hrun's pit: Hrun's death
                   (55763, 153964): 153964, (59944, 153964): 153964}   # the harpy rescues: Bloodbeak's death
# credits retail gives through spells, scenes, summons or vehicles this port lacks: (quest, credit creature) -> the
# quest's NPC that gives the credit when talked to (gossip, SmartAI): rescues, spars, class ability practice
OBJECTIVE_TALKS = {(58915, 174978): 162943, (59972, 174978): 162943,       # Hjalmar's execution: Hjalmar
                   (58933, 175015): 163024, (59968, 175015): 167586,       # Gutgruk the Tough: the rogue
                   (59354, 164974): 156886, (59955, 164974): 167212, (59955, 167309): 167212,   # sheep: the mage
                   (59350, 174832): 156932, (59951, 174832): 166575,       # the Druid Stone: the druid
                   (58946, 174956): 162998,                                # the necrotic altar: Yorah
                   (58962, 163218): 163246, (59970, 167482): 167481,       # the voidwalker: the summoned one
                   (59349, 164865): 164835, (59957, 164865): 167537,       # Touch of Death: the monk
                   (59356, 164990): 156886, (59953, 164990): 167215}       # the stalker: the hunter
OBJECTIVE_DROP = {(55990, 161300), (59981, 161300),  # Controlling their Stones' hidden runestone credit (the runes count)
                  (60174, -351423), (66349, -376533)}  # objects TrinityCore has no template of (Horde's necrotic altar)
# objects only one faction's quest has spawns of: twin -> (spawned object, the twin's quest, the original's quest);
# each original gets a twin on its spot, each shown to its quest's faction until that quest is rewarded
GO_TWINS = {350796: (339568, 59949, 55639)}          # Who Lurks in the Pit's cocoons (Horde, Alliance)
TALK_KEYWORDS = re.compile(r"slain|defeat|destroy|kill", re.I)   # objective texts that mean a kill, not a talk
TALK_SCRIPTED = {244389}           # Kalecgos at the gate: exiles_reach_start.cpp
# creatures the core's exiles_reach.cpp scripts (TrinityCore's zone_exiles_reach.cpp, ported): entry -> ScriptName.
# Their templates are written even when nothing spawns them (the script summons them); no talk credit SmartAI
SCRIPTED = {160664: "npc_er_ship_sparring", 166583: "npc_er_ship_sparring",          # Stand Your Ground
            156609: "npc_er_beach_survivor", 156610: "npc_er_beach_survivor",        # Emergency First Aid
            156612: "npc_er_beach_survivor", 166786: "npc_er_beach_survivor",
            166791: "npc_er_beach_survivor", 166796: "npc_er_beach_survivor",
            165359: "npc_er_follower", 166805: "npc_er_follower",                    # Finding the Lost Expedition
            165360: "npc_er_follower", 175034: "npc_er_follower",                    # Northbound
            164577: "npc_er_combat_trainer", 166916: "npc_er_combat_trainer",        # Enhanced Combat Tactics
            150237: "npc_er_quilboar", 150238: "npc_er_quilboar",                    # the Quilboar Briarpatch
            151091: "npc_er_geolord", 154301: "npc_er_briarpatch_prisoner",
            167008: "npc_er_briarpatch_prisoner", 156676: "npc_er_ogre_overseer",
            156518: "npc_er_scout_copter", 167027: "npc_er_scout_copter",            # the scouting flights
            162817: "npc_er_torgok",                                                 # the boar ride / Re-Deather
            157300: "npc_er_boss", 156814: "npc_er_boss", 156900: "npc_er_boss",     # Tunk, Gor'groth, Hrun
            156595: "npc_er_ride", 167142: "npc_er_ride",                            # the boar / copter rides
            156891: "npc_er_follower", 156803: "npc_er_follower",                    # Westward Bound's scouts
            167225: "npc_er_follower", 167226: "npc_er_follower",
            153964: "npc_er_boss"}                                                   # Bloodbeak
# the SCRIPTED ones talked to (gossip flag): the scouting copters, the rides
SCRIPTED_GOSSIP = {156518, 167027, 156595, 167142}
# the SCRIPTED ones used (spellclick flag only, the "use" cursor; the AI's OnSpellClick): Emergency First Aid's survivors
SCRIPTED_CLICK = {156609, 156610, 156612, 166786, 166791, 166796}
# retail conversations (TrinityCore's zone_exiles_reach.cpp) whose lines exiles_reach.cpp speaks: their broadcast
# texts go to broadcast_text with the creatures' texts (the script names the lines by broadcast text id)
CONVERSATIONS = (11685, 12043, 12044, 12058, 12066, 12073, 12078, 12083, 12084, 12086, 12089, 12090, 12092, 12127,
                 12128, 12798, 12818, 12863, 13611, 13630, 13631, 13632, 13633, 13634, 13635, 13710, 13712, 13892,
                 13893, 13895, 14422, 14423, 14424, 14432, 14437, 14440, 14441, 14444, 14447, 14448, 14449, 14452,
                 14453, 14454, 14455, 14456, 14457, 14458, 14459, 14460, 14461, 14462, 14463, 14465, 14466, 14467,
                 14468, 14471, 14472, 14473, 14474, 14475, 14476, 14477, 14486, 14487, 14488, 14489, 14490, 14491,
                 14492, 14493, 14494, 14495, 14499, 14513, 14514, 14516, 14517, 14520, 14525, 14526, 14527, 14611,
                 14613, 15615, 15618)
# quest item chests nothing spawns (retail summons or phases them in): (object, npc it stands beside, how many);
# each copy beside every spawn of that NPC
CHEST_NEAR = [(341951, 162972, 3), (351426, 167184, 3),        # Withering Hemlock: the dead rogues
              (342366, 156886, 4), (342366, 167215, 4),        # Veil Blossom: the shaman quests' givers
              (346277, 156886, 1), (346278, 156886, 1), (346277, 167215, 1), (346278, 167215, 1),   # hunter's trap
              (350998, 163209, 1), (350998, 167478, 1)]        # Old Grimoire: the dead warlocks
# items retail hands over by script or from a lake: talking to the NPC gives them while the quest is taken
# npc -> [(item, quest)]
TALK_ITEMS = {156886: [(175979, 59355), (175975, 59352)],      # Meredy: the ice mote, her book from the lake
              167215: [(175979, 59952)], 167212: [(178229, 59954)]}   # Mithdran: the ice mote; Thrall: Herbert's book
# loot TrinityCore lacks: creature -> [(item, chance)], quest-required
LOOT_EXTRA = {153581: [(168601, 100)], 153582: [(168600, 100)], 153583: [(168599, 100)]}   # the ward stone ogres
PATH_BASE = 13700000
MODEL_BASE = 1370000
DISPLAY_BASE = 1370000
GO_DISPLAY_BASE = 137000
ITEM_DISPLAY_BASE = 1370000
TRIGGER = 0x80
# Exile's Reach's quest route (retail 1-10): beach and Murloc Hideaway, the camp, Darkmaul Plains, the Briarpatch,
# the Ogre Ruins, Harpy Roost, Hrun's Barrow, Killclaw's Lair, the bridge and Darkmaul Citadel
AREA_LEVELS = {10424: (1, 2), 10453: (1, 2), 10452: (2, 2), 12851: (2, 3), 10588: (2, 4), 10503: (3, 5),
               10529: (5, 7), 10528: (6, 8), 10527: (7, 9), 11011: (8, 10), 10568: (8, 9), 10530: (9, 10),
               10581: (9, 10)}    # Darkmaul Citadel (the dungeon map)
FACTIONS = {2753: 18}            # retail's island murlocs -> stock Murloc
FAMILIES = {151: 5}              # stag -> boar (F-128's choice), on top of F-134's map
CLASSIFICATION = {5: 0, 6: 0}    # trivial / minus mobs are normal in 3.3.5a
FALLBACK_DISPLAYS = {92803: 17578}   # Hrun the Exiled: a dressed skeleton -> stock skeleton
# retail race -> the stock race whose look a dressed NPC borrows (allied races, Pandaren, Worgen ...)
NAME_STOPWORDS = {"the", "of", "and", "an", "a", "to", "in", "on", "at", "for", "de", "la", "le", "von", "van"}


def name_words(*texts):
    """A creature's name and title as a set of lower-case words (for matching NPCs of the same calling)."""
    return {w for t in texts if t for w in re.findall(r"[a-z']+", t.lower()) if w not in NAME_STOPWORDS and len(w) > 2}


STOCK_RACE = {22: 1, 24: 1, 25: 1, 26: 1, 27: 4, 28: 6, 29: 10, 30: 11, 31: 8, 32: 1, 34: 3, 35: 9, 36: 2, 37: 7}
CLASS_MASK = 0x5FF               # 3.3.5a's classes; Monk (512) is F-100's Hero here, DH and Evoker don't exist
# TDB leaves most class quests' AllowableClasses 0 (retail restricts them by PlayerCondition): Wowhead's class, by
# title (both factions' copies share it). Without it everyone is offered them, and infer_givers chains them together
CLASS_QUESTS = {"Hjalmar's Final Execution": 1, "A Warrior's End": 1, "A Paladin's Service": 2, "The Divine's Shield": 2,
                "A Hunter's Trap": 4, "Hunting the Stalker": 4, "The Art of Taming": 4, "The Deadliest of Poisons": 8,
                "A Rogue's End": 8, "Resurrecting the Recruits": 16, "A Priest's End": 16, "A Shaman's Duty": 64,
                "A Mage's Knowledge": 128, "The Best Way to Use Sheep": 128, "A Warlock's Bargain": 256,
                "A Monk's Focus": 512, "One Last Spar": 512, "A Druid's Form": 1024}
ALLIANCE, HORDE = 469, 67
HORDE_QUESTS = set(range(59926, 60175)) - {60168} | {85679}
NEUTRAL_QUESTS = {66349}         # Training Rock: both factions
EXPLORATION = 0x2                # quest_template_addon.SpecialFlags
CONDITION_TYPES = {1, 2, 6, 8, 9, 14, 15, 28, 47}   # copied as they are (15: class masks match); 48 is remapped
# exploration triggers retail's AreaTrigger table lacks: TrinityCore spawns them itself (its `areatrigger` row and
# create properties); 3.3.5a's trigger is a sphere: (map, x, y, z, radius)
SERVER_TRIGGERS = {17635: (2175, -245.41, -2492.09, 18.3213, 40.0)}   # Finding the Lost Expedition: a 40-yard cylinder
GO_TYPES = {2, 3, 5, 10}
# TrinityCore's TDB names the givers of only 30 of the island's quests. The rest are inferred (infer_givers): the
# ender is the faction's quest giver standing within GIVER_RANGE of retail's turn-in marker (quest_poi objective -1),
# the starter the ender of the quest before it in the faction's quest lines (QuestLineXQuest; class quests follow
# their class's previous one in the same line, or the last quest for everyone), which also becomes its PrevQuestID
GIVER_RANGE = 25.0
# quests no data links: quest -> PrevQuestID
PREV_QUESTS = {}
QUEST_LINES = {ALLIANCE: (5366, 5367), HORDE: (5369, 5370)}
TEAM_NAMES = {ALLIANCE: {"Captain Garrick", "Henry Garrick", "Kee-La", "Bjorn Stouthands", "Alaria", "Austin Huxworth",
                         "Lindie Springstock", "Meredy Huntswell", "Quartermaster Richter", "Private Cole",
                         "Lady Jaina Proudmoore", "Ralia Dreamchaser"},
              HORDE: {"Warlord Breka Grimaxe", "Breka Grimaxe", "Shuja Grimaxe", "Bo", "Won'sa", "Mithdran Dawntracker",
                      "Cork Fizzlepop", "Lana Jordan", "Provisioner Jin'hake", "Provisoner Jin'hake", "Grunt Throg",
                      "Thrall", "Herbert Gloomburst"}}
B = "\\"


def tdb_tables(path, cache, tables=TABLES):
    """{table: [dict]} of TABLES from a TDB full world dump (values as strings, NULL as None)."""
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    tup = re.compile(r"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)")
    val = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|([^,]+)")
    unescape = lambda s: re.sub(r"\\(.)", lambda e: {"n": "\n", "r": "\r", "t": "\t", "0": "\0"}.get(e.group(1), e.group(1)), s)
    cols, cur, out = {}, None, collections.defaultdict(list)
    for line in open(path, encoding="utf8", errors="replace"):
        m = re.match(r"CREATE TABLE `(\w+)`", line)
        if m:
            cur = m.group(1)
            cols[cur] = []
            continue
        if cur:
            if line.startswith("  `"):
                cols[cur].append(line.split("`")[1])
            elif line.startswith(")"):
                cur = None
            continue
        m = re.match(r"INSERT INTO `(\w+)` VALUES", line)
        if not m or m.group(1) not in tables:
            continue
        for t in tup.finditer(line, m.end()):
            vals = [unescape(v.group(1)) if v.group(1) is not None else None if v.group(2) else v.group(3).strip()
                    for v in val.finditer(t.group(1))]
            out[m.group(1)].append(dict(zip(cols[m.group(1)], vals)))
    out = dict(out)
    if cache:
        pickle.dump(out, open(cache, "wb"))
    return out


def n(v, default=0):
    """A dump value as a number."""
    if v is None or v == "":
        return default
    if not isinstance(v, str):
        return v
    if v.lstrip("-").isdigit():
        return int(v)  # exact: float() drops the low bits of 64-bit values (race masks)
    f = float(v)
    return int(f) if f.is_integer() and "." not in v and "e" not in v.lower() else f


def retail_text(text):
    """A retail text for 3.3.5a: retail's icons (|T...|t) dropped, spell links (retail's ids) as plain names."""
    text = re.sub(r"\|T[^|]*\|t ?", "", text)
    return re.sub(r"\|c\w{8}\|H[^|]*\|h\[([^]]*)\]\|h\|r", r"\1", text)


def geoset_data(rows):
    """CreatureDisplayInfo's packed geoset choice (4 bits per group: ApplyMonsterGeosets) from a display's rows of
    retail's CreatureDisplayInfoGeosetData. Retail hides a group without a row (no hair under a Boralus guard's
    helmet) where 0 here shows all of it, so those get 15: a geoset models don't have.
    shortcut: groups past the eighth have no bits, they show everything; widen the client's field if one matters"""
    if not rows:
        return 0
    got = {n(r["GeosetIndex"]): n(r["GeosetValue"]) for r in rows}
    return sum((got.get(i) or 15) << 4 * i for i in range(8))


def table(csv_dir, name, key="ID"):
    csv.field_size_limit(1 << 24)
    with open(os.path.join(csv_dir, name + ".csv"), encoding="utf-8", newline="") as fh:
        return {r[key]: r for r in csv.DictReader(fh)}



def taken_item_names():
    """item id -> name in the other modpaks' item_template rows written entry, class, subclass, sound, name first."""
    from mop_wandering_isle_port import MODPAKS, TAG, SHARED_WITH  # noqa: E402 (late: TAG is set per run)
    out = {}
    row = re.compile(r"^\s*\(\s*(\d+),\s*-?\d+,\s*-?\d+,\s*-?\d+,\s*'((?:[^'\\]|\\.)*)'", re.M)
    for path in glob.glob(os.path.join(MODPAKS, "*", "sql", "**", "*item_template*.sql"), recursive=True):
        if any(os.sep + t in path for t in (TAG,) + SHARED_WITH):
            continue
        for m in row.finditer(open(path, encoding="utf8", errors="replace").read()):
            out[int(m.group(1))] = m.group(2).replace("\\'", "'")
    return out

class Port:
    def __init__(self, a):
        self.a, self.files, self.dropped = a, {}, collections.defaultdict(list)
        t = self.t = tdb_tables(a.tdb, a.cache)
        self.ct = {n(r["entry"]): r for r in t["creature_template"]}
        self.got = {n(r["entry"]): r for r in t["gameobject_template"]}
        self.spawns, self.gspawns = [], []
        self.maps = {a.map} | {int(m) for m in a.extra_maps.split(",") if m}
        for r in t["creature"]:
            if n(r["map"]) not in self.maps:
                continue
            e = n(r["id"])
            if e in DROP_ENTRIES:
                self.dropped["deck pets, scene boats and invisible helpers"].append(e)
            elif e not in self.ct:
                self.dropped["spawns of creatures the TDB doesn't define"].append(e)
            elif n(self.ct[e]["flags_extra"]) & TRIGGER:
                self.dropped["trigger creatures (scripts' helpers)"].append(e)
            else:
                self.spawns.append(r)
        for r in t["gameobject"]:
            if n(r["map"]) not in self.maps:
                continue
            g = self.got.get(n(r["id"]))
            if not g or n(g["type"]) not in GO_TYPES:
                self.dropped["object spawns of types 3.3.5a lacks"].append("%s type %s" % (r["id"], g and g["type"]))
            else:
                self.gspawns.append(r)
        self.select_quests()
        self.wowhead_spawns()
        self.spawns.sort(key=lambda r: n(r["guid"]))
        self.gspawns.sort(key=lambda r: n(r["guid"]))
        self.cguid = {r["guid"]: (WOWHEAD_GUID if "wh_quests" in r else CREATURE_GUID) + i
                      for i, r in enumerate(self.spawns)}
        self.gguid = {r["guid"]: (WOWHEAD_GUID if "wh_quests" in r else GAMEOBJECT_GUID) + i
                      for i, r in enumerate(self.gspawns)}
        self.stock_creatures = base_ids("creature_template")
        self.stock_gos = base_ids("gameobject_template")
        self.stock_items = base_ids("item_template")
        self.entries = sorted({n(r["id"]) for r in self.spawns} - self.stock_creatures)
        self.transports = [r for r in t.get("transports", []) if n(r["entry"]) in self.got
                           and n(self.got[n(r["entry"])]["type"]) == 15 and n(self.got[n(r["entry"])]["Data6"]) in self.maps]
        self.goentries = sorted(({n(r["id"]) for r in self.gspawns} | {n(r["entry"]) for r in self.transports})
                                - self.stock_gos)
        clash = (set(self.entries) & (config_range("NextCreatureID") | taken("creature_template", "entry"))) | \
            (set(self.goentries) & taken("gameobject_template", "entry"))
        if clash:
            sys.exit("entries another modpak uses: %s" % sorted(clash))
        self.stock_cdisp, self.stock_gdisp = dbc_ids("CreatureDisplayInfo"), dbc_ids("GameObjectDisplayInfo")
        self.stock_sounds, self.stock_ft = dbc_ids("CreatureSoundData"), dbc_ids("FactionTemplate")
        self.stock_families, self.stock_spells = dbc_ids("CreatureFamily"), dbc_ids("Spell")
        self.stock_emotes, self.stock_locks = dbc_ids("Emotes"), dbc_ids("Lock")
        self.stock_factions, self.stock_qinfo = dbc_ids("Faction"), dbc_ids("QuestInfo")
        self.cdi, self.cmd = table(a.csv_dir, "CreatureDisplayInfo"), table(a.csv_dir, "CreatureModelData")
        self.cdx = table(a.csv_dir, "CreatureDisplayInfoExtra")
        self.gdi, self.rft = table(a.csv_dir, "GameObjectDisplayInfo"), table(a.csv_dir, "FactionTemplate")
        self.assets = set()
        self.conditions = []
        # creatures the quests credit without being spawned (talk / spar / dummy credits): templates only, so the
        # quests keep those objectives
        credit = {n(o["ObjectID"]) for objs in self.objectives.values() for o in objs if n(o["Type"]) in (0, 3)}
        credit |= set(KILL_CREDITS.values()) | set(SCRIPTED)
        self.entries = sorted(set(self.entries) | ({e for e in credit if e in self.ct} - self.stock_creatures))
        clash = set(self.entries) & (config_range("NextCreatureID") | taken("creature_template", "entry"))
        if clash:
            sys.exit("entries another modpak uses: %s" % sorted(clash))
        self.talks = self.talk_credits()
        self.smart = self.smart_rows()

    # ---- Wowhead's quest givers and map points --------------------------------------------------------------------
    def world_xy(self, x, y):
        """World (x, y) of a zone map point in percent (retail's UiMapAssignment of --world-map-area)."""
        if not hasattr(self, "uimap"):
            rows = [r for r in table(self.a.csv_dir, "UiMapAssignment").values()
                    if n(r["UiMapID"]) == self.a.world_map_area and n(r["MapID"]) == self.a.map]
            f = {k: float(v) for k, v in max(rows, key=lambda r: float(r["Region_4"]) - float(r["Region_1"])).items()
                 if k.startswith(("Ui", "Region")) and k != "UiMapID"}
            span_y = (f["Region_4"] - f["Region_1"]) / (f["UiMax_0"] - f["UiMin_0"])
            span_x = (f["Region_3"] - f["Region_0"]) / (f["UiMax_1"] - f["UiMin_1"])
            self.uimap = (f["Region_4"] + f["UiMin_0"] * span_y, span_y, f["Region_3"] + f["UiMin_1"] * span_x, span_x)
        left, span_y, top, span_x = self.uimap
        return top - y / 100 * span_x, left - x / 100 * span_y

    def terrain_z(self, x, y, tiles=None):
        """Ground height of the converted tiles (--tiles, or the folder given) at (x, y): the nearest MCVT vertex."""
        tile, chunk = 533.3333333, 533.3333333 / 16
        tiles = tiles or self.a.tiles
        key = (tiles, int(32 - y / tile), int(32 - x / tile))
        if key not in self.adt:
            path = glob.glob(os.path.join(tiles, "*_%d_%d.adt" % key[1:]))
            self.adt[key] = []
            for f in path[:1]:
                d = open(f, "rb").read()
                mcin = 20 + struct.unpack_from("<16I", d, 20)[1] + 8
                for k in range(256):
                    h = struct.unpack_from("<I", d, mcin + k * 16)[0] + 8
                    px, py, pz = struct.unpack_from("<3f", d, h + 0x68)
                    mcvt = struct.unpack_from("<145f", d, h - 8 + struct.unpack_from("<I", d, h + 0x14)[0] + 8)
                    self.adt[key].append((px, py, pz, mcvt))
        for px, py, pz, mcvt in self.adt[key]:
            if px >= x > px - chunk and py >= y > py - chunk:
                return pz + mcvt[round((px - x) / chunk * 8) * 17 + round((py - y) / chunk * 8)]
        return None

    def ground_z(self, x, y):
        """The height of the nearest island spawn within 8 yards (buildings, bridges), else the terrain's."""
        near = min(((math.hypot(n(r["position_x"]) - x, n(r["position_y"]) - y), n(r["position_z"]))
                    for r in self.island), default=None)
        if near and near[0] < 8:
            return near[1]
        z = self.terrain_z(x, y) if self.a.tiles else None
        return near[1] if z is None and near else z

    def wowhead_spawns(self):
        """Wowhead's givers / enders (self.wh_start / wh_end) and spawns for what the quests need (see the docstring)."""
        self.wh_start, self.wh_end, self.wh_gstart, self.adt = {}, {}, {}, {}
        if not self.a.wowhead:
            return
        for line in open(os.path.join(self.a.wowhead, "wowhead_givers.txt"), encoding="utf-8"):
            q, sk, si, _, ek, ei, _ = line.rstrip("\n").split("|")
            if int(q) in self.quests:
                if sk == "npc" and int(si) in self.ct:
                    self.wh_start[int(q)] = int(si)
                if sk == "object" and int(si) in self.got:
                    self.wh_gstart[int(q)] = int(si)
                if ek == "npc" and int(ei) in self.ct:
                    self.wh_end[int(q)] = int(ei)
        self.island = [r for k in ("creature", "gameobject") for r in self.t[k] if n(r["map"]) == self.a.map]
        placed, gplaced = {n(r["id"]) for r in self.spawns}, {n(r["id"]) for r in self.gspawns}
        targets = {n(o["ObjectID"]) for objs in self.objectives.values() for o in objs}
        want, needed = collections.defaultdict(lambda: (set(), [])), set()
        for line in open(os.path.join(self.a.wowhead, "wowhead_points.txt"), encoding="utf-8"):
            q, zone, point, typ, e, _, x, y = line.rstrip("\n").split("|")
            q, typ, e = int(q), int(typ), int(e)
            if zone != str(self.a.zone) or q not in self.quests or (
                    point not in ("start", "end", "sourcerequirement") and e not in targets):
                continue
            # start / end points: only the giver or ender Wowhead names (it also maps retail's newer copies)
            if typ == 1 and point in ("start", "end") and e not in (self.wh_start.get(q), self.wh_end.get(q)):
                continue
            if typ == 1 and (e in placed or e not in self.ct or e in DROP_ENTRIES or n(self.ct[e]["flags_extra"]) & TRIGGER):
                continue
            if typ == 2 and (e in gplaced or e not in self.got or n(self.got[e]["type"]) not in GO_TYPES):
                continue
            want[(typ, e)][0].add(q)
            want[(typ, e)][1].append(self.world_xy(float(x), float(y)))
            if point not in ("start", "end"):
                needed.add((typ, e))
        for e, (m, x, y, z, o, q) in CAPITAL_SPAWNS.items():
            if q in self.quests and e in self.ct:
                want[(1, e)] = ({q}, [(x, y, z, o, m)])
        for (typ, e), (quests, pts) in sorted(want.items()):
            kept = []
            for p in pts:                               # one spawn per spot (Wowhead lists a point per 0.2%)
                if all(math.hypot(p[0] - k[0], p[1] - k[1]) > 6 for k in kept):
                    kept.append(p)
            if typ == 1 and (typ, e) not in needed and len(kept) > 1:
                # a giver / ender Wowhead shows at several spots (it walks, or stands elsewhere later): one spawn,
                # at the spot nearest their middle
                cx, cy = sum(k[0] for k in kept) / len(kept), sum(k[1] for k in kept) / len(kept)
                kept = [min(kept, key=lambda k: math.hypot(k[0] - cx, k[1] - cy))]
            for p in kept:
                x, y = p[0], p[1]
                z, o, m = p[2:] if len(p) > 2 else (self.ground_z(x, y), 0, self.a.map)
                if z is None:
                    self.dropped["Wowhead points off the tiles"].append(e)
                    continue
                row = dict(guid=str(9000000000 + len(self.spawns) + len(self.gspawns)), id=str(e), map=str(m),
                           areaId="0", position_x=round(x, 3), position_y=round(y, 3), position_z=round(z, 3),
                           orientation=o, PhaseId="0", PhaseGroup="0", spawntimesecs="120", wander_distance="0",
                           MovementType="0", wh_quests=sorted(quests))
                if typ == 1:
                    self.spawns.append(row)
                else:
                    row.update(rotation0="0", rotation1="0", rotation2="0", rotation3="1")
                    self.gspawns.append(row)
                self.dropped["spawned at Wowhead's points (%s)" % ("NPCs" if typ == 1 else "objects")].append(e)
        for twin, (orig, q_twin, q_orig) in GO_TWINS.items():
            if twin not in self.got or q_twin not in self.quests:
                continue
            for r in [r for r in self.gspawns if n(r["id"]) == orig]:
                r["wh_quests"] = [q_orig] if q_orig in self.quests else []
                self.gspawns.append(dict(r, guid=str(9000000000 + len(self.spawns) + len(self.gspawns)), id=str(twin),
                                         wh_quests=[q_twin]))
                self.dropped["objects given a twin of the other faction (GO_TWINS)"].append(twin)
        gplaced = {n(r["id"]) for r in self.gspawns}
        for go, npc, count in CHEST_NEAR:
            if go in gplaced or go not in self.got:
                continue
            quest = n(self.got[go]["Data8"])
            for r in [r for r in self.spawns if n(r["id"]) == npc and n(r["map"]) == self.a.map]:
                for i in range(count):
                    a = n(r["orientation"]) + 1.2 + i * 2 * math.pi / max(count, 3)
                    x, y = n(r["position_x"]) + 4 * math.cos(a), n(r["position_y"]) + 4 * math.sin(a)
                    self.gspawns.append(dict(guid=str(9000000000 + len(self.spawns) + len(self.gspawns)), id=str(go),
                                             map=str(self.a.map), areaId="0", position_x=round(x, 3),
                                             position_y=round(y, 3), position_z=round(self.ground_z(x, y), 3),
                                             orientation=0, PhaseId="0", PhaseGroup="0", spawntimesecs="30",
                                             rotation0="0", rotation1="0", rotation2="0", rotation3="1",
                                             wh_quests=[quest] if quest in self.quests else []))
                    self.dropped["quest chests placed beside their NPC (CHEST_NEAR)"].append(go)

    # ---- writing --------------------------------------------------------------------------------------------------
    def write(self, name, sql):
        if sql:
            self.files[os.path.join("sql", "db-world", "base", "zz_[AUTO,%s]_world_%s.sql" % (self.a.tag, name))] = \
                "-- Generated by tools/races/retail_world_port.py: change the script, not this file.\n\n" + sql

    def write_dbc(self, name, data, comment):
        out = ["-- %s. Generated by tools/races/retail_world_port.py.\n" % comment]
        for r in data:
            out.append("DELETE FROM `%s` WHERE `id` = %s;\nINSERT INTO `%s` SET\n%s;\n" % (
                name, r["id"], name, ",\n".join("  `%s` = %s" % (k, sql_value(v)) for k, v in r.items())))
        if data:
            self.files[os.path.join("dbc", "[%s]_world_%s.sql" % (self.a.tag, name))] = "\n".join(out)

    def paths(self, ids):
        want, out = {str(i) for i in ids}, {}
        for line in open(LISTFILE, encoding="utf8", errors="replace"):
            f, _, p = line.strip().partition(";")
            if f in want:
                out[f] = p
        return out

    # ---- quests: which, and their items ---------------------------------------------------------------------------
    def select_quests(self):
        addon = {n(r["ID"]): r for r in self.t["quest_template_addon"]}
        self.qaddon = addon
        self.quests = {}
        for r in self.t["quest_template"]:
            q = n(r["ID"])
            if n(r["QuestSortID"]) != self.a.zone:
                continue
            if r["LogTitle"] in CLASS_QUESTS and not n(addon.get(q, {}).get("AllowableClasses")):
                addon.setdefault(q, {})["AllowableClasses"] = str(CLASS_QUESTS[r["LogTitle"]])
            classes = n(addon.get(q, {}).get("AllowableClasses"))
            if classes and not classes & CLASS_MASK:
                self.dropped["quests only for classes 3.3.5a lacks (Monk, Demon Hunter, Evoker)"].append(q)
                continue
            self.quests[q] = r
        self.objectives = collections.defaultdict(list)
        for o in sorted(self.t["quest_objectives"], key=lambda o: (n(o["QuestID"]), n(o["StorageIndex"]), n(o["Order"]))):
            if n(o["QuestID"]) in self.quests:
                self.objectives[n(o["QuestID"])].append(o)
        # quest items: objectives, start items, drops, rewards
        items = set()
        for q, r in self.quests.items():
            items |= {n(r[k]) for k in ["StartItem"] + ["RewardItem%d" % i for i in range(1, 5)]
                      + ["ItemDrop%d" % i for i in range(1, 5)] + ["RewardChoiceItemID%d" % i for i in range(1, 7)]}
            items |= {n(o["ObjectID"]) for o in self.objectives[q] if n(o["Type"]) == 1}
        self.wanted_items = items - {0}

    def port_items(self):
        """retail item -> item here; writes item_template, Item.dbc and icon-only ItemDisplayInfo rows."""
        csvd = self.a.csv_dir
        sparse, item = table(csvd, "ItemSparse"), table(csvd, "Item")
        app = table(csvd, "ItemAppearance")
        ima = {}
        for r in table(csvd, "ItemModifiedAppearance").values():
            ima.setdefault(r["ItemID"], r)
        taken_items = taken("item_template", "entry")
        self.item_map = {i: i for i in self.wanted_items if i in self.stock_items}
        new = sorted(i for i in self.wanted_items if i not in self.stock_items)
        icons = {}
        for i in new:
            f = item.get(str(i), {}).get("IconFileDataID", "0")
            if f in ("0", "") and str(i) in ima:
                f = app.get(ima[str(i)]["ItemAppearanceID"], {}).get("DefaultIconFileDataID", "0")
            icons[i] = f
        names = self.paths(icons.values())
        tmpl, dbc, disp = [], [], []
        same_items = None
        for k, i in enumerate(new):
            s, it = sparse.get(str(i)), item.get(str(i))
            if not s or not it:
                self.dropped["items retail's tables don't have"].append(i)
                continue
            if i in taken_items:
                if same_items is None:
                    same_items = taken_item_names()
                if same_items.get(i) != s["Display_lang"]:
                    sys.exit("item %d is another modpak's" % i)
                # the same retail item another retail port (F-175) defines too: both rows alike, either may load last
                self.dropped["items another modpak defines too (the same retail item)"].append(i)
            icon = names.get(icons[i], "").rsplit("/", 1)[-1].rsplit(".", 1)[0]
            if icon:
                self.assets.add("Interface\\Icons\\%s.blp" % icon)
            d = ITEM_DISPLAY_BASE + k
            disp.append(dict(id=d, left_model="", right_model="", left_model_texture="", right_model_texture="",
                             icon_1=icon, icon_2="", geoset_group_1=0, geoset_group_2=0, geoset_group_3=0, flags=0,
                             spell_visual_id=0, group_sound_index=0, helmet_geoset_male=0, helmet_geoset_female=0,
                             upper_arm_texture="", lower_arm_texture="", hands_texture="", upper_torso_texture="",
                             lower_torso_texture="", upper_leg_texture="", lower_leg_texture="", foot_texture="",
                             item_visual=0, particle_colour_id=0))
            cls, sub, inv = n(it["ClassID"]), n(it["SubclassID"]), n(it["InventoryType"])
            row = dict.fromkeys(ITEM_TEMPLATE_COLUMNS, 0)
            row.update(entry=i, **{"class": cls}, subclass=sub, SoundOverrideSubclass=-1, name=s["Display_lang"],
                       displayid=d, Quality=n(s["OverallQualityID"]) if "OverallQualityID" in s else 1, BuyCount=1,
                       BuyPrice=n(s["BuyPrice"]), SellPrice=n(s["SellPrice"]), InventoryType=inv, AllowableClass=-1,
                       AllowableRace=-1, ItemLevel=max(1, n(s["ItemLevel"])), RequiredLevel=n(s["RequiredLevel"]),
                       maxcount=n(s["MaxCount"]), stackable=max(1, n(s["Stackable"])),
                       ContainerSlots=n(s["ContainerSlots"]), bonding=n(s["Bonding"]),
                       description=s["Description_lang"] or "", startquest=n(s["StartQuestID"]) if
                       n(s["StartQuestID"]) in self.quests else 0, Material=n(it["Material"]),
                       sheath=n(it["SheatheType"]), ScriptName="", VerifiedBuild=0)
            for z in ("dmg_type1", "dmg_type2"):
                row[z] = 0
            if i in ITEM_SPELLS:            # used on its target (spelltrigger 0)
                row.update(spellid_1=ITEM_SPELLS[i], spelltrigger_1=0, spellcooldown_1=-1, spellcategorycooldown_1=-1)
            tmpl.append([row[c] for c in ITEM_TEMPLATE_COLUMNS])
            dbc.append([i, cls, sub, -1, n(it["Material"]), d, inv, n(it["SheatheType"])])
            self.item_map[i] = i
        self.write("05_item_template", insert("item_template", ITEM_TEMPLATE_COLUMNS, tmpl,
                                              "DELETE FROM `item_template` WHERE `entry` IN %s;" % in_list(r[0] for r in tmpl)
                                              if tmpl else None, "Retail's quest items (12.1.5), icon-only displays"))
        if dbc:
            self.files[os.path.join("dbc", "[%s]_world_item.sql" % self.a.tag)] = (
                "-- Item.dbc rows of the quest items. Generated by tools/races/retail_world_port.py.\n\n"
                + insert("item", "id class subclass sound_override_subclass material display_id inventory_type sheath"
                         .split(), dbc, "DELETE FROM `item` WHERE `id` IN %s;" % in_list(r[0] for r in dbc)))
        self.write_dbc("itemdisplayinfo", disp, "Icon-only displays of the quest items")

    def item(self, i):
        i = n(i)
        return self.item_map.get(i, 0) if i else 0

    # ---- conditions -----------------------------------------------------------------------------------------------
    def convert_conditions(self, rows, source_type, group, entry, source_id, what):
        """AzerothCore rows for retail condition rows (one source), or [] when nothing is left."""
        out = []
        for r in rows:
            ct = n(r["ConditionTypeOrReference"])
            v1, v2, v3 = n(r["ConditionValue1"]), n(r["ConditionValue2"]), n(r["ConditionValue3"])
            if ct == 48:                # retail: objective id, -, count -> quest, objective slot, count
                slot = self.objective_slot.get(v1)
                if not slot:
                    self.dropped["objective conditions of quests not ported"].append("%s %d" % (what, v1))
                    continue
                ct, (v1, v2) = 48, slot
            elif ct not in CONDITION_TYPES:
                self.dropped["condition types not mapped"].append("%s type %d" % (what, ct))
                continue
            out.append([source_type, group, entry, source_id, n(r["ElseGroup"]), ct, n(r["ConditionTarget"]), v1, v2,
                        v3, n(r["NegativeCondition"]), 0, 0, "", r["Comment"] or what])
        return out

    # ---- displays -------------------------------------------------------------------------------------------------
    def stock_named(self):
        """(race, sex) -> [(stock dressed display, words of the names of the stock creatures that use it)]."""
        from world_extras import ac_rows                # lazy: world_extras imports this module
        ce = c406.Dbc(os.path.join(STOCK_DBC, "CreatureDisplayInfoExtra.dbc"))
        cd = {r[0]: r for r in c406.Dbc(os.path.join(STOCK_DBC, "CreatureDisplayInfo.dbc")).records}
        names = {r["entry"]: (r["name"], r["subname"]) for r in ac_rows("creature_template")}
        words = collections.defaultdict(set)
        for r in ac_rows("creature_template_model"):
            if r["CreatureID"] in names:
                words[n(r["CreatureDisplayID"])] |= name_words(*names[r["CreatureID"]])
        out = collections.defaultdict(list)
        for d in sorted(words):
            x = cd.get(d) and cd[d][3] and ce.get(cd[d][3])
            if x:
                out[(x[1], x[2])].append((d, words[d]))
        return out

    def dressed_like(self, d, race, sex):
        """The stock dressed display whose NPCs share the most name words with retail display d's: its race and sex
        first, then any race when two words match ("Death Knight"); None without one."""
        want = getattr(self, "display_names", {}).get(d)
        if not want:
            return None
        if not hasattr(self, "_named"):
            self._named = self.stock_named()
        best = lambda cands, need: max(((len(want & w), -s) for s, w in cands if len(want & w) >= need), default=None)
        hit = best(self._named.get((race, sex), ()), 1)
        if not hit:
            hit = best([c for (r, x), l in self._named.items() if x == sex for c in l], 2)
        return -hit[1] if hit else None

    def stock_dressed(self):
        """(race, sex) -> the lowest stock display dressed as that race and sex."""
        cd = c406.Dbc(os.path.join(STOCK_DBC, "CreatureDisplayInfo.dbc"))
        ce = c406.Dbc(os.path.join(STOCK_DBC, "CreatureDisplayInfoExtra.dbc"))
        out = {}
        for r in sorted(cd.records):
            x = ce.get(r[3]) if r[3] else None
            if x:
                out.setdefault((x[1], x[2]), r[0])
        return out

    def displays(self, ids):
        """retail display -> display here; writes the new CreatureDisplayInfo / CreatureModelData rows."""
        taken_d = config_range("NextDisplayID") | taken("creaturedisplayinfo", "id")
        dressed = None
        out = {d: d for d in ids if d in self.stock_cdisp}
        out.update(FALLBACK_DISPLAYS)
        rows = []
        for d in sorted(ids):
            if d in out:
                continue
            r = self.cdi.get(str(d))
            if not r:
                self.dropped["displays retail lacks (fell back to 11686)"].append(d)
                out[d] = 11686
            elif r["ExtendedDisplayInfoID"] != "0":
                dressed = dressed or self.stock_dressed()
                x = self.cdx.get(r["ExtendedDisplayInfoID"], {})
                race, sex = n(x.get("DisplayRaceID"), 1), n(x.get("DisplaySexID"))
                race = STOCK_RACE.get(race, race if race <= 11 else 1)
                like = self.dressed_like(d, race, sex)
                if like:
                    out[d] = like
                    self.dropped["dressed NPCs shown as a stock NPC of the same calling (names share words)"].append(d)
                    continue
                out[d] = dressed.get((race, sex)) or dressed[(1, sex)]
                self.dropped["dressed NPCs shown as a stock NPC of their race (stage 2)"].append(d)
            else:
                rows.append(r)
        files = self.paths([self.cmd[r["ModelID"]]["FileDataID"] for r in rows]
                           + [r["TextureVariationFileDataID_%d" % i] for r in rows for i in range(4)])
        models, out_d, out_m = {}, [], []
        geosets = collections.defaultdict(list)
        for g in table(self.a.csv_dir, "CreatureDisplayInfoGeosetData").values():
            geosets[g["CreatureDisplayInfoID"]].append(g)
        self.gender = {}
        for r in rows:
            d, m = int(r["ID"]), self.cmd[r["ModelID"]]
            path = files.get(m["FileDataID"])
            if not path:
                self.dropped["displays whose model the listfile can't name (fell back to 11686)"].append(d)
                out[d] = 11686
                continue
            folder = path.rsplit("/", 1)[0]
            tex = [files.get(r["TextureVariationFileDataID_%d" % i]) for i in range(4)
                   if r["TextureVariationFileDataID_%d" % i] != "0"]
            if not all(x and x.rsplit("/", 1)[0] == folder for x in tex) or len(tex) > 3:
                self.dropped["displays with textures outside their model's folder (textures left out)"].append(d)
                tex = [x for x in tex if x and x.rsplit("/", 1)[0] == folder][:3]
            if path not in models:
                models[path] = MODEL_BASE + len(models)
                f = lambda k: float(m[k])
                out_m.append(dict(
                    id=models[path], flags=int(m["Flags"]) & 0xFFFF, model_path=path.upper().replace("/", B),
                    size_class=int(m["SizeClass"]), model_scale=f("ModelScale"), blood_id=0,
                    footprint_texture_id=0, footprint_texture_length=f("FootprintTextureLength"),
                    footprint_texture_width=f("FootprintTextureWidth"), footprint_particle_scale=f("FootprintParticleScale"),
                    foley_material_id=int(m["FoleyMaterialID"]), footstep_shake_size=0, death_thud_shake_size=0,
                    sound_data=int(m["SoundID"]) if int(m["SoundID"]) in self.stock_sounds else 0,
                    collision_width=f("CollisionWidth"), collision_height=f("CollisionHeight"),
                    mount_height=f("MountHeight"), **{"geo_box_%s_%s" % (mm, ax): f("GeoBox_%d" % (i * 3 + j))
                                                      for i, mm in enumerate(("min", "max"))
                                                      for j, ax in enumerate("xyz")},
                    world_effect_scale=f("WorldEffectScale"), attached_effect_scale=f("AttachedEffectScale"),
                    missile_collision_radius=f("MissileCollisionRadius"), missile_collision_push=f("MissileCollisionPush"),
                    missile_collision_raise=f("MissileCollisionRaise")))
                self.assets.add(path.upper().replace("/", B))
            here = d if d not in taken_d else DISPLAY_BASE + sum(1 for x in out_d if x["id"] >= DISPLAY_BASE)
            names = [x.rsplit("/", 1)[1].rsplit(".", 1)[0] for x in tex] + ["", "", ""]
            out_d.append(dict(id=here, model_id=models[path], sound_id=int(r["SoundID"]) if int(r["SoundID"]) in self.stock_sounds else 0,
                              extended_display_info_id=0, creature_model_scale=float(r["CreatureModelScale"]),
                              creature_model_alpha=int(r["CreatureModelAlpha"]), texture_variation_1=names[0],
                              texture_variation_2=names[1], texture_variation_3=names[2], portrait_texture_name="",
                              blood_level=0, blood_id=0, npc_sound_id=0, praticle_color_id=0,
                              creature_geoset_data=geoset_data(geosets.get(r["ID"])), obj_effect_package_id=0))
            self.gender[here] = int(r["Gender"]) if r["Gender"] in ("0", "1") else 2
            out[d] = here
        self.write_dbc("creaturemodeldata", out_m, "Retail creature models (CreatureModelData, 12.1.5) of the island's "
                       "spawns, numbered from %d; the files are WHE-common's patch-ER.MPQ" % MODEL_BASE)
        self.write_dbc("creaturedisplayinfo", out_d, "Retail creature displays (12.1.5) stock lacks; ids another "
                       "modpak uses moved to %d and up" % DISPLAY_BASE)
        return out

    def faction(self, ft):
        ft = FACTIONS.get(ft, ft)
        if ft in self.stock_ft:
            return ft
        r = self.rft.get(str(ft))
        hostile = bool(r and n(r["EnemyGroup"]) & 1)
        self.dropped["factions 3.3.5a lacks (hostile ones 14, the rest 35)"].append(ft)
        return 14 if hostile else 35

    # ---- creatures ------------------------------------------------------------------------------------------------
    def creatures(self):
        diff = {n(r["Entry"]): r for r in self.t["creature_template_difficulty"] if n(r["DifficultyID"]) == 0}
        levels = {}
        for r in self.spawns:
            lo, hi = AREA_LEVELS.get(n(r["areaId"]), AREA_LEVELS[self.a.zone])
            l0, h0 = levels.get(n(r["id"]), (99, 0))
            levels[n(r["id"])] = (min(lo, l0), max(hi, h0))
        givers = {n(r["id"]) for t in ("creature_queststarter", "creature_questender") for r in self.t[t]
                  if n(r["quest"]) in self.quests} | set(self.inferred[0].values()) | set(self.inferred[1].values())
        self.loot = {}
        loot_ids = collections.defaultdict(list)
        for r in self.t["creature_loot_template"]:
            loot_ids[n(r["Entry"])].append(r)
        models = [r for r in self.t["creature_template_model"] if n(r["CreatureID"]) in self.entries]
        disp = self.displays({n(r["CreatureDisplayID"]) for r in models})
        tmpl, movement, loot = [], [], []
        addons = {n(r["entry"]): r for r in self.t["creature_template_addon"]}
        for e in self.entries:
            r, d = self.ct[e], diff.get(e, {})
            lo, hi = (1, 1) if n(r["type"]) == 8 else levels.get(e, AREA_LEVELS[self.a.zone])
            if (r["ScriptName"] or r["AIName"]) and e not in SCRIPTED:
                self.dropped["scripts left for SmartAI (plan.md stage 3)"].append("%d %s" % (e, r["ScriptName"] or r["AIName"]))
            family = pet_family(FAMILIES.get(n(r["family"]), n(r["family"])), self.stock_families)
            rows = [x for x in loot_ids.get(n(d.get("LootID")), []) if not n(x["ItemType"]) and self.item(x["Item"])]
            rows += [dict(Item=str(i), Chance=str(c), QuestRequired="1", LootMode="1", GroupId="0", MinCount="1",
                          MaxCount="1", Comment="LOOT_EXTRA", ItemType="0") for i, c in LOOT_EXTRA.get(e, [])
                     if self.item(i)]
            loot += [[e, self.item(x["Item"]), 0, n(x["Chance"]), n(x["QuestRequired"]), n(x["LootMode"], 1) or 1,
                      n(x["GroupId"]), n(x["MinCount"], 1), n(x["MaxCount"], 1), x["Comment"] or ""] for x in rows]
            talk = e in self.talks or e in TALK_ITEMS or e in SCRIPTED_GOSSIP
            npcflag = n(r["npcflag"]) & 0x7FFFFFF | (2 if e in givers else 0) | (1 if talk else 0)
            # no spellclick but SCRIPTED_CLICK's (retail's vehicles): no npc_spellclick_spells rows, the server strips it
            npcflag &= ~0x1000000
            if e in SCRIPTED_CLICK:
                npcflag = 0x1000000
            tmpl.append([e, 0, 0, 0, KILL_CREDITS.get(e, 0), 0, r["name"], r["subname"] or None, r["IconName"] or None, 0, lo, hi, 0,
                         self.faction(n(r["faction"])), npcflag, n(r["speed_walk"], 1), n(r["speed_run"], 1.14286), 1, 1,
                         18, CLASSIFICATION.get(n(r["Classification"]), n(r["Classification"])), n(r["dmgschool"]),
                         n(d.get("DamageModifier"), 1), n(r["BaseAttackTime"], 2000) or 2000,
                         n(r["RangeAttackTime"], 2000) or 2000, n(r["BaseVariance"], 1) or 1,
                         n(r["RangeVariance"], 1) or 1,
                         8 if e in CASTERS and n(r["unit_class"], 1) in (1, 4) else n(r["unit_class"], 1) or 1,
                         n(r["unit_flags"]),
                         n(r["unit_flags2"]) & 0x3FFFF, 0, family, n(r["type"]), 0, e if rows else 0, 0, 0, 0, 0, 0, 0,
                         "SmartAI" if (talk or e in self.smart) and e not in SCRIPTED else "", n(r["MovementType"]), 1, n(d.get("HealthModifier"), 1), n(d.get("ManaModifier"), 1),
                         n(d.get("ArmorModifier"), 1), n(r["ExperienceModifier"], 1) or 1, n(r["RacialLeader"]), 0,
                         n(r["RegenHealth"], 1), 0, 0, SCRIPTED.get(e, ""), 0])
            a = addons.get(e)
            movement.append([e, 1, 1, 1 if a and n(a["AnimTier"]) == 3 else 0])
        cols = ("entry difficulty_entry_1 difficulty_entry_2 difficulty_entry_3 KillCredit1 KillCredit2 name subname "
                "IconName gossip_menu_id minlevel maxlevel exp faction npcflag speed_walk speed_run speed_swim "
                "speed_flight detection_range rank dmgschool DamageModifier BaseAttackTime RangeAttackTime BaseVariance "
                "RangeVariance unit_class unit_flags unit_flags2 dynamicflags family type type_flags lootid "
                "pickpocketloot skinloot PetSpellDataId VehicleId mingold maxgold AIName MovementType HoverHeight "
                "HealthModifier ManaModifier ArmorModifier ExperienceModifier RacialLeader movementId RegenHealth "
                "CreatureImmunitiesId flags_extra ScriptName VerifiedBuild").split()
        ents = in_list(self.entries)
        self.write("10_creature_template", insert("creature_template", cols, tmpl,
                                                  "DELETE FROM `creature_template` WHERE `entry` IN %s;" % ents))
        self.write("11_creature_template_model", insert(
            "creature_template_model", "CreatureID Idx CreatureDisplayID DisplayScale Probability VerifiedBuild".split(),
            [[n(r["CreatureID"]), n(r["Idx"]), disp[n(r["CreatureDisplayID"])], n(r["DisplayScale"], 1) or 1,
              n(r["Probability"], 1) or 1, 0] for r in sorted(models, key=lambda r: (n(r["CreatureID"]), n(r["Idx"])))],
            "DELETE FROM `creature_template_model` WHERE `CreatureID` IN %s;" % ents))
        self.write("12_creature_template_movement", insert(
            "creature_template_movement", "CreatureId Ground Swim Flight".split(), movement,
            "DELETE FROM `creature_template_movement` WHERE `CreatureId` IN %s;" % ents))
        info = {n(r["DisplayID"]): r for r in self.t["creature_model_info"]}
        rows, seen = [], set()
        for retail, here in sorted(disp.items()):
            if here in self.stock_cdisp or here in seen:
                continue
            seen.add(here)
            i = info.get(retail, {})
            rows.append([here, n(i.get("BoundingRadius"), 0.5), n(i.get("CombatReach"), 1.5), self.gender.get(here, 2), 0, 0])
        self.write("13_creature_model_info", insert(
            "creature_model_info", "DisplayID BoundingRadius CombatReach Gender DisplayID_Other_Gender VerifiedBuild".split(),
            rows, "DELETE FROM `creature_model_info` WHERE `DisplayID` IN %s;" % in_list(r[0] for r in rows) if rows else None))
        self.write("15_creature_template_addon", insert(
            "creature_template_addon", "entry path_id mount bytes1 bytes2 emote visibilityDistanceType auras".split(),
            [[e, 0, 0, self.bytes1(a), self.bytes2(a), self.emote(a), 0, self.auras(a)]
             for e, a in sorted(addons.items()) if e in self.entries],
            "DELETE FROM `creature_template_addon` WHERE `entry` IN %s;" % ents))
        self.write("50_creature_loot_template", insert(
            "creature_loot_template", "Entry Item Reference Chance QuestRequired LootMode GroupId MinCount MaxCount "
            "Comment".split(), loot, "DELETE FROM `creature_loot_template` WHERE `Entry` IN %s;" % ents))

    @staticmethod
    def bytes1(a):
        return n(a["StandState"]) | (n(a["VisFlags"]) << 16) | (n(a["AnimTier"]) << 24)

    @staticmethod
    def bytes2(a):
        return n(a["SheathState"]) | (n(a["PvPFlags"]) << 8)

    def emote(self, a, key="emote"):
        e = n(a[key]) if isinstance(a, dict) else n(a)
        return e if e in self.stock_emotes else 0

    def auras(self, a):
        keep = [x for x in (a["auras"] or "").split() if int(x) in self.stock_spells]
        return " ".join(keep) or None

    # ---- spawns ---------------------------------------------------------------------------------------------------
    def phase_conditions(self, kind, entry, guid, r):
        """Visibility conditions (source type 30) for a spawn in a retail phase."""
        if "wh_quests" in r:                            # Wowhead spawns: its faction, until its quests are rewarded
            for g, q in enumerate(r["wh_quests"]):
                self.conditions.append([30, kind, entry, guid, g, 8, 0, q, 0, 0, 1, 0, 0, "",
                                        "Wowhead spawn: until quest %d is rewarded" % q])
                if self.team(q):
                    self.conditions.append([30, kind, entry, guid, g, 6, 0, self.team(q), 0, 0, 0, 0, 0, "",
                                            "Wowhead spawn: quest %d's faction" % q])
            return
        phase = n(r["PhaseId"])
        if n(r["PhaseGroup"]):
            self.dropped["spawns in phase groups (shown to everyone)"].append(guid)
        if not phase:
            return
        rows = self.phase_rows.get(phase, {})
        area = n(r["areaId"])
        pick = rows.get(area) or rows.get(0) or (rows[min(rows)] if rows else [])
        out = self.convert_conditions(pick, 30, kind, entry, guid, "phase %d" % phase)
        # retail phases mostly test quest states, which a player of the other faction passes too ("not taken"): a
        # group whose quests are all one faction's shows only to that faction
        for g in sorted({r[4] for r in out}):
            grp = [r for r in out if r[4] == g]
            teams = {self.team(r[7]) for r in grp if r[5] in (8, 9, 14, 28, 47, 48) and r[7] in self.quests}
            if len(teams) == 1 and None not in teams and not any(r[5] == 6 for r in grp):
                out.append([30, kind, entry, guid, g, 6, 0, teams.pop(), 0, 0, 0, 0, 0, "",
                            "phase %d: its quests' faction" % phase])
        self.conditions += out

    def spawn_rows(self):
        tag = "[gen %s %s]" % (self.a.tag, self.a.comment)
        self.phase_rows = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in self.t["conditions"]:
            if n(r["SourceTypeOrReferenceId"]) == 26:
                self.phase_rows[n(r["SourceGroup"])][n(r["SourceEntry"])].append(r)
        paths = {}
        addon = {r["guid"]: r for r in self.t["creature_addon"]}
        c, ca = [], []
        for r in self.spawns:
            guid = self.cguid[r["guid"]]
            a = addon.get(r["guid"])
            path = n(a["PathId"]) if a else 0
            if path:
                paths.setdefault(path, PATH_BASE + len(paths) + 1)
            move = n(r["MovementType"])
            if move == 2 and not path:
                move = 0
            c.append([guid, n(r["id"]), n(r["map"]), 0, 0, 1, 1, 0, n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"]), n(r["spawntimesecs"], 300), n(r["wander_distance"]), 0, 1, 0,
                      move, 0, 0, 0, "", 0, 1, tag])
            if a:
                ca.append([guid, paths.get(path, 0), 0, self.bytes1(a), self.bytes2(a), self.emote(a), 0, self.auras(a), ""])
            self.phase_conditions(0, n(r["id"]), guid, r)
        self.write("40_creature", insert(
            "creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x position_y position_z "
            "orientation spawntimesecs wander_distance currentwaypoint curhealth curmana MovementType npcflag "
            "unit_flags dynamicflags ScriptName VerifiedBuild CreateObject Comment".split(), c,
            "DELETE FROM `creature` WHERE `Comment` = '%s';" % tag))
        self.write("41_creature_addon", insert(
            "creature_addon", "guid path_id mount bytes1 bytes2 emote visibilityDistanceType auras Comment".split(), ca,
            "DELETE FROM `creature_addon` WHERE `guid` BETWEEN %d AND %d;" % (CREATURE_GUID, CREATURE_GUID + 99999)))
        mtype = {n(r["PathId"]): n(r["MoveType"]) for r in self.t["waypoint_path"]}
        nodes = collections.defaultdict(list)
        for r in self.t["waypoint_path_node"]:
            nodes[n(r["PathId"])].append(r)
        # retail chains paths by SmartAI (path A's end starts path B): one path of the whole loop
        chain = {n(r["event_param2"]): n(r["action_param2"]) for r in self.t["smart_scripts"]
                 if r["source_type"] == "0" and r["event_type"] == "40" and r["action_type"] == "53"}
        wp = []
        for path, new in paths.items():
            seq, cur = [], path
            while cur and cur not in seq:
                seq.append(cur)
                cur = chain.get(cur)
            point = 0
            for p in seq:
                for r in sorted(nodes[p], key=lambda r: n(r["NodeId"])):
                    wp.append([new, point if len(seq) == 1 else point + 1, n(r["PositionX"]), n(r["PositionY"]),
                               n(r["PositionZ"]), n(r["Orientation"]) if r["Orientation"] is not None else None, "",
                               n(r["Delay"]), mtype.get(path, 0), 0, 100, 0])
                    point += 1
            if len(seq) == 1:       # retail's own node ids (the SmartAI's waypoint events name them)
                for w, r in zip(wp[len(wp) - point:], sorted(nodes[path], key=lambda r: n(r["NodeId"]))):
                    w[1] = n(r["NodeId"])
        self.write("44_waypoint_data", insert(
            "waypoint_data", "id point position_x position_y position_z orientation Comment delay move_type action "
            "action_chance wpguid".split(), sorted(wp, key=lambda w: (w[0], w[1])),
            "DELETE FROM `waypoint_data` WHERE `id` BETWEEN %d AND %d;" % (PATH_BASE, PATH_BASE + 99999)))
        g = []
        for r in self.gspawns:
            guid = self.gguid[r["guid"]]
            g.append([guid, n(r["id"]), n(r["map"]), 0, 0, 1, 1, n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"])]
                     + [n(x) for x in go_rotation(r["orientation"], r["rotation0"], r["rotation1"], r["rotation2"], r["rotation3"])]
                     + [n(r["spawntimesecs"], 300), 255, 1, "", 0, tag])
            self.phase_conditions(1, n(r["id"]), guid, r)
        self.write("42_gameobject", insert(
            "gameobject", "guid id map zoneId areaId spawnMask phaseMask position_x position_y position_z orientation "
            "rotation0 rotation1 rotation2 rotation3 spawntimesecs animprogress state ScriptName VerifiedBuild "
            "Comment".split(), g, "DELETE FROM `gameobject` WHERE `Comment` = '%s';" % tag))

    # ---- objects --------------------------------------------------------------------------------------------------
    def gameobjects(self):
        taken_g = taken("gameobjectdisplayinfo", "id")
        rows = [self.got[e] for e in self.goentries]
        quest_of = {}                                   # object entry -> quest whose objective uses it
        for q, objs in self.objectives.items():
            for o in objs:
                if n(o["Type"]) == 2:
                    quest_of.setdefault(n(o["ObjectID"]), q)
        givers = {n(r["id"]) for t in ("gameobject_queststarter", "gameobject_questender") for r in self.t[t]
                  if n(r["quest"]) in self.quests}
        new = sorted({n(r["displayId"]) for r in rows} - self.stock_gdisp - {0})
        files = self.paths([self.gdi[str(d)]["FileDataID"] for d in new if str(d) in self.gdi])
        disp, out = {}, []
        for d in new:
            x = self.gdi.get(str(d))
            path = files.get(x["FileDataID"]) if x else None
            if not path:
                self.dropped["object displays nothing names"].append(d)
                continue
            path = path.replace("/", B)
            disp[d] = d if d not in taken_g else GO_DISPLAY_BASE + len([v for v in disp.values() if v >= GO_DISPLAY_BASE])
            out.append(dict(id=disp[d], model_name=re.sub(r"\.m2$", ".mdx", path, flags=re.I),
                            **{"sound_%d" % (i + 1): 0 for i in range(10)},
                            **{"geo_box_%s_%s" % (mm, ax): float(x["GeoBox_%d" % (i * 3 + j)])
                               for i, mm in enumerate(("min", "max")) for j, ax in enumerate("xyz")}))
            self.assets.add(path.upper() if path.lower().endswith(".m2") else path)
        tmpl, gloot, qitem = [], [], []
        loot_rows = collections.defaultdict(list)
        for r in self.t["gameobject_loot_template"]:
            loot_rows[n(r["Entry"])].append(r)
        for r in rows:
            e, d, typ = n(r["entry"]), n(r["displayId"]), n(r["type"])
            data = [n(r["Data%d" % i]) for i in range(24)]
            lock = data[0] if data[0] in self.stock_locks else 0
            used = e in quest_of or e in givers
            if typ == 3:                                # chest: lock, loot, restock .. linked trap, quest
                # retail's quest chests keep their loot in Data30 (personal loot); the quest in Data8 is left out:
                # the loot's quest requirement already decides, and one chest serves both factions' quests
                data = [lock, data[1] or n(r["Data30"])] + data[2:8] + [0] * 16
                # chests TrinityCore gives no loot rows: their gameobject_questitem, quest-required
                fallback = [dict(Item=x["ItemId"], Chance="100", QuestRequired="1", LootMode="1", GroupId="0",
                                 MinCount="1", MaxCount="1", Comment="gameobject_questitem", ItemType="0")
                            for x in self.t["gameobject_questitem"] if n(x["GameObjectEntry"]) == e]
                if data[1] and not loot_rows.get(data[1]):
                    loot_rows[data[1]] = fallback
                elif not data[1] and fallback:
                    data[1] = e
                    loot_rows[e] = fallback
                for x in loot_rows.get(data[1], []):
                    if not n(x["ItemType"]) and self.item(x["Item"]):
                        gloot.append([data[1], self.item(x["Item"]), 0, n(x["Chance"]), n(x["QuestRequired"]),
                                      n(x["LootMode"], 1) or 1, n(x["GroupId"]), n(x["MinCount"], 1), n(x["MaxCount"], 1),
                                      x["Comment"] or ""])
            elif typ == 10 and used:                    # goober: lock, the quest it counts for, .., spell
                spell = data[10] if data[10] in self.stock_spells else 0
                data = [lock, quest_of.get(e, 0), 0] + data[3:7] + [0, 0, 0, spell] + [0] * 13
            elif typ == 2:                              # quest giver
                data = [lock] + [0] * 23
            elif typ == 15:                             # ship: path, speed, acceleration, physics, deck map
                data = [self.path_ids[e], data[1], data[2], 0, 0, 1, data[6]] + [0] * 17
            else:
                if typ != 5:
                    self.dropped["objects no quest uses (made props)"].append("%d %s type %d" % (e, r["name"], typ))
                typ, data = 5, [0] * 24
            tmpl.append([e, typ, disp.get(d, d), r["name"], "", "", "", n(r["size"], 1)] + data + ["", "", 0])
        for r in self.t["gameobject_questitem"]:
            if n(r["GameObjectEntry"]) in self.goentries and self.item(r["ItemId"]):
                qitem.append([n(r["GameObjectEntry"]), n(r["Idx"]), self.item(r["ItemId"]), 0])
        cols = ("entry type displayId name IconName castBarCaption unk1 size " + " ".join("Data%d" % i for i in range(24))
                + " AIName ScriptName VerifiedBuild").split()
        gents = in_list(self.goentries)
        self.write("20_gameobject_template", insert("gameobject_template", cols, tmpl,
                                                    "DELETE FROM `gameobject_template` WHERE `entry` IN %s;" % gents))
        self.write("22_gameobject_questitem", insert(
            "gameobject_questitem", "GameObjectEntry Idx ItemId VerifiedBuild".split(), qitem,
            "DELETE FROM `gameobject_questitem` WHERE `GameObjectEntry` IN %s;" % gents))
        gloot = list({(r[0], r[1]): r for r in gloot}.values())   # chests sharing a loot id (both factions' campfires)
        self.write("51_gameobject_loot_template", insert(
            "gameobject_loot_template", "Entry Item Reference Chance QuestRequired LootMode GroupId MinCount MaxCount "
            "Comment".split(), gloot, "DELETE FROM `gameobject_loot_template` WHERE `Entry` IN %s;"
            % in_list({r[0] for r in gloot}) if gloot else None))
        self.write_dbc("gameobjectdisplayinfo", out, "Retail object displays (12.1.5) of the island's objects")

    # ---- ships and the dungeon ------------------------------------------------------------------------------------
    def ships(self):
        """Paths, transports and deck maps of the ships; runs before gameobjects() (path ids)."""
        taken_paths = taken("taxipath", "id")    # the decks' Map rows replace F-010's (retail's), as 2175's does
        nodes = collections.defaultdict(list)
        for r in table(self.a.csv_dir, "TaxiPathNode").values():
            nodes[n(r["PathID"])].append(r)
        self.path_ids, paths, path_nodes, maps, rows = {}, [], [], [], []
        node_id = PATH_NODE_BASE
        for r in sorted(self.transports, key=lambda r: n(r["guid"])):
            e = n(r["entry"])
            g = self.got[e]
            path, deck = n(g["Data0"]), n(g["Data6"])
            if path in taken_paths:
                sys.exit("TaxiPath %d is another modpak's" % path)
            ns = sorted(nodes[path], key=lambda x: n(x["NodeIndex"]))
            pos = [(float(x["Loc_0"]), float(x["Loc_1"]), float(x["Loc_2"]), n(x["ContinentID"])) for x in ns]
            # AzerothCore and the client drop a path's first and last node (spline ends) and teleport the ship from
            # its last node to its first: padded so the loop between them is closed and the teleport goes nowhere
            closed = abs(pos[0][0] - pos[-1][0]) + abs(pos[0][1] - pos[-1][1]) < 1.0
            pos = [pos[-2]] + pos + [pos[1]] if closed else [pos[-1]] + pos + [pos[0], pos[1]]
            self.path_ids[e] = path
            paths.append(dict(id=path, from_taxi_node=0, to_taxi_node=0, cost=0))
            for i, (x, y, z, m) in enumerate(pos):
                path_nodes.append(dict(id=node_id, path_id=path, node_index=i, map=m, x=x, y=y, z=z, flags=0, delay=0,
                                       arrival_event_id=0, departure_event_id=0))
                node_id += 1
            maps.append(dict(id=deck, directory="Transport%d" % e, instance_type=0, flags=1, pvp=0,
                             name_enus="Transport: Exile's Reach %s" % g["name"], name_flags=16712190, area_table_id=0,
                             desc_0_enus="", desc_0_flags=16712188, desc_1_enus="", desc_1_flags=16712188,
                             loading_screen_id=0, minimap_icon_scale=1.0, corpse_map_id=-1, corpse_x=0.0, corpse_y=0.0,
                             time_override=0, expansion=2, raid_offset=0, max_players=0))
            rows.append([TRANSPORT_GUIDS[e], e, "Exile's Reach: %s (new characters' intro)" % g["name"], ""])
        taxi_nodes = []
        for path, (start, end, mount) in sorted(SCOUT_FLIGHTS.items()):
            if path in taken_paths:
                sys.exit("TaxiPath %d is another modpak's" % path)
            name = "Exile's Reach: %s" % self.ct[mount]["name"]
            for node in (start, end):
                x, y, z = SCOUT_PATH[0]
                taxi_nodes.append(dict(id=node, map=self.a.map, x=x, y=y, z=z, name_enus=name, name_flags=16712190,
                                       mount_creature_id_1=mount, mount_creature_id_2=mount))
            paths.append(dict(id=path, from_taxi_node=start, to_taxi_node=end, cost=0))
            for i, (x, y, z) in enumerate(SCOUT_PATH):
                path_nodes.append(dict(id=node_id, path_id=path, node_index=i, map=self.a.map, x=x, y=y, z=z, flags=0,
                                       delay=0, arrival_event_id=0, departure_event_id=0))
                node_id += 1
        self.write_dbc("taxinodes", taxi_nodes, "The Exile's Reach scouting flights' ends (SCOUT_FLIGHTS)")
        self.write_dbc("taxipath", paths, "The Exile's Reach ships' paths (retail's) and scouting flights")
        self.write_dbc("taxipathnode", path_nodes, "The Exile's Reach ships' paths (retail's, padded at both ends) "
                                                   "and scouting flights (SCOUT_PATH)")
        self.write_dbc("map", maps, "The Exile's Reach ships' decks (transport maps, as stock's)")
        self.write("43_transports", insert("transports", "guid entry name ScriptName".split(), rows,
                                           "DELETE FROM `transports` WHERE `guid` IN %s;" % in_list(r[0] for r in rows)))

    def dungeon(self):
        """Darkmaul Citadel: difficulty, instance, the portals' area triggers."""
        self.dungeon_triggers = []
        if DUNGEON not in self.maps:
            return
        ids = {k[0] for k in DUNGEON_TRIGGERS}
        if DUNGEON_DIFFICULTY_ID in taken("mapdifficulty", "id") or ids & taken("areatrigger", "id"):
            sys.exit("MapDifficulty %d or area triggers %s are another modpak's" % (DUNGEON_DIFFICULTY_ID, sorted(ids)))
        self.write_dbc("mapdifficulty", [dict(id=DUNGEON_DIFFICULTY_ID, map_id=DUNGEON, difficulty=0, message_enus="",
                                              message_flags=16712188, lockout_duration=0, max_players=5,
                                              difficulty_string="")], "Darkmaul Citadel: normal, 5 players")
        self.dungeon_triggers = [dict(id=t, map_id=m, x=x, y=y, z=z, radius=rad, box_length=0.0, box_width=0.0,
                                      box_height=0.0, box_yaw=0.0) for t, m, x, y, z, rad in DUNGEON_TRIGGERS]
        self.write("38_areatrigger_teleport", insert(
            "areatrigger_teleport", "ID Name target_map target_position_x target_position_y target_position_z "
            "target_orientation".split(),
            [[k[0], "Darkmaul Citadel - %s" % ("Entrance" if v[0] == DUNGEON else "Exit")] + list(v)
             for k, v in sorted(DUNGEON_TRIGGERS.items())],
            "DELETE FROM `areatrigger_teleport` WHERE `ID` IN %s;" % in_list(sorted(ids))))
        self.write("39_instance_template", insert("instance_template", "map parent script allowMount".split(),
                                                  [[DUNGEON, self.a.map, "", 0]],
                                                  "DELETE FROM `instance_template` WHERE `map` = %d;" % DUNGEON))

    def poi_trigger(self, q, objective):
        """An area trigger for an exploration objective nothing places (TrinityCore scripts it): the objective's
        quest map marker, a sphere around its points (at least 10 yards) on the ground's height."""
        idx = {n(r["Idx1"]) for r in self.t["quest_poi"] if n(r["QuestID"]) == q and n(r["QuestObjectiveID"]) == objective}
        pts = [(n(r["X"]), n(r["Y"])) for r in self.t["quest_poi_points"] if n(r["QuestID"]) == q and n(r["Idx1"]) in idx]
        if not pts or not self.a.wowhead:
            return None
        x, y = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        z = self.ground_z(x, y)
        if z is None:
            return None
        rad = max(10.0, max(math.hypot(p[0] - x, p[1] - y) for p in pts))
        return dict(ContinentID=str(self.a.map), Pos_0=x, Pos_1=y, Pos_2=z, Radius=rad, Box_length=0, Box_width=0,
                    Box_height=0, Box_yaw=0)

    def talk_credits(self):
        """{npc entry: [credit creature]}: objectives retail credits by talking to, using an item on or riding an NPC
        (type 0 / 3 objectives on a spawned NPC whose text isn't a kill) and OBJECTIVE_TALKS. Gossip gives them."""
        spawned = {n(r["id"]) for r in self.spawns}
        out = collections.defaultdict(set)
        for q, objs in self.objectives.items():
            for o in objs:
                obj = n(o["ObjectID"])
                if n(o["Type"]) not in (0, 3) or (q, obj) in OBJECTIVE_DROP:
                    continue
                if (q, obj) in OBJECTIVE_TALKS:
                    out[OBJECTIVE_TALKS[(q, obj)]].add(obj)
                elif (obj in spawned and o["Description"] and not TALK_KEYWORDS.search(o["Description"])
                      and obj not in TALK_SCRIPTED and n(o["ID"]) not in OBJECTIVE_KILLS
                      and (q, obj) not in OBJECTIVE_KILLS):
                    out[obj].add(obj)
        return {e: sorted(c) for e, c in out.items() if e in self.entries and e not in SCRIPTED}

    def smart_rows(self):
        """{entry: [smart_scripts row]}: TrinityCore's SmartAI of the island's creatures (SMART_ACTIONS; not those the
        core scripts or the talk credits use) and CASTERS'; their timed action lists under entry -1 * list id"""
        stock_spell = lambda v: n(v) in self.stock_spells
        by = collections.defaultdict(list)
        for r in self.t["smart_scripts"]:
            by[(n(r["source_type"]), n(r["entryorguid"]))].append(r)

        def keep(r):
            a = n(r["action_type"])
            return a in SMART_ACTIONS and (a not in (11, 85) or stock_spell(r["action_param1"]))

        def port(rows):
            ok = {n(r["id"]) for r in rows if keep(r)}
            # linked rows (event 61) go with the row linking to them
            for r in sorted(rows, key=lambda r: n(r["id"])):
                if n(r["event_type"]) == 61 and not any(n(x["link"]) == n(r["id"]) and n(x["id"]) in ok for x in rows):
                    ok.discard(n(r["id"]))
            out = []
            for r in rows:
                if n(r["id"]) not in ok:
                    continue
                link = n(r["link"]) if n(r["link"]) in ok else 0
                out.append([n(r["entryorguid"]), n(r["source_type"]), n(r["id"]), link, n(r["event_type"]),
                            n(r["event_phase_mask"]), n(r["event_chance"], 100), n(r["event_flags"]) & 0x1FF]
                           + [n(r["event_param%d" % i]) for i in range(1, 6)] + [0, n(r["action_type"])]
                           + [n(r["action_param%d" % i]) for i in range(1, 7)] + [n(r["target_type"])]
                           + [n(r["target_param%d" % i]) for i in range(1, 5)]
                           + [n(r["target_%s" % c]) for c in "xyzo"] + [(r["comment"] or "")[:255]])
            return out

        out = {}
        for e in self.entries:
            if e in SCRIPTED or e in self.talks or e in TALK_ITEMS:
                continue
            if e in CASTERS:
                out[e] = [[e, 0, i, 0, ev, 0, 100, 0] + list(ep) + [0, 0, act] + list(ap) + [0, 0, 0, 0, tgt, 0, 0, 0, 0,
                                                                                          0, 0, 0, 0,
                                                                                          "%s - %s" % (self.ct[e]["name"], c)]
                          for i, (ev, ep, act, ap, tgt, c) in enumerate(CASTERS[e])]
                continue
            rows = port(by.get((0, e), []))
            for r in list(rows):
                if r[14] == 80:                         # its timed action lists
                    rows += port(by.get((9, r[15]), []))
            if rows:
                out[e] = rows
                self.dropped["TrinityCore SmartAI ported (SMART_ACTIONS)"].append(e)
        return out

    def talk_scripts(self):
        cols = ("entryorguid source_type id link event_type event_phase_mask event_chance event_flags event_param1 "
                "event_param2 event_param3 event_param4 event_param5 event_param6 action_type action_param1 "
                "action_param2 action_param3 action_param4 action_param5 action_param6 target_type target_param1 "
                "target_param2 target_param3 target_param4 target_x target_y target_z target_o comment").split()
        rows = []
        for e in sorted(self.smart):
            rows += self.smart[e]
        for e in sorted(set(self.talks) | set(TALK_ITEMS)):
            credits = self.talks.get(e, [])
            for i, c in enumerate(credits):
                rows.append([e, 0, i, 0, 64, 0, 100, 0, 0, 0, 0, 0, 0, 0, 33, c, 0, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0,
                             "%s - On gossip hello - Quest credit %d" % (self.ct[e]["name"], c)])
            for i, (item, q) in enumerate(TALK_ITEMS.get(e, []), len(credits)):
                if q not in self.quests or not self.item(item):
                    continue
                rows.append([e, 0, i, 0, 64, 0, 100, 0, 0, 0, 0, 0, 0, 0, 56, self.item(item), 1, 0, 0, 0, 0, 7, 0, 0, 0,
                             0, 0, 0, 0, 0, "%s - On gossip hello - Give quest item %d" % (self.ct[e]["name"], item)])
                self.conditions.append([22, i + 1, e, 0, 0, 9, 0, q, 0, 0, 0, 0, 0, "",
                                        "%s's quest item %d: only on quest %d" % (self.ct[e]["name"], item, q)])
        self.write("65_smart_scripts", insert("smart_scripts", cols, rows,
                                              "DELETE FROM `smart_scripts` WHERE (`source_type` = 0 AND `entryorguid` IN %s) "
                                              "OR (`source_type` = 9 AND `entryorguid` IN %s);"
                                              % (in_list(set(self.talks) | set(TALK_ITEMS) | set(self.smart)),
                                                 in_list({r[0] for rs in self.smart.values() for r in rs if r[1] == 9}
                                                         or {0})) if rows else None,
                                              "Talking to these NPCs gives the quest credits retail gives by an "
                                              "item, a ride or a scene (talk_credits)"))

    def texts(self):
        """The creatures' texts (TrinityCore's creature_text) and the broadcast texts they and the CONVERSATIONS'
        lines use (retail's BroadcastText, from TrinityCore's hotfixes: --hotfixes), at retail's ids, which stock's
        broadcast_text (up to 77865) and the other modpaks (100000 and up) don't use. Sounds are left out (retail's
        sound kits), and emotes and languages 3.3.5a lacks, and retail's icons and spell links in the texts"""
        if not self.a.hotfixes:
            return
        bt = {n(r["ID"]): r for r in tdb_tables(self.a.hotfixes, self.a.cache and self.a.cache + ".bt",
                                                ("broadcast_text",))["broadcast_text"]}
        emote = lambda v: n(v) if n(v) in self.stock_emotes else 0
        lang = lambda v: n(v) if n(v) in (0, 1, 7) else 0      # universal, orcish, common
        ents = set(self.entries)
        rows = [r for r in self.t["creature_text"] if n(r["CreatureID"]) in ents]
        ids = {n(r["BroadcastTextId"]) for r in rows}
        lines = {n(r["ID"]): r for r in table(self.a.csv_dir, "ConversationLine").values()}
        first = {n(r["Id"]): n(r["FirstLineId"]) for r in self.t["conversation_template"]}
        for c in CONVERSATIONS:
            line = first.get(c)
            while line and line in lines:
                ids.add(n(lines[line]["BroadcastTextID"]))
                line = n(lines[line]["NextConversationLineID"])
        ids = sorted(i for i in ids if i in bt)
        cols = ("CreatureID GroupID ID Text Type Language Probability Emote Duration Sound BroadcastTextId TextRange "
                "comment").split()
        self.write("66_creature_text", insert(
            "creature_text", cols,
            [[n(r["CreatureID"]), n(r["GroupID"]), n(r["ID"]), retail_text(r["Text"] or ""),
              n(r["Type"]), lang(r["Language"]),
              float(r["Probability"] or 0), emote(r["Emote"]), n(r["Duration"]), 0, n(r["BroadcastTextId"]),
              n(r["TextRange"]), (r["comment"] or "")[:255]] for r in rows],
            "DELETE FROM `creature_text` WHERE `CreatureID` IN %s;" % in_list(ents),
            "TrinityCore's texts of the island's creatures"))
        cols = ("ID LanguageID MaleText FemaleText EmoteID1 EmoteID2 EmoteID3 EmoteDelay1 EmoteDelay2 EmoteDelay3 "
                "SoundEntriesId EmotesID Flags VerifiedBuild").split()
        self.write("67_broadcast_text", insert(
            "broadcast_text", cols,
            [[i, lang(bt[i]["LanguageID"]), bt[i]["Text"] or "", bt[i]["Text1"] or "", emote(bt[i]["EmoteID1"]),
              emote(bt[i]["EmoteID2"]), emote(bt[i]["EmoteID3"]), n(bt[i]["EmoteDelay1"]), n(bt[i]["EmoteDelay2"]),
              n(bt[i]["EmoteDelay3"]), 0, 0, 0, 0] for i in ids],
            "DELETE FROM `broadcast_text` WHERE `ID` IN %s;" % in_list(ids),
            "Retail's broadcast texts of the creatures' texts and the scripts' conversation lines"))

    def custom_spells(self):
        """CUSTOM_SPELLS' Spell.dbc rows (stock's donor rows changed) and their spell_script_names."""
        import coa_racials as cr
        taken_spells = taken("spell", "id")
        donors = cr.load_spells(os.path.join(STOCK_DBC, "Spell.dbc"), {d for d, _, _ in CUSTOM_SPELLS.values()})
        rows = []
        for sid, (donor, name, changes) in sorted(CUSTOM_SPELLS.items()):
            if sid in taken_spells:
                sys.exit("spell %d is another modpak's" % sid)
            r = dict(zip(cr.COLUMNS, donors[donor]))
            r.update(changes, id=sid, spell_name_enus=name, spell_subtext_enus="", spell_desc_enus="",
                     spell_tooltip_enus="")
            rows.append(r)
        self.write_dbc("spell", rows, "Custom spells of the island's scripts (CUSTOM_SPELLS)")
        self.write("68_spell_script_names", insert(
            "spell_script_names", ["spell_id", "ScriptName"], sorted(SPELL_SCRIPTS.items()),
            "DELETE FROM `spell_script_names` WHERE `spell_id` IN %s;" % in_list(SPELL_SCRIPTS),
            "The custom spells' scripts (the core's exiles_reach.cpp)"))

    # ---- quests ---------------------------------------------------------------------------------------------------
    def team(self, q):
        return None if q in NEUTRAL_QUESTS else HORDE if q in HORDE_QUESTS else ALLIANCE

    def infer_givers(self):
        """(starters, enders, prev) for the quests the TDB gives no giver on the island (see GIVER_RANGE)."""
        import math
        on_island = {n(r["id"]) for r in self.spawns}
        rel = {k: collections.defaultdict(list) for k in ("creature_queststarter", "creature_questender")}
        for k in rel:
            for r in self.t[k]:
                if n(r["quest"]) in self.quests and n(r["id"]) in on_island:
                    rel[k][n(r["quest"])].append(n(r["id"]))
        turn_in = collections.defaultdict(list)
        blobs = {(n(r["QuestID"]), n(r["Idx1"])) for r in self.t["quest_poi"]
                 if n(r["ObjectiveIndex"]) == -1 and n(r["MapID"]) == self.a.map}
        for r in self.t["quest_poi_points"]:
            if (n(r["QuestID"]), n(r["Idx1"])) in blobs:
                turn_in[n(r["QuestID"])].append((n(r["X"]), n(r["Y"])))
        # island spawns only: the decks' are in deck coordinates
        givers = [r for r in self.spawns if n(self.ct[n(r["id"])]["npcflag"]) & 2 and n(r["map"]) == self.a.map]
        enders, starters, prev = {}, {}, {}
        for q in self.quests:
            if rel["creature_questender"].get(q) or q not in turn_in:
                continue
            pts = turn_in[q]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            names = TEAM_NAMES.get(self.team(q), set())
            best = min(((math.hypot(n(r["position_x"]) - cx, n(r["position_y"]) - cy), n(r["id"])) for r in givers
                        if self.ct[n(r["id"])]["name"] in names), default=None)
            if best and best[0] <= GIVER_RANGE:
                enders[q] = best[1]
        ender = lambda q: (rel["creature_questender"].get(q) or [enders.get(q)])[0]
        order = collections.defaultdict(list)
        for r in table(self.a.csv_dir, "QuestLineXQuest").values():
            order[n(r["QuestLineID"])].append((n(r["OrderIndex"]), n(r["QuestID"])))
        for team, lines in QUEST_LINES.items():
            # (line, quest); retail's lines mix the class quests in among the rest
            chain = [(line, q) for line in lines for _, q in sorted(order[line]) if q in self.quests]
            last, last_class = None, {}
            for line, q in chain:
                classes = n(self.qaddon.get(q, {}).get("AllowableClasses"))
                # a class quest follows its class's previous one in the same line, or the last quest for everyone
                before = last_class.get((line, classes)) or last
                if before and not rel["creature_queststarter"].get(q) and q not in starters and ender(before):
                    starters[q] = ender(before)
                    prev[q] = before
                elif classes and (line, classes) in last_class:
                    prev[q] = before            # the class's next quest, whoever gives it
                if classes:
                    last_class[(line, classes)] = q
                else:
                    last = q
        return starters, enders, prev

    def givers(self):
        self.inferred = self.infer_givers()
        for q, e in self.wh_start.items():             # Wowhead names them: better than the inference
            self.inferred[0][q] = e
        for q, e in self.wh_end.items():
            self.inferred[1][q] = e

    def quest_rows(self):
        qs = in_list(self.quests)
        self.objective_slot = {}
        qt, qa, triggers, involved = [], [], [], []
        at = table(self.a.csv_dir, "AreaTrigger")
        taken_at = taken("areatrigger", "id")
        for q, s in sorted(self.quests.items()):
            npc, items, texts, explore = [], [], [], []
            for o in self.objectives[q]:
                typ, obj = n(o["Type"]), n(o["ObjectID"])
                if (q, obj) in OBJECTIVE_DROP or (q, -obj) in OBJECTIVE_DROP:
                    self.dropped["objectives left out (OBJECTIVE_DROP)"].append("%d %d" % (q, obj))
                    continue
                kill = OBJECTIVE_KILLS.get(n(o["ID"])) or OBJECTIVE_KILLS.get((q, obj))
                if kill:
                    typ, obj = 0, kill
                if typ in (0, 3):
                    self.objective_slot[n(o["ID"])] = (q, len(npc))
                    npc.append((obj, n(o["Amount"]) or 1))
                    texts.append(o["Description"] or "")
                elif typ == 2:
                    self.objective_slot[n(o["ID"])] = (q, len(npc))
                    npc.append((-obj, n(o["Amount"]) or 1))
                    texts.append(o["Description"] or "")
                elif typ == 1:
                    if not self.item(obj):
                        self.dropped["item objectives of items not ported"].append("%d %d" % (q, obj))
                        continue
                    items.append((self.item(obj), n(o["Amount"]) or 1))
                elif typ == 19:
                    explore.append((obj, n(o["ID"])))
                else:
                    self.dropped["objective types 3.3.5a lacks (criteria trees; SmartAI later)"].append(
                        "%d type %d %s" % (q, typ, o["Description"] or ""))
            if len(npc) > 4 or len(items) > 6:
                self.dropped["quests with more objectives than 3.3.5a holds"].append(q)
            npc, items, texts = (npc + [(0, 0)] * 4)[:4], (items + [(0, 0)] * 6)[:6], (texts + [""] * 4)[:4]
            nxt = n(s["RewardNextQuest"])
            row = [q, n(s["QuestType"]), -1, 1, self.a.zone, n(s["QuestInfoID"]) if n(s["QuestInfoID"]) in self.stock_qinfo else 0,
                   n(s["SuggestedGroupNum"]), 0, 0, 0, 0, nxt if nxt in self.quests else 0,
                   min(n(s["RewardXPDifficulty"]), 9), 0, 0,
                   n(s["RewardDisplaySpell1"]) if n(s["RewardDisplaySpell1"]) in self.stock_spells else 0,
                   n(s["RewardSpell"]) if n(s["RewardSpell"]) in self.stock_spells else 0, 0, 0, self.item(s["StartItem"]),
                   n(s["Flags"]) & 0xFFFFF, 0]
            for i in range(1, 5):
                row += [self.item(s["RewardItem%d" % i]), n(s["RewardAmount%d" % i]) if self.item(s["RewardItem%d" % i]) else 0]
            for i in range(1, 5):
                row += [self.item(s["ItemDrop%d" % i]), n(s["ItemDropQuantity%d" % i]) if self.item(s["ItemDrop%d" % i]) else 0]
            for i in range(1, 7):
                row += [self.item(s["RewardChoiceItemID%d" % i]),
                        n(s["RewardChoiceItemQuantity%d" % i]) if self.item(s["RewardChoiceItemID%d" % i]) else 0]
            row += [0, 0, 0, 0, 0, 0, 0]
            for i in range(1, 6):
                f = n(s["RewardFactionID%d" % i])
                f = f if f in self.stock_factions else 0
                row += [f, n(s["RewardFactionValue%d" % i]) if f else 0, n(s["RewardFactionOverride%d" % i]) if f else 0]
            # retail's $<n>oa is objective n's amount; 3.3.5a would print it as it is
            amounts = [n(o["Amount"]) or 1 for o in self.objectives[q]]
            fix = lambda text: re.sub(r"\$(\d)oa", lambda m: str(amounts[int(m.group(1)) - 1])
                                      if int(m.group(1)) <= len(amounts) else m.group(0), text or "")
            row += [n(s["TimeAllowed"]), 0, 0, s["LogTitle"] or "", fix(s["LogDescription"]), fix(s["QuestDescription"]),
                    fix(s["AreaDescription"]), fix(s["QuestCompletionLog"])]
            for e, c in npc:
                row += [e, c]
            for i, c in items:
                row += [i, c]
            row += [0] + texts + [0]
            qt.append(row)
            a = self.qaddon.get(q, {})
            classes = n(a.get("AllowableClasses"))
            special = n(a.get("SpecialFlags")) & 0xF
            for t, oid in explore:
                r = at.get(str(t))
                if not r and t in SERVER_TRIGGERS:
                    m, x, y, z, rad = SERVER_TRIGGERS[t]
                    r = dict(ContinentID=str(m), Pos_0=x, Pos_1=y, Pos_2=z, Radius=rad, Box_length=0, Box_width=0,
                             Box_height=0, Box_yaw=0)
                if not r:
                    r = self.poi_trigger(q, oid)
                if not r:
                    self.dropped["area triggers nothing places (TrinityCore scripts them)"].append("%d %d" % (q, t))
                    continue
                if t in taken_at:
                    sys.exit("area trigger %d is another modpak's" % t)
                special |= EXPLORATION
                if t in {x[0] for x in involved}:
                    # AzerothCore keys areatrigger_involvedrelation by trigger alone (one quest each): a quest sharing
                    # a trigger with another (the faction twins) gets a copy of it under a new id above retail's
                    t = max(max(map(int, at)), max(x["id"] for x in triggers)) + 1
                    if t in taken_at:
                        sys.exit("area trigger %d is another modpak's" % t)
                involved.append([t, q])
                if t not in {x["id"] for x in triggers}:
                    triggers.append(dict(id=t, map_id=n(r["ContinentID"]), x=float(r["Pos_0"]), y=float(r["Pos_1"]),
                                         z=float(r["Pos_2"]), radius=float(r["Radius"]), box_length=float(r["Box_length"]),
                                         box_width=float(r["Box_width"]), box_height=float(r["Box_height"]),
                                         box_yaw=float(r["Box_yaw"])))
            link = lambda k: n(a.get(k)) if abs(n(a.get(k))) in self.quests else 0
            qa.append([q, n(a.get("MaxLevel")), classes & CLASS_MASK, 0,
                       link("PrevQuestID") or PREV_QUESTS.get(q) or self.inferred[2].get(q, 0),
                       link("NextQuestID"),
                       n(a.get("ExclusiveGroup")), link("BreadcrumbForQuestId"), 0, 0, 0, 0, 0, 0, 0, 0,
                       n(a.get("ProvidedItemCount")), special])
        cols = ("ID QuestType QuestLevel MinLevel QuestSortID QuestInfoID SuggestedGroupNum RequiredFactionId1 "
                "RequiredFactionId2 RequiredFactionValue1 RequiredFactionValue2 RewardNextQuest RewardXPDifficulty "
                "RewardMoney RewardMoneyDifficulty RewardDisplaySpell RewardSpell RewardHonor RewardKillHonor StartItem "
                "Flags RequiredPlayerKills").split()
        cols += sum((["RewardItem%d" % i, "RewardAmount%d" % i] for i in range(1, 5)), [])
        cols += sum((["ItemDrop%d" % i, "ItemDropQuantity%d" % i] for i in range(1, 5)), [])
        cols += sum((["RewardChoiceItemID%d" % i, "RewardChoiceItemQuantity%d" % i] for i in range(1, 7)), [])
        cols += "POIContinent POIx POIy POIPriority RewardTitle RewardTalents RewardArenaPoints".split()
        cols += sum((["RewardFactionID%d" % i, "RewardFactionValue%d" % i, "RewardFactionOverride%d" % i]
                     for i in range(1, 6)), [])
        cols += ("TimeAllowed AllowableRaces AllowableRaces_2 LogTitle LogDescription QuestDescription AreaDescription "
                 "QuestCompletionLog").split()
        cols += sum((["RequiredNpcOrGo%d" % i, "RequiredNpcOrGoCount%d" % i] for i in range(1, 5)), [])
        cols += sum((["RequiredItemId%d" % i, "RequiredItemCount%d" % i] for i in range(1, 7)), [])
        cols += ["Unknown0"] + ["ObjectiveText%d" % i for i in range(1, 5)] + ["VerifiedBuild"]
        self.write("30_quest_template", insert("quest_template", cols, qt,
                                               "DELETE FROM `quest_template` WHERE `ID` IN %s;" % qs,
                                               "Retail's Exile's Reach quests; both factions share races, so each "
                                               "has a team condition (conditions file)"))
        self.write("31_quest_template_addon", insert(
            "quest_template_addon", "ID MaxLevel AllowableClasses SourceSpellID PrevQuestID NextQuestID ExclusiveGroup "
            "BreadcrumbForQuestId RewardMailTemplateID RewardMailDelay RequiredSkillID RequiredSkillPoints "
            "RequiredMinRepFaction RequiredMaxRepFaction RequiredMinRepValue RequiredMaxRepValue ProvidedItemCount "
            "SpecialFlags".split(), qa, "DELETE FROM `quest_template_addon` WHERE `ID` IN %s;" % qs))
        offer = [[n(r["ID"])] + [self.emote(r["Emote%d" % i]) for i in range(1, 5)]
                 + [n(r["EmoteDelay%d" % i]) for i in range(1, 5)] + [r["RewardText"] or "", 0]
                 for r in self.t["quest_offer_reward"] if n(r["ID"]) in self.quests]
        req = [[n(r["ID"]), self.emote(r["EmoteOnComplete"]), self.emote(r["EmoteOnIncomplete"]), r["CompletionText"] or "", 0]
               for r in self.t["quest_request_items"] if n(r["ID"]) in self.quests]
        det = [[n(r["ID"])] + [self.emote(r["Emote%d" % i]) for i in range(1, 5)]
               + [n(r["EmoteDelay%d" % i]) for i in range(1, 5)] + [0]
               for r in self.t["quest_details"] if n(r["ID"]) in self.quests]
        self.write("32_quest_offer_reward", insert(
            "quest_offer_reward", "ID Emote1 Emote2 Emote3 Emote4 EmoteDelay1 EmoteDelay2 EmoteDelay3 EmoteDelay4 "
            "RewardText VerifiedBuild".split(), offer, "DELETE FROM `quest_offer_reward` WHERE `ID` IN %s;" % qs))
        self.write("33_quest_request_items", insert(
            "quest_request_items", "ID EmoteOnComplete EmoteOnIncomplete CompletionText VerifiedBuild".split(), req,
            "DELETE FROM `quest_request_items` WHERE `ID` IN %s;" % qs))
        self.write("34_quest_details", insert(
            "quest_details", "ID Emote1 Emote2 Emote3 Emote4 EmoteDelay1 EmoteDelay2 EmoteDelay3 EmoteDelay4 "
            "VerifiedBuild".split(), det, "DELETE FROM `quest_details` WHERE `ID` IN %s;" % qs))
        # POIs: one blob per (quest, Idx1); objective indexes as 3.3.5a counts them (creatures 0-3, items 4-9)
        slot = {}
        for q, objs in self.objectives.items():
            k_npc = k_item = 0
            for o in objs:
                if n(o["Type"]) in (0, 2, 3):
                    slot[n(o["ID"])] = k_npc
                    k_npc += 1
                elif n(o["Type"]) == 1:
                    slot[n(o["ID"])] = 4 + k_item
                    k_item += 1
        poi, seen = [], set()
        for r in sorted(self.t["quest_poi"], key=lambda r: (n(r["QuestID"]), n(r["Idx1"]), n(r["BlobIndex"]))):
            q = n(r["QuestID"])
            if q in self.quests and n(r["MapID"]) == self.a.map and (q, n(r["Idx1"])) not in seen:
                idx = n(r["ObjectiveIndex"])
                if idx >= 0:
                    if n(r["QuestObjectiveID"]) not in slot:
                        continue
                    idx = slot[n(r["QuestObjectiveID"])]
                seen.add((q, n(r["Idx1"])))
                poi.append([q, n(r["Idx1"]), idx, self.a.map, self.a.world_map_area, 0, n(r["Priority"]), n(r["Flags"]), 0])
        pts = [[n(r["QuestID"]), n(r["Idx1"]), n(r["Idx2"]), n(r["X"]), n(r["Y"]), 0] for r in self.t["quest_poi_points"]
               if (n(r["QuestID"]), n(r["Idx1"])) in seen]
        self.write("35_quest_poi", insert("quest_poi", "QuestID id ObjectiveIndex MapID WorldMapAreaId Floor Priority "
                                          "Flags VerifiedBuild".split(), poi,
                                          "DELETE FROM `quest_poi` WHERE `QuestID` IN %s;" % qs))
        self.write("36_quest_poi_points", insert("quest_poi_points", "QuestID Idx1 Idx2 X Y VerifiedBuild".split(), pts,
                                                 "DELETE FROM `quest_poi_points` WHERE `QuestID` IN %s;" % qs))
        self.write("37_areatrigger_involvedrelation", insert(
            "areatrigger_involvedrelation", "id quest".split(), involved,
            "DELETE FROM `areatrigger_involvedrelation` WHERE `quest` IN %s;" % qs))
        self.write_dbc("areatrigger", triggers + self.dungeon_triggers,
                       "Retail's area triggers of the quests' exploration objectives and Darkmaul Citadel's portals")
        known = {"creature_queststarter": set(self.entries) | self.stock_creatures,
                 "creature_questender": set(self.entries) | self.stock_creatures,
                 "gameobject_queststarter": set(self.goentries), "gameobject_questender": set(self.goentries)}
        for k, t in enumerate(("creature_queststarter", "creature_questender", "gameobject_queststarter",
                               "gameobject_questender")):
            rel = {(n(r["id"]), n(r["quest"])) for r in self.t[t] if n(r["quest"]) in self.quests}
            for e, q in sorted(rel):
                if e not in known[t]:
                    self.dropped["%s of NPCs/objects not on the island" % t].append("%d %d" % (e, q))
            inferred = {"creature_queststarter": self.inferred[0], "creature_questender": self.inferred[1],
                        "gameobject_queststarter": self.wh_gstart}.get(t, {})
            rel = sorted(rel | {(e, q) for q, e in inferred.items()})
            if t.startswith("creature"):
                have = {q for e, q in rel if e in known[t]}
                self.dropped["quests with no %s (left for SmartAI / scripts)" % t.split("_")[1]].extend(
                    "%d %s" % (q, self.quests[q]["LogTitle"]) for q in sorted(set(self.quests) - have))
            self.write("%d_%s" % (45 + k, t), insert(t, ["id", "quest"], [x for x in rel if x[0] in known[t]],
                                                    "DELETE FROM `%s` WHERE `quest` IN %s;" % (t, qs)))
        # who may take them: retail's own conditions, each else-group with the quest's team added
        retail = collections.defaultdict(list)
        for r in self.t["conditions"]:
            if n(r["SourceTypeOrReferenceId"]) == 19 and n(r["SourceEntry"]) in self.quests:
                retail[n(r["SourceEntry"])].append(r)
        for q in sorted(self.quests):
            rows = self.convert_conditions(retail.get(q, []), 19, 0, q, 0, "quest %d" % q)
            if q in NEUTRAL_QUESTS:
                self.conditions += rows
                continue
            team = HORDE if q in HORDE_QUESTS else ALLIANCE
            groups = sorted({r[4] for r in rows}) or [0]
            self.conditions += rows + [[19, 0, q, 0, g, 6, 0, team, 0, 0, 0, 0, 0, "",
                                        "quest %d: %s only" % (q, "Horde" if team == HORDE else "Alliance")]
                                       for g in groups]

    def write_conditions(self):
        cols = ("SourceTypeOrReferenceId SourceGroup SourceEntry SourceId ElseGroup ConditionTypeOrReference "
                "ConditionTarget ConditionValue1 ConditionValue2 ConditionValue3 NegativeCondition ErrorType ErrorTextId "
                "ScriptName Comment").split()
        delete = ("DELETE FROM `conditions` WHERE (`SourceTypeOrReferenceId` = 19 AND `SourceEntry` IN %s) OR "
                  "(`SourceTypeOrReferenceId` = 30 AND `SourceId` BETWEEN %d AND %d) OR "
                  "(`SourceTypeOrReferenceId` = 22 AND `SourceEntry` IN %s AND `SourceId` = 0);"
                  % (in_list(self.quests), CREATURE_GUID, WOWHEAD_GUID + 99999, in_list(TALK_ITEMS)))
        self.write("60_conditions", insert("conditions", cols, self.conditions, delete,
                                           "Phased spawns' visibility (source type 30, per guid) and the quests' "
                                           "availability (19)"))

    def run(self):
        self.port_items()
        self.givers()                                   # before creatures(): their quest giver flags
        self.creatures()
        self.ships()
        self.dungeon()
        self.gameobjects()
        self.quest_rows()
        self.spawn_rows()
        self.talk_scripts()
        self.texts()
        self.custom_spells()
        self.write_conditions()
        self.files["wi_assets.txt"] = "".join(p + "\n" for p in sorted(self.assets))
        prefix = ("zz_[AUTO,%s]_world_" % self.a.tag, "[%s]_world_" % self.a.tag,
                  "zz_[AUTO,%s]_spawns_" % self.a.tag, "[%s]_spawns_" % self.a.tag)
        for sub in (os.path.join("sql", "db-world", "base"), "dbc"):
            folder = os.path.join(self.a.modpak, sub)
            for f in os.listdir(folder) if os.path.isdir(folder) else ():
                if f.startswith(prefix):
                    os.remove(os.path.join(folder, f))
        for rel, text in sorted(self.files.items()):
            path = os.path.join(self.a.modpak, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        phased = sum(1 for r in self.spawns + self.gspawns if n(r["PhaseId"]))
        print("%d creature spawns of %d new creatures, %d object spawns of %d objects (%d phased), %d quests, "
              "%d items, %d conditions, %d files" % (len(self.spawns), len(self.entries), len(self.gspawns),
                                                     len(self.goentries), phased, len(self.quests),
                                                     len(self.item_map), len(self.conditions), len(self.files)))
        for k, v in sorted(self.dropped.items()):
            print("%s: %d (%s)" % (k, len(v), ", ".join(str(x) for x in sorted(set(v), key=str)[:10])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tdb")
    p.add_argument("csv_dir")
    p.add_argument("modpak")
    p.add_argument("--map", type=int, default=2175)
    p.add_argument("--extra-maps", default="2261,2369,2236", help="the ships' decks and the dungeon")
    p.add_argument("--zone", type=int, default=10424)
    p.add_argument("--world-map-area", type=int, default=1409)
    p.add_argument("--tag", default="F-137")
    p.add_argument("--comment", default="Exiles Reach")    # in spawn Comments and their DELETE: no quotes
    p.add_argument("--cache")
    p.add_argument("--wowhead", help="folder of wowhead_givers.txt and wowhead_points.txt")
    p.add_argument("--tiles", help="the island's converted 3.3.5a tiles (ground heights of the Wowhead spawns)")
    p.add_argument("--hotfixes", help="TrinityCore's TDB_full_hotfixes_*.sql (broadcast texts; cached in CACHE.bt)")
    a = p.parse_args()
    wi.TAG = a.tag      # taken() leaves out the modpak's own files
    Port(a).run()


if __name__ == "__main__":
    main()
