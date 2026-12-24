-- F-100_hero_class
SET @Hero                                                      =     15; -- a custom class id (10, which stock leaves unused, is retail's Monk: F-004)
SET @HeroMask                                                  =  16384; -- 1 << (@Hero - 1)
SET @HeroTrainerBase                                           = 190000; -- Trainer::HERO_SPELLS_TRAINER_BASE in the core patch
