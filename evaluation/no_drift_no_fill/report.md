# No price-drift skip, no fill below 0.75: the last archived runs before and after

The last 10 archived runs with a master, 2026-12-19T08:10 to 2026-12-21T17:42 UTC, selected again from their own master files. Before: the live rules just before the change (price-drift skip at 0.5 point, places filled below 0.75, lucky-picks-v10). After: no drift skip, no fill below 0.75, lucky-picks-v13. The research-gap skip, home preference and 1.20–1.50 odds window are the same on both sides. As they ran, every run's own picks and ranks come back exactly.

Predicted lost bets add up 1 minus the market no-loss of each pick. No match result is read here. Several runs a day list the same matches, so the totals count some matches more than once.

## Master shortlist

| run (UTC) | picks | average odds | predicted lost bets | predicted lost per 100 |
|---|---|---|---|---|
| 2026-12-19 08:10 | 15 → 15 | 1.26 → 1.23 | 2.68 → 2.53 | 17.8 → 16.9 |
| 2026-12-19 09:25 | 15 → 15 | 1.24 → 1.23 | 2.57 → 2.47 | 17.2 → 16.5 |
| 2026-12-19 10:56 | 15 → 15 | 1.25 → 1.23 | 2.54 → 2.46 | 17.0 → 16.4 |
| 2026-12-20 08:39 | 15 → 15 | 1.29 → 1.27 | 2.85 → 2.71 | 19.0 → 18.1 |
| 2026-12-20 11:00 | 15 → 15 | 1.32 → 1.29 | 3.01 → 2.79 | 20.1 → 18.6 |
| 2026-12-20 12:51 | 15 → 15 | 1.33 → 1.29 | 3.11 → 2.80 | 20.8 → 18.7 |
| 2026-12-21 08:47 | 3 → 3 | 1.44 → 1.34 | 0.78 → 0.60 | 26.0 → 20.0 |
| 2026-12-21 13:31 | 3 → 3 | 1.38 → 1.30 | 0.75 → 0.64 | 24.9 → 21.3 |
| 2026-12-21 16:38 | 3 → 2 | 1.38 → 1.31 | 0.75 → 0.41 | 24.9 → 20.3 |
| 2026-12-21 17:42 | 3 → 2 | 1.42 → 1.42 | 0.74 → 0.48 | 24.6 → 24.1 |
| **all 10** | **102 → 100** | **1.30 → 1.27** | **19.78 → 17.88** | **19.4 → 17.9** |

Matches out / in / switched to another offer: 29 / 27 / 2. Of the 100 picks after, 29 had moved half a point or more against the bet; the skip kept such offers off the list.

## Lucky_Picks

| run (UTC) | picks | average odds | predicted lost bets | predicted lost per 100 |
|---|---|---|---|---|
| 2026-12-19 08:10 | 9 → 9 | 1.27 → 1.23 | 1.64 → 1.47 | 18.2 → 16.4 |
| 2026-12-19 09:25 | 9 → 9 | 1.23 → 1.22 | 1.54 → 1.46 | 17.1 → 16.2 |
| 2026-12-19 10:56 | 9 → 9 | 1.25 → 1.23 | 1.53 → 1.46 | 17.0 → 16.2 |
| 2026-12-20 08:39 | 9 → 9 | 1.31 → 1.27 | 1.78 → 1.63 | 19.8 → 18.1 |
| 2026-12-20 11:00 | 9 → 9 | 1.33 → 1.28 | 1.87 → 1.65 | 20.8 → 18.3 |
| 2026-12-20 12:51 | 9 → 9 | 1.29 → 1.29 | 1.70 → 1.68 | 18.9 → 18.7 |
| 2026-12-21 08:47 | 3 → 3 | 1.44 → 1.34 | 0.78 → 0.60 | 26.0 → 20.0 |
| 2026-12-21 13:31 | 3 → 3 | 1.38 → 1.30 | 0.75 → 0.64 | 24.9 → 21.3 |
| 2026-12-21 16:38 | 3 → 2 | 1.38 → 1.31 | 0.75 → 0.41 | 24.9 → 20.3 |
| 2026-12-21 17:42 | 3 → 2 | 1.42 → 1.42 | 0.74 → 0.48 | 24.6 → 24.1 |
| **all 10** | **66 → 64** | **1.30 → 1.27** | **13.07 → 11.47** | **19.8 → 17.9** |

Full trebles: 22 → 20 of 30. Drawn per run with the run's own seed, without the set lock, so the counts are per run, not per set.
