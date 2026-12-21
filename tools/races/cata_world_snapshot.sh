#!/bin/bash
# What a realm's world database already has, for tools/races/cata_world_port.py (F-175): run it on the server with
# the realm's worldserver.conf, copy OUT_DIR back and pass it as SNAPSHOT_DIR. Read-only.
#
#   bash cata_world_snapshot.sh /games/wow/256-bit-ac/etc/worldserver.conf /tmp/cwsnap
set -eu
CONF=$1
OUT=$2
C=$(grep -h '^WorldDatabaseInfo' "$CONF" | sed 's/.*"\(.*\)".*/\1/')
IFS=';' read -r H P U W D <<< "$C"
mkdir -p "$OUT"
q() { MYSQL_PWD="$W" mysql -h"$H" -P"$P" -u"$U" "$D" -B --skip-column-names -e "$2" > "$OUT/$1.tsv"; echo "$1 $(wc -l < "$OUT/$1.tsv")"; }
q creature_template "SELECT entry, name, minlevel, maxlevel, lootid FROM creature_template"
q gameobject_template "SELECT entry, name, type FROM gameobject_template"
q quest_template "SELECT ID, LogTitle, QuestSortID FROM quest_template"
q creature "SELECT guid, id, map, position_x, position_y, position_z, phaseMask FROM creature WHERE map IN (0, 1)"
q gameobject "SELECT guid, id, map, position_x, position_y, position_z, phaseMask FROM gameobject WHERE map IN (0, 1)"
q item_template "SELECT entry FROM item_template"
q conditions "SELECT SourceTypeOrReferenceId, SourceGroup, SourceEntry, SourceId, ElseGroup FROM conditions
              WHERE SourceTypeOrReferenceId IN (19, 30) AND Comment NOT LIKE 'F-175:%'"
q loot "SELECT 'c', Entry FROM creature_loot_template GROUP BY Entry
        UNION ALL SELECT 'g', Entry FROM gameobject_loot_template GROUP BY Entry
        UNION ALL SELECT 'r', Entry FROM reference_loot_template GROUP BY Entry
        UNION ALL SELECT 'p', Entry FROM pickpocketing_loot_template GROUP BY Entry
        UNION ALL SELECT 's', Entry FROM skinning_loot_template GROUP BY Entry"
q sai9 "SELECT DISTINCT entryorguid FROM smart_scripts WHERE source_type = 9"
