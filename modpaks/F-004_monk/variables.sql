-- F-004_monk
SET @Monk                                                      =     10; -- MoP's class id (CLASS_MONK in the core patch)
SET @MonkMask                                                  =    512; -- 1 << (@Monk - 1)
SET @MonkTrainerID                                             = 190160; -- `trainer` row of the Monk trainers
SET @MonkTrainerCreatureID                                     = 190160; -- the Monk trainer NPC
SET @MonkGUID                                                  = 40040000; -- creature spawns from @MonkGUID + 1
