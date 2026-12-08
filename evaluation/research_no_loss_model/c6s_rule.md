# Phase 12 step B8: C6S, one combined domestic research model, specification and rule (fixed before any figure)

Source: docs/plan.md, Phase 12 Part B, step B8 (Paul, 8 Dec 2026), and Decisions, "C6S combined research model (8 Dec 2026)". This file was written, committed and pushed on 8 Dec 2026, before any C6S figure was computed. Nothing in it changes after a figure is seen. Offline only: nothing live reads any of it.

**Designed after B2's and B7's results; development and validation are not fresh evidence.** B2 (`report.md`) and B7 (`level_report.md`) had already reported, for both periods:
- C6's levels and slopes per line family;
- the gains, levels and slopes of C6-NL, C6F2xg, C6F2xg-NL, C6-NL0 and C6F2xg-NL0.

C6S was assembled from those results. C6-NL0's development and validation figures are B7's, unchanged and already known when this rule was written. The decisive test is the first forward holdout (below), scored once and only after Paul approves the declaration. This step replaces the single C6-NL0 forward-holdout test suggested after B7; C6-NL0 goes into the same declaration as the simple alternative.

## Models (eight domestic leagues)

| Name | Role | Probabilities |
| --- | --- | --- |
| **C6** | The live model (baseline) | The live domestic research model (research v5), exactly as in B1, B2 and B7. |
| **C6-NL0** | The simple alternative: levels only | Exactly B7's C6-NL0: `no-loss-calibration-level-v1` on C6. |
| **C6S** | The combined model | Defined below (`c6s-v1`). |

## C6S (`c6s-v1`)

### 1. Goal rates

- **Fresh fixtures.** Where both teams have fresh FotMob features (B1's staleness rule, exactly as C6F2xg uses it), per side: λ = (1 − w)·λ_C6 + w·λ_C6F2xg.
  - λ_C6 is the research goal rate C6 prices.
  - λ_C6F2xg is C6F2xg's adjusted rate, exactly as in B1/B2: walk-forward, coefficients frozen after development.
  - The blended rates are priced on C6's grid of the fixture's window, exactly as C6F2xg's rates are (`fotmob_phase10_candidates.candidate_rows`).
- **Other fixtures.** λ_C6, so the score grid is C6's exactly, and the row is flagged `c6_fallback`.
- **w** is one number in [0, 1], searched on the grid 0, 0.05, …, 1 and chosen per fold window:
  - **Fold origins:** the harness's 14-day fold origins, as in B1.
  - **Criterion:** at each origin, the w with the lowest mean no-loss log loss of the blended (uncalibrated) no-loss probabilities over the events of fresh fixtures that kicked off before min(origin, 1 Jul 2025). Ties go to the smaller w.
  - **Minimum:** fewer than 500 such events gives w = 0.
  - **Freeze:** from the first origin on or after 1 Jul 2025, w is frozen at its value on all development events.
  - C6F2xg's no-loss probabilities are already walk-forward forecasts, so the criterion never reads a fixture's own result through the rates.

### 2. No-loss calibration

The step is applied to the no-loss probability p = P(net ≥ 0) from the score grid above.

**Families:** B1's four.
- `ah_plus`: AH lines above 0.
- `ah_zero_minus`: AH 0 and minus lines.
- `dc`: 1X and X2.
- `win`: home and away wins.

**Form:** logit p′ = a_f + b_f · logit p, with p clipped to [1e−6, 1 − 1e−6].
- **Fitted slope b̂_f:** unpenalised logistic maximum likelihood (B1's `fit`) on the family's training events.
- **Win family:** uses the dc slope of the same group (b̂_win = b̂_dc), because it is too small for its own (2,810 development and 672 validation events). It keeps its own intercept.
- **Shrinkage:** b_f = 1 + k·(b̂_f − 1), then bounded to [0.85, 1.25].
- **Intercept a_f:** free. It is the logistic maximum-likelihood intercept with the slope fixed at b_f (offset b_f · logit p), refitted after the shrinkage and the bound.
- **Two groups, fitted separately:** fixtures forecast by the blend (fresh), and fixtures falling back to C6 (`c6_fallback`). Each group has its own a_f and b̂_f per family; k is shared.
- **Minimum:** at least 500 training events of the family within the group before any fit. Below that the family is the identity (a = 0, b = 1) in that group. For the win family, the slope comes from dc's fit (1 if dc is the identity in that group), and the intercept needs 500 win events.

**Training events at origin t:**
- Every event of the group whose fixture kicked off before min(t, 1 Jul 2025).
- Each priced with the blended rates at the window's w_t, so the step always maps the model as it stands at t.
- From the first origin on or after 1 Jul 2025: every development event, at the frozen w.

**k** is one number in [0, 1], searched on the grid 0, 0.05, …, 1. It is chosen out of sample:
- For each candidate k, every development event in a window before origin t has its walk-forward prediction: the calibration fitted at that event's own window origin, with that window's w, under this k.
- k_t is the k with the lowest mean no-loss log loss over those predictions, pooled over both groups.
- Ties go to the smaller k. Before any window had a non-identity fit, every k ties, so k = 0.
- **Freeze:** from the first origin on or after 1 Jul 2025, k is frozen at the value chosen over all development windows. a_f and b̂_f are frozen at their fit on all development events, at the frozen w and k.
- No validation event is ever fitted, chosen on or read by a fit before validation is scored.

### 3. Independence

- No odds field enters: w, k, a_f and b_f read only the model's own probabilities, the bet's family and the outcome.
- The odds-independence test must pass. The bet's price decides only which bets are events, as in B1.
- A test pins the form:
  - shrinkage and bounds;
  - the win family on the dc slope;
  - separate groups;
  - identity under 500 events;
  - k = 0 gives slope 1 in every family (a level-only step per group).

**Recorded per window:** w, k, and per group and family a_f, b̂_f, b_f and the event counts.

## Events and measures

- **Events:** B2's, unchanged. The same fixtures, bets ((1.20, 2.00] on step A3's support ladder), prices, outcomes and periods (development 1 Aug 2023 – 30 Jun 2025, validation 1 Jul 2025 – 15 Jan 2026), and the same pairing: an event counts for all three models.
- **Reported for C6-NL0 and C6S against C6, per period:**
  - no-loss log loss and Brier score: C6 minus the model, whole calendar weeks resampled (2,000 samples, seed 136), 95% intervals;
  - per line family: level (mean forecast minus observed rate) and slope (B2's `slope`: logistic fit of the outcome on logit p′ over the family's events);
  - AH all lines (C6's grid against C6S's blended grid; C6-NL0's grid is C6's);
  - per league;
  - for C6S: w and k per window, and the share of fixtures and events on the blend against the C6 fallback.

## Forward-holdout eligibility (fixed now)

A model is declared on the first forward holdout (`eight-leagues-from-2026-10-11-v1`) only if all three hold:

1. **Development:** C6 minus the model on no-loss log loss is positive, and its week-resampled 95% interval is clear of zero.
2. **Validation:** the point estimate of C6 minus the model on no-loss log loss is not negative.
3. **Level and slope, in both periods:**
   - every family's level is within 2 points of observed (|mean forecast − observed rate| ≤ 0.02);
   - no family's slope is more than 0.05 further from 1 than C6's on the same events: |b − 1| ≤ |b_C6 − 1| + 0.05.

If neither model qualifies: report and STOP. Order of work:
1. Development figures and verdicts first (`c6s_development.json`).
2. Validation computed once for both models (`c6s_validation.json`, `c6s_choice.json`, `c6s_report.md`).

There is no tuning after any figure and no second choice.

## The holdout test (for B8.3 and B8.4)

**One declaration, naming every eligible model** (C6S, C6-NL0 or both) against C6, on `eight-leagues-from-2026-10-11-v1`, written and pushed before any holdout row is read.

**Then STOP for Paul's approval before scoring.**

**Holdout events:**
- every match of the period's leagues and dates (its config: from 11 Oct 2026, end capped at 2 Dec 2026), with valid Bet365 prices in the cached football-data.co.uk files;
- the same bets, built as step A3's support builds a Bet365-priced match: real quotes for the wins and the main AH line, priced from M for the rest of the ladder and 1X/X2;
- the (1.20, 2.00] window.

The declaration states this set before scoring.

**A model passes if all three hold on the holdout events:**
1. C6 minus the model on no-loss log loss is not negative (point estimate). Intervals are reported at 1 − 0.05/n, Bonferroni over the n models declared.
2. Every family's level is within 2 points of observed.
3. No family's slope is more than 0.05 further from 1 than C6's.

The period's own sample minimum (its config: 300 fixtures over 6 weeks) applies. Below it the test is reported as not met.

**Outcome:**
- If both pass, C6S is preferred.
- If only C6-NL0 passes, C6-NL0 is the fallback.
- If neither passes, C6 stays.

Paul decides whether anything goes live. A release would replace C6's no-loss probabilities in the research shortlist only, with the existing research rollback form; the cagey tier and the master rules are unchanged.

**Frozen parameters, recorded in the declaration.** Before the holdout is read, every parameter is refitted once on development plus validation (events before 16 Jan 2026), by the same procedures with that end in place of 1 Jul 2025:
- **C6S:** w, k, and a_f and b_f per group and family;
- **C6-NL0:** a_f per family.

C6F2xg's own xG coefficients stay at their development fit, as in B1 and B7. On the holdout:
- C6 is walk-forward, as in the harness's forward runs;
- each model applies its frozen parameters;
- staleness is decided per fixture by B1's rule on the store without any match of the period after the fixture's kickoff.

Scored once and recorded in `evaluation/forward_holdout_ledger.json`. Then STOP with the result.

## Practical comparison: the research shortlist replayed with each model (B8.2)

Rule `local-research-no-loss-120-200-v1`, unchanged; only the research no-loss probability changes:
- **C6-NL0:** C6's settlement distribution, so its expected return and positive-return probability are C6's.
- **C6S:** its blended distribution, with the calibrated no-loss probability.

Each list is compared with C6's list on the same inputs.

**1. Saved live runs (Pinnacle's full ladder; main evidence for picks).**
- **Runs:** every saved v28 run under a local-research value rule from 14 Nov 2026 (research v5), rebuilt from its frozen inputs under the no-loss rule as step A3 does (`scripts/research_no_loss_compare.py`).
- **Domestic offers** take each model's probabilities:
  - C6's from the run's frozen research (`team_research_json`: goal rates and C6 fit);
  - C6S's blend from FotMob as collected before the run's clock (B2's live-parity method) and the C6F2xg development coefficients;
  - calibration at the development-plus-validation freeze above.
- **UCL/UEL offers** keep research v6 for all three.
- **Reported:** picks, the market mix (AH plus / AH 0 and minus / 1X-X2 / wins), average odds, overlap with the run's cagey tier (same fixture and market), and how many master picks would change (the master rebuilt from the run's frozen inputs with the replayed value list in place, its recorded switches unchanged; picks added and removed against C6's rebuild; a run that cannot be rebuilt is listed).
- **Outcomes deferred.** Every saved live run's fixtures lie inside the first forward holdout (from 11 Oct 2026) or forward holdout 2 (from 2 Dec 2026), both locked.
  - So the outcome figures on live runs (actual no-loss rate, win rate, return per bet) are not computed in B8.2. They come in B8.4, after the holdout score, and only for fixtures kicking off before 2 Dec 2026.
  - If no model is declared, they are not computed without Paul's say. Forward holdout 2 is never read here.

**2. Historical support setup (step A3, labelled as priced from M).**
- **Setup:** the locked master backtest's development and validation matches (where all three models exist), on step 2b's live-like ladder (real quotes for the wins and the main AH line, priced from M otherwise), one pick per match and market group by each model's no-loss ranking, 15 picks per kickoff day, plus the uncapped lists.
- **Parameters:** C6S and C6-NL0 at their walk-forward values (development) and the development freeze (validation), exactly as scored above.
- **Reported:** actual no-loss rate, strict win rate, return per bet (with week-resampled 95% intervals and differences against C6), average odds, market mix, share priced from M, overlap with the cagey tier, and master picks changed (Phase 11 step 2b's master backtest on the same ladder, the live master rule with the market ratio on, the value list's nominations from each model, cagey tier unchanged).

## Leakage checks (all zero), and no holdout read

As B2 and B7, plus:
- no w, k, a or b fit reading an event on or after 1 Jul 2025 before validation;
- no event from either forward holdout or the holdout in the development or validation figures;
- no outcome of a live-run fixture read in B8.2.

## Files

- **Code:**
  - `research_no_loss_calibration.py` (the shrunk, bounded step);
  - `scripts/research_no_loss_model.py --c6s` (development, then validation once);
  - the practical comparison script.
- **Outputs**, in `evaluation/research_no_loss_model/`:
  - `c6s_development.json`, `c6s_validation.json`, `c6s_choice.json`, `c6s_report.md`;
  - the practical comparison's files;
  - `c6s_frozen_parameters.json` (the development-plus-validation freeze).
