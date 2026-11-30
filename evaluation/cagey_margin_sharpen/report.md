# Cagey margin sharpening (offline)

`cagey-margin-sharpen-study-v1`, commit `a915468cc764bbc6aba2ec175be61c6f8577aa86`; plan Phase 3e. Offline evaluation only: the live cagey tier, its correction, the master, every shortlist and the switch (`cagey_margin_sharpen_config.json`, off) are unchanged, and no holdout match was read. Rebuild: `python scripts/cagey_margin_sharpen_study.py --dataset <ah_blend_dataset.jsonl.gz>`.

Pass rule: `evaluation/declarations/cagey_margin_sharpen_s1_validation.json`, committed in `10daf0a2ba` (2026-11-30T16:41:14+03:00) before any fit or score was computed (sha256 `55e56ab600dcc6f6...`).

## Verdict

**S1: ABOUT THE SAME.** On all validation, AH all-lines gain x1000 +0.03 (-0.11 to +0.16); goal-margin gain -0.07 (-0.33 to +0.16); master CLV difference +0.0 pts (-0.1 to +0.1). Conditions not met: b_master_calibration.

| Condition (all validation unless stated) | S1 | S2 (reported) | REF (reported) |
|---|---|---|---|
| (a) AH all-lines gain >= 0, interval not entirely below zero | holds | holds | holds |
| (b) master picks: both slopes closer to 1, no failing band | FAILS | FAILS | FAILS |
| (c) draw calibration no worse | holds | holds | holds |
| (d) master CLV difference not entirely below zero | holds | holds | holds |
| Pinnacle-priced AH all-lines gain not clearly worse | holds | holds | holds |
| All hold | FAILS | FAILS | FAILS |
| Verdict | about the same | about the same | about the same |

S2 and REF are scored by the same rule for comparison; only S1 could pass. Holdout not scored: that, and any release, are Paul's decisions.

### Plain-language reading

- **S1 barely moves the cagey tier.** The goal-margin likelihood asks for almost no shift of the mean margin: s is 1.003-1.034 across months (1.007-1.013 in the validation months). Its AH all-lines gain x1000 is +0.03 (-0.11 to +0.16) on all validation, +0.17 (-0.00 to +0.33) Pinnacle-priced and -0.13 (-0.35 to +0.10) Bet365-priced: about the same as today.
- **Master:** S1 changes 49 of 664 picks (7.4%): on the same match mostly a neighbouring line (e.g. away +1.00 -> +1.25) or the other side (e.g. home +2.00 -> away 0.00), the rest a different match; with 0 safe -> fill and 0 fill -> safe moves. No-loss rate -0.3 pts (-1.2 to +0.6), full-win rate -1.2 pts (-2.3 to -0.1) lower, return -0.6 pts (-1.7 to +0.5), CLV +0.00 pts (-0.08 to +0.09).
- **Why (b) fails:** S1's slopes on its own picks are no-loss 1.575 (today 1.611) and profit 1.211 (today 1.023); both must be closer to 1. These slopes are unstable: the master's picks are safe plus lines at about 1.23 whose no-loss chances sit in 1 probability band, so a slope fitted across them swings widely (today's no-loss slope is 2.19 on the Pinnacle part and 1.01 on the Bet365 part). The levels are right: forecast and observed no-loss agree within about a point for every view.
- **Spread, not location.** S2 and REF (a 1.039-1.051 and 1.032-1.044 in the validation months) sharpen the spread of the distribution rather than shift its mean. They gain on the goal margin (S2 +1.29 (+0.12 to +2.53) better, REF +1.42 (+0.26 to +2.65) better), less clearly on AH all lines (S2 +0.25 (-0.17 to +0.67), REF +0.32 (-0.11 to +0.76)), and they also fail (b). That points the slight flatness PR #248 and #250 saw at the spread of the margins rather than at how far favourites sit from the draw; it is a reading, not a tested claim.
- **Master picks are all off the main line** (main-line share 0%): safe picks need no-loss of at least 0.75, which the main line rarely gives. Their prices are therefore estimated (M's fair odds plus Pinnacle's AH margin), and their CLV (about -2.5% for every view) is mostly that built-in margin; the differences between views are what matter, and they are near zero.

## Step 0: why the 14 Nov sharpening failed

`cagey_sharpen.py` (`cagey-sharpen-walk-forward-v1`, result in `evaluation/master_new_fill/results.json`, `sharpening_check`):

- **What it transformed:** each offer's final no-loss and chance-of-profit probability, separately: p' = sigmoid(s x logit(p)), one slope per quantity and line type (half, quarter, whole). Monotone within a market, so it could not change line choice, and it acted after pricing rather than on the margins.
- **What it was fitted on:** the cagey tier of the time (D, the proportional grid; not today's D_pow2) on the master backtest's offers only (Home win, Away win, the main AH line both sides) inside the odds window (1.15, 2.00], i.e. one-sided events with p mostly between 0.5 and 0.87, recency-weighted (half-life), walk-forward every two weeks from Aug 2022.
- **Most likely reason it failed: the wrong target for the slope.** The fit was a logistic regression of the outcome on logit(p) **without an intercept**, while the pass rule judged the calibration slope **with** an intercept. On one-sided events (all p > 0.5) the forecasts were about one point too high on average (development no-loss forecast 0.709 vs observed 0.700), and a slope-only fit can only fix a level error by pulling every probability towards 0.5: it fitted s = 0.88-0.93 (flattening) when the with-intercept slope said the forecasts were too flat (1.05-1.10). Development slopes moved further from 1.0 (no-loss 1.075 -> 1.125, profit 1.069 -> 1.128); on validation the slopes were already about 1.0 and the no-loss log loss got slightly worse (-0.00007, interval -0.00016 to -0.0000002). Not the Bet365 period (validation was Pinnacle) and not overfit in the usual sense (one parameter per key, thousands of events): a mis-specified fit.
- **Design consequences here:** S1 is fitted by the likelihood of the whole goal margin on all matches (two-sided, no selection by price or pick, so a level error cannot masquerade as a slope); it acts on the final D_pow2 margins before pricing, so line choice can move; the draw is held fixed (draw calibration was already good, slope 1.01 in #248).

## Step 1: the transform

`cagey_margin_sharpen.py` works on the final corrected cagey margin distribution (D_pow2 after its correction and 1X2/draw step; D where the power fit fails, as live), as the last step before pricing. Every AH line (whole, half, quarter), home/away win and double chance are priced from the transformed distribution with `ah_blend`.

- **S1** (candidate): P(margin = 0) kept exactly; non-zero margins q(m) ~ p(m) exp(theta m), renormalised to their mass, theta solved so the non-zero mean margin is s x today's. s > 1 moves favourites away from the draw (home/away split changes, draw does not).
- **S2** (secondary): q(m) ~ p(m)^a on non-zero margins, draw kept.
- **REF** (reference): PR #248's p^a. Note: #248 applied p^a to the whole margin distribution (draw included), not to each bet's final probability, so it too can change line choice; it is the draw-moving version of S2.
- Tests (`tests/test_cagey_margin_sharpen.py`): s = 1 and a = 1 reproduce today byte for byte; draw mass unchanged; sums to 1; no-loss monotone across the ladder; whole and quarter lines settle from the margins; the fit recovers a known s and respects its bounds; the switch is off and nothing live imports the module. S1 is registered as harness cagey candidate `S1` (D_pow2 tilted by the month's fit; computed only when asked).

## Step 2: walk-forward fits

Training rows (PR #250's setup, closing prices): 13,389 matches (12,274 Pinnacle, 1,115 Bet365 from 16 Jan 2026; 1 on D where the power fit failed; 1,047 holdout or forward-holdout rows dropped before anything was built). Each month's parameters are fitted by goal-margin likelihood on every training match before the month's first day (expanding window), bounded to 0.8-1.5.

Drift: S1's s ranges 1.003 to 1.034 (first 1.015, last 1.007; validation months 1.007 to 1.013). S2's a 1.007 to 1.051; REF's a 1.006 to 1.044. Stable: the fitted s moves by less than 0.05 across months.

| Month | Training matches | of which Bet365 | S1 s | S1 in-sample gain x1000 | S2 a | REF a |
|---|---|---|---|---|---|---|
| 2022-10-01 | 3,337 | 0 | 1.015 | +0.038 | 1.007 | 1.008 |
| 2022-11-01 | 3,719 | 0 | 1.020 | +0.075 | 1.015 | 1.014 |
| 2022-12-01 | 3,890 | 0 | 1.013 | +0.032 | 1.019 | 1.016 |
| 2023-01-01 | 3,954 | 0 | 1.013 | +0.031 | 1.019 | 1.014 |
| 2023-02-01 | 4,269 | 0 | 1.013 | +0.030 | 1.012 | 1.010 |
| 2023-03-01 | 4,568 | 0 | 1.015 | +0.038 | 1.014 | 1.007 |
| 2023-04-01 | 4,792 | 0 | 1.016 | +0.042 | 1.015 | 1.009 |
| 2023-05-01 | 5,175 | 0 | 1.007 | +0.008 | 1.016 | 1.006 |
| 2023-06-01 | 5,503 | 0 | 1.005 | +0.004 | 1.018 | 1.007 |
| 2023-08-01 | 5,547 | 0 | 1.003 | +0.002 | 1.020 | 1.008 |
| 2023-09-01 | 5,745 | 0 | 1.004 | +0.003 | 1.018 | 1.007 |
| 2023-10-01 | 6,035 | 0 | 1.008 | +0.010 | 1.017 | 1.008 |
| 2023-11-01 | 6,285 | 0 | 1.015 | +0.042 | 1.023 | 1.013 |
| 2023-12-01 | 6,505 | 0 | 1.014 | +0.033 | 1.026 | 1.016 |
| 2024-01-01 | 6,840 | 0 | 1.007 | +0.009 | 1.027 | 1.018 |
| 2024-02-01 | 7,101 | 0 | 1.007 | +0.010 | 1.025 | 1.019 |
| 2024-03-01 | 7,410 | 0 | 1.015 | +0.040 | 1.025 | 1.020 |
| 2024-04-01 | 7,690 | 0 | 1.016 | +0.044 | 1.029 | 1.024 |
| 2024-05-01 | 8,004 | 0 | 1.017 | +0.051 | 1.027 | 1.023 |
| 2024-06-01 | 8,267 | 0 | 1.022 | +0.088 | 1.027 | 1.023 |
| 2024-08-01 | 8,268 | 0 | 1.022 | +0.086 | 1.027 | 1.023 |
| 2024-09-01 | 8,484 | 0 | 1.026 | +0.118 | 1.029 | 1.025 |
| 2024-10-01 | 8,751 | 0 | 1.031 | +0.177 | 1.031 | 1.028 |
| 2024-11-01 | 8,974 | 0 | 1.033 | +0.199 | 1.034 | 1.030 |
| 2024-12-01 | 9,224 | 0 | 1.034 | +0.200 | 1.033 | 1.028 |
| 2025-01-01 | 9,525 | 0 | 1.030 | +0.162 | 1.032 | 1.027 |
| 2025-02-01 | 9,799 | 0 | 1.024 | +0.104 | 1.031 | 1.027 |
| 2025-03-01 | 10,092 | 0 | 1.024 | +0.102 | 1.030 | 1.027 |
| 2025-04-01 | 10,358 | 0 | 1.017 | +0.053 | 1.036 | 1.031 |
| 2025-05-01 | 10,665 | 0 | 1.017 | +0.053 | 1.038 | 1.032 |
| 2025-06-01 | 10,953 | 0 | 1.010 | +0.019 | 1.042 | 1.035 |
| 2025-08-01 | 10,955 | 0 | 1.010 | +0.019 | 1.042 | 1.035 |
| 2025-09-01 | 11,178 | 0 | 1.012 | +0.027 | 1.039 | 1.032 |
| 2025-10-01 | 11,419 | 0 | 1.011 | +0.022 | 1.043 | 1.036 |
| 2025-11-01 | 11,657 | 0 | 1.012 | +0.024 | 1.044 | 1.037 |
| 2025-12-01 | 11,902 | 0 | 1.011 | +0.020 | 1.045 | 1.038 |
| 2026-01-01 | 12,160 | 0 | 1.013 | +0.031 | 1.045 | 1.038 |
| 2026-02-01 | 12,396 | 122 | 1.013 | +0.032 | 1.044 | 1.038 |
| 2026-03-01 | 12,586 | 312 | 1.013 | +0.031 | 1.046 | 1.040 |
| 2026-04-01 | 12,750 | 476 | 1.013 | +0.028 | 1.048 | 1.041 |
| 2026-05-01 | 12,928 | 654 | 1.012 | +0.025 | 1.050 | 1.044 |
| 2026-08-01 | 13,113 | 839 | 1.008 | +0.011 | 1.051 | 1.044 |
| 2026-09-01 | 13,210 | 936 | 1.008 | +0.013 | 1.050 | 1.043 |
| 2026-10-01 | 13,363 | 1089 | 1.007 | +0.009 | 1.050 | 1.044 |

## Step 3: evaluation

Scored fixtures: PR #248's locked harness dataset (sha256 `6495ab8aa607f45a...`), before 11 Oct 2026, from the first fitted month: {'development': 6875, 'validation': 2414, 'pinnacle': 1305, 'bet365': 1109}. Gains are today minus the view, x1000 (positive: the view is better); 95% intervals resample whole kickoff weeks (2,000 draws). Development is in sample for the cagey correction and the fits see its training rows: flattered, never deciding.

### Validation, all (1 Jul 2025 - 10 Oct 2026)

2,414 fixtures, 46 weeks.

| Metric | TODAY | S1 | S2 | REF | S1 gain x1000 | S2 gain x1000 | REF gain x1000 |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.84240 | 1.84247 | 1.84111 | 1.84098 | -0.07 (-0.33 to +0.16) | +1.29 (+0.12 to +2.53) better | +1.42 (+0.26 to +2.65) better |
| Goal margin, Brier | 0.80816 | 0.80816 | 0.80802 | 0.80794 | -0.00 (-0.05 to +0.05) | +0.14 (-0.12 to +0.43) | +0.22 (-0.07 to +0.53) |
| AH main line, log loss | 0.98035 | 0.98034 | 0.98032 | 0.98009 | +0.02 (-0.19 to +0.21) | +0.04 (-0.39 to +0.47) | +0.26 (-0.23 to +0.73) |
| AH main line, Brier | 0.61289 | 0.61289 | 0.61292 | 0.61275 | +0.00 (-0.17 to +0.16) | -0.03 (-0.30 to +0.25) | +0.14 (-0.16 to +0.42) |
| AH all lines, log loss | 0.69744 | 0.69741 | 0.69719 | 0.69712 | +0.03 (-0.11 to +0.16) | +0.25 (-0.17 to +0.67) | +0.32 (-0.11 to +0.76) |
| AH all lines, Brier | 0.40921 | 0.40920 | 0.40910 | 0.40905 | +0.01 (-0.07 to +0.08) | +0.11 (-0.05 to +0.27) | +0.16 (-0.02 to +0.33) |
| AH draw-sensitive (0, +/-0.5), log loss | 0.70464 | 0.70455 | 0.70449 | 0.70439 | +0.09 (-0.07 to +0.25) | +0.15 (-0.19 to +0.50) | +0.25 (-0.14 to +0.65) |
| 1X2, log loss | 0.97120 | 0.97108 | 0.97101 | 0.97078 | +0.11 (-0.08 to +0.31) | +0.19 (-0.23 to +0.60) | +0.42 (-0.25 to +1.11) |
| 1X2, Brier | 0.57779 | 0.57775 | 0.57773 | 0.57759 | +0.04 (-0.05 to +0.13) | +0.06 (-0.14 to +0.26) | +0.20 (-0.13 to +0.52) |
| Double chance, log loss | 0.56820 | 0.56815 | 0.56811 | 0.56800 | +0.05 (-0.04 to +0.15) | +0.09 (-0.12 to +0.30) | +0.20 (-0.10 to +0.51) |
| Double chance, Brier | 0.19260 | 0.19258 | 0.19258 | 0.19253 | +0.01 (-0.02 to +0.04) | +0.02 (-0.05 to +0.09) | +0.07 (-0.04 to +0.17) |

### Validation, Pinnacle-priced (to 15 Jan 2026)

1,305 fixtures, 22 weeks.

| Metric | TODAY | S1 | S2 | REF | S1 gain x1000 | S2 gain x1000 | REF gain x1000 |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.83411 | 1.83394 | 1.83307 | 1.83270 | +0.18 (-0.15 to +0.50) | +1.05 (-0.36 to +2.37) | +1.42 (+0.15 to +2.65) better |
| Goal margin, Brier | 0.80601 | 0.80598 | 0.80597 | 0.80576 | +0.03 (-0.04 to +0.10) | +0.03 (-0.28 to +0.31) | +0.25 (-0.09 to +0.56) |
| AH main line, log loss | 0.97782 | 0.97774 | 0.97791 | 0.97769 | +0.08 (-0.21 to +0.38) | -0.09 (-0.66 to +0.43) | +0.13 (-0.44 to +0.68) |
| AH main line, Brier | 0.61050 | 0.61046 | 0.61062 | 0.61044 | +0.04 (-0.20 to +0.28) | -0.12 (-0.48 to +0.20) | +0.06 (-0.30 to +0.39) |
| AH all lines, log loss | 0.68881 | 0.68865 | 0.68847 | 0.68839 | +0.17 (-0.00 to +0.33) | +0.35 (-0.13 to +0.76) | +0.43 (-0.02 to +0.84) |
| AH all lines, Brier | 0.40367 | 0.40360 | 0.40354 | 0.40350 | +0.08 (-0.02 to +0.17) | +0.13 (-0.02 to +0.26) | +0.17 (-0.00 to +0.34) |
| AH draw-sensitive (0, +/-0.5), log loss | 0.69038 | 0.69013 | 0.68990 | 0.68976 | +0.25 (+0.09 to +0.41) better | +0.49 (+0.14 to +0.82) better | +0.63 (+0.23 to +1.06) better |
| 1X2, log loss | 0.95707 | 0.95676 | 0.95647 | 0.95608 | +0.31 (+0.11 to +0.51) better | +0.60 (+0.18 to +1.02) better | +0.99 (+0.22 to +1.85) better |
| 1X2, Brier | 0.56886 | 0.56874 | 0.56862 | 0.56842 | +0.12 (+0.03 to +0.21) better | +0.24 (+0.05 to +0.43) better | +0.44 (+0.06 to +0.85) better |
| Double chance, log loss | 0.56073 | 0.56058 | 0.56044 | 0.56027 | +0.15 (+0.05 to +0.24) better | +0.29 (+0.08 to +0.49) better | +0.46 (+0.12 to +0.82) better |
| Double chance, Brier | 0.18962 | 0.18958 | 0.18954 | 0.18947 | +0.04 (+0.01 to +0.07) better | +0.08 (+0.02 to +0.14) better | +0.15 (+0.02 to +0.28) better |

### Validation, Bet365-priced (16 Jan - 10 Oct 2026)

1,109 fixtures, 25 weeks.

| Metric | TODAY | S1 | S2 | REF | S1 gain x1000 | S2 gain x1000 | REF gain x1000 |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.85215 | 1.85251 | 1.85058 | 1.85073 | -0.37 (-0.73 to +0.01) | +1.57 (-0.56 to +3.69) | +1.42 (-0.64 to +3.60) |
| Goal margin, Brier | 0.81070 | 0.81073 | 0.81043 | 0.81050 | -0.04 (-0.11 to +0.03) | +0.27 (-0.25 to +0.77) | +0.19 (-0.34 to +0.76) |
| AH main line, log loss | 0.98333 | 0.98339 | 0.98315 | 0.98292 | -0.06 (-0.35 to +0.22) | +0.18 (-0.52 to +0.89) | +0.41 (-0.36 to +1.22) |
| AH main line, Brier | 0.61571 | 0.61576 | 0.61564 | 0.61547 | -0.04 (-0.27 to +0.19) | +0.08 (-0.38 to +0.52) | +0.24 (-0.24 to +0.73) |
| AH all lines, log loss | 0.70759 | 0.70772 | 0.70746 | 0.70739 | -0.13 (-0.35 to +0.10) | +0.13 (-0.64 to +0.90) | +0.20 (-0.58 to +1.01) |
| AH all lines, Brier | 0.41572 | 0.41580 | 0.41564 | 0.41559 | -0.08 (-0.20 to +0.04) | +0.08 (-0.22 to +0.40) | +0.14 (-0.18 to +0.48) |
| AH draw-sensitive (0, +/-0.5), log loss | 0.72141 | 0.72151 | 0.72166 | 0.72160 | -0.10 (-0.38 to +0.20) | -0.24 (-0.85 to +0.40) | -0.19 (-0.83 to +0.52) |
| 1X2, log loss | 0.98782 | 0.98794 | 0.98812 | 0.98808 | -0.12 (-0.46 to +0.25) | -0.30 (-1.03 to +0.50) | -0.26 (-1.27 to +0.89) |
| 1X2, Brier | 0.58829 | 0.58835 | 0.58844 | 0.58838 | -0.06 (-0.22 to +0.12) | -0.15 (-0.51 to +0.23) | -0.09 (-0.57 to +0.44) |
| Double chance, log loss | 0.57699 | 0.57705 | 0.57714 | 0.57710 | -0.06 (-0.23 to +0.12) | -0.14 (-0.51 to +0.24) | -0.11 (-0.56 to +0.41) |
| Double chance, Brier | 0.19610 | 0.19612 | 0.19615 | 0.19613 | -0.02 (-0.07 to +0.04) | -0.05 (-0.17 to +0.08) | -0.03 (-0.19 to +0.15) |

### Development (flattered: correction in sample)

6,875 fixtures, 106 weeks.

| Metric | TODAY | S1 | S2 | REF | S1 gain x1000 | S2 gain x1000 | REF gain x1000 |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.86851 | 1.86856 | 1.86805 | 1.86807 | -0.06 (-0.37 to +0.24) | +0.46 (+0.07 to +0.87) better | +0.44 (+0.06 to +0.83) better |
| Goal margin, Brier | 0.81215 | 0.81215 | 0.81205 | 0.81206 | -0.00 (-0.06 to +0.06) | +0.10 (+0.01 to +0.20) better | +0.09 (+0.00 to +0.18) better |
| AH main line, log loss | 0.99075 | 0.99084 | 0.99059 | 0.99067 | -0.09 (-0.30 to +0.12) | +0.16 (+0.02 to +0.30) better | +0.08 (-0.06 to +0.24) |
| AH main line, Brier | 0.61830 | 0.61837 | 0.61819 | 0.61826 | -0.07 (-0.24 to +0.10) | +0.11 (+0.02 to +0.19) better | +0.04 (-0.05 to +0.14) |
| AH all lines, log loss | 0.69668 | 0.69661 | 0.69652 | 0.69654 | +0.07 (-0.09 to +0.22) | +0.16 (+0.03 to +0.28) better | +0.14 (+0.02 to +0.26) better |
| AH all lines, Brier | 0.40940 | 0.40938 | 0.40933 | 0.40934 | +0.02 (-0.07 to +0.10) | +0.08 (+0.03 to +0.12) better | +0.06 (+0.01 to +0.11) better |
| AH draw-sensitive (0, +/-0.5), log loss | 0.69187 | 0.69167 | 0.69167 | 0.69171 | +0.21 (+0.03 to +0.36) better | +0.20 (+0.07 to +0.31) better | +0.16 (+0.04 to +0.28) better |
| 1X2, log loss | 0.95276 | 0.95250 | 0.95251 | 0.95253 | +0.26 (+0.05 to +0.45) better | +0.26 (+0.10 to +0.39) better | +0.24 (+0.05 to +0.42) better |
| 1X2, Brier | 0.56554 | 0.56543 | 0.56543 | 0.56546 | +0.11 (+0.01 to +0.19) better | +0.11 (+0.03 to +0.17) better | +0.08 (-0.01 to +0.17) |
| Double chance, log loss | 0.55858 | 0.55847 | 0.55847 | 0.55849 | +0.12 (+0.01 to +0.21) better | +0.12 (+0.04 to +0.18) better | +0.10 (+0.01 to +0.18) better |
| Double chance, Brier | 0.18851 | 0.18848 | 0.18848 | 0.18849 | +0.04 (+0.00 to +0.06) better | +0.04 (+0.01 to +0.06) better | +0.03 (-0.00 to +0.06) |

1X2 calibration slopes on all validation (home / away; context): TODAY 1.111 / 1.063; S1 1.101 / 1.050; S2 1.089 / 1.036; REF 1.090 / 1.043.

### Draw calibration

P(draw) slope / bands checked (width 0.02, 30+ matches) / failing bands (5 points and Bonferroni-clear). S1 and S2 keep the draw mass exactly, so they match today by construction.

| Period | TODAY | S1 | S2 | REF |
|---|---|---|---|---|
| Validation, all (1 Jul 2025 - 10 Oct 2026) | 1.087 / 12 / 0 | 1.087 / 12 / 0 | 1.087 / 12 / 0 | 1.055 / 13 / 0 |
| Validation, Pinnacle-priced (to 15 Jan 2026) | 1.209 / 10 / 0 | 1.209 / 10 / 0 | 1.209 / 10 / 0 | 1.175 / 11 / 0 |
| Validation, Bet365-priced (16 Jan - 10 Oct 2026) | 0.932 / 10 / 0 | 0.932 / 10 / 0 | 0.932 / 10 / 0 | 0.904 / 10 / 0 |
| Development (flattered: correction in sample) | 0.978 / 15 / 0 | 0.978 / 15 / 0 | 0.978 / 15 / 0 | 0.962 / 15 / 0 |

## Master replay

`master-new-fill-rule-v4` (today's live master) replayed with each cagey view, research C6, one slate per kickoff week, 15 matches. Offers in (1.20, 2.00]: wins, double chance 1X/X2 and every AH line -3 to +3, Pinnacle-like prices (Bet365 period: Pinnacle 1X2 margin 3.67%, AH margin 2.70%). Each view's picks scored with that view's probabilities.

### Validation, all (1 Jul 2025 - 10 Oct 2026)

| View | Picks | Tiers | Mean price | Main line | Predicted no loss | No-loss rate | Full-win rate | Flat return (indicative) | CLV |
|---|---|---|---|---|---|---|---|---|---|
| TODAY | 664 | fill 1, safe 663 | 1.23 | 0% | 84.3% | 84.8% (82.2 to 87.2) | 64.5% (61.6 to 67.2) | -0.2% (-3.2 to +2.7) | -2.54% (-2.72 to -2.36) |
| S1 | 664 | fill 1, safe 663 | 1.24 | 0% | 84.3% | 84.5% (81.8 to 87.0) | 63.3% (60.2 to 66.0) | -0.7% (-3.9 to +2.2) | -2.54% (-2.74 to -2.36) |
| S2 | 664 | fill 1, safe 663 | 1.23 | 0% | 84.8% | 84.6% (82.0 to 87.1) | 64.2% (61.2 to 66.9) | -0.3% (-3.4 to +2.5) | -2.57% (-2.74 to -2.39) |
| REF | 664 | fill 1, safe 663 | 1.23 | 0% | 84.9% | 84.6% (82.0 to 87.1) | 64.6% (61.9 to 67.2) | -0.3% (-3.3 to +2.5) | -2.49% (-2.67 to -2.32) |

| View vs today | Picks changed (share) | Same match, other bet | of which other side | Matches only today / only view | Safe -> fill / fill -> safe | No-loss rate diff | Full-win rate diff | Return diff | CLV diff |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 49 (7.4%) | 28 | 11 | 21 / 21 | 0 / 0 | -0.3 pts (-1.2 to +0.6) | -1.2 pts (-2.3 to -0.1) lower | -0.6 pts (-1.7 to +0.5) | +0.00 pts (-0.08 to +0.09) |
| S2 | 55 (8.3%) | 48 | 4 | 7 / 7 | 0 / 0 | -0.2 pts (-0.6 to +0.3) | -0.3 pts (-1.1 to +0.5) | -0.2 pts (-0.9 to +0.5) | -0.02 pts (-0.08 to +0.03) |
| REF | 38 (5.7%) | 30 | 6 | 8 / 8 | 0 / 0 | -0.2 pts (-0.7 to +0.3) | +0.2 pts (-0.5 to +0.8) | -0.1 pts (-0.8 to +0.5) | +0.05 pts (-0.02 to +0.14) |

Calibration on each view's own picks (bands: checked / more than 5 points off / failing, i.e. 5 points and Bonferroni-clear):

| View | No loss: forecast / observed | No-loss slope | No-loss bands | Profit: forecast / observed | Profit slope | Profit bands |
|---|---|---|---|---|---|---|
| TODAY | 84.3% / 84.8% | 1.611 | 1 / 0 / 0 | 64.7% / 65.4% | 1.023 | 2 / 1 / 0 |
| S1 | 84.3% / 84.5% | 1.575 | 1 / 0 / 0 | 64.4% / 64.0% | 1.211 | 2 / 0 / 0 |
| S2 | 84.8% / 84.6% | 1.380 | 1 / 0 / 0 | 66.3% / 66.6% | 0.926 | 3 / 1 / 0 |
| REF | 84.9% / 84.6% | 1.467 | 1 / 0 / 0 | 65.4% / 65.8% | 0.794 | 3 / 2 / 0 |

S1 bet changes on matches both lists picked (most common; today -> S1):

| Change | Picks |
|---|---|
| AH away +1.00 -> AH away +1.25 | 6 |
| AH home +2.00 -> AH away +0.00 | 5 |
| AH away +2.00 -> AH home +0.00 | 4 |
| AH home -0.75 -> AH home -1.00 | 3 |
| AH home -0.50 -> AH home -1.00 | 1 |
| AH home +0.50 -> AH home +0.25 | 1 |
| AH home +1.25 -> AH home +1.00 | 1 |
| AH home +1.00 -> AH home +1.25 | 1 |
| AH away +1.00 -> AH home +1.00 | 1 |
| AH home +2.25 -> AH home +2.00 | 1 |
| AH away +1.25 -> AH away +1.00 | 1 |
| AH home +1.00 -> AH away +1.00 | 1 |
| AH away +0.50 -> AH away +0.00 | 1 |
| AH home +0.25 -> AH home +0.00 | 1 |

Tier moves on the same match: none; tiers of matches only today picked: {'safe': 21}; only S1 picked: {'safe': 21}.

### Validation, Pinnacle-priced (to 15 Jan 2026)

| View | Picks | Tiers | Mean price | Main line | Predicted no loss | No-loss rate | Full-win rate | Flat return (indicative) | CLV |
|---|---|---|---|---|---|---|---|---|---|
| TODAY | 306 | fill 1, safe 305 | 1.23 | 0% | 84.6% | 84.0% (79.1 to 88.2) | 65.0% (60.7 to 69.3) | -1.0% (-6.6 to +3.9) | -2.53% (-2.76 to -2.31) |
| S1 | 306 | fill 1, safe 305 | 1.23 | 0% | 84.6% | 83.0% (78.1 to 87.3) | 63.7% (59.2 to 67.9) | -2.3% (-8.0 to +2.6) | -2.53% (-2.80 to -2.26) |
| S2 | 306 | fill 1, safe 305 | 1.23 | 0% | 85.1% | 84.3% (79.4 to 88.4) | 65.0% (60.7 to 69.0) | -0.7% (-6.2 to +4.1) | -2.51% (-2.75 to -2.27) |
| REF | 306 | fill 1, safe 305 | 1.23 | 0% | 85.1% | 84.3% (79.4 to 88.4) | 65.0% (60.9 to 68.8) | -0.7% (-6.3 to +4.0) | -2.51% (-2.76 to -2.27) |

| View vs today | Picks changed (share) | Same match, other bet | of which other side | Matches only today / only view | Safe -> fill / fill -> safe | No-loss rate diff | Full-win rate diff | Return diff | CLV diff |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 25 (8.2%) | 12 | 4 | 13 / 13 | 0 / 0 | -1.0 pts (-2.1 to +0.0) | -1.3 pts (-3.2 to +0.6) | -1.4 pts (-2.8 to -0.2) lower | +0.00 pts (-0.12 to +0.11) |
| S2 | 23 (7.5%) | 21 | 3 | 2 / 2 | 0 / 0 | +0.3 pts (+0.0 to +1.0) | +0.0 pts (-1.3 to +1.2) | +0.3 pts (-0.3 to +1.3) | +0.02 pts (-0.02 to +0.07) |
| REF | 9 (2.9%) | 7 | 2 | 2 / 2 | 0 / 0 | +0.3 pts (+0.0 to +1.0) | +0.0 pts (-0.9 to +0.9) | +0.3 pts (-0.3 to +1.2) | +0.03 pts (-0.04 to +0.11) |

Calibration on each view's own picks (bands: checked / more than 5 points off / failing, i.e. 5 points and Bonferroni-clear):

| View | No loss: forecast / observed | No-loss slope | No-loss bands | Profit: forecast / observed | Profit slope | Profit bands |
|---|---|---|---|---|---|---|
| TODAY | 84.6% / 84.0% | 2.188 | 1 / 0 / 0 | 64.9% / 66.0% | 1.252 | 2 / 0 / 0 |
| S1 | 84.6% / 83.0% | 2.631 | 1 / 0 / 0 | 64.3% / 64.1% | 1.231 | 2 / 1 / 0 |
| S2 | 85.1% / 84.3% | 1.994 | 1 / 0 / 0 | 66.5% / 67.3% | 0.812 | 1 / 0 / 0 |
| REF | 85.1% / 84.3% | 1.988 | 1 / 0 / 0 | 65.4% / 66.0% | 1.396 | 1 / 0 / 0 |

### Validation, Bet365-priced (16 Jan - 10 Oct 2026)

| View | Picks | Tiers | Mean price | Main line | Predicted no loss | No-loss rate | Full-win rate | Flat return (indicative) | CLV |
|---|---|---|---|---|---|---|---|---|---|
| TODAY | 358 | safe 358 | 1.24 | 0% | 84.1% | 85.5% (82.6 to 88.0) | 64.0% (60.3 to 67.5) | +0.6% (-2.9 to +3.7) | -2.55% (-2.83 to -2.28) |
| S1 | 358 | safe 358 | 1.24 | 0% | 84.1% | 85.8% (83.2 to 88.0) | 62.8% (59.0 to 66.6) | +0.7% (-2.5 to +3.6) | -2.55% (-2.82 to -2.28) |
| S2 | 358 | safe 358 | 1.23 | 0% | 84.6% | 84.9% (82.2 to 87.3) | 63.4% (59.6 to 66.9) | -0.1% (-3.3 to +3.0) | -2.61% (-2.90 to -2.35) |
| REF | 358 | safe 358 | 1.24 | 0% | 84.7% | 84.9% (82.2 to 87.3) | 64.2% (60.6 to 67.7) | +0.1% (-3.2 to +3.1) | -2.47% (-2.73 to -2.24) |

| View vs today | Picks changed (share) | Same match, other bet | of which other side | Matches only today / only view | Safe -> fill / fill -> safe | No-loss rate diff | Full-win rate diff | Return diff | CLV diff |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 24 (6.7%) | 16 | 7 | 8 / 8 | 0 / 0 | +0.3 pts (-1.1 to +1.9) | -1.1 pts (-2.4 to +0.0) | +0.1 pts (-1.5 to +1.9) | -0.00 pts (-0.12 to +0.13) |
| S2 | 32 (8.9%) | 27 | 1 | 5 / 5 | 0 / 0 | -0.6 pts (-1.4 to +0.0) | -0.6 pts (-1.7 to +0.5) | -0.6 pts (-1.8 to +0.2) | -0.06 pts (-0.17 to +0.03) |
| REF | 29 (8.1%) | 23 | 4 | 6 / 6 | 0 / 0 | -0.6 pts (-1.4 to +0.0) | +0.3 pts (-0.6 to +1.2) | -0.4 pts (-1.4 to +0.3) | +0.08 pts (-0.05 to +0.22) |

Calibration on each view's own picks (bands: checked / more than 5 points off / failing, i.e. 5 points and Bonferroni-clear):

| View | No loss: forecast / observed | No-loss slope | No-loss bands | Profit: forecast / observed | Profit slope | Profit bands |
|---|---|---|---|---|---|---|
| TODAY | 84.1% / 85.5% | 1.012 | 1 / 0 / 0 | 64.5% / 64.8% | 0.833 | 2 / 1 / 0 |
| S1 | 84.1% / 85.8% | 0.409 | 1 / 0 / 0 | 64.5% / 64.0% | 1.199 | 2 / 0 / 0 |
| S2 | 84.6% / 84.9% | 0.581 | 1 / 0 / 0 | 66.2% / 65.9% | 1.023 | 2 / 0 / 0 |
| REF | 84.7% / 84.9% | 0.810 | 1 / 0 / 0 | 65.5% / 65.6% | 0.441 | 2 / 1 / 0 |

### Development (flattered: correction in sample)

| View | Picks | Tiers | Mean price | Main line | Predicted no loss | No-loss rate | Full-win rate | Flat return (indicative) | CLV |
|---|---|---|---|---|---|---|---|---|---|
| TODAY | 1533 | fill 6, safe 1527 | 1.23 | 0% | 84.5% | 87.1% (85.5 to 88.7) | 65.2% (62.5 to 67.9) | +2.1% (+0.0 to +4.1) | -2.33% (-2.52 to -2.12) |
| S1 | 1533 | fill 6, safe 1527 | 1.23 | 0% | 84.6% | 86.7% (85.1 to 88.3) | 64.7% (62.1 to 67.3) | +1.7% (-0.4 to +3.7) | -2.17% (-2.36 to -1.97) |
| S2 | 1533 | fill 6, safe 1527 | 1.23 | 0% | 84.8% | 86.9% (85.4 to 88.4) | 65.0% (62.3 to 67.5) | +1.9% (-0.1 to +3.8) | -2.39% (-2.58 to -2.19) |
| REF | 1533 | fill 6, safe 1527 | 1.23 | 0% | 84.8% | 87.0% (85.3 to 88.5) | 65.0% (62.3 to 67.6) | +1.9% (-0.1 to +3.9) | -2.35% (-2.54 to -2.14) |

| View vs today | Picks changed (share) | Same match, other bet | of which other side | Matches only today / only view | Safe -> fill / fill -> safe | No-loss rate diff | Full-win rate diff | Return diff | CLV diff |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 125 (8.2%) | 53 | 20 | 72 / 72 | 0 / 0 | -0.4 pts (-1.0 to +0.2) | -0.5 pts (-1.4 to +0.3) | -0.4 pts (-1.2 to +0.3) | +0.16 pts (+0.07 to +0.26) higher |
| S2 | 81 (5.3%) | 59 | 8 | 22 / 22 | 0 / 0 | -0.2 pts (-0.5 to +0.1) | -0.3 pts (-0.8 to +0.3) | -0.2 pts (-0.6 to +0.2) | -0.06 pts (-0.11 to -0.01) lower |
| REF | 52 (3.4%) | 42 | 6 | 10 / 10 | 0 / 0 | -0.1 pts (-0.3 to +0.0) | -0.2 pts (-0.6 to +0.2) | -0.2 pts (-0.4 to +0.1) | -0.02 pts (-0.05 to +0.01) |

Calibration on each view's own picks (bands: checked / more than 5 points off / failing, i.e. 5 points and Bonferroni-clear):

| View | No loss: forecast / observed | No-loss slope | No-loss bands | Profit: forecast / observed | Profit slope | Profit bands |
|---|---|---|---|---|---|---|
| TODAY | 84.5% / 87.1% | 0.659 | 1 / 0 / 0 | 64.7% / 65.9% | 1.214 | 3 / 0 / 0 |
| S1 | 84.6% / 86.7% | 0.595 | 1 / 0 / 0 | 64.5% / 65.5% | 1.198 | 3 / 1 / 0 |
| S2 | 84.8% / 86.9% | 0.740 | 1 / 0 / 0 | 65.3% / 66.2% | 0.997 | 4 / 0 / 0 |
| REF | 84.8% / 87.0% | 0.689 | 1 / 0 / 0 | 65.0% / 65.9% | 1.012 | 4 / 0 / 0 |

## Edges at the main-line price (indicative)

Main AH line, both sides, at the (Pinnacle or Pinnacle-like) main-line price: offers each view prices with a positive expected return, and how they settled. Prices are untimestamped, so this is indicative only.

Validation, all (1 Jul 2025 - 10 Oct 2026):

| View | Positive-edge offers | Mean edge | Return | No-loss rate | CLV | Positive under the view but not today |
|---|---|---|---|---|---|---|
| TODAY | 292 | +1.77% | -6.0% (-16.7 to +5.5) | 54.5% (47.9 to 60.9) | -3.31% (-4.31 to -2.25) | - |
| S1 | 249 | +1.52% | -4.2% (-16.1 to +7.8) | 54.6% (47.8 to 61.3) | -3.00% (-3.99 to -1.88) | 18: return -11.2% (-51.2 to +26.3), CLV -1.00% (-3.81 to +1.88) |
| S2 | 337 | +1.89% | -3.7% (-14.9 to +7.6) | 54.9% (48.5 to 61.4) | -3.30% (-4.21 to -2.37) | 52: return +5.8% (-22.7 to +34.8), CLV -3.06% (-4.92 to -1.14) |
| REF | 336 | +1.95% | -3.0% (-13.0 to +7.8) | 56.5% (50.3 to 62.7) | -3.13% (-4.09 to -2.16) | 52: return +6.7% (-13.3 to +26.3), CLV -2.70% (-4.76 to -0.77) |

Validation, Pinnacle-priced (to 15 Jan 2026):

| View | Positive-edge offers | Mean edge | Return | No-loss rate | CLV | Positive under the view but not today |
|---|---|---|---|---|---|---|
| TODAY | 148 | +1.84% | -5.8% (-20.1 to +7.4) | 56.8% (48.2 to 65.5) | -3.24% (-4.24 to -2.12) | - |
| S1 | 124 | +1.52% | +1.4% (-13.2 to +15.5) | 60.5% (52.5 to 68.5) | -3.38% (-4.33 to -2.26) | 6: return -39.2% (-100.0 to +30.2), CLV -1.85% (-3.67 to -0.05) |
| S2 | 166 | +2.02% | -3.2% (-17.9 to +9.8) | 57.8% (50.0 to 65.8) | -3.39% (-4.26 to -2.38) | 19: return +12.1% (-23.5 to +43.8), CLV -4.42% (-7.27 to -1.99) |
| REF | 174 | +1.99% | -6.2% (-19.9 to +5.7) | 56.9% (48.7 to 64.5) | -3.36% (-4.23 to -2.40) | 28: return -8.0% (-31.3 to +16.6), CLV -3.65% (-6.77 to -1.20) |

Validation, Bet365-priced (16 Jan - 10 Oct 2026):

| View | Positive-edge offers | Mean edge | Return | No-loss rate | CLV | Positive under the view but not today |
|---|---|---|---|---|---|---|
| TODAY | 144 | +1.70% | -6.3% (-23.1 to +11.8) | 52.1% (42.4 to 62.6) | -3.38% (-5.17 to -1.50) | - |
| S1 | 125 | +1.52% | -9.7% (-26.8 to +9.1) | 48.8% (39.6 to 59.0) | -2.62% (-4.37 to -0.84) | 12: return +2.8% (-42.3 to +46.7), CLV -0.58% (-4.60 to +4.04) |
| S2 | 171 | +1.77% | -4.2% (-19.8 to +12.8) | 52.0% (42.9 to 61.7) | -3.21% (-4.81 to -1.49) | 33: return +2.3% (-36.6 to +47.4), CLV -2.29% (-4.68 to +0.55) |
| REF | 162 | +1.90% | +0.5% (-14.4 to +17.0) | 56.2% (47.0 to 65.8) | -2.88% (-4.55 to -1.06) | 24: return +23.9% (-8.7 to +52.1), CLV -1.59% (-4.16 to +1.38) |

## By league and by line size (validation; for spotting inconsistencies only)

| League | Fixtures | S1 AH all gain | S1 margin gain | REF AH all gain |
|---|---|---|---|---|
| Bundesliga | 335 | +0.24 (-0.04 to +0.55) | +0.54 (+0.00 to +1.16) better | +0.21 (-0.85 to +1.21) |
| EPL | 431 | -0.13 (-0.43 to +0.15) | -0.41 (-0.91 to +0.08) | +0.35 (-0.46 to +1.13) |
| Eredivisie | 141 | -0.05 (-0.84 to +0.60) | -0.26 (-1.47 to +0.99) | +0.91 (-0.76 to +2.23) |
| LaLiga | 442 | +0.06 (-0.17 to +0.29) | -0.33 (-0.76 to +0.12) | +0.40 (-0.44 to +1.26) |
| Ligue1 | 353 | -0.19 (-0.60 to +0.19) | -0.42 (-1.14 to +0.25) | -0.09 (-1.20 to +1.01) |
| PrimeiraLiga | 152 | +0.42 (-0.12 to +0.98) | +0.97 (-0.39 to +2.41) | +0.27 (-0.87 to +1.48) |
| SerieA | 432 | -0.00 (-0.30 to +0.28) | -0.06 (-0.59 to +0.45) | +0.09 (-0.75 to +0.88) |
| SuperLig | 128 | +0.33 (-0.18 to +0.84) | +0.23 (-0.80 to +1.22) | +1.63 (+0.46 to +2.51) better |

| |Main AH line| | Fixtures | S1 AH all gain | S1 margin gain | REF AH all gain |
|---|---|---|---|---|
| 0 to 0.25 | 948 | +0.09 (+0.02 to +0.14) better | +0.13 (+0.03 to +0.22) better | +0.27 (-0.26 to +0.82) |
| 0.5 to 0.75 | 792 | -0.20 (-0.39 to -0.01) worse | -0.30 (-0.60 to +0.01) | +0.32 (-0.51 to +1.10) |
| 1.0 to 1.25 | 397 | +0.30 (-0.11 to +0.69) | +0.10 (-0.67 to +0.85) | +0.53 (-0.37 to +1.46) |
| 1.5 and above | 277 | +0.14 (-0.56 to +0.83) | -0.36 (-1.79 to +1.11) | +0.19 (-0.89 to +1.21) |

Master picks by league (validation):

| League | Today picks | S1 picks | S1 picks changed | Today return | S1 return |
|---|---|---|---|---|---|
| Bundesliga | 60 | 60 | 3 | +0.1% | -2.0% |
| EPL | 107 | 104 | 11 | +4.6% | +4.9% |
| Eredivisie | 30 | 29 | 1 | -0.6% | -1.0% |
| LaLiga | 142 | 141 | 9 | -5.6% | -5.9% |
| Ligue1 | 81 | 84 | 5 | -4.2% | -5.1% |
| PrimeiraLiga | 50 | 49 | 3 | -11.0% | -14.3% |
| SerieA | 175 | 175 | 13 | +5.6% | +5.4% |
| SuperLig | 19 | 22 | 4 | +6.9% | +7.7% |

## Notes

- Prices: the files quote 1X2 and one main AH line. Every other AH line and double chance is priced from M (the proportional market grid) with Pinnacle's average AH margin; in the Bet365 period wins and the main line are Pinnacle-like too. Returns and edges on those bets are indicative; CLV compares them with the closing power grid, also estimated off the main line.
- The pre-match prices in the files are untimestamped, so edges and CLV are indicative.
- The replay offers wins, double chance 1X/X2 and the AH ladder; Over 1.5 and double chance 12 are left out (the transform does not change them), so the replayed lists are close to, not identical with, live lists.
- Training rows before 1 Jul 2025 are the cagey correction's own training rows (in sample).
- Subgroup tables (league, line size) are for spotting inconsistencies only; no claim rests on them.
- No holdout row was read (both holdouts are dropped before any row is built; the script refuses otherwise).
