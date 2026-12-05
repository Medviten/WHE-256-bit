#!/usr/bin/env python3
"""Exploration achievements ("Explore <zone>") for the zones the modpaks add, from their world map overlays.

  python -I -X utf8 explore_achievements.py CSV_DIR [--version 12.1.5.70961] [--common D:/GitHub/WHE-common]

CSV_DIR holds wago.tools' Achievement, Criteria and CriteriaTree exports of --version (<table>-<version>.csv). An
exploration criterion is "explore this WorldMapOverlay" (type 43) in 3.3.5a as in retail: the server counts it when the
player has explored one of the overlay's areas, so a zone needs its overlays (the modpaks port them with retail's ids)
and nothing else.

- Retail's own, where retail has one and the modpak has the overlays: Vashj'ir, Hyjal, Uldum, Twilight Highlands
  (F-010) with Explore Cataclysm (Deepholm, which no modpak has, left out of it), the seven Pandaria zones with
  Explore Pandaria (F-133), Argus (F-159), Nazjatar (F-160). Retail's ids, names, descriptions, points, icons and
  criterion texts; criteria whose overlay no modpak has are left out (listed).
- Custom ones, "Explore <zone>" over all the zone's overlays, for the zones retail never had one for: Gilneas, the Lost
  Isles, Kezan, Tol Barad (F-010), the Wandering Isle (F-134), Exile's Reach (F-137), Zephras Isle (F-157) and the
  Isle of Thunder (F-158); ids from ACHIEVEMENT_BASE, criteria named after the overlays' areas.
- Criteria ids from CRITERIA_BASE (retail's clash with other modpaks'); retail's Exploration categories (Cataclysm,
  Pandaria, Legion, Battle for Azeroth) under stock's Exploration (97); icons: stock's SpellIcon row where stock has the
  icon, else a row with retail's file id (WHE's convention) and the BLP in WHE-common's patch-A.MPQ/Interface/Icons.

Writes each owning modpak's dbc/[TAG]_explore_<table>.sql (achievement, achievement_criteria, achievement_category,
spellicon), so an achievement comes and goes with the overlays it needs."""
import argparse, collections, csv, glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
from mop_pandaria_nodes import values  # noqa: E402
from retail_fetch import API, get  # noqa: E402
import cata406_dbc_port as c406  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODPAKS = os.path.join(HERE, "..", "..", "modpaks")
STOCK = os.path.join(HERE, "..", "..", "..", "References", "original-client-dbc")
LISTFILE = "D:/wow-scratch/listfile/community-listfile.csv"
ACHIEVEMENT_BASE = 16100
CRITERIA_BASE = 161000
FLAGS = 16712190                 # enUS string present
EXPLORATION = 97                 # stock's Exploration category
CATEGORIES = {15069: "Cataclysm", 15113: "Pandaria", 15257: "Legion", 15298: "Battle for Azeroth"}
# (modpak, retail achievement id) ported as they are; metas name the zone achievements they need
RETAIL = [("F-010_patch-open-azeroth", a) for a in (4825, 4863, 4865, 4866)] + \
         [("F-133_mop-pandaria", a) for a in (6351, 6969, 6975, 6976, 6977, 6978, 6979)] + \
         [("F-159_argus", 12069), ("F-160_nazjatar", 13712)]
METAS = [("F-010_patch-open-azeroth", 4868, (4825, 4863, 4865, 4866)),            # Explore Cataclysm (no Deepholm)
         ("F-133_mop-pandaria", 6974, (6351, 6969, 6975, 6976, 6977, 6978, 6979))]  # Explore Pandaria
# custom: (modpak, name, WorldMapArea names, category, icon: a stock SpellIcon's or a retail file's name)
CUSTOM = [
    ("F-010_patch-open-azeroth", "Gilneas", ["Gilneas"], 15069, "achievement_zone_gilneas_01"),
    ("F-010_patch-open-azeroth", "the Lost Isles", ["TheLostIsles"], 15069, "achievement_goblinhead"),
    ("F-010_patch-open-azeroth", "Kezan", ["Kezan"], 15069, "inv_misc_tabard_kezan"),
    ("F-010_patch-open-azeroth", "Tol Barad", ["TolBarad", "TolBaradDailyArea"], 15069, "achievement_zone_tolbarad"),
    ("F-134_mop-wandering-isle", "the Wandering Isle", ["TheWanderingIsle"], 15113, "achievement_character_pandaren_female"),
    ("F-158_isle-of-thunder", "the Isle of Thunder", ["IsleoftheThunderKing"], 15113, "archaeology_5_0_thunderkinginsignia"),
    ("F-137_exiles-reach", "Exile's Reach", ["ExilesReach"], EXPLORATION, "inv_misc_map_01"),
    ("F-157_zephras-isle", "Zephras Isle", ["ZephrasIsle"], EXPLORATION, "spell_nature_cyclone"),
]


def sql_rows(path, table):
    """[{column: value}] of a table's rows in a modpak SQL file: INSERT ... VALUES (one row per line) or SET blocks."""
    text = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for m in re.finditer(r"INSERT INTO `%s` \(([^)]*)\) VALUES\s*(.*?);\s*$" % table, text, re.S | re.M):
        cols = [c.strip(" `") for c in m.group(1).split(",")]
        for line in m.group(2).split("\n"):
            line = line.strip()
            if line.startswith("("):
                out.append(dict(zip(cols, values(line.rstrip(",;")))))
    for m in re.finditer(r"INSERT INTO `%s` SET\s*(.*?);\s*$" % table, text, re.S | re.M):
        out.append({k: unquote(v) for k, v in re.findall(r"`(\w+)` = ('(?:[^'\\]|\\.|'')*'|[^,\n]+)", m.group(1))})
    return out


def unquote(v):
    """A SET block's value: quotes off, '' and backslash escapes resolved."""
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return re.sub(r"\\(.)", r"\1", v[1:-1].replace("''", "'"))
    return v


def modpak_rows(table):
    """{modpak: [row]} of every modpak's dbc SQL for a table."""
    out = collections.defaultdict(list)
    for p in glob.glob(os.path.join(MODPAKS, "*", "dbc", "*%s*.sql" % table)):
        out[os.path.basename(os.path.dirname(os.path.dirname(p)))] += sql_rows(p, table)
    return out


def csv_rows(csv_dir, name, version):
    with open(os.path.join(csv_dir, "%s-%s.csv" % (name, version)), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def sq(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


def block(table, row, comment):
    cols = ",\n".join("  `%s` = %s" % (k, sq(v) if isinstance(v, str) else v) for k, v in row.items())
    return "\n-- %s\nDELETE FROM `%s` WHERE `id` = %d;\nINSERT INTO `%s` SET\n%s;\n" % (comment, table, row["id"], table, cols)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv_dir")
    p.add_argument("--version", default="12.1.5.70961")
    p.add_argument("--common", default="D:/GitHub/WHE-common")
    a = p.parse_args()

    # the modpaks' overlays and zone maps; area names (stock's, then the modpaks')
    overlays = {}                                   # overlay id -> (modpak, map_area_id, [area ids])
    for mod, rows in modpak_rows("worldmapoverlay").items():
        for r in rows:
            overlays[int(r["id"])] = (mod, int(r["map_area_id"]), [int(r.get("area_id_%d" % k) or 0) for k in range(1, 5)])
    wma = {}                                        # zone map name -> (modpak, id)
    for mod, rows in modpak_rows("worldmaparea").items():
        for r in rows:
            wma[r["area_name"]] = (mod, int(r["id"]))
    # retail's names first: overlays can name areas no tile uses, which no modpak's AreaTable has
    names = {int(r["ID"]): r["AreaName_lang"] for r in csv_rows(a.csv_dir, "AreaTable", a.version)}
    stock_area = c406.Dbc(os.path.join(STOCK, "AreaTable.dbc"))
    for r in stock_area.records:
        names[r[0]] = stock_area.s(r[11])
    for rows in modpak_rows("areatable").values():
        for r in rows:
            n = r.get("area_name_enus") or r.get("name_enus")       # the modpaks' generators use either
            if n and str(r.get("id", "")).isdigit():
                names[int(r["id"])] = n

    # icons: stock's SpellIcon rows by name, retail's file ids by name (the community listfile)
    si = c406.Dbc(os.path.join(STOCK, "SpellIcon.dbc"))
    stock_icons = {r[0] for r in si.records}
    stock_icon_of = {si.s(r[1]).replace("/", "\\").split("\\")[-1].lower(): r[0] for r in si.records}
    file_of, name_of = {}, {}
    for line in open(LISTFILE, encoding="utf-8", errors="replace"):
        fid, _, path = line.rstrip("\n").partition(";")
        if fid.isdigit() and path.startswith("interface/icons/") and path.endswith(".blp"):
            n = os.path.basename(path)[:-4]
            file_of[n] = int(fid)
            name_of[int(fid)] = n

    def icon_ref(n):
        """(SpellIcon id, name): stock's own row where stock has the icon, else retail's file id."""
        n = n.lower()
        if n in stock_icon_of:
            return stock_icon_of[n], n
        if n not in file_of:
            sys.exit("icon %s: neither stock nor the listfile has it" % n)
        return file_of[n], n

    ach = {r["ID"]: r for r in csv_rows(a.csv_dir, "Achievement", a.version)}
    crit = {r["ID"]: r for r in csv_rows(a.csv_dir, "Criteria", a.version)}
    tree = collections.defaultdict(list)
    for r in csv_rows(a.csv_dir, "CriteriaTree", a.version):
        tree[r["Parent"]].append(r)

    def leaves(tid):
        out = []
        for ch in sorted(tree.get(tid, []), key=lambda r: int(r["OrderIndex"])):
            if ch["CriteriaID"] != "0" and ch["CriteriaID"] in crit:
                out.append((crit[ch["CriteriaID"]], ch["Description_lang"]))
            out += leaves(ch["ID"])
        return out

    files = collections.defaultdict(lambda: collections.defaultdict(list))   # modpak -> table -> blocks
    used_categories, icons = collections.defaultdict(set), collections.defaultdict(dict)
    next_crit = [CRITERIA_BASE]
    order = collections.Counter()
    missing = []

    def achievement(mod, aid, name, desc, category, points, icon, crits, comment):
        order[category] += 1
        files[mod]["achievement"].append(block("achievement", {
            "id": aid, "faction": -1, "map": -1, "previous": 0, "name_enus": name, "name_flags": FLAGS,
            "desc_enus": desc, "desc_flags": FLAGS, "category": category, "points": points,
            "order_in_category": order[category], "flags": 0, "spell_icon": icon[0], "reward_enus": "",
            "reward_flags": FLAGS, "min_criteria_demand": 0, "linked_achievement": 0}, comment))
        for k, (ctype, asset, text) in enumerate(crits):
            cid = next_crit[0]
            next_crit[0] += 1
            files[mod]["achievement_criteria"].append(block("achievement_criteria", {
                "id": cid, "achievement_id": aid, "type": ctype, "req_asset_id": asset, "req_asset_count": 0,
                "start_event": 0, "start_asset_id": 0, "fail_event": 0, "fail_asset_id": 0, "desc_enus": text,
                "desc_flags": FLAGS, "flags": 0, "timer_start_event": 0, "timer_asset_id": 0, "timer_limit": 0,
                "ui_order": k + 1}, "%s: %s" % (name, text)))
        if category in CATEGORIES:
            used_categories[mod].add(category)
        if icon[0] not in stock_icons:
            if not icon[1]:
                sys.exit("icon file %d has no listfile name" % icon[0])
            icons[mod][icon[0]] = icon[1]

    for mod, aid in RETAIL:
        r = ach[str(aid)]
        crits = []
        for c, text in leaves(r["Criteria_tree"]):
            o = int(c["Asset"])
            if c["Type"] != "43" or o not in overlays:
                missing.append("%s: overlay %s (%s)" % (r["Title_lang"], o, text))
                continue
            crits.append((43, o, text or names.get(overlays[o][2][0], "")))
        achievement(mod, aid, r["Title_lang"], r["Description_lang"], int(r["Category"]), int(r["Points"]),
                    (int(r["IconFileID"]), name_of.get(int(r["IconFileID"]))), crits, "retail %d" % aid)
    for mod, aid, need in METAS:
        r = ach[str(aid)]
        crits = [(8, n, ach[str(n)]["Title_lang"]) for n in need]
        achievement(mod, aid, r["Title_lang"], r["Description_lang"], int(r["Category"]), int(r["Points"]),
                    (int(r["IconFileID"]), name_of.get(int(r["IconFileID"]))), crits,
                    "retail %d (only the zones the modpaks have)" % aid)
    for k, (mod, zone, maps, category, icon) in enumerate(CUSTOM):
        ids = sorted({wma[m][1] for m in maps if m in wma})
        ovs, seen = [], set()
        for o in sorted(o for o, v in overlays.items() if v[1] in ids):
            areas = tuple(sorted(x for x in overlays[o][2] if x))
            if areas not in seen:       # the Isle of Thunder's story stages: several overlays over the same areas
                seen.add(areas)
                ovs.append(o)
        if not ovs:
            sys.exit("no overlays for %s (%s)" % (zone, maps))
        crits = [(43, o, names.get(overlays[o][2][0], "Overlay %d" % o)) for o in ovs]
        achievement(mod, ACHIEVEMENT_BASE + k, "Explore " + zone[0].upper() + zone[1:],
                    "Explore %s, revealing the covered areas of the world map." % zone, category, 10, icon_ref(icon),
                    crits, "custom: %d overlays of %s" % (len(ovs), ", ".join(maps)))

    # BLPs: retail's icons as they are (the client reads their DXT BLP2s, as WHE's other retail icons)
    dest = os.path.join(a.common, "patch-A.MPQ", "Interface", "Icons")
    fetched = 0
    for mod in icons:
        for f, n in icons[mod].items():
            path = os.path.join(dest, n + ".blp")
            if os.path.exists(path):
                continue
            data = get("%s/casc/%d?download&version=%s" % (API, f, a.version))
            if not data or data[:4] != b"BLP2":
                sys.exit("icon %d %s: no BLP" % (f, n))
            open(path, "wb").write(data)
            fetched += 1

    head = ("-- Generated by tools/races/explore_achievements.py from retail %s's achievements and the modpaks' "
            "overlays: change the script, not this file.\n" % a.version)
    for mod in sorted(files):
        tag = re.match(r"(F-\d+)", mod).group(1)
        dbc = os.path.join(MODPAKS, mod, "dbc")
        for old in glob.glob(os.path.join(dbc, "[[]%s]_explore_*.sql" % tag)):
            os.remove(old)
        cats = [block("achievement_category", {"id": c, "parent_id": EXPLORATION, "name_enus": CATEGORIES[c],
                                               "name_flags": FLAGS, "ui_order": 5 + sorted(CATEGORIES).index(c)},
                      "retail's Exploration category %d" % c) for c in sorted(used_categories[mod])]
        sic = [block("spellicon", {"id": f, "name": "Interface\\Icons\\" + n}, n) for f, n in sorted(icons[mod].items())]
        for table, blocks in (("achievement_category", cats), ("spellicon", sic),
                              ("achievement", files[mod]["achievement"]),
                              ("achievement_criteria", files[mod]["achievement_criteria"])):
            if blocks:
                with open(os.path.join(dbc, "[%s]_explore_%s.sql" % (tag, table)), "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(head + "".join(blocks))
        print("%s: %d achievements, %d criteria, categories %s, %d icons" % (
            mod, len(files[mod]["achievement"]), len(files[mod]["achievement_criteria"]),
            sorted(used_categories[mod]), len(sic)))
    print("criteria %d-%d; %d icon BLPs fetched" % (CRITERIA_BASE, next_crit[0] - 1, fetched))
    if missing:
        print("retail criteria left out (no modpak has the overlay) (%d): %s" % (len(missing), "; ".join(missing)))


if __name__ == "__main__":
    assert sq("Kun-Lai's \\") == "'Kun-Lai\\'s \\\\'"
    assert unquote("'Exile''s Reach'") == unquote("'Exile\\'s Reach'") == "Exile's Reach" and unquote(" 42") == "42"
    main()
