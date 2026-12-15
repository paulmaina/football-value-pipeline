# Release gate

The release gate decides whether a candidate model may replace, simplify or join what is live. It has a version id.
A declaration states the version it is judged under, and that version decides it. Old versions stay in the code and
config, so every past declaration, ledger entry and verdict can still be read and reproduced. Nothing already
declared or scored is ever judged again under a newer version.

| Version | Decided | Applies to | Where |
| --- | --- | --- | --- |
| `release-gate-v1` | 11 Nov 2026 (calibration v2), with the later rules v3 (12 Nov) and `cagey-events-v1` (12–13 Nov) | Every declaration made before 14 Dec 2026, and the Championship's inclusion gate `championship-ah-no-loss-v1` (scored once on 14 Dec 2026: failed) | `docs/plan.md`, "Release gate"; `evaluation_harness.holdout_verdict` |
| `release-gate-v2` | Paul, 14 Dec 2026, from the gate false-fail study (PR #326) | Declarations made on 14 Dec 2026 (none outside the tests) | Below; `release_gate.py`, `evaluation_harness.holdout_verdict_v2` |
| `release-gate-v2.1` | Paul, 14–15 Dec 2026: v2's slope rule fixed where the slope cannot be measured | Every declaration made from 15 Dec 2026 | Below; the same code, with its own slope rule |

Every version is in `evaluation_harness_config.json`, `release_gates`, with `current` set to `release-gate-v2.1`. The
thresholds of v2 and v2.1 there must equal PR #326's (`release_gate.PR326`), and v2.1's slope fix must equal Paul's
decision (`release_gate.V21_SLOPE`); `release_gate.gate` refuses the config if they don't.

## Which version judges a declaration

`release_gate.declared_gate` decides, using the declaration's `release_gate` field and the date in `declared_at`. The
version in force on that date is the latest whose `applies_from` is on or before it, and the declaration must name
exactly that version:

- No `release_gate` field: a v1 declaration. This covers every declaration in `evaluation/declarations/`.
  `evaluation_harness.validate_declaration` and `holdout_verdict` read it exactly as before, and the existing tests
  pin their hashes and verdicts.
- Declared on 2026-12-14: it must name `"release_gate": "release-gate-v2"`, and it is judged under v2.
- Declared from 2026-12-15: it must name `"release_gate": "release-gate-v2.1"`.
- Anything else is refused: a missing field after 13 Dec, a version not in force on the date, or a `declared_at`
  that isn't a date. A declaration made before 14 Dec that names a later version would be judging a past decision
  again.

The verdict uses the slope rule of the version the declaration names, so a v2 declaration stays judged as v2.

## release-gate-v2 and release-gate-v2.1

v2.1 is v2 with one change, the slope rule (part (a) below). Everything else (events, bands, log loss, claims, picks,
power, sample minimum) is identical.

### Scope and events

The gate covers domestic leagues only. Its calibration and pick checks read the Asian handicap no-loss events, which
need prices. No historical European prices exist, so a UCL or UEL declaration is refused under v2. Judging European
candidates is Paul's decision when one is needed.

The events are the Championship gate's, applied to any pair of forecasts:

- Each scored match, both sides.
- Every line of the 25-line ladder from −3.00 to +3.00 whose price is in the odds window (1.20, 2.00].
- Prices as in `cagey-events-v1`: the main line at the period bookmaker's real quote (Pinnacle up to 15 Jan 2026,
  Bet365 after that), and every other line at M's fair odds divided by 1 + that bookmaker's average main-line
  margin.
- The outcome is y = side margin ≥ −floor(line).

A forecast's no-loss probability for an event is read from its own goal-margin distribution. The harness keeps that
distribution on each calibration row, but only for the two candidates a v2 run names (`GATE_MARGINS`). A run that
doesn't name them is byte for byte as before.

### The decision

A candidate passes when all of the following hold.

**(a) Calibration, pooled across every league in scope.**

- The slope, release-gate-v2.1. The slope is the logistic calibration slope on the no-loss events; its 95% interval
  comes from the sandwich standard error clustered by match.
  - If the candidate's interval is wider than 0.5, the slope is **not assessable** and does not decide. Calibration
    then rests on the band rule, and the report says so: `slope_status` "not assessable" and a line in `notes`.
  - Otherwise it passes when it is between 0.90 and 1.10.
  - It also passes when it is closer to 1.0 than the baseline's slope on the same events, but only if the baseline's
    slope is measurable too (interval at most 0.5 wide) and the candidate's slope is between 0.80 and 1.25.
- The slope, release-gate-v2 (declarations of 14 Dec 2026 only): between 0.90 and 1.10, or closer to 1.0 than the
  baseline's slope on the same events, whatever the intervals.
- No band fails. A band is a line band (floor of the line) × a probability tenth with at least 30 distinct matches.
  It fails only if it is more than 5 percentage points from its observed rate AND statistically clear:
  |gap| / sqrt(p(1−p)/n) is above the two-sided normal quantile for 0.05 divided by the number of bands checked
  (Bonferroni). Here n is the number of distinct match-sides in the band.

**(c) Log loss on the primary metric (AH all lines).** The figure is baseline minus candidate. Whole calendar weeks
are resampled (2,000 samples, seed 136; the same bootstrap as `paired()`), giving a 95% interval.

- **League inclusion** and **simplifications** need "no worse": the interval is not entirely below zero. The
  non-inferiority margin is 0, as in PR #326's rule L1.
- **Improvements** need two steps. First, the development + validation gain must be clear of zero. That comes from
  one locked run's `release_gate.json`, which the declaration names together with its sha256. Then the holdout must
  show "no worse". `validate_declaration` checks the first step before any holdout match is read: an improvement
  without that evidence is refused, so its holdout is never scored.

**(d) Picks are not overconfident.** Each match gets one pick: the bettable event with the highest candidate no-loss
probability (ties go to the higher price). The week-resampled 95% interval of observed minus predicted no-loss rate on
those picks must not lie entirely below zero.

**Sample minimum (unchanged):** 300 fixtures and 6 weeks. The figures are in `benchmark_promotion_rules.json`,
`promotion_review_gates`.

### Reported, never gating

**(b) Per-league calibration warnings.** For each league in scope the report says whether:

- the slope is clearly outside 0.90–1.10 (its 95% interval, with the sandwich standard error clustered by match,
  lies entirely outside); the interval's width is reported too, and under v2.1 a league slope wider than 0.5 is not
  assessable;
- any band is statistically clear (the band test above, on that league's events only).

**(e) Pick return.** The flat-stake return at the event price on the same picks, with its interval.

**Power.** Every log-loss result is reported with its power: the smallest true gain the test would detect with 80%
power at a one-sided 2.5% level, which is (1.960 + 0.842) × the resampled standard error. On holdouts of 300–640
fixtures that is about 0.0024–0.0052 (PR #326). Real gains so far have been +0.0007 to +0.0010, so a "no worse"
holdout result says the candidate is not clearly worse. It does not say the candidate is better.

### Running it

- **Development and validation:** run
  `python evaluation_harness.py --output <dir> --release-gate CANDIDATE:BASELINE`. This is a locked run only (no
  holdout match is read). It writes `release_gate.json` under the current version (v2.1) for development,
  validation and the two pooled, with
  `improvement_evidence.gain_clear_of_zero` from the pooled scope. Add `--cagey-candidates`,
  `--feature-candidates` or `--no-loss-candidates` when the candidate (or baseline) is one of those.
- **Research no-loss candidates** (`evaluation_harness.NO_LOSS_CANDIDATES`, 15 Dec 2026): C6S2 (the live domestic
  research model until 15 Dec 2026, frozen) and A2 (PR #325; released directly that day, without a declaration). Each is a grid plus a frozen AH no-loss calibration step per family and
  C6S2 group. The gate's log loss (c) reads the grid. Calibration (a), the warnings (b) and picks (d) read the no-loss
  after the step (`gate_no_loss` on the calib rows). C6S2 may be named only in a v2-family declaration; a v1
  declaration never names it.
- **Holdout:** use a declaration with these fields: `candidate`, `baseline`, `primary_metric` ("AH all"),
  `draw_sensitive_lines` (as in the config), `release_gate` (the version in force: "release-gate-v2.1" from 15 Dec 2026), `claim` ("inclusion",
  "simplification" or "improvement"), `declared_by` and `declared_at`.
  - An improvement also needs `development_validation_evidence`: {"path", "sha256"}, a `release_gate.json` made
    under the same version.
  - A forward holdout also needs `holdout_period`.
  - The declaration states no `calibration_tolerance` and no `deciding_criterion`, because the gate decides both;
    stating either is refused.
- `evaluation_harness.py --declaration <file>` then scores the holdout once (the ledgers still refuse a second
  run of a candidate). The verdict's `gate` holds the full report. The ledger entry records `release_gate` and
  `claim`.

### Evidence for release-gate-v2 (PR #326, `evaluation/gate_false_fail/`)

All figures are from the same simulated seasons as sections 1–4 of the study. They are computed by `release_gate.py`,
the code the harness runs, and are in `report.md` section 5 and `adopted_release_gate_v2.json`. The per-repetition
decisions are in `adopted_decisions.npz`. `tests/test_release_gate.py` checks four things:

- those decisions reproduce both tables;
- v2's decision on every repetition equals pooled slope AND bands AND no worse AND picks;
- `release_gate` recomputes the stored Championship draws;
- `release_gate` recomputes every Pinnacle cell from `fixture_pinnacle.json.gz`.

**A perfectly calibrated model, development matches, 1,000 seasons per scope.** Each figure is the share of seasons in
which the gate fails it (inclusion or simplification claim):

| Truth (baseline) | Each league alone | Championship | Eight leagues pooled |
| --- | --- | --- | --- |
| Cagey-shaped, D_pow2 (D) | 7.9–11.2% | 8.9% | 6.9% |
| Research-shaped, C6 (C) | 12.3–19.4% | 12.3% | 10.5% |

The old gate (G0) failed the same perfect model in 99–100% of seasons per league. The main causes of the remaining
failures:

- Bands: 3–9%. This is Bonferroni's 5% per scope, slightly higher because events in a band are nested.
- The slope, for the research-shaped model in a single league: 2–13%.
- Picks: 2–4%.
- "No worse": at most 1%.

An improvement's precondition (a development gain clear of zero) fails a model with a real but small gain in 30–93% of
seasons. That is the power problem PR #326 measured.

**Known-bad models** (all forecasts tempered too sharp, t 1.25, or too flat, t 0.8). The figure is the share of seasons
in which the gate wrongly passes them:

- each league alone: 2–23% (too sharp) and 7–26% (too flat);
- eight leagues pooled: 0.0–0.1%.

A single league's matches are too few to separate a moderately miscalibrated model from a good one. Pooled, the gate
separates them.

**Pinnacle's margin-free probabilities on its quoted lines:**

- Eight leagues pooled: v2 passes Pinnacle in both periods, against C6 and against M.
- Single leagues (nine leagues × two periods): it passes 14 of 18 cells against C6 and 10 of 18 against M.
- Most failures are the slope. On a quoted main line the price is close to 50/50, so the slope is poorly identified
  (single-league slopes run from −1.78 to 2.77).
- The relative-slope rule helps when the baseline's slope on the same events is even further from 1. C6's slope on
  quoted lines is near zero (no discrimination at a balanced line), so against C6 that rule is lenient there.
- One cell fails "no worse": EPL development against M, −0.0003 (−0.0006 to −0.0000).

**Power.** The smallest gain the gate would detect with 80% power is reported beside every result. On Pinnacle's views
it is 0.0002–0.0020 against M and 0.007–0.053 against C6. On holdouts of 300–640 fixtures it is 0.0024–0.0052
(PR #326, section 3).

### Evidence for release-gate-v2.1 (`evaluation/gate_false_fail/`, report section 6)

v2.1 was computed on the same simulated seasons and the same Pinnacle views as v2, by the same code. The results are in
`adopted_release_gate_v2_1.json`, and each repetition's decisions in `adopted_decisions.npz`.

**Why v2 needed the fix.** On Pinnacle's quoted lines (one balanced main line per match), the slope can't be measured.
Pinnacle's slope intervals are 1.22–9.75 wide, and C6's on the same events are 0.25–2.23. Under v2, Pinnacle's
Bundesliga development slope of 2.11 (interval 3.98 wide) passed only because C6's −0.13 (0.81 wide) was even further
from 1. Under v2.1 that slope is "not assessable", and the bands decide the case (they pass).

**What changed on PR #326's data.** Exactly three figures change; every other one is identical. They are pinned in
`tests/test_release_gate.py`, `test_v21_differs_from_v2_in_exactly_three_figures`.

| Figure (1,000 seasons) | v2 | v2.1 | Cause |
| --- | --- | --- | --- |
| Perfect model, research-shaped, Bundesliga alone: fails | 19.4% | 19.9% | 5 seasons whose slope lies outside 0.80–1.25 no longer pass by being closer to 1 than the baseline's |
| Perfect model, research-shaped, Eredivisie alone: fails | 17.8% | 17.9% | The same, 1 season |
| Too-flat research model (t 0.8), PrimeiraLiga alone: passes (a miss) | 21.5% | 21.8% | In 5 seasons its slope interval is wider than 0.5. v2's slope failed it there; under v2.1 the slope doesn't decide, and 3 of those seasons pass the bands, log loss and picks |

- **Unchanged:** every other perfect-model and known-bad-model figure, including all pooled ones (6.9% and 10.5% for
  the perfect model; 0.0–0.1% for the bad models).
- **The 3-season breach is accepted** (Paul, 15 Dec 2026). Any rule in which an unmeasurable slope does not decide
  passes these seasons. Letting a not-assessable slope still fail when its interval lies entirely outside 0.90–1.10
  changes nothing here, because those intervals overlap the band.
- **The ladder slope is measurable.** No perfect-model slope on the no-loss ladder was ever "not assessable".
- **Pinnacle's quoted-line view under v2.1:** every slope is "not assessable".
  - Pooled: passes in both periods against C6 and against M, as under v2.
  - Single leagues: 18 of 18 against C6 (v2: 14) and 17 of 18 against M (v2: 10).
  - The remaining failure is EPL development against M, on "no worse" log loss: −0.0003 (−0.0006 to −0.0000).

## release-gate-v1

`docs/plan.md`, "Release gate", describes v1 as it was applied:

- the declaration's calibration rule: v2, v3 or `cagey-events-v1`;
- its deciding criterion: log-loss superiority if none is named, otherwise calibration, or calibration and point
  estimates;
- the sample minimum, applied by `evaluation_harness.holdout_verdict`;
- for the Championship's inclusion, `championship-ah-no-loss-v1` (`championship_config.json`).

No declaration has been made under v2 or v2.1 yet. The first claim prepared, A2 against C6S2 as an improvement
(15 Dec 2026), stopped before a declaration: its development + validation gain was not clear of zero
(`evaluation/a2_release_gate/`). Every ledger entry and verdict so far was made under v1 and stands as recorded. That includes C6, D, CE3n, C8,
D_pow2, C9, C6-NL0 and C6S2 on their holdouts, and the Championship's failed gate.
