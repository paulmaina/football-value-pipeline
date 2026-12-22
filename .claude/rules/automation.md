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
---

# Activity log and how runs land on main

- `model_activity.py`: the append-only model activity log (`football_output_v2/model_activity/activity_log.jsonl`): releases, C6/CE3n refits, stale-fit warnings, rollback checks, switch changes and master fallbacks, written by the refit workflow, forecast runs and the review; shown on the performance workbook's Technical sheet. Never edit or remove a line; `python model_activity.py backfill` is idempotent.
- `forecast_push.py`: how a forecast run lands on main (15 Dec 2026). `publish_scheduled_forecasts.publish` pushes through `land`: a lost race rebases the run's commits onto the latest main, whole files and no text merge, and pushes again with a backoff for up to 10 minutes (append-only logs keep both sides' lines, a report both rewrote keeps the run's, the snapshot's `git_commit_sha` follows the rebased commit); `Overlap` (main changed training data, forecasts or a snapshot the run also changed) generates the forecast again. The run summary names the workflow it raced with from `WORKFLOW_COMMITS`: a new workflow that commits to main adds its commit subject there. Tests: `tests/test_forecast_push.py`. The performance review (`publish_performance.py`) lands the same way since 20 Dec 2026, when three 16-minute reviews in a row lost the race to the closing collector and the run failed; an `Overlap` reviews again on the new head. Tests: `tests/test_publish_performance.py` (`PushRaceTests`).
