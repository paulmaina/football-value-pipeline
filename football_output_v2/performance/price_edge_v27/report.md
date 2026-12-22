# v27/v28 price-edge tracking

## Lost picks against predicted

**No alarm is on.** A lost pick ended below zero; a refund is not a loss. Predicted lost is what the ratings expected before kickoff. "Fires at" is for the next check. Totals only, because these matches are in locked test periods.

| List | Graded picks | Lost | Predicted lost | Fires at | Next check | Status |
|---|---:|---:|---:|---|---|---|
| Master | 0 of 100 | 0 | 0.0 | about 29 lost | at 100 picks, 100 to go | quiet, no check yet |
| Lucky_Picks | 0 of 50 | 0 | 0.0 | about 17 lost | at 50 picks, 50 to go | quiet, no check yet |
| Cagey list | 0 of 500 | 0 | 0.0 | about 146 lost | at 500 picks, 500 to go | quiet, no check yet |

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 497 | -1.7% | -2.0% to -1.4% | 27% | 939 | -0.8% | -5.0% to +3.5% |
| value shortlist | per fixture (a match's picks averaged) | 325 | -1.6% | -1.9% to -1.3% | 21% | 516 | -0.0% | -4.5% to +4.5% |
| cagey tier | per pick | 465 | -1.9% | -2.3% to -1.5% | 27% | 770 | +0.7% | -4.2% to +5.6% |
| cagey tier | per fixture (a match's picks averaged) | 322 | -1.8% | -2.2% to -1.5% | 25% | 476 | +1.8% | -2.8% to +6.5% |
| master (live) | per pick | 243 | -2.0% | -2.4% to -1.5% | 22% | 330 | +4.4% | -1.4% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 243 | -2.0% | -2.4% to -1.5% | 22% | 330 | +4.4% | -1.4% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 116 of 126 graded master and cagey picks kicking off in the 7 days to 2026-12-22 have a Pinnacle close (92%; floor 80%). master: 44 of 50. cagey tier: 72 of 76.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1288 of 2121 graded picks on the four lists have a real Pinnacle close (61%). 214 of 225 graded picks kicking off in the 7 days to 2026-12-22 have a real Pinnacle close (95%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.2%, 244 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.3%, 95% interval -2.7% to -0.5%; 35 and 84 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.5% to +0.5%, 458 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.5%, 95% interval -2.0% to +2.5%; 29 and 176 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 490 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.6% to +1.9%; 35 and 190 picks; the interval spans zero).
- Lucky_Picks: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -1.0% to +0.7%, 78 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.2%, 95% interval -0.3% to +1.0%; 29 and 22 picks; the interval spans zero).

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 330 | 330 | 6 | 244 (74%) | closing collector 235, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (244) | -0.7% to +0.2% | -2.0% (244) | -2.5% to -1.6% | 3.39% (236) | -0.22 (244) | -0.6 to +0.1 | 25 of 52 (48%; 25% to 67%) |
| cagey tier | 770 | 476 | 7 | 468 (61%) | closing collector 445, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (458) | -0.5% to +0.5% | -1.9% (468) | -2.4% to -1.3% | 3.28% (435) | -0.13 (457) | -0.5 to +0.1 | 34 of 79 (43%; 20% to 50%) |
| research list | 939 | 516 | 7 | 498 (53%) | closing collector 472, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (490) | -0.1% to +0.5% | -1.8% (498) | -2.1% to -1.5% | 3.12% (458) | +0.03 (481) | -0.3 to +0.2 | 37 of 83 (45%; 25% to 50%) |
| Lucky_Picks | 82 | 82 | 3 | 78 (95%) | closing collector 76, closing collector, 1X2 (same settlement) 2 | +0.2% (78) | -1.0% to +0.7% | -1.5% (78) | -3.1% to -0.9% | 3.39% (76) | +0.13 (78) | -0.8 to +0.5 | 19 of 38 (50%; 35% to 67%) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 103 | 6 | 84 (82%) | +0.2% (84) | -0.6% to +1.0% | -1.5% (84) | -2.3% to -0.7% | 3.39% (80) |
| master | 2-4h | 90 | 6 | 68 (76%) | -0.4% (68) | -1.2% to +0.2% | -2.2% (68) | -2.9% to -1.6% | 3.34% (66) |
| master | 4-8h | 73 | 5 | 57 (78%) | +0.0% (57) | -0.5% to +0.6% | -1.7% (57) | -2.3% to -1.0% | 3.50% (55) |
| master | 8h+ | 64 | 5 | 35 (55%) | -1.1% (35) | -1.8% to -0.4% | -2.9% (35) | -3.5% to -2.2% | 3.31% (35) |
| cagey tier | <2h | 236 | 7 | 179 (76%) | +0.2% (176) | -0.7% to +1.2% | -1.6% (179) | -2.6% to -0.7% | 3.27% (172) |
| cagey tier | 2-4h | 235 | 7 | 123 (52%) | -0.3% (122) | -1.0% to +1.4% | -2.2% (123) | -2.8% to -0.5% | 3.32% (117) |
| cagey tier | 4-8h | 200 | 5 | 134 (67%) | -0.1% (131) | -0.6% to +0.4% | -1.9% (134) | -2.5% to -1.4% | 3.29% (120) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 282 | 7 | 192 (68%) | +0.3% (190) | -0.1% to +0.7% | -1.7% (192) | -2.0% to -1.4% | 3.08% (182) |
| research list | 2-4h | 273 | 7 | 137 (50%) | -0.1% (136) | -0.8% to +0.8% | -2.0% (137) | -2.8% to -1.1% | 3.22% (128) |
| research list | 4-8h | 253 | 6 | 131 (52%) | +0.3% (129) | -0.4% to +0.9% | -1.6% (131) | -2.4% to -1.1% | 3.12% (115) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 23 | 3 | 22 (96%) | +0.1% (22) | -4.7% to +0.5% | -1.6% (22) | -7.7% to -1.0% | 3.43% (21) |
| Lucky_Picks | 2-4h | 17 | 3 | 16 (94%) | +0.4% (16) | -1.4% to +3.4% | -1.4% (16) | -3.3% to +1.7% | 3.47% (16) |
| Lucky_Picks | 4-8h | 12 | 2 | 11 (92%) | -0.5% (11) | — | -2.1% (11) | — | 3.31% (11) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 44 | 44 | 6 | 26 (59%) | closing collector 25, line history 1 | +0.0% (26) | -1.1% to +1.1% | -1.7% (26) | -2.7% to -0.6% | 3.19% (26) | -0.01 (26) | -0.8 to +0.8 | 2 of 5 (40%; —) |
| master | La Liga | 44 | 44 | 6 | 32 (73%) | closing collector 31, closing collector, 1X2 (same settlement) 1 | -0.2% (32) | -1.2% to +0.6% | -1.8% (32) | -2.8% to -1.0% | 3.10% (31) | -0.25 (32) | -0.8 to +0.3 | 3 of 9 (33%; 0% to 50%) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | -0.7% to +3.7% | -0.6% (18) | -2.3% to +1.8% | 3.16% (17) | +0.71 (18) | -0.6 to +2.5 | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | -1.3% to +1.0% | -1.5% (29) | -3.0% to -0.6% | 3.04% (28) | +0.05 (29) | -1.1 to +0.7 | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | -1.5% to +3.3% | -1.6% (15) | -3.4% to +1.1% | 3.76% (14) | +0.12 (15) | -1.1 to +1.9 | 3 of 4 (75%; —) |
| master | Primeira Liga | 25 | 25 | 5 | 22 (88%) | closing collector 22 | -0.7% (22) | -2.1% to +0.6% | -2.3% (22) | -4.0% to -1.1% | 3.58% (22) | -0.42 (22) | -1.6 to +0.5 | 2 of 5 (40%; 0% to 100%) |
| master | Super Lig | 34 | 34 | 5 | 21 (62%) | closing collector 21 | -1.2% (21) | -2.5% to +0.2% | -3.1% (21) | -4.3% to -1.8% | 3.46% (21) | -0.86 (21) | -1.9 to +0.1 | 4 of 9 (44%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 116 | 67 | 7 | 60 (52%) | closing collector 55, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (56) | +0.2% to +1.2% | -1.0% (60) | -1.6% to -0.6% | 3.02% (56) | +0.34 (60) | -0.1 to +0.7 | 4 of 10 (40%; —) |
| cagey tier | La Liga | 96 | 57 | 7 | 59 (61%) | closing collector 59 | -0.1% (59) | -0.8% to +0.8% | -1.9% (59) | -2.6% to -0.9% | 3.08% (58) | -0.41 (58) | -0.7 to +0.0 | 6 of 13 (46%; 0% to 67%) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | -0.3% to +2.4% | -1.1% (41) | -2.1% to -0.1% | 3.58% (32) | +0.72 (38) | -0.2 to +2.0 | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 53 | 39 | 6 | 37 (70%) | closing collector 37 | -0.9% (37) | -2.1% to +0.4% | -2.7% (37) | -4.1% to -1.4% | 3.44% (37) | -0.50 (37) | -1.3 to +0.3 | 3 of 8 (38%; 0% to 50%) |
| cagey tier | Super Lig | 86 | 49 | 7 | 38 (44%) | closing collector 37, closing collector, 1X2 (same settlement) 1 | -0.6% (37) | -1.9% to +1.1% | -2.5% (38) | -3.8% to -1.0% | 3.38% (35) | -0.85 (36) | -1.9 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 130 | 69 | 7 | 66 (51%) | closing collector 62, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (63) | +0.2% to +0.9% | -1.3% (66) | -1.6% to -1.0% | 2.88% (61) | +0.20 (64) | +0.0 to +0.4 | 6 of 11 (55%; 44% to 100%) |
| research list | La Liga | 114 | 62 | 7 | 65 (57%) | closing collector 64, closing collector, 1X2 (same settlement) 1 | +0.2% (65) | -0.4% to +0.8% | -1.7% (65) | -2.4% to -1.0% | 2.92% (61) | +0.00 (62) | -0.6 to +0.5 | 5 of 13 (38%; 33% to 100%) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 60 | 39 | 6 | 36 (60%) | closing collector 36 | -0.2% (36) | -1.3% to +1.1% | -2.2% (36) | -3.3% to -1.1% | 3.36% (36) | -0.06 (36) | -0.8 to +0.7 | 3 of 8 (38%; 0% to 60%) |
| research list | Super Lig | 97 | 52 | 7 | 46 (47%) | closing collector 44, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (44) | -1.7% to +0.1% | -2.8% (46) | -3.9% to -2.0% | 3.36% (41) | -0.56 (42) | -1.3 to -0.1 | 3 of 8 (38%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 7 | 7 | 3 | 7 (100%) | closing collector 7 | +0.7% (7) | -1.1% to +1.4% | -1.0% (7) | -2.7% to -0.2% | 3.28% (7) | +0.49 (7) | -0.8 to +0.9 | 2 of 4 (50%; 0% to 100%) |
| Lucky_Picks | La Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | +1.3% (8) | +0.6% to +2.7% | -0.2% (8) | -0.9% to +1.1% | 3.04% (8) | +0.88 (8) | +0.2 to +2.0 | 0 of 5 (0%; 0% to 0%) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | -0.7% (8) | -4.7% to +0.5% | -2.5% (8) | -7.7% to -1.1% | 3.74% (8) | -0.43 (8) | -3.5 to +0.5 | 4 of 6 (67%; 33% to 100%) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 6 | 6 | 1 | 5 (83%) | closing collector 5 | -0.8% (5) | — | -2.4% (5) | — | 3.53% (5) | -0.63 (5) | — | 5 of 5 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 87, forward holdout 108, forward holdout 2 150; cagey tier: cagey refit forward holdout 166, forward holdout 353, forward holdout 2 298; research list: cagey refit forward holdout 173, forward holdout 466, forward holdout 2 309; Lucky_Picks: cagey refit forward holdout 55, forward holdout 2 55. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 3032 captured recommendations; 3009 graded; 521 distinct fixtures.
cagey: 2495 captured recommendations; 2473 graded; 481 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 495 graded picks with mean CLV -1.77% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-22T18:38:05.469944+00:00. Frozen v27 picks: 946.

**Mean CLV vs Pinnacle close:** -1.77% ± 0.32% (n=495). **Flat-stake profit per bet:** -0.75% ± 4.39% (n=939).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.84% ± 0.32% (n=469) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.53% ± 0.31% (n=376) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.76% ± 0.35% (n=445) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.49% ± 0.46% (n=265) |
| underdog | -2.04% ± 0.47% (n=213) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.67% ± 0.38% (n=371) |
| yes | -2.08% ± 0.56% (n=124) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.33% (n=469) |
| yes | -1.70% ± 1.48% (n=26) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.72% ± 0.36% (n=398) |
| yes | -1.98% ± 0.67% (n=97) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.34% (n=459) |
| yes | -2.02% ± 0.91% (n=36) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.04% ± 0.52% (n=159) |
| no tag | -1.65% ± 0.40% (n=336) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.04% ± 0.71% (n=90) |
| Q2 | -1.85% ± 0.62% (n=71) |
| Q3 | -2.07% ± 0.67% (n=94) |
| Q4 | -1.42% ± 0.78% (n=89) |
| Q5 most open | -1.30% ± 0.84% (n=89) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.79% ± 0.38% (n=315) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 333; CLV -1.96% ± 0.42% (n=243); realised profit per bet +4.38% ± 5.75% (n=330). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.91% (n=63) | +6.72% ± 14.64% (n=84) |
| safe | -2.14% ± 0.46% (n=180) | +3.58% ± 5.90% (n=246) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.04% ± 0.53% (n=109) | +1.18% ± 7.98% (n=159) |
| both agree | -1.66% ± 1.13% (n=27) | +22.57% ± 11.01% (n=36) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -3.77% ± 2.63% (n=2) | +20.41% ± 0.08% (n=2) |
| research too optimistic | -2.16% ± 1.26% (n=31) | +2.93% ± 19.68% (n=39) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Each run's six Lucky_Picks, graded as the master, from runs since 2026-12-09, each run under the rule it drew by (since 17 Dec 2026 lucky-picks-v7: one set per betting round, graded once, as it stood before its first kickoff; v6 of 16 Dec: plus lines first, then research agreement; v4 and v5 of 15 Dec: research agreement first; before them, six at random from the master). Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 82 | 84.1% | 70.7% | +5.94% ± 10.43% (n=82) | -1.49% ± 0.59% (n=78) |
| master, same runs | 120 | 83.3% | 70.8% | +6.04% ± 8.95% (n=120) | -1.54% ± 0.51% (n=112) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: 3 of 4 settled sets without a losing leg; +6.09 units at 1 unit per multibet (+152.3% per unit staked). The same 24 picks as singles: +4.09 units (+17.0% per unit staked). 1 more not settled. 3 sets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-22 11:37 | 2 | waiting for results (0 graded) | — | — | — | +6.09 | +4.09 |
| 2026-12-21 08:47 | 3 | yes | 2.89 | +1.89 | +1.27 | +6.09 | +4.09 |
| 2026-12-20 12:51 | 9 | yes | 4.46 | +3.46 | +1.71 | +4.20 | +2.81 |
| 2026-12-20 11:00 | 9 | replaced by a newer set before its lock (9 graded) | — | — | — | +0.75 | +1.10 |
| 2026-12-20 08:39 | 9 | replaced by a newer set before its lock (9 graded) | — | — | — | +0.75 | +1.10 |
| 2026-12-19 10:56 | 6 | yes | 2.75 | +1.75 | +1.12 | +0.75 | +1.10 |
| 2026-12-19 09:25 | 6 | replaced by a newer set before its lock (6 graded) | — | — | — | -1.00 | -0.02 |
| 2026-12-18 07:06 | 6 | no | 3.12 | -1.00 | -0.02 | -1.00 | -0.02 |

### Lucky trebles (lucky-picks-v9, since 19 Dec 2026; report only)

Each set's picks dealt at random into trebles (a short set's last bet a double or a single), 1 unit per bet at the recorded Pinnacle prices, settled like the multibet above.

**Lucky trebles: 4 of 4 settled bets without a losing leg; +3.99 units at 1 unit per bet (+99.8% per unit staked). 1 more not settled. 6 bets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |
|---|---|---|---|---|---|---|
| 2026-12-22 11:37 | 1 | 2 | waiting for results (0 graded) | — | — | +3.99 |
| 2026-12-21 08:47 | 1 | 3 | yes | 2.89 | +1.89 | +3.99 |
| 2026-12-20 12:51 | 3 | 3 | yes | 1.62 | +0.62 | +2.10 |
| 2026-12-20 12:51 | 2 | 3 | yes | 1.21 | +0.21 | +1.48 |
| 2026-12-20 12:51 | 1 | 3 | yes | 2.27 | +1.27 | +1.27 |
| 2026-12-20 11:00 | 3 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 2 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 1 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 3 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 2 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 1 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |

### Lucky_Picks by tier (lucky-picks-v4, lucky-picks-v5, lucky-picks-v6, lucky-picks-v7, lucky-picks-v8, lucky-picks-v9, lucky-picks-v10, lucky-picks-v11, lucky-picks-v12, lucky-picks-v13, since 15 Dec 2026; report only)

A test of whether picks both views back do better. "both agree": from the cagey tier, with the research model close to it on the same line and the research list not on the other team; "cagey-backed": the other cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard's (raw: against the raw Pinnacle close; margin-free: against the close with its margin removed). 17 graded "both agree" and 6 graded "cagey-backed" picks (review at 150 each).

| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| both agree | 19 | 17 | 100.0% | 81.3% (+18.7) | +21.3% | +0.4%, n=16 | -1.1%, n=16 |
| cagey-backed | 6 | 6 | 83.3% | 80.5% (+2.9) | +4.5% | -1.0%, n=5 | -2.9%, n=5 |
| research fill | 0 | 0 | — | — | — | — | — |
| master's other picks | 21 | 21 | 81.0% | 80.7% (+0.3) | -3.8% | -1.0%, n=18 | -2.7%, n=18 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change decide when the review is due; the second master table includes the picks the rule was chosen on and never triggers it (intervals: whole kickoff weeks resampled). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". The master has 29 graded plus-line and 21 graded other-line picks from runs since 16 Dec 2026 (review at 150 in each group).

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 21 | 20 | 95.0% | 81.8% (+13.2) | +13.3% | -0.1%, n=18 | -1.6%, n=18 |
| other | 4 | 3 | 100.0% | 76.1% (+23.9) | +41.3% | +1.3%, n=3 | -0.8%, n=3 |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 30 | 29 | 86.2% | 80.8% (+5.4) | +4.4% | -0.5%, n=27 |
| other | 22 | 21 | 85.7% | 79.7% (+6.0) | +8.7% | +0.3%, n=18 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 165 | 163 | 86.5% (80.6 to 91.7) | 78.9% (+7.6) | +9.4% (+1.6 to +18.7) | -0.2% (-0.6 to +0.1), n=126 |
| other | 109 | 108 | 78.7% (68.4 to 82.7) | 78.8% (-0.1) | -1.5% (-9.5 to +3.2) | -0.4% (-1.9 to +0.6), n=77 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 2 | 1 | 100.0% | 79.4% (+20.6) | +0.0% | -0.1%, n=1 | -1.7%, n=1 |
| Tier 1 plus | 14 | 14 | 100.0% | 82.2% (+17.8) | +19.9% | +0.1%, n=13 | -1.4%, n=13 |
| Tier 2 plus | 4 | 4 | 75.0% | 82.8% (-7.8) | -14.2% | -0.9%, n=3 | -2.6%, n=3 |
| Tier 1 other | 1 | 0 | — | — | — | — | — |
| Tier 2 other | 2 | 2 | 100.0% | 75.9% (+24.1) | +41.8% | -1.0%, n=2 | -3.3%, n=2 |
| Tier 3 plus | 0 | 0 | — | — | — | — | — |
| Tier 3 other | 0 | 0 | — | — | — | — | — |
| Fill | 1 | 1 | 100.0% | 74.4% (+25.6) | +43.7% | -1.1%, n=1 | -2.7%, n=1 |

### Lucky_Picks research-confirmed group (lucky-picks-v11, since 20 Dec 2026; report only)

Picks drawn under this rule only. "research-confirmed": its "Research-backed" draw group, where the research no-loss is more than 0 and less than 4 points above the cagey tier's on the same line; the other row is every other draw group of the same rule. Lost: lost or half lost. The draw-group table above mixes this group with the earlier rules' "Research-backed" (research and the cagey tier agree); this one does not. The band rests mostly on picks from before A2 became the research model (15 Dec 2026), so this is where to see whether it holds.

| group | drawn | graded | lost | no-loss hit rate | predicted no-loss | return per bet |
|---|---|---|---|---|---|---|
| Lucky v11: research-confirmed | 0 | 0 | 0 | — | — | — |
| Lucky v11: other draw groups | 0 | 0 | 0 | — | — | — |

### Lucky_Picks both agree, then research-confirmed (lucky-picks-v12, since 20 Dec 2026; report only)

Picks drawn under this rule only. "both agree": its "Research-backed" draw group (the master's both_agree), drawn first; "other research-confirmed": the rest of the band (research more than 0 and less than 4 points above the cagey tier's), drawn second; the last row is every other draw group of the same rule. Lost: lost or half lost.

| group | drawn | graded | lost | no-loss hit rate | predicted no-loss | return per bet |
|---|---|---|---|---|---|---|
| Lucky v12: both agree | 1 | 1 | 0 | 100.0% | 79.4% | +0.0% |
| Lucky v12: other research-confirmed | 1 | 1 | 0 | 100.0% | 76.6% | +40.2% |
| Lucky v12: other draw groups | 7 | 7 | 0 | 100.0% | 81.7% | +18.7% |

### Home against away picks (since 19 Dec 2026; report only)

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 20 | 19 | 78.9% | 80.8% (-1.9) | -2.6% |
| away | 21 | 20 | 100.0% | 81.0% (+19.0) | +18.6% |
| home plus lines | 6 | 6 | 83.3% | 82.5% (+0.8) | +2.5% |
| away plus lines | 17 | 16 | 100.0% | 81.3% (+18.7) | +16.8% |

Home minus away: no-loss rate -21.1 points (no interval under three kickoff weeks), return per bet -21.2% of stake (no interval under three kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 143 | 142 | 79.6% (70.3 to 87.3) | 78.3% (+1.3) | +0.7% (-9.5 to +11.0) |
| away | 131 | 129 | 87.6% (83.6 to 89.9) | 79.5% (+8.1) | +9.9% (+6.8 to +12.3) |
| home plus lines | 68 | 68 | 82.4% (73.4 to 92.1) | 78.1% (+4.2) | +3.9% (-9.2 to +18.8) |
| away plus lines | 97 | 95 | 89.5% (82.8 to 92.6) | 79.5% (+10.0) | +13.4% (+7.0 to +18.7) |

Home minus away: no-loss rate -8.0 points (95% interval -15.8 to +0.2), return per bet -9.2% of stake (95% interval -19.9 to +1.1).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 33 | 32 | 84.4% (80.8 to 100.0) | 81.1% (+3.3) | +6.3% (+1.0 to +45.7) |
| away | 38 | 37 | 91.9% (90.5 to 100.0) | 80.7% (+11.2) | +11.4% (+9.4 to +40.8) |
| home plus lines | 20 | 20 | 85.0% | 81.4% (+3.6) | +4.3% |
| away plus lines | 29 | 28 | 96.4% (94.4 to 100.0) | 81.2% (+15.2) | +17.7% (+13.0 to +43.7) |

Home minus away: no-loss rate -7.5 points (95% interval -12.3 to +9.5), return per bet -5.1% of stake (95% interval -12.9 to +17.4).

### No-loss calibration (since 20 Dec 2026; report only)

How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, from 4 weeks. A2's research rating has 116 graded offers; a review is due at 150.

**all three lists (one row per match and line)**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 838 | 75.6% | 78.5% (75.6 to 81.2) | +3.0 | 0.64 (0.60 to 0.68) |
| research | 475 | 76.7% | 79.8% (75.9 to 83.2) | +3.1 | 0.53 (0.45 to 0.65) |
| research, A2 | 116 | 76.7% | 82.8% (74.9 to 88.6) | +6.1 | 0.72 |
| research, C6S2 | 103 | 78.2% | 78.6% (69.8 to 85.5) | +0.4 | 0.50 |
| research, other | 256 | 76.0% | 78.9% (73.5 to 83.5) | +2.9 | 0.49 (0.41 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 62.6% of 139 | 74.2% of 186 | 82.3% of 283 | 85.8% of 211 | 100.0% of 19 |
| research | 76.2% of 84 | 79.7% of 79 | 81.6% of 136 | 80.5% of 113 | 79.4% of 63 |

**master**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 271 | 78.9% | 83.4% (78.5 to 87.4) | +4.5 | 0.53 (0.37 to 0.67) |
| research | 271 | 77.1% | 83.4% (78.5 to 87.4) | +6.3 | 0.53 (0.40 to 0.68) |
| research, A2 | 50 | 75.7% | 86.0% (73.8 to 93.0) | +10.3 | 0.83 |
| research, C6S2 | 34 | 78.1% | 88.2% (73.4 to 95.3) | +10.1 | 0.88 |
| research, other | 187 | 77.3% | 81.8% (75.7 to 86.7) | +4.5 | 0.45 (0.31 to 0.53) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 58.3% of 12 | 88.5% of 26 | 83.7% of 92 | 83.5% of 133 | 100.0% of 8 |
| research | 73.9% of 46 | 86.7% of 45 | 89.7% of 68 | 81.4% of 70 | 83.3% of 42 |

**cagey tier**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 476 | 77.9% | 81.7% (78.0 to 84.9) | +3.8 | 0.60 (0.56 to 0.63) |
| research | 397 | 76.0% | 80.6% (76.4 to 84.2) | +4.7 | 0.53 (0.46 to 0.63) |
| research, A2 | 76 | 77.3% | 84.2% (74.4 to 90.7) | +6.9 | 0.68 |
| research, C6S2 | 72 | 77.6% | 79.2% (68.4 to 86.9) | +1.5 | 0.51 |
| research, other | 249 | 75.1% | 79.9% (74.5 to 84.4) | +4.9 | 0.51 (0.43 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 66.7% of 21 | 76.3% of 97 | 82.3% of 186 | 84.6% of 156 | 100.0% of 16 |
| research | 76.1% of 92 | 83.1% of 59 | 80.4% of 92 | 85.6% of 97 | 77.2% of 57 |

**research list**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 466 | 73.3% | 75.8% (71.7 to 79.4) | +2.4 | 0.65 (0.60 to 0.72) |
| research | 175 | 79.9% | 77.7% (71.0 to 83.2) | -2.2 | 0.57 |
| research, A2 | 76 | 78.5% | 81.6% (71.4 to 88.7) | +3.1 | 0.75 |
| research, C6S2 | 72 | 80.6% | 75.0% (63.9 to 83.6) | -5.6 | 0.55 |
| research, other | 27 | 82.2% | 74.1% (55.3 to 86.8) | -8.1 | 0.46 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 63.6% of 129 | 71.7% of 113 | 82.5% of 137 | 87.7% of 81 | 100.0% of 6 |
| research | — | 76.0% of 25 | 74.0% of 73 | 80.4% of 46 | 83.9% of 31 |

## Picks still ungraded 48 hours after kickoff (since 20 Dec 2026; report only)

Matches with a pick on any list that kicked off more than 48 hours ago and have no verified result: postponed or moved matches, a late results source, or a team name no source matched. They are left out of every graded figure until a result arrives; after 60 days they are never graded.

Postponed and moved matches are named from the FotMob collector's stored fixture list and are not in the alert; their picks stay ungraded (a pick is graded only against the match it was priced for).

| kickoff (UTC) | league | match | lists | days left in result window | why |
|---|---|---|---|---|---|
| 2026-11-07 15:30 | Primeira Liga | Nacional v Académico de Viseu | cagey tier, research list | 15 | played 2026-11-08 15:30 UTC; the pick under that kickoff is graded |
| 2026-11-08 15:30 | Primeira Liga | Estoril v CS Maritimo | cagey tier, research list | 16 | postponed, now 2027-01-04 20:15 UTC (FotMob); not played yet |
| 2026-12-06 15:45 | Eredivisie | ADO Den Haag v Excelsior | master, cagey tier, research list | 44 | postponed (FotMob), no new date |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. 9 graded Championship master picks (review at 50): whether the league stays in the lists is Paul's decision; nothing switches automatically.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 12 | 83.3% | 81.9% | +1.5 | -0.015 |
| cagey tier | other leagues | 758 | 75.1% | 72.4% | +2.6 | +0.007 |
| research list | Championship | 12 | 91.7% | 79.9% | +11.8 | +0.163 |
| research list | other leagues | 927 | 69.7% | 70.5% | -0.8 | -0.010 |
| master | Championship | 9 | 88.9% | 83.3% | +5.6 | +0.042 |
| master | other leagues | 321 | 80.7% | 76.6% | +4.1 | +0.044 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 2 | 2 | 100.0% | 83.5% (+16.5) | 80.9% (+19.1) | +0.232 |
| cagey picks | 50 | 48 | 85.4% | 80.2% (+5.2) | — | +0.055 |

## Picks whose price drifted 0.5+ points against the bet, beside the rest (since 22 Dec 2026; report only)

The master and Lucky_Picks no longer skip a pick because its price moved against it (docs/plan.md, Decisions, "No price-drift skip, no fill below 0.75"), so this section shows how those picks do. Drifted against: Pinnacle's margin-free chance for the bet fell by 0.5 points or more between its earliest recorded price and the run. Only picks of runs made without the skip. Predicted is the no-loss each pick was ranked or scored by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| list | picks | count | graded | waiting | lost | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|---|---|
| master | drifted against | 0 | 0 | 0 | 0 | — | — (—) | — |
| master | the rest | 2 | 0 | 2 | 0 | — | — (—) | — |
| master | no recorded move | 0 | 0 | 0 | 0 | — | — (—) | — |
| Lucky_Picks | drifted against | 0 | 0 | 0 | 0 | — | — (—) | — |
| Lucky_Picks | the rest | 2 | 0 | 2 | 0 | — | — (—) | — |
| Lucky_Picks | no recorded move | 0 | 0 | 0 | 0 | — | — (—) | — |

## Master picks skipped for price drift (runs of 19-22 Dec 2026; report only)

The skip has been off since 22 Dec 2026; these are the offers the master withdrew while it was on, because Pinnacle's margin-free chance moved half a point or more (a point or more on 19-20 Dec 2026) against the bet since its earliest recorded price (master_shortlist_config.json price_drift; Lucky_Picks draws from the master only, so they were out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under the skip. Judge the skip by the match-level rows: one observation per fixture in both groups (a skipped match has no master pick and counts once, by its skipped offer with the highest predicted no-loss). The offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 6 | 6 | 0 | 83.3% | 78.3% (+5.1) | +0.134 |
| match level: master picks | 25 | 25 | 0 | 88.0% | 79.4% (+8.6) | +0.085 |
| offer level: skipped offers | 13 | 13 | 0 | 92.3% | 77.3% (+15.0) | +0.249 |
| offer level: master picks | 25 | 25 | 0 | 88.0% | 79.4% (+8.6) | +0.085 |

## Master picks skipped for the research gap (since 20 Dec 2026; report only)

Offers the master withdrew because the research view rated the line at least master_shortlist_config.json research_gap.min_points_above_cagey points safer than the cagey tier while the cagey tier rated it safer than Pinnacle's margin-free price (Lucky_Picks draws from the master only, so they are out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under this skip. Offers the price-drift skip withdrew are in that section, never here. Judge the skip by the match-level rows (one observation per fixture in both groups); the offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 1 | 1 | 0 | 100.0% | 82.2% (+17.8) | +0.258 |
| match level: master picks | 23 | 21 | 2 | 85.7% | 78.7% (+7.0) | +0.065 |
| offer level: skipped offers | 1 | 1 | 0 | 100.0% | 82.2% (+17.8) | +0.258 |
| offer level: master picks | 23 | 21 | 2 | 85.7% | 78.7% (+7.0) | +0.065 |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Rule local-research-no-loss-120-200-v1, live from Phase 12 step A4 until 20 Dec 2026; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **stopped on 20 Dec 2026 (the value list moved to the rule local-research-no-loss-120-150-v2, so no new run counts); last figures: 170 of 150 graded fixtures, 2 of 3 weeks**. Runs: {'runs': 33}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live until 20 Dec 2026) | 218 | 170 | 2 | 72.5% | 59.2% | -2.9% | 1.460 |
| v3 (replayed) | 218 | 170 | 2 | 68.8% | 68.3% | -4.1% | 1.483 |

Live minus v3, points (week-resampled 95%): no-loss rate +3.7 (+1.2 to +5.1); strict win rate -9.2 (-14.6 to -5.9); return per bet +1.2 (-2.7 to +3.5).

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 22}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 76 | 2 | 78.5% | 81.6% | +3.1 (+2.7 to +3.2) | +0.41%, n=75 | -1.39%, n=75 | 4.6% |
| C6S2 (replayed) | 76 | 2 | 79.9% | 78.9% | -0.9 (-1.1 to +1.9) | +0.77%, n=74 | -1.05%, n=74 | 1.4% |

Graded picks on both lists: 68; only A2's: 8; only C6S2's: 8.
C6S2's no-loss on the A2 list's picks: 79.8% predicted, gap +1.8 (+1.7 to +1.9) points.
A2 minus C6S2, points: no-loss rate +2.6 (+0.0 to +2.8); return per bet +3.2 (+0.0 to +3.5).

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1), live from Phase 12 step B8 until 16 Dec 2026; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **stopped on 16 Dec 2026 (A2 replaced C6S2 as the domestic research model, so no new run counts); last figures: 147 of 150 graded picks, 2 of 3 weeks**. Runs: {'runs': 18, 'A2 runs left out': 22}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live until 16 Dec 2026) | 147 | 99 | 2 | 68.7% | 57.8% | -5.4% | 1.491 |
| C6 (replayed) | 147 | 99 | 2 | 68.7% | 60.5% | -4.1% | 1.490 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0 (+0.0 to +0.0); return per bet -1.3 (-1.7 to -1.3).
(b) No-loss log loss, C6 minus C6S2, on 747 graded eligible bets (week-resampled 95%): -0.0070 (-0.0072 to -0.0046).

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 491 | 66.6% | +2.2 | +1.8 |
| ah_zero_minus | 220 | 56.8% | +4.9 | +0.7 |
| win | 36 | 55.6% | +2.5 | -1.4 |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 17. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 207 (126 priced by C6S2; gap check changed on 39).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 72 | 57 | 78 | 0 | 23 | 2 | -1.1 |
| C6 (replayed) | 87 | 50 | 70 | 0 | 13 | 3 | -1.6 |

Value-list advisory stakes on 417 picks: C6S2 170.00 units (268 staked), C6 replayed 167.95 units (224 staked); 223 picks staked differently, 50.84 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 196 (closes known for 149). Status: **collecting** (175 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 175 / 685 | 175 | 28 / 35 | -0.1 | -14.2 to +9.2 | 685 |
| Price movement | 175 / 685 | 148 | 16 / 34 | +2.4 | -12.3 to +11.5 | 1090 |
| Rest / congestion | 175 / 685 | 126 | 20 / 12 | -4.8 | -28.4 to +9.5 | 1423 |
| Table stakes | 175 / 685 | 175 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 114 / 685 | 111 | 28 / 25 | -3.1 | -19.6 to +7.8 | 528 |
| Research gap (since 15 Dec 2026, A2) | 50 / 685 | 50 | 13 / 1 | +15.3 | +1.5 to +18.9 | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only).
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 34 | 5 | 7.1 | -2.1 | -7.6 to +0.9 | -2.7 / +0.6 | collecting |
| GREEN | 38 | 5 | 8.5 | -3.5 | -6.9 to -1.6 | +0.3 / -3.7 | collecting |
| MIXED | 89 | 14 | 19.6 | -5.6 | -12.4 to -1.1 | -4.1 / -1.5 | collecting |
| No flags | 35 | 5 | 7.3 | -2.3 | -7.4 to +1.0 | -2.1 / -0.2 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 23 | 3 | 5.2 | -2.2 | -2.9 to -1.5 | -0.7 / -1.5 | collecting |
| the rest | 173 | 26 | 37.4 | -11.4 | -19.0 to -4.1 | -8.0 / -3.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 10 | 2 | 2.1 | -0.1 | -0.5 to +0.5 | -0.1 / -0.0 | collecting |
| the rest | 186 | 27 | 40.4 | -13.4 | -21.6 to -6.0 | -8.6 / -4.8 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 18 | 2 | 4.5 | -2.5 | -4.2 to -1.3 | -1.1 / -1.4 | collecting |
| the rest | 178 | 27 | 38.0 | -11.0 | -19.9 to -4.2 | -7.6 / -3.4 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 10 | 2 | 2.0 | +0.0 | -1.0 to +0.5 | +0.0 / -0.0 | collecting |
| the rest | 186 | 27 | 40.6 | -13.6 | -22.5 to -5.9 | -8.7 / -4.8 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 22 | 8 | 5.8 | +2.2 | -1.8 to +9.0 | -0.5 / +2.6 | collecting |
| the rest | 174 | 21 | 36.7 | -15.7 | -25.7 to -5.7 | -8.2 / -7.5 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 39 | 5 | 8.5 | -3.5 | -8.7 to +0.6 | -1.8 / -1.6 | collecting |
| the rest | 157 | 24 | 34.1 | -10.1 | -17.9 to -3.3 | -6.9 / -3.2 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 196 | 29 | 42.5 | -13.5 | -21.8 to -6.2 | -8.7 / -4.9 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 196 | 29 | 42.5 | -13.5 | -21.8 to -6.2 | -8.7 / -4.9 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 13 | 4 | 2.5 | +1.5 | -0.5 to +3.4 | +0.0 / +1.5 | collecting |
| the rest | 37 | 3 | 7.3 | -4.3 | -7.6 to -1.0 | +0.0 / -4.3 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 49 | 7 | 9.6 | -2.6 | -3.7 to -1.5 | +0.0 / -2.6 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 34 | 5 | 7.3 | -2.3 | -2.4 to -2.2 | -2.1 / -0.2 | collecting |
| the rest | 162 | 24 | 35.2 | -11.2 | -20.7 to -3.9 | -6.6 / -4.6 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 29 | 4 | 6.8 | -2.8 | -5.0 to -0.7 | -0.3 / -2.4 | collecting |
| the rest | 167 | 25 | 35.8 | -10.8 | -20.9 to -3.8 | -8.4 / -2.4 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 7 | 1 | 1.3 | -0.3 | -0.3 to -0.2 | +0.0 / -0.3 | collecting |
| the rest | 189 | 28 | 41.3 | -13.3 | -21.7 to -6.0 | -8.7 / -4.6 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 15 | 1 | 3.3 | -2.3 | -2.4 to -2.2 | -0.5 / -1.8 | collecting |
| the rest | 181 | 28 | 39.3 | -11.3 | -20.7 to -4.0 | -8.2 / -3.0 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 195 | 29 | 42.3 | -13.3 | -21.8 to -6.0 | -8.5 / -4.9 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 10 | 4 | 2.6 | +1.4 | -0.7 to +4.5 | +0.8 / +0.6 | collecting |
| the rest | 186 | 25 | 40.0 | -15.0 | -24.0 to -6.0 | -9.5 / -5.5 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 24 | 5 | 5.4 | -0.4 | -1.9 to +1.2 | -0.8 / +0.4 | collecting |
| the rest | 172 | 24 | 37.2 | -13.2 | -22.4 to -5.2 | -7.9 / -5.2 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 17 | 4 | 4.1 | -0.1 | -0.7 to +1.1 | -0.7 / +0.6 | collecting |
| the rest | 179 | 25 | 38.4 | -13.4 | -21.7 to -5.2 | -8.0 / -5.4 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 19 | 3 | 4.6 | -1.6 | -3.8 to -0.3 | -0.4 / -1.3 | collecting |
| the rest | 177 | 26 | 37.9 | -11.9 | -21.7 to -4.2 | -8.3 / -3.6 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 21 | 5 | 4.4 | +0.6 | -0.6 to +1.7 | -0.8 / +1.4 | collecting |
| the rest | 175 | 24 | 38.1 | -14.1 | -22.6 to -5.9 | -7.9 / -6.2 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 26 | 7 | 6.0 | +1.0 | -0.7 to +2.7 | -0.9 / +1.8 | collecting |
| the rest | 170 | 22 | 36.5 | -14.5 | -23.1 to -5.9 | -7.8 / -6.7 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 36 | 9 | 8.7 | +0.3 | -4.0 to +6.4 | +0.3 / +0.0 | collecting |
| the rest | 160 | 20 | 33.8 | -13.8 | -25.2 to -2.5 | -9.0 / -4.9 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 9 | 2 | 2.3 | -0.3 | -1.7 to +1.5 | -0.2 / -0.1 | collecting |
| the rest | 187 | 27 | 40.2 | -13.2 | -21.9 to -4.6 | -8.5 / -4.8 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 15 | 3 | 2.9 | +0.1 | +0.1 to +0.1 | -0.9 / +1.0 | collecting |
| the rest | 181 | 26 | 39.6 | -13.6 | -21.8 to -6.2 | -7.8 / -5.9 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 23 | 3 | 4.9 | -1.9 | -2.6 to -1.3 | -0.5 / -1.4 | collecting |
| the rest | 173 | 26 | 37.6 | -11.6 | -21.2 to -4.9 | -8.2 / -3.4 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 21 | 3 | 4.4 | -1.4 | -4.1 to +1.3 | -0.9 / -0.5 | collecting |
| the rest | 175 | 26 | 38.1 | -12.1 | -21.4 to -5.2 | -7.8 / -4.4 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 34 | 5 | 7.1 | -2.1 | -7.6 to +0.9 | -2.7 / +0.6 | collecting |
| the rest | 162 | 24 | 35.4 | -11.4 | -16.1 to -6.2 | -6.0 / -5.5 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 6 | 1 | 1.2 | -0.2 | -0.3 to -0.1 | +0.0 / -0.2 | collecting |
| absences against the pick, MIXED (amber) | 28 | 4 | 6.1 | -2.1 | -2.2 to -1.9 | -2.1 / +0.0 | collecting |
| absences for the pick, GREEN | 4 | 1 | 1.0 | -0.0 | -0.5 to +0.4 | -0.2 / +0.1 | collecting |
| absences for the pick, MIXED (amber) | 25 | 3 | 5.7 | -2.7 | -3.7 to -1.7 | -0.1 / -2.6 | collecting |
| absences captured, neither way | 66 | 12 | 14.4 | -2.4 | -4.6 to -1.1 | -0.2 / -2.2 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 20 | 5 | 4.2 | +0.8 | -1.2 to +4.3 | -0.6 / +1.3 | collecting |
| the rest (or no close) | 176 | 24 | 38.3 | -14.3 | -22.7 to -5.3 | -8.1 / -6.2 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 776; CLV -1.89% ± 0.35% (n=467); realised profit per bet +0.71% ± 4.32% (n=770).

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-150-v7 (active) | +11.73% ± 16.24% (n=31) | n/a (0) | +11.73% ± 16.24% (n=31) |
| no-loss-market-reference-120-200-v6 | -1.14% ± 5.58% (n=483) | +18.91% ± 33.52% (n=8) | -1.48% ± 5.64% (n=475) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.89% ± 0.35% (n=467) | +0.71% ± 4.32% (n=770) |
| value | -1.77% ± 0.32% (n=495) | -0.75% ± 4.39% (n=939) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.83% ± 0.24% (n=962) | -0.09% ± 3.10% (n=1709) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.91% ± 0.24% (n=910) | -1.41% ± 3.35% (n=1467) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.81% ± 0.25% (n=881) | -0.15% ± 3.48% (n=1448) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.21% ± 0.48% (n=175) | +5.24% ± 7.10% (n=311) |
| Q2 | -1.99% ± 0.44% (n=175) | -0.21% ± 7.28% (n=316) |
| Q3 | -1.47% ± 0.54% (n=151) | +4.39% ± 7.16% (n=318) |
| Q4 | -1.51% ± 0.44% (n=212) | -5.39% ± 7.35% (n=316) |
| Q5 most open | -1.91% ± 0.71% (n=187) | -3.89% ± 6.65% (n=316) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.80% ± 0.29% (n=713) | -1.89% ± 3.72% (n=1267) |
| yes | -1.93% ± 0.38% (n=249) | +5.07% ± 5.47% (n=442) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.24% (n=911) | -0.55% ± 3.21% (n=1609) |
| yes | -2.67% ± 1.04% (n=51) | +7.29% ± 11.78% (n=100) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.27% (n=771) | -1.91% ± 3.50% (n=1379) |
| yes | -2.03% ± 0.44% (n=191) | +7.51% ± 6.59% (n=330) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.84% ± 0.25% (n=892) | -0.69% ± 3.24% (n=1581) |
| yes | -1.66% ± 0.55% (n=70) | +7.28% ± 10.31% (n=128) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.83% ± 0.24% (n=962) | -0.09% ± 3.10% (n=1709) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.77% ± 0.32% (n=495) | -0.75% ± 4.39% (n=939) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-150-v7 | -1.55% ± 1.16% (n=31) | +11.73% ± 16.24% (n=31) |
| no-loss-market-reference-120-200-v6 | -2.02% ± 0.40% (n=359) | -1.14% ± 5.58% (n=483) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.94% ± 0.35% (n=454) | +0.13% ± 4.40% (n=747) |
| n/a | -1.77% ± 0.32% (n=495) | -0.75% ± 4.39% (n=939) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (27 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts (-7.0 to +28.7) | +9.2% (-11.7 to +38.9) | -0.2% (-0.7 to +1.1) |
| pooled: rest | 809 | 7 | 75.3% | 73.5% | +1.9 pts (-1.5 to +4.9) | +0.9% (-3.2 to +4.9) | -2.0% (-2.4 to -1.5) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts (-2.1 to +28.7) | +12.3% (-4.4 to +38.9) | -0.6% (-1.1 to +1.1) |
| cagey tier: rest | 745 | 7 | 75.0% | 73.4% | +1.6 pts (-1.7 to +4.7) | +0.3% (-4.5 to +4.6) | -2.0% (-2.5 to -1.4) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 320 | 6 | 80.9% | 78.3% | +3.8 pts (-1.1 to +7.6) | +4.0% (-0.8 to +9.6) | -2.1% (-2.5 to -1.8) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 7504 (7504 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.21% ± 2.06% (n=6937); plus lines only: +1.49% ± 1.59% (n=4241).

- balanced: +0.43% ± 2.28% (n=5592)
- low_total: -0.19% ± 5.56% (n=1000)
- high_draw: +0.19% ± 2.85% (n=3706)
- even_odds: -0.33% ± 4.57% (n=1446)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 512, pending 5, graded 507, excluded 88.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 39 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 25 | 28.0% [18.8%, 43.8%] | 27.5% | 30.8% | 4.0% [0.0%, 12.5%] | 8.8% | 10.3% |
| Q2 | 64 | 28.1% [23.4%, 34.8%] | 31.4% | 33.9% | 1.6% [0.0%, 4.7%] | 11.1% | 12.3% |
| Q3 | 108 | 31.5% [20.6%, 43.4%] | 34.9% | 36.8% | 12.0% [5.3%, 19.0%] | 13.7% | 14.5% |
| Q4 | 172 | 37.8% [31.2%, 42.5%] | 40.5% | 41.4% | 16.9% [10.7%, 23.3%] | 18.3% | 18.3% |
| Q5 most open | 138 | 44.9% [42.6%, 47.9%] | 54.4% | 55.4% | 29.7% [27.1%, 34.2%] | 31.7% | 32.3% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6500 | 0.6531 | +3.053 [+0.362, +6.411] (n=507) |
| 3+ margin | 0.4211 | 0.4234 | +2.329 [-0.768, +5.587] (n=507) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.237% [+0.639, +5.610] (n=5070)
- at the uncorrected fair price: +4.072% [+1.488, +6.514] (n=5070)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
