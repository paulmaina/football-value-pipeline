# Closing-line value scoreboard

Reviewed 2026-12-20T17:42:58.011763+00:00 (clv-scoreboard-v2).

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

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 153 | 5 | 116 (76%) | -0.1% (116) | -0.6% to +0.1% | -1.8% (116) | -2.3% to -1.5% | 3.38% (116) |
| master | AH 0 | 72 | 5 | 48 (67%) | -0.5% (48) | -1.5% to +0.2% | -2.1% (48) | -3.2% to -1.4% | 3.28% (48) |
| master | minus lines | 85 | 5 | 60 (71%) | +0.1% (60) | -1.3% to +1.5% | -1.9% (60) | -3.3% to -0.5% | 3.49% (52) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 313 | 6 | 194 (62%) | +0.1% (187) | -0.3% to +0.4% | -1.6% (194) | -2.1% to -1.2% | 3.40% (187) |
| cagey tier | AH 0 | 119 | 6 | 81 (68%) | +0.0% (81) | -1.1% to +0.8% | -1.8% (81) | -2.8% to -0.9% | 3.20% (81) |
| cagey tier | minus lines | 257 | 6 | 157 (61%) | -0.2% (157) | -1.1% to +1.4% | -2.2% (157) | -3.1% to -0.6% | 3.14% (142) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 440 | 6 | 247 (56%) | -0.1% (243) | -0.8% to +0.3% | -2.0% (247) | -2.6% to -1.6% | 3.26% (243) |
| research list | AH 0 | 44 | 5 | 39 (89%) | +0.7% (39) | +0.0% to +2.0% | -1.2% (39) | -1.9% to +0.1% | 2.96% (39) |
| research list | minus lines | 311 | 6 | 170 (55%) | +0.5% (170) | -0.2% to +1.7% | -1.6% (170) | -2.3% to -0.4% | 2.87% (151) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 44 | 2 | 41 (93%) | +0.0% (41) | — | -1.6% (41) | — | 3.40% (41) |
| Lucky_Picks | AH 0 | 18 | 2 | 17 (94%) | +0.6% (17) | — | -1.1% (17) | — | 3.42% (17) |
| Lucky_Picks | minus lines | 14 | 2 | 14 (100%) | +0.3% (14) | — | -1.7% (14) | — | 3.29% (12) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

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
