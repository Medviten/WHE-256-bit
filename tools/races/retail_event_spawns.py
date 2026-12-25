#!/usr/bin/env python3
"""Puts retail's holiday spawns (decorations, holiday NPCs) of a TDB-sourced spawn port under their holidays.

  python -I -X utf8 retail_event_spawns.py TDB_WORLD_SQL TDB_PICKLE MODPAK TAG [--art CSV_DIR]

legion_world_port.py copies TrinityCore's spawns without their game_event links, so retail's Hallow's End pumpkins
stand all year, and leaves out some holiday spawns entirely. This reads MODPAK's generated
zz_[AUTO,TAG]_world_40_creature.sql / 42_gameobject.sql, finds each spawn in TDB by map and position (ids may have
been renumbered), and writes zz_[AUTO,TAG]_world_43_game_event.sql:
- game_event_creature / game_event_gameobject rows for the generated spawns TDB links to a holiday in EVENTS;
- TDB's spawns of those holidays the port left out, with their links, in the zones MODPAK already spawns (so two
  modpaks on one map don't both add them), outside phases, when stock AzerothCore or MODPAK has the template.
--art CSV_DIR (wago.tools' exports, legion_world_port.py's CSV_DIR) also defines the holiday objects neither has, from
TDB's gameobject_template, as decorations (type 5: retail's candy buckets need retail's quests): their retail displays
go to dbc/[TAG]_holidays_gameobjectdisplayinfo.sql (stock displays kept) and their models to MODPAK/holiday_assets.txt,
which tools/models/mop_assets.py fetches and converts with the port's wi_assets.txt.
Spawns of other events, and holiday spawns without a template, are listed. TDB_WORLD_SQL is TDB_full_world_*.sql
(its game_event tables are cached next to TDB_PICKLE as <TDB_PICKLE>.events); TDB_PICKLE is the one
legion_world_port.py read (retail_world_port.py's).
"""
import collections, os, pickle, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import retail_world_port as rwp  # noqa: E402
import legion_world_port as lwp  # noqa: E402
import mop_wandering_isle_port as wi  # noqa: E402
from cata_items import sql_value  # noqa: E402

AC_WORLD = "D:/GitHub/azerothcore-wotlk-256-bit/data/sql/base/db_world"
# TDB's holidays (by description) -> AzerothCore's eventEntry (the same numbers; AC has no retail-only events)
EVENTS = {"Midsummer Fire Festival": 1, "Winter Veil": 2, "New Year's Eve": 6, "Lunar Festival": 7,
          "Love is in the Air": 8, "Noblegarden": 9, "Children's Week ": 10, "Harvest Festival": 11,
          "Hallow's End": 12, "Brewfest": 24, "Pilgrim's Bounty": 26, "Pirates' Day": 50, "Day of the Dead": 51,
          "Winter Veil: Gifts": 52}
STOCK_MAPS = 800   # maps below this are stock 3.3.5 ones, which have AzerothCore's own holiday spawns
HOLIDAY_GUID = 99001   # added spawns: TAG's number * 100000 + this (F-147 -> 14799001), above the port's guids

ROW = re.compile(r"^\s*\((\d+), (\d+), (\d+), ([^)]*)")
POS = {"creature": 5, "gameobject": 4}   # x's index after map: creature rows have equipment_id before it
TEMPLATE = {"creature": ("creature_template", "10_creature_template"),
            "gameobject": ("gameobject_template", "20_gameobject_template")}
COLS = {"creature": "`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `equipment_id`, `position_x`, "
                    "`position_y`, `position_z`, `orientation`, `spawntimesecs`, `wander_distance`, `currentwaypoint`, "
                    "`curhealth`, `curmana`, `MovementType`, `npcflag`, `unit_flags`, `dynamicflags`, `ScriptName`, "
                    "`VerifiedBuild`, `CreateObject`, `Comment`",
        "gameobject": "`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`, `position_x`, `position_y`, "
                      "`position_z`, `orientation`, `rotation0`, `rotation1`, `rotation2`, `rotation3`, `spawntimesecs`, "
                      "`animprogress`, `state`, `ScriptName`, `VerifiedBuild`, `Comment`"}


def key(m, x, y, z, nd=1):
    return int(m), round(float(x), nd), round(float(y), nd), round(float(z), nd)


def entries(path):
    """The ids in the first column of an SQL dump's rows (one row per line)."""
    if not os.path.exists(path):
        return set()
    return {int(m.group(1)) for m in map(re.compile(r"^\s*\((\d+),").match, open(path, encoding="utf8", errors="replace")) if m}


def spawn(kind, r, guid, comment):
    p = (guid, r["id"], r["map"], r["position_x"], r["position_y"], r["position_z"], r["orientation"])
    if kind == "creature":   # no equipment or waypoints: TDB's ids for them aren't ported
        return "  (%d, %s, %s, 0, 0, 1, 1, 0, %s, %s, %s, %s, %s, %s, 0, 1, 0, %d, 0, 0, 0, '', 0, 1, '%s')" % (
            p + (r["spawntimesecs"], r["wander_distance"], 1 if float(r["wander_distance"]) else 0, comment))
    return "  (%d, %s, %s, 0, 0, 1, 1, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, '', 0, '%s')" % (
        p + (r["rotation0"], r["rotation1"], r["rotation2"], r["rotation3"], r["spawntimesecs"], r["animprogress"],
             r["state"], comment))


def holiday_objects(ids, tdb, csv_dir, modpak, tag):
    """Defines the holiday objects `ids` from TDB: (gameobject_template SQL, defined ids, {skipped id: why}); writes
    their displays' dbc file and holiday_assets.txt."""
    wi.TAG, wi.SHARED_WITH = tag, tuple(t for t in lwp.SIBLINGS if t != tag)   # as legion_world_port.py's main
    same, other = lwp.taken_by("gameobject_template", "entry", lwp.RETAIL_SOURCED)
    taken_d, stock_d = wi.taken("gameobjectdisplayinfo", "id"), wi.dbc_ids("GameObjectDisplayInfo")
    got = {int(r["entry"]): r for r in tdb["gameobject_template"]}
    gdi = rwp.table(csv_dir, "GameObjectDisplayInfo")
    skip, rows, disp = {}, [], {}
    for e in sorted(ids):
        r = got.get(e)
        d = int(r["displayId"]) if r else 0
        x = gdi.get(str(d))
        why = ("not in TDB" if not r else "entry another modpak uses" if e in other | same else
               "display another modpak uses" if d not in stock_d and d in taken_d else
               "no display" if d not in stock_d and not x else None)
        if why:
            skip[e] = why
            continue
        rows.append((e, d, r))
        if d not in stock_d:
            disp[d] = x
    files = rwp.Port.paths(None, [x["FileDataID"] for x in disp.values()])
    dbc, assets = [], set()
    for d, x in sorted(disp.items()):
        path = files.get(x["FileDataID"])
        if not path:
            skip.update({e: "display's model not in the listfile" for e, dd, _ in rows if dd == d})
            continue
        path = path.replace("/", rwp.B)
        assets.add(path.upper() if path.lower().endswith(".m2") else path)
        row = dict(id=d, model_name=re.sub(r"\.m2$", ".mdx", path, flags=re.I),
                   **{"sound_%d" % (i + 1): 0 for i in range(10)},
                   **{"geo_box_%s_%s" % (mm, ax): float(x["GeoBox_%d" % (i * 3 + j)])
                      for i, mm in enumerate(("min", "max")) for j, ax in enumerate("xyz")})
        dbc.append("DELETE FROM `gameobjectdisplayinfo` WHERE `id` = %d;\nINSERT INTO `gameobjectdisplayinfo` SET\n%s;\n"
                   % (d, ",\n".join("  `%s` = %s" % (k, sql_value(v)) for k, v in row.items())))
    rows = [(e, d, r) for e, d, r in rows if e not in skip]
    path = os.path.join(modpak, "dbc", "[%s]_holidays_gameobjectdisplayinfo.sql" % tag)
    if dbc:
        with open(path, "w", encoding="utf8", newline="\n") as f:
            f.write("-- Retail object displays (12.1.5) of the holiday objects. Generated by "
                    "tools/races/retail_event_spawns.py.\n" + "\n".join(dbc))
    with open(os.path.join(modpak, "holiday_assets.txt"), "w", encoding="utf8", newline="\n") as f:
        f.write("".join(p + "\n" for p in sorted(assets)))
    cols = ("entry type displayId name IconName castBarCaption unk1 size " + " ".join("Data%d" % i for i in range(24))
            + " AIName ScriptName VerifiedBuild").split()
    sql = "DELETE FROM `gameobject_template` WHERE `entry` IN (%s);\nINSERT INTO `gameobject_template` (%s) VALUES\n%s;\n" % (
        ", ".join(str(e) for e, _, _ in rows), ", ".join("`%s`" % c for c in cols),
        ",\n".join("  (%d, 5, %d, %s, '', '', '', %s, %s, '', '', 0)" % (e, d, sql_value(r["name"]), float(r["size"] or 1),
                                                                      ", ".join(["0"] * 24)) for e, d, r in rows))
    return (sql if rows else ""), {e for e, _, _ in rows}, skip


def main():
    args = sys.argv[1:]
    csv_dir = None
    if "--art" in args:
        i = args.index("--art")
        csv_dir = args[i + 1]
        del args[i:i + 2]
    if len(args) != 4:
        sys.exit(__doc__)
    world_sql, tdb_pickle, modpak, tag = args
    ev = rwp.tdb_tables(world_sql, tdb_pickle + ".events", ("game_event", "game_event_creature", "game_event_gameobject"))
    names = {r["eventEntry"]: r["description"] for r in ev["game_event"]}
    tdb = pickle.load(open(tdb_pickle, "rb"))
    base = os.path.join(modpak, "sql", "db-world", "base")
    comment = "[gen %s holidays]" % tag
    out, other, notemplate = [], collections.Counter(), collections.Counter()
    for kind, table, sql in (("creature", "game_event_creature", "40_creature"),
                             ("gameobject", "game_event_gameobject", "42_gameobject")):
        path = os.path.join(base, "zz_[AUTO,%s]_world_%s.sql" % (tag, sql))
        if not os.path.exists(path):
            continue
        links = collections.defaultdict(set)
        for r in ev[table]:
            links[r["guid"]].add(r["eventEntry"])
        where = {key(r["map"], r["position_x"], r["position_y"], r["position_z"]): r["guid"]
                 for r in tdb[kind] if r["guid"] in links}
        rows, mine, top, have = [], 0, 0, set()
        for line in open(path, encoding="utf8"):
            m = ROW.match(line)
            if not m:
                continue
            mine += 1
            guid, _, mp, rest = m.groups()
            top = max(top, int(guid))
            x, y, z = rest.split(", ")[POS[kind]:POS[kind] + 3]
            have.update((key(mp, x, y, z), key(mp, x, y, z, 0)))
            for e in sorted(links.get(where.get(key(mp, x, y, z)), ()), key=int):
                desc = names.get(str(abs(int(e))), "?")
                if desc in EVENTS:
                    rows.append((EVENTS[desc] * (-1 if int(e) < 0 else 1), int(guid)))
                else:
                    other[(kind, e, desc)] += 1
        assert mine, "no spawn rows parsed from %s" % path

        # TDB's holiday spawns the port left out, in the zones this modpak spawns
        maps = {k[0] for k in have if k[0] >= STOCK_MAPS}
        zones = {r["zoneId"] for r in tdb[kind] if int(r["map"]) in maps
                 and key(r["map"], r["position_x"], r["position_y"], r["position_z"]) in have}
        known = entries(os.path.join(AC_WORLD, TEMPLATE[kind][0] + ".sql")) | \
            entries(os.path.join(base, "zz_[AUTO,%s]_world_%s.sql" % (tag, TEMPLATE[kind][1])))
        guid = int(re.sub(r"\D", "", tag)) * 100000 + HOLIDAY_GUID
        cands = []
        for r in sorted(tdb[kind], key=lambda r: int(r["guid"])):
            evs = [e for e in links.get(r["guid"], ()) if names.get(str(abs(int(e)))) in EVENTS]
            if (evs and int(r["map"]) in maps and r["zoneId"] in zones and r["PhaseId"] == "0"
                    and r["PhaseGroup"] == "0" and key(r["map"], r["position_x"], r["position_y"], r["position_z"]) not in have
                    and key(r["map"], r["position_x"], r["position_y"], r["position_z"], 0) not in have):
                cands.append((r, evs))
        if csv_dir and kind == "gameobject":
            sql, defined, skipped = holiday_objects({int(r["id"]) for r, _ in cands} - known, tdb, csv_dir, modpak, tag)
            known |= defined
            if sql:
                out.append(sql)
            for e, why in sorted(skipped.items()):
                print("  not defined: object %d (%s)" % (e, why))
            print("gameobject: %d holiday objects defined" % len(defined))
        add = []
        for r, evs in cands:
            if int(r["id"]) not in known:
                notemplate[(kind, r["id"], names[str(abs(int(evs[0])))])] += 1
                continue
            assert guid > top, "%s: holiday guid %d not above the port's %d" % (kind, guid, top)
            add.append(spawn(kind, r, guid, comment))
            for e in sorted(evs, key=int):
                rows.append((EVENTS[names[str(abs(int(e)))]] * (-1 if int(e) < 0 else 1), guid))
            guid += 1
        if add:
            out.append("DELETE FROM `%s` WHERE `Comment` = '%s';\nINSERT INTO `%s` (%s) VALUES\n%s;\n"
                       % (kind, comment, kind, COLS[kind], ",\n".join(add)))
        if rows:
            lo, hi = min(g for _, g in rows), max(g for _, g in rows)
            out.append("DELETE FROM `%s` WHERE `guid` BETWEEN %d AND %d;\nINSERT INTO `%s` (`eventEntry`, `guid`) VALUES\n%s;\n"
                       % (table, lo, hi, table, ",\n".join("  (%d, %d)" % r for r in sorted(rows, key=lambda r: r[1]))))
        print("%s: %d spawns, %d added, %d event links" % (kind, mine, len(add), len(rows)))
    for (kind, e, desc), c in sorted(other.items()):
        print("  not linked: %d %s spawns of TDB event %s (%s)" % (c, kind, e, desc))
    for (kind, i, desc), c in sorted(notemplate.items()):
        print("  not added, no template: %d %s spawns of %s (%s)" % (c, kind, i, desc))
    path = os.path.join(base, "zz_[AUTO,%s]_world_43_game_event.sql" % tag)
    if out:
        with open(path, "w", encoding="utf8", newline="\n") as f:
            f.write("-- Generated by tools/races/retail_event_spawns.py: change the script, not this file.\n"
                    "-- TDB's holiday spawns and links (decorations, holiday NPCs).\n\n" + "\n".join(out))
        print("wrote", path)


if __name__ == "__main__":
    main()
