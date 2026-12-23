# Closing-line value scoreboard

Reviewed 2026-12-23T07:57:46.150626+00:00 (clv-scoreboard-v2).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1296 of 2129 graded picks on the four lists have a real Pinnacle close (61%). 222 of 233 graded picks kicking off in the 7 days to 2026-12-23 have a real Pinnacle close (95%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.2%, 246 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.3%, 95% interval -2.7% to -0.5%; 35 and 84 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.5% to +0.5%, 460 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.5%, 95% interval -2.0% to +2.5%; 29 and 176 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 492 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.6% to +1.9%; 35 and 190 picks; the interval spans zero).
- Lucky_Picks: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.6% to +0.7%, 80 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.2%, 95% interval -0.3% to +1.0%; 29 and 22 picks; the interval spans zero).

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 332 | 332 | 6 | 246 (74%) | closing collector 237, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (246) | -0.7% to +0.2% | -2.0% (246) | -2.5% to -1.6% | 3.40% (238) | -0.22 (246) | -0.6 to +0.1 | 25 of 54 (46%; 25% to 51%) |
| cagey tier | 772 | 478 | 7 | 470 (61%) | closing collector 447, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (460) | -0.5% to +0.5% | -1.9% (470) | -2.4% to -1.4% | 3.28% (437) | -0.13 (459) | -0.5 to +0.1 | 34 of 81 (42%; 20% to 46%) |
| research list | 941 | 518 | 7 | 500 (53%) | closing collector 474, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (492) | -0.1% to +0.5% | -1.8% (500) | -2.1% to -1.5% | 3.12% (460) | +0.03 (483) | -0.3 to +0.2 | 37 of 85 (44%; 25% to 48%) |
| Lucky_Picks | 84 | 84 | 3 | 80 (95%) | closing collector 78, closing collector, 1X2 (same settlement) 2 | +0.2% (80) | -0.6% to +0.7% | -1.5% (80) | -2.6% to -0.9% | 3.40% (78) | +0.12 (80) | -0.5 to +0.5 | 19 of 40 (48%; 35% to 61%) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 103 | 6 | 84 (82%) | +0.2% (84) | -0.6% to +1.0% | -1.5% (84) | -2.3% to -0.7% | 3.39% (80) |
| master | 2-4h | 90 | 6 | 68 (76%) | -0.4% (68) | -1.2% to +0.2% | -2.2% (68) | -2.9% to -1.6% | 3.34% (66) |
| master | 4-8h | 75 | 6 | 59 (79%) | +0.0% (59) | -0.5% to +0.6% | -1.7% (59) | -2.3% to -1.1% | 3.52% (57) |
| master | 8h+ | 64 | 5 | 35 (55%) | -1.1% (35) | -1.8% to -0.4% | -2.9% (35) | -3.5% to -2.2% | 3.31% (35) |
| cagey tier | <2h | 236 | 7 | 179 (76%) | +0.2% (176) | -0.7% to +1.2% | -1.6% (179) | -2.6% to -0.7% | 3.27% (172) |
| cagey tier | 2-4h | 235 | 7 | 123 (52%) | -0.3% (122) | -1.0% to +1.4% | -2.2% (123) | -2.8% to -0.5% | 3.32% (117) |
| cagey tier | 4-8h | 202 | 6 | 136 (67%) | -0.1% (133) | -0.6% to +0.4% | -1.9% (136) | -2.6% to -1.5% | 3.30% (122) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 282 | 7 | 192 (68%) | +0.3% (190) | -0.1% to +0.7% | -1.7% (192) | -2.0% to -1.4% | 3.08% (182) |
| research list | 2-4h | 273 | 7 | 137 (50%) | -0.1% (136) | -0.8% to +0.8% | -2.0% (137) | -2.8% to -1.1% | 3.22% (128) |
| research list | 4-8h | 255 | 7 | 133 (52%) | +0.3% (131) | -0.4% to +0.9% | -1.6% (133) | -2.3% to -1.0% | 3.13% (117) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 23 | 3 | 22 (96%) | +0.1% (22) | -4.7% to +0.5% | -1.6% (22) | -7.7% to -1.0% | 3.43% (21) |
| Lucky_Picks | 2-4h | 17 | 3 | 16 (94%) | +0.4% (16) | -1.4% to +3.4% | -1.4% (16) | -3.3% to +1.7% | 3.47% (16) |
| Lucky_Picks | 4-8h | 14 | 3 | 13 (93%) | -0.4% (13) | -0.5% to +0.1% | -2.0% (13) | -2.1% to -1.8% | 3.40% (13) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By line side (the line the pick settles as)

| List | Line side | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | plus lines | 164 | 6 | 127 (77%) | -0.2% (127) | -0.6% to +0.1% | -1.9% (127) | -2.3% to -1.6% | 3.37% (127) |
| master | AH 0 | 77 | 6 | 53 (69%) | -0.4% (53) | -1.3% to +0.3% | -2.0% (53) | -2.9% to -1.3% | 3.27% (53) |
| master | minus lines | 91 | 6 | 66 (73%) | +0.0% (66) | -1.4% to +0.9% | -2.1% (66) | -3.5% to -1.2% | 3.57% (58) |
| master | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |
| cagey tier | plus lines | 328 | 7 | 209 (64%) | +0.1% (202) | -0.3% to +0.4% | -1.6% (209) | -2.1% to -1.2% | 3.39% (202) |
| cagey tier | AH 0 | 124 | 7 | 86 (69%) | +0.1% (86) | -0.9% to +0.9% | -1.7% (86) | -2.6% to -0.8% | 3.20% (86) |
| cagey tier | minus lines | 264 | 7 | 164 (62%) | -0.2% (164) | -1.1% to +1.0% | -2.3% (164) | -3.2% to -0.9% | 3.19% (149) |
| cagey tier | other markets | 56 | 1 | 11 (20%) | -0.2% (8) | — | -2.9% (11) | — | — |
| research list | plus lines | 462 | 7 | 269 (58%) | -0.1% (265) | -0.7% to +0.3% | -2.0% (269) | -2.6% to -1.5% | 3.28% (265) |
| research list | AH 0 | 48 | 6 | 43 (90%) | +0.7% (43) | +0.2% to +1.7% | -1.1% (43) | -1.7% to -0.1% | 2.98% (43) |
| research list | minus lines | 312 | 7 | 171 (55%) | +0.5% (171) | -0.2% to +1.7% | -1.6% (171) | -2.3% to -0.4% | 2.88% (152) |
| research list | other markets | 119 | 1 | 17 (14%) | -0.1% (13) | — | -2.8% (17) | — | — |
| Lucky_Picks | plus lines | 49 | 3 | 46 (94%) | +0.0% (46) | -0.5% to +0.2% | -1.6% (46) | -2.2% to -1.4% | 3.37% (46) |
| Lucky_Picks | AH 0 | 20 | 3 | 19 (95%) | +1.0% (19) | +0.2% to +4.3% | -0.7% (19) | -1.5% to +2.5% | 3.36% (19) |
| Lucky_Picks | minus lines | 15 | 2 | 15 (100%) | -0.2% (15) | — | -2.3% (15) | — | 3.56% (13) |
| Lucky_Picks | other markets | 0 | 0 | 0 (—) | — | — | — | — | — |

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
| master | Primeira Liga | 27 | 27 | 5 | 24 (89%) | closing collector 24 | -0.6% (24) | -1.7% to +0.5% | -2.3% (24) | -3.5% to -1.1% | 3.61% (24) | -0.39 (24) | -1.2 to +0.5 | 2 of 7 (29%; 0% to 33%) |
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
| cagey tier | Primeira Liga | 55 | 41 | 6 | 39 (71%) | closing collector 39 | -0.8% (39) | -1.9% to +0.4% | -2.7% (39) | -3.9% to -1.4% | 3.46% (39) | -0.47 (39) | -1.2 to +0.3 | 3 of 10 (30%; 0% to 40%) |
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
| research list | Primeira Liga | 62 | 41 | 6 | 38 (61%) | closing collector 38 | -0.2% (38) | -1.3% to +0.8% | -2.2% (38) | -3.2% to -1.3% | 3.39% (38) | -0.06 (38) | -0.8 to +0.6 | 3 of 10 (30%; 0% to 60%) |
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
| Lucky_Picks | Primeira Liga | 10 | 10 | 3 | 10 (100%) | closing collector 10 | -0.6% (10) | -1.5% to +0.5% | -2.4% (10) | -3.8% to -1.1% | 3.78% (10) | -0.34 (10) | -1.2 to +0.5 | 4 of 8 (50%; 33% to 100%) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 6 | 6 | 1 | 5 (83%) | closing collector 5 | -0.8% (5) | — | -2.4% (5) | — | 3.53% (5) | -0.63 (5) | — | 5 of 5 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 89, forward holdout 108, forward holdout 2 152; cagey tier: cagey refit forward holdout 168, forward holdout 353, forward holdout 2 300; research list: cagey refit forward holdout 175, forward holdout 466, forward holdout 2 311; Lucky_Picks: cagey refit forward holdout 57, forward holdout 2 57. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
