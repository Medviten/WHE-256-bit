-- spellvisualeffectname rows ported from Cataclysm 4.0.6a (build 13623) by tools/races/cata406_dbc_port.py,
-- for F-130 (see its readme). Regenerate them with it rather than editing them here.

-- 5329 World\Generic\Human\Passive Doodads\Fire\UndeadFireLarge.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5329;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5329,
  `name` = 'Undead Fire Large',
  `file_name` = 'World\\Generic\\Human\\Passive Doodads\\Fire\\UndeadFireLarge.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5355 world\generic\tauren\passive doodads\sacks\taurensack02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5355;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5355,
  `name` = 'Missile: Small Bag',
  `file_name` = 'world\\generic\\tauren\\passive doodads\\sacks\\taurensack02.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5371 Spells\LowPolyFireAnim_Blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5371;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5371,
  `name` = 'Low Poly Blue Fire (Small)',
  `file_name` = 'Spells\\LowPolyFireAnim_Blue.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5459 World\Azeroth\BurningSteppes\PassiveDoodads\Smoke\AshTreeSmoke01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5459;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5459,
  `name` = 'Smoke - Ash Tree (x0.5)',
  `file_name` = 'World\\Azeroth\\BurningSteppes\\PassiveDoodads\\Smoke\\AshTreeSmoke01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5528 spells\purpleghost_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5528;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5528,
  `name` = 'Smoke: Purple Cloud',
  `file_name` = 'spells\\purpleghost_state.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5541 Spells\ChallengingShout_Cast_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5541;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5541,
  `name` = 'ChallengingShout Cast Base (Medium)',
  `file_name` = 'Spells\\ChallengingShout_Cast_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5552 spells\priest_pennance_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5552;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5552,
  `name` = 'Penance Missile (Small)',
  `file_name` = 'spells\\priest_pennance_missile.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5556 spells\forceofnature_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5556;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5556,
  `name` = 'Force of Nature Impact',
  `file_name` = 'spells\\forceofnature_impact.mdx',
  `area_effect_size` = 4,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5557 Spells\DynamiteA_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5557;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5557,
  `name` = 'Dynamite Missile (large)',
  `file_name` = 'Spells\\DynamiteA_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5560 Spells\EntanglingRoots_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5560;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5560,
  `name` = 'EntanglingRoots State',
  `file_name` = 'Spells\\EntanglingRoots_State.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5561 world\kalimdor\kalidar\passivedoodads\felpinecone\felpinecone.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5561;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5561,
  `name` = 'Missile: Acorn',
  `file_name` = 'world\\kalimdor\\kalidar\\passivedoodads\\felpinecone\\felpinecone.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5563 spells\firearm_2h_rifle_plague_a_01_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5563;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5563,
  `name` = 'Item - Flamethrower',
  `file_name` = 'spells\\firearm_2h_rifle_plague_a_01_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5579 world\generic\passivedoodads\particleemitters\blacksmith_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5579;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5579,
  `name` = 'Blacksmith Smoke',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\blacksmith_smoke.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5600 spells\missile_sawblade.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5600;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5600,
  `name` = 'Missile: Saw Blade (Large)',
  `file_name` = 'spells\\missile_sawblade.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5612 spells\DragonBreath_Fire_Offset.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5612;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5612,
  `name` = 'Flamethrower (Offset)',
  `file_name` = 'spells\\DragonBreath_Fire_Offset.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5626 item\objectcomponents\weapon\hammer_1h_war_b_01holy.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5626;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5626,
  `name` = 'Creature - Hold Key in Mouth Effect',
  `file_name` = 'item\\objectcomponents\\weapon\\hammer_1h_war_b_01holy.mdx',
  `area_effect_size` = 0,
  `scale` = 0.7,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5628 spells\spell_pirate_tam.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5628;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5628,
  `name` = 'Wear Pirate Hat',
  `file_name` = 'spells\\spell_pirate_tam.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5635 World\Expansion01\Doodads\Generic\Draenei\Holo\DR_Draenei_HoloRunes01_BigRed.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5635;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5635,
  `name` = 'Red Runes',
  `file_name` = 'World\\Expansion01\\Doodads\\Generic\\Draenei\\Holo\\DR_Draenei_HoloRunes01_BigRed.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5673 spells\goblin_rocket_particle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5673;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5673,
  `name` = 'Goblin Rocket Blast',
  `file_name` = 'spells\\goblin_rocket_particle.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5687 world\generic\passivedoodads\particleemitters\aurablue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5687;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5687,
  `name` = 'Aura: Blue',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\aurablue.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5688 world\generic\passivedoodads\particleemitters\aurared.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5688;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5688,
  `name` = 'Aura: Red',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\aurared.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5725 spells\entanglingroots_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5725;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5725,
  `name` = 'EntanglingRoots State',
  `file_name` = 'spells\\entanglingroots_state.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5726 spells\ground_rupture.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5726;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5726,
  `name` = 'Ground Rupture',
  `file_name` = 'spells\\ground_rupture.mdx',
  `area_effect_size` = 1,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5748 Spells\Cyclone_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5748;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5748,
  `name` = 'Cyclone State',
  `file_name` = 'Spells\\Cyclone_State.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5754 Spells\CycloneWater_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5754;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5754,
  `name` = 'CycloneWater State',
  `file_name` = 'Spells\\CycloneWater_State.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5756 Spells\Cyclone_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5756;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5756,
  `name` = 'Cyclone State',
  `file_name` = 'Spells\\Cyclone_State.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5764 Spells\Cyclone_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5764;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5764,
  `name` = 'Cyclone State',
  `file_name` = 'Spells\\Cyclone_State.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5765 Spells\CycloneFire_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5765;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5765,
  `name` = 'CycloneFire State',
  `file_name` = 'Spells\\CycloneFire_State.mdx',
  `area_effect_size` = 0,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5771 Spells\Flamestrike_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5771;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5771,
  `name` = 'Flamestrike Impact (4x)',
  `file_name` = 'Spells\\Flamestrike_Impact.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5788 world\generic\passivedoodads\particleemitters\blacksmith_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5788;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5788,
  `name` = 'Shredder Smoke (Huge)',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\blacksmith_smoke.mdx',
  `area_effect_size` = 0,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5791 World\Generic\PassiveDoodads\Fruits\Fruit_BananaBunch.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5791;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5791,
  `name` = 'Missile: Banana Bunch',
  `file_name` = 'World\\Generic\\PassiveDoodads\\Fruits\\Fruit_BananaBunch.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5797 Spells\Boulder_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5797;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5797,
  `name` = 'Missile: Boulder 1.5',
  `file_name` = 'Spells\\Boulder_Missile.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5799 spells\warlock_demoniccircle_teleport.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5799;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5799,
  `name` = 'Teleport Shadow Impact',
  `file_name` = 'spells\\warlock_demoniccircle_teleport.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5801 Spells\Frostbolt.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5801;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5801,
  `name` = 'Frost Bolt Missile',
  `file_name` = 'Spells\\Frostbolt.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5802 spells\acidcloudbreath_fast_blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5802;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5802,
  `name` = 'Acid Cloud Breath Fast Blue',
  `file_name` = 'spells\\acidcloudbreath_fast_blue.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5803 World\Generic\Human\Passive Doodads\Bottles\GreenBottle02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5803;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5803,
  `name` = 'Bottle (Green) ',
  `file_name` = 'World\\Generic\\Human\\Passive Doodads\\Bottles\\GreenBottle02.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5804 Spells\EntanglingRoots_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5804;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5804,
  `name` = 'EntanglingRoots State',
  `file_name` = 'Spells\\EntanglingRoots_State.mdx',
  `area_effect_size` = 1,
  `scale` = 1.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5807 spells\waterliquidbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5807;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5807,
  `name` = 'Water Stream Effect',
  `file_name` = 'spells\\waterliquidbreath.mdx',
  `area_effect_size` = 2,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5829 world\expansion03\doodads\worgen\items\worgen_barrel_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5829;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5829,
  `name` = 'Worgen Barrel',
  `file_name` = 'world\\expansion03\\doodads\\worgen\\items\\worgen_barrel_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5830 world\generic\passivedoodads\furniture\refuse\bone01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5830;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5830,
  `name` = 'Bone, Large',
  `file_name` = 'world\\generic\\passivedoodads\\furniture\\refuse\\bone01.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5831 Spells\BloodyExplosionGreen.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5831;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5831,
  `name` = 'Bloody Explosion Green Impact (x5.0)',
  `file_name` = 'Spells\\BloodyExplosionGreen.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5832 Spells\BloodyExplosionGreen.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5832;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5832,
  `name` = 'Bloody Explosion Green Impact (x10.0)',
  `file_name` = 'Spells\\BloodyExplosionGreen.mdx',
  `area_effect_size` = 1,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5836 spells\sunwell_fire_barrier_ext_center.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5836;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5836,
  `name` = 'Centered Fire Wall',
  `file_name` = 'spells\\sunwell_fire_barrier_ext_center.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5838 spells\helm_engi_b_01_gof_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5838;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5838,
  `name` = 'Gizmo Helmet',
  `file_name` = 'spells\\helm_engi_b_01_gof_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 1.8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5888 spells\explosive_shot_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5888;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5888,
  `name` = 'Explosive Shot Impact (Huge)',
  `file_name` = 'spells\\explosive_shot_impact.mdx',
  `area_effect_size` = 12,
  `scale` = 12,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 20;

-- 5911 Spells\Ice_ImpactDD_Med_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5911;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5911,
  `name` = 'Ice ImpactDD Med Chest',
  `file_name` = 'Spells\\Ice_ImpactDD_Med_Chest.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5918 spells\missile_bomb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5918;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5918,
  `name` = 'Bomb',
  `file_name` = 'spells\\missile_bomb.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5919 spells\hellfire_area_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5919;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5919,
  `name` = 'Hellfire Area Base (.3 Scale)',
  `file_name` = 'spells\\hellfire_area_base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5920 spells\DragonBreath_Fire_Offset.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5920;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5920,
  `name` = 'Flamethrower',
  `file_name` = 'spells\\DragonBreath_Fire_Offset.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 5929 world\kalimdor\hyjal\lavaeffects\hyjal_lavasmoke01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5929;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5929,
  `name` = 'Billowing Smoke',
  `file_name` = 'world\\kalimdor\\hyjal\\lavaeffects\\hyjal_lavasmoke01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5933 Spells\HolyBomb_Missle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5933;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5933,
  `name` = 'Holy Bomb',
  `file_name` = 'Spells\\HolyBomb_Missle.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5950 spells\rshoulder_robe_plague_a_01_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5950;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5950,
  `name` = 'Quest - Fire Extinguisher Backpack',
  `file_name` = 'spells\\rshoulder_robe_plague_a_01_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 0.8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 5952 spells\firearm_2h_rifle_plague_a_01_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 5952;
INSERT INTO `spellvisualeffectname` SET
  `id` = 5952,
  `name` = 'Quest - Fire Extinguisher Rifle',
  `file_name` = 'spells\\firearm_2h_rifle_plague_a_01_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6027 spells\missile_leatherball.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6027;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6027,
  `name` = 'Missile: Leather Ball',
  `file_name` = 'spells\\missile_leatherball.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6078 spells\druid_living_seed.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6078;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6078,
  `name` = 'Druid - Living Seed',
  `file_name` = 'spells\\druid_living_seed.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6093 interface\buttons\talktomegreen.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6093;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6093,
  `name` = 'TalkToMeGreen',
  `file_name` = 'interface\\buttons\\talktomegreen.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6094 world\generic\goblin\passivedoodads\kezan\items\goblin_can_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6094;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6094,
  `name` = 'Goblin_Can_02',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\kezan\\items\\goblin_can_02.mdx',
  `area_effect_size` = 1,
  `scale` = 0.6,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6110 world\generic\orc\passive doodads\banners\ogrebannertiger.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6110;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6110,
  `name` = 'Tiger Banner',
  `file_name` = 'world\\generic\\orc\\passive doodads\\banners\\ogrebannertiger.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6113 world\generic\orc\passive doodads\hordebanners\hordebanner03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6113;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6113,
  `name` = 'Cosmetic - Flying a Horde Banner',
  `file_name` = 'world\\generic\\orc\\passive doodads\\hordebanners\\hordebanner03.mdx',
  `area_effect_size` = 0,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6129 world\critter\flies\flies01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6129;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6129,
  `name` = 'Cosmetic - Flies',
  `file_name` = 'world\\critter\\flies\\flies01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6151 world\generic\orc\passive doodads\banners\clanbanner04.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6151;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6151,
  `name` = 'Flag - Burning Blade Banner',
  `file_name` = 'world\\generic\\orc\\passive doodads\\banners\\clanbanner04.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6221 world\generic\human\passive doodads\food\cheesewedgeswiss01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6221;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6221,
  `name` = 'Cheese Wedge',
  `file_name` = 'world\\generic\\human\\passive doodads\\food\\cheesewedgeswiss01.mdx',
  `area_effect_size` = 1,
  `scale` = 8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6246 world\generic\passivedoodads\eastereggs\easteregg05.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6246;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6246,
  `name` = 'Missile: EasterEgg05',
  `file_name` = 'world\\generic\\passivedoodads\\eastereggs\\easteregg05.mdx',
  `area_effect_size` = 1,
  `scale` = 0.7,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6249 spells\levelup_red.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6249;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6249,
  `name` = 'Level Up: Red',
  `file_name` = 'spells\\levelup_red.mdx',
  `area_effect_size` = 4,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6279 spells\Missle_Rocket.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6279;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6279,
  `name` = 'Missile: Rocket',
  `file_name` = 'spells\\Missle_Rocket.mdx',
  `area_effect_size` = 1,
  `scale` = 1.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6305 world\generic\goblin\passivedoodads\kezan\poolpony\goblin_kezan_poolpony_floating_orange_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6305;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6305,
  `name` = 'Floating Orange Pool Pony',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\kezan\\poolpony\\goblin_kezan_poolpony_floating_orange_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.7,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6324 world\generic\troll\passive doodads\tikimasks\troll_tikimask03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6324;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6324,
  `name` = 'Troll Tiki Mask 03',
  `file_name` = 'world\\generic\\troll\\passive doodads\\tikimasks\\troll_tikimask03.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6360 spells\xplosion_nature_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6360;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6360,
  `name` = 'Xplosion_Nature_Impact (3.0)',
  `file_name` = 'spells\\xplosion_nature_impact.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6369 spells\goldarenaflag_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6369;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6369,
  `name` = 'Yellow Semaphore Flag',
  `file_name` = 'spells\\goldarenaflag_spell.mdx',
  `area_effect_size` = 0.75,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6370 spells\greenarenaflag_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6370;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6370,
  `name` = 'Green Semaphore Flag',
  `file_name` = 'spells\\greenarenaflag_spell.mdx',
  `area_effect_size` = 0.75,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6389 world\expansion02\doodads\generic\waterfalls\waterfalls_set1_low_ripples.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6389;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6389,
  `name` = 'Waterfall Ripples',
  `file_name` = 'world\\expansion02\\doodads\\generic\\waterfalls\\waterfalls_set1_low_ripples.mdx',
  `area_effect_size` = 0.45,
  `scale` = 0.45,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6401 spells\water_explosion.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6401;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6401,
  `name` = 'Quest - Roiling Water Impact Explosion (1.00)',
  `file_name` = 'spells\\water_explosion.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6410 world\expansion03\doodads\lostisles\trees\lostisles_treefire_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6410;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6410,
  `name` = 'Treefire_02',
  `file_name` = 'world\\expansion03\\doodads\\lostisles\\trees\\lostisles_treefire_02.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6416 Spells\Archimonde_Blue_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6416;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6416,
  `name` = 'Archimonde Fire - Blue',
  `file_name` = 'Spells\\Archimonde_Blue_Fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6419 spells\DragonBreath_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6419;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6419,
  `name` = 'Dragon Breath Fire (New)',
  `file_name` = 'spells\\DragonBreath_Fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6433 world\expansion01\doodads\shadowmoon\rune\shadowmoon_rune1.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6433;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6433,
  `name` = 'Shadowmoon Rune',
  `file_name` = 'world\\expansion01\\doodads\\shadowmoon\\rune\\shadowmoon_rune1.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6442 world\generic\human\passive doodads\gunshop\gunshopfireworksbarrel.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6442;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6442,
  `name` = 'GunShopFireworksBarrel - 1.00',
  `file_name` = 'world\\generic\\human\\passive doodads\\gunshop\\gunshopfireworksbarrel.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6444 world\generic\passivedoodads\thanksgiving\g_thanksgivingplate_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6444;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6444,
  `name` = 'Held Mirror or Plate',
  `file_name` = 'world\\generic\\passivedoodads\\thanksgiving\\g_thanksgivingplate_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6446 spells\shadowflame_cast_hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6446;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6446,
  `name` = 'ShadowFlame PreCast',
  `file_name` = 'spells\\shadowflame_cast_hand.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6447 spells\levelup_blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6447;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6447,
  `name` = 'Level Up: Blue',
  `file_name` = 'spells\\levelup_blue.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6452 world\generic\human\passive doodads\weapons&armor\wallsword01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6452;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6452,
  `name` = 'Longsword',
  `file_name` = 'world\\generic\\human\\passive doodads\\weapons&armor\\wallsword01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6453 world\generic\dwarf\passive doodads\powderkegs\powderkeg01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6453;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6453,
  `name` = 'Powder Keg',
  `file_name` = 'world\\generic\\dwarf\\passive doodads\\powderkegs\\powderkeg01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6458 world\expansion01\doodads\coilfang\passivedoodads\steam\coilfang_steam.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6458;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6458,
  `name` = 'Steam Vent',
  `file_name` = 'world\\expansion01\\doodads\\coilfang\\passivedoodads\\steam\\coilfang_steam.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6470 world\goober\g_flyingmachine.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6470;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6470,
  `name` = 'Flying Machine Static',
  `file_name` = 'world\\goober\\g_flyingmachine.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6472 world\kalimdor\hyjal\lavaeffects\hyjal_lavasmoke01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6472;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6472,
  `name` = 'Billowing Smoke',
  `file_name` = 'world\\kalimdor\\hyjal\\lavaeffects\\hyjal_lavasmoke01.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6474 world\kalimdor\hyjal\lavaeffects\hyjal_lavasmoke01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6474;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6474,
  `name` = 'Billowing Smoke',
  `file_name` = 'world\\kalimdor\\hyjal\\lavaeffects\\hyjal_lavasmoke01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6478 world\expansion03\doodads\twilighthammer\banners\twilighthammer_orb_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6478;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6478,
  `name` = 'Missile: Twilight Hammer Orb 01',
  `file_name` = 'world\\expansion03\\doodads\\twilighthammer\\banners\\twilighthammer_orb_01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6482 Spells\Immolate_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6482;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6482,
  `name` = 'Immolate State Base (1.70)',
  `file_name` = 'Spells\\Immolate_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 10;

-- 6484 spells\Canon_Impact_Dust.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6484;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6484,
  `name` = 'Canon_Impact_Dust Impact (Chest)',
  `file_name` = 'spells\\Canon_Impact_Dust.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6485 spells\spell_2h_pitchfork_a_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6485;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6485,
  `name` = 'Pitchfork',
  `file_name` = 'spells\\spell_2h_pitchfork_a_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6487 spells\corrosivesandbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6487;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6487,
  `name` = 'Dragon Sand Breath',
  `file_name` = 'spells\\corrosivesandbreath.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6489 world\expansion02\doodads\wintertauren\wt_sled_02packed.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6489;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6489,
  `name` = 'Pack Sled',
  `file_name` = 'world\\expansion02\\doodads\\wintertauren\\wt_sled_02packed.mdx',
  `area_effect_size` = 0.4,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6494 spells\xplosion_lightning_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6494;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6494,
  `name` = 'Xplosion Lightning Impact',
  `file_name` = 'spells\\xplosion_lightning_impact.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6504 spells\fireforceshield_blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6504;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6504,
  `name` = 'Fire Force Shield Blue State',
  `file_name` = 'spells\\fireforceshield_blue.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6509 world\expansion03\doodads\twilighthammer\magicaldevices\twilightshammer_magicaldevice_04fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6509;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6509,
  `name` = 'Twilight Hammer Device: Fire',
  `file_name` = 'world\\expansion03\\doodads\\twilighthammer\\magicaldevices\\twilightshammer_magicaldevice_04fire.mdx',
  `area_effect_size` = 1.4,
  `scale` = 1.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6512 spells\Bubble_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6512;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6512,
  `name` = 'Missile: Bubble',
  `file_name` = 'spells\\Bubble_Spell.mdx',
  `area_effect_size` = 1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6513 world\blackrockv2\passivedoodads\blackrockv2_chains04.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6513;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6513,
  `name` = 'Blackrock Hook',
  `file_name` = 'world\\blackrockv2\\passivedoodads\\blackrockv2_chains04.mdx',
  `area_effect_size` = 1.1,
  `scale` = 1.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6526 Spells\EnslaveDemon_Impact_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6526;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6526,
  `name` = 'Enslave Demon Impact Chest',
  `file_name` = 'Spells\\EnslaveDemon_Impact_Chest.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6529 world\generic\nightelf\passive doodads\lanterns\nightelflantern01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6529;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6529,
  `name` = 'Night Elf Lantern',
  `file_name` = 'world\\generic\\nightelf\\passive doodads\\lanterns\\nightelflantern01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6530 spells\challengingshout_cast_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6530;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6530,
  `name` = 'ChallengingShout Cast Base (Medium)',
  `file_name` = 'spells\\challengingshout_cast_base.mdx',
  `area_effect_size` = 4,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6545 Spells\EnslaveDemon_Impact_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6545;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6545,
  `name` = 'Enslave Demon Impact Chest',
  `file_name` = 'Spells\\EnslaveDemon_Impact_Chest.mdx',
  `area_effect_size` = 0,
  `scale` = 1.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6548 world\expansion03\doodads\worgen\items\worgen_bedladder.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6548;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6548,
  `name` = 'Wooden Ladder (Max Scale 1.0)',
  `file_name` = 'world\\expansion03\\doodads\\worgen\\items\\worgen_bedladder.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 1;

-- 6564 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6564;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6564,
  `name` = 'Earth Burrow Cast V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6569 world\generic\human\passive doodads\animalheads\stuffedbear.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6569;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6569,
  `name` = 'Stuffed Bear',
  `file_name` = 'world\\generic\\human\\passive doodads\\animalheads\\stuffedbear.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6588 spells\shaman_lavaburst_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6588;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6588,
  `name` = 'Lava Burst Missile',
  `file_name` = 'spells\\shaman_lavaburst_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6590 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6590;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6590,
  `name` = 'Rain Of Fire Spawn',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6591 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6591;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6591,
  `name` = 'Rain Of Fire Spawn',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6592 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6592;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6592,
  `name` = 'Rain Of Fire Spawn',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 0.15,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6593 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6593;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6593,
  `name` = 'Rain Of Fire Spawn',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6594 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6594;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6594,
  `name` = 'Rain Of Fire Spawn ',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6599 Spells\Fire_Cast_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6599;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6599,
  `name` = 'Fire Cast Hand',
  `file_name` = 'Spells\\Fire_Cast_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6600 spells\shaman_lavaburst_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6600;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6600,
  `name` = 'Lava Burst Missile',
  `file_name` = 'spells\\shaman_lavaburst_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6602 spells\shaman_lavaburst_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6602;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6602,
  `name` = 'Lava Burst Missile',
  `file_name` = 'spells\\shaman_lavaburst_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.8,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6603 spells\Warrior_ShockWave_NoPulse.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6603;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6603,
  `name` = 'Shockwave Area No Pulse',
  `file_name` = 'spells\\Warrior_ShockWave_NoPulse.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 10;

-- 6622 spells\SandVortex_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6622;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6622,
  `name` = 'Sand Vortex Base',
  `file_name` = 'spells\\SandVortex_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6629 Spells\Titanium_WeaponChain_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6629;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6629,
  `name` = 'Titanium Weapon Chain',
  `file_name` = 'Spells\\Titanium_WeaponChain_01.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6641 Spells\Twilight_Immolate_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6641;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6641,
  `name` = 'Twilight Immolate State Base',
  `file_name` = 'Spells\\Twilight_Immolate_State_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 6642 Spells\Twilight_Immolate_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6642;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6642,
  `name` = 'Twilight Immolate State Base',
  `file_name` = 'Spells\\Twilight_Immolate_State_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 6643 spells\banish_chest_blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6643;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6643,
  `name` = 'Banish (Blue)',
  `file_name` = 'spells\\banish_chest_blue.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6650 Spells\Twilight_Fire_ImpactDD_High_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6650;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6650,
  `name` = 'Twilight Fire Impact High Chest',
  `file_name` = 'Spells\\Twilight_Fire_ImpactDD_High_Chest.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6651 world\blackrockv2\passivedoodads\blackrockv2_chains03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6651;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6651,
  `name` = 'Blackrock Chain 03',
  `file_name` = 'world\\blackrockv2\\passivedoodads\\blackrockv2_chains03.mdx',
  `area_effect_size` = 4,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 5;

-- 6652 spells\xplosion_twilight_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6652;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6652,
  `name` = 'Twilight Explosion 5.0',
  `file_name` = 'spells\\xplosion_twilight_impact.mdx',
  `area_effect_size` = 5,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6657 world\generic\passivedoodads\particleemitters\bubblesb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6657;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6657,
  `name` = 'Air Bubbles (B) (2.0)',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\bubblesb.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6660 Spells\CycloneWater_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6660;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6660,
  `name` = 'CycloneWater State',
  `file_name` = 'Spells\\CycloneWater_State.mdx',
  `area_effect_size` = 0,
  `scale` = 6,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6667 Spells\Twilight_Fire_PreCast_High_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6667;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6667,
  `name` = 'Twilight Precast High Hand',
  `file_name` = 'Spells\\Twilight_Fire_PreCast_High_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6669 Spells\Twilight_Fire_PreCast_Uber_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6669;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6669,
  `name` = 'Twilight Precast Uber Hand',
  `file_name` = 'Spells\\Twilight_Fire_PreCast_Uber_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6670 Spells\Twilight_Fire_PreCast_Uber_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6670;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6670,
  `name` = 'Twilight Precast Uber Hand',
  `file_name` = 'Spells\\Twilight_Fire_PreCast_Uber_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6671 Spells\Twilight_Fire_PreCast_Uber_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6671;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6671,
  `name` = 'Twilight Precast Uber Hand',
  `file_name` = 'Spells\\Twilight_Fire_PreCast_Uber_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6672 Spells\Twilight_Fire_PreCast_Uber_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6672;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6672,
  `name` = 'Twilight Precast Uber Hand',
  `file_name` = 'Spells\\Twilight_Fire_PreCast_Uber_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6676 spells\LifeBloom_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6676;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6676,
  `name` = 'LifeBloom Impact',
  `file_name` = 'spells\\LifeBloom_Impact.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6683 Spells\Bubble_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6683;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6683,
  `name` = 'NEW Water Bubble Chest State (1.2)',
  `file_name` = 'Spells\\Bubble_Spell.mdx',
  `area_effect_size` = 0,
  `scale` = 1.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6686 Spells\Bubble_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6686;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6686,
  `name` = 'NEW Water Bubble Chest State',
  `file_name` = 'Spells\\Bubble_Spell.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6697 spells\cleave_cast_base_purple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6697;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6697,
  `name` = 'Cleave Cast Base Purple',
  `file_name` = 'spells\\cleave_cast_base_purple.mdx',
  `area_effect_size` = 1,
  `scale` = 6,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6698 spells\purpleghost_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6698;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6698,
  `name` = 'Ghost_state (Purple)',
  `file_name` = 'spells\\purpleghost_state.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6705 Spells\Shadow_Form_Precast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6705;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6705,
  `name` = 'Shadow Form New',
  `file_name` = 'Spells\\Shadow_Form_Precast.mdx',
  `area_effect_size` = 0,
  `scale` = 2.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6707 Spells\FireForceShield_Purple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6707;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6707,
  `name` = 'Shield: Fire Force (Purple)',
  `file_name` = 'Spells\\FireForceShield_Purple.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6715 spells\MoonBeamBlue_Impact_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6715;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6715,
  `name` = 'MoonBeam (Blue)',
  `file_name` = 'spells\\MoonBeamBlue_Impact_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6720 spells\Twilight_Fireball_Missile_High.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6720;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6720,
  `name` = 'Twilight Fireball Missile High',
  `file_name` = 'spells\\Twilight_Fireball_Missile_High.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6721 spells\Twilight_Fireball_Missile_High.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6721;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6721,
  `name` = 'Twilight Fireball Missile High',
  `file_name` = 'spells\\Twilight_Fireball_Missile_High.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6722 Spells\Twilight_Fire_ImpactDD_High_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6722;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6722,
  `name` = 'Twilight Fire Impact High Chest',
  `file_name` = 'Spells\\Twilight_Fire_ImpactDD_High_Chest.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6723 spells\xplosion_twilight_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6723;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6723,
  `name` = 'Twilight Explosion',
  `file_name` = 'spells\\xplosion_twilight_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6725 Spells\Twilight_FireBlast_Impact_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6725;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6725,
  `name` = 'Twilight  Fireblast Impact Chest',
  `file_name` = 'Spells\\Twilight_FireBlast_Impact_Chest.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6727 Spells\Eden_Growth.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6727;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6727,
  `name` = 'Eden Growth (1.00)',
  `file_name` = 'Spells\\Eden_Growth.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6734 spells\water_explosion.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6734;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6734,
  `name` = 'Water Explosion',
  `file_name` = 'spells\\water_explosion.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6735 world\generic\passivedoodads\particleemitters\bubblesb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6735;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6735,
  `name` = 'Bubbles (Big)',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\bubblesb.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6741 Spells\Bubble_Drunk.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6741;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6741,
  `name` = 'Bubble Drunk',
  `file_name` = 'Spells\\Bubble_Drunk.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6746 world\expansion02\doodads\ulduar\ul_pyritefuelcelllarge.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6746;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6746,
  `name` = 'Pyrite_Large',
  `file_name` = 'world\\expansion02\\doodads\\ulduar\\ul_pyritefuelcelllarge.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6750 spells\acidliquidbreathred.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6750;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6750,
  `name` = 'Acid Liquid Breath - Red (1.00)',
  `file_name` = 'spells\\acidliquidbreathred.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6752 spells\shaman_lavaburst_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6752;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6752,
  `name` = 'Lava Burst Missile',
  `file_name` = 'spells\\shaman_lavaburst_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6754 spells\WaterLiquidBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6754;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6754,
  `name` = 'Water Breath',
  `file_name` = 'spells\\WaterLiquidBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6755 Spells\LightningStorm_Cloud_State_2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6755;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6755,
  `name` = 'LightningStorm Cloud State V2',
  `file_name` = 'Spells\\LightningStorm_Cloud_State_2.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6756 Spells\LightningStorm_Cloud_State_2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6756;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6756,
  `name` = 'LightningStorm Cloud State V2 ',
  `file_name` = 'Spells\\LightningStorm_Cloud_State_2.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6775 spells\LavaElemental_Impact_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6775;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6775,
  `name` = 'Lava Elemental Impact Base',
  `file_name` = 'spells\\LavaElemental_Impact_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6782 spells\ring_of_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6782;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6782,
  `name` = 'Smoke Ring',
  `file_name` = 'spells\\ring_of_smoke.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6785 Spells\Twilight_Fire_Precast_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6785;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6785,
  `name` = 'Twilight Precast Hand',
  `file_name` = 'Spells\\Twilight_Fire_Precast_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6786 Spells\Twilight_Archimonde_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6786;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6786,
  `name` = 'Twilight Archimonde Fire',
  `file_name` = 'Spells\\Twilight_Archimonde_Fire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6788 Spells\Twilight_HellFire_FirePuff_Caster_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6788;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6788,
  `name` = 'Twilight Hellfire FirePuff Caster Base',
  `file_name` = 'Spells\\Twilight_HellFire_FirePuff_Caster_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6797 world\expansion03\doodads\vashjir\shells\vj_giant_shells01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6797;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6797,
  `name` = 'Spiralung Shell',
  `file_name` = 'world\\expansion03\\doodads\\vashjir\\shells\\vj_giant_shells01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6798 spells\heat_signature.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6798;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6798,
  `name` = 'Heat Signature',
  `file_name` = 'spells\\heat_signature.mdx',
  `area_effect_size` = 0,
  `scale` = 1.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6799 spells\waterliquidbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6799;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6799,
  `name` = 'Water Stream Effect (1.50)',
  `file_name` = 'spells\\waterliquidbreath.mdx',
  `area_effect_size` = 1.5,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6810 spells\magic_impact_chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6810;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6810,
  `name` = 'Magic Impact Chest',
  `file_name` = 'spells\\magic_impact_chest.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6813 Spells\Goo_Flow_StateBlue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6813;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6813,
  `name` = 'Goo Flow State (Blue)',
  `file_name` = 'Spells\\Goo_Flow_StateBlue.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 6819 spells\blackhole_white.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6819;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6819,
  `name` = 'White Black Hole (x5.00)',
  `file_name` = 'spells\\blackhole_white.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6826 world\skillactivated\tradeskillnodes\iron_miningnode_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6826;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6826,
  `name` = 'Azure Iron Ore Missile',
  `file_name` = 'world\\skillactivated\\tradeskillnodes\\iron_miningnode_01.mdx',
  `area_effect_size` = 0.25,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 6827 spells\priest_divinehymn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6827;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6827,
  `name` = 'Divine Hymn Birth Impact Base',
  `file_name` = 'spells\\priest_divinehymn.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6835 Spells\SeepingGaseous_Twilight_Nova.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6835;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6835,
  `name` = 'Seeping Gaseous Twilight Nova',
  `file_name` = 'Spells\\SeepingGaseous_Twilight_Nova.mdx',
  `area_effect_size` = 0,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6837 Spells\Twilight_HellFire_FirePuff_Caster_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6837;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6837,
  `name` = 'Twilight Hellfire FirePuff Caster Base',
  `file_name` = 'Spells\\Twilight_HellFire_FirePuff_Caster_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6838 Spells\Twilight_HellFire_FirePuff_Caster_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6838;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6838,
  `name` = 'Twilight Hellfire FirePuff Caster Base',
  `file_name` = 'Spells\\Twilight_HellFire_FirePuff_Caster_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6839 Spells\Twilight_HellFire_FirePuff_Caster_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6839;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6839,
  `name` = 'Twilight Hellfire FirePuff Caster Base',
  `file_name` = 'Spells\\Twilight_HellFire_FirePuff_Caster_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6863 Spells\Smoke_From_Fire_Fast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6863;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6863,
  `name` = 'Smoke From Fire Fast',
  `file_name` = 'Spells\\Smoke_From_Fire_Fast.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6864 Spells\Smoke_From_Fire_Fast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6864;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6864,
  `name` = 'Smoke From Fire Fast',
  `file_name` = 'Spells\\Smoke_From_Fire_Fast.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6872 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6872;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6872,
  `name` = 'Earth Burrow Cast V2 (Small) ',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6902 Spells\Worgen_Combat_Transform_FX.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6902;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6902,
  `name` = 'Worgen Combat Transform FX',
  `file_name` = 'Spells\\Worgen_Combat_Transform_FX.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6903 Spells\DruidMorph_Aqua_Impact_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6903;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6903,
  `name` = 'DruidMorph Aqua Impact Base',
  `file_name` = 'Spells\\DruidMorph_Aqua_Impact_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6916 spells\fireforceshield_purple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6916;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6916,
  `name` = 'FireForceShield_Purple',
  `file_name` = 'spells\\fireforceshield_purple.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6918 Spells\LightningBolt_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6918;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6918,
  `name` = 'LightningBolt Missile (0.4)',
  `file_name` = 'Spells\\LightningBolt_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6924 spells\twilight_hellfire_firepuff_caster_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6924;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6924,
  `name` = 'Twilight Hellfire FirePuff Caster Base (0.25)',
  `file_name` = 'spells\\twilight_hellfire_firepuff_caster_base.mdx',
  `area_effect_size` = 0.25,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6926 world\generic\human\passive doodads\armor\armorshouldergold.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6926;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6926,
  `name` = 'Armor Chunk (2.00)',
  `file_name` = 'world\\generic\\human\\passive doodads\\armor\\armorshouldergold.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6930 world\khazmodan\ironforge\passivedoodads\hammerquest01\hammerquest01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6930;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6930,
  `name` = 'Pewter Pounder Missile',
  `file_name` = 'world\\khazmodan\\ironforge\\passivedoodads\\hammerquest01\\hammerquest01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6932 spells\twilight_firebeam_state_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6932;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6932,
  `name` = 'Twilight Firebeam State (0.40)',
  `file_name` = 'spells\\twilight_firebeam_state_base.mdx',
  `area_effect_size` = 0.4,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6939 Spells\Cyclone_NoDebris.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6939;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6939,
  `name` = 'Cyclone No Debris',
  `file_name` = 'Spells\\Cyclone_NoDebris.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6944 Spells\Bubble_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6944;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6944,
  `name` = 'NEW Water Bubble Chest State',
  `file_name` = 'Spells\\Bubble_Spell.mdx',
  `area_effect_size` = 0,
  `scale` = 0.15,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6947 spells\ring_of_smoke_fwd.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6947;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6947,
  `name` = 'Smoke Ring (Forward)',
  `file_name` = 'spells\\ring_of_smoke_fwd.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6954 world\expansion03\doodads\lostisles\trees\lostisles_treefire_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6954;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6954,
  `name` = 'Treefire_02',
  `file_name` = 'world\\expansion03\\doodads\\lostisles\\trees\\lostisles_treefire_02.mdx',
  `area_effect_size` = 0.35,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6955 Spells\WindBlast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6955;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6955,
  `name` = 'Wind Blast',
  `file_name` = 'Spells\\WindBlast.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6957 world\expansion01\doodads\generic\naga\crates\na_crate02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6957;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6957,
  `name` = 'Naga Crate',
  `file_name` = 'world\\expansion01\\doodads\\generic\\naga\\crates\\na_crate02.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6960 spells\polearm_2h_trident_naga_b_01green.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6960;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6960,
  `name` = 'Naga Battlemaiden Trident',
  `file_name` = 'spells\\polearm_2h_trident_naga_b_01green.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6961 spells\moonbeamblue_impact_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6961;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6961,
  `name` = 'MoonBeam State Base (Very Small Blue)',
  `file_name` = 'spells\\moonbeamblue_impact_base.mdx',
  `area_effect_size` = 0.1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6973 world\expansion03\doodads\twilighthammer\banners\twilightshammer_bannercat_wall_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6973;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6973,
  `name` = 'Banner, Twilight''s Hammer (Wall)',
  `file_name` = 'world\\expansion03\\doodads\\twilighthammer\\banners\\twilightshammer_bannercat_wall_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6975 spells\Bubble_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6975;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6975,
  `name` = 'Missile: Bubble (0.3)',
  `file_name` = 'spells\\Bubble_Spell.mdx',
  `area_effect_size` = 1,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 6979 spells\fire_smoketrail.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6979;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6979,
  `name` = 'Fire Smoke Trail (0.2)',
  `file_name` = 'spells\\fire_smoketrail.mdx',
  `area_effect_size` = 0.2,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6996 spells\dragonbreath_fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6996;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6996,
  `name` = 'Dragon Breath: Fire (0.50)',
  `file_name` = 'spells\\dragonbreath_fire.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 6998 spells\bloodyexplosionpurple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 6998;
INSERT INTO `spellvisualeffectname` SET
  `id` = 6998,
  `name` = 'Bloody Explosion Purple Impact (4.00)',
  `file_name` = 'spells\\bloodyexplosionpurple.mdx',
  `area_effect_size` = 4,
  `scale` = 4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7001 Spells\Shadowbolt_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7001;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7001,
  `name` = 'Missile: Shadowbolt (0.25)',
  `file_name` = 'Spells\\Shadowbolt_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7002 spells\vj_giantpearl_cage_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7002;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7002,
  `name` = 'Pearl Prison State (small)',
  `file_name` = 'spells\\vj_giantpearl_cage_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7009 spells\xplosion_frost_impact_b.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7009;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7009,
  `name` = 'Frost Flash',
  `file_name` = 'spells\\xplosion_frost_impact_b.mdx',
  `area_effect_size` = 1,
  `scale` = 6,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7013 Spells\Lightning_Cast_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7013;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7013,
  `name` = 'Lightning Cast Hand',
  `file_name` = 'Spells\\Lightning_Cast_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7019 Spells\FireBeam_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7019;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7019,
  `name` = 'Fire Beam State Base',
  `file_name` = 'Spells\\FireBeam_State_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7024 spells\Xplosion_Fire_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7024;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7024,
  `name` = 'Xplosion Fire Impact',
  `file_name` = 'spells\\Xplosion_Fire_Impact.mdx',
  `area_effect_size` = 2,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7026 spells\frostycircle_sand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7026;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7026,
  `name` = 'FrostyCircle_Sand',
  `file_name` = 'spells\\frostycircle_sand.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7028 spells\Nuke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7028;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7028,
  `name` = 'Nuke (DND)',
  `file_name` = 'spells\\Nuke.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7030 spells\Meteor_Ball_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7030;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7030,
  `name` = 'Missile: Meteor',
  `file_name` = 'spells\\Meteor_Ball_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.55,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7031 Spells\Ice_Precast_High_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7031;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7031,
  `name` = 'Ice Precast High Hand',
  `file_name` = 'Spells\\Ice_Precast_High_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7034 spells\archimonde_fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7034;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7034,
  `name` = 'Archimonde Fire',
  `file_name` = 'spells\\archimonde_fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7036 spells\polearm_2h_trident_naga_b_01green.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7036;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7036,
  `name` = 'Naga Battlemaiden Trident (Missile)',
  `file_name` = 'spells\\polearm_2h_trident_naga_b_01green.mdx',
  `area_effect_size` = 1,
  `scale` = 1.8,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7040 World\BlackrockV2\PassiveDoodads\BlackrockV2_DarkIronBomb_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7040;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7040,
  `name` = 'Dark Iron Bomb',
  `file_name` = 'World\\BlackrockV2\\PassiveDoodads\\BlackrockV2_DarkIronBomb_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7045 Spells\Smoke_From_Fire_Fast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7045;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7045,
  `name` = 'Smoke From Fire Fast',
  `file_name` = 'Spells\\Smoke_From_Fire_Fast.mdx',
  `area_effect_size` = 0,
  `scale` = 1.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7067 spells\underwater_xplosion_1.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7067;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7067,
  `name` = 'Underwater Explosion',
  `file_name` = 'spells\\underwater_xplosion_1.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7079 Spells\Lightning_PreCast_Low_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7079;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7079,
  `name` = 'Lightning PreCast Low Hand',
  `file_name` = 'Spells\\Lightning_PreCast_Low_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7088 World\Generic\Gnome\Passive Doodads\GnomeMachine\GnomeMachine04.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7088;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7088,
  `name` = 'Gnomemachine04',
  `file_name` = 'World\\Generic\\Gnome\\Passive Doodads\\GnomeMachine\\GnomeMachine04.mdx',
  `area_effect_size` = 0,
  `scale` = 0.12,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7094 Spells\IntimidatingShout_Cast_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7094;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7094,
  `name` = 'IntimidatingShout Cast Base',
  `file_name` = 'Spells\\IntimidatingShout_Cast_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7100 spells\dragonbreath_shadow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7100;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7100,
  `name` = 'Twilight Breath',
  `file_name` = 'spells\\dragonbreath_shadow.mdx',
  `area_effect_size` = 3,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7102 Spells\ArcaneForceShield_Green.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7102;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7102,
  `name` = 'Force Shield Arcane (Green)',
  `file_name` = 'Spells\\ArcaneForceShield_Green.mdx',
  `area_effect_size` = 0,
  `scale` = 1.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7106 World\Azeroth\BurningSteppes\PassiveDoodads\CliffRocks\BurningSteppsCliffRock03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7106;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7106,
  `name` = 'Burning Stepps Cliff Rock 03',
  `file_name` = 'World\\Azeroth\\BurningSteppes\\PassiveDoodads\\CliffRocks\\BurningSteppsCliffRock03.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7109 spells\DragonBreath_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7109;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7109,
  `name` = 'Dragon Breath Fire (New)',
  `file_name` = 'spells\\DragonBreath_Fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7117 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7117;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7117,
  `name` = 'Earth Burrow Cast V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7120 spells\hobostick.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7120;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7120,
  `name` = 'Westfall 4.x - Hobo Stick Visual',
  `file_name` = 'spells\\hobostick.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7143 Spells\CatMark_Red.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7143;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7143,
  `name` = 'Cat Mark State (Red)',
  `file_name` = 'Spells\\CatMark_Red.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7165 Spells\Orange_Gas_Plague_Cloud_L2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7165;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7165,
  `name` = 'Orange Gas Plague Cloud L2',
  `file_name` = 'Spells\\Orange_Gas_Plague_Cloud_L2.mdx',
  `area_effect_size` = 1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7166 world\generic\orc\passive doodads\tailoring\clothes\orchangingshirt01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7166;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7166,
  `name` = 'Orc Shirt',
  `file_name` = 'world\\generic\\orc\\passive doodads\\tailoring\\clothes\\orchangingshirt01.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7175 Spells\Goo_Splash_StateBlue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7175;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7175,
  `name` = 'Goo Splash State (Blue)',
  `file_name` = 'Spells\\Goo_Splash_StateBlue.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7194 spells\Banish_Chest_Dark.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7194;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7194,
  `name` = 'Banish (Dark)',
  `file_name` = 'spells\\Banish_Chest_Dark.mdx',
  `area_effect_size` = 1,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7197 Spells\Impact_Dark.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7197;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7197,
  `name` = 'Impact Dark',
  `file_name` = 'Spells\\Impact_Dark.mdx',
  `area_effect_size` = 0,
  `scale` = 18,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 20;

-- 7198 World\Generic\Human\Passive Doodads\Anchor\DeadMineAnchor.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7198;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7198,
  `name` = 'Anchor',
  `file_name` = 'World\\Generic\\Human\\Passive Doodads\\Anchor\\DeadMineAnchor.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.001,
  `max_allowed_scale` = 100;

-- 7204 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7204;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7204,
  `name` = 'Burrow Earth Brown V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7205 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7205;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7205,
  `name` = 'Burrow Earth Brown V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7210 item\objectcomponents\ammo\arrowflight_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7210;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7210,
  `name` = 'Arrow (Basic)',
  `file_name` = 'item\\objectcomponents\\ammo\\arrowflight_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7212 world\generic\passivedoodads\particleemitters\bubblesb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7212;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7212,
  `name` = 'Air Bubbles (B) ',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\bubblesb.mdx',
  `area_effect_size` = 2,
  `scale` = 10,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7213 world\generic\passivedoodads\weapons\wand_jeweled_b_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7213;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7213,
  `name` = 'Jeweled Wand',
  `file_name` = 'world\\generic\\passivedoodads\\weapons\\wand_jeweled_b_02.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7214 spells\vj_giantpearl_cage_spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7214;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7214,
  `name` = 'Pearl Prison State',
  `file_name` = 'spells\\vj_giantpearl_cage_spell.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7216 world\generic\goblin\passivedoodads\lostisles\goblin_crate_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7216;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7216,
  `name` = 'Goblin Metal Crate',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\lostisles\\goblin_crate_02.mdx',
  `area_effect_size` = 0.8,
  `scale` = 0.8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7223 spells\strike_impact_chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7223;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7223,
  `name` = 'Strike Impact',
  `file_name` = 'spells\\strike_impact_chest.mdx',
  `area_effect_size` = 0.6,
  `scale` = 0.6,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7226 world\generic\goblin\passivedoodads\goblinmachinery\goblinweathervane.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7226;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7226,
  `name` = 'Goblin Weather Vane',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\goblinmachinery\\goblinweathervane.mdx',
  `area_effect_size` = 0.3,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7228 Spells\Twilight_Immolate_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7228;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7228,
  `name` = 'Immolate State Base (Twilight)',
  `file_name` = 'Spells\\Twilight_Immolate_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7239 world\generic\orc\passive doodads\barrelsandcrates\orccrate07.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7239;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7239,
  `name` = 'Horde Crate',
  `file_name` = 'world\\generic\\orc\\passive doodads\\barrelsandcrates\\orccrate07.mdx',
  `area_effect_size` = 0.47,
  `scale` = 0.47,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7248 world\generic\pvp\fires\lowpolyfireanim.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7248;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7248,
  `name` = 'Northshire Fire',
  `file_name` = 'world\\generic\\pvp\\fires\\lowpolyfireanim.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7251 spells\DragonBreath_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7251;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7251,
  `name` = 'Dragon Breath Fire',
  `file_name` = 'spells\\DragonBreath_Fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.15,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7257 spells\Xplosion_Dust_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7257;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7257,
  `name` = 'Xplosion Dust',
  `file_name` = 'spells\\Xplosion_Dust_Impact.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7263 Spells\Shadow_Vortex_Precast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7263;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7263,
  `name` = 'Shadow Vortex Precast',
  `file_name` = 'Spells\\Shadow_Vortex_Precast.mdx',
  `area_effect_size` = 0,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7266 spells\goo_splash_stateyellow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7266;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7266,
  `name` = 'Goo Splash State (Yellow)',
  `file_name` = 'spells\\goo_splash_stateyellow.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7275 world\expansion03\doodads\generic\spyglass.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7275;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7275,
  `name` = 'Redridge 4.x - Use Spyglass (Orc Male Only)',
  `file_name` = 'world\\expansion03\\doodads\\generic\\spyglass.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7276 world\expansion03\doodads\generic\spyglass.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7276;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7276,
  `name` = 'Redridge 4.x - Use Spyglass (Human Male Only)',
  `file_name` = 'world\\expansion03\\doodads\\generic\\spyglass.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7281 Spells\Shadow_Vortex_2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7281;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7281,
  `name` = 'Shadow Vortex 2',
  `file_name` = 'Spells\\Shadow_Vortex_2.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7286 world\azeroth\elwynn\passivedoodads\tree\elwynnlog02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7286;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7286,
  `name` = 'Log',
  `file_name` = 'world\\azeroth\\elwynn\\passivedoodads\\tree\\elwynnlog02.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7296 World\Expansion03\Doodads\Deepholm\Mushrooms\Deepholm_SkinnyShroomGroup06.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7296;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7296,
  `name` = 'Trogg Mushrooms',
  `file_name` = 'World\\Expansion03\\Doodads\\Deepholm\\Mushrooms\\Deepholm_SkinnyShroomGroup06.mdx',
  `area_effect_size` = 0,
  `scale` = 0.15,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7305 Spells\SinisterStrike_Impact_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7305;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7305,
  `name` = 'Sinister Strike Impact Chest',
  `file_name` = 'Spells\\SinisterStrike_Impact_Chest.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7315 Spells\Goo_Flow_StateFire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7315;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7315,
  `name` = 'Goo Flow State (Fire)',
  `file_name` = 'Spells\\Goo_Flow_StateFire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7324 World\Expansion02\Doodads\Icecrown\Lab Items\Icecrown_LabBottle_03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7324;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7324,
  `name` = 'Orange Bottle v2 (Potion) ',
  `file_name` = 'World\\Expansion02\\Doodads\\Icecrown\\Lab Items\\Icecrown_LabBottle_03.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7326 world\kalimdor\stonetalon\passivedoodads\trees\stonetreelog01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7326;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7326,
  `name` = 'Stonetree Log',
  `file_name` = 'world\\kalimdor\\stonetalon\\passivedoodads\\trees\\stonetreelog01.mdx',
  `area_effect_size` = 0.1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7327 world\kalimdor\stonetalon\passivedoodads\trees\stonetreelog02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7327;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7327,
  `name` = 'Stonetree Log Small',
  `file_name` = 'world\\kalimdor\\stonetalon\\passivedoodads\\trees\\stonetreelog02.mdx',
  `area_effect_size` = 0.03,
  `scale` = 0.03,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7330 spells\Meteor_Ball_Shadow_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7330;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7330,
  `name` = 'Missile: Meteor (Shadow)',
  `file_name` = 'spells\\Meteor_Ball_Shadow_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7332 world\generic\human\passive doodads\mops\mop.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7332;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7332,
  `name` = 'Mop',
  `file_name` = 'world\\generic\\human\\passive doodads\\mops\\mop.mdx',
  `area_effect_size` = 0,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7334 world\expansion03\doodads\worgen\items\worgen_luggage_05.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7334;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7334,
  `name` = 'Redridge 4.x - Bravo Company Field Kit Visual',
  `file_name` = 'world\\expansion03\\doodads\\worgen\\items\\worgen_luggage_05.mdx',
  `area_effect_size` = 0,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7343 spells\Xplosion_Dust_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7343;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7343,
  `name` = 'Xplosion Dust',
  `file_name` = 'spells\\Xplosion_Dust_Impact.mdx',
  `area_effect_size` = 0.5,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7349 Spells\Xplosion_Twilight_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7349;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7349,
  `name` = 'Xplosion Twilight Impact',
  `file_name` = 'Spells\\Xplosion_Twilight_Impact.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7354 creature\rowboat_vehicle\rowboat01_vehicle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7354;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7354,
  `name` = 'Rowboat 01 - Vehicle',
  `file_name` = 'creature\\rowboat_vehicle\\rowboat01_vehicle.mdx',
  `area_effect_size` = 0,
  `scale` = 0.6,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7355 Spells\Shadow_Nova_area_noProjection.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7355;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7355,
  `name` = 'Shadow Nova Cast Non Projected',
  `file_name` = 'Spells\\Shadow_Nova_area_noProjection.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7367 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7367;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7367,
  `name` = 'Burrow Earth Brown V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 0,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7368 Spells\Mage_RainOfFire_Spawn.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7368;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7368,
  `name` = 'Rain Of Fire Spawn',
  `file_name` = 'Spells\\Mage_RainOfFire_Spawn.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7379 spells\focused_attacks_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7379;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7379,
  `name` = 'Focused Attacks Impact',
  `file_name` = 'spells\\focused_attacks_impact.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7380 Spells\Shadow_Fissure_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7380;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7380,
  `name` = 'Shadow Fissure Base',
  `file_name` = 'Spells\\Shadow_Fissure_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7381 Spells\Shadow_Fissure_Baseblue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7381;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7381,
  `name` = 'Shadow Fissure Base Blue',
  `file_name` = 'Spells\\Shadow_Fissure_Baseblue.mdx',
  `area_effect_size` = 1,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7390 spells\acidliquidbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7390;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7390,
  `name` = 'Acid Breath (Liquid)',
  `file_name` = 'spells\\acidliquidbreath.mdx',
  `area_effect_size` = 0,
  `scale` = 0.15,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7397 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7397;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7397,
  `name` = 'Earth Burrow Cast V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 1,
  `scale` = 0.15,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7402 Spells\Sunfire_Impact_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7402;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7402,
  `name` = 'Sunfire_Impact_base',
  `file_name` = 'Spells\\Sunfire_Impact_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7408 Spells\BattleShout_Cast_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7408;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7408,
  `name` = 'BattleShout Cast Base',
  `file_name` = 'Spells\\BattleShout_Cast_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7412 spells\OilLiquidBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7412;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7412,
  `name` = 'Oil Breath (Liquid)',
  `file_name` = 'spells\\OilLiquidBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7415 spells\OilLiquidBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7415;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7415,
  `name` = 'Oil Breath (Liquid)',
  `file_name` = 'spells\\OilLiquidBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7417 spells\cyclone_caster_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7417;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7417,
  `name` = 'Cyclone Caster',
  `file_name` = 'spells\\cyclone_caster_state.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7418 spells\cyclone_caster_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7418;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7418,
  `name` = 'Cyclone Caster',
  `file_name` = 'spells\\cyclone_caster_state.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7420 Spells\Water_Nova.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7420;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7420,
  `name` = 'Water Nova',
  `file_name` = 'Spells\\Water_Nova.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7425 Spells\Goo_Splash_StateBlack.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7425;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7425,
  `name` = 'Goo Splash State (Black)',
  `file_name` = 'Spells\\Goo_Splash_StateBlack.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7440 world\generic\activedoodads\spellportals\mageportal_ogrimmar.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7440;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7440,
  `name` = 'MagePortal: Orgrimmar (2.00)',
  `file_name` = 'world\\generic\\activedoodads\\spellportals\\mageportal_ogrimmar.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7442 spells\shaman_healing_rain_proj.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7442;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7442,
  `name` = 'Healing Rain Projected',
  `file_name` = 'spells\\shaman_healing_rain_proj.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7448 spells\enchantments\shaman_rock.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7448;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7448,
  `name` = 'Shaman Rock',
  `file_name` = 'spells\\enchantments\\shaman_rock.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7462 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7462;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7462,
  `name` = 'Burrow Earth Brown V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7463 world\lordaeron\aeriepeaks\passivedoodads\bushes\aeriepeaksbush02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7463;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7463,
  `name` = 'AeriePeaksBush02',
  `file_name` = 'world\\lordaeron\\aeriepeaks\\passivedoodads\\bushes\\aeriepeaksbush02.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7467 Spells\TwilightsHammer_Portal.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7467;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7467,
  `name` = 'Twilights Hammer Portal',
  `file_name` = 'Spells\\TwilightsHammer_Portal.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7469 world\generic\passivedoodads\graystone\graystone02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7469;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7469,
  `name` = 'GrayStone02',
  `file_name` = 'world\\generic\\passivedoodads\\graystone\\graystone02.mdx',
  `area_effect_size` = 1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7475 Spells\ArcaneForceShield_Yellow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7475;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7475,
  `name` = 'Shield: Arcane Force (Yellow)',
  `file_name` = 'Spells\\ArcaneForceShield_Yellow.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7490 spells\shaman_lavaburst_green_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7490;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7490,
  `name` = 'Lava Burst Missile (Green) (Copy)',
  `file_name` = 'spells\\shaman_lavaburst_green_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7491 spells\warlock_soul_burn_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7491;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7491,
  `name` = 'Soul Burn Impact',
  `file_name` = 'spells\\warlock_soul_burn_impact.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7509 spells\steam.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7509;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7509,
  `name` = 'Steam Cloud',
  `file_name` = 'spells\\steam.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7511 world\generic\passivedoodads\babies\baby_hu.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7511;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7511,
  `name` = 'Human Baby',
  `file_name` = 'world\\generic\\passivedoodads\\babies\\baby_hu.mdx',
  `area_effect_size` = 0,
  `scale` = 0.7,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7512 world\expansion03\doodads\gilneas\bushes\gilneas_corn_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7512;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7512,
  `name` = 'Corn',
  `file_name` = 'world\\expansion03\\doodads\\gilneas\\bushes\\gilneas_corn_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7513 world\generic\passivedoodads\fruits\fruit_apple_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7513;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7513,
  `name` = 'Apple',
  `file_name` = 'world\\generic\\passivedoodads\\fruits\\fruit_apple_02.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7515 particles\lootfx.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7515;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7515,
  `name` = 'Loot FX',
  `file_name` = 'particles\\lootfx.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7521 SPELLS\DeathKnight_Ghoul_Explode.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7521;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7521,
  `name` = 'Ghoul Explode',
  `file_name` = 'SPELLS\\DeathKnight_Ghoul_Explode.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7522 Spells\Druid_Stampeding_Roar_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7522;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7522,
  `name` = 'Druid Stampeding Roar',
  `file_name` = 'Spells\\Druid_Stampeding_Roar_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7530 world\generic\goblin\passivedoodads\flare\goblin_horde_flare_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7530;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7530,
  `name` = 'Goblin Flare (Orange Smoke)',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\flare\\goblin_horde_flare_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7552 spells\shaman_unleash_frost_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7552;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7552,
  `name` = 'Unleash Frost Impact',
  `file_name` = 'spells\\shaman_unleash_frost_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7553 spells\shaman_unleash_frost.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7553;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7553,
  `name` = 'Unleash Frost Base State',
  `file_name` = 'spells\\shaman_unleash_frost.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7554 spells\shaman_unleash_flame_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7554;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7554,
  `name` = 'Unleash Flame Impact Chest',
  `file_name` = 'spells\\shaman_unleash_flame_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7570 World\Expansion02\Doodads\HowlingFjord\FireFX\BurntGround01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7570;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7570,
  `name` = 'Fire: Ground ',
  `file_name` = 'World\\Expansion02\\Doodads\\HowlingFjord\\FireFX\\BurntGround01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7575 spells\lightingbeam_state_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7575;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7575,
  `name` = 'Lightning Beam State Base',
  `file_name` = 'spells\\lightingbeam_state_base.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7579 Spells\BloodyExplosionGreen.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7579;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7579,
  `name` = 'Bloody Explosion Green Impact',
  `file_name` = 'Spells\\BloodyExplosionGreen.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7584 world\generic\orc\passive doodads\barrelsandcrates\orccrate09.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7584;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7584,
  `name` = 'Silverpine 4.x - Orc Crate',
  `file_name` = 'world\\generic\\orc\\passive doodads\\barrelsandcrates\\orccrate09.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7593 spells\windblast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7593;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7593,
  `name` = 'Wind Blast',
  `file_name` = 'spells\\windblast.mdx',
  `area_effect_size` = 2,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7603 spells\OilLiquidBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7603;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7603,
  `name` = 'Oil Breath (Liquid)',
  `file_name` = 'spells\\OilLiquidBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7605 spells\corrosivesandbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7605;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7605,
  `name` = 'Dragon Sand Breath',
  `file_name` = 'spells\\corrosivesandbreath.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7606 Spells\Cyclone_NoDebris.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7606;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7606,
  `name` = 'Cyclone No Debris',
  `file_name` = 'Spells\\Cyclone_NoDebris.mdx',
  `area_effect_size` = 1,
  `scale` = 0.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7609 spells\earthshield_state_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7609;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7609,
  `name` = 'Earth Shield State',
  `file_name` = 'spells\\earthshield_state_base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7612 Spells\ArcaneBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7612;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7612,
  `name` = 'Arcane Breath',
  `file_name` = 'Spells\\ArcaneBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7613 spells\strike_impact_chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7613;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7613,
  `name` = 'Strike Impact Chest',
  `file_name` = 'spells\\strike_impact_chest.mdx',
  `area_effect_size` = 0.6,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7618 spells\fel_archimonde_fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7618;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7618,
  `name` = 'Fel Flame Patch',
  `file_name` = 'spells\\fel_archimonde_fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.05,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7624 world\generic\passivedoodads\weapons\mace_northrend_b_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7624;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7624,
  `name` = 'Missile: Dreadmaul',
  `file_name` = 'world\\generic\\passivedoodads\\weapons\\mace_northrend_b_02.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7631 world\expansion02\doodads\crystalsongforest\sparkles\crystalsong_glow01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7631;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7631,
  `name` = 'Crystalsong Glow',
  `file_name` = 'world\\expansion02\\doodads\\crystalsongforest\\sparkles\\crystalsong_glow01.mdx',
  `area_effect_size` = 1.25,
  `scale` = 1.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7641 Spells\Lightning_Cast_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7641;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7641,
  `name` = 'Lightning Cast Hand',
  `file_name` = 'Spells\\Lightning_Cast_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7644 Spells\Warrior_Gushing_Wound.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7644;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7644,
  `name` = 'Gushing Wound',
  `file_name` = 'Spells\\Warrior_Gushing_Wound.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7645 Spells\Goo_Flow_StateRed.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7645;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7645,
  `name` = 'Goo Flow State (Red)',
  `file_name` = 'Spells\\Goo_Flow_StateRed.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7651 Spells\Shaman_Unleashedwind_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7651;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7651,
  `name` = 'Unleash Wind',
  `file_name` = 'Spells\\Shaman_Unleashedwind_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7673 spells\shaman_unleashedearth_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7673;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7673,
  `name` = 'Unleash Earth Base Cast',
  `file_name` = 'spells\\shaman_unleashedearth_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7679 world\generic\tauren\passive doodads\rattles\taurenrattle02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7679;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7679,
  `name` = 'Tauren Rattle 02',
  `file_name` = 'world\\generic\\tauren\\passive doodads\\rattles\\taurenrattle02.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7680 world\generic\tauren\passive doodads\taurenwallscrolls\taurenwallscroll02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7680;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7680,
  `name` = 'Tauren Wall Scroll 02',
  `file_name` = 'world\\generic\\tauren\\passive doodads\\taurenwallscrolls\\taurenwallscroll02.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7691 spells\rogue_redirect_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7691;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7691,
  `name` = 'Redirect Impact',
  `file_name` = 'spells\\rogue_redirect_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7696 spells\Archimonde_Blue_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7696;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7696,
  `name` = 'Flame Patch (Blue)',
  `file_name` = 'spells\\Archimonde_Blue_Fire.mdx',
  `area_effect_size` = 1,
  `scale` = 0.05,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7701 Spells\TwilightsHammer_Portal.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7701;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7701,
  `name` = 'Twilights Hammer Portal',
  `file_name` = 'Spells\\TwilightsHammer_Portal.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7702 spells\xplosion_twilight_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7702;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7702,
  `name` = 'Twilight Explosion',
  `file_name` = 'spells\\xplosion_twilight_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7703 world\goober\g_mummytroll.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7703;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7703,
  `name` = 'Troll Mummy',
  `file_name` = 'world\\goober\\g_mummytroll.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0,
  `max_allowed_scale` = 0;

-- 7705 spells\shadow_vortex.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7705;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7705,
  `name` = 'Silverpine 4.x - Dimensional Beam (Visual)',
  `file_name` = 'spells\\shadow_vortex.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7707 Spells\Twilight_Archimonde_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7707;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7707,
  `name` = 'Twilight Archimonde Fire',
  `file_name` = 'Spells\\Twilight_Archimonde_Fire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7716 spells\windblast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7716;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7716,
  `name` = 'Wind Blast',
  `file_name` = 'spells\\windblast.mdx',
  `area_effect_size` = 2,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7717 spells\rogue_vendetta_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7717;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7717,
  `name` = 'Vendetta Impact Chest',
  `file_name` = 'spells\\rogue_vendetta_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7718 world\generic\goblin\passivedoodads\lostisles\goblinbottle_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7718;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7718,
  `name` = 'Object: Goblin Bottle 01',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\lostisles\\goblinbottle_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.8,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7719 world\generic\human\passive doodads\gunshop\gunshopbomb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7719;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7719,
  `name` = 'Object: Gun Shop Bomb',
  `file_name` = 'world\\generic\\human\\passive doodads\\gunshop\\gunshopbomb.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7721 world\expansion02\doodads\generic\inscription\inscription_scroll_rolledblank.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7721;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7721,
  `name` = 'Object: Inscription Scroll Rolled Blank',
  `file_name` = 'world\\expansion02\\doodads\\generic\\inscription\\inscription_scroll_rolledblank.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7741 spells\missile_bomb.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7741;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7741,
  `name` = 'Missile: Bomb',
  `file_name` = 'spells\\missile_bomb.mdx',
  `area_effect_size` = 0,
  `scale` = 0.55,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7744 spells\burrowearth_brown_missile_v2.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7744;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7744,
  `name` = 'Earth Burrow Cast V2',
  `file_name` = 'spells\\burrowearth_brown_missile_v2.mdx',
  `area_effect_size` = 1,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7761 Spells\Priest_PowerWardBarrier.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7761;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7761,
  `name` = 'Power Word: Barrier Base',
  `file_name` = 'Spells\\Priest_PowerWardBarrier.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7766 world\goober\g_fireworklauncher02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7766;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7766,
  `name` = 'Fireworks Launcher 02',
  `file_name` = 'world\\goober\\g_fireworklauncher02.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7767 world\generic\goblin\passivedoodads\lostisles\goblin_crate_05.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7767;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7767,
  `name` = 'Object: Goblin Crate 05',
  `file_name` = 'world\\generic\\goblin\\passivedoodads\\lostisles\\goblin_crate_05.mdx',
  `area_effect_size` = 0,
  `scale` = 0.33,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7785 Spells\DragonBreath_Shadow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7785;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7785,
  `name` = 'Shadow Breath',
  `file_name` = 'Spells\\DragonBreath_Shadow.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7786 Spells\DragonBreath_Shadow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7786;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7786,
  `name` = 'Shadow Breath',
  `file_name` = 'Spells\\DragonBreath_Shadow.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7807 spells\mage_timewarp_precast_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7807;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7807,
  `name` = 'Time Warp Precast',
  `file_name` = 'spells\\mage_timewarp_precast_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7810 Spells\Cyclone_NoDebris.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7810;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7810,
  `name` = 'Cyclone No Debris',
  `file_name` = 'Spells\\Cyclone_NoDebris.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7821 spells\Smoke_Dark_Slow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7821;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7821,
  `name` = 'Smoke, Dark (Slow)',
  `file_name` = 'spells\\Smoke_Dark_Slow.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7827 world\expansion03\doodads\dragonmaw\banners\dragonmaw_banner01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7827;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7827,
  `name` = 'Dragonmaw Banner',
  `file_name` = 'world\\expansion03\\doodads\\dragonmaw\\banners\\dragonmaw_banner01.mdx',
  `area_effect_size` = 0.3,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7833 world\expansion03\doodads\wildhammer\banner\wildhammer_banner_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7833;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7833,
  `name` = 'Wildhammer Banner',
  `file_name` = 'world\\expansion03\\doodads\\wildhammer\\banner\\wildhammer_banner_01.mdx',
  `area_effect_size` = 0.75,
  `scale` = 0.75,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7835 Spells\FrostyCircle_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7835;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7835,
  `name` = 'FrostyCircle Fire',
  `file_name` = 'Spells\\FrostyCircle_Fire.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7857 spells\abyssal_coral_lamp_lightning.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7857;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7857,
  `name` = 'Abyssal Coral Lightning',
  `file_name` = 'spells\\abyssal_coral_lamp_lightning.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7858 Spells\Shadow_Vol_Fog.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7858;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7858,
  `name` = 'Shadow Vol Fog',
  `file_name` = 'Spells\\Shadow_Vol_Fog.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7881 Spells\CallLightning_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7881;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7881,
  `name` = 'CallLightning Impact',
  `file_name` = 'Spells\\CallLightning_Impact.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7886 creature\greaterslime\greaterslimemercury.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7886;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7886,
  `name` = 'Mercury Slime',
  `file_name` = 'creature\\greaterslime\\greaterslimemercury.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0,
  `max_allowed_scale` = 0;

-- 7887 world\expansion03\doodads\deepholm\mercurypools\deepholm_mercurydrip01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7887;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7887,
  `name` = 'Mercury Puddle',
  `file_name` = 'world\\expansion03\\doodads\\deepholm\\mercurypools\\deepholm_mercurydrip01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7889 interface\buttons\talktomered.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7889;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7889,
  `name` = 'TalkToMeRed',
  `file_name` = 'interface\\buttons\\talktomered.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 1,
  `max_allowed_scale` = 10;

-- 7896 world\expansion03\doodads\worgen\items\worgen_wheelbarrow01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7896;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7896,
  `name` = 'Wheelbarrow',
  `file_name` = 'world\\expansion03\\doodads\\worgen\\items\\worgen_wheelbarrow01.mdx',
  `area_effect_size` = 0.65,
  `scale` = 0.65,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7911 World\Generic\Human\Passive Doodads\Buckets\Bucket.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7911;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7911,
  `name` = 'Bucket',
  `file_name` = 'World\\Generic\\Human\\Passive Doodads\\Buckets\\Bucket.mdx',
  `area_effect_size` = 1,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7923 Spells\IntimidatingShout_Cast_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7923;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7923,
  `name` = 'IntimidatingShout Cast Base',
  `file_name` = 'Spells\\IntimidatingShout_Cast_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7925 Spells\Cleave_Impact_Chest.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7925;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7925,
  `name` = 'Cleave Impact Chest',
  `file_name` = 'Spells\\Cleave_Impact_Chest.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7928 spells\priest_chakra_blue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7928;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7928,
  `name` = 'Chakra - Prayer of Healing State Effect',
  `file_name` = 'spells\\priest_chakra_blue.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7931 Spells\BloodyExplosion.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7931;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7931,
  `name` = 'BloodyExplosion (0.25)',
  `file_name` = 'Spells\\BloodyExplosion.mdx',
  `area_effect_size` = 1,
  `scale` = 0.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7932 world\generic\activedoodads\spellportals\mageportal_exodar.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7932;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7932,
  `name` = 'MagePortal: Exodar (1.00)',
  `file_name` = 'world\\generic\\activedoodads\\spellportals\\mageportal_exodar.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7936 spells\Meteor_Ball_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7936;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7936,
  `name` = 'Missile: Meteor',
  `file_name` = 'spells\\Meteor_Ball_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7939 Spells\Priest_PowerInfusion.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7939;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7939,
  `name` = 'Power Infusion',
  `file_name` = 'Spells\\Priest_PowerInfusion.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7944 spells\catmark_orange.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7944;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7944,
  `name` = 'Cat Mark State (Orange)',
  `file_name` = 'spells\\catmark_orange.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7952 world\environment\doodad\generaldoodads\steamclouds\generic_steam_cloud_deepholm.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7952;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7952,
  `name` = 'Steam Cloud (Deepholm)',
  `file_name` = 'world\\environment\\doodad\\generaldoodads\\steamclouds\\generic_steam_cloud_deepholm.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7954 creature\spells\goo_splash_statefire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7954;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7954,
  `name` = 'Goo Splash State (Fire)',
  `file_name` = 'creature\\spells\\goo_splash_statefire.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7955 world\generic\human\passive doodads\spidereggsground\cavekoboldspidereggsground.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7955;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7955,
  `name` = 'Cave Kobold Spider Egg [Min size 1]',
  `file_name` = 'world\\generic\\human\\passive doodads\\spidereggsground\\cavekoboldspidereggsground.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 1,
  `max_allowed_scale` = 10;

-- 7962 Spells\Shaman_Unleashedwind_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7962;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7962,
  `name` = 'Unleash Wind',
  `file_name` = 'Spells\\Shaman_Unleashedwind_01.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 7964 Spells\DeathKnight_FrozenRuneWeapon_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7964;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7964,
  `name` = 'Frozen Rune Weapon State',
  `file_name` = 'Spells\\DeathKnight_FrozenRuneWeapon_State.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7969 spells\webspin.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7969;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7969,
  `name` = 'Web Spin',
  `file_name` = 'spells\\webspin.mdx',
  `area_effect_size` = 1,
  `scale` = 0.65,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 7980 world\expansion03\doodads\uldum\blowingsand\uldum_blowing_sand_particle_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7980;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7980,
  `name` = 'Uldum - Blowing Sand Particle',
  `file_name` = 'world\\expansion03\\doodads\\uldum\\blowingsand\\uldum_blowing_sand_particle_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7981 world\expansion03\doodads\uldum\blowingsand\uldum_blowing_sand_particle_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7981;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7981,
  `name` = 'Uldum - Blowing Sand Particle (0.1)',
  `file_name` = 'world\\expansion03\\doodads\\uldum\\blowingsand\\uldum_blowing_sand_particle_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7984 world\goober\g_scourgerunecirclecrystal.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7984;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7984,
  `name` = 'Scourge Ground Rune Purple',
  `file_name` = 'world\\goober\\g_scourgerunecirclecrystal.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7987 spells\SlimeLesser_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7987;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7987,
  `name` = 'Missile: SlimeLesser',
  `file_name` = 'spells\\SlimeLesser_Missile.mdx',
  `area_effect_size` = 0,
  `scale` = 0.35,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 7990 world\expansion03\doodads\generic\metal_ring_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 7990;
INSERT INTO `spellvisualeffectname` SET
  `id` = 7990,
  `name` = 'Metal Ring',
  `file_name` = 'world\\expansion03\\doodads\\generic\\metal_ring_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8005 Spells\Ice_Precast_High_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8005;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8005,
  `name` = 'Ice Precast High Hand',
  `file_name` = 'Spells\\Ice_Precast_High_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8009 World\Expansion03\Doodads\Skywall\Skywall_Wind_DraftEffect_03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8009;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8009,
  `name` = 'Skywall Wind Draft Effect 03',
  `file_name` = 'World\\Expansion03\\Doodads\\Skywall\\Skywall_Wind_DraftEffect_03.mdx',
  `area_effect_size` = 0,
  `scale` = 2.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8010 spells\Icecrown_LabBottle_02_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8010;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8010,
  `name` = 'Bottle: Fire',
  `file_name` = 'spells\\Icecrown_LabBottle_02_Spell.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8012 creature\spells\goo_splash_statefire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8012;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8012,
  `name` = 'Goo Splash State (Fire) ',
  `file_name` = 'creature\\spells\\goo_splash_statefire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8015 Spells\MiningPick_SpellObject.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8015;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8015,
  `name` = 'Mining Pick',
  `file_name` = 'Spells\\MiningPick_SpellObject.mdx',
  `area_effect_size` = 1.5,
  `scale` = 1.25,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8017 spells\mage_curtainoffrost_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8017;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8017,
  `name` = 'Curtain of Frost Impact',
  `file_name` = 'spells\\mage_curtainoffrost_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8018 Spells\Xplosion_Frost_Impact_B.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8018;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8018,
  `name` = 'Xplosion_Frost_Impact - B',
  `file_name` = 'Spells\\Xplosion_Frost_Impact_B.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8019 Spells\Cyclone_Caster_State.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8019;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8019,
  `name` = 'Cyclone - Wind - Blue',
  `file_name` = 'Spells\\Cyclone_Caster_State.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8027 Spells\Cleave_Cast_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8027;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8027,
  `name` = 'Cleave Cast Base',
  `file_name` = 'Spells\\Cleave_Cast_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8034 world\kalimdor\dragoncave\passivedoodads\blackdragoneggs\blackdragonegg_large_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8034;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8034,
  `name` = 'Black Dragon Egg',
  `file_name` = 'world\\kalimdor\\dragoncave\\passivedoodads\\blackdragoneggs\\blackdragonegg_large_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8038 spells\paladin_lightofdawn_coneimpact_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8038;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8038,
  `name` = 'Light of Dawn cast',
  `file_name` = 'spells\\paladin_lightofdawn_coneimpact_01.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8044 spells\twilight_fire_precast_hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8044;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8044,
  `name` = 'Twilight Fire Precast Hand',
  `file_name` = 'spells\\twilight_fire_precast_hand.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8048 spells\abyssal_coral_lamp_lightning.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8048;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8048,
  `name` = 'Abyssal Coral Lightning',
  `file_name` = 'spells\\abyssal_coral_lamp_lightning.mdx',
  `area_effect_size` = 0.1,
  `scale` = 0.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8049 spells\twilight_fire_precast_uber_hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8049;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8049,
  `name` = 'Twilight Fire Precast Uber Hand',
  `file_name` = 'spells\\twilight_fire_precast_uber_hand.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8057 Spells\Priest_Shadowyapparition_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8057;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8057,
  `name` = 'Priest Shadowy Apparition',
  `file_name` = 'Spells\\Priest_Shadowyapparition_01.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8063 spells\frostycircle_nature.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8063;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8063,
  `name` = 'FrostyCircle_Nature',
  `file_name` = 'spells\\frostycircle_nature.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8070 creature\mage_flameorb\mage_flameorb_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8070;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8070,
  `name` = 'Frostfire Orb',
  `file_name` = 'creature\\mage_flameorb\\mage_flameorb_02.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8072 world\generic\passivedoodads\particleemitters\aurapurpleverytall.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8072;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8072,
  `name` = 'Aura Purple Very Tall',
  `file_name` = 'world\\generic\\passivedoodads\\particleemitters\\aurapurpleverytall.mdx',
  `area_effect_size` = 0,
  `scale` = 1.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8079 World\Generic\Human\Passive Doodads\Fog\SFX_Fog_Nasty_Purple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8079;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8079,
  `name` = 'Fog Nasty Purple',
  `file_name` = 'World\\Generic\\Human\\Passive Doodads\\Fog\\SFX_Fog_Nasty_Purple.mdx',
  `area_effect_size` = 0,
  `scale` = 0.075,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8087 world\outland\passivedoodads\rocks\floatingrocksmall02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8087;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8087,
  `name` = 'Floating Rock Small 02',
  `file_name` = 'world\\outland\\passivedoodads\\rocks\\floatingrocksmall02.mdx',
  `area_effect_size` = 0,
  `scale` = 0.05,
  `min_allowed_scale` = 0.05,
  `max_allowed_scale` = 10;

-- 8096 world\azeroth\elwynn\passivedoodads\shovel\shovel.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8096;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8096,
  `name` = 'Hillsbrad 4.x - Shovel Weapon',
  `file_name` = 'world\\azeroth\\elwynn\\passivedoodads\\shovel\\shovel.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8104 World\Lordaeron\Stratholme\PassiveDoodads\FX\StratholmeFireSmokeEmberM.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8104;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8104,
  `name` = 'Stratholme Fire Smoke Ember',
  `file_name` = 'World\\Lordaeron\\Stratholme\\PassiveDoodads\\FX\\StratholmeFireSmokeEmberM.mdx',
  `area_effect_size` = 1,
  `scale` = 0.03,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8105 World\Lordaeron\Stratholme\PassiveDoodads\FX\StratholmeFireSmokeEmberM.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8105;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8105,
  `name` = 'Stratholme Fire Smoke Ember',
  `file_name` = 'World\\Lordaeron\\Stratholme\\PassiveDoodads\\FX\\StratholmeFireSmokeEmberM.mdx',
  `area_effect_size` = 1,
  `scale` = 0.05,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8109 spells\acidliquidbreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8109;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8109,
  `name` = 'Acid Breath (Liquid)',
  `file_name` = 'spells\\acidliquidbreath.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8121 Spells\Goo_Splash_StateBlue.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8121;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8121,
  `name` = 'Goo Splash State (Blue)',
  `file_name` = 'Spells\\Goo_Splash_StateBlue.mdx',
  `area_effect_size` = 0,
  `scale` = 1.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8127 Spells\Smoke_From_Fire_Fast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8127;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8127,
  `name` = 'Smoke From Fire Fast',
  `file_name` = 'Spells\\Smoke_From_Fire_Fast.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8130 spells\shaman_lavaburst_missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8130;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8130,
  `name` = 'Lava Burst Missile',
  `file_name` = 'spells\\shaman_lavaburst_missile.mdx',
  `area_effect_size` = 1,
  `scale` = 8,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8140 Spells\BloodyExplosionBlack.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8140;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8140,
  `name` = 'Bloody Explosion Black',
  `file_name` = 'Spells\\BloodyExplosionBlack.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8143 Spells\Lightning_PreCast_Low_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8143;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8143,
  `name` = 'Lightning PreCast Low Hand',
  `file_name` = 'Spells\\Lightning_PreCast_Low_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 8,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8145 world\expansion03\doodads\pygmy\items\pygmy_warriorhelm.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8145;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8145,
  `name` = 'Pygmy Warrior Helm (Human Size)',
  `file_name` = 'world\\expansion03\\doodads\\pygmy\\items\\pygmy_warriorhelm.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8159 spells\goblin_lightbulb_state.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8159;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8159,
  `name` = 'Goblin Lightbulb (Does Not Scale)',
  `file_name` = 'spells\\goblin_lightbulb_state.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 1,
  `max_allowed_scale` = 10;

-- 8161 spells\acidburn_small_black_wo_bubbles.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8161;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8161,
  `name` = 'Acid Burn Small, Black, No Bubbles',
  `file_name` = 'spells\\acidburn_small_black_wo_bubbles.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8163 spells\rogue_combatreadiness_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8163;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8163,
  `name` = 'Hillsbrad 4.x - Helcular''s Ire State',
  `file_name` = 'spells\\rogue_combatreadiness_01.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8170 spells\smoke_dark_fast.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8170;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8170,
  `name` = 'Smoke, Dark (Fast)',
  `file_name` = 'spells\\smoke_dark_fast.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8173 spells\lavaworm_ashenfire_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8173;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8173,
  `name` = 'Lavaworm Lava Ash',
  `file_name` = 'spells\\lavaworm_ashenfire_01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.4,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8176 Spells\Immolate_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8176;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8176,
  `name` = 'Immolate State',
  `file_name` = 'Spells\\Immolate_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 10;

-- 8177 Spells\BloodLust_State_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8177;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8177,
  `name` = 'BloodLust State Hand',
  `file_name` = 'Spells\\BloodLust_State_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 0.03,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8186 spells\mage_curtainoffrost_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8186;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8186,
  `name` = 'Curtain of Frost Impact',
  `file_name` = 'spells\\mage_curtainoffrost_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 2.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8189 World\Expansion03\Doodads\Vashjir\Sparkles\Vashjir_Sparkles01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8189;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8189,
  `name` = 'Vashjir Sparkles',
  `file_name` = 'World\\Expansion03\\Doodads\\Vashjir\\Sparkles\\Vashjir_Sparkles01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8191 world\expansion01\doodads\generic\bloodelf\instruments\be_lute01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8191;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8191,
  `name` = 'Music Instrument - Lute',
  `file_name` = 'world\\expansion01\\doodads\\generic\\bloodelf\\instruments\\be_lute01.mdx',
  `area_effect_size` = 1.1,
  `scale` = 1.1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8222 spells\frostycircle_nature.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8222;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8222,
  `name` = 'FrostyCircle_Nature',
  `file_name` = 'spells\\frostycircle_nature.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8233 world\generic\ogre\passive doodads\ogrebackpacks\ogrebackpack01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8233;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8233,
  `name` = 'Ogre Backpack 1',
  `file_name` = 'world\\generic\\ogre\\passive doodads\\ogrebackpacks\\ogrebackpack01.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8234 world\generic\ogre\passive doodads\ogrebackpacks\ogrebackpack02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8234;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8234,
  `name` = 'Ogre Backpack 2',
  `file_name` = 'world\\generic\\ogre\\passive doodads\\ogrebackpacks\\ogrebackpack02.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8236 world\expansion01\doodads\generic\bloodelf\food\be_meat01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8236;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8236,
  `name` = 'Steak',
  `file_name` = 'world\\expansion01\\doodads\\generic\\bloodelf\\food\\be_meat01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8237 world\generic\human\passive doodads\meat\meat_07.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8237;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8237,
  `name` = 'Meat 07',
  `file_name` = 'world\\generic\\human\\passive doodads\\meat\\meat_07.mdx',
  `area_effect_size` = 2,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8238 world\generic\passivedoodads\fruits\fruit_melon.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8238;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8238,
  `name` = 'Melon',
  `file_name` = 'world\\generic\\passivedoodads\\fruits\\fruit_melon.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8239 world\expansion03\doodads\uldum\bread\uldum_bread_02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8239;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8239,
  `name` = 'Bread Loaf',
  `file_name` = 'world\\expansion03\\doodads\\uldum\\bread\\uldum_bread_02.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8240 world\expansion03\doodads\uldum\bread\uldum_bread_03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8240;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8240,
  `name` = 'Bread Bun',
  `file_name` = 'world\\expansion03\\doodads\\uldum\\bread\\uldum_bread_03.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8253 world\generic\passivedoodads\eastereggs\easteregg01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8253;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8253,
  `name` = 'Missile: EasterEgg01',
  `file_name` = 'world\\generic\\passivedoodads\\eastereggs\\easteregg01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.7,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8257 World\Generic\Goblin\PassiveDoodads\LostIsles\DivingHelm.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8257;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8257,
  `name` = 'Quest - Diving Helmet',
  `file_name` = 'World\\Generic\\Goblin\\PassiveDoodads\\LostIsles\\DivingHelm.mdx',
  `area_effect_size` = 0,
  `scale` = 1.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8265 creature\spells\goo_splash_statefire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8265;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8265,
  `name` = 'Goo Splash State (Fire)',
  `file_name` = 'creature\\spells\\goo_splash_statefire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8266 World\Generic\Dwarf\Passive Doodads\TavernStuff\AleKegSingle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8266;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8266,
  `name` = 'Keg',
  `file_name` = 'World\\Generic\\Dwarf\\Passive Doodads\\TavernStuff\\AleKegSingle.mdx',
  `area_effect_size` = 0.45,
  `scale` = 0.45,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8289 Spells\Archimonde_Fire.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8289;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8289,
  `name` = 'Blaze',
  `file_name` = 'Spells\\Archimonde_Fire.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8293 spells\onyxia_impact_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8293;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8293,
  `name` = 'Onyxia Impact Base',
  `file_name` = 'spells\\onyxia_impact_base.mdx',
  `area_effect_size` = 1,
  `scale` = 0.4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8308 Spells\Smoke_From_Fire_Slow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8308;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8308,
  `name` = 'Smoke From Fire Slow',
  `file_name` = 'Spells\\Smoke_From_Fire_Slow.mdx',
  `area_effect_size` = 0,
  `scale` = 10,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8309 Spells\Boulder_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8309;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8309,
  `name` = 'Missile: Boulder (0.3)',
  `file_name` = 'Spells\\Boulder_Missile.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8317 spells\warlock_soulswap_missile_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8317;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8317,
  `name` = 'Soul Swap Missile',
  `file_name` = 'spells\\warlock_soulswap_missile_01.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8339 world\generic\orc\passive doodads\barrelsandcrates\orccrate10.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8339;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8339,
  `name` = 'Orc Crate',
  `file_name` = 'world\\generic\\orc\\passive doodads\\barrelsandcrates\\orccrate10.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8342 particles\lootfx.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8342;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8342,
  `name` = 'Loot FX',
  `file_name` = 'particles\\lootfx.mdx',
  `area_effect_size` = 3,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8364 spells\shadowflame_cast_hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8364;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8364,
  `name` = 'ShadowFlame PreCast',
  `file_name` = 'spells\\shadowflame_cast_hand.mdx',
  `area_effect_size` = 0,
  `scale` = 30,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8369 spells\Icecrown_LabBottle_02_Spell.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8369;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8369,
  `name` = 'Bottle: Fire',
  `file_name` = 'spells\\Icecrown_LabBottle_02_Spell.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 100;

-- 8371 World\Expansion01\Doodads\Generic\BloodElf\Bottles\BE_Bottle01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8371;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8371,
  `name` = 'Bottle (Blue Fancy)',
  `file_name` = 'World\\Expansion01\\Doodads\\Generic\\BloodElf\\Bottles\\BE_Bottle01.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8390 Spells\LightningBoltIvus_Missile.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8390;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8390,
  `name` = 'LightningBoltIvus Missile',
  `file_name` = 'Spells\\LightningBoltIvus_Missile.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8403 item\objectcomponents\weapon\misc_1h_book_c_08.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8403;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8403,
  `name` = 'Item - Offhand Book',
  `file_name` = 'item\\objectcomponents\\weapon\\misc_1h_book_c_08.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8409 World\Generic\Dwarf\Passive Doodads\TavernStuff\AleKegSingle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8409;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8409,
  `name` = 'Keg',
  `file_name` = 'World\\Generic\\Dwarf\\Passive Doodads\\TavernStuff\\AleKegSingle.mdx',
  `area_effect_size` = 0.45,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8437 spells\Banish_Chest_Dark.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8437;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8437,
  `name` = 'Banish (Dark)',
  `file_name` = 'spells\\Banish_Chest_Dark.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8442 World\Kalimdor\Tanaris\PassiveDoodads\Goblin\GO_dynamite_Bundle.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8442;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8442,
  `name` = 'Goblin Dynamite Bundle',
  `file_name` = 'World\\Kalimdor\\Tanaris\\PassiveDoodads\\Goblin\\GO_dynamite_Bundle.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8443 World\Expansion02\Doodads\Generic\Inscription\Inscription_QuillPeacock01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8443;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8443,
  `name` = 'Feather Quill',
  `file_name` = 'World\\Expansion02\\Doodads\\Generic\\Inscription\\Inscription_QuillPeacock01.mdx',
  `area_effect_size` = 1,
  `scale` = 0.85,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8444 World\Kalimdor\Tanaris\PassiveDoodads\Goblin\GO_dynamite.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8444;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8444,
  `name` = 'Goblin Dynamite',
  `file_name` = 'World\\Kalimdor\\Tanaris\\PassiveDoodads\\Goblin\\GO_dynamite.mdx',
  `area_effect_size` = 1,
  `scale` = 0.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8449 World\Expansion02\Doodads\Furbolgs\FB_Beehive.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8449;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8449,
  `name` = 'Beehive',
  `file_name` = 'World\\Expansion02\\Doodads\\Furbolgs\\FB_Beehive.mdx',
  `area_effect_size` = 1,
  `scale` = 0.85,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8492 world\environment\doodad\generaldoodads\steamclouds\generic_steam_cloud_purple.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8492;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8492,
  `name` = 'Generic Steam Cloud (Purple)',
  `file_name` = 'world\\environment\\doodad\\generaldoodads\\steamclouds\\generic_steam_cloud_purple.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8493 spells\shadow_rune_shield_impact_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8493;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8493,
  `name` = 'Shadow Rune Shield Base',
  `file_name` = 'spells\\shadow_rune_shield_impact_base.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8496 spells\fire_rune_shield_impact_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8496;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8496,
  `name` = 'Fire Rune Shield Impact Base',
  `file_name` = 'spells\\fire_rune_shield_impact_base.mdx',
  `area_effect_size` = 0,
  `scale` = 3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8497 spells\earthshield_state_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8497;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8497,
  `name` = 'Earth Shield State',
  `file_name` = 'spells\\earthshield_state_base.mdx',
  `area_effect_size` = 1,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8498 spells\ice_rune_shield_impact_base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8498;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8498,
  `name` = 'Ice Rune Shield Impact Base',
  `file_name` = 'spells\\ice_rune_shield_impact_base.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8499 world\generic\human\passive doodads\mugs\mug02.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8499;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8499,
  `name` = 'Mug 02',
  `file_name` = 'world\\generic\\human\\passive doodads\\mugs\\mug02.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8500 Spells\Xplosion_Frost_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8500;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8500,
  `name` = 'Xplosion_Frost_Impact',
  `file_name` = 'Spells\\Xplosion_Frost_Impact.mdx',
  `area_effect_size` = 0,
  `scale` = 3.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8501 spells\xplosion_lightning_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8501;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8501,
  `name` = 'Xplosion Lightning Impact',
  `file_name` = 'spells\\xplosion_lightning_impact.mdx',
  `area_effect_size` = 0,
  `scale` = 3.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8502 spells\Xplosion_Fire_Impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8502;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8502,
  `name` = 'Xplosion Fire Impact',
  `file_name` = 'spells\\Xplosion_Fire_Impact.mdx',
  `area_effect_size` = 2,
  `scale` = 3.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8506 spells\shaman_unleash_flame.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8506;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8506,
  `name` = 'Unleash Flame State Base',
  `file_name` = 'spells\\shaman_unleash_flame.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 10;

-- 8507 spells\shaman_unleash_frost.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8507;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8507,
  `name` = 'Unleash Frost Base State',
  `file_name` = 'spells\\shaman_unleash_frost.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8514 Spells\LightningShield_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8514;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8514,
  `name` = 'LightningShield State Base',
  `file_name` = 'Spells\\LightningShield_State_Base.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8515 spells\shaman_unleashedearth_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8515;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8515,
  `name` = 'Unleash Earth Base Cast',
  `file_name` = 'spells\\shaman_unleashedearth_01.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8516 Spells\Nature_PreCast_Low_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8516;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8516,
  `name` = 'Nature Precast Hand',
  `file_name` = 'Spells\\Nature_PreCast_Low_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 8,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8517 Spells\Nature_PreCast_Low_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8517;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8517,
  `name` = 'Nature Precast Hand',
  `file_name` = 'Spells\\Nature_PreCast_Low_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 1.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8518 world\expansion03\doodads\uldum\crates\uldum_crate_03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8518;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8518,
  `name` = 'Uldum Crate 03',
  `file_name` = 'world\\expansion03\\doodads\\uldum\\crates\\uldum_crate_03.mdx',
  `area_effect_size` = 0,
  `scale` = 2.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8526 Spells\FrostBeam_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8526;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8526,
  `name` = 'Skybeam, Blue',
  `file_name` = 'Spells\\FrostBeam_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8527 Spells\LightingBeam_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8527;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8527,
  `name` = 'Skybeam, Lightning',
  `file_name` = 'Spells\\LightingBeam_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8528 Spells\NatureBeam_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8528;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8528,
  `name` = 'Skybeam, Green',
  `file_name` = 'Spells\\NatureBeam_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8529 Spells\FireBeam_State_Base.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8529;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8529,
  `name` = 'Skybeam, Red',
  `file_name` = 'Spells\\FireBeam_State_Base.mdx',
  `area_effect_size` = 1,
  `scale` = 3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 10;

-- 8536 spells\warrior_shockwave_area.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8536;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8536,
  `name` = 'Shockwave Area',
  `file_name` = 'spells\\warrior_shockwave_area.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8541 spells\yoggsaron_green.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8541;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8541,
  `name` = 'Yoggsaron Green Bubble',
  `file_name` = 'spells\\yoggsaron_green.mdx',
  `area_effect_size` = 1,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8548 Spells\CatMark_Green.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8548;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8548,
  `name` = 'Cat Mark State (Green)',
  `file_name` = 'Spells\\CatMark_Green.mdx',
  `area_effect_size` = 1,
  `scale` = 0.5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8550 Spells\Missile_Wave_Water.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8550;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8550,
  `name` = 'Crashing Wave: Water',
  `file_name` = 'Spells\\Missile_Wave_Water.mdx',
  `area_effect_size` = 1,
  `scale` = 0.15,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8570 Spells\BloodyExplosionBlack.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8570;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8570,
  `name` = 'Bloody Explosion Black',
  `file_name` = 'Spells\\BloodyExplosionBlack.mdx',
  `area_effect_size` = 0,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8584 creature\bear\polarbearcub.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8584;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8584,
  `name` = 'Polar Bear Cub Model',
  `file_name` = 'creature\\bear\\polarbearcub.mdx',
  `area_effect_size` = 0.25,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8586 spells\shaman_spiritwalkersgrace.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8586;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8586,
  `name` = 'Spiritwalker''s Grace State Base',
  `file_name` = 'spells\\shaman_spiritwalkersgrace.mdx',
  `area_effect_size` = 1,
  `scale` = 12,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8589 spells\ring_of_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8589;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8589,
  `name` = 'Smoke Ring',
  `file_name` = 'spells\\ring_of_smoke.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8590 spells\ring_of_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8590;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8590,
  `name` = 'Smoke Ring',
  `file_name` = 'spells\\ring_of_smoke.mdx',
  `area_effect_size` = 0,
  `scale` = 0.2,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8591 spells\ring_of_smoke.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8591;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8591,
  `name` = 'Smoke Ring',
  `file_name` = 'spells\\ring_of_smoke.mdx',
  `area_effect_size` = 0,
  `scale` = 0.15,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8601 spells\chaos_blast_proj_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8601;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8601,
  `name` = 'Chaos Burn Area',
  `file_name` = 'spells\\chaos_blast_proj_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 1.75,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8603 spells\shaman_unleash_flame_impact.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8603;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8603,
  `name` = 'Unleash Flame Impact Chest',
  `file_name` = 'spells\\shaman_unleash_flame_impact.mdx',
  `area_effect_size` = 1,
  `scale` = 5,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8611 World\Expansion03\Doodads\Skywall\Skywall_Wind_DraftEffect_03.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8611;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8611,
  `name` = 'Skywall Wind Draft Effect 03',
  `file_name` = 'World\\Expansion03\\Doodads\\Skywall\\Skywall_Wind_DraftEffect_03.mdx',
  `area_effect_size` = 0,
  `scale` = 0.25,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8618 Spells\Frost_Nova_area.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8618;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8618,
  `name` = 'Frost Nova Area',
  `file_name` = 'Spells\\Frost_Nova_area.mdx',
  `area_effect_size` = 1,
  `scale` = 0.7,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8623 Spells\Fire_Precast_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8623;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8623,
  `name` = 'Fire Precast Hand',
  `file_name` = 'Spells\\Fire_Precast_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8626 Spells\FlameBreath.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8626;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8626,
  `name` = 'Flame Breath',
  `file_name` = 'Spells\\FlameBreath.mdx',
  `area_effect_size` = 1,
  `scale` = 0.2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8638 Spells\Fire_PreCast_Uber_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8638;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8638,
  `name` = 'Fire Precast Uber Hand',
  `file_name` = 'Spells\\Fire_PreCast_Uber_Hand.mdx',
  `area_effect_size` = 0,
  `scale` = 2,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8645 world\lordaeron\plagueland\passivedoodads\beam\plagueland_beamfx.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8645;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8645,
  `name` = 'Plagueland Beam FX',
  `file_name` = 'world\\lordaeron\\plagueland\\passivedoodads\\beam\\plagueland_beamfx.mdx',
  `area_effect_size` = 0,
  `scale` = 0.5,
  `min_allowed_scale` = 0.1,
  `max_allowed_scale` = 10;

-- 8656 spells\frostycircle_nature.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8656;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8656,
  `name` = 'Rotten Food Aura (Heroic)',
  `file_name` = 'spells\\frostycircle_nature.mdx',
  `area_effect_size` = 0,
  `scale` = 0.7,
  `min_allowed_scale` = 0.7,
  `max_allowed_scale` = 0.7;

-- 8719 spells\hunter_killcommand_impact_01.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8719;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8719,
  `name` = 'Kill Command Damage Impact Chest',
  `file_name` = 'spells\\hunter_killcommand_impact_01.mdx',
  `area_effect_size` = 0,
  `scale` = 1,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8720 Spells\Smoke_From_Fire_Slow.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8720;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8720,
  `name` = 'Smoke From Fire Slow',
  `file_name` = 'Spells\\Smoke_From_Fire_Slow.mdx',
  `area_effect_size` = 0,
  `scale` = 0.3,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;

-- 8763 Spells\Lightning_PreCast_Low_Hand.mdx
DELETE FROM `spellvisualeffectname` WHERE `id` = 8763;
INSERT INTO `spellvisualeffectname` SET
  `id` = 8763,
  `name` = 'Lightning PreCast Low Hand',
  `file_name` = 'Spells\\Lightning_PreCast_Low_Hand.mdx',
  `area_effect_size` = 1,
  `scale` = 4,
  `min_allowed_scale` = 0.01,
  `max_allowed_scale` = 100;
