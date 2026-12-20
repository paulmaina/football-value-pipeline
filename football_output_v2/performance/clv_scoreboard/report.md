# Closing-line value scoreboard

Reviewed 2026-12-20T20:03:17.154370+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1243 of 2076 graded picks on the four lists have a real Pinnacle close (60%). 197 of 211 graded picks kicking off in the 7 days to 2026-12-20 have a real Pinnacle close (93%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.2%, 233 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -2.8% to -0.6%; 35 and 82 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.6%, 443 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.6%, 95% interval -2.1% to +2.3%; 29 and 172 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 475 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +1.6%; 35 and 186 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 74 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is -0.1% (29 and 21 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 319 | 319 | 5 | 233 (73%) | closing collector 224, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (233) | -0.7% to +0.2% | -2.0% (233) | -2.5% to -1.5% | 3.38% (225) | -0.22 (233) | -0.6 to +0.1 | 20 of 41 (49%; —) |
| cagey tier | 755 | 461 | 6 | 453 (60%) | closing collector 430, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (443) | -0.6% to +0.6% | -1.9% (453) | -2.4% to -1.3% | 3.27% (420) | -0.12 (442) | -0.5 to +0.1 | 28 of 65 (43%; —) |
| research list | 924 | 501 | 6 | 483 (52%) | closing collector 457, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (475) | -0.2% to +0.5% | -1.8% (483) | -2.1% to -1.4% | 3.10% (443) | +0.04 (466) | -0.3 to +0.3 | 30 of 69 (43%; —) |
| Lucky_Picks | 78 | 78 | 2 | 74 (95%) | closing collector 72, closing collector, 1X2 (same settlement) 2 | +0.2% (74) | — | -1.5% (74) | — | 3.38% (72) | +0.13 (74) | — | 18 of 34 (53%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 101 | 5 | 82 (81%) | +0.3% (82) | -0.4% to +1.1% | -1.5% (82) | -2.2% to -0.6% | 3.37% (78) |
| master | 2-4h | 87 | 5 | 65 (75%) | -0.4% (65) | -1.3% to +0.1% | -2.2% (65) | -2.9% to -1.6% | 3.37% (63) |
| master | 4-8h | 67 | 5 | 51 (76%) | +0.0% (51) | -0.5% to +0.6% | -1.8% (51) | -2.4% to -1.0% | 3.48% (49) |
| master | 8h+ | 64 | 5 | 35 (55%) | -1.1% (35) | -1.8% to -0.4% | -2.9% (35) | -3.5% to -2.2% | 3.31% (35) |
| cagey tier | <2h | 232 | 6 | 175 (75%) | +0.3% (172) | -0.5% to +1.3% | -1.5% (175) | -2.4% to -0.5% | 3.26% (168) |
| cagey tier | 2-4h | 231 | 6 | 119 (52%) | -0.3% (118) | -1.0% to +1.6% | -2.2% (119) | -2.9% to -0.4% | 3.33% (113) |
| cagey tier | 4-8h | 193 | 5 | 127 (66%) | -0.1% (124) | -0.7% to +0.4% | -2.0% (127) | -2.6% to -1.4% | 3.27% (113) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 278 | 6 | 188 (68%) | +0.3% (186) | -0.0% to +0.7% | -1.6% (188) | -1.9% to -1.4% | 3.06% (178) |
| research list | 2-4h | 269 | 6 | 133 (49%) | -0.1% (132) | -0.8% to +0.8% | -2.0% (133) | -2.8% to -1.1% | 3.22% (124) |
| research list | 4-8h | 246 | 6 | 124 (50%) | +0.3% (122) | -0.5% to +0.9% | -1.6% (124) | -2.4% to -1.1% | 3.09% (108) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 22 | 2 | 21 (95%) | +0.4% (21) | — | -1.3% (21) | — | 3.34% (20) |
| Lucky_Picks | 2-4h | 17 | 2 | 16 (94%) | +0.4% (16) | — | -1.5% (16) | — | 3.52% (16) |
| Lucky_Picks | 4-8h | 9 | 2 | 8 (89%) | -0.9% (8) | — | -2.5% (8) | — | 3.34% (8) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.3% (29) | — | -1.3% (29) | — | 3.32% (28) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 157 | 5 | 120 (76%) | -0.2% (120) | -0.7% to +0.1% | -1.9% (120) | -2.3% to -1.6% | 3.37% (120) |
| master | AH 0 | 76 | 5 | 52 (68%) | -0.4% (52) | -1.4% to +0.2% | -2.1% (52) | -3.0% to -1.4% | 3.28% (52) |
| master | minus lines | 86 | 5 | 61 (71%) | +0.0% (61) | -1.4% to +1.0% | -2.0% (61) | -3.4% to -1.0% | 3.50% (53) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 318 | 6 | 199 (63%) | +0.2% (192) | -0.2% to +0.5% | -1.6% (199) | -2.0% to -1.2% | 3.40% (192) |
| cagey tier | AH 0 | 122 | 6 | 84 (69%) | +0.0% (84) | -1.0% to +0.8% | -1.7% (84) | -2.7% to -0.8% | 3.21% (84) |
| cagey tier | minus lines | 259 | 6 | 159 (61%) | -0.2% (159) | -1.1% to +1.2% | -2.3% (159) | -3.2% to -0.8% | 3.15% (144) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 447 | 6 | 254 (57%) | -0.1% (250) | -0.7% to +0.3% | -2.0% (254) | -2.6% to -1.5% | 3.26% (250) |
| research list | AH 0 | 47 | 5 | 42 (89%) | +0.7% (42) | +0.1% to +1.9% | -1.1% (42) | -1.7% to +0.0% | 2.97% (42) |
| research list | minus lines | 311 | 6 | 170 (55%) | +0.5% (170) | -0.2% to +1.7% | -1.6% (170) | -2.3% to -0.4% | 2.87% (151) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 45 | 2 | 42 (93%) | -0.1% (42) | — | -1.7% (42) | — | 3.39% (42) |
| Lucky_Picks | AH 0 | 19 | 2 | 18 (95%) | +0.9% (18) | — | -0.8% (18) | — | 3.40% (18) |
| Lucky_Picks | minus lines | 14 | 2 | 14 (100%) | +0.3% (14) | — | -1.7% (14) | — | 3.29% (12) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 43 | 43 | 5 | 25 (58%) | closing collector 24, line history 1 | +0.0% (25) | -1.0% to +1.2% | -1.6% (25) | -2.7% to -0.5% | 3.21% (25) | +0.02 (25) | -0.8 to +0.9 | 1 of 4 (25%; —) |
| master | La Liga | 42 | 42 | 5 | 30 (71%) | closing collector 29, closing collector, 1X2 (same settlement) 1 | -0.3% (30) | -1.2% to +0.5% | -1.9% (30) | -2.9% to -1.1% | 3.10% (29) | -0.31 (30) | -0.9 to +0.2 | 2 of 7 (29%; —) |
| master | Bundesliga | 27 | 27 | 5 | 17 (63%) | closing collector 16, closing collector, 1X2 (same settlement) 1 | +1.3% (17) | -0.7% to +4.4% | -0.5% (17) | -2.3% to +2.5% | 3.16% (16) | +0.76 (17) | -0.6 to +2.9 | 2 of 4 (50%; —) |
| master | Serie A | 35 | 35 | 5 | 28 (80%) | closing collector 27, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.3% to +1.1% | -1.5% (28) | -3.0% to -0.6% | 3.04% (27) | +0.05 (28) | -1.1 to +0.7 | 2 of 6 (33%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 23 | 23 | 5 | 14 (61%) | closing collector 13, closing collector, 1X2 (same settlement) 1 | +0.2% (14) | -2.1% to +3.2% | -1.8% (14) | -3.9% to +1.2% | 3.65% (13) | -0.05 (14) | -1.6 to +1.9 | 3 of 3 (100%; —) |
| master | Primeira Liga | 22 | 22 | 4 | 19 (86%) | closing collector 19 | -0.5% (19) | -1.9% to +0.8% | -2.1% (19) | -3.6% to -0.8% | 3.50% (19) | -0.30 (19) | -1.4 to +0.7 | 1 of 2 (50%; —) |
| master | Super Lig | 32 | 32 | 5 | 19 (59%) | closing collector 19 | -1.3% (19) | -3.0% to +0.2% | -3.2% (19) | -4.9% to -1.8% | 3.47% (19) | -0.92 (19) | -2.3 to +0.1 | 3 of 7 (43%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 115 | 66 | 6 | 59 (51%) | closing collector 54, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (55) | +0.2% to +1.3% | -0.9% (59) | -1.5% to -0.5% | 3.02% (55) | +0.36 (59) | -0.1 to +0.7 | 3 of 9 (33%; —) |
| cagey tier | La Liga | 94 | 55 | 6 | 57 (61%) | closing collector 57 | -0.2% (57) | -0.8% to +0.9% | -2.0% (57) | -2.6% to -0.9% | 3.08% (56) | -0.44 (56) | -0.7 to -0.1 | 5 of 11 (45%; —) |
| cagey tier | Bundesliga | 71 | 43 | 6 | 35 (49%) | closing collector 33, closing collector, 1X2 (same settlement) 2 | +0.4% (34) | -2.2% to +2.6% | -1.5% (35) | -4.2% to +0.7% | 3.08% (32) | +0.19 (34) | -1.7 to +1.8 | 1 of 8 (12%; —) |
| cagey tier | Serie A | 90 | 52 | 6 | 53 (59%) | closing collector 49, closing collector, 1X2 (same settlement) 4 | +0.6% (53) | -0.1% to +1.2% | -1.1% (53) | -1.9% to -0.6% | 2.94% (47) | +0.42 (51) | -0.1 to +0.9 | 3 of 8 (38%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 71 | 42 | 5 | 40 (56%) | closing collector 34, closing collector, 1X2 (same settlement) 6 | +0.8% (36) | -0.6% to +2.4% | -1.2% (40) | -2.3% to -0.1% | 3.53% (31) | +0.67 (37) | -0.3 to +2.0 | 4 of 7 (57%; —) |
| cagey tier | Primeira Liga | 49 | 35 | 5 | 33 (67%) | closing collector 33 | -0.8% (33) | -2.2% to +0.7% | -2.7% (33) | -4.1% to -1.1% | 3.39% (33) | -0.46 (33) | -1.3 to +0.5 | 2 of 4 (50%; —) |
| cagey tier | Super Lig | 82 | 45 | 6 | 34 (41%) | closing collector 33, closing collector, 1X2 (same settlement) 1 | -0.3% (33) | -1.5% to +1.1% | -2.3% (34) | -3.4% to -1.0% | 3.38% (31) | -0.73 (32) | -1.9 to +0.1 | 1 of 5 (20%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 129 | 68 | 6 | 65 (50%) | closing collector 61, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (62) | +0.3% to +0.9% | -1.3% (65) | -1.6% to -0.9% | 2.88% (60) | +0.22 (63) | +0.0 to +0.4 | 5 of 10 (50%; —) |
| research list | La Liga | 112 | 60 | 6 | 63 (56%) | closing collector 62, closing collector, 1X2 (same settlement) 1 | +0.2% (63) | -0.4% to +0.9% | -1.7% (63) | -2.3% to -0.9% | 2.91% (59) | +0.01 (60) | -0.5 to +0.5 | 4 of 11 (36%; —) |
| research list | Bundesliga | 93 | 53 | 6 | 47 (51%) | closing collector 44, closing collector, 1X2 (same settlement) 3 | +0.8% (46) | -0.0% to +2.0% | -1.2% (47) | -2.1% to +0.1% | 2.82% (43) | +0.50 (46) | -0.1 to +1.4 | 2 of 9 (22%; —) |
| research list | Serie A | 107 | 57 | 6 | 59 (55%) | closing collector 55, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (59) | -0.6% to +0.7% | -1.7% (59) | -2.5% to -1.1% | 2.88% (54) | +0.05 (57) | -0.5 to +0.5 | 2 of 8 (25%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 89 | 51 | 6 | 46 (52%) | closing collector 42, closing collector, 1X2 (same settlement) 4 | +0.4% (44) | -0.4% to +1.9% | -1.8% (46) | -2.6% to -0.6% | 3.36% (39) | +0.20 (43) | -0.4 to +0.9 | 5 of 8 (62%; —) |
| research list | Primeira Liga | 56 | 35 | 5 | 32 (57%) | closing collector 32 | -0.4% (32) | -1.7% to +0.6% | -2.4% (32) | -3.7% to -1.4% | 3.30% (32) | -0.19 (32) | -1.1 to +0.4 | 3 of 4 (75%; —) |
| research list | Super Lig | 93 | 48 | 6 | 42 (45%) | closing collector 40, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (40) | -1.7% to +0.3% | -2.7% (42) | -3.9% to -1.8% | 3.34% (37) | -0.53 (38) | -1.3 to +0.0 | 1 of 5 (20%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 7 | 7 | 2 | 7 (100%) | closing collector 7 | +1.2% (7) | — | -0.5% (7) | — | 3.28% (7) | +0.81 (7) | — | 1 of 4 (25%; —) |
| Lucky_Picks | La Liga | 8 | 8 | 2 | 8 (100%) | closing collector 8 | +0.6% (8) | — | -0.9% (8) | — | 3.09% (8) | +0.37 (8) | — | 1 of 5 (20%; —) |
| Lucky_Picks | Bundesliga | 5 | 5 | 2 | 5 (100%) | closing collector 5 | +1.1% (5) | — | -0.6% (5) | — | 3.29% (5) | +0.70 (5) | — | 1 of 2 (50%; —) |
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

Locked holdouts: master: cagey refit forward holdout 76, forward holdout 108, forward holdout 2 139; cagey tier: cagey refit forward holdout 151, forward holdout 353, forward holdout 2 283; research list: cagey refit forward holdout 158, forward holdout 466, forward holdout 2 294; Lucky_Picks: cagey refit forward holdout 50, forward holdout 2 50. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
