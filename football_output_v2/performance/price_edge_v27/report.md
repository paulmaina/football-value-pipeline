# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 433 | -1.7% | -2.1% to -1.4% | 29% | 868 | -1.3% | -5.9% to +3.2% |
| value shortlist | per fixture (a match's picks averaged) | 261 | -1.6% | -2.0% to -1.3% | 21% | 445 | -1.0% | -5.9% to +3.9% |
| cagey tier | per pick | 401 | -1.9% | -2.4% to -1.5% | 27% | 699 | -0.1% | -5.4% to +5.2% |
| cagey tier | per fixture (a match's picks averaged) | 258 | -1.9% | -2.3% to -1.5% | 25% | 405 | +0.6% | -4.5% to +5.7% |
| master (live) | per pick | 207 | -1.9% | -2.4% to -1.5% | 24% | 285 | +3.7% | -2.7% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 207 | -1.9% | -2.4% to -1.5% | 24% | 285 | +3.7% | -2.7% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 139 of 142 graded master and cagey picks kicking off in the 7 days to 2026-12-19 have a Pinnacle close (98%; floor 80%). master: 42 of 44. cagey tier: 97 of 98.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1090 of 1912 graded picks on the four lists have a real Pinnacle close (57%). 274 of 280 graded picks kicking off in the 7 days to 2026-12-19 have a real Pinnacle close (98%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.7% to +0.6%, 204 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.5%, 95% interval -3.6% to -0.5%; 30 and 72 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.6% to +0.7%, 390 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.9%, 95% interval -2.9% to +2.7%; 25 and 153 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.2% to +0.6%, 420 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.1%, 95% interval -1.5% to +2.2%; 31 and 167 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 58 picks in 2 kickoff week(s), fewer than 3 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.0% (25 and 16 picks), fewer than 3 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 285 | 285 | 5 | 204 (72%) | closing collector 196, closing collector, 1X2 (same settlement) 8 | -0.1% (204) | -0.7% to +0.6% | -1.9% (204) | -2.5% to -1.2% | 3.39% (196) | -0.18 (204) | -0.6 to +0.3 | 4 of 13 (31%; —) |
| cagey tier | 699 | 405 | 6 | 400 (57%) | closing collector 378, closing collector, 1X2 (same settlement) 22 | +0.0% (390) | -0.6% to +0.7% | -1.9% (400) | -2.5% to -1.2% | 3.26% (367) | -0.16 (389) | -0.5 to +0.2 | 4 of 15 (27%; —) |
| research list | 868 | 445 | 6 | 428 (49%) | closing collector 405, closing collector, 1X2 (same settlement) 23 | +0.2% (420) | -0.2% to +0.6% | -1.8% (428) | -2.2% to -1.4% | 3.08% (388) | +0.01 (411) | -0.3 to +0.3 | 4 of 17 (24%; —) |
| Lucky_Picks | 60 | 60 | 2 | 58 (97%) | closing collector 56, closing collector, 1X2 (same settlement) 2 | +0.2% (58) | — | -1.5% (58) | — | 3.41% (56) | +0.14 (58) | — | 7 of 18 (39%; —) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 91 | 5 | 72 (79%) | +0.3% (72) | -0.5% to +1.7% | -1.5% (72) | -2.3% to -0.1% | 3.41% (68) |
| master | 2-4h | 81 | 5 | 61 (75%) | -0.4% (61) | -1.3% to +0.4% | -2.2% (61) | -3.0% to -1.4% | 3.37% (59) |
| master | 4-8h | 55 | 5 | 41 (75%) | +0.3% (41) | -0.5% to +1.9% | -1.5% (41) | -2.3% to +0.1% | 3.42% (39) |
| master | 8h+ | 58 | 5 | 30 (52%) | -1.2% (30) | -2.0% to -0.4% | -2.9% (30) | -3.7% to -2.1% | 3.32% (30) |
| cagey tier | <2h | 213 | 6 | 156 (73%) | +0.5% (153) | -0.5% to +2.0% | -1.4% (156) | -2.4% to +0.1% | 3.27% (149) |
| cagey tier | 2-4h | 218 | 6 | 107 (49%) | -0.6% (106) | -1.0% to +0.8% | -2.5% (107) | -2.9% to -1.1% | 3.34% (101) |
| cagey tier | 4-8h | 173 | 5 | 109 (63%) | -0.1% (106) | -0.8% to +0.5% | -2.0% (109) | -2.8% to -1.4% | 3.23% (95) |
| cagey tier | 8h+ | 95 | 5 | 28 (29%) | -0.4% (25) | -1.0% to +2.4% | -2.2% (28) | -2.7% to +0.4% | 3.04% (22) |
| research list | <2h | 259 | 6 | 169 (65%) | +0.4% (167) | +0.0% to +0.8% | -1.6% (169) | -1.9% to -1.3% | 3.04% (159) |
| research list | 2-4h | 256 | 6 | 120 (47%) | -0.3% (119) | -0.8% to +0.2% | -2.3% (120) | -2.8% to -1.9% | 3.22% (111) |
| research list | 4-8h | 226 | 6 | 105 (46%) | +0.4% (103) | -0.6% to +1.0% | -1.6% (105) | -2.6% to -1.0% | 3.03% (89) |
| research list | 8h+ | 127 | 6 | 34 (27%) | +0.4% (31) | -1.0% to +2.5% | -1.9% (34) | -3.1% to +0.2% | 2.88% (29) |
| Lucky_Picks | <2h | 17 | 2 | 16 (94%) | +0.5% (16) | — | -1.2% (16) | — | 3.39% (15) |
| Lucky_Picks | 2-4h | 14 | 2 | 13 (93%) | -0.1% (13) | — | -2.0% (13) | — | 3.62% (13) |
| Lucky_Picks | 4-8h | 4 | 2 | 4 (100%) | -1.1% (4) | — | -2.7% (4) | — | 3.17% (4) |
| Lucky_Picks | 8h+ | 25 | 1 | 25 (100%) | +0.4% (25) | — | -1.2% (25) | — | 3.34% (24) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 39 | 39 | 5 | 21 (54%) | closing collector 21 | +0.0% (21) | -1.1% to +1.6% | -1.7% (21) | -2.7% to -0.0% | 3.08% (21) | -0.02 (21) | -0.8 to +1.2 | — |
| master | La Liga | 36 | 36 | 5 | 25 (69%) | closing collector 24, closing collector, 1X2 (same settlement) 1 | -0.2% (25) | -1.3% to +1.0% | -1.8% (25) | -3.0% to -0.6% | 3.11% (24) | -0.22 (25) | -0.9 to +0.5 | 0 of 2 (0%; —) |
| master | Bundesliga | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +1.0% (15) | -0.7% to +5.1% | -0.8% (15) | -2.3% to +3.2% | 3.20% (14) | +0.56 (15) | -0.7 to +3.4 | 1 of 2 (50%; —) |
| master | Serie A | 31 | 31 | 5 | 24 (77%) | closing collector 23, closing collector, 1X2 (same settlement) 1 | +0.0% (24) | -1.3% to +1.2% | -1.7% (24) | -3.0% to -0.6% | 3.07% (23) | -0.07 (24) | -1.1 to +0.8 | 1 of 3 (33%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 20 | 20 | 5 | 12 (60%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | +0.6% (12) | -1.9% to +3.5% | -1.4% (12) | -3.9% to +1.4% | 3.67% (11) | +0.27 (12) | -1.4 to +2.1 | 1 of 1 (100%; —) |
| master | Primeira Liga | 21 | 21 | 4 | 18 (86%) | closing collector 18 | -0.6% (18) | -2.5% to +0.8% | -2.2% (18) | -4.2% to -0.8% | 3.50% (18) | -0.35 (18) | -1.8 to +0.7 | 0 of 1 (0%; —) |
| master | Super Lig | 27 | 27 | 5 | 14 (52%) | closing collector 14 | -0.5% (14) | -2.0% to +0.4% | -2.4% (14) | -4.0% to -1.5% | 3.45% (14) | -0.29 (14) | -1.6 to +0.3 | 0 of 2 (0%; —) |
| master | Championship | 1 | 1 | 1 | 1 (100%) | closing collector 1 | -0.5% (1) | — | -2.3% (1) | — | 3.63% (1) | -0.41 (1) | — | 1 of 1 (100%; —) |
| cagey tier | Premier League | 106 | 57 | 6 | 50 (47%) | closing collector 46, closing collector, 1X2 (same settlement) 4 | +0.8% (46) | +0.1% to +1.4% | -1.0% (50) | -1.6% to -0.4% | 2.94% (46) | +0.31 (50) | -0.2 to +0.7 | — |
| cagey tier | La Liga | 86 | 47 | 6 | 49 (57%) | closing collector 49 | -0.2% (49) | -0.9% to +1.1% | -2.0% (49) | -2.7% to -0.7% | 3.05% (48) | -0.52 (48) | -0.7 to -0.1 | 2 of 3 (67%; —) |
| cagey tier | Bundesliga | 64 | 36 | 6 | 29 (45%) | closing collector 27, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | -2.6% to +2.1% | -2.1% (29) | -4.4% to +0.2% | 3.10% (26) | -0.22 (28) | -1.9 to +1.6 | 0 of 2 (0%; —) |
| cagey tier | Serie A | 84 | 46 | 6 | 47 (56%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.5% (47) | -0.2% to +1.1% | -1.2% (47) | -2.0% to -0.7% | 2.93% (41) | +0.36 (45) | -0.2 to +0.8 | 0 of 3 (0%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 64 | 35 | 5 | 34 (53%) | closing collector 28, closing collector, 1X2 (same settlement) 6 | +0.9% (30) | -0.9% to +2.8% | -1.1% (34) | -2.6% to +0.1% | 3.54% (25) | +0.77 (31) | -0.5 to +2.3 | 1 of 1 (100%; —) |
| cagey tier | Primeira Liga | 46 | 32 | 5 | 30 (65%) | closing collector 30 | -0.9% (30) | -2.5% to +0.8% | -2.8% (30) | -4.5% to -1.0% | 3.37% (30) | -0.53 (30) | -1.5 to +0.6 | 0 of 1 (0%; —) |
| cagey tier | Super Lig | 77 | 40 | 6 | 29 (38%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (28) | -1.1% to +1.6% | -1.9% (29) | -3.1% to -0.8% | 3.34% (26) | -0.46 (27) | -1.7 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | Championship | 1 | 1 | 1 | 1 (100%) | closing collector 1 | -0.5% (1) | — | -2.3% (1) | — | 3.63% (1) | -0.41 (1) | — | 1 of 1 (100%; —) |
| research list | Premier League | 120 | 59 | 6 | 56 (47%) | closing collector 53, closing collector, 1X2 (same settlement) 3 | +0.6% (53) | +0.2% to +0.9% | -1.3% (56) | -1.7% to -0.9% | 2.79% (51) | +0.20 (54) | -0.0 to +0.4 | 1 of 1 (100%; —) |
| research list | La Liga | 104 | 52 | 6 | 55 (53%) | closing collector 54, closing collector, 1X2 (same settlement) 1 | +0.1% (55) | -0.5% to +0.8% | -1.8% (55) | -2.4% to -1.0% | 2.87% (51) | -0.10 (52) | -0.6 to +0.4 | 1 of 3 (33%; —) |
| research list | Bundesliga | 86 | 46 | 6 | 40 (47%) | closing collector 37, closing collector, 1X2 (same settlement) 3 | +0.6% (39) | -0.1% to +1.9% | -1.5% (40) | -2.2% to -0.3% | 2.80% (36) | +0.31 (39) | -0.2 to +1.3 | 0 of 2 (0%; —) |
| research list | Serie A | 101 | 51 | 6 | 53 (52%) | closing collector 50, closing collector, 1X2 (same settlement) 3 | +0.2% (53) | -0.6% to +0.9% | -1.7% (53) | -2.5% to -0.9% | 2.89% (48) | +0.07 (51) | -0.5 to +0.7 | 0 of 3 (0%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 82 | 44 | 6 | 40 (49%) | closing collector 36, closing collector, 1X2 (same settlement) 4 | +0.5% (38) | -0.6% to +2.2% | -1.8% (40) | -2.9% to -0.3% | 3.34% (33) | +0.21 (37) | -0.6 to +1.1 | 2 of 2 (100%; —) |
| research list | Primeira Liga | 53 | 32 | 5 | 29 (55%) | closing collector 29 | -0.3% (29) | -1.8% to +1.1% | -2.3% (29) | -3.8% to -1.1% | 3.30% (29) | -0.13 (29) | -1.2 to +0.7 | 0 of 1 (0%; —) |
| research list | Super Lig | 88 | 43 | 6 | 37 (42%) | closing collector 36, closing collector, 1X2 (same settlement) 1 | -0.7% (35) | -2.0% to +0.3% | -2.9% (37) | -4.3% to -1.8% | 3.32% (32) | -0.59 (33) | -1.5 to +0.0 | 0 of 2 (0%; —) |
| research list | Championship | 1 | 1 | 1 | 1 (100%) | closing collector 1 | +2.7% (1) | — | +0.6% (1) | — | 3.25% (1) | +1.67 (1) | — | 0 of 1 (0%; —) |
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
| Lucky_Picks | Championship | 1 | 1 | 1 | 1 (100%) | closing collector 1 | -0.5% (1) | — | -2.3% (1) | — | 3.63% (1) | -0.41 (1) | — | 1 of 1 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 50, forward holdout 108, forward holdout 2 113; cagey tier: cagey refit forward holdout 106, forward holdout 353, forward holdout 2 238; research list: cagey refit forward holdout 113, forward holdout 466, forward holdout 2 249; Lucky_Picks: cagey refit forward holdout 38, forward holdout 2 38. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2932 captured recommendations; 2701 graded; 487 distinct fixtures.
cagey: 2395 captured recommendations; 2165 graded; 447 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 431 graded picks with mean CLV -1.81% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-19T10:58:14.363021+00:00. Frozen v27 picks: 912.

**Mean CLV vs Pinnacle close:** -1.81% ± 0.35% (n=431). **Flat-stake profit per bet:** -1.32% ± 4.65% (n=868).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.89% ± 0.35% (n=405) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.52% ± 1.23% (n=65) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.52% ± 0.35% (n=314) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.80% ± 0.39% (n=381) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.51% ± 0.48% (n=248) |
| underdog | -2.15% ± 0.56% (n=166) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.71% ± 0.41% (n=331) |
| yes | -2.14% ± 0.65% (n=100) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.79% ± 0.36% (n=413) |
| yes | -2.22% ± 1.97% (n=18) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.72% ± 0.39% (n=357) |
| yes | -2.22% ± 0.83% (n=74) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.79% ± 0.37% (n=403) |
| yes | -2.10% ± 1.16% (n=28) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.18% ± 0.61% (n=126) |
| no tag | -1.65% ± 0.43% (n=305) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.29% ± 0.87% (n=69) |
| Q2 | -1.77% ± 0.70% (n=62) |
| Q3 | -2.01% ± 0.68% (n=83) |
| Q4 | -1.51% ± 0.83% (n=79) |
| Q5 most open | -1.31% ± 0.96% (n=76) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.86% ± 0.44% (n=251) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 307; CLV -1.96% ± 0.47% (n=207); realised profit per bet +3.70% ± 6.39% (n=285). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.97% (n=59) | +6.76% ± 15.26% (n=79) |
| safe | -2.16% ± 0.54% (n=148) | +2.53% ± 6.64% (n=206) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.06% ± 0.65% (n=80) | +0.24% ± 9.41% (n=123) |
| both agree | -1.57% ± 1.41% (n=21) | +22.15% ± 13.34% (n=29) |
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
| Lucky_Picks | 60 | 78.3% | 68.3% | -0.05% ± 13.81% (n=60) | -1.49% ± 0.72% (n=58) |
| master, same runs | 75 | 80.0% | 73.3% | +4.47% ± 12.40% (n=75) | -1.34% ± 0.66% (n=76) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: no set settled yet (3 waiting).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-19 10:56 | 6 | waiting for results (0 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-19 09:25 | 6 | a pick was archived too late to count (0 graded) | — | — | — | +0.00 | +0.00 |
| 2026-12-18 07:06 | 6 | a pick was archived too late to count (1 graded) | — | — | — | +0.00 | +0.00 |

### Lucky_Picks by tier (lucky-picks-v4, lucky-picks-v5, lucky-picks-v6, lucky-picks-v7, lucky-picks-v8, since 15 Dec 2026; report only)

A test of whether picks both views back do better. "both agree": from the cagey tier, with the research model close to it on the same line and the research list not on the other team; "cagey-backed": the other cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard's (raw: against the raw Pinnacle close; margin-free: against the close with its margin removed). 0 graded "both agree" and 1 graded "cagey-backed" picks (review at 150 each).

| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| both agree | 8 | 0 | — | — | — | — | — |
| cagey-backed | 4 | 1 | 0.0% | 79.5% (-79.5) | -100.0% | -0.5%, n=1 | -2.3%, n=1 |
| research fill | 0 | 0 | — | — | — | — | — |
| master's other picks | 8 | 1 | 100.0% | 81.3% (+18.7) | +29.4% | -3.3%, n=1 | -5.0%, n=1 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change decide when the review is due; the second master table includes the picks the rule was chosen on and never triggers it (intervals: whole kickoff weeks resampled). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill". The master has 2 graded plus-line and 3 graded other-line picks from runs since 16 Dec 2026 (review at 150 in each group).

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 12 | 1 | 0.0% | 79.5% (-79.5) | -100.0% | -0.5%, n=1 | -2.3%, n=1 |
| other | 0 | 0 | — | — | — | — | — |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 16 | 2 | 0.0% | 76.0% (-76.0) | -100.0% | +1.5%, n=2 |
| other | 10 | 3 | 100.0% | 76.8% (+23.2) | +39.9% | +2.3%, n=3 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 151 | 136 | 85.3% (76.2 to 91.3) | 78.5% (+6.8) | +8.9% (-2.1 to +19.3) | -0.1% (-0.6 to +0.3), n=101 |
| other | 97 | 90 | 77.8% (65.6 to 82.3) | 78.5% (-0.7) | -2.6% (-11.6 to +3.3) | -0.5% (-2.0 to +1.2), n=62 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Tier 1 plus | 8 | 0 | — | — | — | — | — |
| Tier 2 plus | 4 | 1 | 0.0% | 79.5% (-79.5) | -100.0% | -0.5%, n=1 | -2.3%, n=1 |
| Tier 1 other | 0 | 0 | — | — | — | — | — |
| Tier 2 other | 0 | 0 | — | — | — | — | — |
| Tier 3 plus | 0 | 0 | — | — | — | — | — |
| Tier 3 other | 0 | 0 | — | — | — | — | — |

### Home against away picks (since 19 Dec 2026; report only)

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 10 | 0 | — | — | — |
| away | 5 | 0 | — | — | — |
| home plus lines | 4 | 0 | — | — | — |
| away plus lines | 5 | 0 | — | — | — |

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 133 | 121 | 79.3% (67.8 to 88.0) | 77.8% (+1.5) | +0.7% (-11.5 to +12.0) |
| away | 115 | 105 | 85.7% (78.3 to 88.5) | 79.2% (+6.5) | +8.6% (+1.2 to +10.9) |
| home plus lines | 66 | 61 | 82.0% (70.0 to 92.6) | 77.8% (+4.2) | +3.4% (-14.0 to +21.1) |
| away plus lines | 85 | 75 | 88.0% (77.3 to 91.9) | 79.0% (+9.0) | +13.4% (+2.5 to +18.5) |

Home minus away: no-loss rate -6.4 points (95% interval -14.9 to +3.1), return per bet -7.9% of stake (95% interval -20.0 to +4.4).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 30 | 27 | 81.5% | 81.0% (+0.4) | +2.4% |
| away | 28 | 20 | 85.0% | 80.4% (+4.6) | +3.5% |
| home plus lines | 19 | 16 | 81.2% | 81.0% (+0.2) | -0.5% |
| away plus lines | 21 | 13 | 92.3% | 80.7% (+11.6) | +17.0% |

Home minus away: no-loss rate -3.5 points (no interval under three kickoff weeks), return per bet -1.2% of stake (no interval under three kickoff weeks).

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. 1 graded Championship master picks (review at 50): whether the league stays in the lists is Paul's decision; nothing switches automatically.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 1 | 0.0% | 79.5% | -79.5 | -1.000 |
| cagey tier | other leagues | 698 | 74.2% | 71.9% | +2.3 | +0.000 |
| research list | Championship | 1 | 100.0% | 75.5% | +24.5 | +0.521 |
| research list | other leagues | 867 | 68.9% | 70.0% | -1.1 | -0.014 |
| master | Championship | 1 | 0.0% | 79.5% | -79.5 | -1.000 |
| master | other leagues | 284 | 79.9% | 76.2% | +3.8 | +0.041 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 1 | 0 | — | — (—) | — (—) | — |
| cagey picks | 25 | 5 | 60.0% | 76.5% (-16.5) | — | -0.161 |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (104 of 150 graded fixtures, 2 of 3 weeks)**. Runs: {'runs': 32}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 152 | 104 | 2 | 68.4% | 57.9% | -5.8% | 1.488 |
| v3 (replayed) | 152 | 104 | 2 | 63.2% | 63.2% | -9.7% | 1.512 |

Live minus v3, points (week-resampled 95%): no-loss rate +5.3 (+5.1 to +6.2); strict win rate -5.3 (-5.9 to +0.0); return per bet +3.9 (+3.5 to +7.5).

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 13}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 5 | 1 | 77.6% | 60.0% | -17.6 | +2.31%, n=5 | +0.49%, n=5 | -17.0% |
| C6S2 (replayed) | 5 | 1 | 79.4% | 60.0% | -19.4 | +3.97%, n=5 | +1.93%, n=5 | -14.2% |

Graded picks on both lists: 3; only A2's: 2; only C6S2's: 2.
C6S2's no-loss on the A2 list's picks: 79.4% predicted, gap -19.4 points.
A2 minus C6S2, points: no-loss rate +0.0; return per bet -2.8.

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

Graded master picks with a heads-up: 151 (closes known for 110). Status: **collecting** (130 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 130 / 685 | 130 | 25 / 24 | -3.6 | -20.8 to +7.9 | 685 |
| Price movement | 130 / 685 | 104 | 15 / 15 | +9.8 | -4.4 to +16.6 | 1090 |
| Rest / congestion | 130 / 685 | 99 | 15 / 8 | +0.4 | -25.1 to +13.3 | 1423 |
| Table stakes | 130 / 685 | 130 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 69 / 685 | 66 | 19 / 14 | -2.5 | -22.6 to +9.9 | 528 |
| Research gap (since 15 Dec 2026, A2) | 5 / 685 | 5 | 0 / 0 | too few flags | n/a | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only).
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 31 | 5 | 6.6 | -1.6 | -7.6 to +2.4 | -2.7 / +1.1 | collecting |
| GREEN | 27 | 5 | 6.2 | -1.2 | -1.3 to -1.1 | -0.7 / -0.5 | collecting |
| MIXED | 59 | 9 | 13.9 | -4.9 | -12.1 to +0.6 | -2.3 / -2.6 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -1.9 / -0.3 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 18 | 3 | 4.2 | -1.2 | -1.3 to -1.0 | -0.7 / -0.5 | collecting |
| the rest | 133 | 21 | 29.7 | -8.7 | -17.5 to +1.7 | -7.0 / -1.7 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 6 | 1 | 1.3 | -0.3 | -0.3 to -0.2 | -0.1 / -0.2 | collecting |
| the rest | 145 | 23 | 32.6 | -9.6 | -19.1 to +1.7 | -7.5 / -2.1 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 14 | 2 | 3.7 | -1.7 | -2.5 to -0.9 | -1.1 / -0.6 | collecting |
| the rest | 137 | 22 | 30.2 | -8.2 | -18.2 to +1.7 | -6.5 / -1.7 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 6 | 1 | 1.2 | -0.2 | -0.7 to +0.4 | +0.2 / -0.3 | collecting |
| the rest | 145 | 23 | 32.7 | -9.7 | -20.0 to +1.7 | -7.8 / -1.9 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 21 | 8 | 5.7 | +2.3 | -1.8 to +9.0 | -0.7 / +3.0 | collecting |
| the rest | 130 | 16 | 28.2 | -12.2 | -20.9 to +1.9 | -7.0 / -5.3 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 20 | 1 | 4.7 | -3.7 | -5.6 to -1.8 | -1.6 / -2.1 | collecting |
| the rest | 131 | 23 | 29.2 | -6.2 | -16.7 to +1.7 | -6.0 / -0.1 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 151 | 24 | 33.9 | -9.9 | -19.4 to +1.7 | -7.7 / -2.2 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 151 | 24 | 33.9 | -9.9 | -19.4 to +1.7 | -7.7 / -2.2 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 5 | 2 | 1.2 | +0.8 | +0.8 to +0.8 | +0.0 / +0.8 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 5 | 2 | 1.2 | +0.8 | +0.8 to +0.8 | +0.0 / +0.8 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 25 | 4 | 5.6 | -1.6 | -2.4 to -0.8 | -0.3 / -1.3 | collecting |
| the rest | 126 | 20 | 28.3 | -8.3 | -19.4 to +2.9 | -7.4 / -0.9 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 18 | 2 | 4.6 | -2.6 | -3.3 to -1.9 | -0.3 / -2.3 | collecting |
| the rest | 133 | 22 | 29.3 | -7.3 | -19.4 to +4.5 | -7.4 / +0.1 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 2 | 0 | 0.4 | -0.4 | -0.5 to -0.3 | +0.0 / -0.4 | collecting |
| the rest | 149 | 24 | 33.5 | -9.5 | -19.4 to +2.5 | -7.7 / -1.8 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 11 | 1 | 2.5 | -1.5 | -2.4 to -0.6 | -0.5 / -1.1 | collecting |
| the rest | 140 | 23 | 31.4 | -8.4 | -19.4 to +2.7 | -7.2 / -1.2 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 150 | 24 | 33.7 | -9.7 | -19.4 to +1.7 | -7.7 / -2.0 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 6 | 3 | 1.6 | +1.4 | -0.3 to +3.0 | +0.5 / +0.9 | collecting |
| the rest | 145 | 21 | 32.2 | -11.2 | -19.4 to +2.2 | -8.1 / -3.1 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 20 | 3 | 4.5 | -1.5 | -1.9 to -1.1 | -0.7 / -0.8 | collecting |
| the rest | 131 | 21 | 29.4 | -8.4 | -19.4 to +3.4 | -7.0 / -1.4 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 16 | 4 | 3.9 | +0.1 | -0.5 to +0.7 | -1.3 / +1.4 | collecting |
| the rest | 135 | 20 | 30.0 | -10.0 | -19.4 to +2.4 | -6.4 / -3.6 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 13 | 2 | 3.4 | -1.4 | -2.5 to -0.3 | +0.6 / -2.1 | collecting |
| the rest | 138 | 22 | 30.5 | -8.5 | -19.4 to +2.2 | -8.3 / -0.2 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 14 | 3 | 3.1 | -0.1 | -0.6 to +0.5 | -0.5 / +0.4 | collecting |
| the rest | 137 | 21 | 30.8 | -9.8 | -19.4 to +1.0 | -7.2 / -2.6 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 17 | 4 | 4.3 | -0.3 | -0.7 to +0.0 | -1.0 / +0.7 | collecting |
| the rest | 134 | 20 | 29.5 | -9.5 | -19.4 to +1.7 | -6.6 / -2.9 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 24 | 8 | 6.3 | +1.7 | -0.8 to +4.2 | +0.1 / +1.6 | collecting |
| the rest | 127 | 16 | 27.6 | -11.6 | -19.4 to +3.0 | -7.8 / -3.8 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 6 | 2 | 1.7 | +0.3 | -0.3 to +1.0 | +0.4 / -0.0 | collecting |
| the rest | 145 | 22 | 32.2 | -10.2 | -19.4 to +2.2 | -8.0 / -2.2 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 10 | 2 | 2.0 | +0.0 | +0.0 to +0.0 | -0.5 / +0.6 | collecting |
| the rest | 141 | 22 | 31.9 | -9.9 | -19.4 to +1.7 | -7.1 / -2.8 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 16 | 2 | 3.7 | -1.7 | -2.6 to -0.8 | +0.6 / -2.4 | collecting |
| the rest | 135 | 22 | 30.2 | -8.2 | -19.4 to +2.9 | -8.3 / +0.1 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 16 | 3 | 3.5 | -0.5 | -4.1 to +3.0 | -0.6 / +0.0 | collecting |
| the rest | 135 | 21 | 30.4 | -9.4 | -19.4 to -2.8 | -7.1 / -2.3 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 31 | 5 | 6.6 | -1.6 | -7.6 to +2.4 | -2.7 / +1.1 | collecting |
| the rest | 120 | 19 | 27.2 | -8.2 | -12.3 to -0.6 | -4.9 / -3.3 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | +0.0 / -0.1 | collecting |
| absences against the pick, MIXED (amber) | 20 | 3 | 4.5 | -1.5 | -2.2 to -0.8 | -0.3 / -1.2 | collecting |
| absences for the pick, GREEN | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 15 | 1 | 3.8 | -2.8 | -3.7 to -1.9 | -0.3 / -2.5 | collecting |
| absences captured, neither way | 41 | 10 | 9.6 | +0.4 | -3.1 to +3.8 | -1.0 / +1.4 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 12 | 2 | 2.7 | -0.7 | -1.1 to -0.3 | -0.6 / -0.1 | collecting |
| the rest (or no close) | 139 | 22 | 31.2 | -9.2 | -19.1 to +2.3 | -7.1 / -2.1 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 742; CLV -1.95% ± 0.38% (n=403); realised profit per bet -0.12% ± 4.63% (n=699). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -1.84% ± 5.93% (n=443) | +18.91% ± 33.52% (n=8) | -2.22% ± 6.00% (n=435) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.95% ± 0.38% (n=403) | -0.12% ± 4.63% (n=699) |
| value | -1.81% ± 0.35% (n=431) | -1.32% ± 4.65% (n=868) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.87% ± 0.26% (n=834) | -0.78% ± 3.30% (n=1567) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.97% ± 0.26% (n=782) | -2.36% ± 3.61% (n=1325) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.85% ± 0.28% (n=753) | -0.98% ± 3.75% (n=1306) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.36% ± 0.58% (n=139) | +4.14% ± 8.01% (n=272) |
| Q2 | -1.98% ± 0.48% (n=151) | +0.32% ± 7.65% (n=290) |
| Q3 | -1.69% ± 0.51% (n=128) | +3.02% ± 7.47% (n=294) |
| Q4 | -1.35% ± 0.50% (n=193) | -5.24% ± 7.82% (n=294) |
| Q5 most open | -2.07% ± 0.80% (n=161) | -5.63% ± 7.07% (n=285) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.86% ± 0.31% (n=634) | -2.34% ± 3.91% (n=1179) |
| yes | -1.92% ± 0.43% (n=200) | +3.93% ± 6.05% (n=388) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.81% ± 0.26% (n=799) | -1.14% ± 3.40% (n=1483) |
| yes | -3.25% ± 1.39% (n=35) | +5.54% ± 13.61% (n=84) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.80% ± 0.29% (n=690) | -2.41% ± 3.66% (n=1287) |
| yes | -2.22% ± 0.55% (n=144) | +6.67% ± 7.56% (n=280) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.89% ± 0.27% (n=780) | -1.22% ± 3.43% (n=1457) |
| yes | -1.60% ± 0.71% (n=54) | +5.04% ± 11.95% (n=110) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.87% ± 0.26% (n=834) | -0.78% ± 3.30% (n=1567) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.81% ± 0.35% (n=431) | -1.32% ± 4.65% (n=868) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.07% ± 0.43% (n=326) | -1.84% ± 5.93% (n=443) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.01% ± 0.38% (n=390) | -0.79% ± 4.72% (n=676) |
| n/a | -1.81% ± 0.35% (n=431) | -1.32% ± 4.65% (n=868) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (24 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 24 | 3 | 75.0% | 69.5% | +5.5 pts (-7.0 to +26.6) | +5.9% (-11.7 to +47.4) | -0.0% (-0.7 to +8.8) |
| pooled: rest | 733 | 6 | 74.1% | 72.9% | +1.3 pts (-2.7 to +4.5) | +0.0% (-4.5 to +4.0) | -2.0% (-2.4 to -1.4) |
| cagey tier: main line (fallback) | 22 | 3 | 77.3% | 69.6% | +7.6 pts (-2.1 to +26.6) | +9.1% (-4.4 to +47.4) | -0.4% (-1.1 to +8.8) |
| cagey tier: rest | 677 | 6 | 74.0% | 72.8% | +1.2 pts (-2.7 to +4.4) | -0.4% (-5.9 to +4.0) | -2.0% (-2.5 to -1.3) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 275 | 5 | 79.6% | 77.8% | +3.0 pts (-4.8 to +7.0) | +3.3% (-3.2 to +9.1) | -2.1% (-2.5 to -1.7) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 7247 (7247 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.56% ± 2.26% (n=5880); plus lines only: +1.46% ± 1.74% (n=3581).

- balanced: +0.88% ± 2.49% (n=4796)
- low_total: +0.56% ± 6.46% (n=777)
- high_draw: +0.50% ± 3.22% (n=2985)
- even_odds: +0.53% ± 5.26% (n=1191)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 510, pending 74, graded 436, excluded 88.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 39 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 18 | 33.3% [23.5%, 46.7%] | 27.3% | 30.8% | 5.6% [0.0%, 14.3%] | 8.9% | 10.3% |
| Q2 | 53 | 26.4% [23.4%, 33.3%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 94 | 28.7% [20.2%, 38.3%] | 34.9% | 36.8% | 10.6% [4.5%, 17.7%] | 13.7% | 14.5% |
| Q4 | 150 | 38.7% [30.7%, 45.8%] | 40.4% | 41.3% | 16.7% [10.2%, 24.4%] | 18.3% | 18.3% |
| Q5 most open | 121 | 44.6% [42.4%, 48.4%] | 54.3% | 55.2% | 27.3% [25.9%, 28.8%] | 31.6% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6484 | 0.6512 | +2.870 [-0.963, +6.680] (n=436) |
| 3+ margin | 0.4116 | 0.4135 | +1.915 [-0.914, +5.831] (n=436) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.594% [+0.420, +5.935] (n=4360)
- at the uncorrected fair price: +4.417% [+1.162, +6.950] (n=4360)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
