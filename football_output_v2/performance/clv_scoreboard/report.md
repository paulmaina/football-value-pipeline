# Closing-line value scoreboard

Reviewed 2026-12-15T00:13:47.459061+00:00 (clv-scoreboard-v1).

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. CLV = price taken x Pinnacle margin-free close probability - 1 (power method). Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1074 of 1896 graded picks on the four lists have a real Pinnacle close (57%). 435 of 443 graded picks kicking off in the 7 days to 2026-12-15 have a real Pinnacle close (98%).

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Mean CLV | 95% interval | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 280 | 280 | 5 | 199 (71%) | closing collector 191, closing collector, 1X2 (same settlement) 8 | -2.0% | -2.5% to -1.4% | -0.21 (199) | -0.6 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | 694 | 400 | 6 | 395 (57%) | closing collector 373, closing collector, 1X2 (same settlement) 22 | -1.9% | -2.5% to -1.2% | -0.17 (384) | -0.5 to +0.1 | 2 of 10 (20%; —) |
| research list | 863 | 440 | 6 | 423 (49%) | closing collector 401, closing collector, 1X2 (same settlement) 22 | -1.8% | -2.2% to -1.5% | -0.01 (406) | -0.3 to +0.2 | 3 of 12 (25%; —) |
| Lucky_Picks | 59 | 59 | 2 | 57 (97%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -1.5% | — | +0.15 (57) | — | 6 of 17 (35%; —) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Mean CLV | 95% interval | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 39 | 39 | 5 | 21 (54%) | closing collector 21 | -1.7% | -2.7% to -0.0% | -0.02 (21) | -0.8 to +1.2 | — |
| master | La Liga | 36 | 36 | 5 | 25 (69%) | closing collector 24, closing collector, 1X2 (same settlement) 1 | -1.8% | -3.0% to -0.6% | -0.22 (25) | -0.9 to +0.5 | 0 of 2 (0%; —) |
| master | Bundesliga | 23 | 23 | 4 | 14 (61%) | closing collector 13, closing collector, 1X2 (same settlement) 1 | -1.5% | -2.6% to +0.3% | +0.04 (14) | -0.9 to +1.8 | 1 of 1 (100%; —) |
| master | Serie A | 29 | 29 | 5 | 22 (76%) | closing collector 21, closing collector, 1X2 (same settlement) 1 | -1.7% | -3.0% to -0.3% | -0.09 (22) | -1.1 to +0.9 | 1 of 1 (100%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -3.0% | -4.2% to -2.3% | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | -1.8% | — | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -2.1% | — | -0.28 (28) | — | — |
| master | Eredivisie | 19 | 19 | 4 | 11 (58%) | closing collector 10, closing collector, 1X2 (same settlement) 1 | -1.1% | -3.6% to +3.5% | +0.53 (11) | -1.2 to +3.3 | — |
| master | Primeira Liga | 21 | 21 | 4 | 18 (86%) | closing collector 18 | -2.2% | -4.2% to -0.8% | -0.35 (18) | -1.8 to +0.7 | 0 of 1 (0%; —) |
| master | Super Lig | 27 | 27 | 5 | 14 (52%) | closing collector 14 | -2.4% | -4.0% to -1.5% | -0.29 (14) | -1.6 to +0.3 | 0 of 2 (0%; —) |
| master | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — (0) | — | — |
| cagey tier | Premier League | 106 | 57 | 6 | 50 (47%) | closing collector 46, closing collector, 1X2 (same settlement) 4 | -1.0% | -1.6% to -0.4% | +0.31 (50) | -0.2 to +0.7 | — |
| cagey tier | La Liga | 86 | 47 | 6 | 49 (57%) | closing collector 49 | -2.0% | -2.7% to -0.7% | -0.52 (48) | -0.7 to -0.1 | 2 of 3 (67%; —) |
| cagey tier | Bundesliga | 63 | 35 | 5 | 28 (44%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -2.5% | -4.9% to -1.2% | -0.49 (27) | -2.2 to +0.4 | 0 of 1 (0%; —) |
| cagey tier | Serie A | 82 | 44 | 6 | 45 (55%) | closing collector 41, closing collector, 1X2 (same settlement) 4 | -1.2% | -2.0% to -0.5% | +0.40 (43) | -0.2 to +1.1 | 0 of 1 (0%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -2.1% | -3.2% to -1.4% | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | -1.9% | — | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -3.1% | -6.4% to -3.1% | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 63 | 34 | 4 | 33 (52%) | closing collector 27, closing collector, 1X2 (same settlement) 6 | -1.0% | -2.2% to +0.4% | +0.88 (30) | -0.2 to +2.7 | — |
| cagey tier | Primeira Liga | 46 | 32 | 5 | 30 (65%) | closing collector 30 | -2.8% | -4.5% to -1.0% | -0.53 (30) | -1.5 to +0.6 | 0 of 1 (0%; —) |
| cagey tier | Super Lig | 77 | 40 | 6 | 29 (38%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | -1.9% | -3.1% to -0.8% | -0.46 (27) | -1.7 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — (0) | — | — |
| research list | Premier League | 120 | 59 | 6 | 56 (47%) | closing collector 53, closing collector, 1X2 (same settlement) 3 | -1.3% | -1.7% to -0.9% | +0.20 (54) | -0.0 to +0.4 | 1 of 1 (100%; —) |
| research list | La Liga | 104 | 52 | 6 | 55 (53%) | closing collector 54, closing collector, 1X2 (same settlement) 1 | -1.8% | -2.4% to -1.0% | -0.10 (52) | -0.6 to +0.4 | 1 of 3 (33%; —) |
| research list | Bundesliga | 85 | 45 | 5 | 39 (46%) | closing collector 37, closing collector, 1X2 (same settlement) 2 | -1.6% | -2.3% to -0.7% | +0.21 (38) | -0.3 to +1.0 | 0 of 1 (0%; —) |
| research list | Serie A | 99 | 49 | 6 | 51 (52%) | closing collector 48, closing collector, 1X2 (same settlement) 3 | -1.8% | -2.6% to -1.1% | -0.03 (49) | -0.5 to +0.5 | 0 of 1 (0%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | -1.9% | -3.7% to -0.7% | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | -1.6% | -3.3% to +5.5% | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | -2.2% | — | -0.10 (19) | — | — |
| research list | Eredivisie | 81 | 43 | 5 | 39 (48%) | closing collector 35, closing collector, 1X2 (same settlement) 4 | -1.8% | -2.8% to -0.2% | +0.29 (36) | -0.5 to +1.2 | 1 of 1 (100%; —) |
| research list | Primeira Liga | 53 | 32 | 5 | 29 (55%) | closing collector 29 | -2.3% | -3.8% to -1.1% | -0.13 (29) | -1.2 to +0.7 | 0 of 1 (0%; —) |
| research list | Super Lig | 88 | 43 | 6 | 37 (42%) | closing collector 36, closing collector, 1X2 (same settlement) 1 | -2.9% | -4.3% to -1.8% | -0.59 (33) | -1.5 to +0.0 | 0 of 2 (0%; —) |
| research list | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — (0) | — | — |
| Lucky_Picks | Premier League | 4 | 4 | 2 | 4 (100%) | closing collector 4 | -0.3% | — | +1.09 (4) | — | 0 of 1 (0%; —) |
| Lucky_Picks | La Liga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | -0.4% | — | +0.66 (6) | — | 0 of 3 (0%; —) |
| Lucky_Picks | Bundesliga | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -1.8% | — | -0.15 (4) | — | 1 of 1 (100%; —) |
| Lucky_Picks | Serie A | 8 | 8 | 2 | 8 (100%) | closing collector 8 | -0.2% | — | +1.02 (8) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -5.2% | — | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | -1.4% | — | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -2.3% | — | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 3 | 3 | 1 | 3 (100%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +1.5% | — | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 4 | 4 | 2 | 4 (100%) | closing collector 4 | -2.0% | — | -0.10 (4) | — | 2 of 2 (100%; —) |
| Lucky_Picks | Super Lig | 5 | 5 | 2 | 4 (80%) | closing collector 4 | -2.1% | — | -0.04 (4) | — | 1 of 2 (50%; —) |
| Lucky_Picks | Championship | 0 | 0 | 0 | 0 (—) | — | — | — | — (0) | — | — |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 46, forward holdout 108, forward holdout 2 109; cagey tier: cagey refit forward holdout 102, forward holdout 353, forward holdout 2 234; research list: cagey refit forward holdout 109, forward holdout 466, forward holdout 2 245; Lucky_Picks: cagey refit forward holdout 38, forward holdout 2 38. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.
