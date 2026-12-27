-- Written by hand (2026-12-27): Kalibros's area flags for the housing maps (mod-esteria-housing tools/make_slice.py
-- AREA_FLAGS), over retail's rows in [F-181]_areatable.sql (this file sorts after it): both neighborhoods are
-- sanctuaries (0x800); a house is one too and rests whoever is inside (0x400000 Horde, 0x800000 Alliance), as retail's.
UPDATE `areatable` SET `flags` = `flags` | 0x800 WHERE `id` IN (16105, 15524);
UPDATE `areatable` SET `flags` = `flags` | 0x800 | 0x400000 | 0x800000 WHERE `id` = 16300;
