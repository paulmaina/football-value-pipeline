# Championship onboarding (14 Dec 2026)

The Championship (England, second tier) joins as a full league: collected, forecast, graded and reported like the
other domestic leagues. Whether it feeds the shortlists is decided by its own release gate (below). Shortlist
selection, ranking and market rules (Asian handicap only since 14 Dec 2026) are not touched: the league flows through whatever
selection rules are on `main`, or is removed before them when its gate says so.

## 0. Inventory

Reference league: the Premier League (Eredivisie where the Premier League has an extra collector). "Derived" means
the place reads `league_registry.py` and needed no edit.

| # | Where a league is registered or used | Reference value | Championship | Change |
| --- | --- | --- | --- | --- |
| 1 | `league_registry.py` entry | `EPL`, "Premier League", E0, `soccer_epl`, `PL`, 6 seasons, football-data.co.uk, per-market | `Championship`, "Championship", E1, `soccer_efl_champ`, `ELC`, 6 seasons, football-data.co.uk, per-market | added |
| 2 | Pipeline `LEAGUES`, `--leagues`, scheduled forecast league list (`publish_scheduled_forecasts.py`) | registry keys | included | derived |
| 3 | football-data.co.uk training files | `.football_cache/2122_E0.csv` to `2627_E0.csv` | `2122_E1.csv` to `2627_E1.csv`, 552 matches a season (240 so far in 2026/27, to 9 Dec), Pinnacle to 15 Jan 2026, Bet365 throughout | added (validated by `refresh_training_data.inspect_csv`) |
| 4 | Daily training refresh (`refresh_training_data.py`, `refresh-training-data.yml`, `docs/training_refresh_status.json`) | `DIVISIONS` from the registry | E1 refreshed and its status written by the next run | derived |
| 5 | `historical_benchmark.CODES`, harness loader | registry divisions | E1 | derived |
| 6 | Team names, fixture to training (`bbs_team_aliases.json`, per league; read by `resolve_team`) | `EPL`: 10 reviewed entries | `Championship`: 47 reviewed entries, every E1 club since 2021/22 (QPR did not resolve; 13 names resolved only at the fuzzy minimum of 90; Sheffield Wednesday could fall to Sheffield United) | added |
| 7 | Global cross-provider key (`canonical_team_key`, `TEAM_ALIASES`) | one map for every league | already maps West Ham, Wolves, Leeds, Nottingham Forest; unchanged | none |
| 8 | Pinnacle league name (`odds_provider_config.json`) | "England - Premier League" | "England - Championship" (on the board, 14 Dec) | added |
| 9 | Pinnacle team aliases (`odds_provider_team_aliases.json`) | none for `EPL` | "Wolverhampton" to "Wolverhampton Wanderers", under `Championship` and `EPL` | added |
| 10 | The Odds API sport key | `soccer_epl` | `soccer_efl_champ` (listed and active, `GET /v4/sports`) | registry |
| 11 | football-data.org (result grading, `performance_tracking.LEAGUE_CODES`) | `PL` | `ELC` (on this account's plan) | derived |
| 12 | ESPN (research evidence, rest and fixtures for the Heads-up; `team_research.LEAGUES`) | `eng.1` | `eng.2` | added |
| 13 | FotMob league identity (`league_registry.py`) | 47, `premier-league` | 48, `championship`, "Championship" (public fixtures page, 14 Dec: 2 requests) | added |
| 14 | FotMob collector allow-lists (`football_research/config.py`) | id 47, name "Premier League" | id 48, name "Championship" | added |
| 15 | FotMob team aliases (`fotmob_collector/fotmob_team_aliases.json`) | `EPL`: 27 teams | `Championship`: the 24 current clubs (11 exact, 13 reviewed); the 5 also in `EPL` map to the same names | added |
| 16 | FotMob look-ahead refresh and weekly top-up | `league_registry.fotmob_leagues()` | included | derived |
| 17 | FotMob manual runs (`fotmob_run_args.py`, `collect-fotmob.yml`) | registry keys | included (help text lists it) | derived |
| 18 | ClubElo | not used by any model (parked, plan open item 11) | nothing to add | none |
| 19 | Elo (`elo_ratings.py`) | fitted on the league's own history (dormant strong master, offline C8) | from E1 if asked | derived |
| 20 | Line history (`line_history_config.json` `leagues`, `tracked.json`) | `EPL` | `Championship`; `tracked.json` follows | added |
| 21 | Closing collector | follows the lists' picks | follows them | none |
| 22 | Research model C6 (research v5) | per-league Dixon-Coles; pooled low-score and slope windows (`research_c6_live_fits.json`, eight leagues) | own Dixon-Coles (its own home advantage and goal level); reads the pooled windows unchanged | none |
| 23 | C6S2 (`research_no_loss_live.py`) | `research_fotmob_v2.LEAGUES` (eight) | `research_fotmob_v2.LIVE_LEAGUES` (every domestic registry league); `LEAGUES` stays eight for the offline studies | added |
| 24 | Cagey tier (D_pow2, `price_edge_cagey_shortlist`) | domestic scope by name; pooled frozen correction | domestic; its own Pinnacle quotes carry its home advantage and goal level | none |
| 25 | Shortlist eligibility | every league | `championship_config.json` `shortlists`, applied by `league_shortlists.py` | added |
| 26 | Readable per-league files, `league_predictions.xlsx` tabs | one per league in the run | one for the Championship | derived |
| 27 | Weekly report, grading, dashboard | rows of every graded league | Championship rows, graded through `ELC` | derived |
| 28 | `pipeline_health.py` training checks | per league from the run's diagnostics | included | derived |
| 29 | Clean-up (`prediction_runs.prune_captured_runs`, `scripts/repo_hygiene.py`) | league-agnostic | nothing to add | none |
| 30 | Master Heads-up table (`master_heads_up_config.json` `stakes.leagues`) | 6 European places, 3 relegation | 6 promotion/play-off places, 3 relegation, labelled "play-offs" (`upper_label`) | added |
| 31 | Event-odds quota, ranked mode only (`goal_market_validation`) | 24 requests over the leagues | 11 leagues: Bundesliga and Serie A go from 3 to 2 (live runs use `all` coverage, unaffected) | derived |
| 32 | BBS, API-Football | EPL collected | not collected (as Eredivisie, Primeira Liga, Süper Lig) | none |
| 33 | Offline eight-league studies (`research_xg.LEAGUES`, `research_corners`, `research_rest`, `scripts/feature_sources`, `ah_close_backtest`, `scripts/line_ceiling_study.py`, Phase 10 scripts, `evaluation_harness` `leagues` and `LIVE_LEAGUES`, `narrow_margin_report.TRAINED_LEAGUES`) | eight leagues | unchanged by design: their recorded results stay reproducible, and the cagey correction was not trained on E1 | none |
| 34 | Docs | | this file, `docs/plan.md` (Decisions), `docs/odds-providers.md`, `docs/league-registry.md`, `CLAUDE.md` | added |

## 1. Budget

Checked before collection was switched on. One kit board request answers every league, so the forecast run, the
closing collector and each line-history snapshot cost what they cost before.

| Provider | Daily limit | Today (weekend day) | Championship adds | Worst day after | Share |
| --- | ---: | ---: | --- | ---: | ---: |
| pinnapi | 100 | about 50 | line-history hour slots only: Saturday at most 3, Sunday 0, UCL night at most 1, other midweek/Friday at most 8 | 53 (weekend) | 53% |
| pinnodds | 100 | about 30 | one drops request per extra slot: the same counts | 33 (weekend) | 33% |
| FotMob look-ahead refresh | 300 a run | busiest run so far 58 captures plus finished matches | up to 12 captures and 12 finished matches a run on a round | about 125 | about 42% |
| FotMob weekly top-up | 300 a run (cap 600) | last run 111 | one fixtures page plus any finished match the refreshes missed | about 125 | about 42% |

Slots are from 2025/26's real kickoffs of all ten competitions with and without E1 (`line_history.day_windows`):
34 more over the season (+1.1%). Midweek rounds on UCL nights add nothing (the 19:45 and 20:00 kickoffs sit inside
the UCL window); the largest days are Boxing Day (+8) and 5 Jan 2026 (+8, the season's one Championship-only day,
where the whole day is under 20 requests of each). No provider comes near 90% of its limit, so the build went
ahead. The Odds API stays the final fallback only (one league odds request, 3 credits, when both kit providers
fail).

## 2. Historical data

- football-data.co.uk E1, 2021/22 to 2026/27 (the same six seasons as every domestic league), with Pinnacle and
  Bet365 pre-match and closing prices (Pinnacle ends 15 Jan 2026, as in every file).
- ClubElo: no league uses it (parked). ESPN: read live by the research and the Heads-up (`eng.2`); the offline C6R
  schedule backfill is a parked eight-league study and was not extended.
- FotMob, 2023/24 onward: collected locally on 14 Dec 2026 as one continuous session from `fotmob_collector/`.
  The common flags (`--data-dir`, `--max-requests`, `--delay` and the rest) belong to each subcommand, so they go
  after it:

  ```bash
  for season in 2023/2024 2024/2025 2025/2026 2026/2027; do
    python -m football_research.fotmob_research collect-league --league Championship --season "$season" \
      --finished-only --data-dir data --max-requests 600 || break
  done
  python -m football_research.fotmob_research seed-team-aliases --data-dir data
  python -m football_research.fotmob_research export-features --from-store --data-dir data
  python -m football_research.fotmob_research report --check --profile backfill --data-dir data
  ```

  Expected requests: one fixtures page per season (two if the first `?season=` spelling is refused), robots.txt
  once per command, and one page per finished match: 552 for each of the three complete seasons and about 250 of
  2026/27 by mid-December, about 1,920 in all (each season under its own 600 budget). At 1 to 2 seconds between
  requests plus the response, about 65 to 95 minutes. Result: 1,921 stored records (records, index and
  checkpoints committed to `main`); `seed-team-aliases` added the Championship clubs whose names match exactly, and
  the ten former Championship clubs it could not match (Coventry, Huddersfield, Hull, Ipswich, Leicester, Luton,
  Oxford, Plymouth, Rotherham, Sheffield Weds) were added as reviewed entries, so no team is unresolved; the export
  `.football_cache/fotmob/Championship/` holds 557, 557, 555 and 252 matches (play-off matches included); the
  backfill profile is met. With the export in place the Championship's C6S2 runs as C6S2 wherever both sides are
  fresh (before it, every Championship forecast ran as `c6_fallback`, C6 with C6S2's fallback calibration).

## 3. Team identity

football-data.co.uk spells every club the same in E0 and E1. Clubs that moved since 2023/24:

| Season | Relegated to the Championship | Promoted to the Premier League |
| --- | --- | --- |
| 2023/24 | Leeds, Leicester, Southampton | Burnley, Luton, Sheffield United |
| 2024/25 | Burnley, Luton, Sheffield United | Ipswich, Leicester, Southampton |
| 2025/26 | Ipswich, Leicester, Southampton | Burnley, Leeds, Sunderland |
| 2026/27 | Burnley, West Ham, Wolves | Coventry, Hull, Ipswich |

Each resolves to the same training name in both leagues, its Pinnacle and The Odds API names to the same
`canonical_team_key`, and its FotMob team ID to the same pipeline name in both leagues' sections.
`tests/test_championship.py` holds this and fails when a FotMob ID maps to two names across domestic leagues or a
name is claimed by two IDs.

What carries over across divisions and what does not:

- Rest days and fixtures (Heads-up): ESPN schedules by club, every competition: carried over.
- FotMob features: by FotMob team ID across stored competitions: carried over once the backfill is stored.
- Dixon-Coles history and Elo: each league is fitted on its own division's history, as today. Carrying a promoted
  club's Championship matches into the Premier League fit would change Premier League forecasts; that is a model
  change for the release gate, not part of onboarding.

## 4. Models

- Research (C6, C6S2): the Championship gets its own Dixon-Coles fit (its own home advantage, goal level and team
  strengths, as every league). The pooled C6 windows and C6S2's frozen calibration stay fitted on the eight leagues
  and are only read for the Championship.
- Cagey tier: D_pow2 applies to every domestic league; its pooled correction is frozen.
- Existing leagues: no pooled fit includes the Championship (`evaluation_harness_config.json` `leagues`, the live
  C6 and CE3n fit builders and C6S2's parameters are unchanged), so no existing league's prediction moves. Nothing
  was scored on any holdout.

## 5. Release gate

Rule `championship-ah-no-loss-v1` (`championship_config.json` `gate`), written and committed before any Championship
forecast was scored, then scored once (`scripts/championship_release_gate.py --record`). Matches: every E1 match from
1 Aug 2022 to 9 Dec 2026, walk-forward in the harness's own folds (2,362 matches; Pinnacle closing where present,
Bet365 margin-free where not). The Championship is in no locked holdout (the holdouts and forward holdouts name
their own leagues), so this scores no locked data. Pass: pooled slope 0.90-1.10 and, in every line band, no
probability tenth with 30 or more matches more than 5 points off. Both research and cagey must pass for the
league to feed the lists.

**Result: FAIL. The Championship was collected, forecast and reported, but kept out of the cagey tier, the value
shortlist, the master and Lucky_Picks** (`championship_config.json` `shortlists` "excluded") until Paul included it
the same day (below).

| Tier | Matches | Mean forecast | Observed | Slope | Bands > 5 pts off | Passes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Research (C6S2, c6_fallback) | 2,362 | 68.5% | 67.5% | 0.707 | 10 | no |
| Cagey (D_pow2) | 2,362 | 68.1% | 67.5% | 0.975 | 2 | no |
| Research, C6 uncalibrated (context) | 2,362 | 67.3% | 67.5% | 0.594 | 13 | no |
| Market M (reference, not gated) | 2,362 | 67.3% | 67.5% | 1.028 | 3 | (no) |

Why:

- Research: overconfident throughout (slope 0.71). The Championship is more even than the eight leagues, and
  C6S2's calibration, fitted on those leagues, does not pull its no-loss probabilities in far enough: in the +0
  band, forecasts of 70-80% came in at 69.0% over 1,509 matches (74.3% forecast).
- Cagey: the slope passes (0.975), but in the -1 band (laying a goal or more) forecasts of 60-70% came in at 56.6%
  against 64.0% (213 matches), and 70-80% at 79.4% against 73.9% (81 matches).
- The margin-free market itself misses the band rule in the same -1 band (63.8% against 58.1%, 201 matches), so
  part of the cagey miss is in Pinnacle's prices, not the correction.

What would change it is Paul's decision, not a threshold change. Options: include it in the cagey tier only (its
slope passes; its -1 band misses as the market does; this needs a per-tier switch, which today's one switch is not);
refit C6S2's calibration with a Championship group once the FotMob backfill is stored (a research candidate through
the release gate); or keep it excluded. Including it in every list is switching `shortlists` to "included" in
`championship_config.json`; the run summary records `excluded_leagues` while it is excluded, so replays keep the
rule each run used. Full tables per line band: `evaluation/championship_gate/report.md`; events: `events.csv.gz`;
figures: `results.json`.

### Included (14 Dec 2026, Paul's direct release)

Paul included the Championship in every list the same day, a deliberate exception to the release gate (as the
24 Nov 2026 odds floor was): `championship_config.json` `shortlists` "included", with the decision in its `release`
block; the gate's `result` stays as scored (FAIL). Why: the eight existing leagues' research model would fail the
same gate (AH no-loss slope about 0.76, slope 0.39 on quoted main lines; `evaluation/research_calibration_fix/`),
so the Championship joins on the same terms as every other domestic league. With real FotMob features its research
slope on the gate's matches is 0.733 with 9 bands off (`evaluation/research_calibration_fix/championship_baseline.md`).

- It takes part in the cagey tier, the value shortlist, the master (research fills included) and Lucky_Picks
  exactly like the other domestic leagues: same rules, odds window (above 1.20, at most 2.00), Asian handicap
  markets and ranking. There is no Championship-specific rule.
- Runs from the release record no `excluded_leagues`; the runs made while it was excluded (from 14 Dec 2026) recorded
  it and replay without the Championship's rows under their own settings. `scripts/championship_inclusion_check.py`
  replays them and dry-runs the latest stored inputs (`evaluation/championship_inclusion/report.md`); the pinned
  replay is `tests/test_championship_inclusion.py`: rebuilt under the config before and after the release, the
  files are byte-identical (the release changes nothing in them), and they match the archived files to 1e-7 (the
  fits are not bit-stable across machines).
- Dry run on the 14 Dec 2026 16:00 run: no Championship match in its window (next kickoff 18 Dec 2026 20:00 UTC),
  so 0 Championship fixtures reached any list; a fixture of that run relabelled "Championship" follows the same
  rules (same decisions, lists and master) and is kept out under the old setting. The first runs with Championship
  fixtures are 18 Dec (one match) and 19 Dec 2026 05:45 UTC (eleven).
- The readable league file and workbook tab show the lists and the master's verdict for its fixtures as for every
  league.
- Monitoring, report only: the weekly price-edge report has a Championship section (`championship_review.py`):
  graded cagey, research and master picks, no-loss hit rate against predicted and flat-stake return at the recorded
  Pinnacle price, beside every other league combined. Whether to keep it in is judged once (`one_time_reviews.py`,
  since 22 Dec 2026): at 200 graded Championship master picks and 12 weeks, about the start of May 2027. Nothing
  switches automatically; taking it out again is setting `shortlists` to "excluded".

## 6. Outputs

The readable league file and workbook tab, the weekly report and grading (football-data.org `ELC`), pipeline
health, the clean-up routine and line-history tracking all follow the registry or the run's rows. The run summary
records `excluded_leagues` when the gate keeps the league out of the lists, with `excluded_league_fixtures`
(the forecasts kept out); its `n_fixtures` still counts every forecast fixture, as the forecast CSV does.
