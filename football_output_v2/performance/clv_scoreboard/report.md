# Closing-line value scoreboard

Reviewed 2026-12-21T03:50:01.901195+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1263 of 2096 graded picks on the four lists have a real Pinnacle close (60%). 215 of 229 graded picks kicking off in the 7 days to 2026-12-21 have a real Pinnacle close (94%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.2%, 239 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -2.8% to -0.6%; 35 and 82 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.6%, 450 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.6%, 95% interval -2.1% to +2.3%; 29 and 172 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 482 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +1.6%; 35 and 186 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.3% over 74 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.0% (28 and 21 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 325 | 325 | 5 | 239 (74%) | closing collector 230, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (239) | -0.7% to +0.2% | -1.9% (239) | -2.5% to -1.5% | 3.39% (231) | -0.21 (239) | -0.6 to +0.1 | 22 of 47 (47%; —) |
| cagey tier | 762 | 468 | 6 | 460 (60%) | closing collector 437, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (450) | -0.6% to +0.6% | -1.9% (460) | -2.4% to -1.3% | 3.28% (427) | -0.12 (449) | -0.5 to +0.2 | 31 of 72 (43%; —) |
| research list | 931 | 508 | 6 | 490 (53%) | closing collector 464, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (482) | -0.2% to +0.5% | -1.8% (490) | -2.1% to -1.4% | 3.11% (450) | +0.04 (473) | -0.3 to +0.3 | 33 of 76 (43%; —) |
| Lucky_Picks | 78 | 78 | 2 | 74 (95%) | closing collector 72, closing collector, 1X2 (same settlement) 2 | +0.3% (74) | — | -1.4% (74) | — | 3.38% (72) | +0.16 (74) | — | 16 of 34 (47%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 101 | 5 | 82 (81%) | +0.3% (82) | -0.4% to +1.1% | -1.5% (82) | -2.2% to -0.6% | 3.37% (78) |
| master | 2-4h | 87 | 5 | 65 (75%) | -0.4% (65) | -1.3% to +0.1% | -2.2% (65) | -2.9% to -1.6% | 3.37% (63) |
| master | 4-8h | 73 | 5 | 57 (78%) | +0.0% (57) | -0.5% to +0.6% | -1.7% (57) | -2.3% to -1.0% | 3.50% (55) |
| master | 8h+ | 64 | 5 | 35 (55%) | -1.1% (35) | -1.8% to -0.4% | -2.9% (35) | -3.5% to -2.2% | 3.31% (35) |
| cagey tier | <2h | 232 | 6 | 175 (75%) | +0.3% (172) | -0.5% to +1.3% | -1.5% (175) | -2.4% to -0.5% | 3.26% (168) |
| cagey tier | 2-4h | 231 | 6 | 119 (52%) | -0.3% (118) | -1.0% to +1.6% | -2.2% (119) | -2.9% to -0.4% | 3.33% (113) |
| cagey tier | 4-8h | 200 | 5 | 134 (67%) | -0.1% (131) | -0.6% to +0.4% | -1.9% (134) | -2.5% to -1.4% | 3.29% (120) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 278 | 6 | 188 (68%) | +0.3% (186) | -0.0% to +0.7% | -1.6% (188) | -1.9% to -1.4% | 3.06% (178) |
| research list | 2-4h | 269 | 6 | 133 (49%) | -0.1% (132) | -0.8% to +0.8% | -2.0% (133) | -2.8% to -1.1% | 3.22% (124) |
| research list | 4-8h | 253 | 6 | 131 (52%) | +0.3% (129) | -0.4% to +0.9% | -1.6% (131) | -2.4% to -1.1% | 3.12% (115) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 22 | 2 | 21 (95%) | +0.4% (21) | — | -1.3% (21) | — | 3.34% (20) |
| Lucky_Picks | 2-4h | 15 | 2 | 14 (93%) | +0.3% (14) | — | -1.5% (14) | — | 3.58% (14) |
| Lucky_Picks | 4-8h | 12 | 2 | 11 (92%) | -0.5% (11) | — | -2.1% (11) | — | 3.31% (11) |
| Lucky_Picks | 8h+ | 29 | 2 | 28 (97%) | +0.4% (28) | — | -1.2% (28) | — | 3.33% (27) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 161 | 5 | 124 (77%) | -0.2% (124) | -0.6% to +0.1% | -1.9% (124) | -2.3% to -1.6% | 3.37% (124) |
| master | AH 0 | 76 | 5 | 52 (68%) | -0.4% (52) | -1.4% to +0.2% | -2.1% (52) | -3.0% to -1.4% | 3.28% (52) |
| master | minus lines | 88 | 5 | 63 (72%) | +0.0% (63) | -1.3% to +1.1% | -2.0% (63) | -3.3% to -1.0% | 3.54% (55) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 323 | 6 | 204 (63%) | +0.2% (197) | -0.2% to +0.5% | -1.6% (204) | -2.0% to -1.2% | 3.39% (197) |
| cagey tier | AH 0 | 122 | 6 | 84 (69%) | +0.0% (84) | -1.0% to +0.8% | -1.7% (84) | -2.7% to -0.8% | 3.21% (84) |
| cagey tier | minus lines | 261 | 6 | 161 (62%) | -0.2% (161) | -1.1% to +1.2% | -2.3% (161) | -3.1% to -0.8% | 3.17% (146) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 454 | 6 | 261 (57%) | -0.1% (257) | -0.7% to +0.3% | -1.9% (261) | -2.6% to -1.5% | 3.27% (257) |
| research list | AH 0 | 47 | 5 | 42 (89%) | +0.7% (42) | +0.1% to +1.9% | -1.1% (42) | -1.7% to +0.0% | 2.97% (42) |
| research list | minus lines | 311 | 6 | 170 (55%) | +0.5% (170) | -0.2% to +1.7% | -1.6% (170) | -2.3% to -0.4% | 2.87% (151) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 46 | 2 | 43 (93%) | +0.0% (43) | — | -1.5% (43) | — | 3.38% (43) |
| Lucky_Picks | AH 0 | 19 | 2 | 18 (95%) | +0.9% (18) | — | -0.8% (18) | — | 3.40% (18) |
| Lucky_Picks | minus lines | 13 | 1 | 13 (100%) | +0.1% (13) | — | -1.9% (13) | — | 3.34% (11) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 43 | 43 | 5 | 25 (58%) | closing collector 24, line history 1 | +0.0% (25) | -1.0% to +1.2% | -1.6% (25) | -2.7% to -0.5% | 3.21% (25) | +0.02 (25) | -0.8 to +0.9 | 1 of 4 (25%; —) |
| master | La Liga | 43 | 43 | 5 | 31 (72%) | closing collector 30, closing collector, 1X2 (same settlement) 1 | -0.3% (31) | -1.2% to +0.5% | -1.9% (31) | -2.9% to -1.2% | 3.12% (30) | -0.31 (31) | -0.9 to +0.2 | 3 of 8 (38%; —) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | -0.7% to +3.7% | -0.6% (18) | -2.3% to +1.8% | 3.16% (17) | +0.71 (18) | -0.6 to +2.5 | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | -1.3% to +1.0% | -1.5% (29) | -3.0% to -0.6% | 3.04% (28) | +0.05 (29) | -1.1 to +0.7 | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | -1.5% to +3.3% | -1.6% (15) | -3.4% to +1.1% | 3.76% (14) | +0.12 (15) | -1.1 to +1.9 | 3 of 4 (75%; —) |
| master | Primeira Liga | 24 | 24 | 4 | 21 (88%) | closing collector 21 | -0.5% (21) | -1.8% to +0.8% | -2.1% (21) | -3.4% to -0.8% | 3.50% (21) | -0.28 (21) | -1.3 to +0.7 | 1 of 4 (25%; —) |
| master | Super Lig | 32 | 32 | 5 | 19 (59%) | closing collector 19 | -1.3% (19) | -3.0% to +0.2% | -3.2% (19) | -4.9% to -1.8% | 3.47% (19) | -0.92 (19) | -2.3 to +0.1 | 3 of 7 (43%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 115 | 66 | 6 | 59 (51%) | closing collector 54, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (55) | +0.2% to +1.3% | -0.9% (59) | -1.5% to -0.5% | 3.02% (55) | +0.36 (59) | -0.1 to +0.7 | 3 of 9 (33%; —) |
| cagey tier | La Liga | 95 | 56 | 6 | 58 (61%) | closing collector 58 | -0.2% (58) | -0.8% to +0.8% | -2.0% (58) | -2.6% to -0.9% | 3.09% (57) | -0.45 (57) | -0.7 to -0.1 | 6 of 12 (50%; —) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | -0.3% to +2.4% | -1.1% (41) | -2.1% to -0.1% | 3.58% (32) | +0.72 (38) | -0.2 to +2.0 | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 51 | 37 | 5 | 35 (69%) | closing collector 35 | -0.8% (35) | -2.1% to +0.6% | -2.6% (35) | -4.0% to -1.2% | 3.39% (35) | -0.44 (35) | -1.3 to +0.4 | 2 of 6 (33%; —) |
| cagey tier | Super Lig | 82 | 45 | 6 | 34 (41%) | closing collector 33, closing collector, 1X2 (same settlement) 1 | -0.3% (33) | -1.5% to +1.1% | -2.3% (34) | -3.4% to -1.0% | 3.38% (31) | -0.73 (32) | -1.9 to +0.1 | 1 of 5 (20%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 129 | 68 | 6 | 65 (50%) | closing collector 61, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (62) | +0.3% to +0.9% | -1.3% (65) | -1.6% to -0.9% | 2.88% (60) | +0.22 (63) | +0.0 to +0.4 | 5 of 10 (50%; —) |
| research list | La Liga | 113 | 61 | 6 | 64 (57%) | closing collector 63, closing collector, 1X2 (same settlement) 1 | +0.2% (64) | -0.4% to +0.9% | -1.7% (64) | -2.3% to -0.9% | 2.92% (60) | +0.02 (61) | -0.5 to +0.5 | 4 of 12 (33%; —) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 58 | 37 | 5 | 34 (59%) | closing collector 34 | -0.3% (34) | -1.6% to +0.6% | -2.3% (34) | -3.5% to -1.5% | 3.31% (34) | -0.18 (34) | -1.1 to +0.4 | 3 of 6 (50%; —) |
| research list | Super Lig | 93 | 48 | 6 | 42 (45%) | closing collector 40, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (40) | -1.7% to +0.3% | -2.7% (42) | -3.9% to -1.8% | 3.34% (37) | -0.53 (38) | -1.3 to +0.0 | 1 of 5 (20%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +1.0% (6) | — | -0.7% (6) | — | 3.37% (6) | +0.70 (6) | — | 1 of 3 (33%; —) |
| Lucky_Picks | La Liga | 7 | 7 | 2 | 7 (100%) | closing collector 7 | +1.1% (7) | — | -0.4% (7) | — | 3.09% (7) | +0.73 (7) | — | 0 of 4 (0%; —) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 7 | 7 | 2 | 7 (100%) | closing collector 7 | -0.1% (7) | — | -1.8% (7) | — | 3.53% (7) | +0.01 (7) | — | 3 of 5 (60%; —) |
| Lucky_Picks | Super Lig | 5 | 5 | 2 | 4 (80%) | closing collector 4 | -0.3% (4) | — | -2.1% (4) | — | 3.39% (4) | -0.04 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Championship | 6 | 6 | 1 | 5 (83%) | closing collector 5 | -0.8% (5) | — | -2.4% (5) | — | 3.53% (5) | -0.63 (5) | — | 5 of 5 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 82, forward holdout 108, forward holdout 2 145; cagey tier: cagey refit forward holdout 158, forward holdout 353, forward holdout 2 290; research list: cagey refit forward holdout 165, forward holdout 466, forward holdout 2 301; Lucky_Picks: cagey refit forward holdout 51, forward holdout 2 51. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
