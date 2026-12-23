---
paths:
  - "release_gate.py"
  - "evaluation_harness.py"
  - "evaluation_harness_config.json"
  - "evaluation_diagnostics.py"
  - "research_backtest.py"
  - "historical_benchmark.py"
  - "historical_benchmark_*.json"
  - "european_results.py"
  - "result_dates.py"
  - "evaluation/declarations/**"
  - "evaluation/*_ledger.json"
  - "evaluation/holdout_ledger_notes.md"
  - "scripts/gate_false_fail.py"
  - "scripts/research_no_loss_model.py"
  - "scripts/forward_holdout_count.py"
  - "tests/test_release_gate.py"
  - "tests/test_evaluation_*.py"
  - "tests/test_forward_holdout_2.py"
  - "tests/test_historical_benchmark.py"
  - "tests/test_research_backtest.py"
  - "tests/test_european_backtest.py"
  - "tests/test_*_declaration.py"
---

# Evaluation harness, release gate and holdouts

- `release_gate.py`: the release gate by version (Paul, 14 Dec 2026, from PR #326's gate false-fail study; `docs/release-gate.md`; versions in `evaluation_harness_config.json` `release_gates`, `current` `release-gate-v2.1`). v2, domestic only, on the Asian handicap no-loss events (the 25-line ladder at odds (1.20, 2.00], priced as `cagey-events-v1`): calibration pooled across the leagues in scope (slope 0.90-1.10 or closer to 1 than the baseline's; a band fails only when more than 5 points off AND Bonferroni-clear), per-league "clearly outside" slopes and clear bands as warnings only; v2.1 (Paul, 15 Dec 2026) changes only the slope: a candidate slope whose 95% interval is wider than 0.5 is "not assessable" and does not decide (calibration rests on the bands, and the report says so), a measurable one passes inside 0.90-1.10 or closer to 1 than the baseline's only when the baseline's is measurable too and the candidate's is within 0.80-1.25, log loss "no worse" (margin 0) for inclusion and simplifications, an improvement's development + validation gain clear of zero first (a `--release-gate CAND:BASE` locked run's `release_gate.json`, named with its sha256, checked before the holdout is read) then "no worse" on the holdout, the pick no-loss check (not overconfident), pick return reported only, every log-loss result with its power (smallest gain detectable at 80%). `release_gate.declared_gate`: no `release_gate` field is v1 (every declaration before 14 Dec 2026, judged by `holdout_verdict` exactly as before); later a declaration names the version in force on its date and is judged by that version's slope rule (`validate_declaration_v2`, `holdout_verdict_v2`; ledger entries record `release_gate` and `claim`). The harness keeps goal-margin distributions on calib rows only for the two candidates a v2 run names (`GATE_MARGINS`), so other runs are unchanged. PR #326's statistics live here and `scripts/gate_false_fail.py` imports them; `tests/test_release_gate.py` checks v2's decisions against PR #326's tables, stored per-repetition decisions and a recomputation (`evaluation/gate_false_fail/`).
- `evaluation_harness.py`, `research_backtest.py`, `historical_benchmark.py`: offline evaluation; `historical_benchmark.load_history` (the harness, the offline studies and the live C6 and CE3n fit builders) puts a postponed match on the day FotMob saw it played (`result_dates.py`), so it is locked or unlocked by its real date; a change to the harness fingerprints is noted in `evaluation/holdout_ledger_notes.md`; `european_results.py`: cached UCL/UEL results for the harness.
- **Out-of-date Pinnacle prices (Paul, 23 Dec 2026; new work only):** football-data.co.uk's Pinnacle odds are out of date from 23 July 2025, so all of validation is priced with them (audit PR #389, `evaluation/pinnacle_stale_prices/report.md`). A new study never uses Pinnacle's closing prices from those files (`PSCH`, `PC>2.5`, `PCAHH` and the like) for any match from 23 July 2025 on, whatever the month: it uses Bet365's closing prices. It may use Pinnacle's early prices from that period (`PSH`, `P>2.5`, `PAHH` and the like, which the harness prices validation with), but it must say so and also show the result with Bet365's prices. Never change a released test, declared rule, release gate or holdout because of this.
- Forward holdout 2 (Paul, 1 Dec 2026): every priced match of the eight leagues kicking off from 2 Dec 2026 (`evaluation_harness_config.json` `forward_holdout_2`, `eight-leagues-from-2026-12-02-v1`), with its own ledger `evaluation/forward_holdout_2_ledger.json` (empty). Locked: a plain run labels its matches `holdout` (`locked_in_plain_runs`), so development, validation and diagnostic runs never train on or score them; only a declaration naming it (`holdout_period`) scores it, once per candidate (`evaluation_harness.forward_periods`, `forward_run_config`). The first forward holdout is unchanged and locked; its end is capped at 2 Dec 2026. Don't run a declaration on it; research candidates were reopened for Phase 9 step 7 on 3 Dec 2026 (C6F-xG, not declared) and for Phase 10, "FotMob full feature set", on 7 Dec 2026 (development, validation once; a holdout only with a declaration Paul approves; plan Phase 10).
- `evaluation_diagnostics.py`: the standing diagnostics a locked harness run writes (`diagnostics.json`; saved report in `evaluation/diagnostics/`): research baselines C0 and DC, de-vigged quote references QPROP and QPOW, the disagreement test (p ∝ M^a · R^b), fixed segments for the gap to M and return by odds band. Reporting only; definitions fixed 15 Nov 2026 (`docs/plan.md`, "How each change is judged"). C0, DC, QPROP and QPOW are yardsticks, never declared candidates. C6S2 (live until A2 on 15 Dec 2026) is a comparison baseline (`evaluation_harness.COMPARISON_BASELINES`, refused in v1 declarations; since 15 Dec 2026 the harness also computes it, with A2 (PR #325), as `NO_LOSS_CANDIDATES` (`--no-loss-candidates`, a grid plus a frozen AH no-loss step that the release gate's events apply), nameable only in a release-gate-v2-family declaration; A2 against C6S2 as an improvement stopped at development + validation, gain not clear of zero, `evaluation/a2_release_gate/`; frozen live parameters scored by `scripts/research_no_loss_model.comparison_c6s2` and `comparison_c6s2_ah`, development and validation only) reported beside the declared baseline, which stays C6.
