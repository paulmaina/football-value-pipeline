# How often does the release gate fail a good model? Rule, fixed before any figure (14 Dec 2026)

Evaluation only (Paul, 14 Dec 2026). Nothing live, no config, no gate and no ledger changes. No holdout is read:
every input comes from a plain (locked) `evaluation_harness.evaluate_league` pass, which never forecasts or
scores a holdout match, and only development and validation rows are used. Script `scripts/gate_false_fail.py`,
outputs beside this file. Any change to the gate is Paul's decision.

## The gate under test (G0, "current")

Per league, per model, on that league's matches in one period: the Championship gate
(`championship_config.json` `gate`, rule `championship-ah-no-loss-v1`) plus the release gate's primary metric.

- **S0 slope**: logistic calibration slope (`evaluation_harness.calibration_slope`) over every no-loss event
  (each match, both sides, every line of the 25-line ladder with a price in (1.20, 2.00], priced as
  `cagey-events-v1`: main line at the real quote, others at M's fair odds / (1 + book margin); y = side margin
  >= -floor(line)) between 0.90 and 1.10.
- **B0 bands**: in each line band floor(line), no probability tenth holding at least 30 distinct matches is more
  than 5 points from its observed rate (no significance test).
- **L0 log loss**: the release gate's primary metric, AH all lines (the harness's 17 lines -2 to +2, five-way
  settlement log loss averaged per fixture, `research_backtest.score_fixture`), baseline minus candidate, whole
  weeks resampled (`evaluation_harness.paired`: 2,000 samples, seed 136); fails unless the 95% interval is
  entirely above zero ("better").
- Fails when any of the three fails.
- Context only: the main release gate's 1X2 calibration v2 (`slopes-0.90-1.10-bands-30-5pp-bonferroni-v2`,
  `evaluation_harness.calibration_check`), scored on the same draws.

## 1. A perfectly calibrated model, simulated

Matches: each league's development matches (1 Aug 2022 - 30 Jun 2025) with a priced main AH quote, the eight
leagues (`evaluation_harness_config.json` `leagues`) and the Championship (walk-forward as
`scripts/championship_release_gate.py` scores it), and the eight leagues pooled. The bettable event set, prices
and weeks are the real ones and stay fixed.

Two truths, each a goal-margin distribution per match: **cagey-shaped** D_pow2 (log-loss baseline D, the
correction it replaced) and **research-shaped** C6 (harness window fit, as `championship_release_gate.c6_fit_for`;
log-loss baseline C, the model it replaced). In each of 1,000 repetitions (seed 20261214) every match's goal
margin is drawn from the truth's distribution; the truth is then scored by the gate on the drawn outcomes, and
the baseline on the same draws for L0. Reported: the share of repetitions failing each rule, any calibration rule
(S0 or B0), and the gate; the true log-loss gain (expectation under the truth) beside L0.

## 2. Pinnacle's margin-free AH probabilities (quoted lines only)

Development and validation matches of the same leagues with Pinnacle's main AH quote (Pinnacle supplies prices to
15 Jan 2026, the end of validation). Probability: the two-way quote with the margin removed proportionally.
Events: the quoted line, each side whose Pinnacle price is in (1.20, 2.00]. The event is the one the price
settles: won stake fraction counts as y = 1 and lost fraction as y = 0, as weights (`ah_close_backtest.settle`),
so on a half line it is exactly the gate's no-loss event, on a whole line the push drops out and on a quarter line
the half-stake result counts half; the margin-free price is that event's probability exactly
(`ah_close_backtest.effective_probability`). Slopes and bands are weighted accordingly (line band floor(line);
distinct matches counted). L0 on the quoted line only (weighted binary log loss), against C6 (the declared research
baseline) and against M (context). The half-line subset (exactly the gate's event) is reported beside it.

## 3. Power of the log-loss rule

Minimum detectable gain at 80% power for L0 (one-sided 2.5%): (1.960 + 0.842) x SE, SE the week-resampled
standard error of the mean paired gain on development for real pairs (C6 vs C, D_pow2 vs D, M vs C6), scaled by
1 / sqrt(fixtures) to development (per league and pooled), validation (pooled) and the holdout sizes stated in
`docs/plan.md` and the 300-fixture minimum. Checked against part 1: L0's pass share there is its power at the
simulated true gain.

## 4. Revised gates

Each rule's false-fail rate on the simulation (part 1) and on Pinnacle (part 2), alone and combined:

- B1: a band fails when more than 5 points off AND its 95% interval excludes the forecast (|gap| / SE > 1.96,
  SE = sqrt(p(1 - p) / n), n distinct match-sides in the band).
- B2: B1 with the bar Bonferroni-corrected over the bands checked (as calibration v2).
- B3: B0 with at least 100 distinct matches per band.
- S1: the slope fails only when its 95% interval (sandwich standard error clustered by match) lies entirely
  outside 0.90 - 1.10.
- L1 "no worse": fails only when the 95% interval of baseline minus candidate is entirely below zero.
- P-NL, pick-level graded no-loss: one pick per match, the bettable event with the highest model no-loss
  probability (then the higher price); fails when the week-resampled 95% interval of observed minus predicted
  no-loss rate is entirely below zero.
- P-ROI: flat-stake return at the price on the same picks; fails when its week-resampled 95% interval is
  entirely below zero.
- Composites: G1 = S0 + B1 + L0, G2 = S0 + B2 + L0, G3 = S0 + B3 + L0, G4 = S1 + B2 + L1, G5 = G4 + P-NL,
  G6 = G5 + P-ROI.

So that a looser gate is not read as free, each version is also run on two known-bad models in the simulation:
the truth's margin distribution tempered to p^t (renormalised) with t = 1.25 (too sharp) and t = 0.8 (too
flat), and on the log-loss baseline itself (D or C). Their pass share is the gate's miss rate.
