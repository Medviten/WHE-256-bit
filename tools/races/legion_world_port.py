#!/usr/bin/env python3
"""Populate a Legion or BfA map from a retail-era emulator's world database: the Broken Isles (F-146, map 1220) and
Argus (F-159, map 1669) from LegionCore-Reforged, Kul Tiras (F-147, map 1643) and Zandalar (F-148, map 1642) from
BfaCore-Reforged, Draenor (F-145, map 1116) from LegionCore-Reforged too, the Dragon Isles (F-155, map 2444) and
Nazjatar (F-160, map 1718) and Zaralek Cavern (F-184, map 2454) from Dekk-Core, the Shadowlands (F-166, map 2222) and
Zereth Mortis (F-183, map 2374) from Shadowlands Dekk-Core, with their
settings in MAPS; Zephras Isle (F-157, map 2991) from TrinityCore-Forever (WORLD = forever_world.py's pickle).

  python -I -X utf8 legion_world_port.py WORLD CSV_DIR MODPAK [--cache PICKLE] [--map 1220|1669|1469|1643|1642|1116|2444|1718|2222|2991|2552|2694|2127|2738|2374|2454]
                                         [--tdb PICKLE]

WORLD is LegionCore-Reforged's sql/base/world (world_database_0*.sql, Legion 7.3.5's full world: TrinityCore's
retail TDB has 867 creatures here and no gathering nodes) or, for the BfA maps, BfaCore-Reforged's 4_world.sql (its
DB_v0.3.rar release; TDB has 3 creatures on Zandalar) or, for the Dragon Isles and Nazjatar, Dekk-Core's sql/base/world
(devovh/Dragonflight_Dekk-Core's sql.part0*.rar, 10.1, one file per table; 10.x scales levels, so its creatures sit at
the cap and its bosses three above) or, for the Shadowlands, devovh/Shadowlands_Dekk-Core's
sql/full_DB/DekkCore_DB_20220829 world dump (9.2, levels 50-60); --cache keeps the tables read in a pickle (one per source).
CSV_DIR holds
wago.tools' 12.1.5.70961 exports retail_world_port.py reads (displays, models, factions, items). Writes
MODPAK/sql/db-world/base/zz_[AUTO,TAG]_world_*.sql, MODPAK/sql/db-world/extra/[TAG]_retail_*.sql, MODPAK/dbc/[TAG]_world_*.sql
and MODPAK/wi_assets.txt (models and icons for tools/models/mop_assets.py). Rerun after changing it; it replaces only
its own files. Built on retail_world_port.py (Exile's Reach): its displays, factions and items. --tdb is the pickle of
TrinityCore's retail TDB tables (retail_world_port.py's cache): LegionCore's names of 7.3's creatures (Argus) are
machine translations, so names and titles come from TDB's creature_template and gameobject_template where it has them.

- spawns: those retail shows everyone (no PhaseId), outside the order halls (Acherus, the Dreamgrove), plus the phased
  spawns of the NPCs the ported quests need that have no unphased one (world_extras.py); trigger and
  helper creatures (flags_extra 0x80, bunnies, stalkers, credits, effects, targets) left out. C++ scripts (ScriptName)
  are not ported. SmartAI, gossip, quests, trainers, vendors' wares, flight masters, equipment and creature loot for maps
  whose MAPS entry has `extras` (all: world_extras.py and world_smart.py, from the source's own tables, load_extras;
  TDB's from TDB_WORLD_SQL); without, only money
- levels: Legion's zones scale 98-110, BfA's 110-120, Dragonflight's to 70, Shadowlands' 50-60; here each zone gets a Northrend band in the expansion's zone
  order (zone_levels), the cap (110 / 120 / 70 / 60) and below becoming the band, each level above it one level above the band
  (to 83). Critters and levels under 60 keep theirs. extra/[TAG]_retail_levels.sql puts the source's levels back
- gathering nodes (nodes): the herbs and ores as 3.3.5a chests with a Northrend node's lock, mirroring
  Northrend's skill ladder (Aethril = Goldclover 350 .. Felslate Seam = Titanium 450; Argus's at its top), dropping
  Legion's materials (retail's items, icon-only displays; a Fel-Encrusted Herb one of the Broken Isles' herbs) and a
  bonus at 4% (Blood of Sargeras; Primal Sargerite on Argus; Anchor Weed from BfA's herbs, Platinum Ore from its ores; Rousing Decay / Earth from Dragonflight's, Sorcerous Air / Earth from Draenor's, Nightshade / Elethium Ore from the Shadowlands'). extra/[TAG]_retail_skills.sql puts retail's
  locks back (29 herbalism / 38 mining, any skill, the same rows as stock's)
- other objects: props, chairs, mailboxes and spell focuses (anvils, forges) 3.3.5a knows; the rest left out
"""
import argparse, collections, glob, os, pickle, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import retail_world_port as rwp  # noqa: E402
from retail_world_port import n, table  # noqa: E402
from cata_gilneas_port import insert, in_list, go_rotation  # noqa: E402
from mop_wandering_isle_port import dbc_ids, taken, base_ids, config_range  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402
import world_extras  # noqa: E402

TABLES = ("creature", "gameobject", "creature_template", "creature_template_wdb", "gameobject_template",
          "creature_addon", "creature_template_addon", "creature_model_info", "waypoint_data",
          "gameobject_loot_template")
rwp.FALLBACK_DISPLAYS = {}
# per map: tag, name, client patch, id bases (creature/object guids, waypoint paths, displays, object displays, entries
# renumbered off retail ids a custom modpak uses), zones left out, zone -> Northrend level band, the band of spawns
# without a listed zone, gathering nodes (entry: (stock lock, its skill, material or materials (one of them), min,
# max)), the ores among them, the bonus material (4%)
LEGION_HERBS = (124101, 124102, 124103, 124104, 124105)   # Aethril, Dreamleaf, Foxflower, Fjarnskaggl, Starlight Rose
MAPS = {
    1220: dict(tag="F-146", name="Broken Isles", patch="patch-BrokenIsles.MPQ",
               guid=14600001, path=14600000, display=1460000, go_display=146000, remap=14600000,
               skip_zones={7679, 7846},          # Acherus: The Ebon Hold, the Dreamgrove (order halls)
               zone_levels={7334: (68, 72), 7578: (68, 72),                  # Azsuna, Eye of Azshara
                            7558: (71, 75), 7503: (74, 77), 7541: (76, 78),  # Val'sharah, Highmountain, Stormheim
                            7637: (78, 80), 7543: (80, 80), 7502: (80, 80)},  # Suramar, Broken Shore, Dalaran
               default_levels=(78, 80),          # the Great Sea's islands and ships, spawns without a zone
               nodes={241726: (1800, 350, 123918, 1, 2),     # Leystone Deposit = Cobalt Deposit
                      245324: (1782, 375, 123918, 2, 4),     # Rich Leystone Deposit = Rich Cobalt Deposit
                      253280: (1782, 375, 123918, 4, 6),     # Leystone Seam
                      241743: (1783, 400, 123919, 1, 2),     # Felslate Deposit = Saronite Deposit
                      245325: (1784, 425, 123919, 2, 4),     # Rich Felslate Deposit = Rich Saronite Deposit
                      255344: (1785, 450, 123919, 4, 6),     # Felslate Seam = Titanium Vein
                      244774: (1644, 350, 124101, 1, 3),     # Aethril = Goldclover
                      244775: (1646, 375, 124102, 1, 3),     # Dreamleaf = Tiger Lily
                      244776: (1646, 375, 124102, 1, 3),
                      241641: (1787, 385, 124103, 1, 3),     # Foxflower = Talandra's Rose
                      244777: (1788, 400, 124104, 1, 3),     # Fjarnskaggl = Adder's Tongue
                      244778: (1789, 425, 124105, 1, 3),     # Starlight Rose = Lichbloom
                      247608: (1790, 435, 124105, 2, 4)},    # Flourishing Starlight Rose = Icethorn
               ores={241726, 245324, 253280, 241743, 245325, 255344},
               bonus=(124124, "Blood of Sargeras")),
    1669: dict(tag="F-159", name="Argus", patch="patch-Argus.MPQ",
               guid=15900001, path=15900000, display=1590000, go_display=159000, remap=15900000,
               skip_zones=set(),
               # Krokuun, Eredath (Mac'Aree), Antoran Wastes: after the Broken Shore, Northrend's top as Icecrown
               zone_levels={8574: (80, 80), 8701: (80, 80), 8899: (80, 80)},
               default_levels=(80, 80),
               nodes={272768: (1785, 450, 151564, 1, 3),     # Empyrium Deposit = Titanium Vein
                      272778: (1785, 450, 151564, 2, 4),     # Rich Empyrium Deposit
                      272780: (1785, 450, 151564, 4, 6),     # Empyrium Seam
                      272782: (1792, 450, 151565, 1, 3),     # Astral Glory = Frost Lotus
                      273052: (1790, 435, LEGION_HERBS, 1, 3),   # Fel-Encrusted Herb = Icethorn: a Legion herb
                      273053: (1790, 435, LEGION_HERBS, 2, 5)},  # Fel-Encrusted Herb Cluster
               ores={272768, 272778, 272780},
               bonus=(151568, "Primal Sargerite")),
    # the Maelstrom (Legion's shaman order hall, Open Azeroth's map in F-010): the hall's own phase 7606 is everyone's
    1469: dict(tag="F-167", name="the Maelstrom", patch="patch-Maelstrom.MPQ",
               guid=16700001, path=16700000, display=1670000, go_display=167000, remap=16700000,
               skip_zones=set(), phases={7606},
               zone_levels={7745: (80, 80)}, default_levels=(80, 80),
               nodes={}, ores=set(), bonus=None),
}
for m in MAPS.values():
    m.update(source="LegionCore-Reforged", build="7.3.5", era="Legion", cap=110)
# BfA's herbs and ores, the same entries on both continents (a few have one per continent), mirroring Northrend's
# ladder like the Legion ones; Anchor Weed / Platinum Ore are retail's rare extras from any herb / ore
BFA_NODES = {e: (1644, 350, 152505, 1, 3) for e in (281870, 276234)}               # Riverbud = Goldclover
BFA_NODES.update({e: (1646, 375, 152511, 1, 3) for e in (281872, 276240)})         # Sea Stalks = Tiger Lily
BFA_NODES.update({e: (1787, 385, 152506, 1, 3) for e in (281867, 281868, 276236, 281079)})  # Star Moss = Talandra's
BFA_NODES.update({276237: (1788, 400, 152507, 1, 3),                               # Akunda's Bite = Adder's Tongue
                  276238: (1788, 400, 152508, 1, 3)})                              # Winter's Kiss = Adder's Tongue
BFA_NODES.update({e: (1789, 425, 152509, 1, 3) for e in (281869, 276239)})         # Siren's Sting = Lichbloom
BFA_NODES.update({e: (1790, 435, 152510, 1, 3) for e in (276242, 294125)})         # Anchor Weed = Icethorn
BFA_ORES = {276616: (1800, 350, 152512, 1, 2),       # Monelite Deposit = Cobalt Deposit
            276621: (1782, 375, 152512, 2, 4),       # Rich Monelite Deposit = Rich Cobalt Deposit
            276619: (1782, 375, 152512, 4, 6),       # Monelite Seam
            276617: (1783, 400, 152579, 1, 2),       # Storm Silver Deposit = Saronite Deposit
            276622: (1784, 425, 152579, 2, 4),       # Rich Storm Silver Deposit = Rich Saronite Deposit
            276620: (1784, 425, 152579, 4, 6),       # Storm Silver Seam
            276618: (1785, 450, 152513, 1, 2),       # Platinum Deposit = Titanium Vein
            276623: (1785, 450, 152513, 2, 4)}       # Rich Platinum Deposit
BFA = dict(source="BfaCore-Reforged", build="8.x", era="Battle for Azeroth", cap=120, skip_zones=set(),
           nodes={**BFA_NODES, **BFA_ORES}, ores=set(BFA_ORES),
           bonus={"herbs": (152510, "Anchor Weed"), "ores": (152513, "Platinum Ore")})
# each faction's zones in their story order (Tiragarde / Zuldazar first), the capital's harbour and the 8.2 zones at
# the top, like the Broken Isles
MAPS[1643] = dict(BFA, tag="F-147", name="Kul Tiras", patch="patch-KulTiras.MPQ",
                  guid=14700001, path=14700000, display=1470000, go_display=147000, remap=14700000,
                  zone_levels={8567: (68, 72), 8721: (72, 76), 9042: (75, 78),     # Tiragarde, Drustvar, Stormsong
                               8717: (80, 80), 8978: (80, 80), 10015: (80, 80),    # Boralus Harbor, Tol Dagor
                               10290: (80, 80)},                                   # Mechagon
                  default_levels=(78, 80))
MAPS[1642] = dict(BFA, tag="F-148", name="Zandalar", patch="patch-Zandalar.MPQ",
                  guid=14800001, path=14800000, display=1480000, go_display=148000, remap=14800000,
                  zone_levels={8499: (68, 72), 8500: (72, 76), 8501: (75, 78)},    # Zuldazar, Nazmir, Vol'dun
                  default_levels=(78, 80))
# Dragonflight's herbs and ores (Dekk-Core has ~100 on the Dragon Isles, TDB none): rank-1 materials; the Lush,
# Frigid, Windswept, Titan-Touched and Molten variants as their plain node one rung up
DF_HERBS = {**{e: (1644, 350, 191460, 1, 3) for e in (381209, 381214, 381960, 381213)},   # Hochenblume = Goldclover
            **{e: (1646, 375, 191467, 1, 3) for e in (375241, 375244, 381957)},           # Bubble Poppy = Tiger Lily
            **{e: (1788, 400, 191464, 1, 3) for e in (381207, 381202)},                   # Saxifrage = Adder's Tongue
            381205: (1790, 435, 191464, 2, 4),                                            # Titan-Touched Saxifrage
            **{e: (1789, 425, 191470, 1, 3) for e in (381154, 381199)}}                   # Writhebark = Lichbloom
DF_ORES = {381102: (1800, 350, 190395, 1, 2), 381103: (1800, 350, 190395, 1, 2),   # Serevite Deposit = Cobalt
           381104: (1782, 375, 190395, 2, 4), 381105: (1782, 375, 190395, 2, 4),   # Rich Serevite = Rich Cobalt
           381106: (1782, 375, 190395, 4, 6),                                      # Serevite Seam
           381515: (1783, 400, 190395, 2, 4), 381516: (1783, 400, 190395, 2, 4),   # Hardened / Molten Serevite = Saronite
           381518: (1783, 400, 190395, 2, 4),                                      # Primal Serevite
           379252: (1783, 400, 188658, 1, 2),                                      # Draconium Deposit = Saronite
           379263: (1784, 425, 188658, 2, 4), 379267: (1784, 425, 188658, 2, 4),   # Rich Draconium = Rich Saronite
           375234: (1784, 425, 188658, 2, 4),                                      # Hardened Draconium
           375238: (1785, 450, 188658, 4, 6)}                                      # Titan-Touched Draconium = Titanium
MAPS[2444] = dict(source="Dekk-Core", build="10.1", era="Dragonflight", cap=70, skip_zones=set(),
                  nodes={**DF_HERBS, **DF_ORES}, ores=set(DF_ORES),
                  bonus={"herbs": (190330, "Rousing Decay"), "ores": (190315, "Rousing Earth")},
                  tag="F-155", name="Dragon Isles", patch="patch-DragonIsles.MPQ",
                  guid=15500001, path=15500000, display=1550000, go_display=155000, remap=15500000,
                  zone_levels={13644: (68, 72), 13645: (71, 75), 13646: (74, 77),  # Waking Shores, Ohn'ahran, Azure Span
                               13647: (76, 78), 13862: (80, 80), 14433: (78, 80)},  # Thaldraszus, Valdrakken, Forbidden Reach
                  default_levels=(78, 80),
                  extras=dict(zone=13644, menu=1550000, trainer=15500))
# Warlords' herbs and ores (from LegionCore: Dekk-Core and BfaCore have fewer, no Fireweed or Nagrand Arrowbloom, and
# DynastyCore's dump has no objects on Draenor); Sorcerous Air / Earth are retail's extras from Draenor's herbs / ores
WOD_ORES = {228493: (1800, 350, 109119, 1, 2),       # True Iron Deposit = Cobalt Deposit
            228510: (1782, 375, 109119, 2, 4),       # Rich True Iron Deposit = Rich Cobalt Deposit
            228563: (1783, 400, 109118, 1, 2),       # Blackrock Deposit = Saronite Deposit
            228564: (1784, 425, 109118, 2, 4)}       # Rich Blackrock Deposit = Rich Saronite Deposit
WOD_HERBS = {228571: (1644, 350, 109124, 1, 3),      # Frostweed = Goldclover (Frostfire Ridge)
             233117: (1644, 350, 109124, 1, 3),
             228574: (1644, 350, 109127, 1, 3),      # Starflower = Goldclover (Shadowmoon Valley)
             228573: (1646, 375, 109126, 1, 3),      # Gorgrond Flytrap = Tiger Lily
             228576: (1787, 385, 109129, 1, 3),      # Talador Orchid = Talandra's Rose
             237400: (1787, 385, 109129, 1, 3),
             228575: (1789, 425, 109128, 1, 3),      # Nagrand Arrowbloom = Lichbloom
             228572: (1790, 435, 109125, 1, 3)}      # Fireweed = Icethorn
MAPS[1116] = dict(source="LegionCore-Reforged", build="7.3.5", era="Warlords of Draenor", cap=110, skip_zones=set(),
                  nodes={**WOD_HERBS, **WOD_ORES}, ores=set(WOD_ORES),
                  bonus={"herbs": (113264, "Sorcerous Air"), "ores": (113263, "Sorcerous Earth")},
                  tag="F-145", name="Draenor", patch="patch-Draenor.MPQ",
                  guid=14500001, path=14500000, display=1450000, go_display=145000, remap=14500000,
                  zone_levels={6720: (68, 72), 6719: (68, 72),                     # Frostfire Ridge, Shadowmoon Valley
                               6721: (71, 75), 6662: (74, 77), 6722: (76, 78),     # Gorgrond, Talador, Spires of Arak
                               6755: (78, 80), 6723: (80, 80), 6941: (80, 80),     # Nagrand, Tanaan Jungle, Ashran
                               7004: (68, 72), 7078: (68, 72)},                    # Frostwall, Lunarfall (garrisons)
                  default_levels=(78, 80))
# Shadowlands' herbs and ores in the zones' order (Bastion, Maldraxxus, Ardenweald, Revendreth, the Maw); Death Blossom
# and Laestrite grow everywhere. Nightshade / Elethium Ore are retail's rare extras from any herb / ore
SL_HERBS = {**{e: (1644, 350, 169701, 1, 3) for e in (336686, 351469, 351470, 351471)},   # Death Blossom = Goldclover
            336690: (1644, 350, 168586, 1, 3),                                            # Rising Glory = Goldclover
            336689: (1646, 375, 168589, 1, 3),                                            # Marrowroot = Tiger Lily
            336688: (1787, 385, 170554, 1, 3),                                            # Vigil's Torch = Talandra's Rose
            336433: (1788, 400, 168583, 1, 3),                                            # Widowbloom = Adder's Tongue
            **{e: (1789, 425, 171315, 1, 3) for e in (336691, 356537)}}                   # Nightshade = Lichbloom
SL_ORES = {349898: (1800, 350, 171828, 1, 2),                                # Laestrite Deposit = Cobalt Deposit
           349899: (1782, 375, 171828, 2, 4),                                # Rich Laestrite Deposit = Rich Cobalt
           349980: (1782, 375, 171829, 1, 2), 350086: (1783, 400, 171829, 2, 4),     # Solenium, Rich Solenium
           349981: (1783, 400, 171830, 1, 2), 350085: (1784, 425, 171830, 2, 4),     # Oxxein, Rich Oxxein
           **{e: (1783, 400, 171831, 1, 2) for e in (349982, 355508)},               # Phaedrum Deposit
           **{e: (1784, 425, 171831, 2, 4) for e in (350087, 355507, 356400)},       # Rich / Ligneous Phaedrum
           349983: (1784, 425, 171832, 1, 2), 350084: (1785, 450, 171832, 2, 4),     # Sinvyr, Rich Sinvyr
           349900: (1785, 450, 171833, 1, 2), 350082: (1785, 450, 171833, 2, 4)}     # Elethium, Rich Elethium = Titanium
MAPS[2222] = dict(source="Shadowlands Dekk-Core", build="9.2", era="Shadowlands", cap=60, skip_zones=set(),
                  nodes={**SL_HERBS, **SL_ORES}, ores=set(SL_ORES),
                  bonus={"herbs": (171315, "Nightshade"), "ores": (171833, "Elethium Ore")},
                  tag="F-166", name="Shadowlands", patch="patch-Shadowlands.MPQ",
                  guid=16600001, path=16600000, display=1660000, go_display=166000, remap=16600000,
                  zone_levels={10534: (68, 72), 11462: (71, 75), 11510: (74, 77),  # Bastion, Maldraxxus, Ardenweald
                               10413: (76, 78), 11400: (78, 80), 13570: (80, 80),  # Revendreth, the Maw, Korthia
                               10565: (80, 80), 13672: (80, 80)},                   # Oribos, Tazavesh
                  default_levels=(78, 80))
# Zephras Isle: Forever's levels (1-20, under 60, so kept), its herbs and ores 3.3.5a's own objects. Its own gathering
# objects open for anyone (skill 0: no profession), with Forever's lock where stock has it (43 open, 1634), its spell
# lock 4088 as 43, and Forever's items
MAPS[2991] = dict(source="TrinityCore-Forever", build="Forever 1.60", era="WoW Forever", cap=60, skip_zones=set(),
                  nodes={616907: (43, 0, 255663, 1, 3),       # Windstone (Forever's currency)
                         613286: (43, 0, 258772, 1, 3),       # Raw Windstone: Windstone Cluster
                         578937: (43, 0, 253591, 1, 1),       # Ripe Stormapple
                         613238: (43, 0, 257128, 1, 1),       # Zephyrseed Cone: Zephyrseed
                         619450: (43, 0, 265105, 1, 1),       # Lady's Tear Moss
                         617839: (43, 0, 263493, 1, 1),       # Hippogryph Down
                         578959: (1634, 0, 253595, 1, 1)},    # Flutterfly Dust
                  ores=set(), bonus=None, stock_objects=True,
                  tag="F-157", name="Zephras Isle", patch="patch-ZephrasIsle.MPQ",
                  guid=15700001, path=15700000, display=1570000, go_display=157000, remap=15700000,
                  zone_levels={}, default_levels=(1, 20))
# TrinityCore's retail TDB 1210 where nothing better exists (incomplete: Khaz Algar's Isle of Dorn and Dornogal, a few
# underground, Harandar's start hub; no gathering nodes)
TDB = dict(source="TrinityCore", build="TDB 1210", cap=80, skip_zones=set(), nodes={}, ores=set(), bonus=None)
MAPS[2552] = dict(TDB, era="The War Within", maps=(2552, 2601),   # the surface and the underground, one modpak
                  tag="F-156", name="Khaz Algar", patch="patch-KhazAlgar.MPQ",
                  guid=15600001, path=15600000, display=1560000, go_display=156000, remap=15600000,
                  zone_levels={14717: (68, 72), 14795: (71, 75), 14838: (74, 77),     # Isle of Dorn, Ringing Deeps, Hallowfall
                               14752: (76, 78), 14771: (80, 80), 14753: (80, 80)},    # Azj-Kahet, Dornogal, City of Threads
                  default_levels=(78, 80))
# Harandar (Midnight): F-162's island on map 0 (X + 15 tiles, Y - 25 tiles, harandar_ek.py); phase 26622 is the
# Haranir start hub (retail: Haranir before their first quest), everyone's here
MAPS[2694] = dict(TDB, era="Midnight", phases={26622}, move=(0, 15 * 1600.0 / 3, -25 * 1600.0 / 3),
                  tag="F-162", name="Harandar", patch="patch-Harandar.MPQ",
                  guid=16200001, path=16200000, display=1620000, go_display=162000, remap=16200000,
                  zone_levels={15355: (78, 80)}, default_levels=(78, 80))
# Siren Isle and K'aresh (The War Within's patch zones): Northrend's top, after Khaz Algar
# Siren Isle sits on Khaz Algar's surface (map 2552) north of the Isle of Dorn: its tiles six rows north (X + 3200;
# three rows put its land on Dorn's west coast), as the Isle of Thunder on Pandaria
# creature/gameobject guids stay under 0xFFFFFF (AC stops the world past it), so the islands after F-167 take free
# blocks below it: Siren Isle 16300001, K'aresh 16400001 (their other ids keep the tag's block)
MAPS[2127] = dict(TDB, era="The War Within", move=(2552, 6 * 1600.0 / 3, 0.0),
                  tag="F-168", name="Siren Isle", patch="patch-KhazAlgar.MPQ",
                  guid=16300001, path=16800000, display=1680000, go_display=168000, remap=16800000,
                  zone_levels={}, default_levels=(80, 80))
MAPS[2738] = dict(TDB, era="The War Within", tag="F-169", name="K'aresh", patch="patch-Karesh.MPQ",
                  guid=16400001, path=16900000, display=1690000, go_display=169000, remap=16900000,
                  zone_levels={}, default_levels=(80, 80))
# Nazjatar (8.2): after Kul Tiras / Zandalar, Northrend's top like Argus; Dekk-Core has twice BfaCore's spawns
MAPS[1718] = dict(BFA, source="Dekk-Core", build="10.1", cap=70,
                  nodes={325875: (1785, 450, 168185, 1, 3),       # Osmenite Deposit = Titanium Vein
                         325873: (1785, 450, 168185, 2, 4),       # Rich Osmenite Deposit
                         325874: (1785, 450, 168185, 4, 6),       # Osmenite Seam
                         326598: (1790, 435, 168487, 1, 3)},      # Zin'anthid = Icethorn
                  ores={325875, 325873, 325874},
                  tag="F-160", name="Nazjatar", patch="patch-Nazjatar.MPQ",
                  guid=16000001, path=16000000, display=1600000, go_display=160000, remap=16000000,
                  zone_levels={10052: (80, 80)}, default_levels=(80, 80),
                  # world_extras.py: quests, loot, gossip, vendors, trainers, flight paths, equipment; menus and texts
                  # from 1600000, trainers from 16000, WorldMapArea 1355 (the quests' POIs)
                  extras=dict(zone=10052, world_map_area=1355, menu=1600000, trainer=16000))
# Zereth Mortis (9.2, Shadowlands Dekk-Core: its 18,118 creatures, all unphased) and Zaralek Cavern (10.1, Dekk-Core;
# TDB has the same 347): after the Shadowlands / the Dragon Isles, Northrend's top. Their guids take free blocks under
# 0xFFFFFF (15100001, 15200001: 151-153 hold nothing); their other ids keep the tag's block
MAPS[2374] = dict(MAPS[2222], tag="F-183", name="Zereth Mortis", patch="patch-ZerethMortis.MPQ",
                  guid=15100001, path=18300000, display=1830000, go_display=183000, remap=18300000,
                  zone_levels={13536: (80, 80)}, default_levels=(80, 80))
MAPS[2454] = dict(MAPS[2444], tag="F-184", name="Zaralek Cavern", patch="patch-ZaralekCavern.MPQ",
                  guid=15200001, path=18400000, display=1840000, go_display=184000, remap=18400000,
                  zone_levels={14022: (80, 80)}, default_levels=(80, 80))
MAPS[2454].pop("extras")
# world_extras.py (quests, SmartAI, gossip, vendors, trainers, flight paths, loot, equipment) everywhere: the zone
# of quests nobody spawned gives a zone to; gossip menus and texts from the tag x 10000, trainers from the tag x 100
for _map, _zone in {1220: 7334, 1669: 8574, 1469: 7745, 1643: 8567, 1642: 8499, 1116: 6720, 2222: 10534, 2991: 16593,
                    2552: 14717, 2694: 15355, 2127: 10416, 2738: 0, 2374: 13536, 2454: 14022}.items():
    _tag = int(MAPS[_map]["tag"][2:])
    MAPS[_map].setdefault("extras", dict(zone=_zone or None, menu=_tag * 10000, trainer=_tag * 100))
# whole words: "Invisible Stalker" is a helper, a Hillstalker Worg or a Voidstalker Runt isn't
# (BfaCore leaves spell-effect creatures unflagged: "Effect", "Explosion", "Boulder Target")
HELPER = re.compile(r"\b(bunny|stalker|trigger|credit|controller|dummy|invisible|dnd|effects?|explosion|target|missile)\b"
                    r"|\[dnt\]", re.I)
TRIGGER = 0x80
NPCFLAGS = 0x1 | 0x80 | 0x1000 | 0x4000 | 0x8000 | 0x10000 | 0x20000 | 0x200000 | 0x400000   # gossip, vendor, repair,
#                                     spirit healer / guide, innkeeper, banker, auctioneer, stable master
GO_KEEP = {5, 7, 8, 19}             # props, chairs, spell focuses, mailboxes
RETAIL_SOURCED = ("F-133", "F-134", "F-137", "F-158")   # their creatures / objects are retail's under retail's ids
# the Legion maps' creatures / objects are retail's too, but each map's modpak defines its own (either can be enabled
# alone): neither reused nor renumbered
SIBLINGS = tuple(m["tag"] for m in MAPS.values())


def taken_by(table, column, retail):
    """taken() split in two: ids retail-sourced modpaks insert (the same creature: reused), and the rest's."""
    same, other = set(), set()
    for d in sorted(glob.glob(os.path.join(wi.MODPAKS, "F-*"))):
        name = os.path.basename(d)
        if not name.startswith(wi.TAG) and not name.startswith(SIBLINGS):
            (same if name.startswith(retail) else other).update(taken_in(d, table, column))
    return same, other


def taken_in(modpak, table, column):
    out = set()
    for path in glob.glob(os.path.join(modpak, "**", "*.sql"), recursive=True):
        text = open(path, encoding="utf8", errors="replace").read()
        if "`%s`" % table not in text:
            continue
        for m in re.finditer(r"INSERT INTO `%s`\s*\(([^)]*)\)\s*VALUES(.*?);\s*$" % table, text, re.S | re.M):
            cols = [c.strip(" `") for c in m.group(1).split(",")]
            if cols and cols[0] == column:
                out |= {int(v) for v in re.findall(r"\(\s*(\d+)\s*,", m.group(2))}
    return out


def heidi_tables(path, cache, tables):
    """{table: [dict]} from a HeidiSQL dump (BfaCore-Reforged's 4_world.sql: a column list, one row per line)."""
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    val = re.compile(r"\s*(?:'((?:[^'\\]|\\.)*)'|(NULL)|([^,]+))\s*(?:,|$)")
    unescape = lambda s: re.sub(r"\\(.)", lambda e: {"n": "\n", "r": "\r", "t": "\t", "0": "\0"}.get(e.group(1), e.group(1)), s)
    out, cur, cols = collections.defaultdict(list), None, None
    files = [os.path.join(path, t + ".sql") for t in tables] if os.path.isdir(path) else [path]   # Dekk-Core: one per table
    lines = (line for f in files if os.path.exists(f) for line in open(f, encoding="utf8", errors="replace"))
    for line in lines:
        m = re.match(r"INSERT INTO `(\w+)` \((.*)\) VALUES", line)
        if m:
            cur, cols = (m.group(1), re.findall(r"`(\w+)`", m.group(2))) if m.group(1) in tables else (None, None)
        elif cur and line.startswith("\t("):
            body = line.rstrip().rstrip(",;")[2:-1]
            vals = [unescape(v.group(1)) if v.group(1) is not None else None if v.group(2) else v.group(3).strip()
                    for v in val.finditer(body)]
            assert len(vals) == len(cols), (cur, line[:200])
            out[cur].append(dict(zip(cols, vals)))
        elif not line.strip():
            cur = None
    out = {t: out.get(t, []) for t in tables}
    if cache:
        pickle.dump(out, open(cache, "wb"))
    return out


def bfa_shape(t):
    """BfaCore's (TrinityCore 8.x) tables in the shape of LegionCore's the port reads: its creature_template's
    names, rank and models as creature_template_wdb, its numeric PhaseId as LegionCore's empty one."""
    models = collections.defaultdict(dict)
    for r in t["creature_template_model"]:
        models[r["CreatureID"]][n(r["Idx"])] = r["CreatureDisplayID"]
    t["creature_template_wdb"] = [dict(Entry=r["entry"], Name1=r["name"], Title=r["subname"], CursorName=r["IconName"],
                                       Type=r["type"], Classification=r["rank"], HpMulti=r["HealthModifier"],
                                       PowerMulti=r["ManaModifier"], Leader=r["RacialLeader"],
                                       **{"Displayid%d" % (i + 1): models[r["entry"]].get(i, "0") for i in range(4)})
                                  for r in t["creature_template"]]
    for r in t["creature_template"]:
        r.update(dmg_multiplier=r["DamageModifier"], baseattacktime=r["BaseAttackTime"],
                 rangeattacktime=r["RangeAttackTime"], Armor_mod=r["ArmorModifier"])
    for r in t["creature"] + t["gameobject"]:
        phased = n(r["PhaseId"]) or n(r["PhaseGroup"])
        r["PhaseId"] = str(phased) if phased else ""
    return t


def dekk_shape(t, cap):
    """Dekk-Core's (TrinityCore 10.x) tables in BfaCore's shape: the per-difficulty modifiers and money from
    creature_template_difficulty (DifficultyID 0), addons' bytes from their split fields, and levels, which 10.x scales
    (ContentTuning): the map's cap, bosses three above it, critters 1."""
    diff = {r["Entry"]: r for r in t["creature_template_difficulty"] if r["DifficultyID"] == "0"}
    for r in t["creature_template"]:
        d = diff.get(r["entry"], {})
        lvl = 1 if r["type"] == "8" else cap + 3 if r["rank"] == "3" else cap
        r.update(minlevel=str(lvl), maxlevel=str(lvl), mingold=d.get("GoldMin", "0"), maxgold=d.get("GoldMax", "0"),
                 HealthModifier=d.get("HealthModifier", "1"), ManaModifier=d.get("ManaModifier", "1"),
                 ArmorModifier=d.get("ArmorModifier", "1"), DamageModifier=d.get("DamageModifier", "1"), HoverHeight="1")
    for r in t["creature_addon"] + t["creature_template_addon"]:
        if "StandState" not in r:                       # rows written with the older bytes1 / bytes2 (Forever's)
            continue
        g = lambda c: n(r.get(c))                      # TDB 1210 has no VisFlags
        r["bytes1"] = str(g("StandState") | g("VisFlags") << 16 | g("AnimTier") << 24)
        r["bytes2"] = str(g("SheathState") | g("PvPFlags") << 8)
    for r in t["creature"]:
        r["spawndist"] = r["wander_distance"]
    return bfa_shape(t)


def forever_shape(t):
    """forever_world.py's tables (TDB 1210 with TrinityCore-Forever's changes) in Dekk-Core's shape, levels from
    Forever's creature_classic_level (retail's scale)."""
    t = tdb_shape(t, 1)
    lv = {r["entry"]: r for r in t["creature_classic_level"]}
    for r in t["creature_template"]:
        if r["entry"] in lv:
            r["minlevel"], r["maxlevel"] = lv[r["entry"]]["level_min"], lv[r["entry"]]["level_max"]
    return t


def tdb_shape(t, cap):
    """TrinityCore's retail TDB tables (retail_world_port.py's pickle, or forever_world.py's) in Dekk-Core's shape:
    no levels of their own (content tuning), so the cap, bosses three above."""
    t["waypoint_data"] = []                             # TDB keeps paths in waypoint_path_node: not ported
    for rows in t.values():                             # a sniff's INSERT may name only some columns
        cols = set().union(*(r.keys() for r in rows[:1000]))
        for r in rows:
            for c in cols:
                r.setdefault(c, None)
    for r in t["creature_template"]:
        r["rank"] = r.get("Classification") or "0"
    for r in t["creature_addon"] + t["creature_template_addon"]:
        r["path_id"] = "0"                             # its paths aren't ported (above)
        for c in ("mount", "emote", "auras"):
            r.setdefault(c, None)
    return dekk_shape(t, cap)


TDB_WORLD_SQL = "D:/wow-scratch/tdb/TDB_full_world_1210.26091_2026_09_09.sql"
LEGACY_EXTRAS = ("npc_trainer", "gossip_menu_option_action", "gossip_menu_option_box")


def load_extras(a, m, t):
    """world_extras.EXTRA_TABLES of the map's source in Dekk-Core's (TrinityCore 10.x) shape."""
    tables = world_extras.EXTRA_TABLES + LEGACY_EXTRAS
    cache = a.cache and a.cache + ".extras2"            # .extras2: with SmartAI and creature texts
    src = m["source"]
    if src == "TrinityCore-Forever":                    # forever_world.py's pickle holds them already
        x = {k: t.get(k, []) for k in tables}
    elif src == "TrinityCore":                          # the pickle has the spawns only: the full dump's
        x = rwp.tdb_tables(TDB_WORLD_SQL, "D:/wow-scratch/tdb/tdb_extras.pickle", tables)
    elif src in ("Dekk-Core", "BfaCore-Reforged"):
        x = heidi_tables(a.lc_world, cache, tables)
    elif src == "Shadowlands Dekk-Core":
        x = rwp.tdb_tables(a.lc_world, cache, tables)
    else:                                               # LegionCore: five mysqldump parts
        x = rwp.tdb_tables(None, cache, tables) if cache and os.path.exists(cache) else None
        if x is None:
            joined = os.path.join(os.path.dirname(a.cache or "."), "lc_world_extras.sql")
            with open(joined, "wb") as out:
                for f in sorted(glob.glob(os.path.join(a.lc_world, "world_database_0*.sql"))):
                    out.write(open(f, "rb").read())
            x = rwp.tdb_tables(joined, cache, tables)
            os.remove(joined)
    return extras_shape({k: x.get(k, []) for k in tables}, t)


def extras_shape(x, t):
    """Older TrinityCores' extras (LegionCore 7.x, BfaCore 8.x, Shadowlands Dekk-Core 9.x) and TDB's in Dekk-Core's
    columns: loot ids and gossip menus from creature_template, npc_trainer as trainers, 8.x's split gossip options,
    TDB's loot references by ItemType."""
    ren = lambda rows, **kw: [r.update({new: r[old] for new, old in kw.items() if old in r}) for r in rows]
    if not t.get("creature_template_difficulty"):
        t["creature_template_difficulty"] = [dict(Entry=r["entry"], DifficultyID="0", LootID=r.get("lootid") or "0")
                                             for r in t["creature_template"]]
    if not x["creature_template_gossip"]:
        x["creature_template_gossip"] = [dict(CreatureID=r["entry"], MenuID=r["gossip_menu_id"])
                                         for r in t["creature_template"] if n(r.get("gossip_menu_id"))]
    for r in t["creature_template"]:                    # LegionCore keeps kill credits in creature_template_wdb
        r.setdefault("KillCredit1", None)
        r.setdefault("KillCredit2", None)
    wdb = {r["Entry"]: r for r in t.get("creature_template_wdb", [])}
    for r in t["creature_template"]:
        w = wdb.get(r["entry"], {})
        for k in ("KillCredit1", "KillCredit2"):
            if not n(r[k]) and n(w.get(k)):
                r[k] = w[k]
    ren(x["gossip_menu"], MenuID="MenuId", TextID="TextId")
    ren(x["creature_text"], BroadcastTextId="BroadcastTextID")
    ren(x["gossip_menu_option"], MenuID="MenuId", OptionID="OptionIndex", OptionBroadcastTextID="OptionBroadcastTextId")
    act = {(r["MenuId"], r["OptionIndex"]): r for r in x["gossip_menu_option_action"]}
    box = {(r["MenuId"], r["OptionIndex"]): r for r in x["gossip_menu_option_box"]}
    for r in x["gossip_menu_option"]:
        if "ActionMenuID" not in r:
            k = (r["MenuID"], r["OptionID"])
            r.update(ActionMenuID=act.get(k, {}).get("ActionMenuId", "0"), ActionPoiID=act.get(k, {}).get("ActionPoiId", "0"),
                     BoxCoded=box.get(k, {}).get("BoxCoded", "0"), BoxMoney=box.get(k, {}).get("BoxMoney", "0"),
                     BoxText=box.get(k, {}).get("BoxText"), BoxBroadcastTextID=box.get(k, {}).get("BoxBroadcastTextId", "0"))
    ren(x["creature_trainer"], CreatureID="CreatureId", TrainerID="TrainerId")
    if not x["trainer_spell"] and x["npc_trainer"]:     # 7.x: one list per creature, negative spells = another's list
        own = collections.defaultdict(list)
        for r in x["npc_trainer"]:
            own[n(r["entry"])].append(r)
        def skills(e, depth=0):
            out = []
            for r in own.get(e, []):
                s = n(r["spell"])
                out += skills(-s, depth + 1) if s < 0 and depth < 3 else [] if s < 0 else [r["reqskill"]]
            return out
        for e in sorted(own):
            if e > 0:
                x["trainer_spell"] += [dict(TrainerId=str(e), ReqSkillLine=s) for s in skills(e)]
                x["creature_trainer"].append(dict(CreatureID=str(e), TrainerID=str(e)))
    for r in x["quest_objectives"]:
        r.setdefault("Order", "0")
    for r in x["conditions"]:
        r.setdefault("ErrorType", "0")
    for k in ("creature_loot_template", "gameobject_loot_template"):
        for r in x[k]:                                  # TDB 1210 marks references and currencies by ItemType
            r.setdefault("Reference", r["Item"] if n(r.get("ItemType")) else "0")
    for r in x["npc_vendor"]:
        r.setdefault("type", "1")
        r.setdefault("ExtendedCost", "0")
    return x


def materials(item):
    return item if isinstance(item, tuple) else (item,)


def possessive(name):
    if not name.endswith("s"):
        return "%s's" % name
    return ("the %s'" if name.endswith("Isles") else "%s'") % name   # the Broken Isles', Kul Tiras'


class LegionPort(world_extras.Extras, rwp.Port):
    def __init__(self, a):
        self.a, self.files, self.dropped = a, {}, collections.defaultdict(list)
        self.m = m = MAPS[a.map]
        a.tag, a.comment = m["tag"], m["name"]
        if m["source"] == "TrinityCore-Forever":        # forever_world.py's pickle
            t = forever_shape(pickle.load(open(a.lc_world, "rb")))
        elif m["source"] == "TrinityCore":              # retail_world_port.py's TDB pickle
            t = tdb_shape(pickle.load(open(a.lc_world, "rb")), m["cap"])
        elif m["source"] == "Shadowlands Dekk-Core":     # a mysqldump (TDB's format) with BfaCore's columns
            t = rwp.tdb_tables(a.lc_world, a.cache, TABLES + ("creature_template_model",))
            for r in t["creature"]:
                r["spawndist"] = r["wander_distance"]
            t = bfa_shape(t)
        elif m["source"] == "Dekk-Core":
            t = dekk_shape(heidi_tables(a.lc_world, a.cache, TABLES + ("creature_template_model",
                                                                      "creature_template_difficulty")), m["cap"])
        elif m["source"] == "BfaCore-Reforged":
            t = bfa_shape(heidi_tables(a.lc_world, a.cache, TABLES + ("creature_template_model",)))
        elif not (a.cache and os.path.exists(a.cache)):
            joined = os.path.join(os.path.dirname(a.cache or "."), "lc_world_all.sql")
            with open(joined, "wb") as out:
                for f in sorted(glob.glob(os.path.join(a.lc_world, "world_database_0*.sql"))):
                    out.write(open(f, "rb").read())
            t = rwp.tdb_tables(joined, a.cache, TABLES)
            os.remove(joined)
        else:
            t = rwp.tdb_tables(None, a.cache, TABLES)
        self.t = t
        self.ct = {n(r["entry"]): r for r in t["creature_template"]}
        self.wdb = {n(r["Entry"]): r for r in t["creature_template_wdb"]}
        self.got = {n(r["entry"]): r for r in t["gameobject_template"]}
        if a.tdb:                                       # retail's names (LegionCore's 7.3 ones are machine translated)
            tdb = rwp.tdb_tables(None, a.tdb, ("creature_template", "gameobject_template"))
            self.tdb_creature_text = tdb.get("creature_text", [])
            for r in tdb["creature_template"]:
                w = self.wdb.get(n(r["entry"]))
                if w and r["name"]:
                    w["Name1"], w["Title"] = r["name"], r["subname"] or ""
            for r in tdb["gameobject_template"]:
                g = self.got.get(n(r["entry"]))
                if g and r["name"]:
                    g["name"] = r["name"]
        self.stock_creatures = base_ids("creature_template")
        self.stock_gos = base_ids("gameobject_template")
        self.stock_items = base_ids("item_template")
        self.stock_cdisp, self.stock_gdisp = dbc_ids("CreatureDisplayInfo"), dbc_ids("GameObjectDisplayInfo")
        self.stock_sounds, self.stock_ft = dbc_ids("CreatureSoundData"), dbc_ids("FactionTemplate")
        self.stock_spells, self.stock_emotes = dbc_ids("Spell"), dbc_ids("Emotes")
        self.stock_focus = dbc_ids("SpellFocusObject")
        self.cdi, self.cmd = table(a.csv_dir, "CreatureDisplayInfo"), table(a.csv_dir, "CreatureModelData")
        self.cdx = table(a.csv_dir, "CreatureDisplayInfoExtra")
        self.gdi, self.rft = table(a.csv_dir, "GameObjectDisplayInfo"), table(a.csv_dir, "FactionTemplate")
        self.assets, self.quests, self.conditions = set(), set(), []
        self.spawns, self.gspawns = [], []
        # quest phases, not the map's own; LegionCore lists several phases space-separated
        phased = lambda r: any(int(p) not in m.get("phases", ()) for p in str(r["PhaseId"] or "").split())
        maps = m.get("maps", (a.map,))                 # Khaz Algar: surface and underground in one modpak
        self.phased_spawns = []                         # world_extras.select() brings in the quests' NPCs among them
        for r in t["creature"]:
            if n(r["map"]) not in maps or n(r["zoneId"]) in m["skip_zones"]:
                continue
            if phased(r):
                e = n(r["id"])
                c, w = self.ct.get(e), self.wdb.get(e)
                if c and w and not n(c["flags_extra"]) & TRIGGER and not HELPER.search(w["Name1"] or "") and any(n(w["Displayid%d" % i]) for i in range(1, 5)):
                    self.phased_spawns.append(r)
                continue
            e = n(r["id"])
            c, w = self.ct.get(e), self.wdb.get(e)
            if not c or not w:
                self.dropped["spawns of creatures %s doesn't define" % m["source"]].append(e)
            elif n(c["flags_extra"]) & TRIGGER or HELPER.search(w["Name1"] or ""):
                self.dropped["trigger and helper creatures"].append(e)
            elif not any(n(w["Displayid%d" % i]) for i in range(1, 5)):
                self.dropped["creatures without a display"].append(e)
            else:
                self.spawns.append(r)
        self.keep_gos, self.taxi_ok, self.renamed = set(), False, {"creature_template": {}, "gameobject_template": {}}
        if m.get("extras"):                             # world_extras.py: quests and the rest (their objects come in)
            self.stock_locks, self.stock_qinfo = dbc_ids("Lock"), dbc_ids("QuestInfo")
            x = load_extras(a, m, t)
            # without --tdb the source is TDB (or Forever's) itself: its own POIs and texts
            tq = rwp.tdb_tables(None, a.tdb, world_extras.TDB_TABLES) if a.tdb else \
                {k: t[k] for k in world_extras.TDB_TABLES if k in t}
            self.prepare_taxi()
            self.select(x, tq)
            self.prepare_equipment()
        for r in t["gameobject"]:
            if n(r["map"]) not in maps or n(r["zoneId"]) in m["skip_zones"]:
                continue
            e, g = n(r["id"]), self.got.get(n(r["id"]))
            if e in m["nodes"] or e in self.keep_gos:   # nodes and quest objects whatever their phase
                self.gspawns.append(r)
            elif phased(r):
                continue
            elif m.get("stock_objects") and e in self.stock_gos:     # 3.3.5a's own (Forever's herbs and ores)
                self.gspawns.append(r)
            elif not g or n(g["type"]) not in GO_KEEP:
                self.dropped["objects of other types (quest objects, chests, doors, portals)"].append(
                    "%s type %s" % (e, g and g["type"]))
            elif n(g["type"]) == 8 and n(g["Data0"]) not in self.stock_focus:
                self.dropped["spell focuses 3.3.5a lacks"].append(e)
            else:
                self.gspawns.append(r)
        if m.get("move"):                               # Harandar: onto the Eastern Kingdoms with its tiles
            to, dx, dy = m["move"]
            for r in self.spawns + self.gspawns:
                r["map"], r["position_x"], r["position_y"] = to, n(r["position_x"]) + dx, n(r["position_y"]) + dy
        self.spawns.sort(key=lambda r: n(r["guid"]))
        self.gspawns.sort(key=lambda r: n(r["guid"]))
        self.cguid = {r["guid"]: m["guid"] + i for i, r in enumerate(self.spawns)}
        self.gguid = {r["guid"]: m["guid"] + i for i, r in enumerate(self.gspawns)}
        # retail ids another retail port already defines: the same creature, reused; ids a custom modpak (F-161)
        # gave something else: new entries from the map's remap base
        self.orig, self.reused = {}, collections.defaultdict(list)
        for kind, spawns, tmpl, extra in (("creature_template", self.spawns, self.ct, (self.wdb,)),
                                          ("gameobject_template", self.gspawns, self.got, ())):
            same, other = taken_by(kind, "entry", RETAIL_SOURCED)
            if kind == "creature_template":
                other |= config_range("NextCreatureID")
            remap = {}
            for r in spawns:
                e = n(r["id"])
                if e in other and e not in same:
                    # objects 50000 above: self.orig maps both kinds' new ids back
                    remap.setdefault(e, m["remap"] + (50000 if kind == "gameobject_template" else 0) + len(remap))
                    new = remap[e]
                    self.renamed[kind][e] = new
                    r["id"] = str(new)
                    self.orig[new] = e
                    tmpl[new] = tmpl[e]
                    for t2 in extra:
                        t2[new] = t2[e]
                elif e in same:
                    self.reused[kind].append(e)
            if kind == "creature_template":
                tables, extra = extra, getattr(self, "extra_creatures", set())   # quests' kill-credit creatures
                for e in sorted(extra & other - same):                    # renumbered like the spawned ones
                    remap.setdefault(e, m["remap"] + len(remap))
                    self.renamed[kind][e] = remap[e]
                    self.orig[remap[e]] = e
                    tmpl[remap[e]] = tmpl[e]
                    for t2 in tables:
                        t2[remap[e]] = t2[e]
                extra = {self.renamed[kind].get(e, e) for e in extra}
                self.entries = sorted(({n(r["id"]) for r in self.spawns} | extra) - self.stock_creatures - same)
            else:
                self.goentries = sorted({n(r["id"]) for r in self.gspawns} - self.stock_gos - same)
            for e in remap:
                self.dropped["%s ids a custom modpak uses (renumbered from %d)" % (kind, m["remap"])].append(e)
        for k, v in self.reused.items():
            self.dropped["%s rows another retail port defines (reused)" % k] += v
        self.wanted_items = {i for x in m["nodes"].values() for i in materials(x[2])} | {b[0] for b in self.bonuses()}
        if m.get("extras"):
            self.wanted_items |= self.extra_items()

    def bonuses(self):
        b = self.m["bonus"]
        return list(b.values()) if isinstance(b, dict) else [b] if b else []

    def bonus(self, e):
        b = self.m["bonus"]
        return b["ores" if e in self.m["ores"] else "herbs"] if isinstance(b, dict) else b

    def write(self, name, sql, folder="base"):
        if sql:
            self.files[os.path.join("sql", "db-world", folder, "zz_[AUTO,%s]_world_%s.sql" % (self.a.tag, name)
                                    if folder == "base" else "[%s]_retail_%s.sql" % (self.a.tag, name))] = \
                "-- Generated by tools/races/legion_world_port.py: change the script, not this file.\n\n" + sql

    def write_dbc(self, name, data, comment):
        whose = possessive(self.m["name"])
        comment = comment.replace("the island's spawns", "%s spawns" % whose).replace(
            "WHE-common's patch-ER.MPQ", "WHE-common's %s" % self.m["patch"]).replace(
            "the island's objects", "%s objects" % whose).replace("the quest items", "the gathering materials")
        super().write_dbc(name, data, comment)
        key = os.path.join("dbc", "[%s]_world_%s.sql" % (self.a.tag, name))
        if key in self.files:
            self.files[key] = self.files[key].replace("retail_world_port.py", "legion_world_port.py")

    # ---- creatures ------------------------------------------------------------------------------------------------
    def levels(self, e, zones):
        r, w = self.ct[e], self.wdb[e]
        lo, hi = n(r["minlevel"], 1), n(r["maxlevel"], 1)
        if n(w["Type"]) == 8 or hi < 60:                # critters, low-level flavour NPCs
            return lo, hi
        default = self.m["default_levels"]
        bands = [self.m["zone_levels"].get(z, default) for z in zones] or [default]
        blo, bhi = min(b[0] for b in bands), max(b[1] for b in bands)
        cap = self.m["cap"]
        if hi <= cap:
            return blo, bhi
        top = min(83, bhi + hi - cap)
        return top, top

    def creatures(self):
        zones = collections.defaultdict(set)
        for r in self.spawns:
            zones[n(r["id"])].add(n(r["zoneId"]))
        models = []
        for e in self.entries:
            w = self.wdb[e]
            models += [(e, i - 1, n(w["Displayid%d" % i])) for i in range(1, 5) if n(w["Displayid%d" % i])]
        self.display_names = collections.defaultdict(set)   # dressed NPCs borrow a stock NPC of the same calling
        for e in self.entries:
            w = self.wdb[e]
            for i in range(1, 5):
                if n(w["Displayid%d" % i]):
                    self.display_names[n(w["Displayid%d" % i])] |= rwp.name_words(w["Name1"], w["Title"])
        disp = self.displays({d for _, _, d in models})
        # retail's anim tier 3 (flying, hovering): AC keeps such creatures up only with gravity off (Flight 1)
        fly = lambda a: a is not None and n(a["bytes1"]) >> 24 == 3
        spawn_addon = {r["guid"]: r for r in self.t["creature_addon"]}
        fliers = {e for e, a in ((n(r["entry"]), r) for r in self.t["creature_template_addon"]) if fly(a)}
        fliers |= {n(r["id"]) for r in self.spawns if fly(spawn_addon.get(r["guid"]))}
        tmpl, movement, retail = [], [], collections.defaultdict(list)
        for e in self.entries:
            r, w = self.ct[e], self.wdb[e]
            lo, hi = self.levels(e, zones[e])
            if (n(r["minlevel"]), n(r["maxlevel"])) != (lo, hi):
                retail[(n(r["minlevel"]), n(r["maxlevel"]))].append(e)
            if r["ScriptName"] or (r["AIName"] and not self.m.get("extras")):
                self.dropped["scripts not ported"].append("%d %s" % (e, r["ScriptName"] or r["AIName"]))
            tmpl.append([e, 0, 0, 0, 0, 0, w["Name1"], w["Title"] or None, w["CursorName"] or None, 0, lo, hi, 2,
                         self.faction(n(r["faction"])), n(r["npcflag"]) & NPCFLAGS, n(r["speed_walk"], 1) or 1,
                         n(r["speed_run"], 1.14286) or 1.14286, 1, 1, 18,
                         rwp.CLASSIFICATION.get(n(w["Classification"]), n(w["Classification"])), n(r["dmgschool"]),
                         n(r["dmg_multiplier"], 1) or 1, n(r["baseattacktime"], 2000) or 2000,
                         n(r["rangeattacktime"], 2000) or 2000, 1, 1, n(r["unit_class"], 1) or 1, n(r["unit_flags"]),
                         n(r["unit_flags2"]) & 0x3FFFF, 0, 0, n(w["Type"]), 0, 0, 0, 0, 0, 0,
                         n(r["mingold"]), n(r["maxgold"]), "", n(r["MovementType"]), n(r["HoverHeight"], 1) or 1,
                         n(w["HpMulti"], 1) or 1, n(w["PowerMulti"], 1) or 1, n(r["Armor_mod"], 1) or 1, 1,
                         n(w["Leader"]), 0, n(r["RegenHealth"], 1), 0, 0, "", 0])
            if self.m.get("extras"):
                self.template_extra(e, tmpl[-1])
            movement.append([e, 1, 1, 1 if e in fliers else 0])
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
            [[e, i, disp[d], 1, 1, 0] for e, i, d in models],
            "DELETE FROM `creature_template_model` WHERE `CreatureID` IN %s;" % ents))
        self.write("12_creature_template_movement", insert(
            "creature_template_movement", "CreatureId Ground Swim Flight".split(), movement,
            "DELETE FROM `creature_template_movement` WHERE `CreatureId` IN %s;" % ents))
        info = {n(r["DisplayID"]): r for r in self.t["creature_model_info"]}
        rows, seen = [], set()
        for old, here in sorted(disp.items()):
            if here in self.stock_cdisp or here in seen:
                continue
            seen.add(here)
            i = info.get(old, {})
            rows.append([here, n(i.get("BoundingRadius"), 0.5), n(i.get("CombatReach"), 1.5), self.gender.get(here, 2), 0, 0])
        self.write("13_creature_model_info", insert(
            "creature_model_info", "DisplayID BoundingRadius CombatReach Gender DisplayID_Other_Gender VerifiedBuild".split(),
            rows, "DELETE FROM `creature_model_info` WHERE `DisplayID` IN %s;" % in_list(r[0] for r in rows) if rows else None))
        addons = {n(r["entry"]): r for r in self.t["creature_template_addon"]}
        self.write("15_creature_template_addon", insert(
            "creature_template_addon", "entry path_id mount bytes1 bytes2 emote visibilityDistanceType auras".split(),
            [[e, 0, self.mount(a), n(a["bytes1"]), n(a["bytes2"]), self.emote(a), 0, self.auras(a)]
             for e in self.entries for a in [addons.get(self.orig.get(e, e))] if a],
            "DELETE FROM `creature_template_addon` WHERE `entry` IN %s;" % ents))
        if retail:
            self.write("levels", "-- %s's (retail %s) levels of %s creatures, in place of %s's Northrend "
                   "bands. Needs a server whose level cap and creature stats go that high.\n\n"
                   % (self.m["source"], self.m["build"], possessive(self.m["name"]), self.a.tag) +
                   "\n".join("UPDATE `creature_template` SET `minlevel` = %d, `maxlevel` = %d WHERE `entry` IN %s;"
                             % (lo, hi, in_list(es)) for (lo, hi), es in sorted(retail.items())) + "\n", "extra")

    def mount(self, a):
        m = n(a["mount"])
        return m if m in self.stock_cdisp else 0

    # ---- spawns ---------------------------------------------------------------------------------------------------
    def spawn_rows(self):
        tag = "[gen %s %s]" % (self.a.tag, self.a.comment)
        addon = {r["guid"]: r for r in self.t["creature_addon"]}
        paths, c, ca = {}, [], []
        GUID, PATH_BASE = self.m["guid"], self.m["path"]
        for r in self.spawns:
            guid, a = self.cguid[r["guid"]], addon.get(r["guid"])
            path = n(a["path_id"]) if a else 0
            if path:
                paths.setdefault(path, PATH_BASE + len(paths) + 1)
            move = n(r["MovementType"])
            if move == 2 and not path:
                move = 0
            equip = self.equipment_of(n(r["id"])) if self.m.get("extras") else 0
            c.append([guid, n(r["id"]), n(r["map"]), 0, 0, 1, self.m.get("phase_mask", 1), equip, n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"]), n(r["spawntimesecs"], 300) or 300, n(r["spawndist"]),
                      0, 1, 0, move, 0, 0, 0, "", 0, 1, tag])
            if a:
                ca.append([guid, paths.get(path, 0), self.mount(a), n(a["bytes1"]), n(a["bytes2"]), self.emote(a), 0,
                           self.auras(a), ""])
        self.write("40_creature", insert(
            "creature", "guid id map zoneId areaId spawnMask phaseMask equipment_id position_x position_y position_z "
            "orientation spawntimesecs wander_distance currentwaypoint curhealth curmana MovementType npcflag "
            "unit_flags dynamicflags ScriptName VerifiedBuild CreateObject Comment".split(), c,
            "DELETE FROM `creature` WHERE `Comment` = '%s';" % tag.replace("'", "''")))
        self.write("41_creature_addon", insert(
            "creature_addon", "guid path_id mount bytes1 bytes2 emote visibilityDistanceType auras Comment".split(), ca,
            "DELETE FROM `creature_addon` WHERE `guid` BETWEEN %d AND %d;" % (GUID, GUID + 99998)))
        wp = [[paths[n(r["id"])], n(r["point"]), n(r["position_x"]), n(r["position_y"]), n(r["position_z"]),
               n(r["orientation"]) or None, "", n(r["delay"]), n(r["move_type"]), 0, 100, 0]
              for r in self.t["waypoint_data"] if n(r["id"]) in paths]
        self.write("44_waypoint_data", insert(
            "waypoint_data", "id point position_x position_y position_z orientation Comment delay move_type action "
            "action_chance wpguid".split(), sorted(wp, key=lambda w: (w[0], w[1])),
            "DELETE FROM `waypoint_data` WHERE `id` BETWEEN %d AND %d;" % (PATH_BASE, PATH_BASE + 99999)))
        g = []
        for r in self.gspawns:
            g.append([self.gguid[r["guid"]], n(r["id"]), n(r["map"]), 0, 0, 1, self.m.get("phase_mask", 1), n(r["position_x"]), n(r["position_y"]),
                      n(r["position_z"]), n(r["orientation"])]
                     + [n(x) for x in go_rotation(r["orientation"], r["rotation0"], r["rotation1"], r["rotation2"], r["rotation3"])]
                     + [n(r["spawntimesecs"], 300) or 300, 255, 1, "", 0, tag])
        self.write("42_gameobject", insert(
            "gameobject", "guid id map zoneId areaId spawnMask phaseMask position_x position_y position_z orientation "
            "rotation0 rotation1 rotation2 rotation3 spawntimesecs animprogress state ScriptName VerifiedBuild "
            "Comment".split(), g, "DELETE FROM `gameobject` WHERE `Comment` = '%s';" % tag.replace("'", "''")))

    # ---- objects --------------------------------------------------------------------------------------------------
    def gameobjects(self):
        taken_g = taken("gameobjectdisplayinfo", "id")
        nodes = self.m["nodes"]
        rows = [self.got[e] for e in self.goentries]
        new = sorted({n(r["displayId"]) for r in rows} - self.stock_gdisp - {0})
        files = self.paths([self.gdi[str(d)]["FileDataID"] for d in new if str(d) in self.gdi])
        disp, out = {}, []
        for d in new:
            x = self.gdi.get(str(d))
            path = files.get(x["FileDataID"]) if x else None
            if not path:
                self.dropped["object displays nothing names"].append(d)
                continue
            path = path.replace("/", rwp.B)
            disp[d] = d if d not in taken_g else rwp.GO_DISPLAY_BASE + len([v for v in disp.values() if v >= rwp.GO_DISPLAY_BASE])
            out.append(dict(id=disp[d], model_name=re.sub(r"\.m2$", ".mdx", path, flags=re.I),
                            **{"sound_%d" % (i + 1): 0 for i in range(10)},
                            **{"geo_box_%s_%s" % (mm, ax): float(x["GeoBox_%d" % (i * 3 + j)])
                               for i, mm in enumerate(("min", "max")) for j, ax in enumerate("xyz")}))
            self.assets.add(path.upper() if path.lower().endswith(".m2") else path)
        tmpl, loot = [], []
        for r in rows:
            e, d, typ = n(r["entry"]), n(r["displayId"]), n(r["type"])
            data = [n(r["Data%d" % i]) for i in range(24)]
            if e in nodes:
                lock, skill, item, lo, hi = nodes[e]
                typ, data = 3, [lock, e, 0, 1, 1, 1, 0, 0, 0, 80] + [0] * 14
                one_of = materials(item)                # several: one of them, an equal chance each (group 1)
                loot += [[e, self.item(i), 0, 100 if len(one_of) == 1 else 0, 0, 1, int(len(one_of) > 1), lo, hi,
                          "%s material" % self.m["era"]] for i in one_of]
                if self.m["bonus"]:
                    bonus, bonus_name = self.bonus(e)
                    if bonus not in one_of:             # Anchor Weed's own node already drops it (one row per item)
                        loot.append([e, self.item(bonus), 0, 4, 0, 1, 0, 1, 1, bonus_name])
            elif self.orig.get(e, e) in self.keep_gos:  # the quests' objects (world_extras.py)
                typ, data, extra = self.go_extra(e, typ, data)
                loot += extra
            elif typ == 7:                              # chair: slots, height
                data = data[:2] + [0] * 22
            elif typ == 8:                              # spell focus: focus, distance
                data = data[:2] + [0] * 22
            else:
                data = [0] * 24
            ai = "SmartGameObjectAI" if self.m.get("extras") and (self.prepare_smart() or e in self.smart_go_ai) else ""
            tmpl.append([e, typ, disp.get(d, d), r["name"], "", "", "", n(r["size"], 1) or 1] + data + [ai, "", 0])
        cols = ("entry type displayId name IconName castBarCaption unk1 size " + " ".join("Data%d" % i for i in range(24))
                + " AIName ScriptName VerifiedBuild").split()
        gents = in_list(self.goentries)
        self.write("20_gameobject_template", insert("gameobject_template", cols, tmpl,
                                                    "DELETE FROM `gameobject_template` WHERE `entry` IN %s;" % gents))
        self.write("51_gameobject_loot_template", insert(
            "gameobject_loot_template", "Entry Item Reference Chance QuestRequired LootMode GroupId MinCount MaxCount "
            "Comment".split(), loot, "DELETE FROM `gameobject_loot_template` WHERE `Entry` IN %s;"
            % in_list(set(nodes) | {r[0] for r in loot})))
        self.write_dbc("gameobjectdisplayinfo", out, "Retail object displays (12.1.5) of the island's objects")
        herbs = sorted(e for e in nodes if e not in self.m["ores"] and e in self.goentries and nodes[e][1])
        ores = sorted(e for e in nodes if e in self.m["ores"] and e in self.goentries)
        if herbs or ores:
            self.write("skills", "-- Retail's (%s) locks of the %s gathering nodes: herbalism (29) and mining (38) at any "
                   "skill, in place of %s's Northrend-mirrored skill levels.\n\n"
                   "UPDATE `gameobject_template` SET `Data0` = 29 WHERE `entry` IN %s;\n"
                   "UPDATE `gameobject_template` SET `Data0` = 38 WHERE `entry` IN %s;\n"
                   % (self.m["build"], self.m["era"], self.a.tag, in_list(herbs), in_list(ores)),
                   "extra")

    def run(self):
        self.port_items()
        f = self.files.get(os.path.join("sql", "db-world", "base", "zz_[AUTO,%s]_world_05_item_template.sql" % self.a.tag))
        if f:
            self.files[os.path.join("sql", "db-world", "base", "zz_[AUTO,%s]_world_05_item_template.sql" % self.a.tag)] = \
                f.replace("Retail's quest items", "%s's gathering materials%s" % (self.m["era"], " and quest items" if self.m.get("extras") else ""))
        dbc_item = os.path.join("dbc", "[%s]_world_item.sql" % self.a.tag)
        if dbc_item in self.files:
            self.files[dbc_item] = self.files[dbc_item].replace("quest items", "gathering materials").replace(
                "retail_world_port.py", "legion_world_port.py")
        self.creatures()
        self.gameobjects()
        self.spawn_rows()
        if self.m.get("extras"):
            self.write_extras()
        self.files["wi_assets.txt"] = "".join(p + "\n" for p in sorted(self.assets))
        prefix = ("zz_[AUTO,%s]_world_" % self.a.tag, "[%s]_world_" % self.a.tag, "[%s]_retail_" % self.a.tag)
        for sub in (os.path.join("sql", "db-world", "base"), os.path.join("sql", "db-world", "extra"), "dbc"):
            folder = os.path.join(self.a.modpak, sub)
            for f in os.listdir(folder) if os.path.isdir(folder) else ():
                if f.startswith(prefix) and not f.endswith("_43_game_event.sql"):   # retail_event_spawns.py's
                    os.remove(os.path.join(folder, f))
        for rel, text in sorted(self.files.items()):
            path = os.path.join(self.a.modpak, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        nodes = sum(1 for r in self.gspawns if n(r["id"]) in self.m["nodes"])
        print("%d creature spawns of %d new creatures, %d object spawns (%d gathering nodes) of %d objects, %d items, "
              "%d assets, %d files" % (len(self.spawns), len(self.entries), len(self.gspawns), nodes,
                                       len(self.goentries), len(self.item_map), len(self.assets), len(self.files)))
        for k, v in sorted(self.dropped.items()):
            print("%s: %d (%s)" % (k, len(v), ", ".join(str(x) for x in sorted(set(v), key=str)[:10])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lc_world")
    p.add_argument("csv_dir")
    p.add_argument("modpak")
    p.add_argument("--cache")
    p.add_argument("--map", type=int, default=1220, choices=sorted(MAPS))
    p.add_argument("--tdb", default="D:/wow-scratch/er/tdb_world5.pickle")
    a = p.parse_args()
    m = MAPS[a.map]
    rwp.MODEL_BASE = rwp.DISPLAY_BASE = rwp.ITEM_DISPLAY_BASE = m["display"]
    rwp.GO_DISPLAY_BASE = m["go_display"]
    wi.TAG = m["tag"]   # taken() leaves out the modpak's own files, and the other Legion maps' (the same materials)
    wi.SHARED_WITH = tuple(t for t in SIBLINGS if t != m["tag"])
    LegionPort(a).run()


if __name__ == "__main__":
    main()
