/* Ghosts in Northrend's flying zones get the Spectral Gryphon (55164) whatever their race, except Night Elves, who get
   the wisp (55173). The stock rows' race mask 65527 only holds races 1-16, so custom races got neither. */
UPDATE `spell_area` SET `racemask` = 18446744073709551607, `racemask_2` = 18446744073709551615,
    `racemask_3` = 18446744073709551615, `racemask_4` = 18446744073709551615
    WHERE `spell` = 55164 AND `racemask` = 65527 AND `racemask_2` = 0 AND `racemask_3` = 0 AND `racemask_4` = 0;
