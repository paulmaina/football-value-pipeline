# A2 as the domestic research model: release checks (15 Dec 2026)

Paul's direct release. Written by `scripts/research_a2_release_check.py`; the guard by `scripts/research_a2_guard.py` (`guard.json`). No holdout match was read, and the before/after reads no result.

## Before and after on archived runs

18 archived runs (2026-12-08 to 2026-12-14): every run whose forecasts froze C6S2's rates, from which A2 follows exactly. Both sides rebuilt at each run's clock under today's list rules, master and research-fill floor (0.75). Runs share fixtures, so a pick can count more than once.

| list | picks, C6S2 | picks, A2 | kept | dropped | added | runs changed |
|---|---|---|---|---|---|---|
| research list | 300 | 300 | 284 | 16 | 16 | 8 of 18 |
| master | 216 | 216 | 216 | 0 | 0 | 0 of 18 |
| Lucky_Picks | 108 | 108 | 108 | 0 | 0 | 0 of 18 |

Master slots filled by research: 5 under C6S2, 5 under A2.

| research no-loss level (domestic) | C6S2 | A2 |
|---|---|---|
| research list, each model's own picks (237 and 237) | 80.6% | 78.8% |
| the same 2210 offers eligible under both | 66.6% | 66.5% |

Eligible offers: 2210 under C6S2, 2210 under A2; the no-loss of an offer moves by 1.5 points on average (either way).

Fixtures priced per model (domestic): C6S2 {'C6 fallback': 8, 'C6S2': 709}; A2 {'A2': 709, 'A2 fallback': 8}.

The weekly report's C6S2 replay (the C6S2 block inside each A2 forecast) gives the C6S2 lists byte for byte in 18 of 18 runs.

| run (UTC) | research list +/- | master +/- | Lucky_Picks +/- |
|---|---|---|---|
| 2026-12-08 17:12 | +0 / -0 of 9 | +0 / -0 of 9 | +0 / -0 of 6 |
| 2026-12-09 08:49 | +0 / -0 of 9 | +0 / -0 of 9 | +0 / -0 of 6 |
| 2026-12-09 17:06 | +0 / -0 of 9 | +0 / -0 of 9 | +0 / -0 of 6 |
| 2026-12-09 19:29 | +0 / -0 of 12 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-10 07:54 | +0 / -0 of 8 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-10 13:49 | +0 / -0 of 8 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-10 17:13 | +0 / -0 of 9 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-10 21:25 | +0 / -0 of 6 | +0 / -0 of 6 | +0 / -0 of 6 |
| 2026-12-11 08:14 | +0 / -0 of 6 | +0 / -0 of 6 | +0 / -0 of 6 |
| 2026-12-11 18:30 | +1 / -1 of 27 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-11 22:29 | +3 / -3 of 29 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-12 06:16 | +2 / -2 of 29 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-12 13:33 | +3 / -3 of 34 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-12 21:06 | +1 / -1 of 32 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-13 06:40 | +4 / -4 of 32 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-13 12:25 | +1 / -1 of 29 | +0 / -0 of 15 | +0 / -0 of 6 |
| 2026-12-13 20:34 | +0 / -0 of 6 | +0 / -0 of 6 | +0 / -0 of 6 |
| 2026-12-14 16:00 | +1 / -1 of 6 | +0 / -0 of 6 | +0 / -0 of 6 |

## Earlier runs replay unchanged

Every archived v28 run (83) rebuilt from its own forecasts and recorded settings with the code before the release (a662e1161) and with this release's, on one machine (Windows, Python 3.14.8): lists, decision rows, summary and, for 34 runs of the present master, the master file. **83 of 83 byte-identical**. Runs by recorded research model: {'C6': 65, 'c6s2-v1': 18}.

## Guard

See `guard.json`: A2 passed on validation (calibration slope 0.989, no statistically clear band, picks at odds 1.20-2.00 delivered 0.3 points above predicted). Its picks are the release gate's (the highest no-loss event of each match), not the research list's, which prefers bets where research and the price disagree; PR #325 found the list overconfident there under every candidate, so the weekly report's predicted against delivered no-loss is the check that matters.
