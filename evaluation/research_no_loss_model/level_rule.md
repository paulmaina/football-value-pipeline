# Phase 12 step B7: level-only no-loss calibration (domestic), specification and choice rule (fixed before any figure)

docs/plan.md, Phase 12 Part B, step B7 (Paul, 8 Dec 2026). Written, committed and pushed on 8 Dec 2026, before any figure of the two variants below was computed. Nothing here changes after a figure is seen. Offline only; nothing live reads any of it.

**Designed after B2's results; neither period is fresh evidence.** B2 (`report.md`, `development.json`, `validation.json`) had already reported on these events, for both development and validation:
- C6's no-loss levels per line family. On validation C6 is low on AH 0 and minus lines (60.4% forecast against 65.3% observed) and on home and away wins (57.6% against 61.2%), but not on AH plus lines (68.3% against 68.4%).
- The slope-and-level step's overshoot on validation.

This step was chosen because of those figures. Its validation result is therefore not fresh evidence for it, and nor is its development result. If one variant qualifies, the first forward holdout (below) is the evidence, scored once and only after Paul approves the declaration.

## Variants (eight domestic leagues)

| Name | Probabilities |
| --- | --- |
| **C6** | The live domestic research model (research v5), exactly as in B1. Baseline. |
| **C6-NL0** | C6 plus the level step below. |
| **C6F2xg-NL0** | C6F2xg (exactly as in B1) plus the same level step, fitted on C6F2xg's own no-loss probabilities. A fixture without fresh features on both sides takes C6-NL0's probability, as B1's fallback does for C6F2xg-NL; the fits still read every C6F2xg event. |

### The level step (`no-loss-calibration-level-v1`)

- **Same as B1's `no-loss-calibration-v1`, except the slope is fixed at 1:** p' = σ(a_f + logit p), with p clipped to [1e−6, 1 − 1e−6] and one intercept a_f per line family.
- **Families**, as in B1:
  - `ah_plus`: AH lines above 0;
  - `ah_zero_minus`: AH 0 and minus lines;
  - `win`: home and away wins;
  - `dc`: 1X and X2.
- **Fit:** unpenalised logistic maximum likelihood of the intercept with logit p as an offset (slope 1), walk-forward on development exactly as B1:
  - the harness's 14-day fold origins;
  - only events of fixtures that kicked off before the origin and before 1 Jul 2025;
  - a family with fewer than 500 such events is the identity (a = 0);
  - from the first fold origin on or after 1 Jul 2025, the fit on all development events;
  - no validation event is ever fitted.
- **What it changes:** only each bet's no-loss probability, so AH all lines log loss is the base model's. The ranking within a family is unchanged; across families it moves by the families' intercepts.
- **Recorded:** the fits per window (a, event counts, origin).

## Events and measures

As in B1, unchanged:
- **Events:** the same fixtures, bets, prices, outcomes and pairing.
- **Measure 1:** no-loss log loss and Brier score, with whole calendar weeks resampled (2,000 samples, seed 136).
- **Measure 3:** AH all lines, reported only.

**Measure 2 (calibration) is replaced** by the level-and-slope check below. Bands are not part of it.

**Level-and-slope check, per period (development and validation alike):**
- **Level:** for each of the four families, |mean forecast − observed no-loss rate| on the family's events must be at most 0.02 (2 percentage points).
- **Slope:** for each family, the slope b of the logistic fit logit P(y) = a + b · logit p′ on the family's events, as B2 computes it (`scripts/research_no_loss_model.py`, `slope`). The candidate's |b − 1| must not exceed C6's |b − 1| on the same events. Ties pass; a tolerance of 1e−9 is allowed for floating point.
  - For C6-NL0 on validation, the slope equals C6's by construction: one frozen intercept per family moves only a.
  - On development, the walk-forward intercepts change between windows, so the slope can differ slightly.
- **Calibration passes** when every family meets both conditions in both periods.

## Choice rule

A variant qualifies only if all three hold:

- **(1) Development:** C6 minus the variant on no-loss log loss is positive, with its week-resampled interval at 1 − 0.05/2 (97.5%) clear of zero. The Bonferroni correction is over this step's two variants.
- **(2) Validation:** C6 minus the variant on no-loss log loss is not negative (point estimate).
- **(3) Calibration:** the level-and-slope check passes in both periods.

If both qualify, the one with the larger development gain is taken. If neither qualifies: report and STOP.

Order of work:
1. Development figures and verdicts are written to `level_development.json`.
2. Then validation is computed once for both variants: `level_validation.json`, `level_choice.json`, `level_report.md`.

There is no tuning after any figure and no second choice.

## If one variant qualifies: the first forward holdout

- **Declaration:** write one for the first forward holdout (`eight-leagues-from-2026-10-11-v1`), naming this one variant against C6, with this no-loss rule. Then STOP for Paul's approval before scoring.
  - The rule: conditions (1) and (3) on the holdout's events, (1) as a 95% interval clear of zero, and the sample minimum of 300 fixtures over 6 weeks.
  - The declaration states the period's event set before scoring. Pinnacle's prices in the cached files end on 15 Jan 2026, so the period's prices come from the book its config names (Bet365), with the same bets and the (1.20, 2.00] window.
  - The step's intercepts stay frozen at their development fit. C6 is walk-forward as in the harness's forward runs, and C6F2xg's coefficients stay frozen after development, as in B1.
- **Scoring:** once, recorded in `evaluation/forward_holdout_ledger.json`. Then STOP with the result; Paul decides whether it goes live.

## Leakage checks (all zero) and odds independence

- As B1, plus: no level fit event on or after 1 Jul 2025.
- The step reads only the base probability and the bet's family, so the odds-independence test of B1 covers it. A test pins the step's form: slope fixed at 1, and the identity under 500 events.

## Files

- Code:
  - the step: `research_no_loss_calibration.py`, `walk_forward(..., level_only=True)`;
  - the study: `scripts/research_no_loss_model.py --level`.
- Outputs, in `evaluation/research_no_loss_model/`: `level_development.json`, `level_validation.json`, `level_choice.json` and `level_report.md`.
