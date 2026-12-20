# Closing-line value scoreboard

Reviewed 2026-12-20T11:01:10.097853+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1170 of 2003 graded picks on the four lists have a real Pinnacle close (58%). 241 of 256 graded picks kicking off in the 7 days to 2026-12-20 have a real Pinnacle close (94%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.7% to +0.5%, 214 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -3.0% to -0.4%; 31 and 75 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.7%, 420 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.6%, 95% interval -2.3% to +2.3%; 29 and 159 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 452 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +1.7%; 35 and 173 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.1% over 66 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.1% (28 and 17 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 300 | 300 | 5 | 214 (71%) | closing collector 205, closing collector, 1X2 (same settlement) 8, line history 1 | -0.1% (214) | -0.7% to +0.5% | -1.9% (214) | -2.5% to -1.3% | 3.40% (206) | -0.17 (214) | -0.6 to +0.3 | 10 of 23 (43%; —) |
| cagey tier | 732 | 438 | 6 | 430 (59%) | closing collector 407, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (420) | -0.6% to +0.7% | -1.9% (430) | -2.5% to -1.2% | 3.27% (397) | -0.13 (419) | -0.5 to +0.2 | 19 of 45 (42%; —) |
| research list | 901 | 478 | 6 | 460 (51%) | closing collector 436, closing collector, 1X2 (same settlement) 23, line history 1 | +0.2% (452) | -0.2% to +0.5% | -1.8% (460) | -2.2% to -1.5% | 3.09% (420) | +0.00 (443) | -0.3 to +0.2 | 21 of 49 (43%; —) |
| Lucky_Picks | 70 | 70 | 2 | 66 (94%) | closing collector 64, closing collector, 1X2 (same settlement) 2 | +0.1% (66) | — | -1.6% (66) | — | 3.41% (64) | +0.08 (66) | — | 14 of 26 (54%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 94 | 5 | 75 (80%) | +0.3% (75) | -0.5% to +1.3% | -1.5% (75) | -2.3% to -0.4% | 3.41% (71) |
| master | 2-4h | 83 | 5 | 61 (73%) | -0.4% (61) | -1.3% to +0.4% | -2.2% (61) | -3.0% to -1.4% | 3.37% (59) |
| master | 4-8h | 63 | 5 | 47 (75%) | +0.3% (47) | -0.5% to +1.2% | -1.5% (47) | -2.3% to -0.5% | 3.48% (45) |
| master | 8h+ | 60 | 5 | 31 (52%) | -1.1% (31) | -1.8% to -0.3% | -2.9% (31) | -3.5% to -2.0% | 3.31% (31) |
| cagey tier | <2h | 219 | 6 | 162 (74%) | +0.4% (159) | -0.6% to +1.6% | -1.5% (162) | -2.5% to -0.3% | 3.27% (155) |
| cagey tier | 2-4h | 224 | 6 | 112 (50%) | -0.4% (111) | -1.0% to +1.5% | -2.3% (112) | -2.9% to -0.5% | 3.33% (106) |
| cagey tier | 4-8h | 190 | 5 | 124 (65%) | -0.1% (121) | -0.7% to +0.4% | -2.0% (124) | -2.6% to -1.4% | 3.26% (110) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 265 | 6 | 175 (66%) | +0.3% (173) | -0.1% to +0.7% | -1.7% (175) | -2.0% to -1.4% | 3.06% (165) |
| research list | 2-4h | 262 | 6 | 126 (48%) | -0.3% (125) | -0.8% to +0.3% | -2.3% (126) | -2.8% to -1.7% | 3.21% (117) |
| research list | 4-8h | 243 | 6 | 121 (50%) | +0.4% (119) | -0.4% to +0.9% | -1.6% (121) | -2.4% to -1.0% | 3.08% (105) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 18 | 2 | 17 (94%) | +0.4% (17) | — | -1.4% (17) | — | 3.39% (16) |
| Lucky_Picks | 2-4h | 14 | 2 | 13 (93%) | -0.1% (13) | — | -2.0% (13) | — | 3.62% (13) |
| Lucky_Picks | 4-8h | 9 | 2 | 8 (89%) | -0.9% (8) | — | -2.5% (8) | — | 3.34% (8) |
| Lucky_Picks | 8h+ | 29 | 2 | 28 (97%) | +0.4% (28) | — | -1.2% (28) | — | 3.33% (27) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 146 | 5 | 109 (75%) | -0.1% (109) | -0.6% to +0.2% | -1.8% (109) | -2.3% to -1.4% | 3.39% (109) |
| master | AH 0 | 70 | 5 | 46 (66%) | -0.5% (46) | -1.6% to +0.2% | -2.2% (46) | -3.3% to -1.4% | 3.30% (46) |
| master | minus lines | 84 | 5 | 59 (70%) | +0.1% (59) | -1.3% to +1.7% | -1.9% (59) | -3.3% to -0.4% | 3.50% (51) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 302 | 6 | 183 (61%) | +0.2% (176) | -0.3% to +0.5% | -1.6% (183) | -2.1% to -1.1% | 3.41% (176) |
| cagey tier | AH 0 | 118 | 6 | 80 (68%) | +0.0% (80) | -1.1% to +0.8% | -1.8% (80) | -2.8% to -0.9% | 3.21% (80) |
| cagey tier | minus lines | 256 | 6 | 156 (61%) | -0.2% (156) | -1.1% to +1.5% | -2.2% (156) | -3.1% to -0.5% | 3.14% (141) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 429 | 6 | 236 (55%) | -0.1% (232) | -0.8% to +0.3% | -2.0% (236) | -2.7% to -1.6% | 3.26% (232) |
| research list | AH 0 | 43 | 5 | 38 (88%) | +0.5% (38) | -0.0% to +1.7% | -1.3% (38) | -2.0% to -0.2% | 2.96% (38) |
| research list | minus lines | 310 | 6 | 169 (55%) | +0.5% (169) | -0.2% to +1.7% | -1.5% (169) | -2.3% to -0.4% | 2.87% (150) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 39 | 2 | 36 (92%) | -0.1% (36) | — | -1.7% (36) | — | 3.42% (36) |
| Lucky_Picks | AH 0 | 18 | 2 | 17 (94%) | +0.6% (17) | — | -1.1% (17) | — | 3.42% (17) |
| Lucky_Picks | minus lines | 13 | 1 | 13 (100%) | +0.1% (13) | — | -1.9% (13) | — | 3.34% (11) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 40 | 40 | 5 | 22 (55%) | closing collector 21, line history 1 | +0.1% (22) | -1.1% to +1.7% | -1.6% (22) | -2.7% to -0.1% | 3.21% (22) | +0.03 (22) | -0.8 to +1.2 | 0 of 1 (0%; —) |
| master | La Liga | 38 | 38 | 5 | 26 (68%) | closing collector 25, closing collector, 1X2 (same settlement) 1 | -0.1% (26) | -1.2% to +1.1% | -1.8% (26) | -2.9% to -0.6% | 3.11% (25) | -0.17 (26) | -0.9 to +0.6 | 0 of 3 (0%; —) |
| master | Bundesliga | 25 | 25 | 5 | 15 (60%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +1.0% (15) | -0.7% to +5.1% | -0.8% (15) | -2.3% to +3.2% | 3.20% (14) | +0.56 (15) | -0.7 to +3.4 | 1 of 2 (50%; —) |
| master | Serie A | 32 | 32 | 5 | 25 (78%) | closing collector 24, closing collector, 1X2 (same settlement) 1 | +0.0% (25) | -1.3% to +1.1% | -1.6% (25) | -3.0% to -0.6% | 3.07% (24) | -0.04 (25) | -1.1 to +0.7 | 1 of 4 (25%; —) |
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
| cagey tier | Serie A | 87 | 49 | 6 | 50 (57%) | closing collector 46, closing collector, 1X2 (same settlement) 4 | +0.6% (50) | -0.2% to +1.2% | -1.1% (50) | -1.9% to -0.6% | 2.95% (44) | +0.40 (48) | -0.2 to +0.9 | 2 of 6 (33%; —) |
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
| research list | Serie A | 104 | 54 | 6 | 56 (54%) | closing collector 53, closing collector, 1X2 (same settlement) 3 | +0.1% (56) | -0.6% to +0.7% | -1.7% (56) | -2.5% to -1.1% | 2.89% (51) | +0.05 (54) | -0.5 to +0.6 | 1 of 6 (17%; —) |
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
| Lucky_Picks | Serie A | 9 | 9 | 2 | 9 (100%) | closing collector 9 | +1.1% (9) | — | -0.4% (9) | — | 3.17% (9) | +0.85 (9) | — | 3 of 4 (75%; —) |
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

Locked holdouts: master: cagey refit forward holdout 57, forward holdout 108, forward holdout 2 120; cagey tier: cagey refit forward holdout 128, forward holdout 353, forward holdout 2 260; research list: cagey refit forward holdout 135, forward holdout 466, forward holdout 2 271; Lucky_Picks: cagey refit forward holdout 42, forward holdout 2 42. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
