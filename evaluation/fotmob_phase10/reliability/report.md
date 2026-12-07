# Phase 10 step 6: Heads-up reliability test and roles

Offline, report only. The test and the roles were fixed in `choice_rule.md`, committed and pushed before any figure. Nothing live changes. **STOP: Paul decides whether any fact gets a say.**

Source commit `16c5ff1365c202d1827e6ba244eb0821f7d886e5`. Picks from the locked offline master backtest (research C6, cagey D, today's master `master-new-fill-rule-v4`, 15 picks a gameweek, main lines only: home win, away win and the main AH line). Facts at the start of each match day, store without holdout matches.

## Leakage checks

- holdout rows in the backtest: 0
- European holdout matches in the store: 0
- store matches of a holdout phase: 0
- matches read that had not finished before the cutoff: 0
- matches read in total: 3474573

## Coverage

Picks per list and period, and how many carry FotMob facts (both sides mapped; a stale side still gives the fresh side's facts).

| list | period | picks | with facts computed | with any fact |
|---|---|---|---|---|
| value shortlist | development | 10602 | 8297 | 6361 |
| value shortlist | validation | 2002 | 2002 | 1617 |
| value shortlist | retrospective | 2209 | 2209 | 1663 |
| cagey tier | development | 10602 | 8297 | 6361 |
| cagey tier | validation | 2002 | 2002 | 1617 |
| cagey tier | retrospective | 2209 | 2209 | 1663 |
| master | development | 1533 | 1152 | 927 |
| master | validation | 315 | 315 | 272 |
| master | retrospective | 423 | 423 | 333 |

## Reliability

Observed no-loss rate minus the pick's own predicted no-loss probability (points), on the picks the fact points against or for; 95% interval from whole kickoff weeks resampled. Reliable: development at least 40 picks with the interval entirely on the fact's side of zero, and validation's point estimate on the same side.

### value shortlist

| fact | direction | dev picks | dev observed / predicted | dev difference (95%) | val picks | val difference (95%) | retro picks | retro difference | reliable |
|---|---|---|---|---|---|---|---|---|---|
| xi_value | against | 607 | 58.6% / 58.1% | +0.6 (-4.1 to +5.3) | 162 | +1.0 (-6.6 to +8.7) | 178 | -4.8 (-12.0 to +3.1) | no |
| xi_value | for | 706 | 64.0% / 57.7% | +6.4 (+2.2 to +10.7) | 167 | +2.5 (-5.0 to +10.3) | 202 | -3.3 (-9.4 to +3.9) | **yes** |
| squad_gap | against | 272 | 55.5% / 61.8% | -6.3 (-12.4 to +0.1) | 89 | -8.0 (-18.2 to +1.4) | 44 | -28.1 (-42.0 to -15.5) | no |
| squad_gap | for | 549 | 69.9% / 63.0% | +7.0 (+2.0 to +11.5) | 146 | +10.8 (+3.6 to +18.4) | 99 | +18.4 (+7.9 to +29.1) | **yes** |
| travel | against | 662 | 58.2% / 58.8% | -0.6 (-4.7 to +3.4) | 127 | +8.6 (+2.3 to +14.9) | 151 | -4.4 (-15.6 to +3.0) | no |
| travel | for | 551 | 56.6% / 57.7% | -1.1 (-5.5 to +3.5) | 120 | -9.2 (-19.1 to +0.1) | 138 | -5.3 (-14.9 to +6.6) | no |
| xg_form | against | 1490 | 57.2% / 60.0% | -2.8 (-5.9 to +0.2) | 392 | -0.2 (-5.0 to +5.7) | 476 | -3.4 (-8.8 to +1.8) | no |
| xg_form | for | 1044 | 62.8% / 56.2% | +6.7 (+2.9 to +10.1) | 276 | +1.1 (-5.1 to +7.6) | 331 | +5.2 (-0.9 to +10.8) | **yes** |
| second_half | against | 1423 | 59.5% / 57.9% | +1.6 (-1.3 to +4.5) | 362 | -2.1 (-7.3 to +3.0) | 353 | +1.6 (-3.9 to +7.5) | no |
| second_half | for | 1609 | 57.9% / 58.4% | -0.5 (-2.9 to +1.8) | 374 | +1.6 (-4.3 to +7.2) | 379 | -2.0 (-8.7 to +4.5) | no |
| referee | against | 835 | 59.8% / 57.7% | +2.0 (-2.2 to +5.9) | 135 | -1.2 (-10.8 to +8.7) | 136 | -2.4 (-12.7 to +6.8) | no |
| referee | for | 840 | 56.7% / 58.2% | -1.6 (-5.0 to +2.2) | 146 | +6.7 (-0.4 to +14.5) | 171 | -2.4 (-12.2 to +6.5) | no |
| dominance | against | 1542 | 57.3% / 60.2% | -2.9 (-5.4 to -0.3) | 393 | +0.3 (-5.1 to +6.5) | 438 | -5.5 (-12.0 to +1.1) | no |
| dominance | for | 1018 | 62.3% / 56.3% | +6.0 (+2.6 to +9.1) | 266 | +1.5 (-3.3 to +6.1) | 260 | +0.3 (-7.3 to +7.7) | **yes** |

### cagey tier

| fact | direction | dev picks | dev observed / predicted | dev difference (95%) | val picks | val difference (95%) | retro picks | retro difference | reliable |
|---|---|---|---|---|---|---|---|---|---|
| xi_value | against | 609 | 58.9% / 57.4% | +1.5 (-2.9 to +6.1) | 163 | +0.9 (-6.0 to +7.7) | 180 | -1.4 (-8.0 to +5.4) | no |
| xi_value | for | 704 | 64.3% / 58.0% | +6.4 (+2.1 to +10.7) | 166 | +3.0 (-4.8 to +11.8) | 200 | -3.8 (-9.5 to +2.8) | **yes** |
| squad_gap | against | 276 | 55.8% / 58.8% | -3.0 (-9.0 to +3.2) | 85 | -5.3 (-15.1 to +3.1) | 37 | -17.0 (-32.5 to -2.1) | no |
| squad_gap | for | 545 | 70.3% / 64.4% | +5.9 (+0.7 to +10.5) | 150 | +10.6 (+5.1 to +16.6) | 106 | +16.5 (+8.5 to +24.6) | **yes** |
| travel | against | 659 | 58.7% / 58.5% | +0.2 (-3.7 to +4.1) | 130 | +7.8 (+1.7 to +14.2) | 147 | -2.8 (-13.0 to +4.6) | no |
| travel | for | 554 | 56.9% / 57.3% | -0.5 (-4.9 to +4.1) | 117 | -8.6 (-19.7 to +1.3) | 142 | -3.2 (-12.4 to +8.0) | no |
| xg_form | against | 1413 | 58.1% / 58.4% | -0.3 (-3.1 to +2.4) | 381 | +2.8 (-1.9 to +8.2) | 454 | -0.8 (-5.7 to +4.1) | no |
| xg_form | for | 1121 | 63.1% / 57.8% | +5.2 (+2.0 to +8.3) | 287 | +0.7 (-6.2 to +7.3) | 353 | +3.1 (-3.1 to +9.3) | **yes** |
| second_half | against | 1455 | 60.0% / 57.7% | +2.3 (-0.6 to +5.4) | 369 | +0.6 (-4.1 to +5.1) | 359 | +1.7 (-3.4 to +6.9) | no |
| second_half | for | 1577 | 58.5% / 58.2% | +0.3 (-2.3 to +2.7) | 367 | +5.0 (-0.6 to +10.1) | 373 | -1.5 (-8.0 to +5.0) | no |
| referee | against | 839 | 60.8% / 57.7% | +3.1 (-0.7 to +6.7) | 135 | +0.4 (-9.1 to +10.2) | 134 | -1.0 (-10.4 to +7.8) | no |
| referee | for | 836 | 57.3% / 58.1% | -0.8 (-4.2 to +2.8) | 146 | +7.6 (+0.5 to +15.2) | 173 | -2.9 (-12.5 to +6.1) | no |
| dominance | against | 1445 | 57.9% / 58.6% | -0.7 (-3.2 to +1.9) | 367 | +4.1 (-1.5 to +10.6) | 413 | -2.5 (-8.8 to +4.0) | no |
| dominance | for | 1115 | 62.2% / 57.7% | +4.5 (+1.3 to +7.5) | 292 | -0.1 (-4.8 to +4.1) | 285 | -0.9 (-7.6 to +5.9) | no |

### master

| fact | direction | dev picks | dev observed / predicted | dev difference (95%) | val picks | val difference (95%) | retro picks | retro difference | reliable |
|---|---|---|---|---|---|---|---|---|---|
| xi_value | against | 71 | 73.2% / 67.9% | +5.3 (-5.5 to +15.1) | 24 | +8.4 (-13.2 to +25.2) | 21 | -4.5 (-22.1 to +13.1) | no |
| xi_value | for | 98 | 80.6% / 70.3% | +10.3 (+2.6 to +17.7) | 26 | +15.9 (+1.9 to +28.0) | 54 | +2.7 (-9.8 to +14.7) | **yes** |
| squad_gap | against | 9 | 77.8% / 62.2% | +15.6 (-17.4 to +38.4) | 4 | +12.3 (-36.5 to +37.5) | 1 | n/a | no |
| squad_gap | for | 282 | 76.2% / 73.2% | +3.1 (-1.8 to +7.5) | 87 | +9.2 (+2.8 to +15.7) | 51 | +15.9 (+5.7 to +24.2) | no |
| travel | against | 130 | 74.6% / 70.2% | +4.4 (-2.7 to +11.5) | 18 | +3.9 (-14.7 to +22.7) | 27 | +9.6 (-16.3 to +24.4) | no |
| travel | for | 49 | 79.6% / 69.8% | +9.8 (+0.5 to +19.1) | 18 | -10.4 (-33.4 to +9.9) | 22 | +6.4 (-11.6 to +27.7) | no |
| xg_form | against | 268 | 72.8% / 71.1% | +1.7 (-3.7 to +7.1) | 76 | +21.0 (+14.9 to +27.8) | 110 | +6.1 (-1.6 to +13.9) | no |
| xg_form | for | 98 | 74.5% / 68.1% | +6.4 (-4.0 to +15.4) | 40 | +2.9 (-9.0 to +13.2) | 49 | -0.1 (-13.3 to +12.0) | no |
| second_half | against | 166 | 77.7% / 69.4% | +8.3 (+1.8 to +14.5) | 65 | +3.1 (-10.0 to +15.1) | 55 | -0.6 (-10.5 to +9.2) | no |
| second_half | for | 247 | 74.5% / 70.5% | +4.0 (-1.6 to +8.9) | 67 | +7.9 (-5.1 to +18.6) | 85 | +3.7 (-5.2 to +12.7) | no |
| referee | against | 118 | 71.2% / 70.0% | +1.2 (-6.8 to +8.3) | 16 | +13.8 (-10.0 to +30.0) | 24 | -6.6 (-26.6 to +10.5) | no |
| referee | for | 122 | 77.0% / 69.9% | +7.1 (+0.5 to +13.6) | 23 | +14.0 (+1.9 to +24.8) | 35 | +2.1 (-12.1 to +16.1) | **yes** |
| dominance | against | 309 | 72.5% / 71.2% | +1.2 (-3.9 to +6.6) | 80 | +12.5 (+6.0 to +19.4) | 114 | +3.1 (-6.1 to +11.8) | no |
| dominance | for | 80 | 78.8% / 66.9% | +11.9 (+1.4 to +21.5) | 25 | -2.7 (-22.2 to +13.5) | 38 | -5.4 (-21.9 to +10.1) | no |

## Outcome

Reliable (fact, direction, list): value shortlist | xi_value | for, value shortlist | squad_gap | for, value shortlist | xg_form | for, value shortlist | dominance | for, cagey tier | xi_value | for, cagey tier | squad_gap | for, cagey tier | xg_form | for, master | xi_value | for, master | referee | for.
42 tests, each one-sided at 2.5%: about 1 false pass on development is expected by chance before validation's sign check. The tests are not independent: the value shortlist and the cagey tier each nominate exactly one offer per match and market group, so they always have the same number of picks, and here they share 92% of them.

## Roles on the 15-pick master backtest

| fact | role | period | picks | picks changed / tiers changed | no-loss | return per bet | weeks all 15 | no-loss minus today (95%) | return minus today (95%) |
|---|---|---|---|---|---|---|---|---|---|
| today's master | | development | 1533 | | 72.8% | -0.1% | 99 of 106 | | |
| today's master | | validation | 315 | | 74.9% | +5.1% | 20 of 22 | | |
| today's master | | retrospective | 423 | | 69.0% | -0.8% | 28 of 29 | | |
| xi_value | drop red | development | 1532 | 70 / 0 | 72.5% | +0.1% | 99 of 106 | -0.3 (-1.0 to +0.4) | +0.2 (-1.0 to +1.3) |
| xi_value | drop red | validation | 311 | 20 / 0 | 73.0% | +2.6% | 20 of 22 | -1.9 (-4.0 to +0.0) | -2.5 (-5.7 to +0.7) |
| xi_value | drop red | retrospective | 423 | 21 / 0 | 69.0% | -0.0% | 28 of 29 | +0.0 (-1.1 to +1.1) | +0.8 (-0.9 to +2.6) |
| xi_value | green before red | development | 1533 | 314 / 0 | 72.8% | +2.8% | 99 of 106 | +0.0 (-1.6 to +1.6) | +2.9 (+0.4 to +5.4) |
| xi_value | green before red | validation | 315 | 76 / 0 | 68.9% | -1.0% | 20 of 22 | -6.0 (-9.7 to -2.5) | -6.1 (-11.6 to -0.9) |
| xi_value | green before red | retrospective | 423 | 81 / 0 | 66.7% | -3.3% | 28 of 29 | -2.4 (-5.7 to +0.7) | -2.5 (-8.2 to +3.2) |
| xi_value | no red in the top tier | development | 1533 | 0 / 14 | 72.8% | -0.1% | 99 of 106 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| xi_value | no red in the top tier | validation | 315 | 0 / 2 | 74.9% | +5.1% | 20 of 22 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| xi_value | no red in the top tier | retrospective | 423 | 0 / 3 | 69.0% | -0.8% | 28 of 29 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| squad_gap | drop red | development | 1533 | 9 / 0 | 72.6% | -0.4% | 99 of 106 | -0.2 (-0.5 to +0.1) | -0.4 (-0.9 to +0.1) |
| squad_gap | drop red | validation | 314 | 3 / 0 | 74.8% | +4.7% | 20 of 22 | -0.1 (-0.3 to +0.0) | -0.3 (-1.0 to +0.0) |
| squad_gap | drop red | retrospective | 423 | 1 / 0 | 69.3% | -0.5% | 28 of 29 | +0.2 (+0.0 to +0.7) | +0.4 (+0.0 to +1.1) |
| squad_gap | green before red | development | 1533 | 86 / 0 | 72.9% | +0.6% | 99 of 106 | +0.1 (-0.8 to +1.0) | +0.6 (-0.8 to +2.0) |
| squad_gap | green before red | validation | 315 | 24 / 0 | 75.6% | +7.0% | 20 of 22 | +0.6 (-1.3 to +2.5) | +1.9 (-1.3 to +5.0) |
| squad_gap | green before red | retrospective | 423 | 13 / 0 | 69.5% | +0.4% | 28 of 29 | +0.5 (-0.7 to +1.7) | +1.2 (-0.6 to +3.2) |
| squad_gap | no red in the top tier | development | 1533 | 0 / 0 | 72.8% | -0.1% | 99 of 106 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| squad_gap | no red in the top tier | validation | 315 | 0 / 0 | 74.9% | +5.1% | 20 of 22 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| squad_gap | no red in the top tier | retrospective | 423 | 0 / 0 | 69.0% | -0.8% | 28 of 29 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| xg_form | drop red | development | 1532 | 267 / 0 | 71.7% | +1.4% | 99 of 106 | -1.1 (-2.6 to +0.3) | +1.4 (-0.7 to +3.7) |
| xg_form | drop red | validation | 313 | 74 / 0 | 65.8% | -4.6% | 20 of 22 | -9.1 (-12.3 to -6.1) | -9.7 (-14.6 to -5.1) |
| xg_form | drop red | retrospective | 423 | 110 / 0 | 65.7% | -2.0% | 28 of 29 | -3.3 (-6.2 to -0.2) | -1.1 (-6.0 to +4.0) |
| xg_form | green before red | development | 1533 | 483 / 0 | 71.3% | +3.1% | 99 of 106 | -1.5 (-3.7 to +0.5) | +3.1 (-0.1 to +6.2) |
| xg_form | green before red | validation | 315 | 108 / 0 | 71.4% | +5.7% | 20 of 22 | -3.5 (-7.0 to +0.0) | +0.6 (-5.9 to +7.1) |
| xg_form | green before red | retrospective | 423 | 149 / 0 | 65.7% | -0.5% | 28 of 29 | -3.3 (-7.6 to +1.0) | +0.4 (-7.0 to +7.6) |
| xg_form | no red in the top tier | development | 1533 | 0 / 78 | 72.8% | -0.1% | 99 of 106 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| xg_form | no red in the top tier | validation | 315 | 0 / 23 | 74.9% | +5.1% | 20 of 22 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| xg_form | no red in the top tier | retrospective | 423 | 0 / 17 | 69.0% | -0.8% | 28 of 29 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| referee | drop red | development | 1533 | 118 / 0 | 72.2% | +0.3% | 99 of 106 | -0.6 (-1.5 to +0.3) | +0.3 (-1.0 to +1.6) |
| referee | drop red | validation | 314 | 15 / 0 | 72.9% | +2.3% | 20 of 22 | -2.0 (-4.0 to +0.0) | -2.8 (-5.8 to +0.2) |
| referee | drop red | retrospective | 423 | 24 / 0 | 69.0% | -0.4% | 28 of 29 | +0.0 (-1.4 to +1.5) | +0.4 (-1.8 to +2.8) |
| referee | green before red | development | 1533 | 363 / 0 | 69.7% | -1.3% | 99 of 106 | -3.1 (-4.8 to -1.4) | -1.2 (-3.7 to +1.2) |
| referee | green before red | validation | 315 | 71 / 0 | 73.7% | +6.6% | 20 of 22 | -1.3 (-4.8 to +2.1) | +1.5 (-4.2 to +7.4) |
| referee | green before red | retrospective | 423 | 72 / 0 | 68.3% | -0.3% | 28 of 29 | -0.7 (-3.3 to +1.9) | +0.5 (-3.9 to +5.1) |
| referee | no red in the top tier | development | 1533 | 0 / 25 | 72.8% | -0.1% | 99 of 106 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| referee | no red in the top tier | validation | 315 | 0 / 4 | 74.9% | +5.1% | 20 of 22 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| referee | no red in the top tier | retrospective | 423 | 0 / 0 | 69.0% | -0.8% | 28 of 29 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| dominance | drop red | development | 1532 | 308 / 0 | 71.6% | +2.0% | 99 of 106 | -1.2 (-2.8 to +0.4) | +2.1 (-0.4 to +4.6) |
| dominance | drop red | validation | 314 | 79 / 0 | 67.2% | -2.7% | 20 of 22 | -7.7 (-10.9 to -4.5) | -7.8 (-12.9 to -2.7) |
| dominance | drop red | retrospective | 423 | 114 / 0 | 65.5% | -1.8% | 28 of 29 | -3.5 (-6.9 to +0.0) | -1.0 (-6.4 to +4.8) |
| dominance | green before red | development | 1533 | 502 / 0 | 69.9% | +1.3% | 99 of 106 | -2.9 (-5.0 to -1.0) | +1.4 (-1.4 to +4.3) |
| dominance | green before red | validation | 315 | 128 / 0 | 70.8% | +6.2% | 20 of 22 | -4.1 (-8.3 to +0.3) | +1.1 (-7.0 to +9.7) |
| dominance | green before red | retrospective | 423 | 129 / 0 | 65.7% | -1.5% | 28 of 29 | -3.3 (-7.1 to +0.5) | -0.7 (-6.4 to +5.0) |
| dominance | no red in the top tier | development | 1533 | 0 / 88 | 72.8% | -0.1% | 99 of 106 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| dominance | no red in the top tier | validation | 315 | 0 / 20 | 74.9% | +5.1% | 20 of 22 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| dominance | no red in the top tier | retrospective | 423 | 0 / 22 | 69.0% | -0.8% | 28 of 29 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

Not tested (choice rule): weather, absences, price movement, rest and congestion (no historical pre-kickoff source), stakes and the research gap (not FotMob facts; the weekly review keeps its own bar).
