---
paths:
  - "bbs_*.py"
  - "bbs_team_aliases.json"
  - "collect_bbs_data.py"
  - "publish_bbs_data.py"
  - "shot_features.py"
  - "result_dates.py"
  - "ucl_training.py"
  - "refresh_ucl_training.py"
  - "europa_training.py"
  - "scripts/europa_research.py"
  - "tests/test_european_knockouts.py"
  - "collect_api_football_data.py"
  - "api_football_*.py"
  - "publish_api_football_data.py"
  - "decision_history.py"
  - ".github/workflows/collect-bbs-data.yml"
  - ".github/workflows/collect-api-football-data.yml"
  - "scripts/compact_bbs_match_observations.py"
  - "scripts/cache_footprint.py"
  - "scripts/compress_shortlist_history.py"
  - "tests/test_bbs_*.py"
  - "tests/test_api_football*.py"
  - "tests/test_postponed_match_date.py"
  - "tests/test_result_dates.py"
  - "tests/test_cache_footprint.py"
  - "tests/test_decision_history.py"
---

# Results data, caches and decision history

- BBS (`bbs_data.py`, `bbs_integration.py`, `collect_bbs_data.py`, `publish_bbs_data.py`, `.github/workflows/collect-bbs-data.yml`): the fresh-results feed only. It adds verified domestic results football-data.co.uk has not published yet to the training history (`combined_training_history`), so it can change research and master probabilities between a matchday and that site's update. It also moves a football-data.co.uk row that carries a postponed match's original date to the day it was played (`played_later`; same domestic pair, season and verified score only; `evaluation/postponed_match_date/report.md`); in the four leagues BBS does not cover the stored FotMob kickoff verifies it instead (`result_dates.py`, 16 Dec 2026; a one-day difference is held; `fotmob_check.md` beside that report; `python result_dates.py` lists moved and held rows); never treat a repeated pairing alone as a duplicate, play-offs repeat them. The statistics adjustment was **retired 25 Nov 2026** (Paul): `bbs_statistics_model.py`, the `bbs_statistics_*` columns and options, `performance/bbs_statistics_forward.json` and the statistics, standings, player and coverage requests and observations were removed (it never applied to a fixture); the shot-feature gate keeps its thresholds in `shot_features.py`. Match observations are stored only when a match's state changes (`bbs_data.match_state`, `match_observation_needed`; compacted from 166,412 to 2,848 files by `scripts/compact_bbs_match_observations.py`). `bbs_team_aliases.json` stays: research, Süper Lig results and the pipeline read it for names. See `docs/bbs-data-integration.md`.
- European results (`ucl_training.py`, `europa_training.py`, `scripts/europa_research.py`): the only UCL and UEL training and grading results, always the score after 90 minutes. **One match never blocks the rest** (Paul, 22 Dec 2026; plan, Decisions, "European knockout rounds"). UCL (football-data.org): an unplayed match without team names (a knockout fixture before its draw) is skipped and counted in `fixtures_without_teams`; one that was played still rejects the download, and one more than six hours past its kick-off counts as overdue. A finished match may come back with a corrected kickoff (counted as `corrected_kickoffs`); other club names, another 90-minute score or a finished match that is gone stops the refresh and keeps the stored file, with both versions in the message (24 Dec 2026). The saved file keeps every match as received, so a new reader must skip the nameless ones. UEL (Cornerflick and Fixture Download, which both give the final score, extra time included): the league phase and first legs count when both agree; second legs, the final and any round name not recognised also need the FotMob collector's stored record of the same match (`ninety_minutes`: how it ended, and the goals up to minute 90, which must add up to the final score and be level over the tie if extra time was played). It is read only to confirm that score: no request, and no FotMob feature reaches a UEL rating. A match that fails is left out alone, with its reason in the snapshot's `current_audit.left_out`, the refresh job's summary, `league_availability.json` (`matches_left_out`) and `pipeline_health.json`; it never sets `training_refresh_warning`, which changes a pick's research review. A refresh is refused, and the last snapshot kept, only for a whole-source fault (wrong competition, a count that does not reconcile, or more than 3 matches and a tenth of the season on which the two sources disagree). Tests: `tests/test_european_knockouts.py` (invented knockouts through both loaders, grading and the CE3n refit).
- API-Football collector (`collect_api_football_data.py`, `api_football_data.py`, `.github/workflows/collect-api-football-data.yml`, three runs a day, published by `publish_api_football_data.py`): fixtures and results only (statistics stopped 3 Dec 2026; their code, the `statistics_enabled` switch, the committed statistics observations and responses retired 7 Dec 2026 in Phase 9 step 7, after proving nothing live read them: `evaluation/c6f_xg/statistics_retirement_proof.json`). Live training reads its committed match and quarantine observations through `api_football_integration.augment_history` (relegation play-off results) and its schedule observations through `supplement_fixtures`. A run whose only change is `collection_status.json` commits nothing (the log says "status only: not committed"; the job summary keeps the report; nothing reads the committed copy), so the committed status is the last run that published data (3 Dec 2026).
- `scripts/cache_footprint.py`: read-only inventory of every cache and data store (files, size on disk, tracked or local-only, weight in git history with `--git-history`); no network, never writes. Cache overlap audit of 3 Dec 2026 in `evaluation/cache_audit/` (report only); Paul's decisions were carried out in the cache clean-up of 3 Dec 2026 (plan, Decisions): The Odds API request caches (`.football_cache/oddsapi_*`, `closing_v1_*`, `fixtures.csv`) deleted and git-ignored (local runs still write them; counted as local-only), API-Football statistics stopped, `raw/shortlist_history` gzipped. C6X's API-Football input was retired in Phase 9 step 7 (7 Dec 2026). Deferred: the FotMob raw pages move to a backup outside the checkout once steps 7 and 8 settle which fields need renormalising.
- `decision_history.py`: each run's decision rows in `football_output_v2/raw/shortlist_history/`, written once as deterministic `conservative_decisions_<stamp>.csv.gz` since 3 Dec 2026 (fixed gzip header, mtime 0; the 140 earlier files converted by `scripts/compress_shortlist_history.py`, record in `evaluation/cache_audit/shortlist_history_compression.json`). `clv_report` and `scripts/previous_master_replay.py` read `.csv` and `.csv.gz` alike. Run manifests keep the hashes they recorded: `decision_history.verify` checks a recorded plain-`.csv` hash against the decompressed content and a recorded `.csv.gz` hash against the file, and `tests/test_decision_history.py` keeps the committed folder compressed and verified.
