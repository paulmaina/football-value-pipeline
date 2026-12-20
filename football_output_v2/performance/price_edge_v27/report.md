# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 465 | -1.7% | -2.1% to -1.4% | 28% | 899 | -1.3% | -5.8% to +3.1% |
| value shortlist | per fixture (a match's picks averaged) | 293 | -1.7% | -2.0% to -1.3% | 21% | 476 | -1.1% | -5.8% to +3.7% |
| cagey tier | per pick | 432 | -1.9% | -2.3% to -1.5% | 27% | 730 | +0.5% | -4.6% to +5.6% |
| cagey tier | per fixture (a match's picks averaged) | 289 | -1.9% | -2.3% to -1.5% | 25% | 436 | +1.5% | -3.3% to +6.4% |
| master (live) | per pick | 218 | -2.0% | -2.4% to -1.5% | 22% | 299 | +4.4% | -1.7% to +10.5% |
| master (live) | per fixture (a match's picks averaged) | 218 | -2.0% | -2.4% to -1.5% | 22% | 299 | +4.4% | -1.7% to +10.5% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 119 of 132 graded master and cagey picks kicking off in the 7 days to 2026-12-20 have a Pinnacle close (90%; floor 80%). master: 35 of 43. cagey tier: 84 of 89.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1164 of 1997 graded picks on the four lists have a real Pinnacle close (58%). 241 of 256 graded picks kicking off in the 7 days to 2026-12-20 have a real Pinnacle close (94%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.7% to +0.5%, 213 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -3.0% to -0.4%; 31 and 75 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.7%, 418 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.7%, 95% interval -2.3% to +2.3%; 28 and 159 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 450 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.1%, 95% interval -1.5% to +1.7%; 34 and 173 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 65 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.1% (27 and 17 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 299 | 299 | 5 | 213 (71%) | closing collector 204, closing collector, 1X2 (same settlement) 8, line history 1 | -0.1% (213) | -0.7% to +0.5% | -1.9% (213) | -2.5% to -1.3% | 3.40% (205) | -0.17 (213) | -0.6 to +0.3 | 10 of 22 (45%; —) |
| cagey tier | 730 | 436 | 6 | 428 (59%) | closing collector 405, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (418) | -0.6% to +0.7% | -1.9% (428) | -2.5% to -1.2% | 3.27% (395) | -0.13 (417) | -0.5 to +0.2 | 17 of 43 (40%; —) |
| research list | 899 | 476 | 6 | 458 (51%) | closing collector 434, closing collector, 1X2 (same settlement) 23, line history 1 | +0.2% (450) | -0.2% to +0.5% | -1.8% (458) | -2.2% to -1.5% | 3.10% (418) | +0.00 (441) | -0.3 to +0.2 | 21 of 47 (45%; —) |
| Lucky_Picks | 69 | 69 | 2 | 65 (94%) | closing collector 63, closing collector, 1X2 (same settlement) 2 | +0.2% (65) | — | -1.6% (65) | — | 3.41% (63) | +0.09 (65) | — | 13 of 25 (52%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 94 | 5 | 75 (80%) | +0.3% (75) | -0.5% to +1.3% | -1.5% (75) | -2.3% to -0.4% | 3.41% (71) |
| master | 2-4h | 83 | 5 | 61 (73%) | -0.4% (61) | -1.3% to +0.4% | -2.2% (61) | -3.0% to -1.4% | 3.37% (59) |
| master | 4-8h | 62 | 5 | 46 (74%) | +0.3% (46) | -0.5% to +1.3% | -1.5% (46) | -2.3% to -0.5% | 3.49% (44) |
| master | 8h+ | 60 | 5 | 31 (52%) | -1.1% (31) | -1.8% to -0.3% | -2.9% (31) | -3.5% to -2.0% | 3.31% (31) |
| cagey tier | <2h | 219 | 6 | 162 (74%) | +0.4% (159) | -0.6% to +1.6% | -1.5% (162) | -2.5% to -0.3% | 3.27% (155) |
| cagey tier | 2-4h | 224 | 6 | 112 (50%) | -0.4% (111) | -1.0% to +1.5% | -2.3% (112) | -2.9% to -0.5% | 3.33% (106) |
| cagey tier | 4-8h | 189 | 5 | 123 (65%) | -0.1% (120) | -0.7% to +0.4% | -2.0% (123) | -2.6% to -1.4% | 3.26% (109) |
| cagey tier | 8h+ | 98 | 6 | 31 (32%) | -0.3% (28) | -1.0% to +2.0% | -2.1% (31) | -2.6% to +0.0% | 3.13% (25) |
| research list | <2h | 265 | 6 | 175 (66%) | +0.3% (173) | -0.1% to +0.7% | -1.7% (175) | -2.0% to -1.4% | 3.06% (165) |
| research list | 2-4h | 262 | 6 | 126 (48%) | -0.3% (125) | -0.8% to +0.3% | -2.3% (126) | -2.8% to -1.7% | 3.21% (117) |
| research list | 4-8h | 242 | 6 | 120 (50%) | +0.4% (118) | -0.4% to +0.9% | -1.6% (120) | -2.4% to -1.0% | 3.08% (104) |
| research list | 8h+ | 130 | 6 | 37 (28%) | +0.3% (34) | -1.0% to +1.7% | -2.0% (37) | -3.1% to -0.5% | 2.94% (32) |
| Lucky_Picks | <2h | 18 | 2 | 17 (94%) | +0.4% (17) | — | -1.4% (17) | — | 3.39% (16) |
| Lucky_Picks | 2-4h | 14 | 2 | 13 (93%) | -0.1% (13) | — | -2.0% (13) | — | 3.62% (13) |
| Lucky_Picks | 4-8h | 9 | 2 | 8 (89%) | -0.9% (8) | — | -2.5% (8) | — | 3.34% (8) |
| Lucky_Picks | 8h+ | 28 | 2 | 27 (96%) | +0.5% (27) | — | -1.2% (27) | — | 3.34% (26) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 40 | 40 | 5 | 22 (55%) | closing collector 21, line history 1 | +0.1% (22) | -1.1% to +1.7% | -1.6% (22) | -2.7% to -0.1% | 3.21% (22) | +0.03 (22) | -0.8 to +1.2 | 0 of 1 (0%; —) |
| master | La Liga | 38 | 38 | 5 | 26 (68%) | closing collector 25, closing collector, 1X2 (same settlement) 1 | -0.1% (26) | -1.2% to +1.1% | -1.8% (26) | -2.9% to -0.6% | 3.11% (25) | -0.17 (26) | -0.9 to +0.6 | 0 of 3 (0%; —) |
| master | Bundesliga | 25 | 25 | 5 | 15 (60%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +1.0% (15) | -0.7% to +5.1% | -0.8% (15) | -2.3% to +3.2% | 3.20% (14) | +0.56 (15) | -0.7 to +3.4 | 1 of 2 (50%; —) |
| master | Serie A | 31 | 31 | 5 | 24 (77%) | closing collector 23, closing collector, 1X2 (same settlement) 1 | +0.0% (24) | -1.3% to +1.2% | -1.7% (24) | -3.0% to -0.6% | 3.07% (23) | -0.07 (24) | -1.1 to +0.8 | 1 of 3 (33%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 21 | 21 | 5 | 12 (57%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | +0.6% (12) | -1.9% to +3.5% | -1.4% (12) | -3.9% to +1.4% | 3.67% (11) | +0.27 (12) | -1.4 to +2.1 | 1 of 1 (100%; —) |
| master | Primeira Liga | 22 | 22 | 4 | 19 (86%) | closing collector 19 | -0.5% (19) | -1.9% to +0.8% | -2.1% (19) | -3.6% to -0.8% | 3.50% (19) | -0.30 (19) | -1.4 to +0.7 | 1 of 2 (50%; —) |
| master | Super Lig | 27 | 27 | 5 | 14 (52%) | closing collector 14 | -0.5% (14) | -2.0% to +0.4% | -2.4% (14) | -4.0% to -1.5% | 3.45% (14) | -0.29 (14) | -1.6 to +0.3 | 0 of 2 (0%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 111 | 62 | 6 | 55 (50%) | closing collector 50, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (51) | +0.2% to +1.3% | -0.9% (55) | -1.6% to -0.5% | 3.00% (51) | +0.34 (55) | -0.1 to +0.7 | 2 of 5 (40%; —) |
| cagey tier | La Liga | 90 | 51 | 6 | 53 (59%) | closing collector 53 | -0.1% (53) | -0.8% to +1.0% | -1.9% (53) | -2.6% to -0.7% | 3.07% (52) | -0.43 (52) | -0.7 to +0.1 | 3 of 7 (43%; —) |
| cagey tier | Bundesliga | 69 | 41 | 6 | 33 (48%) | closing collector 31, closing collector, 1X2 (same settlement) 2 | +0.2% (32) | -2.3% to +2.5% | -1.7% (33) | -4.2% to +0.5% | 3.09% (30) | +0.06 (32) | -1.7 to +1.8 | 0 of 6 (0%; —) |
| cagey tier | Serie A | 85 | 47 | 6 | 48 (56%) | closing collector 44, closing collector, 1X2 (same settlement) 4 | +0.6% (48) | -0.2% to +1.3% | -1.1% (48) | -2.0% to -0.5% | 2.95% (42) | +0.41 (46) | -0.2 to +1.0 | 0 of 4 (0%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 67 | 38 | 5 | 36 (54%) | closing collector 30, closing collector, 1X2 (same settlement) 6 | +0.7% (32) | -1.2% to +2.5% | -1.3% (36) | -2.9% to -0.1% | 3.53% (27) | +0.58 (33) | -0.7 to +2.1 | 2 of 3 (67%; —) |
| cagey tier | Primeira Liga | 48 | 34 | 5 | 32 (67%) | closing collector 32 | -0.8% (32) | -2.2% to +0.8% | -2.7% (32) | -4.2% to -1.0% | 3.38% (32) | -0.45 (32) | -1.4 to +0.6 | 1 of 3 (33%; —) |
| cagey tier | Super Lig | 77 | 40 | 6 | 29 (38%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.1% to +1.6% | -1.9% (29) | -3.1% to -0.8% | 3.34% (26) | -0.46 (27) | -1.7 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 125 | 64 | 6 | 61 (49%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (58) | +0.2% to +0.9% | -1.3% (61) | -1.7% to -0.9% | 2.85% (56) | +0.19 (59) | -0.0 to +0.4 | 4 of 6 (67%; —) |
| research list | La Liga | 108 | 56 | 6 | 59 (55%) | closing collector 58, closing collector, 1X2 (same settlement) 1 | +0.1% (59) | -0.5% to +0.8% | -1.8% (59) | -2.4% to -1.1% | 2.91% (55) | -0.05 (56) | -0.5 to +0.4 | 2 of 7 (29%; —) |
| research list | Bundesliga | 91 | 51 | 6 | 45 (49%) | closing collector 42, closing collector, 1X2 (same settlement) 3 | +0.7% (44) | -0.0% to +1.9% | -1.3% (45) | -2.1% to -0.2% | 2.82% (41) | +0.42 (44) | -0.1 to +1.3 | 1 of 7 (14%; —) |
| research list | Serie A | 102 | 52 | 6 | 54 (53%) | closing collector 51, closing collector, 1X2 (same settlement) 3 | +0.1% (54) | -0.6% to +0.7% | -1.8% (54) | -2.5% to -1.1% | 2.89% (49) | +0.02 (52) | -0.5 to +0.6 | 1 of 4 (25%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 85 | 47 | 6 | 42 (49%) | closing collector 38, closing collector, 1X2 (same settlement) 4 | +0.3% (40) | -0.9% to +1.9% | -2.0% (42) | -3.2% to -0.6% | 3.34% (35) | +0.08 (39) | -0.9 to +0.9 | 3 of 4 (75%; —) |
| research list | Primeira Liga | 55 | 34 | 5 | 31 (56%) | closing collector 31 | -0.4% (31) | -1.7% to +0.8% | -2.4% (31) | -3.7% to -1.4% | 3.29% (31) | -0.17 (31) | -1.1 to +0.5 | 2 of 3 (67%; —) |
| research list | Super Lig | 88 | 43 | 6 | 37 (42%) | closing collector 36, closing collector, 1X2 (same settlement) 1 | -0.7% (35) | -2.0% to +0.3% | -2.9% (37) | -4.3% to -1.8% | 3.32% (32) | -0.59 (33) | -1.5 to +0.0 | 0 of 2 (0%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 4 | 4 | 2 | 4 (100%) | closing collector 4 | +1.6% (4) | — | -0.3% (4) | — | 3.35% (4) | +1.09 (4) | — | 0 of 1 (0%; —) |
| Lucky_Picks | La Liga | 7 | 7 | 2 | 7 (100%) | closing collector 7 | +1.1% (7) | — | -0.4% (7) | — | 3.09% (7) | +0.73 (7) | — | 0 of 4 (0%; —) |
| Lucky_Picks | Bundesliga | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -0.1% (4) | — | -1.8% (4) | — | 3.34% (4) | -0.15 (4) | — | 1 of 1 (100%; —) |
| Lucky_Picks | Serie A | 8 | 8 | 2 | 8 (100%) | closing collector 8 | +1.3% (8) | — | -0.2% (8) | — | 3.18% (8) | +1.02 (8) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 5 | 5 | 2 | 5 (100%) | closing collector 5 | -0.1% (5) | — | -1.8% (5) | — | 3.53% (5) | +0.04 (5) | — | 3 of 3 (100%; —) |
| Lucky_Picks | Super Lig | 5 | 5 | 2 | 4 (80%) | closing collector 4 | -0.3% (4) | — | -2.1% (4) | — | 3.39% (4) | -0.04 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Championship | 7 | 7 | 1 | 6 (86%) | closing collector 6 | -1.0% (6) | — | -2.6% (6) | — | 3.53% (6) | -0.78 (6) | — | 6 of 6 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 56, forward holdout 108, forward holdout 2 119; cagey tier: cagey refit forward holdout 126, forward holdout 353, forward holdout 2 258; research list: cagey refit forward holdout 133, forward holdout 466, forward holdout 2 269; Lucky_Picks: cagey refit forward holdout 41, forward holdout 2 41. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2932 captured recommendations; 2879 graded; 487 distinct fixtures.
cagey: 2395 captured recommendations; 2343 graded; 447 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 463 graded picks with mean CLV -1.82% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-20T07:33:24.002018+00:00. Frozen v27 picks: 912.

**Mean CLV vs Pinnacle close:** -1.82% ± 0.34% (n=463). **Flat-stake profit per bet:** -1.34% ± 4.54% (n=899).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.89% ± 0.33% (n=437) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.57% ± 0.33% (n=344) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.81% ± 0.37% (n=413) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.54% ± 0.46% (n=259) |
| underdog | -2.10% ± 0.52% (n=187) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.40% (n=351) |
| yes | -2.01% ± 0.61% (n=112) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.81% ± 0.34% (n=443) |
| yes | -2.04% ± 1.78% (n=20) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.38% (n=377) |
| yes | -2.11% ± 0.73% (n=86) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.80% ± 0.35% (n=432) |
| yes | -2.08% ± 1.05% (n=31) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.05% ± 0.56% (n=142) |
| no tag | -1.71% ± 0.42% (n=321) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.18% ± 0.77% (n=80) |
| Q2 | -1.87% ± 0.66% (n=68) |
| Q3 | -1.96% ± 0.70% (n=87) |
| Q4 | -1.55% ± 0.78% (n=85) |
| Q5 most open | -1.37% ± 0.91% (n=81) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.87% ± 0.40% (n=283) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 307; CLV -1.98% ± 0.45% (n=218); realised profit per bet +4.42% ± 6.10% (n=299). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.97% (n=59) | +6.76% ± 15.26% (n=79) |
| safe | -2.17% ± 0.50% (n=159) | +3.58% ± 6.25% (n=220) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.11% ± 0.61% (n=87) | +1.77% ± 8.63% (n=135) |
| both agree | -1.61% ± 1.22% (n=25) | +22.54% ± 12.49% (n=31) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -5.11% (n=1) | +20.37% (n=1) |
| research too optimistic | -2.16% ± 1.26% (n=31) | +1.95% ± 20.11% (n=38) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Each run's six Lucky_Picks, graded as the master, from runs since 2026-12-09, each run under the rule it drew by (since 17 Dec 2026 lucky-picks-v7: one set per betting round, graded once, as it stood before its first kickoff; v6 of 16 Dec: plus lines first, then research agreement; v4 and v5 of 15 Dec: research agreement first; before them, six at random from the master). Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 69 | 81.2% | 69.6% | +2.47% ± 12.13% (n=69) | -1.56% ± 0.64% (n=66) |
| master, same runs | 89 | 83.1% | 74.2% | +6.75% ± 10.53% (n=89) | -1.47% ± 0.60% (n=87) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: no set settled yet (3 waiting).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-19 10:56 | 6 | waiting for results (5 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-19 09:25 | 6 | a pick was archived too late to count (1 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-18 07:06 | 6 | a pick was archived too late to count (4 graded) | — | — | — | +0.00 | +0.00 |

### Lucky_Picks by tier (lucky-picks-v4, lucky-picks-v5, lucky-picks-v6, lucky-picks-v7, lucky-picks-v8, lucky-picks-v9, since 15 Dec 2026; report only)

A test of whether picks both views back do better. "both agree": from the cagey tier, with the research model close to it on the same line and the research list not on the other team; "cagey-backed": the other cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard's (raw: against the raw Pinnacle close; margin-free: against the close with its margin removed). 6 graded "both agree" and 4 graded "cagey-backed" picks (review at 150 each).

| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| both agree | 8 | 6 | 100.0% | 83.0% (+17.0) | +20.7% | -0.0%, n=5 | -1.6%, n=5 |
| cagey-backed | 4 | 4 | 75.0% | 82.1% (-7.1) | -12.8% | -1.2%, n=3 | -2.9%, n=3 |
| research fill | 0 | 0 | — | — | — | — | — |
| master's other picks | 8 | 6 | 100.0% | 82.8% (+17.2) | +16.7% | -0.2%, n=3 | -2.1%, n=3 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change decide when the review is due; the second master table includes the picks the rule was chosen on and never triggers it (intervals: whole kickoff weeks resampled). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". The master has 11 graded plus-line and 8 graded other-line picks from runs since 16 Dec 2026 (review at 150 in each group).

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 12 | 10 | 90.0% | 82.6% (+7.4) | +7.3% | -0.5%, n=8 | -2.1%, n=8 |
| other | 0 | 0 | — | — | — | — | — |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 16 | 11 | 81.8% | 82.0% (-0.2) | -0.5% | +0.1%, n=9 |
| other | 10 | 8 | 100.0% | 80.8% (+19.2) | +23.8% | +2.0%, n=5 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 151 | 145 | 86.2% (79.7 to 91.5) | 78.8% (+7.4) | +9.7% (+0.8 to +19.4) | -0.1% (-0.6 to +0.2), n=108 |
| other | 97 | 95 | 78.9% (67.6 to 85.0) | 78.7% (+0.2) | -1.7% (-10.9 to +5.2) | -0.5% (-1.9 to +1.2), n=64 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 0 | 0 | — | — | — | — | — |
| Tier 1 plus | 8 | 6 | 100.0% | 83.0% (+17.0) | +20.7% | -0.0%, n=5 | -1.6%, n=5 |
| Tier 2 plus | 4 | 4 | 75.0% | 82.1% (-7.1) | -12.8% | -1.2%, n=3 | -2.9%, n=3 |
| Tier 1 other | 0 | 0 | — | — | — | — | — |
| Tier 2 other | 0 | 0 | — | — | — | — | — |
| Tier 3 plus | 0 | 0 | — | — | — | — | — |
| Tier 3 other | 0 | 0 | — | — | — | — | — |
| Fill | 0 | 0 | — | — | — | — | — |

### Home against away picks (since 19 Dec 2026; report only)

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 10 | 6 | 100.0% | 83.5% (+16.5) | +15.2% |
| away | 5 | 5 | 100.0% | 83.7% (+16.3) | +19.0% |
| home plus lines | 4 | 2 | 100.0% | 84.5% (+15.5) | +21.4% |
| away plus lines | 5 | 5 | 100.0% | 83.7% (+16.3) | +19.0% |

Home minus away: no-loss rate +0.0 points (no interval under three kickoff weeks), return per bet -3.8% of stake (no interval under three kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 133 | 128 | 80.5% (70.4 to 89.5) | 78.2% (+2.3) | +1.5% (-9.8 to +12.5) |
| away | 115 | 112 | 86.6% (82.2 to 88.9) | 79.5% (+7.2) | +9.4% (+5.4 to +11.2) |
| home plus lines | 66 | 63 | 82.5% (72.2 to 92.9) | 78.0% (+4.6) | +4.0% (-11.4 to +21.1) |
| away plus lines | 85 | 82 | 89.0% (81.5 to 92.5) | 79.4% (+9.7) | +14.1% (+5.7 to +18.6) |

Home minus away: no-loss rate -6.1 points (95% interval -14.2 to +2.8), return per bet -7.9% of stake (95% interval -19.3 to +3.2).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 30 | 28 | 82.1% | 81.1% (+1.0) | +3.1% |
| away | 28 | 28 | 89.3% | 81.1% (+8.2) | +7.9% |
| home plus lines | 19 | 17 | 82.4% | 81.2% (+1.1) | +0.9% |
| away plus lines | 21 | 21 | 95.2% | 81.5% (+13.8) | +17.7% |

Home minus away: no-loss rate -7.1 points (no interval under three kickoff weeks), return per bet -4.8% of stake (no interval under three kickoff weeks).

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. 9 graded Championship master picks (review at 50): whether the league stays in the lists is Paul's decision; nothing switches automatically.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 12 | 83.3% | 81.9% | +1.5 | -0.015 |
| cagey tier | other leagues | 718 | 74.7% | 72.1% | +2.6 | +0.005 |
| research list | Championship | 12 | 91.7% | 79.9% | +11.8 | +0.163 |
| research list | other leagues | 887 | 68.9% | 70.1% | -1.3 | -0.016 |
| master | Championship | 9 | 88.9% | 83.3% | +5.6 | +0.042 |
| master | other leagues | 290 | 80.3% | 76.3% | +4.0 | +0.044 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 1 | 0 | — | — (—) | — (—) | — |
| cagey picks | 25 | 19 | 89.5% | 81.5% (+8.0) | — | +0.097 |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (135 of 150 graded fixtures, 2 of 3 weeks)**. Runs: {'runs': 32}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 183 | 135 | 2 | 69.9% | 57.9% | -5.2% | 1.474 |
| v3 (replayed) | 183 | 135 | 2 | 65.0% | 65.0% | -8.2% | 1.496 |

Live minus v3, points (week-resampled 95%): no-loss rate +4.9 (+4.3 to +5.1); strict win rate -7.1 (-10.6 to -5.9); return per bet +3.0 (+1.8 to +3.5).

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 13}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 36 | 1 | 78.6% | 75.0% | -3.6 | +0.22%, n=35 | -1.63%, n=35 | -4.2% |
| C6S2 (replayed) | 36 | 1 | 80.1% | 72.2% | -7.9 | +0.66%, n=34 | -1.22%, n=34 | -7.8% |

Graded picks on both lists: 32; only A2's: 4; only C6S2's: 4.
C6S2's no-loss on the A2 list's picks: 80.1% predicted, gap -5.1 points.
A2 minus C6S2, points: no-loss rate +2.8; return per bet +3.6.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (147 of 150 graded picks, 2 of 3 weeks)**. Runs: {'runs': 18, 'A2 runs left out': 13}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 147 | 99 | 2 | 68.7% | 57.8% | -5.4% | 1.491 |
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

Graded master picks with a heads-up: 165 (closes known for 118). Status: **collecting** (144 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 144 / 685 | 144 | 26 / 27 | -2.6 | -19.4 to +8.4 | 685 |
| Price movement | 144 / 685 | 118 | 16 / 18 | +9.5 | -4.1 to +16.2 | 1090 |
| Rest / congestion | 144 / 685 | 107 | 16 / 9 | +1.0 | -23.7 to +13.3 | 1423 |
| Table stakes | 144 / 685 | 144 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 83 / 685 | 80 | 24 / 18 | -1.7 | -20.7 to +9.9 | 528 |
| Research gap (since 15 Dec 2026, A2) | 19 / 685 | 19 | 4 / 0 | too few flags | n/a | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only).
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 32 | 5 | 6.8 | -1.8 | -7.6 to +1.9 | -2.7 / +1.0 | collecting |
| GREEN | 30 | 5 | 6.8 | -1.8 | -2.8 to -1.1 | +0.7 / -2.4 | collecting |
| MIXED | 69 | 9 | 15.6 | -6.6 | -12.1 to -3.1 | -3.1 / -3.4 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -1.9 / -0.3 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 19 | 3 | 4.3 | -1.3 | -2.0 to -0.6 | -0.7 / -0.7 | collecting |
| the rest | 146 | 21 | 31.9 | -10.9 | -17.5 to -4.7 | -6.4 / -4.5 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 7 | 1 | 1.5 | -0.5 | -0.6 to -0.4 | -0.1 / -0.4 | collecting |
| the rest | 158 | 23 | 34.7 | -11.7 | -19.1 to -4.7 | -6.9 / -4.8 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 14 | 2 | 3.7 | -1.7 | -2.5 to -0.9 | -1.1 / -0.6 | collecting |
| the rest | 151 | 22 | 32.5 | -10.5 | -18.2 to -5.3 | -6.0 / -4.6 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 7 | 1 | 1.4 | -0.4 | -1.0 to +0.5 | +0.0 / -0.4 | collecting |
| the rest | 158 | 23 | 34.9 | -11.9 | -20.0 to -4.7 | -7.1 / -4.8 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 22 | 8 | 5.8 | +2.2 | -1.8 to +9.0 | -1.2 / +3.3 | collecting |
| the rest | 143 | 16 | 30.4 | -14.4 | -20.9 to -4.6 | -5.9 / -8.5 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 23 | 1 | 5.2 | -4.2 | -8.5 to -1.5 | -1.6 / -2.6 | collecting |
| the rest | 142 | 23 | 31.0 | -8.0 | -16.7 to -3.5 | -5.5 / -2.6 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 165 | 24 | 36.2 | -12.2 | -19.4 to -5.3 | -7.1 / -5.2 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 165 | 24 | 36.2 | -12.2 | -19.4 to -5.3 | -7.1 / -5.2 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 4 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 15 | 2 | 2.8 | -0.8 | -0.8 to -0.8 | +0.0 / -0.8 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 19 | 2 | 3.5 | -1.5 | -1.5 to -1.5 | +0.0 / -1.5 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 30 | 4 | 6.4 | -2.4 | -2.4 to -2.4 | -0.7 / -1.7 | collecting |
| the rest | 135 | 20 | 29.9 | -9.9 | -19.4 to -1.7 | -6.4 / -3.5 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 22 | 2 | 5.3 | -3.3 | -3.3 to -3.2 | -0.3 / -3.0 | collecting |
| the rest | 143 | 22 | 30.9 | -8.9 | -19.4 to -0.4 | -6.8 / -2.2 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 3 | 0 | 0.6 | -0.6 | -0.8 to -0.3 | +0.0 / -0.6 | collecting |
| the rest | 162 | 24 | 35.6 | -11.6 | -19.4 to -4.0 | -7.1 / -4.6 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 13 | 1 | 2.8 | -1.8 | -2.4 to -1.3 | -0.5 / -1.4 | collecting |
| the rest | 152 | 23 | 33.4 | -10.4 | -19.4 to -3.4 | -6.6 / -3.8 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 164 | 24 | 36.0 | -12.0 | -19.4 to -5.3 | -7.1 / -4.9 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 6 | 3 | 1.6 | +1.4 | -0.3 to +3.0 | +0.5 / +0.9 | collecting |
| the rest | 159 | 21 | 34.6 | -13.6 | -19.4 to -4.8 | -7.5 / -6.1 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 20 | 3 | 4.5 | -1.5 | -1.9 to -1.1 | -1.1 / -0.4 | collecting |
| the rest | 145 | 21 | 31.7 | -10.7 | -19.4 to -3.7 | -6.0 / -4.8 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 16 | 4 | 3.9 | +0.1 | -0.5 to +0.7 | -0.0 / +0.2 | collecting |
| the rest | 149 | 20 | 32.4 | -12.4 | -19.4 to -4.6 | -7.0 / -5.3 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 13 | 2 | 3.4 | -1.4 | -2.5 to -0.3 | +0.6 / -2.1 | collecting |
| the rest | 152 | 22 | 32.8 | -10.8 | -19.4 to -4.8 | -7.7 / -3.1 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 18 | 3 | 3.7 | -0.7 | -0.9 to -0.6 | -0.6 / -0.1 | collecting |
| the rest | 147 | 21 | 32.5 | -11.5 | -19.4 to -4.0 | -6.4 / -5.1 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 19 | 4 | 4.7 | -0.7 | -0.7 to -0.6 | -1.2 / +0.5 | collecting |
| the rest | 146 | 20 | 31.6 | -11.6 | -19.4 to -4.3 | -5.9 / -5.7 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 27 | 8 | 6.8 | +1.2 | -1.8 to +4.2 | +0.6 / +0.7 | collecting |
| the rest | 138 | 16 | 29.4 | -13.4 | -19.4 to -2.6 | -7.6 / -5.8 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 7 | 2 | 1.8 | +0.2 | -0.6 to +1.0 | +0.1 / +0.1 | collecting |
| the rest | 158 | 22 | 34.4 | -12.4 | -19.4 to -4.4 | -7.2 / -5.2 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 11 | 2 | 2.1 | -0.1 | -0.3 to +0.1 | -0.7 / +0.6 | collecting |
| the rest | 154 | 22 | 34.1 | -12.1 | -19.4 to -4.8 | -6.4 / -5.7 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 17 | 2 | 3.9 | -1.9 | -2.6 to -1.1 | +0.5 / -2.4 | collecting |
| the rest | 148 | 22 | 32.4 | -10.4 | -19.4 to -3.6 | -7.5 / -2.8 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 20 | 3 | 4.2 | -1.2 | -4.1 to +1.7 | -0.7 / -0.4 | collecting |
| the rest | 145 | 21 | 32.0 | -11.0 | -19.4 to -5.8 | -6.3 / -4.7 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 32 | 5 | 6.8 | -1.8 | -7.6 to +1.9 | -2.7 / +1.0 | collecting |
| the rest | 133 | 19 | 29.4 | -10.4 | -12.3 to -7.2 | -4.3 / -6.1 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | +0.0 / -0.1 | collecting |
| absences against the pick, MIXED (amber) | 25 | 3 | 5.3 | -2.3 | -2.4 to -2.2 | -0.7 / -1.6 | collecting |
| absences for the pick, GREEN | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 19 | 1 | 4.5 | -3.5 | -3.7 to -3.2 | -0.3 / -3.2 | collecting |
| absences captured, neither way | 46 | 10 | 10.5 | -0.5 | -3.1 to +2.1 | -0.0 / -0.5 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 12 | 2 | 2.7 | -0.7 | -1.1 to -0.3 | -0.6 / -0.1 | collecting |
| the rest (or no close) | 153 | 22 | 33.6 | -11.6 | -19.1 to -4.7 | -6.5 / -5.0 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 742; CLV -1.93% ± 0.36% (n=434); realised profit per bet +0.47% ± 4.48% (n=730). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -0.82% ± 5.63% (n=474) | +18.91% ± 33.52% (n=8) | -1.16% ± 5.69% (n=466) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.93% ± 0.36% (n=434) | +0.47% ± 4.48% (n=730) |
| value | -1.82% ± 0.34% (n=463) | -1.34% ± 4.54% (n=899) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.87% ± 0.25% (n=897) | -0.53% ± 3.21% (n=1629) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.96% ± 0.25% (n=845) | -1.99% ± 3.49% (n=1387) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.85% ± 0.26% (n=816) | -0.67% ± 3.63% (n=1368) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.28% ± 0.52% (n=159) | +5.13% ± 7.53% (n=292) |
| Q2 | -1.97% ± 0.45% (n=163) | -0.28% ± 7.49% (n=300) |
| Q3 | -1.67% ± 0.53% (n=138) | +3.38% ± 7.33% (n=304) |
| Q4 | -1.37% ± 0.48% (n=202) | -4.61% ± 7.63% (n=302) |
| Q5 most open | -2.08% ± 0.75% (n=173) | -5.77% ± 6.90% (n=299) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.87% ± 0.30% (n=673) | -2.07% ± 3.82% (n=1217) |
| yes | -1.85% ± 0.40% (n=224) | +4.02% ± 5.81% (n=412) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.82% ± 0.25% (n=858) | -0.95% ± 3.31% (n=1541) |
| yes | -3.03% ± 1.26% (n=39) | +6.76% ± 13.10% (n=88) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.81% ± 0.28% (n=729) | -2.35% ± 3.59% (n=1327) |
| yes | -2.12% ± 0.48% (n=168) | +7.49% ± 7.07% (n=302) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.88% ± 0.26% (n=837) | -1.02% ± 3.34% (n=1513) |
| yes | -1.65% ± 0.64% (n=60) | +5.89% ± 11.35% (n=116) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.87% ± 0.25% (n=897) | -0.53% ± 3.21% (n=1629) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.82% ± 0.34% (n=463) | -1.34% ± 4.54% (n=899) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.03% ± 0.40% (n=357) | -0.82% ± 5.63% (n=474) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.98% ± 0.36% (n=421) | -0.15% ± 4.56% (n=707) |
| n/a | -1.82% ± 0.34% (n=463) | -1.34% ± 4.54% (n=899) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (27 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts (-7.0 to +28.7) | +9.2% (-11.7 to +38.9) | -0.2% (-0.7 to +1.1) |
| pooled: rest | 764 | 6 | 74.7% | 73.2% | +1.6 pts (-1.8 to +4.7) | +0.5% (-3.7 to +4.6) | -2.0% (-2.4 to -1.4) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts (-2.1 to +28.7) | +12.3% (-4.4 to +38.9) | -0.6% (-1.1 to +1.1) |
| cagey tier: rest | 705 | 6 | 74.6% | 73.1% | +1.5 pts (-2.0 to +4.8) | +0.1% (-5.1 to +4.5) | -2.0% (-2.5 to -1.3) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 289 | 5 | 80.6% | 78.1% | +3.7 pts (-1.5 to +7.8) | +4.0% (-1.5 to +10.1) | -2.1% (-2.5 to -1.7) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 7247 (7247 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.40% ± 2.17% (n=6330); plus lines only: +1.23% ± 1.68% (n=3862).

- balanced: +0.67% ± 2.39% (n=5159)
- low_total: +0.62% ± 6.18% (n=835)
- high_draw: +0.45% ± 3.05% (n=3301)
- even_odds: +0.48% ± 5.03% (n=1279)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 510, pending 43, graded 467, excluded 88.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 39 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 21 | 28.6% [15.0%, 43.8%] | 27.5% | 30.9% | 4.8% [0.0%, 13.0%] | 8.9% | 10.4% |
| Q2 | 56 | 28.6% [23.4%, 40.5%] | 31.3% | 33.8% | 1.8% [0.0%, 7.5%] | 11.0% | 12.3% |
| Q3 | 102 | 30.4% [21.3%, 40.6%] | 34.9% | 36.8% | 10.8% [5.2%, 16.8%] | 13.7% | 14.5% |
| Q4 | 161 | 38.5% [30.7%, 43.9%] | 40.4% | 41.3% | 16.8% [10.6%, 23.3%] | 18.3% | 18.3% |
| Q5 most open | 127 | 44.9% [42.5%, 48.6%] | 54.3% | 55.2% | 28.3% [26.8%, 31.2%] | 31.6% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6501 | 0.6530 | +2.926 [-0.223, +6.512] (n=467) |
| 3+ margin | 0.4169 | 0.4189 | +2.001 [-0.722, +5.541] (n=467) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.211% [-0.251, +5.818] (n=4670)
- at the uncorrected fair price: +4.043% [+0.543, +6.765] (n=4670)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
