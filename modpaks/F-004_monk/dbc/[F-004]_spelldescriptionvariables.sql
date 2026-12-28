-- Monk spells from MoP 5.4.8 (tools/races/monk_class_port.py through mop_spells.py), English text from wago.tools

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 247;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 247,
  `var` = '$absorb=${($AP*1.971)+$115295m1}
$mult=$?s123401[${1.1}][${1.0}]';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 251;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 251,
  `var` = '$stnc=$?a103985[${1.2}][${1.0}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${1}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/14}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 257;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 257,
  `var` = '$range=$?s123334[${40}][${20}]';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 260;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 260,
  `var` = '$shield=${((($SP*11)+$m1))}';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 261;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 261,
  `var` = '$health=$?s124997[${10}][${20}]
$damage=$?s124997[${25}][${20}]';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 266;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 266,
  `var` = '$dmgMult=$?s103985[${1.2}][${1.0}]
$healMult=$?s115070[${1.2}][${1.0}]
$damageperiodic=${($124098m1+$<dmgMult>*$ap*0.09)}$healingperiodic=${($124081m1+$<healMult>*$ap*0.09)}$damagedetonate=${($125033m1+$<dmgMult>*$ap*0.368)}$healingdetonate=${($124101m1+$<healMult>*$ap*0.234)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 278;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 278,
  `var` = '$stnc=$?a103985[${1.0}][${1.0}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${0.4}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/11}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 279;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 279,
  `var` = '$stnc=$?a103985[${1.2*0.89}][${1.0*0.89}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${1}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/14}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 280;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 280,
  `var` = '$stnc=$?a103985[${1.2*7.5}][${1.0*7.5}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${0.4}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/11}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 281;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 281,
  `var` = '$stnc=$?a103985[${1.2*1.75/1.59}][${1.75/1.59}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${0.4}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/11}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 290;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 290,
  `var` = '$mastery=$?s115636[${$115636m3*0.4}][${1.00}]
$masteryMod=${$cond($gt($pl,79),1,0)}';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 294;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 294,
  `var` = '$dmgMult=$?s103985[${1.2}][${1.0}]
$healMult=$?s115070[${1.2}][${1.0}]
$damage=${6*($m1+$<dmgMult>*$ap*0.386)}';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 295;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 295,
  `var` = '$dmgMult=$?s103985[${1.2}][${1.0}]
$healMult=$?s115070[${1.2}][${1.0}]
$damage=${$132467m1+$<dmgMult>*$ap*0.45}
$healing=${$132463m1+$<healMult>*$ap*0.45}';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 296;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 296,
  `var` = '$dmgMult=$?s103985[${1.2}][${1.0}]
$healMult=$?s115070[${1.2}][${1.0}]
$damage=${$148135m1+$<dmgMult>*$ap*1.21}
$healing=${$130654m1+$<healMult>*$ap*1.00}
';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 298;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 298,
  `var` = '$masteryMod=${$cond($gt($pl,79),1,0)}';

-- description variables
DELETE FROM `spelldescriptionvariables` WHERE `id` = 301;
INSERT INTO `spelldescriptionvariables` SET
  `id` = 301,
  `var` = '$stnc=$?a103985[${1.2*1.4/1.59}][${1.4/1.59}]
$dwm1=$?a108561[${1}][${0.898882275}]
$dwm=$?a115697[${1}][${$<dwm1>}]
$bm=$?s120267[${0.4}][${1}]
$offm1=$?a108561[${0}][${1}]
$offm=$?a115697[${0}][${$<offm1>}]
$apc=$?s120267[${$AP/11}][${$AP/14}]
$offlow=$?!s124146[${$mwb/2/$mws}][${$owb/2/$ows}]
$offhigh=$?!s124146[${$MWB/2/$mws}][${$OWB/2/$ows}]
$low=${$<stnc>*($<bm>*$<dwm>*(($mwb)/($MWS)+$<offm>*$<offlow>)+$<apc>-1)}
$high=${$<stnc>*($<bm>*$<dwm>*(($MWB)/($MWS)+$<offm>*$<offhigh>)+$<apc>+1)}
';
