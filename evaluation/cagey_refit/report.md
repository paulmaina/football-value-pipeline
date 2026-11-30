# Cagey correction: walk-forward refit (offline)

`cagey-refit-walk-forward-v1`, commit `8469a8211661cd3e9fdf6f80fdca0840db69a271`; plan Phase 3d. Offline evaluation only: the live cagey tier, its correction switch, the master and every shortlist are unchanged. Rebuild: `python scripts/cagey_refit_walk_forward.py --output evaluation/cagey_refit`.

## Verdict

- **R1 expanding refit: ABOUT THE SAME** compared with the current cagey tier. AH all lines log-loss gain x1000 +0.02 (-0.09 to +0.13) on 2439 fixtures (46 weeks); calibration of no-loss and profit events passes.
- **R2 rolling 2-season refit: ABOUT THE SAME** compared with the current cagey tier. AH all lines log-loss gain x1000 +0.15 (-0.24 to +0.50) on 2439 fixtures (46 weeks); calibration of no-loss and profit events passes.

Rule, fixed before any figure was computed: clearly better needs the pooled AH-all-lines gain interval entirely above zero and calibration passing; worse when the interval is entirely below zero; otherwise about the same.

Step 4: neither refit is clearly better than the current cagey tier, so neither is proposed as a cagey candidate. The current correction stays as it is; nothing is switched on.

## Step 1: the current correction

The live domestic cagey tier (D_pow2) starts from the margin-free Pinnacle score grid (fit B: 1X2, O/U 2.5 and the main AH line, margin removed by the power method). That grid overstates big goal margins, so the correction re-estimates two probabilities, P(|margin| >= 2) and P(|margin| >= 3), each with a logistic regression on four standardised inputs: the grid's own logit for that tail, P(over 2.5), |P(home) - P(away)| and P(draw). The grid is rescaled by margin class (|m| <= 1, = 2, >= 3), each class keeping its shape and home/away split, so every AH line, the 1X2 and double chance are priced from one corrected grid. The 1X2 is then set separately: logit(draw) = logit(power quote draw) + a + b (f - 0.5), f the favourite's quote probability, home and away sharing the rest in the quote's ratio (a +0.0291, b -0.0609). Ten fitted parameters per target (intercept and four coefficients, plus the standardisation) and two for the 1X2.

Fitted on 10,956 matches of the eight leagues, 2021-08-06 to 2025-06-01 (everything before 2025-07-01), on Pinnacle's closing prices from football-data.co.uk. Model `cagey-correction-through-2425-power-1x2-v1`. It is therefore in sample on 2021/22 to 2024/25 and out of sample from 1 Jul 2025.

## Step 2: refits

- R1 expanding: every admissible match before the first day of each test month. R2 rolling: only the two years before it (two seasons). Same functional form as today: both tail regressions and the 1X2 rule refitted on exactly the same rows. One refit per calendar month, before the month starts.
- Training rows are the production ones (Pinnacle closing prices, the last pre-kickoff prices). From 16 Jan 2026 the files hold no Pinnacle prices, so Bet365's closing prices with the margin removed stand in.
- The locked holdout (Eredivisie, Primeira Liga, Super Lig, 16 Jan - 10 Oct 2026) and the forward holdout (all eight leagues from 11 Oct 2026) are dropped before any row is built: never fitted on, never scored (1,047 rows dropped).
- Check: R1's July 2025 refit reproduces the live model (same training rows: yes; largest parameter gap 0.0e+00).

| Refit | Matches | of which Bet365 | First | Last | P2 grid-logit coef | P3 grid-logit coef | 1X2 a | 1X2 b |
|---|---|---|---|---|---|---|---|---|
| current | 10,956 | 0 | 2021-08-06 | 2025-06-01 | +0.449 | +0.285 | +0.029 | -0.061 |
| R1 2025-08-01 | 10,956 | 0 | 2021-08-06 | 2025-06-01 | +0.449 | +0.285 | +0.029 | -0.061 |
| R2 2025-08-01 | 5,408 | 0 | 2023-08-11 | 2025-06-01 | +0.296 | +0.147 | +0.074 | -0.094 |
| R1 2025-09-01 | 11,179 | 0 | 2021-08-06 | 2025-08-31 | +0.433 | +0.226 | +0.027 | -0.076 |
| R2 2025-09-01 | 5,433 | 0 | 2023-09-01 | 2025-08-31 | +0.332 | +0.129 | +0.069 | -0.123 |
| R1 2025-10-01 | 11,420 | 0 | 2021-08-06 | 2025-09-30 | +0.457 | +0.216 | +0.028 | -0.070 |
| R2 2025-10-01 | 5,384 | 0 | 2023-10-01 | 2025-09-30 | +0.355 | +0.186 | +0.067 | +0.014 |
| R1 2025-11-01 | 11,658 | 0 | 2021-08-06 | 2025-10-31 | +0.432 | +0.159 | +0.029 | -0.088 |
| R2 2025-11-01 | 5,372 | 0 | 2023-11-02 | 2025-10-31 | +0.384 | +0.133 | +0.069 | +0.053 |
| R1 2025-12-01 | 11,903 | 0 | 2021-08-06 | 2025-11-30 | +0.451 | +0.173 | +0.028 | -0.086 |
| R2 2025-12-01 | 5,397 | 0 | 2023-12-01 | 2025-11-30 | +0.390 | +0.111 | +0.064 | +0.037 |
| R1 2026-01-01 | 12,161 | 0 | 2021-08-06 | 2025-12-30 | +0.410 | +0.095 | +0.030 | -0.114 |
| R2 2026-01-01 | 5,320 | 0 | 2024-01-01 | 2025-12-30 | +0.233 | -0.053 | +0.065 | -0.025 |
| R1 2026-02-01 | 12,397 | 122 | 2021-08-06 | 2026-01-31 | +0.411 | +0.106 | +0.035 | -0.094 |
| R2 2026-02-01 | 5,295 | 122 | 2024-02-01 | 2026-01-31 | +0.219 | +0.099 | +0.061 | +0.037 |
| R1 2026-03-01 | 12,587 | 312 | 2021-08-06 | 2026-02-28 | +0.431 | +0.128 | +0.035 | -0.108 |
| R2 2026-03-01 | 5,176 | 312 | 2024-03-01 | 2026-02-28 | +0.237 | +0.145 | +0.056 | -0.024 |
| R1 2026-04-01 | 12,752 | 477 | 2021-08-06 | 2026-03-22 | +0.467 | +0.160 | +0.034 | -0.088 |
| R2 2026-04-01 | 5,061 | 477 | 2024-04-01 | 2026-03-22 | +0.263 | +0.069 | +0.055 | +0.023 |
| R1 2026-05-01 | 12,930 | 655 | 2021-08-06 | 2026-04-27 | +0.472 | +0.183 | +0.037 | -0.111 |
| R2 2026-05-01 | 4,925 | 655 | 2024-05-02 | 2026-04-27 | +0.302 | +0.223 | +0.053 | -0.055 |
| R1 2026-08-01 | 13,115 | 840 | 2021-08-06 | 2026-05-24 | +0.421 | +0.154 | +0.037 | -0.093 |
| R2 2026-08-01 | 4,846 | 840 | 2024-08-09 | 2026-05-24 | +0.166 | +0.172 | +0.049 | -0.060 |
| R1 2026-09-01 | 13,212 | 937 | 2021-08-06 | 2026-08-31 | +0.421 | +0.111 | +0.036 | -0.099 |
| R2 2026-09-01 | 4,727 | 937 | 2024-09-01 | 2026-08-31 | +0.180 | +0.009 | +0.040 | -0.076 |
| R1 2026-10-01 | 13,365 | 1090 | 2021-08-06 | 2026-09-20 | +0.436 | +0.196 | +0.037 | -0.114 |
| R2 2026-10-01 | 4,613 | 1090 | 2024-10-04 | 2026-09-20 | +0.253 | +0.366 | +0.039 | -0.105 |

## Step 3: evaluation

Test fixtures: 2,439, 2025-08-08 to 2026-10-10 (validation, Pinnacle: 1,319; retrospective, Bet365 with the margin removed, five big leagues: 1,120). Inputs: the period bookmaker's pre-match prices, as the harness scores. Gains are CUR minus the view, x1000, so positive means the view is better than the current cagey tier; 95% intervals resample whole kickoff weeks (2,000 draws). "better" / "worse" mark intervals clear of zero.

### All test fixtures

| Metric | P | CUR | R1 | R2 | R1 gain vs CUR (x1000) | R2 gain vs CUR (x1000) | P gain vs CUR (x1000) |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.84520 | 1.84158 | 1.84150 | 1.84110 | +0.08 (-0.45 to +0.63) | +0.48 (-0.94 to +1.80) | -3.62 (-6.55 to -0.86) worse |
| Goal margin, Brier | 0.80900 | 0.80796 | 0.80788 | 0.80771 | +0.08 (-0.06 to +0.23) | +0.25 (-0.23 to +0.71) | -1.04 (-1.99 to -0.11) worse |
| AH main line, log loss | 0.98119 | 0.98004 | 0.97984 | 0.97986 | +0.20 (-0.08 to +0.52) | +0.18 (-0.43 to +0.85) | -1.15 (-2.81 to +0.52) |
| AH main line, Brier | 0.61339 | 0.61282 | 0.61269 | 0.61265 | +0.12 (-0.05 to +0.32) | +0.17 (-0.26 to +0.61) | -0.57 (-1.72 to +0.57) |
| AH all lines, log loss | 0.69849 | 0.69720 | 0.69718 | 0.69705 | +0.02 (-0.09 to +0.13) | +0.15 (-0.24 to +0.50) | -1.29 (-2.18 to -0.46) worse |
| AH all lines, Brier | 0.40958 | 0.40897 | 0.40895 | 0.40888 | +0.02 (-0.03 to +0.09) | +0.09 (-0.11 to +0.28) | -0.60 (-1.00 to -0.21) worse |
| AH draw-sensitive (0, +/-0.5), log loss | 0.70473 | 0.70432 | 0.70432 | 0.70431 | +0.01 (-0.04 to +0.05) | +0.01 (-0.31 to +0.35) | -0.41 (-0.86 to +0.07) |
| 1X2, log loss | 0.97139 | 0.97074 | 0.97073 | 0.97062 | +0.01 (-0.08 to +0.09) | +0.12 (-0.52 to +0.80) | -0.65 (-1.37 to +0.06) |
| 1X2, Brier | 0.57774 | 0.57745 | 0.57744 | 0.57743 | +0.01 (-0.04 to +0.06) | +0.02 (-0.36 to +0.40) | -0.28 (-0.61 to +0.04) |
| Double chance, log loss | 0.56823 | 0.56792 | 0.56792 | 0.56792 | +0.01 (-0.04 to +0.05) | +0.01 (-0.31 to +0.35) | -0.31 (-0.64 to +0.02) |
| Double chance, Brier | 0.19258 | 0.19248 | 0.19248 | 0.19248 | +0.00 (-0.01 to +0.02) | +0.01 (-0.12 to +0.13) | -0.09 (-0.20 to +0.01) |

### Validation only

| Metric | P | CUR | R1 | R2 | R1 gain vs CUR (x1000) | R2 gain vs CUR (x1000) | P gain vs CUR (x1000) |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.83633 | 1.83334 | 1.83338 | 1.83370 | -0.04 (-0.40 to +0.29) | -0.36 (-2.29 to +1.49) | -2.99 (-6.36 to +0.48) |
| Goal margin, Brier | 0.80670 | 0.80594 | 0.80591 | 0.80591 | +0.03 (-0.08 to +0.14) | +0.02 (-0.69 to +0.73) | -0.76 (-1.77 to +0.29) |
| AH main line, log loss | 0.97843 | 0.97761 | 0.97747 | 0.97757 | +0.14 (-0.16 to +0.43) | +0.04 (-0.74 to +0.85) | -0.82 (-2.77 to +1.35) |
| AH main line, Brier | 0.61084 | 0.61048 | 0.61039 | 0.61039 | +0.09 (-0.11 to +0.28) | +0.08 (-0.50 to +0.68) | -0.36 (-1.71 to +1.10) |
| AH all lines, log loss | 0.68915 | 0.68801 | 0.68804 | 0.68810 | -0.03 (-0.11 to +0.05) | -0.09 (-0.63 to +0.44) | -1.14 (-2.20 to -0.02) worse |
| AH all lines, Brier | 0.40359 | 0.40314 | 0.40316 | 0.40320 | -0.01 (-0.07 to +0.04) | -0.06 (-0.36 to +0.22) | -0.45 (-0.91 to +0.05) |
| AH draw-sensitive (0, +/-0.5), log loss | 0.68956 | 0.68887 | 0.68887 | 0.68880 | -0.00 (-0.04 to +0.03) | +0.07 (-0.51 to +0.66) | -0.70 (-1.32 to +0.05) |
| 1X2, log loss | 0.95595 | 0.95487 | 0.95489 | 0.95454 | -0.02 (-0.08 to +0.04) | +0.33 (-0.81 to +1.52) | -1.08 (-2.05 to -0.04) worse |
| 1X2, Brier | 0.56784 | 0.56737 | 0.56737 | 0.56729 | -0.00 (-0.04 to +0.03) | +0.08 (-0.60 to +0.76) | -0.48 (-0.88 to -0.08) worse |
| Double chance, log loss | 0.56003 | 0.55953 | 0.55953 | 0.55946 | -0.00 (-0.04 to +0.03) | +0.07 (-0.51 to +0.66) | -0.50 (-0.95 to -0.03) worse |
| Double chance, Brier | 0.18928 | 0.18912 | 0.18912 | 0.18910 | -0.00 (-0.01 to +0.01) | +0.03 (-0.20 to +0.25) | -0.16 (-0.29 to -0.03) worse |

### Retrospective only

| Metric | P | CUR | R1 | R2 | R1 gain vs CUR (x1000) | R2 gain vs CUR (x1000) | P gain vs CUR (x1000) |
|---|---|---|---|---|---|---|---|
| Goal margin, log loss | 1.85565 | 1.85130 | 1.85108 | 1.84983 | +0.22 (-0.84 to +1.33) | +1.47 (-0.56 to +3.70) | -4.36 (-9.32 to +0.73) |
| Goal margin, Brier | 0.81172 | 0.81034 | 0.81020 | 0.80982 | +0.15 (-0.12 to +0.45) | +0.52 (-0.03 to +1.13) | -1.38 (-3.04 to +0.29) |
| AH main line, log loss | 0.98445 | 0.98291 | 0.98263 | 0.98256 | +0.28 (-0.23 to +0.89) | +0.35 (-0.56 to +1.50) | -1.54 (-4.30 to +1.09) |
| AH main line, Brier | 0.61639 | 0.61558 | 0.61541 | 0.61530 | +0.17 (-0.14 to +0.54) | +0.28 (-0.28 to +0.96) | -0.81 (-2.70 to +0.95) |
| AH all lines, log loss | 0.70949 | 0.70802 | 0.70795 | 0.70759 | +0.07 (-0.12 to +0.28) | +0.43 (-0.08 to +0.96) | -1.47 (-2.92 to -0.02) worse |
| AH all lines, Brier | 0.41662 | 0.41584 | 0.41577 | 0.41557 | +0.07 (-0.04 to +0.18) | +0.27 (+0.04 to +0.52) better | -0.79 (-1.53 to -0.10) worse |
| AH draw-sensitive (0, +/-0.5), log loss | 0.72259 | 0.72252 | 0.72251 | 0.72259 | +0.01 (-0.06 to +0.09) | -0.06 (-0.33 to +0.20) | -0.07 (-0.74 to +0.52) |
| 1X2, log loss | 0.98957 | 0.98943 | 0.98939 | 0.98956 | +0.03 (-0.13 to +0.20) | -0.13 (-0.68 to +0.41) | -0.14 (-1.16 to +0.72) |
| 1X2, Brier | 0.58938 | 0.58933 | 0.58931 | 0.58938 | +0.02 (-0.07 to +0.12) | -0.05 (-0.36 to +0.24) | -0.05 (-0.56 to +0.40) |
| Double chance, log loss | 0.57789 | 0.57781 | 0.57780 | 0.57787 | +0.01 (-0.06 to +0.09) | -0.06 (-0.33 to +0.20) | -0.08 (-0.55 to +0.31) |
| Double chance, Brier | 0.19646 | 0.19644 | 0.19644 | 0.19646 | +0.01 (-0.02 to +0.04) | -0.02 (-0.12 to +0.08) | -0.02 (-0.19 to +0.13) |

1X2 calibration slopes (home / away; context): P 1.128 / 1.087; CUR 1.103 / 1.063; R1 1.102 / 1.063; R2 1.110 / 1.068.

### Calibration of no-loss and profit probabilities

Events: every bettable AH line (odds 1.20-2.00, Pinnacle-priced) on the side CUR rates best, one no-loss event per family and one profit event per threshold; narrow = P(|margin| <= 1). Slope passes inside 0.90-1.10 or closer to 1 than CUR's (relative rule). A band fails when more than 5 points off and Bonferroni-clear.

| Events | View | n | Forecast | Observed | Slope | Slope passes | Bands: checked / >5 pts / failing | Result |
|---|---|---|---|---|---|---|---|---|
| narrow | P | 2439 | 60.3% | 64.5% | 1.222 | no | 5 / 1 / 1 | fail |
| narrow | CUR | 2439 | 62.6% | 64.5% | 1.128 | no | 5 / 0 / 0 | fail |
| narrow | R1 | 2439 | 62.6% | 64.5% | 1.120 | yes | 5 / 0 / 0 | pass |
| narrow | R2 | 2439 | 63.2% | 64.5% | 1.068 | yes | 5 / 0 / 0 | pass |
| no_loss | P | 4819 | 66.2% | 67.3% | 1.044 | yes | 5 / 0 / 0 | pass |
| no_loss | CUR | 4819 | 67.2% | 67.3% | 0.989 | yes | 5 / 0 / 0 | pass |
| no_loss | R1 | 4819 | 67.2% | 67.3% | 0.991 | yes | 5 / 0 / 0 | pass |
| no_loss | R2 | 4819 | 67.5% | 67.3% | 0.974 | yes | 5 / 0 / 0 | pass |
| profit | P | 4965 | 62.2% | 62.8% | 1.092 | yes | 6 / 0 / 0 | pass |
| profit | CUR | 4965 | 63.1% | 62.8% | 1.032 | yes | 6 / 0 / 0 | pass |
| profit | R1 | 4965 | 63.1% | 62.8% | 1.033 | yes | 6 / 0 / 0 | pass |
| profit | R2 | 4965 | 63.4% | 62.8% | 1.019 | yes | 6 / 0 / 0 | pass |

Validation:

| Events | View | n | Forecast | Observed | Slope | Slope passes | Bands: checked / >5 pts / failing | Result |
|---|---|---|---|---|---|---|---|---|
| narrow | P | 1319 | 60.5% | 63.3% | 1.273 | no | 5 / 2 / 1 | fail |
| narrow | CUR | 1319 | 62.9% | 63.3% | 1.191 | no | 5 / 1 / 0 | fail |
| narrow | R1 | 1319 | 62.9% | 63.3% | 1.178 | yes | 5 / 1 / 0 | pass |
| narrow | R2 | 1319 | 63.6% | 63.3% | 1.109 | yes | 5 / 1 / 0 | pass |
| no_loss | P | 2611 | 66.4% | 66.8% | 1.017 | yes | 5 / 1 / 0 | pass |
| no_loss | CUR | 2611 | 67.5% | 66.8% | 0.959 | yes | 5 / 1 / 0 | pass |
| no_loss | R1 | 2611 | 67.5% | 66.8% | 0.961 | yes | 5 / 1 / 0 | pass |
| no_loss | R2 | 2611 | 67.9% | 66.8% | 0.940 | yes | 5 / 0 / 0 | pass |
| profit | P | 2675 | 62.4% | 62.0% | 1.117 | no | 6 / 1 / 0 | fail |
| profit | CUR | 2675 | 63.4% | 62.0% | 1.053 | yes | 6 / 1 / 0 | pass |
| profit | R1 | 2675 | 63.3% | 62.0% | 1.054 | yes | 6 / 1 / 0 | pass |
| profit | R2 | 2675 | 63.7% | 62.0% | 1.034 | yes | 6 / 1 / 0 | pass |

Retrospective:

| Events | View | n | Forecast | Observed | Slope | Slope passes | Bands: checked / >5 pts / failing | Result |
|---|---|---|---|---|---|---|---|---|
| narrow | P | 1120 | 60.0% | 66.0% | 1.177 | no | 5 / 2 / 1 | fail |
| narrow | CUR | 1120 | 62.2% | 66.0% | 1.073 | yes | 4 / 1 / 1 | fail |
| narrow | R1 | 1120 | 62.3% | 66.0% | 1.067 | yes | 4 / 1 / 1 | fail |
| narrow | R2 | 1120 | 62.7% | 66.0% | 1.040 | yes | 5 / 2 / 0 | pass |
| no_loss | P | 2208 | 66.0% | 67.9% | 1.080 | yes | 5 / 0 / 0 | pass |
| no_loss | CUR | 2208 | 66.9% | 67.9% | 1.029 | yes | 5 / 0 / 0 | pass |
| no_loss | R1 | 2208 | 66.9% | 67.9% | 1.032 | yes | 5 / 0 / 0 | pass |
| no_loss | R2 | 2208 | 67.1% | 67.9% | 1.021 | yes | 5 / 0 / 0 | pass |
| profit | P | 2290 | 62.1% | 63.8% | 1.066 | yes | 6 / 0 / 0 | pass |
| profit | CUR | 2290 | 62.9% | 63.8% | 1.013 | yes | 6 / 0 / 0 | pass |
| profit | R1 | 2290 | 62.8% | 63.8% | 1.014 | yes | 6 / 0 / 0 | pass |
| profit | R2 | 2290 | 63.0% | 63.8% | 1.007 | yes | 6 / 0 / 0 | pass |

### Master picks

The bet the master's cagey rule picks per fixture under CUR (highest no-loss line, odds above 1.20 and at most 2.00): 2,439 bets, 46 weeks, mean price 1.33, main line 1.0%. Hit rate: no loss 80.0%, profit 56.7%; flat-stake return at the (Pinnacle-like) price -1.6% (-3.5% to +0.3%).

| View | No-loss forecast | No-loss log loss | gain vs CUR | Profit forecast | Profit log loss | gain vs CUR | No-loss Brier gain | Profit Brier gain |
|---|---|---|---|---|---|---|---|---|
| P | 79.3% | 0.49378 | -0.18 (-1.50 to +1.06) | 57.5% | 0.67508 | -0.10 (-1.06 to +0.86) | -0.04 (-0.46 to +0.35) | -0.03 (-0.49 to +0.42) |
| CUR | 80.3% | 0.49360 | - | 58.0% | 0.67498 | - | - | - |
| R1 | 80.2% | 0.49359 | +0.00 (-0.19 to +0.19) | 58.0% | 0.67500 | -0.02 (-0.22 to +0.20) | -0.00 (-0.06 to +0.06) | -0.01 (-0.10 to +0.09) |
| R2 | 80.6% | 0.49403 | -0.43 (-1.05 to +0.20) | 58.1% | 0.67499 | -0.01 (-0.44 to +0.47) | -0.13 (-0.31 to +0.06) | -0.01 (-0.21 to +0.22) |

Calibration on these bets (one no-loss and one profit event per fixture):

| Events | View | n | Forecast | Observed | Slope | Slope passes | Bands: checked / >5 pts / failing | Result |
|---|---|---|---|---|---|---|---|---|
| pick_no_loss | P | 2439 | 79.3% | 80.0% | 1.272 | no | 3 / 0 / 0 | fail |
| pick_no_loss | CUR | 2439 | 80.3% | 80.0% | 1.190 | no | 2 / 0 / 0 | fail |
| pick_no_loss | R1 | 2439 | 80.2% | 80.0% | 1.196 | no | 2 / 0 / 0 | fail |
| pick_no_loss | R2 | 2439 | 80.6% | 80.0% | 1.104 | yes | 2 / 0 / 0 | pass |
| pick_profit | P | 2439 | 57.5% | 56.7% | 1.219 | no | 3 / 0 / 0 | fail |
| pick_profit | CUR | 2439 | 58.0% | 56.7% | 1.143 | no | 3 / 0 / 0 | fail |
| pick_profit | R1 | 2439 | 58.0% | 56.7% | 1.144 | no | 3 / 0 / 0 | fail |
| pick_profit | R2 | 2439 | 58.1% | 56.7% | 1.118 | yes | 3 / 0 / 0 | pass |

Each view's own picks (the same rule under that view):

| Picker | Bets | Same bet as CUR | Predicted no loss | No-loss hit rate | Profit hit rate | Mean price | Return |
|---|---|---|---|---|---|---|---|
| P | 2439 | 2304 | 79.3% | 80.2% | 56.8% | 1.34 | -1.4% (-3.3% to +0.6%) |
| CUR | 2439 | 2439 | 80.3% | 80.0% | 56.7% | 1.33 | -1.6% (-3.5% to +0.3%) |
| R1 | 2439 | 2414 | 80.2% | 80.1% | 56.7% | 1.33 | -1.6% (-3.5% to +0.3%) |
| R2 | 2439 | 2376 | 80.6% | 80.4% | 56.5% | 1.33 | -1.3% (-3.1% to +0.6%) |

Validation: 1,319 CUR picks, no loss 79.6%, profit 55.3%, return -2.6% (-4.6% to -0.4%); no-loss log-loss gain vs CUR x1000: R1 -0.01 (-0.21 to +0.17), R2 -1.04 (-1.87 to -0.22) worse.

Retrospective: 1,120 CUR picks, no loss 80.5%, profit 58.3%, return -0.5% (-3.6% to +2.8%); no-loss log-loss gain vs CUR x1000: R1 +0.02 (-0.33 to +0.41), R2 +0.28 (-0.58 to +1.18).

### By league (AH all lines and goal margin, gain vs CUR x1000)

| League | Fixtures | CUR AH all | R1 AH all gain | R2 AH all gain | P AH all gain | R1 margin gain | R2 margin gain |
|---|---|---|---|---|---|---|---|
| Bundesliga | 340 | 0.71688 | -0.16 (-0.38 to +0.07) | -0.12 (-0.89 to +0.70) | -0.44 (-1.93 to +0.87) | -0.88 (-1.91 to +0.19) | -0.95 (-4.51 to +2.46) |
| EPL | 435 | 0.72102 | -0.00 (-0.22 to +0.24) | +0.17 (-0.52 to +0.81) | -0.57 (-2.37 to +1.33) | -0.07 (-1.14 to +1.17) | +0.48 (-2.16 to +3.06) |
| Eredivisie | 142 | 0.69100 | -0.23 (-0.39 to -0.06) worse | -0.24 (-1.32 to +0.82) | -0.53 (-4.01 to +3.87) | -0.69 (-1.72 to +0.31) | -0.64 (-4.74 to +3.31) |
| LaLiga | 448 | 0.68342 | +0.13 (-0.06 to +0.31) | +0.65 (-0.21 to +1.50) | -2.17 (-4.24 to -0.10) worse | +0.35 (-0.74 to +1.45) | +2.91 (+0.09 to +5.61) better |
| Ligue1 | 356 | 0.72048 | +0.22 (+0.01 to +0.43) better | +0.00 (-0.72 to +0.70) | -0.94 (-2.84 to +0.92) | +1.52 (+0.37 to +2.69) better | -0.52 (-3.59 to +2.40) |
| PrimeiraLiga | 153 | 0.64850 | +0.03 (-0.40 to +0.44) | -1.20 (-2.99 to +0.47) | -0.06 (-4.36 to +4.02) | -0.08 (-2.00 to +1.92) | -4.52 (-9.86 to +0.63) |
| SerieA | 433 | 0.68793 | -0.03 (-0.30 to +0.22) | +0.33 (-0.71 to +1.35) | -1.92 (-4.29 to +0.62) | -0.29 (-1.60 to +0.95) | +1.29 (-2.27 to +4.67) |
| SuperLig | 132 | 0.64554 | +0.04 (-0.29 to +0.47) | +0.94 (-0.57 to +2.28) | -3.97 (-6.40 to -1.18) worse | +0.48 (-0.98 to +2.49) | +2.98 (-2.95 to +7.87) |

Master picks by league:

| League | CUR picks | No loss | Profit | Return | R1 no-loss gain | R2 no-loss gain |
|---|---|---|---|---|---|---|
| Bundesliga | 340 | 75.6% | 56.8% | -5.8% (-13.4% to +1.5%) | -0.21 (-0.67 to +0.23) | -0.51 (-1.91 to +0.73) |
| EPL | 435 | 80.7% | 57.9% | -0.5% (-5.7% to +4.5%) | -0.30 (-0.80 to +0.23) | -0.32 (-1.79 to +0.99) |
| Eredivisie | 142 | 81.0% | 58.5% | -0.7% (-8.9% to +6.7%) | -0.36 (-0.73 to -0.00) worse | +0.10 (-0.92 to +1.20) |
| LaLiga | 448 | 82.6% | 56.5% | +1.1% (-3.2% to +5.4%) | +0.29 (-0.11 to +0.74) | +0.48 (-1.03 to +1.91) |
| Ligue1 | 356 | 77.8% | 55.3% | -3.7% (-9.4% to +1.8%) | +0.36 (-0.07 to +0.78) | -0.76 (-1.96 to +0.46) |
| PrimeiraLiga | 153 | 77.1% | 58.2% | -4.3% (-9.3% to +0.9%) | +0.61 (-0.27 to +1.54) | -3.70 (-6.49 to -0.56) worse |
| SerieA | 433 | 82.7% | 57.5% | +0.4% (-4.1% to +5.2%) | -0.34 (-0.92 to +0.27) | +0.04 (-2.11 to +1.96) |
| SuperLig | 132 | 80.3% | 50.8% | -2.8% (-11.3% to +6.0%) | +0.40 (-0.18 to +1.41) | -1.16 (-3.35 to +0.74) |

### By main-line size (|main AH line|)

| Main line | Fixtures | CUR AH all | R1 AH all gain | R2 AH all gain | P AH all gain | R1 margin gain | R2 margin gain |
|---|---|---|---|---|---|---|---|
| 0 to 0.25 | 957 | 0.73821 | +0.08 (-0.05 to +0.21) | +0.05 (-0.53 to +0.66) | -0.43 (-1.61 to +0.77) | +0.24 (-0.45 to +0.88) | +0.31 (-1.56 to +2.27) |
| 0.5 to 0.75 | 797 | 0.72308 | -0.07 (-0.19 to +0.04) | +0.76 (+0.19 to +1.30) better | -2.33 (-4.06 to -0.49) worse | -0.38 (-0.99 to +0.17) | +1.79 (-0.34 to +3.67) |
| 1.0 to 1.25 | 400 | 0.64813 | -0.15 (-0.39 to +0.10) | -0.85 (-1.68 to -0.05) worse | -1.50 (-4.15 to +1.18) | -0.63 (-1.87 to +0.66) | -2.54 (-6.19 to +0.90) |
| 1.5 and above | 285 | 0.55601 | +0.27 (-0.11 to +0.69) | +0.18 (-0.70 to +1.18) | -0.94 (-3.52 to +1.92) | +1.85 (+0.01 to +3.92) better | +1.64 (-2.60 to +6.35) |

## Notes

- Synthetic prices: the files quote only the main AH line, so other lines are priced from M (the proportional market grid) with Pinnacle's average main-line AH margin, as rule cagey-events-v1 does; in the Bet365 period the main line is Pinnacle-like too. Returns are indicative only.
- Retrospective fixtures (Bet365, five big leagues) were already scored by the earlier benchmark and live reports: diagnostics, never release evidence.
- No holdout row was read. Nothing here is declared; a candidate would need registering in the harness and a declaration before any holdout scoring, and switching it on is Paul's decision.
