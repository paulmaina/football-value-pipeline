# Football value pipeline: notes for Claude

Read `docs/plan.md` first. It holds the current plan, the release rules and the decisions already made. It is about 670 KB, so search it by heading or name ("Phases", "Open items", "Decisions") rather than reading it whole.

## Working rules

- **No production change without evidence.** Predictions, probabilities and shortlist logic change only after a candidate passes the release gate, and only through a reviewed PR. The gate has a version id (`docs/release-gate.md`): declarations name the version in force on their date (`release-gate-v2` on 14 Dec 2026, `release-gate-v2.1` from 15 Dec 2026); `release-gate-v1` (`docs/plan.md`, "Release gate") stays only so past declarations, ledgers and verdicts read and reproduce, and nothing already declared is rescored. Reporting-only fixes may go in separate PRs.
- **The value shortlist's research model must stay independent of bookmaker odds.** Never feed odds, the published grid or market fits into it. Keep the odds-perturbation test passing.
- **The holdout (Eredivisie, Primeira Liga and Süper Lig, 16 Jan – 10 Oct 2026) is locked.** Don't run `evaluation_harness.py --declaration` or look at holdout scores while developing; each candidate can be scored once, and a frozen setup once per candidate. Develop on the development period; validation and retrospective periods have already been inspected.
- **The European holdout (UCL, 21 Jan 2025 – 12 Oct 2026) is locked the same way**, with its own ledger (`evaluation/european_holdout_ledger.json`). Don't run `--mode european --declaration`; develop on European development and validation (UEL only; see `docs/european-backtest.md`).
- **The first forward holdout (every priced match of the eight leagues from 11 Oct 2026, its end capped at 2 Dec 2026) is locked**, with its own ledger (`evaluation/forward_holdout_ledger.json`). C9, C6-NL0 and C6S2 were each scored on it once and are locked there; `evaluation/holdout_ledger.json` never records this period.
- **Forward holdout 2 (every priced match of the eight leagues from 2 Dec 2026) is locked**, with its own ledger (`evaluation/forward_holdout_2_ledger.json`, empty). Don't run a declaration on it: a holdout is scored only with a declaration Paul approves, once per candidate. Development, validation and diagnostic runs never train on or score its matches.
- **The cagey refit forward holdout (domestic matches from 10 Dec 2026, priced from live Pinnacle) is locked**, with its own ledger (`evaluation/cagey_refit_forward_holdout_ledger.json`, empty): nothing before a refit declaration reads it.
- **Out-of-date Pinnacle prices.** A new study never uses Pinnacle's closing prices from football-data.co.uk for matches from 23 July 2025 on; it uses Bet365's instead. Pinnacle's early prices from then on are allowed only if the study says so and also shows the result with Bet365's prices. Detail: [`.claude/rules/evaluation-and-gate.md`](.claude/rules/evaluation-and-gate.md).
- **Pre-kickoff data only.** Anything graded or replayed must have been known before the match (see `performance_tracking.lead_checked`).
- **Bets are placed at Pinnacle only** (`shortlist_quote_policy.json`). That is separate from where a model's probabilities come from.
- **A retirement removes its outputs and references in the same PR.** Retiring a list, experiment, model or collector deletes its code, its committed outputs (reports, folders, cache data, snapshot sidecars) and every reference in code, tests, workflows, READMEs, CLAUDE.md and `.claude/rules/`, and records the retirement in `docs/plan.md`; names that archived runs still need to verify stay on the allow-lists only. Nothing is left marked ARCHIVED. The monthly `repo-hygiene.yml` report (`scripts/repo_hygiene.py`, report only) lists what slipped through.
- Work on a branch and open a PR; don't push to `main`.
- **Tests never read "the latest" run.** A test that replays real archived runs names them by snapshot id (`tests/pinned_runs.py`: skipped locally if absent, a failure on CI), and heavy real-data replays are marked `@slow` (`tests/slow.py`), which CI runs in their own job beside the rest of the suite (`pipeline-self-test.yml`; coverage combined per system before the floors).
- **Generated data keeps its bytes (3 Dec 2026).** `.gitattributes` marks every committed generated path `-text` (`.football_cache`, `football_output_v2`, `fotmob_collector/data`, `evaluation`, the two live fit files and the two training refresh status files; a few narrower paths stay `text eol=lf`), so Windows and Linux checkouts hold the same bytes and recorded hashes verify on both. A new committed output location needs a rule (`tests/test_gitattributes.py` fails otherwise). Source code, tests and docs keep git's default handling. Writers that run on Windows and commit should write `\n` explicitly (`newline='\n'`, `lineterminator='\n'`), as text mode writes CRLF there.

- **History rewrite (25 Nov 2026).** Every commit before it has a new SHA. The commit SHAs written in grades, snapshot metadata, health files, ledgers, declarations, the model activity log and docs predate the rewrite and are left as written: resolve one through `docs/history-rewrite-2026-11-25-commit-map.txt` (old -> new) or the mirror backup (`K:\Betting Pipeline\backups\fvp-mirror-2026-11-25`). The SHAs the code resolves with git (historical benchmark dataset, model_activity refit backfill, one test) were updated.

## Useful commands

```bash
python -m pytest -q -n auto --dist loadfile tests          # full suite in parallel; -m "not slow" leaves out the heavy real-data replays (tests/slow.py)
python evaluation_harness.py --output /tmp/eval             # development + validation, 8 leagues
python evaluation_diagnostics.py --run /tmp/eval --output evaluation/diagnostics # standing diagnostics from that run
python evaluation_harness.py --mode live --output /tmp/live # replay frozen forecasts since 5 Nov 2026
python evaluation_harness.py --mode parity --output /tmp/parity # research model: harness vs live inputs and probabilities
python evaluation_harness.py --mode european --output /tmp/europe # UCL/UEL results only, locked; CE baseline
python performance_tracking.py review --api-key-source environment && python workflow_checks.py reports
python scripts/repo_hygiene.py                               # report-only hygiene list (monthly workflow posts it as an issue)
```
## Map

Each area's detail is in `.claude/rules/`. Claude Code loads a file there when its Read tool opens a matching file; opening one with a shell command (`cat`, `sed`, `head`) does not load it. So **before working on an area, read its rules file first.** The locks and "never" rules below apply everywhere and are repeated here on purpose.

- `football_value_pipeline_v2_standalone.py`: forecasting pipeline (Dixon-Coles, market blend, published grid).
- **Research model and value shortlist** (`team_research.py`, `profit_shortlist.py`, `research_*.py`): `.claude/rules/research-model.md`.
  - Rolling back is a switch in `research_config.json`, never reverting the release, so archived forecasts still replay. The live domestic model is A2, and its clean rollback is `research_model.domestic` "C6S2". Rolling back v5 or v6 is switching that scope to v4.
  - Don't change `research_view` alone while A2 is live: "C6" there only sends research_p_*, and the master's research no-loss and gap read from the same view, back to C6, while A2 still prices the value list's no-loss. `no_loss.domestic` "C6" turns A2 off.
  - The no-loss model never stops a forecast.
  - The harness's tested, holdout-free fits stay locked in `research_c6_fits.json` and `research_ce3n_fits.json`; the live fits differ by design.
- **Cagey tier, the market view** (`price_edge_cagey_shortlist.py`, `narrow_margin.py`, `cagey_market_basis.py`): `.claude/rules/cagey-tier.md`.
  - A correction is never applied to a grid it was not fitted on; D_pow2's correction is never applied to another grid.
  - Rolling back is setting the switch to "D", never reverting the release.
- **Master shortlist, Heads-up, dormant strong master** (`master_*.py`): `.claude/rules/master-shortlist.md`.
  - Up to 15 picks, fewer when fewer qualify, never filled from other markets, nor below 0.75 market no-loss (22 Dec 2026).
  - The master's picks, ranks, tiers, labels and grading never read the Heads-up (the price-drift skip, off since 22 Dec 2026, read the price movement it freezes). The Lucky_Picks draw does read it: `xi_value` and `referee` in a pick's favour raise its weight. A fact that clears its bar is a candidate rule through the release gate, never applied automatically.
  - The Champions League, Europa League and Championship play-off finals are on no list (`finals.py`); no other match may leave one.
  - The skipped-picks report never counts a bet the master picked in any run. `master_strong_check.py` is locked and never reads the holdout.
- **Lucky_Picks** (`lucky_*.py`): `.claude/rules/lucky-picks.md`.
  - Drawn from the master shortlist only, never topped up from the cagey tier or research list. A price move against a pick no longer keeps it out (22 Dec 2026); it stays recorded.
  - Once a set is locked, an invalid pick is flagged and never replaced. Research never moves the score. The all-history table never triggers the plus-line review.
- **Reports, workbooks, grading and alerts** (`performance_*.py`, `readable_views.py`, `workflow_checks.py`, `pipeline_health.py`): `.claude/rules/reports-and-grading.md`.
  - The repository is public: the committed workbook never holds a placed bet, and no published file, log or PR says anything the private `.football_bets/` folder holds (`bet_ledger.py`, `treble_ledger.py`). Never open or print that folder; test with invented bets in a temporary one.
  - In the performance workbook and the CLV scoreboard, a locked-holdout pick never shows its own closing-line value and counts in aggregates only. The graded pick files, such as `master_shortlist_picks.csv`, do hold it per pick. A missing close is said, never modelled.
  - The lost-pick alarms (`lost_pick_alarms.py`) show totals only, and a saved check is never recomputed. A selection-rule change never restarts their counts; a change to the no-loss rating always does.
  - When Paul says "add to my schedule" or "mark done", edit `schedule.json` (a `done` day marks it done) on a branch with a PR; it is public, so never a stake, balance or score.
  - The one-time reviews (`one_time_reviews.py`) and the price alarm (`price_alarm.py`) show totals only. Each verdict is judged once and saved, never recomputed; until then the reports show progress only, never "firing" or "due". Their sizes and lines are never tuned on live results.
- **FotMob collector and features** (`fotmob_collector/`, `fotmob_*.py`): `.claude/rules/fotmob.md`.
  - Keep the robots.txt check on and never call `/api/*`. Fetch matches from `/match/<id>`; accept a page only when its match ID is the one requested, and identify competitions by number, never by name.
  - An unchanged finished match is never rewritten and a failed re-fetch never replaces a record. The alias file is merged into main's, never copied.
  - The forecast-run refresh never fails and never disturbs the forecast's push. History missing a current-only field is information, never a failure.
  - Domestic research_p_* read FotMob xG: they come from C6S2's grid since 9 Dec 2026 and from A2's since 15 Dec 2026 (`team_research.view_columns`, `research_no_loss_live.py`; without fresh features, from C6's rates). c6_research_p_* never read FotMob features, nor do UCL/UEL research_p_* (CE3n).
  - F-dominance is a separate follow-up, never added to Phase 10 step 4's results.
- **Odds providers and line history** (`odds_provider.py`, `line_history.py`): `.claude/rules/odds-and-line-history.md`.
  - The line history never requests from The Odds API. Pinnacle child specials (`parent_id` set) are never fixtures.
  - Segunda and Serie B are recorded only (23 Dec 2026): no forecast, list, pick or grade. Never open their prices (`football_output_v2/line_history/record_only/`), nor any result of theirs after 30 June 2025, before the check in `evaluation/segunda_serie_b_prices/rule.md` is due and Paul asks for it.
- **Results data, caches, decision history** (`bbs_*.py`, `api_football_*.py`, `decision_history.py`): `.claude/rules/results-data.md`.
  - Never treat a repeated pairing alone as a duplicate: play-offs repeat them. `scripts/cache_footprint.py` never writes.
- **Championship** (`championship_*`, `league_shortlists.py`): `.claude/rules/championship.md`.
- **Activity log and how runs land on main** (`model_activity.py`, `forecast_push.py`): `.claude/rules/automation.md`.
  - The model activity log is append-only: never edit or remove a line.
- **Evaluation harness, release gate, holdouts, diagnostics** (`evaluation_harness.py`, `release_gate.py`, `evaluation_diagnostics.py`): `.claude/rules/evaluation-and-gate.md`.
  - C0, DC, QPROP and QPOW are yardsticks, never declared candidates.
- **Offline candidates and studies** (`research_rate_calibration.py`, `ah_blend.py`, most of `scripts/`): `.claude/rules/offline-studies.md`. Check it before proposing a candidate: it says what was already tried and how it scored.
  - `DixonColesModel`'s defaults (`l2` 0.08, `season_carry_over` 1.0) must not change. No C8 variant can be declared.
- `.football_cache/`: historical football-data.co.uk files (Pinnacle prices end 15 Jan 2026; Bet365 continues).
