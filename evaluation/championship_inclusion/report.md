# Championship included: replay and dry run

Report only. Written by `scripts/championship_inclusion_check.py` with the release applied (`championship_config.json` `shortlists` "included").

## Replay of the archived runs since 14 Dec 2026

Each run rebuilt from its own recorded settings and frozen predictions with today's code, written as the forecast run writes it, twice: under the released config ("included") and under the config before the release ("excluded"). **Release** compares the two byte for byte: identical means the release changes nothing in that run. **Archive** compares the rebuild with the archived file: the fits are not bit-stable across machines (BLAS, the optimiser; a CI Linux runner and the forecast runner differ near the 9th digit), so it reports "same values" when every text cell is equal and every number is within 1e-7. Replayed on Windows (Python 3.14.8); `tests/test_championship_inclusion.py` asserts both on the pinned runs on every CI platform.

| run (UTC) | snapshot | recorded excluded_leagues | Championship forecasts | value shortlist | cagey tier | master |
|---|---|---|---|---|---|---|
| 2026-12-14 16:00 | 1cae94bc4999b384 | Championship | 0 | release: byte-identical; archive: same values | release: byte-identical; archive: same values | release: byte-identical; archive: same values |

## Dry run on the latest stored inputs

Run of 2026-12-14 16:00 UTC (`football_output_v2/raw`), rebuilt at its own clock without any request, under the settings it recorded and under today's settings (excluded leagues: recorded ['Championship'], today none).

| Championship | recorded settings | today's settings |
|---|---|---|
| forecast fixtures | 0 | 0 |
| priced offers (decision rows) | 0 | 0 |
| fixtures on the cagey tier | 0 | 0 |
| fixtures on the value shortlist | 0 | 0 |
| master picks | 0 | 0 |
| of which research fills | 0 | 0 |
| Lucky_Picks | 0 | 0 |
| all leagues: master picks | 6 | 6 |
| all leagues: Lucky_Picks | 6 | 6 |
| run summary records excluded_leagues | True | False |

This run forecast no Championship fixture: its forecasts kick off from 2026-12-14 17:00 to 2026-12-14 20:15 UTC, and no Championship match falls in that window, so these counts show only that the release leaves the other leagues' lists unchanged.

### Same rules: a fixture relabelled as the Championship

Stand-in while no Championship match is forecast: the 1 La Liga forecast(s) of this run (the league of its best-ranked domestic master pick) relabelled "Championship" and the run rebuilt. **Same** compares with the original run, leaving out `fixture_key` (it holds the league) and the master's Heads-up columns (frozen in the run summary under the original key, so a relabelled fixture finds none; display only).

| | same as under its own league | Championship rows, today | Championship rows, before the release |
|---|---|---|---|
| decision rows | yes | 29 | 0 |
| value shortlist | yes | 1 | 0 |
| cagey tier | yes | 1 | 0 |
| master (every candidate) | yes | 1 | 0 |
| master picks | | 1 | 0 |
| Lucky_Picks (weights read the Heads-up, so counted only) | | 1 | 0 |

Before the release the run summary records `excluded_leagues` ['Championship'] with 1 fixture(s) kept out.

