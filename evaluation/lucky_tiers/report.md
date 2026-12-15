# Lucky_Picks: research agreement tiers (lucky-picks-v4)

Paul's direct change of 15 Dec 2026. Built by `scripts/lucky_tiers_check.py`; figures in `results.json`.

## Replay of earlier runs

Each earlier run replays under its own rule. On one machine, 20 of 20 runs draw byte for byte what the code before this change draws. Against the file each run wrote, 20 of 20 agree in every cell (picks, order, draw keys and every master column), 2 of them byte for byte; the others differ only in how a whole number is printed ("10.0" against "10" in some Heads-up columns), with the old code as with the new.

| run (UTC) | rule | picks | same bytes as the old code | same cells as the run wrote | same bytes |
|---|---|---|---|---|---|
| 2026-12-08T01:20 | lucky-picks-v1 | 6 | yes | yes | NO |
| 2026-12-08T16:37 | lucky-picks-v1 | 6 | yes | yes | NO |
| 2026-12-08T17:12 | lucky-picks-v1 | 6 | yes | yes | NO |
| 2026-12-09T08:49 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-09T17:06 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-09T19:29 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-10T07:54 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-10T13:49 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-10T17:13 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-10T21:25 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-11T08:14 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-11T18:30 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-11T22:29 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-12T06:16 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-12T13:33 | lucky-picks-v2 | 6 | yes | yes | yes |
| 2026-12-12T21:06 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-13T06:40 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-13T12:25 | lucky-picks-v2 | 6 | yes | yes | yes |
| 2026-12-13T20:34 | lucky-picks-v2 | 6 | yes | yes | NO |
| 2026-12-14T16:00 | lucky-picks-v3 | 6 | yes | yes | NO |

## Every archived run under the new rule

83 archived runs (2026-11-03 to 2026-12-14), each rebuilt from its own forecasts and research figures under today's list rules. No result is read here.

| | both agree | cagey-backed | research fill | total |
|---|---|---|---|---|
| master picks | 467 | 292 | 21 | 780 |
| Lucky picks | 329 | 83 | 17 | 429 |

- All six from "both agree": 39 of 83 runs. "Cagey-backed" or "research fill" needed: 35 of 83; "research fill" needed: 9 of 83.
- Picks from outside the master: 13, in 6 of 83 runs.
- Fewer than six possible: 20 of 83 runs (the old rule: 25 of 83). Runs with two picks from one match: 0.
- Runs made under A2: 0. None exists yet, so there is nothing to report apart.

Per run (master picks in each tier; Lucky picks drawn from each):

| run (UTC) | master | both agree | cagey-backed | research fill | drawn 1 / 2 / 3 | outside the master | Lucky picks (old rule) |
|---|---|---|---|---|---|---|---|
| 2026-11-03T13:23 | 10 | 4 | 5 | 1 | 4 / 2 / 0 | 0 | 6 (6) |
| 2026-11-03T13:58 | 11 | 5 | 4 | 2 | 5 / 1 / 0 | 0 | 6 (6) |
| 2026-11-04T09:31 | 1 | 1 | 0 | 0 | 1 / 0 / 0 | 0 | 1 (1) |
| 2026-11-04T10:20 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-04T19:40 | 15 | 10 | 5 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-05T12:32 | 7 | 4 | 3 | 0 | 4 / 2 / 0 | 0 | 6 (6) |
| 2026-11-05T13:37 | 15 | 11 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-05T16:17 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-05T16:27 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-05T16:50 | 15 | 14 | 1 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-06T11:26 | 15 | 12 | 2 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-06T12:17 | 15 | 10 | 4 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-06T13:21 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-06T13:40 | 15 | 8 | 5 | 2 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-07T11:48 | 15 | 8 | 7 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-07T13:54 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-08T09:01 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-08T12:20 | 15 | 8 | 6 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-18T21:46 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-19T11:07 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-19T14:47 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-20T14:29 | 9 | 8 | 1 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-20T16:53 | 13 | 7 | 4 | 2 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-21T06:14 | 4 | 0 | 4 | 0 | 0 / 4 / 2 | 2 | 6 (4) |
| 2026-11-21T06:34 | 4 | 0 | 4 | 0 | 0 / 4 / 2 | 2 | 6 (4) |
| 2026-11-21T07:01 | 4 | 0 | 4 | 0 | 0 / 4 / 2 | 2 | 6 (4) |
| 2026-11-21T10:01 | 4 | 0 | 4 | 0 | 0 / 4 / 2 | 2 | 6 (4) |
| 2026-11-21T14:06 | 7 | 0 | 7 | 0 | 0 / 6 / 0 | 0 | 6 (6) |
| 2026-11-21T16:19 | 7 | 1 | 6 | 0 | 1 / 5 / 0 | 0 | 6 (6) |
| 2026-11-22T12:26 | 4 | 0 | 4 | 0 | 0 / 4 / 2 | 2 | 6 (4) |
| 2026-11-22T13:50 | 1 | 0 | 1 | 0 | 0 / 1 / 3 | 3 | 4 (1) |
| 2026-11-23T06:15 | 4 | 3 | 1 | 0 | 3 / 1 / 0 | 0 | 4 (4) |
| 2026-11-23T18:16 | 4 | 3 | 1 | 0 | 3 / 1 / 0 | 0 | 4 (4) |
| 2026-11-24T06:48 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 (0) |
| 2026-11-24T08:10 | 6 | 4 | 2 | 0 | 4 / 2 / 0 | 0 | 6 (6) |
| 2026-11-24T15:20 | 5 | 4 | 1 | 0 | 4 / 1 / 0 | 0 | 5 (5) |
| 2026-11-24T15:50 | 5 | 4 | 1 | 0 | 4 / 1 / 0 | 0 | 5 (5) |
| 2026-11-24T16:35 | 5 | 4 | 1 | 0 | 4 / 1 / 0 | 0 | 5 (5) |
| 2026-11-24T22:40 | 5 | 5 | 0 | 0 | 5 / 0 / 0 | 0 | 5 (5) |
| 2026-11-25T14:22 | 5 | 4 | 1 | 0 | 4 / 1 / 0 | 0 | 5 (5) |
| 2026-11-25T22:13 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-26T12:32 | 15 | 7 | 8 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-26T15:49 | 15 | 8 | 7 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-27T10:45 | 9 | 6 | 3 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-27T15:36 | 15 | 12 | 3 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-27T16:30 | 15 | 11 | 3 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-28T06:36 | 15 | 11 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-28T11:22 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-28T14:32 | 15 | 11 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-29T14:34 | 12 | 8 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-11-30T15:42 | 6 | 4 | 1 | 1 | 4 / 1 / 1 | 0 | 6 (6) |
| 2026-11-30T15:56 | 6 | 4 | 1 | 1 | 4 / 1 / 1 | 0 | 6 (6) |
| 2026-11-30T17:26 | 5 | 2 | 1 | 2 | 2 / 1 / 2 | 0 | 5 (5) |
| 2026-11-30T18:49 | 4 | 3 | 1 | 0 | 3 / 1 / 0 | 0 | 4 (4) |
| 2026-12-02T00:30 | 10 | 2 | 8 | 0 | 2 / 4 / 0 | 0 | 6 (6) |
| 2026-12-03T05:36 | 1 | 0 | 1 | 0 | 0 / 1 / 0 | 0 | 1 (1) |
| 2026-12-04T06:22 | 6 | 5 | 1 | 0 | 5 / 1 / 0 | 0 | 6 (6) |
| 2026-12-04T16:47 | 15 | 11 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-05T10:37 | 15 | 10 | 5 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-05T14:48 | 15 | 8 | 7 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-06T10:43 | 15 | 11 | 3 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-06T14:42 | 14 | 6 | 8 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-07T17:32 | 3 | 2 | 1 | 0 | 2 / 1 / 0 | 0 | 3 (3) |
| 2026-12-08T01:20 | 9 | 5 | 4 | 0 | 5 / 1 / 0 | 0 | 6 (6) |
| 2026-12-08T16:37 | 9 | 2 | 7 | 0 | 2 / 4 / 0 | 0 | 6 (6) |
| 2026-12-08T17:12 | 9 | 2 | 7 | 0 | 2 / 4 / 0 | 0 | 6 (6) |
| 2026-12-09T08:49 | 9 | 4 | 5 | 0 | 4 / 2 / 0 | 0 | 6 (6) |
| 2026-12-09T17:06 | 9 | 4 | 5 | 0 | 4 / 2 / 0 | 0 | 6 (6) |
| 2026-12-09T19:29 | 15 | 9 | 6 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-10T07:54 | 15 | 10 | 5 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-10T13:49 | 15 | 10 | 5 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-10T17:13 | 15 | 13 | 2 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-10T21:25 | 6 | 2 | 4 | 0 | 2 / 4 / 0 | 0 | 6 (6) |
| 2026-12-11T08:14 | 6 | 2 | 4 | 0 | 2 / 4 / 0 | 0 | 6 (6) |
| 2026-12-11T18:30 | 15 | 11 | 4 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-11T22:29 | 15 | 8 | 6 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-12T06:16 | 15 | 8 | 6 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-12T13:33 | 15 | 8 | 6 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-12T21:06 | 15 | 12 | 3 | 0 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-13T06:40 | 15 | 11 | 3 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-13T12:25 | 15 | 11 | 3 | 1 | 6 / 0 / 0 | 0 | 6 (6) |
| 2026-12-13T20:34 | 6 | 3 | 3 | 0 | 3 / 3 / 0 | 0 | 6 (6) |
| 2026-12-14T16:00 | 6 | 3 | 3 | 0 | 3 / 3 / 0 | 0 | 6 (6) |

## Graded picks, kickoffs before 2026-12-02

Later kickoffs are in locked holdouts and were not read. Rates in %, return in % of stake, 95% intervals from resampled kickoff weeks; predicted is the market no-loss.

| | graded picks | no-loss hit rate | predicted | return per bet | average odds |
|---|---|---|---|---|---|
| New rule | 122 | 82.0 (76.3 to 88.9) | 75.3 | +8.0 (+0.0 to +24.0) | 1.42 |
| Old rule | 135 | 84.4 (76.9 to 89.1) | 77.4 | +8.1 (+6.2 to +16.1) | 1.37 |
| New rule: both agree | 94 | 85.1 (83.1 to 91.7) | 78.9 | +5.5 (+2.7 to +21.5) | 1.33 |
| New rule: cagey-backed | 18 | 72.2 (59.1 to 100.0) | 67.2 | +12.1 (-31.0 to +30.3) | 1.64 |
| New rule: research fill | 10 | 70.0 (66.7 to 100.0) | 55.2 | +24.1 (+22.1 to +42.0) | 1.80 |

New minus old: no-loss -2.5 (-4.4 to +1.9) points, return -0.2 (-6.4 to +8.0) points of stake. The two lists differ in 31 picks added and 44 dropped.

"Both agree" minus "cagey-backed": no-loss +12.9 (-12.5 to +24.0); pick-level -9.6 to +35.4 points. Smallest difference this sample could detect: 27.1 points (the larger of 23.5 week-resampled and 27.1 pick-level binomial).

The sample is too small to judge the change: 122 and 135 graded matches over a few kickoff weeks, most of them the same picks, and every difference's interval includes zero. The weekly report's tier section is where this is decided.
