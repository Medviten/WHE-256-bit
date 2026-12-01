-- AzerothCore's world database ships every stock row of these game tables in `*_dbc` tables, which the server loads
-- over the DBC files. That hid this modpak's game-table changes (dbc/[F-100]_game_tables.sql) from the server while the
-- client had them. The rows are stock values (rounded), so emptying the tables changes nothing else.
-- (gtOCTRegenMP has no override table.)
DELETE FROM `gtchancetomeleecrit_dbc`;
DELETE FROM `gtchancetomeleecritbase_dbc`;
DELETE FROM `gtchancetospellcrit_dbc`;
DELETE FROM `gtchancetospellcritbase_dbc`;
DELETE FROM `gtoctclasscombatratingscalar_dbc`;
DELETE FROM `gtoctregenhp_dbc`;
DELETE FROM `gtregenhpperspt_dbc`;
DELETE FROM `gtregenmpperspt_dbc`;
