# Closing-line value scoreboard

Reviewed 2026-12-16T11:45:24.648972+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1074 of 1896 graded picks on the four lists have a real Pinnacle close (57%). 398 of 406 graded picks kicking off in the 7 days to 2026-12-16 have a real Pinnacle close (98%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.4%, 199 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.4%, 95% interval -3.6% to -0.5%; 29 and 72 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.6% to +0.7%, 385 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.9%, 95% interval -2.9% to +2.8%; 25 and 152 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.5%, 415 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +2.2%; 31 and 166 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 57 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.0% (25 and 16 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 280 | 280 | 5 | 199 (71%) | closing collector 191, closing collector, 1X2 (same settlement) 8 | -0.2% (199) | -0.7% to +0.4% | -2.0% (199) | -2.5% to -1.4% | 3.38% (191) | -0.21 (199) | -0.6 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | 694 | 400 | 6 | 395 (57%) | closing collector 373, closing collector, 1X2 (same settlement) 22 | -0.1% (385) | -0.6% to +0.7% | -1.9% (395) | -2.5% to -1.2% | 3.26% (362) | -0.17 (384) | -0.5 to +0.1 | 2 of 10 (20%; —) |
| research list | 863 | 440 | 6 | 423 (49%) | closing collector 401, closing collector, 1X2 (same settlement) 22 | +0.2% (415) | -0.2% to +0.5% | -1.8% (423) | -2.2% to -1.5% | 3.07% (384) | -0.01 (406) | -0.3 to +0.2 | 3 of 12 (25%; —) |
| Lucky_Picks | 59 | 59 | 2 | 57 (97%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | +0.2% (57) | — | -1.5% (57) | — | 3.40% (55) | +0.15 (57) | — | 6 of 17 (35%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 91 | 5 | 72 (79%) | +0.3% (72) | -0.5% to +1.7% | -1.5% (72) | -2.3% to -0.1% | 3.41% (68) |
| master | 2-4h | 79 | 5 | 59 (75%) | -0.4% (59) | -1.3% to +0.8% | -2.2% (59) | -3.0% to -1.1% | 3.36% (57) |
| master | 4-8h | 53 | 5 | 39 (74%) | -0.1% (39) | -1.0% to +0.8% | -1.8% (39) | -2.8% to -0.9% | 3.42% (37) |
| master | 8h+ | 57 | 4 | 29 (51%) | -1.2% (29) | -2.0% to -0.2% | -2.9% (29) | -3.6% to -1.9% | 3.29% (29) |
| cagey tier | <2h | 212 | 6 | 155 (73%) | +0.4% (152) | -0.5% to +1.9% | -1.5% (155) | -2.5% to +0.0% | 3.27% (148) |
| cagey tier | 2-4h | 214 | 6 | 103 (48%) | -0.7% (102) | -1.0% to +0.7% | -2.6% (103) | -2.9% to -1.2% | 3.32% (97) |
| cagey tier | 4-8h | 173 | 5 | 109 (63%) | -0.1% (106) | -0.8% to +0.5% | -2.0% (109) | -2.8% to -1.4% | 3.23% (95) |
| cagey tier | 8h+ | 95 | 5 | 28 (29%) | -0.4% (25) | -1.0% to +2.4% | -2.2% (28) | -2.7% to +0.4% | 3.04% (22) |
| research list | <2h | 258 | 6 | 168 (65%) | +0.4% (166) | +0.0% to +0.8% | -1.6% (168) | -1.9% to -1.3% | 3.04% (158) |
| research list | 2-4h | 252 | 6 | 116 (46%) | -0.4% (115) | -0.9% to +0.0% | -2.4% (116) | -2.9% to -2.0% | 3.21% (108) |
| research list | 4-8h | 226 | 6 | 105 (46%) | +0.4% (103) | -0.6% to +1.0% | -1.6% (105) | -2.6% to -1.0% | 3.03% (89) |
| research list | 8h+ | 127 | 6 | 34 (27%) | +0.4% (31) | -1.0% to +2.5% | -1.9% (34) | -3.1% to +0.2% | 2.88% (29) |
| Lucky_Picks | <2h | 17 | 2 | 16 (94%) | +0.5% (16) | — | -1.2% (16) | — | 3.39% (15) |
| Lucky_Picks | 2-4h | 13 | 2 | 12 (92%) | -0.1% (12) | — | -1.9% (12) | — | 3.61% (12) |
| Lucky_Picks | 4-8h | 4 | 2 | 4 (100%) | -1.1% (4) | — | -2.7% (4) | — | 3.17% (4) |
| Lucky_Picks | 8h+ | 25 | 1 | 25 (100%) | +0.4% (25) | — | -1.2% (25) | — | 3.34% (24) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 134 | 5 | 99 (74%) | -0.1% (99) | -0.7% to +0.2% | -1.8% (99) | -2.4% to -1.4% | 3.39% (99) |
| master | AH 0 | 65 | 5 | 44 (68%) | -0.5% (44) | -1.6% to +0.4% | -2.1% (44) | -3.3% to -1.3% | 3.29% (44) |
| master | minus lines | 81 | 4 | 56 (69%) | -0.1% (56) | -1.8% to +0.8% | -2.1% (56) | -3.7% to -1.3% | 3.43% (48) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 278 | 6 | 160 (58%) | +0.1% (153) | -0.4% to +0.5% | -1.6% (160) | -2.1% to -1.1% | 3.41% (153) |
| cagey tier | AH 0 | 108 | 6 | 72 (67%) | +0.0% (72) | -1.1% to +1.2% | -1.7% (72) | -2.9% to -0.5% | 3.21% (72) |
| cagey tier | minus lines | 252 | 5 | 152 (60%) | -0.3% (152) | -1.2% to +1.3% | -2.3% (152) | -3.2% to -0.7% | 3.11% (137) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 402 | 6 | 210 (52%) | -0.2% (206) | -1.0% to +0.3% | -2.1% (210) | -2.9% to -1.6% | 3.24% (206) |
| research list | AH 0 | 33 | 5 | 28 (85%) | +0.7% (28) | -0.1% to +4.1% | -1.1% (28) | -1.9% to +2.3% | 2.93% (28) |
| research list | minus lines | 309 | 6 | 168 (54%) | +0.5% (168) | -0.2% to +1.7% | -1.6% (168) | -2.3% to -0.4% | 2.87% (150) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 28 | 2 | 27 (96%) | +0.1% (27) | — | -1.5% (27) | — | 3.42% (27) |
| Lucky_Picks | AH 0 | 18 | 2 | 17 (94%) | +0.6% (17) | — | -1.1% (17) | — | 3.42% (17) |
| Lucky_Picks | minus lines | 13 | 1 | 13 (100%) | +0.1% (13) | — | -1.9% (13) | — | 3.34% (11) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 39 | 39 | 5 | 21 (54%) | closing collector 21 | +0.0% (21) | -1.1% to +1.6% | -1.7% (21) | -2.7% to -0.0% | 3.08% (21) | -0.02 (21) | -0.8 to +1.2 | — |
| master | La Liga | 36 | 36 | 5 | 25 (69%) | closing collector 24, closing collector, 1X2 (same settlement) 1 | -0.2% (25) | -1.3% to +1.0% | -1.8% (25) | -3.0% to -0.6% | 3.11% (24) | -0.22 (25) | -0.9 to +0.5 | 0 of 2 (0%; —) |
| master | Bundesliga | 23 | 23 | 4 | 14 (61%) | closing collector 13, closing collector, 1X2 (same settlement) 1 | +0.2% (14) | -1.0% to +2.6% | -1.5% (14) | -2.6% to +0.3% | 3.17% (13) | +0.04 (14) | -0.9 to +1.8 | 1 of 1 (100%; —) |
| master | Serie A | 29 | 29 | 5 | 22 (76%) | closing collector 21, closing collector, 1X2 (same settlement) 1 | -0.1% (22) | -1.3% to +1.3% | -1.7% (22) | -3.0% to -0.3% | 3.01% (21) | -0.09 (22) | -1.1 to +0.9 | 1 of 1 (100%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 19 | 19 | 4 | 11 (58%) | closing collector 10, closing collector, 1X2 (same settlement) 1 | +0.9% (11) | -1.6% to +5.7% | -1.1% (11) | -3.6% to +3.5% | 3.68% (10) | +0.53 (11) | -1.2 to +3.3 | — |
| master | Primeira Liga | 21 | 21 | 4 | 18 (86%) | closing collector 18 | -0.6% (18) | -2.5% to +0.8% | -2.2% (18) | -4.2% to -0.8% | 3.50% (18) | -0.35 (18) | -1.8 to +0.7 | 0 of 1 (0%; —) |
| master | Super Lig | 27 | 27 | 5 | 14 (52%) | closing collector 14 | -0.5% (14) | -2.0% to +0.4% | -2.4% (14) | -4.0% to -1.5% | 3.45% (14) | -0.29 (14) | -1.6 to +0.3 | 0 of 2 (0%; —) |
| master | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — | — | — | — (0) | — | — |
| cagey tier | Premier League | 106 | 57 | 6 | 50 (47%) | closing collector 46, closing collector, 1X2 (same settlement) 4 | +0.8% (46) | +0.1% to +1.4% | -1.0% (50) | -1.6% to -0.4% | 2.94% (46) | +0.31 (50) | -0.2 to +0.7 | — |
| cagey tier | La Liga | 86 | 47 | 6 | 49 (57%) | closing collector 49 | -0.2% (49) | -0.9% to +1.1% | -2.0% (49) | -2.7% to -0.7% | 3.05% (48) | -0.52 (48) | -0.7 to -0.1 | 2 of 3 (67%; —) |
| cagey tier | Bundesliga | 63 | 35 | 5 | 28 (44%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.6% (27) | -3.2% to +0.7% | -2.5% (28) | -4.9% to -1.2% | 3.08% (25) | -0.49 (27) | -2.2 to +0.4 | 0 of 1 (0%; —) |
| cagey tier | Serie A | 82 | 44 | 6 | 45 (55%) | closing collector 41, closing collector, 1X2 (same settlement) 4 | +0.5% (45) | -0.2% to +1.3% | -1.2% (45) | -2.0% to -0.5% | 2.89% (39) | +0.40 (43) | -0.2 to +1.1 | 0 of 1 (0%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 63 | 34 | 4 | 33 (52%) | closing collector 27, closing collector, 1X2 (same settlement) 6 | +1.1% (29) | -0.5% to +3.4% | -1.0% (33) | -2.2% to +0.4% | 3.54% (24) | +0.88 (30) | -0.2 to +2.7 | — |
| cagey tier | Primeira Liga | 46 | 32 | 5 | 30 (65%) | closing collector 30 | -0.9% (30) | -2.5% to +0.8% | -2.8% (30) | -4.5% to -1.0% | 3.37% (30) | -0.53 (30) | -1.5 to +0.6 | 0 of 1 (0%; —) |
| cagey tier | Super Lig | 77 | 40 | 6 | 29 (38%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.1% to +1.6% | -1.9% (29) | -3.1% to -0.8% | 3.34% (26) | -0.46 (27) | -1.7 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — | — | — | — (0) | — | — |
| research list | Premier League | 120 | 59 | 6 | 56 (47%) | closing collector 53, closing collector, 1X2 (same settlement) 3 | +0.6% (53) | +0.2% to +0.9% | -1.3% (56) | -1.7% to -0.9% | 2.79% (51) | +0.20 (54) | -0.0 to +0.4 | 1 of 1 (100%; —) |
| research list | La Liga | 104 | 52 | 6 | 55 (53%) | closing collector 54, closing collector, 1X2 (same settlement) 1 | +0.1% (55) | -0.5% to +0.8% | -1.8% (55) | -2.4% to -1.0% | 2.87% (51) | -0.10 (52) | -0.6 to +0.4 | 1 of 3 (33%; —) |
| research list | Bundesliga | 85 | 45 | 5 | 39 (46%) | closing collector 37, closing collector, 1X2 (same settlement) 2 | +0.5% (38) | -0.2% to +1.6% | -1.6% (39) | -2.3% to -0.7% | 2.80% (36) | +0.21 (38) | -0.3 to +1.0 | 0 of 1 (0%; —) |
| research list | Serie A | 99 | 49 | 6 | 51 (52%) | closing collector 48, closing collector, 1X2 (same settlement) 3 | +0.0% (51) | -0.6% to +0.7% | -1.8% (51) | -2.6% to -1.1% | 2.85% (46) | -0.03 (49) | -0.5 to +0.5 | 0 of 1 (0%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 81 | 43 | 5 | 39 (48%) | closing collector 35, closing collector, 1X2 (same settlement) 4 | +0.6% (37) | -0.5% to +2.2% | -1.8% (39) | -2.8% to -0.2% | 3.33% (32) | +0.29 (36) | -0.5 to +1.2 | 1 of 1 (100%; —) |
| research list | Primeira Liga | 53 | 32 | 5 | 29 (55%) | closing collector 29 | -0.3% (29) | -1.8% to +1.1% | -2.3% (29) | -3.8% to -1.1% | 3.30% (29) | -0.13 (29) | -1.2 to +0.7 | 0 of 1 (0%; —) |
| research list | Super Lig | 88 | 43 | 6 | 37 (42%) | closing collector 36, closing collector, 1X2 (same settlement) 1 | -0.7% (35) | -2.0% to +0.3% | -2.9% (37) | -4.3% to -1.8% | 3.32% (32) | -0.59 (33) | -1.5 to +0.0 | 0 of 2 (0%; —) |
| research list | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — | — | — | — (0) | — | — |
| Lucky_Picks | Premier League | 4 | 4 | 2 | 4 (100%) | closing collector 4 | +1.6% (4) | — | -0.3% (4) | — | 3.35% (4) | +1.09 (4) | — | 0 of 1 (0%; —) |
| Lucky_Picks | La Liga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +1.1% (6) | — | -0.4% (6) | — | 3.08% (6) | +0.66 (6) | — | 0 of 3 (0%; —) |
| Lucky_Picks | Bundesliga | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -0.1% (4) | — | -1.8% (4) | — | 3.34% (4) | -0.15 (4) | — | 1 of 1 (100%; —) |
| Lucky_Picks | Serie A | 8 | 8 | 2 | 8 (100%) | closing collector 8 | +1.3% (8) | — | -0.2% (8) | — | 3.18% (8) | +1.02 (8) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 3 | 3 | 1 | 3 (100%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 4 | 4 | 2 | 4 (100%) | closing collector 4 | -0.4% (4) | — | -2.0% (4) | — | 3.54% (4) | -0.10 (4) | — | 2 of 2 (100%; —) |
| Lucky_Picks | Super Lig | 5 | 5 | 2 | 4 (80%) | closing collector 4 | -0.3% (4) | — | -2.1% (4) | — | 3.39% (4) | -0.04 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — | — | — | — (0) | — | — |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 46, forward holdout 108, forward holdout 2 109; cagey tier: cagey refit forward holdout 102, forward holdout 353, forward holdout 2 234; research list: cagey refit forward holdout 109, forward holdout 466, forward holdout 2 245; Lucky_Picks: cagey refit forward holdout 38, forward holdout 2 38. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
