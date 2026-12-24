# Background league training refresh

`Refresh league training data` is a separate GitHub Actions workflow. It refreshes every league in [`league_registry.py`](league-registry.md) whose refresh method needs no API key, without running forecasts or consuming odds API credits. Leagues are not listed in the workflow: a new registry entry with an existing refresh method is picked up automatically.

- football-data.co.uk leagues (refresh method `football-data.co.uk`): the current season every four hours at 03:17, 07:17, 11:17, 15:17, 19:17 and 23:17 EAT (GitHub may delay scheduled jobs).
- Each league's registry `history_seasons` window (six for the domestic leagues): automatically when the refresh code, registry or workflow is merged, or manually via Actions → Refresh league training data → Run workflow → full_history.
- UEFA Europa League (refresh method `europa-reconciled`): the reconciled Cornerflick / Fixture Download / UEFA snapshot on the same schedule. Its refreshed `.football_cache/europa/training.json` and `sources/` files are committed to main like the domestic CSVs. A source disagreement keeps the prior snapshot and fails the job; the pipeline still refuses a snapshot older than 24 hours.
- UCL (refresh method `football-data.org`) needs `FOOTBALL_DATA_API_KEY`, so it keeps its own `Refresh UCL training data` workflow.

Each method publishes its own commit, so a failed Europa reconciliation never blocks domestic data; the job fails visibly afterwards. Each domestic league's file is saved on its own too (24 Dec 2026): the job saves every league it can, then fails for the others.

**The start of a season.** football-data.co.uk has no file for a new season until a league has played. Until three days after a league's first kickoff (from the stored FotMob fixture list, or last season's first match day a year on while there is no list) a missing file is normal: the run page says when the first match is, and the job stays green. After that a missing file is reported and the job fails, with the other leagues saved.

**The Europa League's new season.** Fixture Download has a separate address for each season, and it is never guessed. Each summer, once the site has the new season, add its address to `FIXTURE_DOWNLOAD` in `europa_training.py`. Until then the last snapshot stays, and the run page names the missing address and the date of the first match. The job is green until three days after that match, and fails from then on.

Validated CSVs are published to the existing `.football_cache` paths. A machine-readable audit at `docs/training_refresh_status.json` records each source URL, content hash, match count, newest completed result, download time and additions/corrections. The Actions run summary displays those dates. A successful request or recent check time does NOT mean the source has published recent results.

Downloads run in a small bounded pool. Invalid schemas, bad scores/dates, duplicate matches, wrong divisions, empty results and removals of previously recorded completed fixtures reject that league's file; its last saved copy stays. Score corrections to existing fixtures are permitted and counted, and so are corrected dates: the same home and away clubs still have one finished match with the same score, on another day. A rejected file fails the Actions job, once the other leagues are saved. Publishing rechecks against the latest main branch and retries a concurrent push without force-pushing or merging CSV contents. All refreshed files and the status record publish as a single commit. No model settings, forecasts, archives or result reports are edited.

## Local use

The cloud job cannot update a Windows working folder directly. Before your usual prediction run:

```powershell
git pull --rebase origin main
py football_value_pipeline_v2_standalone.py --leagues EPL LaLiga Bundesliga SerieA Ligue1 UCL UEL Eredivisie PrimeiraLiga SuperLig --additional-odds-coverage all --no-legacy-comparison --research-free-sources
```

Training is refitted when the prediction command runs; the background job only refreshes inputs. The pipeline's existing four-hour cache TTL and stale-cache fallback are unchanged. Check training diagnostics after refitting to confirm which match dates the models actually used. If you have locally changed tracked cache files, commit your intended local work before pulling and resolve any reported conflicts explicitly.

For a training-only download locally, without odds calls:

```powershell
py refresh_training_data.py --full-history
py refresh_training_data.py --method football-data.co.uk --seasons-back 1
```

This validates each downloaded file before writing it; publishing the good files in one commit is a Git workflow property, while local replacement is atomic per file. Upstream removals and team-name corrections fail closed and require review: if the site is right, delete that league's file on main and refresh again, as the message says. The first version deliberately does not merge a second provider, invent missing results, regenerate predictions, or claim completeness from a latest-date check.

UCL now has a separate four-hour validated current-season refresh. See [daily evidence](daily-evidence.md) for its schedule/finished-match comparison, cache provenance, model/source freshness distinction and report integration. The scheduled forecast job also commits the training files of every registry league that it refreshed while generating forecasts.


## Prediction history window

The normal prediction command now reads six domestic seasons by default, including the current season. `--domestic-seasons-back 6` controls this window; use `--domestic-seasons-back 4` to reproduce the prior domestic window. UCL defaults to four seasons; this change makes no additional UCL provider requests. An explicit `--seasons-back N` still overrides both competitions as before; `--domestic-seasons-back` takes precedence for domestic leagues. Programmatic pipeline callers that omit the domestic override retain their existing shared window.

Original CSV statistics columns are retained, with their provider definitions. Loading more score history does not automatically make those columns BBS predictor features. Additional seasons do not establish improved accuracy; historical evaluations remain retrospective.
