# Closing-line value scoreboard

Reviewed 2026-12-30T10:35:08.215238+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 6 weeks. 1441 of 2275 graded picks on the four lists have a real Pinnacle close (63%). 145 of 146 graded picks kicking off in the 7 days to 2026-12-30 have a real Pinnacle close (99%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.5% to +0.2%, 283 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.2%, 95% interval -2.6% to +0.0%; 37 and 102 picks; the interval spans zero).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.5% to +0.5%, 503 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.4%, 95% interval -1.8% to +2.3%; 29 and 196 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 535 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.6% to +2.0%; 35 and 210 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.1% over 102 picks in 4 kickoff week(s), fewer than 6 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.4% (29 and 27 picks), fewer than 6 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 369 | 369 | 7 | 283 (77%) | closing collector 274, closing collector, 1X2 (same settlement) 8, line history 1 | -0.1% (283) | -0.5% to +0.2% | -1.9% (283) | -2.3% to -1.5% | 3.39% (275) | -0.16 (283) | -0.5 to +0.1 | 38 of 78 (49%; —) |
| cagey tier | 815 | 521 | 8 | 513 (63%) | closing collector 490, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (503) | -0.5% to +0.5% | -1.8% (513) | -2.3% to -1.3% | 3.29% (480) | -0.09 (502) | -0.4 to +0.1 | 47 of 109 (43%; —) |
| research list | 984 | 561 | 8 | 543 (55%) | closing collector 517, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (535) | -0.1% to +0.5% | -1.7% (543) | -2.1% to -1.5% | 3.15% (503) | +0.05 (526) | -0.2 to +0.3 | 51 of 113 (45%; —) |
| Lucky_Picks | 107 | 107 | 4 | 102 (95%) | closing collector 100, closing collector, 1X2 (same settlement) 2 | +0.1% (102) | — | -1.6% (102) | — | 3.39% (100) | +0.07 (102) | — | 31 of 62 (50%; —) |

Picks with no closing price: master 86 of 369 graded picks (79 before it began); cagey tier 302 of 815 graded picks (298 before it began); research list 441 of 984 graded picks (438 before it began); Lucky_Picks 5 of 107 graded picks (1 before it began). The hourly price record began on 11 December 2026; before that only the quotes caught near kickoff gave a close, and many matches had none.

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 121 | 7 | 102 (84%) | +0.1% (102) | -0.4% to +0.9% | -1.6% (102) | -2.2% to -0.9% | 3.38% (98) |
| master | 2-4h | 106 | 7 | 84 (79%) | -0.1% (84) | -0.8% to +0.5% | -1.9% (84) | -2.5% to -1.2% | 3.36% (82) |
| master | 4-8h | 76 | 6 | 60 (79%) | -0.1% (60) | -0.7% to +0.5% | -1.8% (60) | -2.6% to -1.2% | 3.50% (58) |
| master | 8h+ | 66 | 7 | 37 (56%) | -1.0% (37) | -1.8% to -0.1% | -2.8% (37) | -3.5% to -1.8% | 3.31% (37) |
| cagey tier | <2h | 256 | 8 | 199 (78%) | +0.2% (196) | -0.6% to +1.1% | -1.6% (199) | -2.5% to -0.8% | 3.28% (192) |
| cagey tier | 2-4h | 254 | 8 | 142 (56%) | -0.1% (141) | -0.8% to +1.3% | -2.0% (142) | -2.7% to -0.5% | 3.34% (136) |
| cagey tier | 4-8h | 206 | 7 | 140 (68%) | +0.0% (137) | -0.5% to +0.5% | -1.9% (140) | -2.4% to -1.3% | 3.30% (126) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | — | -2.0% (32) | — | 3.13% (26) |
| research list | <2h | 302 | 8 | 212 (70%) | +0.3% (210) | -0.1% to +0.6% | -1.7% (212) | -2.0% to -1.4% | 3.11% (202) |
| research list | 2-4h | 292 | 8 | 156 (53%) | +0.0% (155) | -0.6% to +0.7% | -2.0% (156) | -2.6% to -1.2% | 3.24% (147) |
| research list | 4-8h | 259 | 8 | 137 (53%) | +0.4% (135) | -0.3% to +0.9% | -1.6% (137) | -2.3% to -0.9% | 3.14% (121) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 28 | 4 | 27 (96%) | +0.0% (27) | — | -1.7% (27) | — | 3.41% (26) |
| Lucky_Picks | 2-4h | 34 | 4 | 32 (94%) | +0.3% (32) | — | -1.4% (32) | — | 3.44% (32) |
| Lucky_Picks | 4-8h | 15 | 3 | 14 (93%) | -0.8% (14) | — | -2.4% (14) | — | 3.35% (14) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 185 | 7 | 148 (80%) | -0.2% (148) | -0.5% to +0.0% | -1.9% (148) | -2.2% to -1.6% | 3.37% (148) |
| master | AH 0 | 93 | 7 | 69 (74%) | -0.1% (69) | -0.9% to +0.5% | -1.8% (69) | -2.5% to -1.2% | 3.28% (69) |
| master | minus lines | 91 | 6 | 66 (73%) | +0.0% (66) | -1.4% to +0.9% | -2.1% (66) | -3.5% to -1.2% | 3.57% (58) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 354 | 8 | 235 (66%) | +0.1% (228) | -0.2% to +0.4% | -1.6% (235) | -2.0% to -1.3% | 3.39% (228) |
| cagey tier | AH 0 | 141 | 8 | 103 (73%) | +0.2% (103) | -0.6% to +0.9% | -1.5% (103) | -2.4% to -0.8% | 3.22% (103) |
| cagey tier | minus lines | 264 | 7 | 164 (62%) | -0.2% (164) | -1.1% to +1.0% | -2.3% (164) | -3.2% to -0.9% | 3.19% (149) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 496 | 8 | 303 (61%) | +0.0% (299) | -0.5% to +0.3% | -1.9% (303) | -2.5% to -1.5% | 3.30% (299) |
| research list | AH 0 | 57 | 7 | 52 (91%) | +0.7% (52) | +0.3% to +1.4% | -1.1% (52) | -1.5% to -0.4% | 3.06% (52) |
| research list | minus lines | 312 | 7 | 171 (55%) | +0.5% (171) | -0.2% to +1.7% | -1.6% (171) | -2.3% to -0.4% | 2.88% (152) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 64 | 4 | 60 (94%) | -0.1% (60) | — | -1.7% (60) | — | 3.36% (60) |
| Lucky_Picks | AH 0 | 28 | 4 | 27 (96%) | +0.8% (27) | — | -0.8% (27) | — | 3.37% (27) |
| Lucky_Picks | minus lines | 15 | 2 | 15 (100%) | -0.2% (15) | — | -2.3% (15) | — | 3.56% (13) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 55 | 55 | 7 | 37 (67%) | closing collector 36, line history 1 | +0.1% (37) | -0.7% to +0.9% | -1.6% (37) | -2.4% to -0.8% | 3.19% (37) | +0.05 (37) | -0.5 to +0.6 | 5 of 12 (42%; —) |
| master | La Liga | 44 | 44 | 6 | 32 (73%) | closing collector 31, closing collector, 1X2 (same settlement) 1 | -0.2% (32) | -1.2% to +0.6% | -1.8% (32) | -2.8% to -1.0% | 3.10% (31) | -0.25 (32) | -0.8 to +0.3 | 3 of 9 (33%; —) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | — | -0.6% (18) | — | 3.16% (17) | +0.71 (18) | — | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | — | -1.5% (29) | — | 3.04% (28) | +0.05 (29) | — | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | — | -3.0% (19) | — | 3.26% (19) | -1.02 (19) | — | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | — | -1.6% (15) | — | 3.76% (14) | +0.12 (15) | — | 3 of 4 (75%; —) |
| master | Primeira Liga | 32 | 32 | 6 | 29 (91%) | closing collector 29 | -0.3% (29) | -1.3% to +0.7% | -2.0% (29) | -3.0% to -1.0% | 3.59% (29) | -0.18 (29) | -1.0 to +0.5 | 4 of 12 (33%; —) |
| master | Super Lig | 34 | 34 | 5 | 21 (62%) | closing collector 21 | -1.2% (21) | — | -3.1% (21) | — | 3.46% (21) | -0.86 (21) | — | 4 of 9 (44%; —) |
| master | Championship | 30 | 30 | 3 | 28 (93%) | closing collector 28 | -0.1% (28) | — | -1.8% (28) | — | 3.45% (28) | -0.09 (28) | — | 14 of 19 (74%; —) |
| cagey tier | Premier League | 129 | 80 | 8 | 73 (57%) | closing collector 68, closing collector, 1X2 (same settlement) 4, line history 1 | +0.9% (69) | +0.3% to +1.2% | -0.9% (73) | -1.4% to -0.5% | 3.05% (69) | +0.43 (73) | +0.0 to +0.7 | 7 of 19 (37%; —) |
| cagey tier | La Liga | 96 | 57 | 7 | 59 (61%) | closing collector 59 | -0.1% (59) | -0.8% to +0.8% | -1.9% (59) | -2.6% to -0.9% | 3.08% (58) | -0.41 (58) | -0.7 to +0.0 | 6 of 13 (46%; —) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | — | -2.1% (40) | — | 2.98% (37) | -0.16 (38) | — | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | — | -3.1% (57) | — | 3.93% (55) | -0.83 (57) | — | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | — | -1.1% (41) | — | 3.58% (32) | +0.72 (38) | — | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 61 | 47 | 7 | 45 (74%) | closing collector 45 | -0.5% (45) | -1.6% to +0.8% | -2.4% (45) | -3.5% to -1.1% | 3.48% (45) | -0.26 (45) | -1.0 to +0.6 | 5 of 16 (31%; —) |
| cagey tier | Super Lig | 86 | 49 | 7 | 38 (44%) | closing collector 37, closing collector, 1X2 (same settlement) 1 | -0.6% (37) | -1.9% to +1.1% | -2.5% (38) | -3.8% to -1.0% | 3.38% (35) | -0.85 (36) | -1.9 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | Championship | 36 | 36 | 3 | 35 (97%) | closing collector 35 | -0.3% (35) | — | -2.0% (35) | — | 3.45% (35) | -0.23 (35) | — | 17 of 24 (71%; —) |
| research list | Premier League | 143 | 82 | 8 | 79 (55%) | closing collector 75, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (76) | +0.1% to +1.0% | -1.2% (79) | -1.7% to -0.8% | 2.94% (74) | +0.26 (77) | -0.1 to +0.6 | 11 of 20 (55%; —) |
| research list | La Liga | 114 | 62 | 7 | 65 (57%) | closing collector 64, closing collector, 1X2 (same settlement) 1 | +0.2% (65) | -0.4% to +0.8% | -1.7% (65) | -2.4% to -1.0% | 2.92% (61) | +0.00 (62) | -0.6 to +0.5 | 5 of 13 (38%; —) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | — | -1.9% (49) | — | 2.97% (46) | +0.12 (47) | — | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | — | -1.6% (49) | — | 3.38% (43) | -0.11 (49) | — | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 68 | 47 | 7 | 44 (65%) | closing collector 44 | +0.0% (44) | -1.0% to +1.0% | -1.9% (44) | -2.9% to -1.0% | 3.42% (44) | +0.08 (44) | -0.6 to +0.7 | 6 of 16 (38%; —) |
| research list | Super Lig | 97 | 52 | 7 | 46 (47%) | closing collector 44, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (44) | -1.7% to +0.1% | -2.8% (46) | -3.9% to -2.0% | 3.36% (41) | -0.56 (42) | -1.3 to -0.1 | 3 of 8 (38%; —) |
| research list | Championship | 36 | 36 | 3 | 36 (100%) | closing collector 36 | -0.1% (36) | — | -2.0% (36) | — | 3.44% (36) | -0.16 (36) | — | 14 of 25 (56%; —) |
| Lucky_Picks | Premier League | 13 | 13 | 4 | 13 (100%) | closing collector 13 | -0.2% (13) | — | -1.9% (13) | — | 3.18% (13) | -0.19 (13) | — | 6 of 10 (60%; —) |
| Lucky_Picks | La Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | +1.3% (8) | — | -0.2% (8) | — | 3.04% (8) | +0.88 (8) | — | 0 of 5 (0%; —) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 15 | 15 | 4 | 15 (100%) | closing collector 15 | +0.0% (15) | — | -1.8% (15) | — | 3.67% (15) | +0.04 (15) | — | 6 of 13 (46%; —) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 18 | 18 | 3 | 16 (89%) | closing collector 16 | -0.3% (16) | — | -1.9% (16) | — | 3.48% (16) | -0.22 (16) | — | 11 of 16 (69%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 105, forward holdout 108, forward holdout 2 168; cagey tier: cagey refit forward holdout 187, forward holdout 353, forward holdout 2 319; research list: cagey refit forward holdout 194, forward holdout 466, forward holdout 2 330; Lucky_Picks: cagey refit forward holdout 68, forward holdout 2 68. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
