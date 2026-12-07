# Phase 12 step B1: domestic no-loss research model, specification and choice rule (fixed before any figure)

docs/plan.md, Phase 12 Part B. Written, committed and pushed on 7 Dec 2026 before any figure of the candidates below was computed. Nothing here changes after a figure is seen. Offline only; nothing live reads any of it until Paul decides at step B3.

**What has already been read.** Phase 10 step 4 (`evaluation/fotmob_phase10/candidates/report.md`) reported C6 and C6F2-xg on development and validation: AH all lines, 1X2, calibration slopes, and no-loss levels on cagey-events-v1 (b) events (the cagey tier's side only, lines in (1.15, 2.00]). For example, validation no-loss was 0.677 forecast against 0.690 observed for C6F2-xg, and 0.694 for C6. Those figures motivated this step, as the plan records. Not yet computed by anyone:
- the no-loss calibration step;
- C6-NL and C6F2xg-NL;
- the event set below (every bet the research list can make, both sides, (1.20, 2.00]);
- the no-loss log loss and Brier scores.

## Candidates (eight domestic leagues)

| Name | Probabilities |
| --- | --- |
| **C6** | The live domestic research model (research v5): the harness's walk-forward C6 (`evaluation_harness.c6_walk_forward`, `low_score_sharpen_candidate`). Baseline. |
| **C6-NL** | C6 plus the no-loss calibration step below. |
| **C6F2xg** | C6F2-xg exactly as registered in Phase 10 step 4 (`research_fotmob_v2.spec(['xg'])`, prior sd 0.20, walk-forward fits on development rows only, frozen from the first window after development, C6's grid of each window). A match without fresh features on both sides is exactly C6. |
| **C6F2xg-NL** | C6F2xg plus the same calibration step, fitted on C6F2xg's own probabilities. |

### The no-loss calibration step (`no-loss-calibration-v1`)

- **Input:** a bet's no-loss probability under the base model, p = P(net settlement ≥ 0) at zero stake cost from the base model's goal-margin distribution. Pinnacle has no cost and a push nets zero. For every bet the list can make this is P(side margin ≥ k) for an integer k.
- **Output:** p' = σ(a_f + b_f · logit p), with p clipped to [1e−6, 1 − 1e−6], for the bet's line family f:
  - `ah_plus`: Asian handicap lines above 0;
  - `ah_zero_minus`: Asian handicap 0 and minus lines (AH −0.5 included);
  - `win`: home win and away win;
  - `dc`: double chance 1X and X2.
- **Fit:** unpenalised logistic maximum likelihood on the family's development events, walk-forward.
  - At each of the harness's 14-day fold origins, the fit uses only events of fixtures that kicked off before the origin and before 1 Jul 2025.
  - A family with fewer than 500 such events is the identity (a = 0, b = 1).
  - From the first fold origin on or after 1 Jul 2025, every family uses the fit on all development events. No validation event is ever fitted.
- **What it changes:** only the no-loss probability of each bet; the settlement distribution behind it is unchanged. AH all lines log loss is therefore identical to the base model's. Live use, if Paul approves one at B3, would rank the research list by p' (step A2's ranking); that is decided there.
- **Recorded fits:** the four families' (a, b), event counts and fit dates, per window. Version string `no-loss-calibration-v1`.

## Events

- **Fixtures:** every fixture of the eight leagues in development (1 Aug 2023 to 30 Jun 2025, the FotMob store's span, as Phase 10) and validation (1 Jul 2025 to 15 Jan 2026) that C6 forecasts. All four candidates forecast every such fixture (C6F2xg falls back to C6).
- **Bets:** the bets the research list can make, priced exactly as step A3's support prices them (Phase 11 step 2b's ladder, the cagey-events-v1 (b) form):
  - Real quotes: home win, away win and the main AH line, both sides, at Pinnacle's quote.
  - Priced from M: every other AH line within one goal of the main line (quarters, both sides) at M's fair odds / (1 + live Pinnacle margin at that distance from the main line), and 1X / X2.
  - A bet is an event when its price is in (1.20, 2.00]. The value list's market groups, both sides; Over 1.5 and Double Chance 12 are not events.
- **Outcome:** y = 1 when the bet's net settlement at the result is ≥ 0 (a push counts; a half loss does not).
- **Pairing:** every candidate is scored on exactly the same events. Prices only decide which bets are events, never a candidate's probability.

## Measures

1. **No-loss log loss and Brier score per event**, the mean over events. "C6 minus candidate" is positive when the candidate is better.
   - Uncertainty: whole calendar weeks resampled (2,000 samples, seed 136), the same weeks for both.
   - The primary interval is two-sided at 1 − 0.05/3 (98.33%, Bonferroni over the three candidates); the 95% interval is reported too.
2. **No-loss calibration against C6, in the cagey-events-v1 form:**
   - per line family (the four above), the logistic slope logit P(y) = a + b logit p, fitted on the family's events. It passes when it is in 0.90–1.10 or its distance from 1 is smaller than C6's on the same events;
   - per family, bands of tenths with at least 30 events. A band fails when its observed rate is more than 5 points from its mean forecast AND |gap| / sqrt(p(1 − p)/n) exceeds the two-sided normal quantile for 0.05 divided by the family's bands checked (Bonferroni);
   - **calibration passes** when all four family slopes pass and no band fails in any family. C6 checked against itself passes a slope only inside 0.90–1.10;
   - caveat, as in cagey-events-v1: a fixture's events are nested and correlated and are treated as separate observations (stricter, for every candidate alike).
3. **AH all lines log loss** (the release gate's primary metric), secondary: C6 minus candidate, week-resampled 95%. For the -NL candidates it equals their base model's (the step does not touch the distribution), which the report states.

## Choice rule

A candidate replaces C6 only if all three hold:

- **(1) Development:** C6 minus candidate on no-loss log loss is positive, with its week-resampled interval at 1 − 0.05/3 clear of zero.
- **(2) Validation, computed once:** C6 minus candidate on no-loss log loss is not negative (point estimate).
- **(3) Calibration** (measure 2) passes on development and on validation.

If more than one qualifies, the one with the largest development gain is chosen. If none qualifies, C6 stays.

Validation is computed once for every candidate, after the development figures and the development verdicts are written to `development.json`. There is no tuning after any figure and no second choice. The result stops for Paul at B3; he decides whether a chosen candidate goes live, directly or through a holdout declaration (forward holdout 2 by default). If it goes live, it uses the existing research rollback form, and Part A's no-loss ranking stays as it is.

## Live parity (fixed now)

- **Staleness at the forecast run.** C6F2xg's features need FotMob results of each team's recent league matches (window 8). The report measures how stale they would be at the live forecast run with today's collection: the weekly top-up (Tuesday 02:15 UTC) plus the forecast run's look-ahead refresh, which stores every match that kicked off between 7 days and 150 minutes before the run.
  - For every saved live forecast run since 14 Nov 2026, only store records fetched before the run's clock count (the store index's fetch times), plus each domestic fixture's two teams.
  - Reported: the share of fixtures with both sides fresh under the builder's staleness check (`fotmob_features`: every one of the team's last 8 league matches in the research training history is in the store), and the missing matches' ages.
  - That is the store as it was. The report also says which of those gaps today's collection cadence would have closed.
- **Fallback.** A fixture whose features are missing, or stale beyond that check, is priced by C6 (or C6-NL's step for the -NL candidate) exactly and flagged. Zeros are never filled in.

## Reported alongside (not part of the rule)

- Per league, Eredivisie separately (weakest on validation in Phase 10): no-loss log loss and Brier gains, slopes and levels.
- No-loss levels by line family, forecast against observed, per candidate and period.
- The calibration fits per window, and the C6F2xg feature coverage per league and season.
- **Leakage checks, all zero:**
  - no feature match on or after its cutoff;
  - no research row on or after the run end (16 Jan 2026);
  - no holdout, forward-holdout or European-holdout match read;
  - no C6F2xg fit row on or after 1 Jul 2025;
  - no calibration fit event on or after 1 Jul 2025.
- **Odds independence:** changing every odds field leaves every candidate's base probabilities identical. The calibration step reads only the base probability and the bet's line family, which is a bet's identity, not its price. Test in `tests/test_research_no_loss_model.py`.

## Files

- Code: `research_no_loss_calibration.py` (the step) and `scripts/research_no_loss_model.py` (the study).
- Outputs in `evaluation/research_no_loss_model/`: `development.json`, then `validation.json` and `choice.json`, and `report.md`.
