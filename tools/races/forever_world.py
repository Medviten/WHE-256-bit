#!/usr/bin/env python3
"""WoW Forever's world tables, as TrinityCore-Forever's database ends up: TrinityCore's retail TDB 1210.26091 (the
pickle retail_world_port.py's tdb_tables() keeps) with every file of the core's sql/custom/world applied in name order.

  python -I -X utf8 forever_world.py TDB_PICKLE FOREVER_SQL_DIR OUT_PICKLE

For legion_world_port.py --map 2991 (Zephras Isle): it reads OUT_PICKLE. Only TABLES are kept, and only the statements
that change them in simple forms: INSERT / REPLACE / INSERT IGNORE (with or without a column list: without, TDB's
column order, or creature_classic_level's (entry, level_min, level_max)), DELETE and UPDATE whose WHERE is one column's
=, IN (...) or BETWEEN, and the SET @VAR := N variables the sniff files number rows with (@CGUID+3). Statements in
other forms are counted and skipped (printed at the end)."""
import collections, os, pickle, re, sys

TABLES = {"creature": ("guid",), "gameobject": ("guid",), "creature_template": ("entry",),
          "creature_template_model": ("CreatureID", "Idx"), "creature_template_difficulty": ("Entry", "DifficultyID"),
          "creature_classic_level": ("entry",), "gameobject_template": ("entry",), "creature_addon": ("guid",),
          "creature_template_addon": ("entry",), "creature_model_info": ("DisplayID",),
          "gameobject_loot_template": ("Entry", "ItemType", "Item"),
          # quests, texts, scripts and gossip: F-178's forever_world_port.py (a base pickle without them starts empty)
          **{t: ("ID",) for t in ("quest_template", "quest_template_addon", "quest_objectives", "quest_offer_reward",
                                  "quest_request_items", "quest_details", "npc_text", "page_text")},
          **{t: ("id", "quest") for t in ("creature_queststarter", "creature_questender", "gameobject_queststarter",
                                          "gameobject_questender")},
          "creature_text": ("CreatureID", "GroupID", "ID"), "smart_scripts": ("entryorguid", "source_type", "id", "link"),
          "conditions": ("SourceTypeOrReferenceId", "SourceGroup", "SourceEntry", "SourceId", "ElseGroup",
                         "ConditionTypeOrReference", "ConditionTarget", "ConditionValue1", "ConditionValue2",
                         "ConditionValue3", "ConditionStringValue1"),
          "gossip_menu": ("MenuID", "TextID"), "gossip_menu_option": ("MenuID", "OptionID"),
          "creature_template_gossip": ("CreatureID", "MenuID"), "creature_equip_template": ("CreatureID", "ID"),
          "creature_loot_template": ("Entry", "ItemType", "Item"), "reference_loot_template": ("Entry", "ItemType", "Item"),
          "item_loot_template": ("Entry", "ItemType", "Item"), "npc_vendor": ("entry", "item", "ExtendedCost", "type"),
          "waypoint_path": ("PathId",), "waypoint_path_node": ("PathId", "NodeId"), "gameobject_addon": ("guid",),
          "quest_poi": ("QuestID", "BlobIndex", "Idx1"), "quest_poi_points": ("QuestID", "Idx1", "Idx2"),
          "areatrigger_involvedrelation": ("id",), "areatrigger_scripts": ("entry",), "quest_greeting": ("ID", "Type"),
          "game_event_creature": ("guid", "eventEntry"), "game_event_gameobject": ("guid", "eventEntry"),
          "quest_template_classic_level": ("ID",)}          # Forever's own: the quest log's level
CLASSIC_LEVEL = ["entry", "level_min", "level_max"]   # its own files name them so
VAL = re.compile(r"\s*(?:'((?:[^'\\]|\\.)*)'|(NULL)|([^,]+?))\s*(?:,|$)", re.S)
TUP = re.compile(r"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)", re.S)
UNESC = lambda s: re.sub(r"\\(.)", lambda e: {"n": "\n", "r": "\r", "t": "\t", "0": "\0"}.get(e.group(1), e.group(1)), s)


def statements(text):
    """The file's statements: split on ';' outside quotes, -- and /* */ comments dropped."""
    out, cur, i, n, q = [], [], 0, len(text), None
    while i < n:
        c = text[i]
        if q:
            cur.append(c)
            if c == "\\":
                cur.append(text[i + 1:i + 2])
                i += 2
                continue
            if c == q:
                q = None
        elif c in "'\"`":
            q = c if c != "`" else None
            cur.append(c)
            if c == "`":                                # backticks hold no ';'
                j = text.index("`", i + 1)
                cur.append(text[i + 1:j + 1])
                i = j + 1
                continue
        elif c == "-" and text.startswith("--", i):
            i = text.find("\n", i)
            i = n if i < 0 else i
            continue
        elif c == "/" and text.startswith("/*", i):
            i = text.find("*/", i) + 2
            continue
        elif c == ";":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    if "".join(cur).strip():
        out.append("".join(cur).strip())
    return out


class World:
    def __init__(self, tdb):
        self.cols = {t: list(rows[0]) for t, rows in tdb.items() if rows}
        self.cols["creature_classic_level"] = CLASSIC_LEVEL
        self.rows = {t: {self.key(t, r): r for r in tdb.get(t, [])} for t in TABLES}
        self.vars, self.skipped = {}, collections.Counter()

    def key(self, t, r):
        return tuple(str(r.get(c)) for c in TABLES[t])

    def value(self, v):
        v = v.strip()
        m = re.fullmatch(r"@(\w+)\s*([+-])\s*(\d+)|@(\w+)", v)
        if m:
            name = m.group(1) or m.group(4)
            base = self.vars.get(name.upper(), 0)
            return str(base + (int(m.group(3)) * (1 if m.group(2) == "+" else -1) if m.group(1) else 0))
        return v

    def parse_values(self, body):
        rows = []
        for t in TUP.finditer(body):
            rows.append([UNESC(v.group(1)) if v.group(1) is not None else None if v.group(2) else self.value(v.group(3))
                         for v in VAL.finditer(t.group(1))])
        return rows

    def where(self, t, cond):
        """Keys of rows matching one column's =, IN or BETWEEN; None if the condition is in another form."""
        cond = cond.strip()
        vals = None
        m = re.fullmatch(r"`?(\w+)`?\s*=\s*('?[^']*'?|@\w+(?:\s*[+-]\s*\d+)?)", cond)
        if m:
            col, vals = m.group(1), {self.value(m.group(2)).strip("'")}
        m = m or re.fullmatch(r"`?(\w+)`?\s+IN\s*\((.*)\)", cond, re.S)
        if m and vals is None:
            col, vals = m.group(1), {self.value(x).strip("'") for x in m.group(2).split(",")}
        if vals is not None:
            if TABLES[t] == (col,):                     # the key itself: no scan
                return [(v,) for v in vals if (v,) in self.rows[t]]
            return [k for k, r in self.rows[t].items() if str(r.get(col)) in vals]
        m = re.fullmatch(r"`?(\w+)`?\s+BETWEEN\s+(\S+)\s+AND\s+(\S+)", cond)
        if m:
            col, lo, hi = m.group(1), float(self.value(m.group(2))), float(self.value(m.group(3)))
            out = []
            for k, r in self.rows[t].items():
                try:
                    if lo <= float(r.get(col)) <= hi:
                        out.append(k)
                except (TypeError, ValueError):
                    pass
            return out
        return None

    def apply(self, s):
        m = re.match(r"SET\s+@(\w+)\s*:?=\s*(@\w+(?:\s*[+-]\s*\d+)?|-?\d+)\s*$", s, re.I)
        if m:
            self.vars[m.group(1).upper()] = int(self.value(m.group(2)))
            return
        m = re.match(r"(INSERT\s+IGNORE|INSERT|REPLACE)\s+INTO\s+`?(\w+)`?\s*(\(([^)]*)\))?\s*VALUES\s*(.*)$", s, re.I | re.S)
        if m:
            t = m.group(2)
            if t not in TABLES:
                return
            cols = re.findall(r"`?(\w+)`?", m.group(4)) if m.group(3) else self.cols.get(t)
            for vals in self.parse_values(m.group(5)):
                if not cols or len(vals) != len(cols):
                    self.skipped["%s rows of another width" % t] += 1
                    continue
                r = dict(zip(cols, vals))
                k = self.key(t, r)
                if m.group(1).upper().startswith("INSERT IGNORE") and k in self.rows[t]:
                    continue
                old = self.rows[t].get(k)                # a column list naming fewer columns keeps the others
                self.rows[t][k] = {**old, **r} if old and m.group(3) else r
            return
        m = re.match(r"DELETE\s+FROM\s+`?(\w+)`?\s*(?:WHERE\s+(.*))?$", s, re.I | re.S)
        if m:
            t = m.group(1)
            if t not in TABLES:
                return
            if not m.group(2):
                self.rows[t].clear()
                return
            keys = self.where(t, m.group(2))
            if keys is None:
                self.skipped["DELETE %s WHERE %s" % (t, m.group(2)[:60])] += 1
                return
            for k in keys:
                del self.rows[t][k]
            return
        m = re.match(r"UPDATE\s+`?(\w+)`?\s+SET\s+(.*?)\s+WHERE\s+(.*)$", s, re.I | re.S)
        if m:
            t = m.group(1)
            if t not in TABLES:
                return
            sets = re.findall(r"`?(\w+)`?\s*=\s*('(?:[^'\\]|\\.)*'|[^,]+)", m.group(2))
            if any(re.search(r"`\w+`|\w+\s*[|&+]", v) and not v.startswith("'") for _, v in sets):
                self.skipped["UPDATE %s with expressions" % t] += 1
                return
            keys = self.where(t, m.group(3))
            if keys is None:
                self.skipped["UPDATE %s WHERE %s" % (t, m.group(3)[:60])] += 1
                return
            for k in keys:
                for c, v in sets:
                    v = v.strip()
                    self.rows[t][k][c] = None if v.upper() == "NULL" else UNESC(v[1:-1]) if v.startswith("'") else self.value(v)


def main():
    tdb_pickle, sql_dir, out = sys.argv[1:4]
    tdb = pickle.load(open(tdb_pickle, "rb"))
    w = World(tdb)
    for f in sorted(os.listdir(sql_dir)):
        if f.endswith(".sql"):
            w.vars = {}
            for s in statements(open(os.path.join(sql_dir, f), encoding="utf8", errors="replace").read()):
                w.apply(s)
    pickle.dump({t: list(rows.values()) for t, rows in w.rows.items()}, open(out, "wb"))
    print({t: len(rows) for t, rows in w.rows.items()})
    for k, v in w.skipped.most_common(25):
        print("skipped %d: %s" % (v, k))


if __name__ == "__main__":
    main()
