---
paths:
  - "model_activity.py"
  - "forecast_push.py"
  - "publish_scheduled_forecasts.py"
  - "publish_performance.py"
  - ".github/workflows/scheduled-forecasts.yml"
  - ".github/workflows/forward-performance.yml"
  - "tests/test_model_activity.py"
  - "tests/test_forecast_push.py"
  - "tests/test_publish_performance.py"
  - "tests/test_publish_scheduled_forecasts.py"
  - "tests/test_forecast_run_faults.py"
---

# Activity log and how runs land on main

- `model_activity.py`: the append-only model activity log (`football_output_v2/model_activity/activity_log.jsonl`): releases, C6/CE3n refits, stale-fit warnings, rollback checks, switch changes and master fallbacks, written by the refit workflow, forecast runs and the review; shown on the performance workbook's Technical sheet. Never edit or remove a line; `python model_activity.py backfill` is idempotent.
- `forecast_push.py`: how a forecast run lands on main (15 Dec 2026). `publish_scheduled_forecasts.publish` pushes through `land`: a lost race rebases the run's commits onto the latest main, whole files and no text merge, and pushes again with a backoff for up to 10 minutes (append-only logs keep both sides' lines, a report both rewrote keeps the run's, the snapshot's `git_commit_sha` follows the rebased commit); `Overlap` (main changed training data, forecasts or a snapshot the run also changed) generates the forecast again. The run summary names the workflow it raced with from `WORKFLOW_COMMITS`: a new workflow that commits to main adds its commit subject there. Tests: `tests/test_forecast_push.py`. The performance review (`publish_performance.py`) lands the same way since 20 Dec 2026, when three 16-minute reviews in a row lost the race to the closing collector and the run failed; an `Overlap` reviews again on the new head. Tests: `tests/test_publish_performance.py` (`PushRaceTests`).
- NO PRICES, OLDER RESEARCH MODEL, KEY MISSING (Paul, 24 Dec 2026; plan Decisions "The forecast run warns"): a forecast run in which no match has a price, a match was rated by the older research model (`research_model` "C6 fallback" or "A2 fallback") or an odds feed in use has no key publishes, opens its run summary with it and ends red, so GitHub emails it (`football_value_pipeline_v2_standalone.run_faults`, `publish_scheduled_forecasts.RUN_FAULTS`). Without a The Odds API key or the football-data.org key there is no forecast, and the run ends red instead of green. A match on the older model only because a club is new to its league this season (`research_no_loss_live.Features.new_clubs`: no league match last season, and no match of this season missing) is a line on the run page, never a red run (`new_club_note`). **A new way to lose picks or change a rating without a word belongs in `run_faults`.** Tests `tests/test_forecast_run_faults.py`.
