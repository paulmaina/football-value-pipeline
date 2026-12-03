# Cache overlap audit (3 Dec 2026)

Report only. Nothing was deleted, moved or rewritten, and no request was made to FotMob, API-Football, ESPN, BBS or
any odds provider. Every decision below was pending with Paul when this report was written; he decided the same day
(see "Decisions taken" at the end), and the clean-up followed in its own PR.

Measured on Paul's checkout (`K:\Betting Pipeline\FVP_v2`, main at `dc4122a30`, 3 Dec 2026), git-ignored folders
included, with `scripts/cache_footprint.py --git-history`. The full output is in `footprint.json`, and the headline
numbers are in `summary.json`. MiB = 1024² bytes. "On disk" rounds each file up to a 4 KiB cluster, so it is an upper
bound for folders of tiny files. Growth is the files added between 2 Nov and 2 Dec 2026 that still exist at HEAD,
counted at their HEAD size. `footprint.json` was regenerated after the first CI run so that history under
renamed or retired paths is grouped as "paths no longer tracked". Its checkout and store figures are identical, and
its `.git` and history totals are 2 to 20 MiB larger (this branch's own objects). The figures below and in
`summary.json` are from the first measurement.

## Summary

- **The checkout is 1,702 MiB in 44,145 files, plus 1,062 MiB of `.git`.** Five stores make up 87% of it:
  - FotMob raw pages: 594 MiB, git-ignored, so they exist only on Paul's disk.
  - `raw/shortlist_history`: 375 MiB.
  - `performance/snapshots`: 328 MiB.
  - FotMob normalised records: 141 MiB.
  - `price_edge_v27`: 48 MiB.
- **No cache can be deleted without a cost, except one.** The Odds API payload cache in `.football_cache/` is 565
  files and 4.4 MiB that nothing reads: old filename versions, or files that are always fetched again. It is the
  only store that can go without any side effect.
- **API-Football's daily collector can stop today and nothing breaks.** Live code reads only its committed match
  observations, which stay. The 3 Dec run took 4 relegation play-off results from them, 2 for the Bundesliga and 2
  for Ligue 1. The collector is now fetching 2022/23 statistics. FotMob doesn't cover that season, and API-Football
  has no xG for it. Retiring the store itself would change live training data, so that is not recommended yet.
- **FotMob can't replace any live input yet.** It runs only from a manual workflow, nothing live reads it, and it
  has no domestic cups, no relegation play-offs and nothing before 2023/24.
  - BBS fresh results in `combined_training_history` stay.
  - API-Football's play-off results in `augment_history` stay.
  - The Heads-up's live ESPN fixture fetch stays.
- **The checkout grows fastest from the live evidence**, not from the caches:
  - `raw/shortlist_history`: about 350 MiB a month (5.8 MiB a run in November).
  - `performance/snapshots`: about 145 MiB a month.

  Both compress well in git: 12.5 MiB and 25.5 MiB stored for all their history. A decision file gzips about 23 to 1
  (2.09 MB to 90 KB), so compressing `shortlist_history` would save the most disk. That needs a code change, though
  (reader, writer and replay), with proof that the CLV report stays byte-identical.
- **Git history is not to be rewritten here.** For the record: 436 MiB in packs (91,856 objects) and 586 MiB of loose
  objects (1,915, all from pulls since the last repack on 3 Dec 03:38). Blobs reachable from any ref: 389 MiB stored,
  11.8 GiB raw. The FotMob normalised records are the largest store in history (147 MiB stored, 10,731 blobs).

## 1. Inventory

Tracked = committed, so it is in every clone and in history. Local-only = git-ignored or untracked, so it is only on
this disk.

| Store | Files | MiB | MiB on disk | Tracked files | Local-only MiB | In git history (stored MiB / blobs) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `.football_cache` season CSVs (football-data.co.uk, 2021/22–2026/27, 8 leagues) + `fixtures.csv` | 49 | 6.7 | 6.8 | 49 | 0 | 2.2 / 137 |
| `.football_cache` The Odds API payload cache (`oddsapi_*`, `closing_v1_*`) | 565 | 4.4 | 5.5 | 565 | 0 | 3.4 / 2,682 |
| `.football_cache` football-data.org (`fdorg_history_UCL_*`, `fdorg_fixtures_*`) | 13 | 0.8 | 0.8 | 13 | 0 | 0.2 / 366 |
| `api_football` match observations | 6,048 | 2.6 | 23.6 | 6,048 | 0 | 0.8 / 6,048 |
| `api_football` statistics observations | 3,673 | 2.8 | 14.3 | 3,673 | 0 | 1.1 / 3,673 |
| `api_football` raw responses | 3,693 | 13.3 | 20.7 | 3,693 | 0 | 1.4 / 3,715 |
| `api_football` schedule observations + status | 38 | 0.0 | 0.1 | 38 | 0 | <0.1 |
| `bbs` match observations | 2,963 | 4.0 | 11.6 | 2,963 | 0 | 1.4 / 2,963 |
| `bbs` team observations | 1,587 | 0.7 | 6.2 | 1,587 | 0 | 0.4 / 1,587 |
| `bbs` quarantine | 262 | 0.3 | 1.0 | 262 | 0 | 0.1 / 262 |
| `bbs` raw responses | 61 | 2.9 | 3.1 | 61 | 0 | 1.4 / 2,232 |
| `bbs` combined generations (+ old snapshots in history) | 12 | 8.1 | 8.1 | 12 | 0 | 23.2 / 1,125 |
| `.football_cache/europa` (UCL/UEL results, backfill) | 48 | 1.7 | 1.8 | 48 | 0 | 0.2 / 269 |
| `.football_cache/domestic_backfill` (2015/16–2020/21) | 49 | 5.0 | 5.0 | 49 | 0 | 1.4 / 49 |
| `.football_cache/understat` | 23 | 3.0 | 3.1 | 23 | 0 | 0.3 / 25 |
| `.football_cache/fotmob` (compact export) | 40 | 8.6 | 8.7 | 40 | 0 | 2.7 / 155 |
| `.football_cache/match_research` (git-ignored) | 0 | 0 | 0 | 0 | 0 | 1.2 / 286 (before it was ignored) |
| `data/feature_cache/espn_schedules` (git-ignored) | 1,673 | 10.4 | 13.6 | 0 | 10.4 | never committed |
| `data/feature_cache/api_football_xg` (git-ignored) | 0 | 0 | 0 | 0 | 0 | never committed; not on Paul's disk |
| `fotmob_collector/data/normalized` (gzip records) | 10,278 | 140.9 | 162.1 | 10,278 | 0 | 146.7 / 10,731 |
| `fotmob_collector/data/raw` (git-ignored raw pages) | 10,011 | 594.2 | 613.7 | 0 | 594.2 | never committed |
| `fotmob_collector/data/checkpoints` | 40 | 4.2 | 4.3 | 40 | 0 | 0.9 / 154 |
| `fotmob_collector/data/reports` | 7 | 7.4 | 7.4 | 7 | 0 | 0.5 / 55 |
| `fotmob_collector/data/index.json` | 1 | 7.7 | 7.7 | 1 | 0 | 2.5 / 19 |
| `football_output_v2/performance/snapshots` | 965 | 328.1 | 330.2 | 965 | 0 | 25.5 / 906 |
| `football_output_v2/performance/price_edge_v27` | 10 | 48.3 | 48.3 | 10 | 0 | 21.6 / 949 |
| `football_output_v2/performance` (grades, closing-odds report, CLV report, weekly) | 47 | 30.5 | 30.6 | 47 | 0 | 27.6 / 6,330 |
| `football_output_v2/raw/shortlist_history` | 140 | 375.1 | 375.4 | 140 | 0 | 12.5 / 137 |
| `football_output_v2/raw/prediction_runs` (current bundle) | 47 | 16.0 | 16.0 | 47 | 0 | 40.0 / 2,464 |
| `football_output_v2/raw` (current run files) | 50 | 14.7 | 14.8 | 49 | 0 | 7.3 / 2,018 |
| `football_output_v2/closing_odds` | 618 | 5.7 | 6.9 | 618 | 0 | 0.4 / 1,430 |
| `football_output_v2/readable` | 39 | 5.3 | 5.3 | 39 | 0 | 51.0 / 3,462 |
| `evaluation` | 118 | 24.7 | 25.0 | 118 | 0 | 5.1 / 156 |
| Everything else (code, docs, tests, `__pycache__`, `workflow_artifacts`) | 974 | 23.7 | 25.6 | 587 | 11.0 | – |
| **Checkout total** | **44,145** | **1,701.9** | **1,807.8** | | **615.6** | 389.1 / 58,484 reachable blobs |
| `.git` | 2,036 | | 1,061.8 | | | 436 MiB packs + 586 MiB loose |

### The 20 largest folders (on disk)

A parent folder is listed only when no single subfolder holds 90% of its bytes.

| Folder | Files | MiB on disk |
| --- | ---: | ---: |
| football_output_v2 | 1,918 | 827.9 |
| fotmob_collector/data | 20,337 | 795.2 |
| fotmob_collector/data/raw/fotmob | 10,011 | 613.7 |
| football_output_v2/performance | 1,022 | 409.2 |
| football_output_v2/raw/shortlist_history | 140 | 375.4 |
| football_output_v2/performance/snapshots | 965 | 330.2 |
| fotmob_collector/data/normalized/fotmob | 10,278 | 162.1 |
| .football_cache | 19,125 | 120.5 |
| .football_cache/api_football/state | 13,451 | 58.8 |
| football_output_v2/performance/price_edge_v27 | 10 | 48.3 |
| .football_cache/api_football/state/observations | 9,757 | 38.1 |
| .football_cache/bbs | 4,886 | 30.0 |
| evaluation | 118 | 25.0 |
| .football_cache/bbs/state | 4,874 | 21.9 |
| .football_cache/api_football/state/responses | 3,693 | 20.7 |
| .football_cache/bbs/state/observations | 4,812 | 18.8 |
| football_output_v2/performance/closing_odds | 7 | 18.2 |
| football_output_v2/raw/prediction_runs/7d550dfd… (current bundle) | 47 | 16.0 |
| data/feature_cache/espn_schedules | 1,673 | 13.6 |
| football_output_v2/performance/snapshots/1dabcf85eb639cd0 (one archived run) | 11 | 10.6 |

### Growth, 2 Nov – 2 Dec 2026

| Store | Files added | MiB added | Note |
| --- | ---: | ---: | --- |
| fotmob_collector/data/normalized | 10,586 | 140.9 | the one-off backfill (1–3 Dec); afterwards only new matches, about 45 MiB a season |
| football_output_v2/raw/shortlist_history | 57 | 352.6 | one file per run; 0.45 MiB a file in October, 5.8 MiB in November |
| football_output_v2/performance/snapshots | 487 | 146.5 | archived pre-kickoff evidence |
| football_output_v2/raw/prediction_runs | 2,736 | 16.0 | pruned to the current bundle; weight stays in history |
| `.football_cache/api_football` | 5,274 | 7.0 | daily collector (section 3) |
| `.football_cache/bbs` | 1,649 | 3.6 | fresh-results collector |
| football_output_v2/closing_odds/observations | 252 | 2.7 | closing-odds collector |

## 2. Readers, writers and class

LIVE = read by forecasts, research, the shortlists, the master, the Heads-up, grading or replay. WORKFLOW = written
by a scheduled or manual workflow (schedules in UTC). OFFLINE STUDY = read only by locked studies or the harness.
UNUSED = nothing reads it.

| Store | Class | Written by | Read by |
| --- | --- | --- | --- |
| Season CSVs | LIVE + WORKFLOW | "Refresh league training data" (`refresh-training-data.yml`, every 4 h at :17) | pipeline training history, research, harness (`setup_fingerprint` hashes every configured season) |
| The Odds API payload cache | UNUSED | no workflow; hand-committed with local runs, last on 3 Nov 2026 | see below |
| `fdorg_history_UCL_*` | LIVE + WORKFLOW | "Refresh UCL training data" (`refresh-ucl-training.yml`, every 4 h at :27) | live UCL loader, `bbs_integration`, `european_results`, European harness fingerprint, FotMob alias seeding |
| `fdorg_fixtures_*` | LIVE (cache) | forecast runs (football-data.org fixtures) | `football_value_pipeline_v2_standalone` |
| `api_football` match observations | LIVE + WORKFLOW | "Collect supplementary API-Football data" (`collect-api-football-data.yml`, 03:13, 11:13 and 19:13 daily) | `api_football_integration.augment_history` in every domestic and UCL training history; `supplement_fixtures`; `fotmob_features.training_history`; `scripts/extract_api_football_xg.py` |
| `api_football` statistics + responses | OFFLINE STUDY + WORKFLOW | the same workflow | only `scripts/extract_api_football_xg.py` (C6X); nothing live since the statistics adjustment was retired |
| `api_football` schedules | LIVE (dormant) + WORKFLOW | the same workflow | `supplement_fixtures`, which adds only not-started fixtures seen in the last 24 h. The collected seasons are 2022–2024, so it adds nothing today |
| BBS observations, responses, combined generations | LIVE + WORKFLOW | "Collect complementary football data" (`collect-bbs-data.yml`, 06:43, 14:43 and 22:43 daily) | `bbs_integration.combined_training_history` (fresh results), Heads-up league table, `fotmob_features.training_history` |
| `europa/training.json` | LIVE + WORKFLOW | "Refresh league training data" (Europa snapshot) | live UEL loader, `european_results`, European harness fingerprint |
| `europa/backfill` | OFFLINE STUDY | `scripts/fetch_european_backfill.py` (once, 11 Nov 2026) | `european_results.load_with_backfill` (harness only), European harness fingerprint |
| `domestic_backfill` | OFFLINE STUDY | `scripts/fetch_european_backfill.py` | European domestic form in the harness, `european_candidates`, `research_corners`, European harness fingerprint |
| `understat` | OFFLINE STUDY | "Fetch Understat history (direct)" (`fetch-understat-history.yml`, manual) | harness (C3; the domestic `setup_fingerprint` hashes these files). Live Understat is off (`research_config.json` `understat_live` false) |
| `.football_cache/fotmob` | WORKFLOW (manual) + report only | "Collect FotMob research data (manual)" and Paul's local backfill | `fotmob_features` (offline); the weekly review's report-only "FotMob store" section |
| `match_research` | LIVE (cache, git-ignored) | live research (`team_research.ResearchClient`) | live research; replay uses frozen evidence instead. Empty on Paul's disk |
| `data/feature_cache/espn_schedules` | OFFLINE STUDY | `scripts/backfill_espn_schedules.py` (manual, network) | `research_rest.py` (C6R), `scripts/feature_sources/rest_days.py`. The Heads-up does not read it (it fetches ESPN live) |
| `data/feature_cache/api_football_xg` | OFFLINE STUDY | `scripts/extract_api_football_xg.py` (offline, from the API-Football cache) | `research_xg.py` (C6X). Not present on Paul's disk |
| FotMob normalized, checkpoints, index, reports | WORKFLOW (manual) | collector (`collect-fotmob.yml`, manual) and Paul's local backfill | collector (resume, freshness, report, export). Nothing live |
| FotMob raw pages | local only | collector (`--raw gz`) | collector `renormalize` and `ingest_raw_file`: rebuilding records with a changed normaliser without fetching again |
| `performance/snapshots` | LIVE + WORKFLOW | "Scheduled forecast collection" (`scheduled-forecasts.yml`, 05:45) and "Forward performance review" (`forward-performance.yml`, 07:30) | grading (`lead_checked`), archive checks (sha256 per file in `metadata.json`), replay, `--mode live` |
| `raw/shortlist_history` | LIVE + WORKFLOW | the scheduled forecast run | `clv_report` (every decision file is an entry), `scripts/previous_master_replay.py` (recorded decisions) |
| `price_edge_v27`, performance grades and reports | LIVE + WORKFLOW | "Forward performance review" | dashboard, weekly report, workbook, rollback checks |
| `raw/prediction_runs`, `raw` | LIVE + WORKFLOW | the scheduled forecast run | the current run's lists, master, readable files, workflow checks |
| `closing_odds` | LIVE + WORKFLOW | "Closing odds collection" (`closing-odds.yml`, every 15 min 06–21) | CLV (`clv_report`), totals-line fallback check |
| `readable` | LIVE (display) + WORKFLOW | the scheduled forecast run | people; `scripts/readable_views_check.py` |
| `evaluation` | OFFLINE STUDY (records) | studies and declared runs | ledgers, declarations, CLAUDE.md, plan |

**The Odds API payload cache is UNUSED.** 548 of its 565 files use names that no code writes or reads any more:
`oddsapi_market_led_v1_*`, `oddsapi_additional_*` v1–v3, `oddsapi_odds_ah_v1_*` and `oddsapi_odds_<league>_eu`.
The pipeline now uses `oddsapi_odds_ah_v2_*` and `oddsapi_additional_ah_dc_v4_*`. The other files are always
fetched again, so the committed copies are never used:
- the 10 `oddsapi_events_<league>.json` (10-minute TTL, `allow_stale=False`);
- the 7 `closing_v1_*` (`force_refresh`, TTL 0);
- `fixtures.csv` (30-minute TTL, `allow_stale=False`).

Tests build their own temporary caches. No workflow commits these files. The simplification audit of
17 Nov 2026 (item 14) already noted them as hand-committed.

## 3. Overlap with FotMob

FotMob store: 10,278 finished matches, 2023/24 to 2026/27, in the ten competitions. That is EPL, LaLiga, Bundesliga,
SerieA, Ligue1, Eredivisie, PrimeiraLiga and SuperLig (306–380 a season), plus UCL (125–189) and UEL (141–189).
- **Fields:** results, xG, xGOT, shots, shots on target, big chances, possession, corners, cards, lineups.
- **Absences:** only from pre-kickoff captures, and none have been taken yet.
- **Rest and congestion:** across the ten competitions only.
- **Missing:** domestic cups, relegation play-offs and anything before 2023/24.
- **Status:** it runs only from a manual workflow or Paul's local runs, and nothing live reads it.

| Store | Leagues | Seasons | Fields | FotMob overlap | Could FotMob replace it today? |
| --- | --- | --- | --- | --- | --- |
| Season CSVs | 8 domestic | 2021/22– | results, closing odds (Pinnacle to 15 Jan 2026, Bet365) | results 2023/24– | **No.** FotMob has no odds and no 2021/22–2022/23; the harness and market tiers depend on the prices |
| API-Football match observations | 5 big leagues, UCL | 2022/23–2024/25 | results, rounds incl. relegation play-offs | results 2023/24–2024/25 | **No** for the live part. The 4 play-off results added on 3 Dec (Bundesliga, Ligue 1 relegation rounds) aren't in FotMob, whose export has league rounds only, and 2022/23 isn't in FotMob |
| API-Football statistics | 5 big leagues, UCL | 2023/24–2024/25 collected; 2022/23 in progress | shots, possession, corners, cards; xG only from 28 Jan 2024 | all of it, plus xGOT and big chances, plus the 5 other competitions | **Yes, for research.** Every API-Football xG value (28 Jan 2024–May 2025) is inside FotMob's seasons. FotMob isn't live, but nothing live reads these statistics either |
| BBS | 5 big leagues, UCL (fresh results only) | current | results football-data.co.uk hasn't published yet (90–139 confirmed rows per league on 3 Dec, 1 added EPL result) | results | **No.** BBS is live and arrives within hours of full time; FotMob is manual and not live |
| `europa` | UCL, UEL | 2015/16– (backfill), current | results | results 2023/24– | **No.** The live UEL loader and European harness read it; FotMob lacks the backfill seasons |
| `domestic_backfill` | 8 domestic | 2015/16–2020/21 | results, odds | none | **No** (no FotMob seasons) |
| `understat` | 5 big leagues | 2021/22–2024/25, plus 2025/26 for EPL and LaLiga | xG | xG from 2023/24 | **No.** The harness fingerprint and C3 depend on these files, and FotMob lacks 2021/22–2022/23 |
| ESPN schedules (local) | every club in the 8 leagues, all competitions | 2016/17– | dates and competitions (rest and congestion), no results | rest/congestion 2023/24– in the ten competitions | **No.** No domestic cups and no seasons before 2023/24; the plan already notes a fatigue candidate needs cups (Phase 9 step 6) |
| Heads-up ESPN fixture fetch (live, not a cache) | both teams, every competition | upcoming | fixtures in the next 3 days, rest | none live | **No.** FotMob has no live path; filling absences from FotMob is Phase 9 step 8 |

### What API-Football's daily collector costs us

- **Requests:** the free plan allows 100 a day. The first run of the day spends them all (100 on 1 and 2 Dec, 108 on
  29 Nov). The other two runs make 0 requests. The current season isn't on the free plan (`current_season_access`
  NOT_REQUESTED), so it collects only 2022–2024.
- **Files:** about 175 a day, 5,274 between 2 Nov and 2 Dec: 2,636 responses, 2,620 statistics observations and 18
  schedule heartbeats. That is about 7 MiB a month in the checkout, about 20 MiB a month on disk (one cluster per
  file), and about 1 to 1.5 MiB a month in git history.
- **Commits:** 1 to 4 a day on main, 72 between 2 Nov and 2 Dec, all `[skip ci]`.
- **What remains:** statistics for 2,379 of the 6,048 fixtures. These are all 2022/23 (2,043 across the six
  competitions), 2023/24 UCL (188), 2024/25 UCL (94) and 54 scattered league matches. That is about 24 more days at
  100 a day, after which it adds nothing new. 2022/23 is before FotMob's seasons, and API-Football has no xG before
  28 Jan 2024, so this backlog adds shots and possession for one old season and almost no xG.
- **If it stopped (schedule off, files kept), nothing breaks.** `augment_history` reads the committed match
  observations as they are, so the 4 play-off results stay in training. C6X stays reproducible (its extraction cut-off
  is 23 Nov 2026 12:00). The weekly review, the FotMob staleness check and the BBS feed are unaffected.
- **If the store were retired with its code** (the retirement rule: code, files and references in one PR):
  - The 4 play-off results leave Bundesliga and Ligue 1 training, so live research and master probabilities in those
    two leagues change. That is a production change, which needs evidence and a replay.
  - C6X's xG table can no longer be rebuilt. Its recorded result in `evaluation/c6_xg/` stays.
  - `fotmob_features`' staleness check sees a slightly different training history.

## 4. Reproducibility: which recorded results need which inputs

| Recorded result | Inputs it needs | Breaks if deleted |
| --- | --- | --- |
| Domestic harness, every ledger entry and frozen setup (C6, C8, D, D_pow2, C9 forward holdout; `evaluation/holdout_ledger.json`, `forward_holdout_ledger.json`, `forward_holdout_2_ledger.json`) | season CSVs for the configured seasons, `.football_cache/understat/*` (both hashed by `setup_fingerprint`), plus code and config | deleting `understat` or a season CSV changes the fingerprint, so a declared setup can't be shown to be the one scored |
| European harness, CE3n holdout (`evaluation/european_holdout_ledger.json`) | `fdorg_history_UCL_*`, `europa/training.json`, `europa/backfill/**`, `domestic_backfill/*` (all hashed by `european_setup_fingerprint`) | deleting any of them changes the European fingerprint |
| C3 (Understat xG) | `.football_cache/understat` | as above |
| C6X (`evaluation/c6_xg/`, parked) | API-Football match observations and statistics responses observed by 23 Nov 2026 12:00 → `data/feature_cache/api_football_xg/xg_matches.csv` (table sha256 `8c7536b5…` in the report; not on Paul's disk, rebuilt offline by `scripts/extract_api_football_xg.py`), `evaluation/c6_xg/api_football_team_aliases.json`, season CSVs | deleting API-Football statistics or responses makes the table impossible to rebuild |
| C6R (`evaluation/c6_rest/`, not declared) | `data/feature_cache/espn_schedules` (local only), `evaluation/c6_rest/espn_team_map.csv`, season CSVs | deleting the local copy means fetching ESPN again (about 1,700 requests), and ESPN may have changed its pages since |
| Corners study (`research_corners.py`) | `domestic_backfill`, season CSVs | as above |
| Archived runs that must still verify | `performance/snapshots` (sha256 of every file in `metadata.json`; allow-lists in `performance_tracking.py`, `prediction_runs.py` and `workflow_checks.SIDECARS`), `raw/shortlist_history` (CLV entries; recorded decisions for the previous-master replay), `raw/prediction_runs`, `closing_odds/observations` | any deletion or recompression of snapshot files fails the digest check; deleting decision files changes the CLV report and the replay |
| Past training frames (the BBS retirement proof, replays at a run's clock) | BBS and API-Football observations (immutable, time-stamped, read as of a clock) | deleting observations changes what a past clock would have trained on |
| FotMob features and the weekly "FotMob store" section | `.football_cache/fotmob`, plus the training history above | – |
| FotMob records rebuilt with a new normaliser | FotMob raw pages (`renormalize`) | without them, 10,011 matches must be fetched again |

## 5. Recommendations

### Frees space in the repo (every clone and the checkout; history keeps the old bytes)

| Store | Size | Class | FotMob overlap | Recommendation | Freed | Risk | Paul's decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The Odds API payload cache (`.football_cache/oddsapi_*`, `closing_v1_*`) | 565 files, 4.4 MiB (5.5 on disk) | UNUSED | none (odds) | **Delete** from the repo and git-ignore these names, so local runs can't commit them again. `fixtures.csv` (30-minute cache) goes the same way | 566 files, 4.4 MiB | none found: no reader, no workflow writes them, tests use temporary caches | delete? |
| API-Football daily collection | grows by about 5,250 files and 7 MiB a month | WORKFLOW | statistics fully covered for 2023/24–2024/25; 2022/23 not | **Stop collecting**: turn off the schedule in `collect-api-football-data.yml` and keep the code and every committed file | nothing now; stops about 5,250 files, 20 MiB on disk and 1 to 1.5 MiB of history a month, plus about 72 bot commits | none live; the 2022/23 statistics backlog (no xG) is never collected | stop now, or let it finish in about 24 days? |
| API-Football statistics + responses (C6X input only) | 7,366 files, 16.1 MiB (35 MiB on disk) | OFFLINE STUDY | FotMob holds every xG value it has | Keep for now. If Paul parks C6X for good, **retire with code** (statistics, responses, `scripts/extract_api_football_xg.py`, `research_xg.py` and their tests in one PR, recorded in the plan; `evaluation/c6_xg/` stays as the record) | 7,366 files, 16.1 MiB | C6X can't be re-run; its recorded result stays | retire the C6X input? |
| API-Football match observations | 6,048 files, 2.6 MiB (23.6 MiB on disk) | LIVE | results 2023/24– only; no play-offs | **Keep.** Retiring them changes live training (4 play-off results) | – | – | none now |
| `raw/shortlist_history` | 140 files, 375 MiB; about 350 MiB a month | LIVE | none | **Compact** (gzip, about 23 to 1) only in a code PR that also changes `clv_report`, `previous_master_replay` and the writer, with a byte-identical CLV report and replay as proof. History shrinks very little (12.5 MiB stored now) | about 360 MiB now, about 335 MiB a month | CLV report and master replay must stay identical | do it, or keep as is? |
| `performance/snapshots` | 965 files, 328 MiB | LIVE | none | **Keep.** Recompressing breaks the per-file sha256 archive check | – | – | none |
| FotMob normalized, export, checkpoints, index, reports | 10,366 files, 169 MiB | WORKFLOW (manual) | it is the FotMob store | **Keep** (Paul's decision 2: committed as the dataset's backup). Optional later: shrink `coverage_report.{json,md}` (7.4 MiB rewritten every publication) to a summary | – | – | none |
| BBS, season CSVs, `fdorg_*`, `europa`, `domestic_backfill`, `understat` | 5,068 files, 33.2 MiB | LIVE or harness fingerprint | partial | **Keep** (live inputs or locked fingerprints) | – | – | none |

### Frees space only on Paul's disk (git-ignored; nothing in the repo changes)

| Store | Size | Class | FotMob overlap | Recommendation | Freed | Risk | Paul's decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FotMob raw pages (`fotmob_collector/data/raw/`) | 10,011 files, 594 MiB (614 on disk) | local only | it is the source of the FotMob store | **Keep until step 7 has fixed which fields the features need, then move to the backup drive** (`K:\Betting Pipeline\backups`) rather than delete | 594 MiB | without them `renormalize` can't rebuild records, so a normaliser change means fetching 10,011 pages again (about 4 to 8 hours at the 1–2 s gaps) | keep, move to backup, or delete? |
| ESPN schedules (`data/feature_cache/espn_schedules/`) | 1,673 files, 10.4 MiB (13.6 on disk) | OFFLINE STUDY (C6R) | partial; no cups, nothing before 2023/24 | **Keep** (small; the only copy C6R ran on) | 13.6 MiB | C6R needs about 1,700 ESPN requests to re-run | none |
| `data/feature_cache/api_football_xg/`, `.football_cache/match_research/` | empty | – | – | nothing to free | 0 | – | none |

Git itself: the 586 MiB of loose objects come from pulls since the last repack and are packed by git's own
maintenance. That doesn't touch history. History rewriting is out of scope.

## Decisions pending with Paul

1. **Delete The Odds API payload cache** (565 files plus `fixtures.csv`, 4.4 MiB in the repo) and git-ignore those names. Nothing reads
   it.
2. **Stop the API-Football collector**, now or after its 2022/23 backlog in about 24 days. It frees nothing today and
   stops about 5,250 files, 20 MiB on disk and about 72 commits a month. Nothing breaks while the committed files
   stay.
3. **Retire the C6X input** (API-Football statistics and responses, with the extraction script, `research_xg.py`
   and their tests): 7,366 files, 16.1 MiB. C6X could not be re-run; its recorded result stays.
4. **Compress `raw/shortlist_history`** in a code PR: about 360 MiB now and about 335 MiB a month, in the checkout.
   The CLV report and master replay must be proven identical.
5. **FotMob raw pages: keep, move to the backup drive, or delete** (594 MiB, Paul's disk only). Without them, a
   normaliser change means fetching 10,011 pages again.

## Decisions taken (3 Dec 2026)

Paul decided from this report; the cache clean-up PR carried out 1, 2 (narrowed) and 4, offline (plan, Decisions,
"Cache clean-up (3 Dec 2026)"). Every live output stayed byte-identical: the live replay, the CLV report, the
previous-master replay, the workflow raw, archive and report checks and the readable-views check gave the same output
before and after each part.

| # | Decision | Done |
| --- | --- | --- |
| 1 | Delete The Odds API payload cache | 566 files deleted from `.football_cache` (565 `oddsapi_*` and `closing_v1_*`, plus `fixtures.csv`; 4,590,194 bytes) and the three name patterns git-ignored, so local runs can't commit them again. |
| 2 | Stop API-Football **statistics** only; keep fixtures and results | `api_football_config.json` `statistics_enabled` false, recorded in `collection_status.json`. Same `/fixtures` requests and match, quarantine and schedule observations (tested); the committed statistics files stay. Requests drop from about 3,000 a month to 18 fixtures refreshes every 30 days, new files from about 5,250 to about 18; commits stay about the same, as every run rewrites `collection_status.json`. |
| 3 | Retire C6X's API-Football input | **Deferred** to Phase 9 step 7, which reuses C6X's model with FotMob xG and retires the old input (statistics and responses, `scripts/extract_api_football_xg.py`, `research_xg.py` and their tests) in the same PR. |
| 4 | Compress `raw/shortlist_history` | New runs write deterministic `.csv.gz` (`decision_history.py`); the 140 files were converted, 393,259,205 bytes to 19,046,662 (375.0 to 18.2 MiB). Every run manifest's recorded hash still verifies by the decompressed content (82 entries; 15 Windows runs keep the CRLF bytes they recorded). Record: `shortlist_history_compression.json`. |
| 5 | FotMob raw pages | **Deferred**: kept on Paul's disk until steps 7 and 8 settle which fields need renormalising, then moved to a backup outside the checkout. |

Freed in every checkout: 378,802,737 bytes (361.3 MiB). Git history was not rewritten, so it keeps the old bytes.
