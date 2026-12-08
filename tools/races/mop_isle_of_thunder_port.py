#!/usr/bin/env python3
"""The Isle of Thunder's NPCs and quests (F-158, map 1064) from DynastyCore's world database, for AzerothCore 3.3.5a.

  python -I -X utf8 mop_isle_of_thunder_port.py DYNASTY_SQL [--modpak modpaks/F-158_isle-of-thunder]
                                                [--data D:/wow-scratch/wi/db2]

DYNASTY_SQL is DynastyCore's world database release (https://github.com/TheGhostGroup/DynastyCore/releases, 1.0:
DynastyDBv1.sql, a WoD 6.2.3 HeidiSQL dump). SkyFire 5.4.8 and the TrinityCore retail TDB have next to nothing on map
1064 (13 and 2 creatures); DynastyCore has 3,474 spawns of 307 creatures, and the quests' givers.

This is mop_pandaria_port.py (F-133) pointed at map 1064, F-158's files and id ranges, with a reader that turns
DynastyCore's tables into the SkyFire rows that port reads: the same TrinityCore lineage, so mostly the same columns
(read without regard to case), plus these renames:
- creature_template: one `faction` for both of SkyFire's faction_A/H; `rank` is SkyFire's npc_rank
- gossip_menu / gossip_menu_option: the older column names (entry, text_id, menu_id, option_icon, ...)
- quest_template_objective is SkyFire's quest_objective (same fields)
- quest_poi: BlobIndex, ObjectiveIndex, Floor, Priority, Flags are SkyFire's id, objIndex, FloorId, unk3, unk4
- creature / gameobject: no phaseId or phaseGroup (DynastyCore phases by phaseMask): all spawns go into the default
  phase

F-133's and F-134's creatures, displays and quests are left to them (F-158 needs F-133 for the Pandaria NPCs the
island shares). Everything else (levels minus 10, loot, items, displays, gossip, what's dropped) is as F-133's."""
import argparse, collections, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mop_pandaria_port as pp  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402
import mop_items  # noqa: E402
from mop_pandaria_nodes import values  # noqa: E402

pp.MAP, pp.TAG, pp.NAME = 1064, "F-158", "Isle of Thunder"
# the island replaces the stand-in island on Pandaria (map 870) at the same coordinates; its zone map is
# WorldMapArea 20504 (retail UiMap 504), not MoP's 928
pp.OUT_MAP = 870
pp.WMA_MOVED = {928: 20504}
pp.SOURCE = "DynastyCore's world database (WoD 6.2.3, release 1.0)"
pp.OTHER_MODPAKS = ("F-134_mop-wandering-isle", "F-133_mop-pandaria")
wi.TAG = pp.TAG
wi.SQL_PREFIX = "zz_[AUTO,%s]_iot_" % pp.TAG
wi.DBC_PREFIX = "[%s]_iot_" % pp.TAG
wi.ENTRY_BASE = 1580000
wi.DISPLAY_BASE = 1585000
wi.MENU_BASE = 1580000
wi.TEXT_BASE = 1580000
pp.CREATURE_GUID = 15800001
pp.GAMEOBJECT_GUID = 15900000
pp.LOOT_REF_BASE = 1580000
mop_items.SUFFIX_BASE = 158000

# DynastyCore table -> the SkyFire table the port reads; column renames (lower case) per SkyFire table
SOURCE_TABLE = {"quest_template_objective": "quest_objective"}
RENAME = {
    "creature_template": {"rank": "npc_rank"},
    "gossip_menu": {"entry": "menuid", "text_id": "textid"},
    "gossip_menu_option": {"menu_id": "menuid", "id": "optionid", "option_icon": "optionicon",
                           "option_text": "optiontext", "option_id": "optiontype",
                           "npc_option_npcflag": "optionnpcflag", "action_menu_id": "actionmenuid",
                           "action_poi_id": "actionpoiid", "box_coded": "boxcoded", "box_money": "boxmoney",
                           "box_text": "boxtext"},
    "quest_poi": {"blobindex": "id", "objectiveindex": "objindex", "floor": "floorid", "priority": "unk3",
                  "flags": "unk4"},
}


class Row(dict):
    """A row whose columns are read without regard to case (SkyFire's and DynastyCore's spellings differ)."""
    def __init__(self, items):
        super().__init__((k.lower(), v) for k, v in items)

    def __getitem__(self, k):
        return super().__getitem__(k.lower())

    def __setitem__(self, k, v):
        super().__setitem__(k.lower(), v)

    def __contains__(self, k):
        return super().__contains__(k.lower())

    def get(self, k, d=None):
        return super().get(k.lower(), d)


def dynasty(path, tables):
    """{SkyFire table: [Row]} for the wanted tables of DynastyCore's HeidiSQL dump (an INSERT line with the column
    list, then one row per line)."""
    out, table, cols, pending = collections.defaultdict(list), None, [], None
    want = {t for t in tables} | set(SOURCE_TABLE)
    for raw in open(path, "rb"):
        if pending is None and raw.startswith(b"INSERT INTO `"):
            name = raw.split(b"`")[1].decode()
            table = name if name in want else None
            if table:
                cols = [c.strip(b" `").decode().lower() for c in raw[raw.index(b"(") + 1:raw.index(b")")].split(b",")]
            continue
        if table is None:
            continue
        if pending is not None:              # a string with a raw line break: the row goes on on this line
            line = pending + b"\n" + raw.rstrip(b"\r\n")
        else:
            line = raw.strip()
            if not line.startswith(b"("):
                table = None if line else table
                continue
        try:
            vals = values(line.decode("utf8", "replace"))
        except IndexError:                   # the row's text isn't closed yet
            pending = line
            continue
        pending = None
        sf = SOURCE_TABLE.get(table, table)
        ren = RENAME.get(sf, {})
        r = Row((ren.get(c, c), v) for c, v in zip(cols, vals))
        if sf == "creature_template":
            r["faction_a"] = r["faction_h"] = r.get("faction")
        if sf in ("creature", "gameobject"):
            r["phaseid"] = r["phasegroup"] = "0"
        out[sf].append(r)
    # DynastyCore's POIs have no id of their own (several per quest share BlobIndex, which its points name): each gets
    # the next id of its quest, and the points go to the first POI with their BlobIndex
    seq, first = collections.Counter(), {}
    for r in out.get("quest_poi", []):
        q, blob = r["questid"], r["id"]
        first.setdefault((q, blob), str(seq[q]))
        r["id"] = str(seq[q])
        seq[q] += 1
    points = {}
    for r in out.get("quest_poi_points", []):
        r["id"] = first.get((r["questid"], r["id"]), r["id"])
        points.setdefault((r["questid"], r["id"], r["idx"]), r)       # a few points are listed twice
    out["quest_poi_points"] = list(points.values())
    return out


pp.LOAD = dynasty


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dynasty")
    p.add_argument("--modpak", default=os.path.join(wi.MODPAKS, "F-158_isle-of-thunder"))
    p.add_argument("--data", default="D:/wow-scratch/wi/db2")
    a = p.parse_args()
    pp.PandariaPort(a.dynasty, a.modpak, a.data).run()


if __name__ == "__main__":
    # the reader's renames and case-blind rows
    r = Row([("MenuID", "1")])
    assert r["menuid"] == r["MenuID"] == "1" and "MENUID" in r and r.get("menuId") == "1"
    main()
