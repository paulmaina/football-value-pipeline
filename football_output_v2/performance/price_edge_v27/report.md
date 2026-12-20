# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 486 | -1.7% | -2.0% to -1.4% | 28% | 914 | -1.2% | -5.5% to +3.2% |
| value shortlist | per fixture (a match's picks averaged) | 314 | -1.6% | -2.0% to -1.3% | 21% | 491 | -0.7% | -5.4% to +3.9% |
| cagey tier | per pick | 454 | -1.9% | -2.3% to -1.5% | 27% | 745 | +0.4% | -4.6% to +5.5% |
| cagey tier | per fixture (a match's picks averaged) | 311 | -1.9% | -2.2% to -1.5% | 25% | 451 | +1.5% | -3.4% to +6.3% |
| master (live) | per pick | 234 | -2.0% | -2.4% to -1.5% | 22% | 310 | +4.1% | -1.8% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 234 | -2.0% | -2.4% to -1.5% | 22% | 310 | +4.1% | -1.8% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 94 of 106 graded master and cagey picks kicking off in the 7 days to 2026-12-20 have a Pinnacle close (89%; floor 80%). master: 31 of 38. cagey tier: 63 of 68.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1212 of 2045 graded picks on the four lists have a real Pinnacle close (59%). 189 of 203 graded picks kicking off in the 7 days to 2026-12-20 have a real Pinnacle close (93%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.7% to +0.4%, 224 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -2.8% to -0.5%; 31 and 82 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.6%, 433 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.6%, 95% interval -2.1% to +2.3%; 29 and 169 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 465 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +1.7%; 35 and 183 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 72 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.0% (28 and 21 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 310 | 310 | 5 | 224 (72%) | closing collector 215, closing collector, 1X2 (same settlement) 8, line history 1 | -0.1% (224) | -0.7% to +0.4% | -1.9% (224) | -2.5% to -1.3% | 3.38% (216) | -0.17 (224) | -0.6 to +0.2 | 15 of 32 (47%; —) |
| cagey tier | 745 | 451 | 6 | 443 (59%) | closing collector 420, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (433) | -0.6% to +0.6% | -1.9% (443) | -2.4% to -1.3% | 3.27% (410) | -0.13 (432) | -0.5 to +0.1 | 26 of 57 (46%; —) |
| research list | 914 | 491 | 6 | 473 (52%) | closing collector 448, closing collector, 1X2 (same settlement) 23, line history 2 | +0.2% (465) | -0.2% to +0.5% | -1.8% (473) | -2.2% to -1.5% | 3.10% (433) | +0.01 (456) | -0.3 to +0.2 | 27 of 61 (44%; —) |
| Lucky_Picks | 76 | 76 | 2 | 72 (95%) | closing collector 70, closing collector, 1X2 (same settlement) 2 | +0.2% (72) | — | -1.5% (72) | — | 3.38% (70) | +0.10 (72) | — | 17 of 32 (53%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 101 | 5 | 82 (81%) | +0.3% (82) | -0.4% to +1.1% | -1.5% (82) | -2.2% to -0.6% | 3.37% (78) |
| master | 2-4h | 85 | 5 | 63 (74%) | -0.5% (63) | -1.3% to +0.1% | -2.3% (63) | -3.0% to -1.8% | 3.37% (61) |
| master | 4-8h | 64 | 5 | 48 (75%) | +0.3% (48) | -0.5% to +1.1% | -1.5% (48) | -2.3% to -0.6% | 3.47% (46) |
| master | 8h+ | 60 | 5 | 31 (52%) | -1.1% (31) | -1.8% to -0.3% | -2.9% (31) | -3.5% to -2.0% | 3.31% (31) |
| cagey tier | <2h | 229 | 6 | 172 (75%) | +0.4% (169) | -0.5% to +1.4% | -1.5% (172) | -2.4% to -0.4% | 3.26% (165) |
| cagey tier | 2-4h | 227 | 6 | 115 (51%) | -0.5% (114) | -1.0% to +1.1% | -2.4% (115) | -2.9% to -0.7% | 3.33% (109) |
| cagey tier | 4-8h | 190 | 5 | 124 (65%) | -0.1% (121) | -0.7% to +0.4% | -2.0% (124) | -2.6% to -1.4% | 3.26% (110) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 275 | 6 | 185 (67%) | +0.3% (183) | -0.1% to +0.7% | -1.7% (185) | -2.0% to -1.4% | 3.06% (175) |
| research list | 2-4h | 265 | 6 | 129 (49%) | -0.2% (128) | -0.8% to +0.5% | -2.2% (129) | -2.8% to -1.5% | 3.21% (120) |
| research list | 4-8h | 243 | 6 | 121 (50%) | +0.4% (119) | -0.4% to +0.9% | -1.6% (121) | -2.4% to -1.0% | 3.08% (105) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 22 | 2 | 21 (95%) | +0.4% (21) | — | -1.3% (21) | — | 3.34% (20) |
| Lucky_Picks | 2-4h | 16 | 2 | 15 (94%) | +0.0% (15) | — | -1.8% (15) | — | 3.55% (15) |
| Lucky_Picks | 4-8h | 9 | 2 | 8 (89%) | -0.9% (8) | — | -2.5% (8) | — | 3.34% (8) |
| Lucky_Picks | 8h+ | 29 | 2 | 28 (97%) | +0.4% (28) | — | -1.2% (28) | — | 3.33% (27) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 43 | 43 | 5 | 25 (58%) | closing collector 24, line history 1 | +0.0% (25) | -1.0% to +1.2% | -1.6% (25) | -2.7% to -0.5% | 3.21% (25) | +0.02 (25) | -0.8 to +0.9 | 1 of 4 (25%; —) |
| master | La Liga | 40 | 40 | 5 | 28 (70%) | closing collector 27, closing collector, 1X2 (same settlement) 1 | -0.3% (28) | -1.3% to +0.6% | -1.9% (28) | -2.9% to -1.0% | 3.10% (27) | -0.28 (28) | -0.9 to +0.3 | 1 of 5 (20%; —) |
| master | Bundesliga | 26 | 26 | 5 | 16 (62%) | closing collector 15, closing collector, 1X2 (same settlement) 1 | +1.0% (16) | -0.7% to +4.0% | -0.8% (16) | -2.3% to +2.1% | 3.17% (15) | +0.55 (16) | -0.7 to +2.7 | 2 of 3 (67%; —) |
| master | Serie A | 35 | 35 | 5 | 28 (80%) | closing collector 27, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.3% to +1.1% | -1.5% (28) | -3.0% to -0.6% | 3.04% (27) | +0.05 (28) | -1.1 to +0.7 | 2 of 6 (33%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 22 | 22 | 5 | 13 (59%) | closing collector 12, closing collector, 1X2 (same settlement) 1 | +0.5% (13) | -1.8% to +3.5% | -1.5% (13) | -3.7% to +1.3% | 3.66% (12) | +0.19 (13) | -1.3 to +1.9 | 2 of 2 (100%; —) |
| master | Primeira Liga | 22 | 22 | 4 | 19 (86%) | closing collector 19 | -0.5% (19) | -1.9% to +0.8% | -2.1% (19) | -3.6% to -0.8% | 3.50% (19) | -0.30 (19) | -1.4 to +0.7 | 1 of 2 (50%; —) |
| master | Super Lig | 27 | 27 | 5 | 14 (52%) | closing collector 14 | -0.5% (14) | -2.0% to +0.4% | -2.4% (14) | -4.0% to -1.5% | 3.45% (14) | -0.29 (14) | -1.6 to +0.3 | 0 of 2 (0%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 114 | 65 | 6 | 58 (51%) | closing collector 53, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (54) | +0.2% to +1.2% | -1.0% (58) | -1.6% to -0.6% | 3.01% (54) | +0.31 (58) | -0.1 to +0.6 | 3 of 8 (38%; —) |
| cagey tier | La Liga | 92 | 53 | 6 | 55 (60%) | closing collector 55 | -0.2% (55) | -0.8% to +0.9% | -2.0% (55) | -2.6% to -0.8% | 3.08% (54) | -0.46 (54) | -0.7 to -0.1 | 4 of 9 (44%; —) |
| cagey tier | Bundesliga | 70 | 42 | 6 | 34 (49%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.2% (33) | -2.2% to +2.3% | -1.7% (34) | -4.2% to +0.4% | 3.08% (31) | +0.07 (33) | -1.7 to +1.6 | 1 of 7 (14%; —) |
| cagey tier | Serie A | 90 | 52 | 6 | 53 (59%) | closing collector 49, closing collector, 1X2 (same settlement) 4 | +0.6% (53) | -0.1% to +1.2% | -1.1% (53) | -1.9% to -0.6% | 2.94% (47) | +0.42 (51) | -0.1 to +0.9 | 3 of 8 (38%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 70 | 41 | 5 | 39 (56%) | closing collector 33, closing collector, 1X2 (same settlement) 6 | +0.6% (35) | -1.1% to +2.2% | -1.4% (39) | -2.8% to -0.1% | 3.53% (30) | +0.50 (36) | -0.7 to +1.8 | 4 of 6 (67%; —) |
| cagey tier | Primeira Liga | 49 | 35 | 5 | 33 (67%) | closing collector 33 | -0.8% (33) | -2.2% to +0.7% | -2.7% (33) | -4.1% to -1.1% | 3.39% (33) | -0.46 (33) | -1.3 to +0.5 | 2 of 4 (50%; —) |
| cagey tier | Super Lig | 77 | 40 | 6 | 29 (38%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.1% to +1.6% | -1.9% (29) | -3.1% to -0.8% | 3.34% (26) | -0.46 (27) | -1.7 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 128 | 67 | 6 | 64 (50%) | closing collector 60, closing collector, 1X2 (same settlement) 3, line history 1 | +0.5% (61) | +0.2% to +0.9% | -1.3% (64) | -1.7% to -0.9% | 2.87% (59) | +0.18 (62) | -0.0 to +0.4 | 5 of 9 (56%; —) |
| research list | La Liga | 110 | 58 | 6 | 61 (55%) | closing collector 60, closing collector, 1X2 (same settlement) 1 | +0.2% (61) | -0.4% to +1.1% | -1.6% (61) | -2.3% to -0.7% | 2.91% (57) | +0.05 (58) | -0.5 to +0.7 | 2 of 9 (22%; —) |
| research list | Bundesliga | 92 | 52 | 6 | 46 (50%) | closing collector 43, closing collector, 1X2 (same settlement) 3 | +0.7% (45) | -0.0% to +1.8% | -1.3% (46) | -2.1% to -0.2% | 2.82% (42) | +0.42 (45) | -0.1 to +1.3 | 2 of 8 (25%; —) |
| research list | Serie A | 107 | 57 | 6 | 59 (55%) | closing collector 55, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (59) | -0.6% to +0.7% | -1.7% (59) | -2.5% to -1.1% | 2.88% (54) | +0.05 (57) | -0.5 to +0.5 | 2 of 8 (25%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 88 | 50 | 6 | 45 (51%) | closing collector 41, closing collector, 1X2 (same settlement) 4 | +0.2% (43) | -0.9% to +1.7% | -2.0% (45) | -3.0% to -0.7% | 3.35% (38) | +0.05 (42) | -0.8 to +0.8 | 5 of 7 (71%; —) |
| research list | Primeira Liga | 56 | 35 | 5 | 32 (57%) | closing collector 32 | -0.4% (32) | -1.7% to +0.6% | -2.4% (32) | -3.7% to -1.4% | 3.30% (32) | -0.19 (32) | -1.1 to +0.4 | 3 of 4 (75%; —) |
| research list | Super Lig | 88 | 43 | 6 | 37 (42%) | closing collector 36, closing collector, 1X2 (same settlement) 1 | -0.7% (35) | -2.0% to +0.3% | -2.9% (37) | -4.3% to -1.8% | 3.32% (32) | -0.59 (33) | -1.5 to +0.0 | 0 of 2 (0%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 7 | 7 | 2 | 7 (100%) | closing collector 7 | +1.2% (7) | — | -0.5% (7) | — | 3.28% (7) | +0.81 (7) | — | 1 of 4 (25%; —) |
| Lucky_Picks | La Liga | 7 | 7 | 2 | 7 (100%) | closing collector 7 | +1.1% (7) | — | -0.4% (7) | — | 3.09% (7) | +0.73 (7) | — | 0 of 4 (0%; —) |
| Lucky_Picks | Bundesliga | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -0.1% (4) | — | -1.8% (4) | — | 3.34% (4) | -0.15 (4) | — | 1 of 1 (100%; —) |
| Lucky_Picks | Serie A | 11 | 11 | 2 | 11 (100%) | closing collector 11 | +1.1% (11) | — | -0.4% (11) | — | 3.11% (11) | +0.85 (11) | — | 4 of 6 (67%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 5 | 5 | 2 | 4 (80%) | closing collector 3, closing collector, 1X2 (same settlement) 1 | +2.1% (4) | — | +0.5% (4) | — | 3.68% (3) | +1.57 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Primeira Liga | 5 | 5 | 2 | 5 (100%) | closing collector 5 | -0.1% (5) | — | -1.8% (5) | — | 3.53% (5) | +0.04 (5) | — | 3 of 3 (100%; —) |
| Lucky_Picks | Super Lig | 5 | 5 | 2 | 4 (80%) | closing collector 4 | -0.3% (4) | — | -2.1% (4) | — | 3.39% (4) | -0.04 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Championship | 7 | 7 | 1 | 6 (86%) | closing collector 6 | -1.0% (6) | — | -2.6% (6) | — | 3.53% (6) | -0.78 (6) | — | 6 of 6 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 67, forward holdout 108, forward holdout 2 130; cagey tier: cagey refit forward holdout 141, forward holdout 353, forward holdout 2 273; research list: cagey refit forward holdout 148, forward holdout 466, forward holdout 2 284; Lucky_Picks: cagey refit forward holdout 48, forward holdout 2 48. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 3009 captured recommendations; 2924 graded; 514 distinct fixtures.
cagey: 2472 captured recommendations; 2388 graded; 474 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 484 graded picks with mean CLV -1.77% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-20T17:42:58.011763+00:00. Frozen v27 picks: 939.

**Mean CLV vs Pinnacle close:** -1.77% ± 0.33% (n=484). **Flat-stake profit per bet:** -1.17% ± 4.48% (n=914).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.85% ± 0.33% (n=458) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.53% ± 0.32% (n=365) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.76% ± 0.36% (n=434) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.50% ± 0.46% (n=263) |
| underdog | -2.04% ± 0.49% (n=204) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.67% ± 0.39% (n=364) |
| yes | -2.09% ± 0.58% (n=120) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.34% (n=459) |
| yes | -1.72% ± 1.54% (n=25) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.72% ± 0.37% (n=389) |
| yes | -1.99% ± 0.68% (n=95) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.34% (n=450) |
| yes | -2.07% ± 0.96% (n=34) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.05% ± 0.54% (n=154) |
| no tag | -1.65% ± 0.41% (n=330) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.05% ± 0.72% (n=88) |
| Q2 | -1.82% ± 0.65% (n=67) |
| Q3 | -2.07% ± 0.69% (n=92) |
| Q4 | -1.45% ± 0.77% (n=90) |
| Q5 most open | -1.29% ± 0.87% (n=85) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.79% ± 0.39% (n=304) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 328; CLV -1.97% ± 0.43% (n=234); realised profit per bet +4.14% ± 5.97% (n=310). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.49% ± 0.94% (n=61) | +6.67% ± 15.07% (n=80) |
| safe | -2.13% ± 0.48% (n=173) | +3.25% ± 6.13% (n=230) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.06% ± 0.55% (n=102) | +1.07% ± 8.36% (n=144) |
| both agree | -1.61% ± 1.22% (n=25) | +22.60% ± 12.09% (n=32) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -3.77% ± 2.63% (n=2) | +20.41% ± 0.08% (n=2) |
| research too optimistic | -2.16% ± 1.26% (n=31) | +1.95% ± 20.11% (n=38) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Each run's six Lucky_Picks, graded as the master, from runs since 2026-12-09, each run under the rule it drew by (since 17 Dec 2026 lucky-picks-v7: one set per betting round, graded once, as it stood before its first kickoff; v6 of 16 Dec: plus lines first, then research agreement; v4 and v5 of 15 Dec: research agreement first; before them, six at random from the master). Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 76 | 82.9% | 69.7% | +4.11% ± 11.11% (n=76) | -1.47% ± 0.60% (n=75) |
| master, same runs | 100 | 83.0% | 72.0% | +5.62% ± 9.88% (n=100) | -1.51% ± 0.54% (n=103) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: no set settled yet (6 waiting).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-20 12:51 | 9 | waiting for results (4 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-20 11:00 | 9 | a pick was archived too late to count (2 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-20 08:39 | 9 | a pick was archived too late to count (0 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-19 10:56 | 6 | waiting for results (5 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-19 09:25 | 6 | a pick was archived too late to count (1 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-18 07:06 | 6 | a pick was archived too late to count (4 graded) | — | — | — | +0.00 | +0.00 |

### Lucky trebles (lucky-picks-v9, since 19 Dec 2026; report only)

Each set's picks dealt at random into trebles (a short set's last bet a double or a single), 1 unit per bet at the recorded Pinnacle prices, settled like the multibet above.

**Lucky trebles: no bet settled yet (6 waiting).**

| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |
|---|---|---|---|---|---|---|
| 2026-12-20 12:51 | 3 | 3 | waiting for results (2 graded) | — | — | +0.00 |
| 2026-12-20 12:51 | 2 | 3 | waiting for results (1 graded) | — | — | +0.00 |
| 2026-12-20 12:51 | 1 | 3 | waiting for results (1 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 3 | 3 | a pick was archived too late to count (1 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 2 | 3 | a pick was archived too late to count (1 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 3 | 3 | a pick was archived too late to count (0 graded) | — | — | +0.00 |

### Lucky_Picks by tier (lucky-picks-v4, lucky-picks-v5, lucky-picks-v6, lucky-picks-v7, lucky-picks-v8, lucky-picks-v9, lucky-picks-v10, lucky-picks-v11, lucky-picks-v12, since 15 Dec 2026; report only)

A test of whether picks both views back do better. "both agree": from the cagey tier, with the research model close to it on the same line and the research list not on the other team; "cagey-backed": the other cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard's (raw: against the raw Pinnacle close; margin-free: against the close with its margin removed). 11 graded "both agree" and 5 graded "cagey-backed" picks (review at 150 each).

| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| both agree | 18 | 11 | 100.0% | 82.0% (+18.0) | +18.3% | +0.1%, n=10 | -1.4%, n=10 |
| cagey-backed | 5 | 5 | 80.0% | 82.9% (-2.9) | -6.2% | -1.2%, n=4 | -2.8%, n=4 |
| research fill | 1 | 1 | 100.0% | 75.4% (+24.6) | +44.6% | +2.1%, n=1 | +0.5%, n=1 |
| master's other picks | 17 | 10 | 80.0% | 81.1% (-1.1) | -7.9% | -0.5%, n=7 | -2.2%, n=7 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change decide when the review is due; the second master table includes the picks the rule was chosen on and never triggers it (intervals: whole kickoff weeks resampled). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". The master has 19 graded plus-line and 11 graded other-line picks from runs since 16 Dec 2026 (review at 150 in each group).

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 22 | 16 | 93.8% | 82.3% (+11.5) | +10.7% | -0.3%, n=14 | -1.8%, n=14 |
| other | 2 | 1 | 100.0% | 75.4% (+24.6) | +44.6% | +2.1%, n=1 | +0.5%, n=1 |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 28 | 19 | 84.2% | 81.3% (+2.9) | -0.3% | -0.1%, n=17 |
| other | 19 | 11 | 90.9% | 80.3% (+10.6) | +13.8% | +1.3%, n=8 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 163 | 153 | 86.3% (80.1 to 91.4) | 78.8% (+7.4) | +9.2% (+0.8 to +18.5) | -0.1% (-0.6 to +0.1), n=116 |
| other | 106 | 98 | 78.6% (67.6 to 83.1) | 78.8% (-0.2) | -2.0% (-10.9 to +3.5) | -0.4% (-1.9 to +1.1), n=67 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 2 | 1 | 100.0% | 75.4% (+24.6) | +44.6% | +2.1%, n=1 | +0.5%, n=1 |
| Tier 1 plus | 16 | 11 | 100.0% | 82.0% (+18.0) | +18.3% | +0.1%, n=10 | -1.4%, n=10 |
| Tier 2 plus | 5 | 5 | 80.0% | 82.9% (-2.9) | -6.2% | -1.2%, n=4 | -2.8%, n=4 |
| Tier 1 other | 0 | 0 | — | — | — | — | — |
| Tier 2 other | 0 | 0 | — | — | — | — | — |
| Tier 3 plus | 0 | 0 | — | — | — | — | — |
| Tier 3 other | 0 | 0 | — | — | — | — | — |
| Fill | 0 | 0 | — | — | — | — | — |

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
| Lucky v12: both agree | 1 | 0 | 0 | — | — | — |
| Lucky v12: other research-confirmed | 1 | 0 | 0 | — | — | — |
| Lucky v12: other draw groups | 7 | 4 | 0 | 100.0% | 81.6% | +12.4% |

### Home against away picks (since 19 Dec 2026; report only)

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 18 | 11 | 81.8% | 81.8% (+0.0) | -2.1% |
| away | 18 | 11 | 100.0% | 81.8% (+18.2) | +15.4% |
| home plus lines | 6 | 4 | 75.0% | 82.7% (-7.7) | -8.2% |
| away plus lines | 15 | 11 | 100.0% | 81.8% (+18.2) | +15.4% |

Home minus away: no-loss rate -18.2 points (no interval under three kickoff weeks), return per bet -17.5% of stake (no interval under three kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 141 | 133 | 79.7% (70.4 to 87.1) | 78.2% (+1.5) | +0.6% (-10.4 to +10.8) |
| away | 128 | 118 | 87.3% (82.8 to 89.7) | 79.5% (+7.8) | +9.6% (+5.9 to +11.2) |
| home plus lines | 68 | 65 | 81.5% (70.7 to 92.1) | 78.1% (+3.5) | +2.7% (-13.2 to +18.2) |
| away plus lines | 95 | 88 | 89.8% (82.5 to 93.5) | 79.4% (+10.4) | +14.0% (+6.3 to +18.5) |

Home minus away: no-loss rate -7.6 points (95% interval -15.7 to +0.6), return per bet -9.0% of stake (95% interval -20.0 to +2.0).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 32 | 30 | 83.3% | 81.0% (+2.3) | +5.1% |
| away | 38 | 33 | 90.9% | 81.1% (+9.8) | +9.0% |
| home plus lines | 20 | 18 | 83.3% | 81.4% (+2.0) | +2.1% |
| away plus lines | 30 | 26 | 96.2% | 81.4% (+14.7) | +17.2% |

Home minus away: no-loss rate -7.6 points (no interval under three kickoff weeks), return per bet -3.9% of stake (no interval under three kickoff weeks).

### No-loss calibration (since 20 Dec 2026; report only)

How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, from 4 weeks. A2's research rating has 76 graded offers; a review is due at 150.

**all three lists (one row per match and line)**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 798 | 75.5% | 78.2% (75.2 to 80.9) | +2.7 | 0.64 (0.61 to 0.69) |
| research | 435 | 76.7% | 79.3% (75.3 to 82.9) | +2.6 | 0.51 (0.45 to 0.63) |
| research, A2 | 76 | 77.1% | 81.6% (71.4 to 88.7) | +4.4 | 0.72 |
| research, C6S2 | 103 | 78.2% | 78.6% (69.8 to 85.5) | +0.4 | 0.50 |
| research, other | 256 | 76.0% | 78.9% (73.5 to 83.5) | +2.9 | 0.49 (0.41 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 62.5% of 136 | 73.9% of 176 | 81.7% of 268 | 86.1% of 201 | 100.0% of 17 |
| research | 76.9% of 78 | 78.6% of 70 | 82.0% of 122 | 79.2% of 106 | 78.0% of 59 |

**master**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 251 | 78.8% | 83.3% (78.2 to 87.4) | +4.5 | 0.54 (0.40 to 0.71) |
| research | 251 | 77.3% | 83.3% (78.2 to 87.4) | +5.9 | 0.51 (0.42 to 0.63) |
| research, A2 | 30 | 76.6% | 86.7% (70.3 to 94.7) | +10.1 | 0.82 |
| research, C6S2 | 34 | 78.1% | 88.2% (73.4 to 95.3) | +10.1 | 0.88 |
| research, other | 187 | 77.3% | 81.8% (75.7 to 86.7) | +4.5 | 0.45 (0.31 to 0.53) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 58.3% of 12 | 90.9% of 22 | 82.4% of 85 | 84.0% of 125 | 100.0% of 7 |
| research | 75.6% of 41 | 87.2% of 39 | 89.1% of 64 | 80.3% of 66 | 82.9% of 41 |

**cagey tier**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 451 | 77.8% | 81.6% (77.8 to 84.9) | +3.7 | 0.61 (0.57 to 0.65) |
| research | 372 | 76.0% | 80.4% (76.0 to 84.1) | +4.4 | 0.52 (0.47 to 0.59) |
| research, A2 | 51 | 78.0% | 84.3% (72.0 to 91.8) | +6.3 | 0.62 |
| research, C6S2 | 72 | 77.6% | 79.2% (68.4 to 86.9) | +1.5 | 0.51 |
| research, other | 249 | 75.1% | 79.9% (74.5 to 84.4) | +4.9 | 0.51 (0.43 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 66.7% of 21 | 75.8% of 91 | 81.8% of 176 | 85.2% of 149 | 100.0% of 14 |
| research | 76.7% of 86 | 83.9% of 56 | 80.0% of 85 | 84.9% of 93 | 75.0% of 52 |

**research list**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 441 | 73.2% | 75.1% (70.8 to 78.9) | +1.9 | 0.65 (0.61 to 0.71) |
| research | 150 | 80.1% | 76.0% (68.6 to 82.1) | -4.1 | 0.57 |
| research, A2 | 51 | 78.2% | 78.4% (65.4 to 87.5) | +0.2 | 0.76 |
| research, C6S2 | 72 | 80.6% | 75.0% (63.9 to 83.6) | -5.6 | 0.55 |
| research, other | 27 | 82.2% | 74.1% (55.3 to 86.8) | -8.1 | 0.46 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 63.5% of 126 | 70.8% of 106 | 81.4% of 129 | 88.0% of 75 | 100.0% of 5 |
| research | — | 70.0% of 20 | 74.2% of 62 | 77.5% of 40 | 82.1% of 28 |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. 9 graded Championship master picks (review at 50): whether the league stays in the lists is Paul's decision; nothing switches automatically.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 12 | 83.3% | 81.9% | +1.5 | -0.015 |
| cagey tier | other leagues | 733 | 74.8% | 72.2% | +2.5 | +0.005 |
| research list | Championship | 12 | 91.7% | 79.9% | +11.8 | +0.163 |
| research list | other leagues | 902 | 69.2% | 70.3% | -1.1 | -0.014 |
| master | Championship | 9 | 88.9% | 83.3% | +5.6 | +0.042 |
| master | other leagues | 301 | 80.4% | 76.4% | +4.0 | +0.041 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 2 | 1 | 100.0% | 82.8% (+17.2) | 82.4% (+17.6) | +0.246 |
| cagey picks | 45 | 29 | 86.2% | 80.9% (+5.4) | — | +0.042 |

## Master picks skipped for price drift (since 19 Dec 2026; report only)

Offers the master withdrew because Pinnacle's margin-free chance moved half a point or more (a point or more on 19-20 Dec 2026) against the bet since its earliest recorded price (master_shortlist_config.json price_drift; Lucky_Picks draws from the master only, so they are out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under the skip. Judge the skip by the match-level rows: one observation per fixture in both groups (a skipped match has no master pick and counts once, by its skipped offer with the highest predicted no-loss). The offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 4 | 2 | 2 | 100.0% | 78.7% (+21.3) | +0.340 |
| match level: master picks | 22 | 10 | 12 | 80.0% | 79.7% (+0.3) | -0.064 |
| offer level: skipped offers | 11 | 6 | 5 | 100.0% | 76.8% (+23.2) | +0.407 |
| offer level: master picks | 22 | 10 | 12 | 80.0% | 79.7% (+0.3) | -0.064 |

## Master picks skipped for the research gap (since 20 Dec 2026; report only)

Offers the master withdrew because the research view rated the line at least master_shortlist_config.json research_gap.min_points_above_cagey points safer than the cagey tier while the cagey tier rated it safer than Pinnacle's margin-free price (Lucky_Picks draws from the master only, so they are out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under this skip. Offers the price-drift skip withdrew are in that section, never here. Judge the skip by the match-level rows (one observation per fixture in both groups); the offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 0 | 0 | 0 | — | — (—) | — |
| match level: master picks | 18 | 9 | 9 | 77.8% | 79.1% (-1.3) | -0.093 |
| offer level: skipped offers | 0 | 0 | 0 | — | — (—) | — |
| offer level: master picks | 18 | 9 | 9 | 77.8% | 79.1% (-1.3) | -0.093 |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (150 of 150 graded fixtures, 2 of 3 weeks)**. Runs: {'runs': 33}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 198 | 150 | 2 | 70.7% | 58.6% | -4.8% | 1.467 |
| v3 (replayed) | 198 | 150 | 2 | 67.2% | 67.2% | -5.9% | 1.490 |

Live minus v3, points (week-resampled 95%): no-loss rate +3.5 (+0.0 to +5.1); strict win rate -8.6 (-14.5 to -5.9); return per bet +1.1 (-4.0 to +3.5).

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 16}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 51 | 1 | 78.2% | 78.4% | +0.2 | +0.31%, n=50 | -1.46%, n=50 | -0.2% |
| C6S2 (replayed) | 51 | 1 | 79.7% | 74.5% | -5.2 | +0.56%, n=49 | -1.24%, n=49 | -5.2% |

Graded picks on both lists: 46; only A2's: 5; only C6S2's: 5.
C6S2's no-loss on the A2 list's picks: 79.7% predicted, gap -1.2 points.
A2 minus C6S2, points: no-loss rate +3.9; return per bet +5.0.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (147 of 150 graded picks, 2 of 3 weeks)**. Runs: {'runs': 18, 'A2 runs left out': 16}.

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

Graded master picks with a heads-up: 176 (closes known for 129). Status: **collecting** (155 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 155 / 685 | 155 | 27 / 29 | -1.8 | -17.6 to +8.6 | 685 |
| Price movement | 155 / 685 | 129 | 16 / 25 | +4.9 | -9.6 to +13.3 | 1090 |
| Rest / congestion | 155 / 685 | 118 | 18 / 11 | -4.2 | -28.9 to +10.2 | 1423 |
| Table stakes | 155 / 685 | 155 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 94 / 685 | 91 | 27 / 21 | -4.8 | -23.4 to +7.3 | 528 |
| Research gap (since 15 Dec 2026, A2) | 30 / 685 | 30 | 6 / 0 | too few flags | n/a | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only).
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 33 | 5 | 7.0 | -2.0 | -7.6 to +1.4 | -2.7 / +0.8 | collecting |
| GREEN | 32 | 5 | 7.2 | -2.2 | -4.0 to -1.1 | +0.7 / -2.8 | collecting |
| MIXED | 76 | 11 | 17.0 | -6.0 | -12.1 to -2.7 | -3.0 / -3.0 | collecting |
| No flags | 35 | 5 | 7.3 | -2.3 | -7.4 to +1.0 | -2.1 / -0.2 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 21 | 3 | 4.8 | -1.8 | -2.0 to -1.5 | -0.7 / -1.1 | collecting |
| the rest | 155 | 23 | 33.7 | -10.7 | -17.5 to -4.1 | -6.5 / -4.2 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 9 | 2 | 2.0 | +0.0 | -0.5 to +1.0 | -0.1 / +0.2 | collecting |
| the rest | 167 | 24 | 36.5 | -12.5 | -19.1 to -6.9 | -7.0 / -5.4 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 16 | 2 | 4.1 | -2.1 | -3.8 to -1.3 | -1.1 / -1.0 | collecting |
| the rest | 160 | 24 | 34.3 | -10.3 | -18.2 to -4.7 | -6.1 / -4.3 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 9 | 2 | 1.8 | +0.2 | -1.0 to +1.0 | +0.0 / +0.2 | collecting |
| the rest | 167 | 24 | 36.6 | -12.6 | -20.0 to -6.9 | -7.2 / -5.4 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 22 | 8 | 5.8 | +2.2 | -1.8 to +9.0 | -0.6 / +2.8 | collecting |
| the rest | 154 | 18 | 32.6 | -14.6 | -20.9 to -5.2 | -6.6 / -8.0 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 30 | 3 | 6.6 | -3.6 | -8.5 to +0.3 | -1.6 / -2.0 | collecting |
| the rest | 146 | 23 | 31.8 | -8.8 | -16.7 to -3.5 | -5.6 / -3.2 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 176 | 26 | 38.4 | -12.4 | -19.4 to -5.9 | -7.2 / -5.3 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 176 | 26 | 38.4 | -12.4 | -19.4 to -5.9 | -7.2 / -5.3 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 6 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | +0.0 / -0.1 | collecting |
| the rest | 24 | 3 | 4.7 | -1.7 | -1.7 to -1.7 | +0.0 / -1.7 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 30 | 4 | 5.7 | -1.7 | -1.7 to -1.7 | +0.0 / -1.7 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 33 | 4 | 7.0 | -3.0 | -3.7 to -2.4 | -0.7 / -2.4 | collecting |
| the rest | 143 | 22 | 31.4 | -9.4 | -19.4 to -0.3 | -6.5 / -2.9 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 25 | 3 | 5.9 | -2.9 | -3.3 to -2.4 | -0.1 / -2.7 | collecting |
| the rest | 151 | 23 | 32.6 | -9.6 | -19.4 to -2.3 | -7.0 / -2.5 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 3 | 0 | 0.6 | -0.6 | -0.8 to -0.3 | +0.0 / -0.6 | collecting |
| the rest | 173 | 26 | 37.8 | -11.8 | -19.4 to -4.6 | -7.2 / -4.7 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 13 | 1 | 2.8 | -1.8 | -2.4 to -1.3 | -0.5 / -1.4 | collecting |
| the rest | 163 | 25 | 35.6 | -10.6 | -19.4 to -4.0 | -6.7 / -3.9 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 175 | 26 | 38.2 | -12.2 | -19.4 to -5.9 | -7.0 / -5.3 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 6 | 3 | 1.6 | +1.4 | -0.3 to +3.0 | +0.5 / +0.9 | collecting |
| the rest | 170 | 23 | 36.8 | -13.8 | -19.4 to -5.4 | -7.6 / -6.2 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 21 | 4 | 4.7 | -0.7 | -1.9 to +0.5 | -0.6 / -0.2 | collecting |
| the rest | 155 | 22 | 33.7 | -11.7 | -19.4 to -6.6 | -6.6 / -5.1 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 16 | 4 | 3.9 | +0.1 | -0.5 to +0.7 | -0.3 / +0.4 | collecting |
| the rest | 160 | 22 | 34.6 | -12.6 | -19.4 to -5.2 | -6.9 / -5.7 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 13 | 2 | 3.4 | -1.4 | -2.5 to -0.3 | +0.3 / -1.7 | collecting |
| the rest | 163 | 24 | 35.0 | -11.0 | -19.4 to -5.4 | -7.4 / -3.6 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 20 | 4 | 4.2 | -0.2 | -0.6 to +0.2 | -0.6 / +0.5 | collecting |
| the rest | 156 | 22 | 34.3 | -12.3 | -19.4 to -6.3 | -6.6 / -5.7 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 21 | 4 | 5.0 | -1.0 | -1.3 to -0.7 | -0.4 / -0.5 | collecting |
| the rest | 155 | 22 | 33.4 | -11.4 | -19.4 to -4.0 | -6.7 / -4.7 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 29 | 9 | 7.2 | +1.8 | -0.7 to +4.2 | +0.6 / +1.2 | collecting |
| the rest | 147 | 17 | 31.2 | -14.2 | -19.4 to -4.9 | -7.7 / -6.5 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 7 | 2 | 1.8 | +0.2 | -0.6 to +1.0 | +0.1 / +0.1 | collecting |
| the rest | 169 | 24 | 36.6 | -12.6 | -19.4 to -5.0 | -7.3 / -5.3 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 12 | 2 | 2.3 | -0.3 | -0.6 to +0.1 | -0.9 / +0.7 | collecting |
| the rest | 164 | 24 | 36.2 | -12.2 | -19.4 to -5.0 | -6.2 / -5.9 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 19 | 2 | 4.2 | -2.2 | -2.6 to -1.8 | +0.1 / -2.3 | collecting |
| the rest | 157 | 24 | 34.2 | -10.2 | -19.4 to -3.2 | -7.3 / -3.0 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 20 | 3 | 4.2 | -1.2 | -4.1 to +1.7 | -0.7 / -0.4 | collecting |
| the rest | 156 | 23 | 34.3 | -11.3 | -19.4 to -5.8 | -6.4 / -4.8 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 33 | 5 | 7.0 | -2.0 | -7.6 to +1.4 | -2.7 / +0.8 | collecting |
| the rest | 143 | 21 | 31.5 | -10.5 | -12.3 to -7.3 | -4.4 / -6.0 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 6 | 1 | 1.2 | -0.2 | -0.3 to -0.1 | +0.0 / -0.2 | collecting |
| absences against the pick, MIXED (amber) | 27 | 3 | 5.8 | -2.8 | -3.4 to -2.2 | -0.7 / -2.1 | collecting |
| absences for the pick, GREEN | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 22 | 2 | 5.1 | -3.1 | -3.7 to -2.4 | -0.1 / -2.9 | collecting |
| absences captured, neither way | 51 | 11 | 11.4 | -0.4 | -3.1 to +2.2 | -0.3 / -0.2 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 13 | 3 | 2.9 | +0.1 | -1.1 to +1.8 | -0.6 / +0.7 | collecting |
| the rest (or no close) | 163 | 23 | 35.6 | -12.6 | -19.1 to -7.7 | -6.6 / -5.9 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 769; CLV -1.90% ± 0.35% (n=456); realised profit per bet +0.44% ± 4.42% (n=745). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-150-v7) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-150-v7 (active) | +1.49% ± 28.18% (n=12) | n/a (0) | +1.49% ± 28.18% (n=12) |
| no-loss-market-reference-120-200-v6 | -0.89% ± 5.61% (n=477) | +18.91% ± 33.52% (n=8) | -1.23% ± 5.68% (n=469) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.90% ± 0.35% (n=456) | +0.44% ± 4.42% (n=745) |
| value | -1.77% ± 0.33% (n=484) | -1.17% ± 4.48% (n=914) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.83% ± 0.24% (n=940) | -0.45% ± 3.17% (n=1659) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.92% ± 0.24% (n=888) | -1.86% ± 3.44% (n=1417) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.81% ± 0.26% (n=859) | -0.57% ± 3.57% (n=1398) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.25% ± 0.50% (n=169) | +5.06% ± 7.34% (n=299) |
| Q2 | -1.96% ± 0.46% (n=170) | -1.22% ± 7.44% (n=305) |
| Q3 | -1.56% ± 0.53% (n=149) | +4.82% ± 7.15% (n=315) |
| Q4 | -1.47% ± 0.46% (n=209) | -5.26% ± 7.52% (n=309) |
| Q5 most open | -1.91% ± 0.73% (n=181) | -5.30% ± 6.88% (n=299) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.80% ± 0.29% (n=699) | -2.22% ± 3.79% (n=1233) |
| yes | -1.93% ± 0.39% (n=241) | +4.70% ± 5.63% (n=426) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.25% (n=891) | -0.88% ± 3.28% (n=1563) |
| yes | -2.73% ± 1.08% (n=49) | +6.57% ± 12.25% (n=96) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.28% (n=753) | -2.27% ± 3.57% (n=1339) |
| yes | -2.04% ± 0.45% (n=187) | +7.17% ± 6.79% (n=320) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.84% ± 0.25% (n=874) | -1.01% ± 3.31% (n=1537) |
| yes | -1.68% ± 0.58% (n=66) | +6.69% ± 10.81% (n=122) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.83% ± 0.24% (n=940) | -0.45% ± 3.17% (n=1659) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.77% ± 0.33% (n=484) | -1.17% ± 4.48% (n=914) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-150-v7 | -1.41% ± 1.66% (n=20) | +1.49% ± 28.18% (n=12) |
| no-loss-market-reference-120-200-v6 | -2.02% ± 0.40% (n=359) | -0.89% ± 5.61% (n=477) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.95% ± 0.35% (n=443) | -0.17% ± 4.50% (n=722) |
| n/a | -1.77% ± 0.33% (n=484) | -1.17% ± 4.48% (n=914) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (27 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts (-7.0 to +28.7) | +9.2% (-11.7 to +38.9) | -0.2% (-0.7 to +1.1) |
| pooled: rest | 781 | 6 | 74.9% | 73.3% | +1.7 pts (-1.8 to +4.7) | +0.6% (-3.6 to +4.5) | -2.0% (-2.4 to -1.4) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts (-2.1 to +28.7) | +12.3% (-4.4 to +38.9) | -0.6% (-1.1 to +1.1) |
| cagey tier: rest | 720 | 6 | 74.7% | 73.2% | +1.5 pts (-2.0 to +4.6) | +0.0% (-5.0 to +4.3) | -2.0% (-2.4 to -1.3) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 300 | 5 | 80.7% | 78.2% | +3.7 pts (-1.5 to +7.3) | +3.7% (-1.6 to +9.1) | -2.1% (-2.5 to -1.7) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 7490 (7490 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.28% ± 2.12% (n=6650); plus lines only: +1.27% ± 1.63% (n=4061).

- balanced: +0.56% ± 2.34% (n=5363)
- low_total: -0.27% ± 5.68% (n=945)
- high_draw: +0.19% ± 2.92% (n=3561)
- even_odds: -0.10% ± 4.77% (n=1363)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 511, pending 29, graded 482, excluded 88.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 39 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 22 | 27.3% [13.0%, 43.8%] | 27.4% | 30.8% | 4.5% [0.0%, 13.0%] | 8.8% | 10.3% |
| Q2 | 62 | 29.0% [23.4%, 38.3%] | 31.3% | 33.9% | 1.6% [0.0%, 5.2%] | 11.1% | 12.3% |
| Q3 | 104 | 30.8% [21.3%, 41.2%] | 34.9% | 36.8% | 11.5% [5.5%, 18.2%] | 13.7% | 14.5% |
| Q4 | 165 | 38.2% [30.7%, 43.0%] | 40.5% | 41.3% | 17.0% [10.9%, 23.4%] | 18.3% | 18.3% |
| Q5 most open | 129 | 45.7% [42.5%, 51.5%] | 54.3% | 55.2% | 29.5% [26.8%, 35.4%] | 31.6% | 32.0% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6491 | 0.6520 | +2.822 [-0.241, +6.261] (n=482) |
| 3+ margin | 0.4196 | 0.4218 | +2.144 [-0.651, +5.644] (n=482) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +2.951% [-0.799, +5.664] (n=4820)
- at the uncorrected fair price: +3.780% [-0.007, +6.641] (n=4820)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
