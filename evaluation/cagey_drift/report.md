# Cagey correction drift check

`cagey-drift-check-v1`, commit `d59cecd7c94b4cb240119706737bd0b446114faa`; plan Phase 3f. Evaluation only: no refit, no candidate, no holdout read; nothing live changes. Rule fixed and pushed before anything was computed: [rule.md](rule.md) (commit `82c4f04b30d19ff09b6c38e5cbcab827bb51fe12`). Rebuild: `python scripts/cagey_drift_check.py --output evaluation/cagey_drift`.

## Verdict: NO CLEAR DRIFT

- Window 1: Pinnacle close, 1 Jul 2025 - 15 Jan 2026: D_pow2 actual - corrected P(2+) -0.2 (-2.5 to +2.4) pts (not entirely below zero); 2+ log-loss gain x1000 +2.27 (-0.61 to +4.85) (positive): **does not qualify** (1,318 fixtures).
- Window 2: Bet365 close, margin removed, 16 Jan - 10 Oct 2026 (softer check): D_pow2 actual - corrected P(2+) -3.9 (-7.2 to -0.4) pts (entirely below zero); 2+ log-loss gain x1000 +4.44 (+0.61 to +8.03) (positive): **does not qualify** (1,114 fixtures).
- Window 3: live correction monitoring, 3 Nov - 1 Dec 2026: D_pow2 actual - corrected P(2+) -4.2 (-8.3 to -0.3) pts (entirely below zero); 2+ log-loss gain x1000 +1.90 (-2.11 to +7.73) (positive): **does not qualify** (175 fixtures).

Rule: DRIFT when window 1 and at least one of windows 2 and 3 qualify; a window qualifies when D_pow2's pooled actual P(|margin| >= 2) is below the corrected figure with the 95% interval of the difference entirely below zero and the paired 2+ log-loss gain (uncorrected minus corrected) is at most zero. Every other figure below is context.

Nothing follows from this check: the correction stays as it is and no refit is planned on its account.

## What was read

- Corrections: D_pow2 `cagey-correction-through-2425-power-1x2-v1` (power grid; live for domestic leagues since 17 Nov 2026; the verdict) and D `cagey-correction-through-2425-v1` (proportional grid; UCL/UEL, and domestic before 17 Nov 2026; context). Both were fitted on matches to 1 Jun 2025. Uncorrected is the grid each corrects, fitted to the same 1X2, O/U 2.5 and main AH quotes.
- Windows 1 and 2: football-data.co.uk closing prices (window 1 Pinnacle; window 2 Bet365 with the margin removed, five big leagues: the other three are the locked holdout). Window 3: each live monitoring fixture's first eligible pre-kickoff capture, rebuilt from its frozen Pinnacle quotes; rebuilt figures match the recorded monitoring figures for the correction the run used (1e-9).
- Never read: the locked holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan - 10 Oct 2026), forward holdout 2 (domestic from 2 Dec 2026), the cagey refit forward holdout (domestic from 10 Dec 2026) and the European holdout. That is why window 3 ends on 1 Dec 2026 for domestic matches.
- Window 3 domestic fixtures by the correction that priced them live: D 72, D_pow2 103. Results: stored verified results only, as of 2026-12-09T18:00 UTC.

Coverage (fixtures):

| Count | Fixtures |
|---|---|
| domestic:excluded | 48 |
| domestic:pending | 2 |
| domestic:scored | 175 |
| european:excluded | 35 |
| european:pending | 9 |
| european:scored | 72 |
| offer_excluded:older than 24h before kickoff | 2,441 |
| offer_out_of_scope:pinnacle draw_no_bet | 103 |
| outside_window_3_not_read | 118 |
| window_1:fit_failed | 1 |
| window_1:no_close_prices | 49 |
| window_1:scored | 1,318 |
| window_2:fit_failed | 2 |
| window_2:no_close_prices | 10 |
| window_2:scored | 1,114 |

Intervals: 95%, 2,000 resamples of whole gameweeks (seed 0). Quintiles: the fixed training boundaries of the corrected 2+ score stored with each model. Settlement is at the fair price, no margin: a calibration diagnostic, not a bookmaker return. Offers: home and away win, double chance 1X/X2 and Asian handicap priced in (1.20, 2.00]; windows 1-2 rule cagey-events-v1's ladder (main line at its quote, other lines synthetic), window 3 the real frozen Pinnacle offers.

## Window 1: Pinnacle close, 1 Jul 2025 - 15 Jan 2026

### D_pow2 (live domestic correction)

1,318 fixtures over 22 gameweeks, kickoffs 2025-08-08 to 2026-01-14. Bundesliga 141, EPL 210, Eredivisie 142, LaLiga 187, Ligue1 152, PrimeiraLiga 153, SerieA 198, SuperLig 135.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 280 | 29.3% (24.0 to 35.3) | 26.6% | 30.1% | +2.7 (-2.7 to +8.7) | 8.6% (4.9 to 12.9) | 8.5% | 9.9% | +0.1 (-3.5 to +4.4) |
| Q2 | 253 | 26.1% (21.0 to 31.6) | 31.4% | 34.2% | -5.3 (-10.5 to +0.2) | 9.5% (6.5 to 12.7) | 11.3% | 12.6% | -1.8 (-4.9 to +1.4) |
| Q3 | 266 | 30.5% (25.9 to 35.0) | 35.0% | 37.2% | -4.6 (-9.1 to -0.0) | 11.7% (7.3 to 16.5) | 13.9% | 14.9% | -2.2 (-6.7 to +2.6) |
| Q4 | 267 | 42.7% (36.7 to 48.7) | 39.8% | 41.7% | +2.9 (-3.0 to +8.9) | 20.2% (15.4 to 25.3) | 18.0% | 18.7% | +2.2 (-2.6 to +7.2) |
| Q5 most open | 252 | 56.3% (50.9 to 62.1) | 53.1% | 54.9% | +3.2 (-2.5 to +9.1) | 30.2% (25.3 to 36.1) | 29.8% | 31.5% | +0.3 (-4.9 to +6.4) |
| pooled | 1318 | 36.8% (34.3 to 39.6) | 37.0% | 39.4% | -0.2 (-2.5 to +2.4) | 15.9% (13.8 to 18.3) | 16.1% | 17.3% | -0.3 (-2.3 to +2.0) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.63319 | 0.63546 | +2.27 (-0.61 to +4.85) |
| 3+ | 0.41512 | 0.41579 | +0.67 (-1.88 to +3.01) |

Corrected 2+ calibration: slope 1.130 (0.873 to 1.388) (uncorrected 1.207 (0.929 to 1.494)); level (actual - corrected) -0.2 (-2.5 to +2.4) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | -0.3% (-2.1 to +1.3) | +0.9% (-0.8 to +2.6) |
| +1 | -1.0% (-3.2 to +1.1) | +0.1% (-2.1 to +2.1) |
| +1.25 | -0.4% (-2.3 to +1.4) | +1.0% (-0.9 to +2.9) |
| +1.5 | -0.1% (-2.1 to +1.6) | +1.5% (-0.5 to +3.3) |
| +1.75 | -0.1% (-1.7 to +1.4) | +1.2% (-0.4 to +2.6) |
| +2 | -0.0% (-1.5 to +1.4) | +0.8% (-0.7 to +2.2) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 659 | 659 | 62.5% | 61.8% | +0.8 (-2.2 to +4.2) | 1.671 (1.153 to 2.233) | 61.6% | +0.9 (-2.0 to +4.4) |
| dc | 1,590 | 885 | 67.4% | 66.3% | +1.1 (-0.2 to +2.4) | 1.092 (0.844 to 1.340) | 66.0% | +1.5 (+0.2 to +2.7) |
| ah_plus | 8,086 | 1,318 | 70.4% | 70.5% | -0.1 (-2.0 to +1.8) | 1.037 (0.938 to 1.133) | 69.3% | +1.1 (-0.8 to +3.0) |
| ah_zero_minus | 3,240 | 1,318 | 67.1% | 64.8% | +2.3 (+0.2 to +4.6) | 1.176 (1.050 to 1.299) | 64.8% | +2.3 (+0.2 to +4.6) |
| all | 13,575 | 1,318 | 68.9% | 68.2% | +0.7 (-0.4 to +1.7) | 1.073 (0.995 to 1.153) | 67.5% | +1.4 (+0.3 to +2.5) |

### D (context)

1,318 fixtures over 22 gameweeks, kickoffs 2025-08-08 to 2026-01-14. Bundesliga 141, EPL 210, Eredivisie 142, LaLiga 187, Ligue1 152, PrimeiraLiga 153, SerieA 198, SuperLig 135.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 300 | 28.0% (23.2 to 33.4) | 26.5% | 30.5% | +1.5 (-3.3 to +6.9) | 8.3% (5.0 to 12.3) | 8.5% | 10.1% | -0.1 (-3.5 to +3.8) |
| Q2 | 259 | 27.4% (22.2 to 32.9) | 31.4% | 34.6% | -3.9 (-9.2 to +1.5) | 9.7% (6.7 to 12.5) | 11.4% | 12.9% | -1.8 (-4.8 to +1.0) |
| Q3 | 259 | 31.3% (26.8 to 35.7) | 35.0% | 37.3% | -3.7 (-8.2 to +0.7) | 12.0% (7.4 to 16.7) | 14.0% | 15.0% | -2.0 (-6.5 to +2.7) |
| Q4 | 273 | 42.9% (38.1 to 47.9) | 39.9% | 42.0% | +2.9 (-1.8 to +8.1) | 21.2% (16.8 to 26.4) | 18.2% | 18.9% | +3.0 (-1.3 to +8.1) |
| Q5 most open | 227 | 58.1% (52.3 to 64.2) | 53.0% | 54.9% | +5.1 (-1.1 to +11.5) | 30.8% (25.5 to 37.1) | 29.9% | 31.5% | +0.9 (-4.9 to +7.5) |
| pooled | 1318 | 36.8% (34.3 to 39.6) | 36.5% | 39.2% | +0.3 (-2.0 to +2.9) | 15.9% (13.8 to 18.3) | 15.8% | 17.1% | +0.0 (-2.1 to +2.3) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.63328 | 0.63544 | +2.15 (-1.37 to +5.33) |
| 3+ | 0.41501 | 0.41562 | +0.61 (-2.30 to +3.24) |

Corrected 2+ calibration: slope 1.156 (0.893 to 1.418) (uncorrected 1.253 (0.969 to 1.553)); level (actual - corrected) +0.3 (-2.0 to +2.9) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | -0.8% (-2.5 to +0.8) | +0.7% (-1.0 to +2.3) |
| +1 | -1.8% (-3.9 to +0.1) | -0.2% (-2.3 to +1.8) |
| +1.25 | -1.0% (-2.9 to +0.7) | +0.8% (-1.1 to +2.6) |
| +1.5 | -0.6% (-2.5 to +1.1) | +1.3% (-0.7 to +3.1) |
| +1.75 | -0.4% (-2.0 to +1.0) | +1.0% (-0.6 to +2.4) |
| +2 | -0.3% (-1.7 to +1.1) | +0.6% (-0.9 to +2.0) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 659 | 659 | 62.5% | 59.7% | +2.8 (-0.1 to +6.3) | 1.855 (1.314 to 2.445) | 61.0% | +1.5 (-1.5 to +5.0) |
| dc | 1,590 | 885 | 67.4% | 66.5% | +0.9 (-0.3 to +2.2) | 1.143 (0.882 to 1.403) | 66.0% | +1.4 (+0.1 to +2.7) |
| ah_plus | 8,086 | 1,318 | 70.4% | 71.1% | -0.6 (-2.5 to +1.3) | 1.052 (0.952 to 1.148) | 69.6% | +0.9 (-1.0 to +2.8) |
| ah_zero_minus | 3,240 | 1,318 | 67.1% | 63.4% | +3.7 (+1.5 to +6.0) | 1.176 (1.054 to 1.296) | 64.4% | +2.8 (+0.6 to +5.0) |
| all | 13,575 | 1,318 | 68.9% | 68.2% | +0.8 (-0.3 to +1.8) | 1.045 (0.956 to 1.132) | 67.5% | +1.4 (+0.3 to +2.5) |

## Window 2: Bet365 close, margin removed, 16 Jan - 10 Oct 2026 (softer check)

### D_pow2 (live domestic correction)

1,114 fixtures over 25 gameweeks, kickoffs 2026-01-16 to 2026-10-10. Bundesliga 198, EPL 225, LaLiga 259, Ligue1 202, SerieA 230.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 203 | 25.6% (19.7 to 31.6) | 26.3% | 29.7% | -0.7 (-6.7 to +5.5) | 9.4% (4.9 to 14.4) | 8.2% | 9.6% | +1.2 (-3.3 to +6.2) |
| Q2 | 180 | 26.1% (18.8 to 33.9) | 31.4% | 34.1% | -5.3 (-12.6 to +2.6) | 9.4% (6.3 to 13.0) | 11.3% | 12.5% | -1.8 (-5.0 to +1.8) |
| Q3 | 210 | 27.6% (22.2 to 33.5) | 35.1% | 37.1% | -7.5 (-12.9 to -1.7) | 10.5% (6.4 to 14.9) | 13.9% | 14.8% | -3.4 (-7.6 to +0.9) |
| Q4 | 298 | 34.9% (29.0 to 41.2) | 40.2% | 41.9% | -5.3 (-11.3 to +0.9) | 16.1% (11.5 to 21.5) | 18.4% | 18.9% | -2.3 (-7.0 to +3.1) |
| Q5 most open | 223 | 52.9% (47.0 to 58.8) | 53.4% | 54.7% | -0.5 (-6.1 to +5.1) | 31.4% (26.5 to 36.4) | 30.8% | 31.6% | +0.6 (-4.0 to +5.4) |
| pooled | 1114 | 34.0% (30.9 to 37.3) | 38.0% | 40.1% | -3.9 (-7.2 to -0.4) | 15.8% (13.7 to 18.1) | 17.0% | 18.0% | -1.2 (-3.3 to +1.1) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.62191 | 0.62635 | +4.44 (+0.61 to +8.03) |
| 3+ | 0.40746 | 0.40731 | -0.16 (-3.07 to +2.79) |

Corrected 2+ calibration: slope 1.049 (0.758 to 1.365) (uncorrected 1.161 (0.848 to 1.497)); level (actual - corrected) -3.9 (-7.2 to -0.4) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | +2.0% (+0.0 to +3.8) | +3.1% (+1.1 to +4.9) |
| +1 | +2.2% (+0.2 to +4.1) | +3.2% (+1.2 to +5.1) |
| +1.25 | +2.5% (+0.3 to +4.6) | +3.8% (+1.6 to +5.9) |
| +1.5 | +2.7% (+0.2 to +5.1) | +4.2% (+1.6 to +6.6) |
| +1.75 | +1.8% (-0.1 to +3.6) | +2.9% (+0.9 to +4.7) |
| +2 | +1.0% (-0.5 to +2.3) | +1.6% (+0.1 to +3.0) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 593 | 593 | 59.5% | 61.1% | -1.5 (-5.2 to +1.9) | 0.966 (0.627 to 1.348) | 60.9% | -1.4 (-5.1 to +2.0) |
| dc | 1,373 | 767 | 66.1% | 66.1% | +0.0 (-1.7 to +1.8) | 1.090 (0.796 to 1.450) | 65.7% | +0.3 (-1.4 to +2.1) |
| ah_plus | 6,984 | 1,112 | 72.0% | 70.1% | +1.9 (-0.4 to +3.9) | 1.096 (0.956 to 1.265) | 69.2% | +2.8 (+0.6 to +4.8) |
| ah_zero_minus | 2,859 | 1,114 | 64.5% | 64.6% | -0.1 (-2.9 to +2.7) | 0.942 (0.818 to 1.085) | 64.6% | -0.1 (-2.8 to +2.7) |
| all | 11,809 | 1,114 | 68.9% | 67.9% | +1.0 (-0.5 to +2.5) | 1.070 (0.955 to 1.195) | 67.2% | +1.6 (+0.1 to +3.2) |

### D (context)

1,114 fixtures over 25 gameweeks, kickoffs 2026-01-16 to 2026-10-10. Bundesliga 198, EPL 225, LaLiga 259, Ligue1 202, SerieA 230.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 225 | 24.9% (19.0 to 31.3) | 26.4% | 30.3% | -1.5 (-7.5 to +4.9) | 8.4% (4.4 to 13.0) | 8.4% | 10.0% | +0.1 (-4.0 to +4.7) |
| Q2 | 165 | 27.9% (20.5 to 35.2) | 31.4% | 34.3% | -3.5 (-10.8 to +3.9) | 10.9% (7.0 to 15.3) | 11.3% | 12.6% | -0.4 (-4.3 to +4.0) |
| Q3 | 231 | 29.4% (24.6 to 34.9) | 35.1% | 37.3% | -5.6 (-10.4 to -0.1) | 10.8% (7.0 to 15.2) | 14.0% | 15.0% | -3.1 (-6.9 to +1.2) |
| Q4 | 288 | 34.0% (28.0 to 40.4) | 40.2% | 41.9% | -6.2 (-12.1 to +0.0) | 15.6% (11.1 to 20.7) | 18.4% | 18.8% | -2.8 (-7.3 to +2.4) |
| Q5 most open | 205 | 54.1% (47.9 to 60.2) | 53.3% | 54.3% | +0.9 (-5.1 to +7.0) | 33.7% (28.3 to 39.2) | 30.6% | 31.2% | +3.1 (-2.2 to +8.5) |
| pooled | 1114 | 34.0% (30.9 to 37.3) | 37.4% | 39.8% | -3.4 (-6.7 to +0.1) | 15.8% (13.7 to 18.1) | 16.6% | 17.6% | -0.8 (-2.9 to +1.5) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.62157 | 0.62574 | +4.16 (-0.18 to +8.15) |
| 3+ | 0.40755 | 0.40717 | -0.38 (-3.65 to +2.88) |

Corrected 2+ calibration: slope 1.062 (0.762 to 1.388) (uncorrected 1.220 (0.890 to 1.575)); level (actual - corrected) -3.4 (-6.7 to +0.1) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | +1.5% (-0.5 to +3.2) | +2.7% (+0.7 to +4.5) |
| +1 | +1.2% (-0.7 to +3.1) | +2.6% (+0.7 to +4.5) |
| +1.25 | +1.8% (-0.4 to +3.9) | +3.4% (+1.1 to +5.4) |
| +1.5 | +2.2% (-0.3 to +4.5) | +3.8% (+1.3 to +6.2) |
| +1.75 | +1.4% (-0.5 to +3.1) | +2.5% (+0.6 to +4.3) |
| +2 | +0.6% (-0.8 to +2.0) | +1.3% (-0.2 to +2.7) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 593 | 593 | 59.5% | 59.0% | +0.6 (-3.1 to +3.9) | 1.009 (0.629 to 1.453) | 60.0% | -0.5 (-4.1 to +2.9) |
| dc | 1,373 | 767 | 66.1% | 66.2% | -0.2 (-1.9 to +1.6) | 1.160 (0.847 to 1.549) | 65.8% | +0.3 (-1.4 to +2.0) |
| ah_plus | 6,984 | 1,112 | 72.0% | 70.7% | +1.3 (-1.0 to +3.3) | 1.118 (0.970 to 1.289) | 69.6% | +2.4 (+0.2 to +4.4) |
| ah_zero_minus | 2,859 | 1,114 | 64.5% | 63.2% | +1.3 (-1.4 to +4.1) | 0.940 (0.811 to 1.086) | 63.9% | +0.6 (-2.1 to +3.4) |
| all | 11,809 | 1,114 | 68.9% | 67.8% | +1.1 (-0.4 to +2.6) | 1.060 (0.944 to 1.180) | 67.3% | +1.6 (+0.1 to +3.1) |

## Window 3: live correction monitoring, 3 Nov - 1 Dec 2026

### D_pow2 (live domestic correction)

175 fixtures over 4 gameweeks, kickoffs 2026-11-06 to 2026-12-01. Bundesliga 17, Eredivisie 18, La Liga 26, Ligue 1 21, Premier League 29, Primeira Liga 16, Serie A 25, Super Lig 23.

Only 4 gameweeks: intervals that resample so few whole gameweeks understate the uncertainty (some collapse to a point), so read them as descriptive.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 6 | 33.3% (0.0 to 75.0) | 27.1% | 30.6% | +6.2 (-26.6 to +46.7) | 0.0% (0.0 to 0.0) | 8.8% | 10.2% | -8.8 (-9.5 to -8.4) |
| Q2 | 30 | 26.7% (25.0 to 28.6) | 31.2% | 33.7% | -4.5 (-6.6 to -2.4) | 0.0% (0.0 to 0.0) | 11.0% | 12.2% | -11.0 (-11.2 to -10.9) |
| Q3 | 47 | 27.7% (20.0 to 33.3) | 35.0% | 36.9% | -7.3 (-15.1 to -1.7) | 10.6% (0.0 to 18.2) | 13.8% | 14.6% | -3.2 (-14.0 to +4.4) |
| Q4 | 57 | 40.4% (32.1 to 45.0) | 40.1% | 41.3% | +0.3 (-7.8 to +4.2) | 14.0% (3.4 to 26.4) | 18.1% | 18.3% | -4.0 (-14.5 to +8.3) |
| Q5 most open | 35 | 45.7% (37.5 to 58.8) | 54.5% | 55.5% | -8.8 (-17.3 to +3.2) | 37.1% (30.0 to 52.9) | 31.7% | 32.4% | +5.5 (-2.2 to +20.3) |
| pooled | 175 | 35.4% (31.6 to 38.5) | 39.6% | 41.3% | -4.2 (-8.3 to -0.3) | 14.9% (7.6 to 22.7) | 18.1% | 18.8% | -3.3 (-10.7 to +4.5) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.64420 | 0.64610 | +1.90 (-2.11 to +7.73) |
| 3+ | 0.38261 | 0.38411 | +1.51 (-3.90 to +6.60) |

Corrected 2+ calibration: slope 0.799 (0.652 to 1.313) (uncorrected 0.894 (0.730 to 1.375)); level (actual - corrected) -4.2 (-8.3 to -0.3) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | +2.1% (+0.2 to +4.1) | +2.9% (+1.1 to +5.0) |
| +1 | +0.5% (-2.2 to +4.1) | +1.2% (-1.5 to +4.5) |
| +1.25 | +2.1% (+0.2 to +3.5) | +3.1% (+1.4 to +4.4) |
| +1.5 | +3.0% (+0.1 to +6.2) | +4.1% (+1.4 to +7.4) |
| +1.75 | +2.6% (-0.8 to +6.3) | +3.4% (-0.1 to +7.2) |
| +2 | +2.1% (-2.3 to +6.4) | +2.6% (-2.0 to +7.0) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 67 | 38 | 58.2% | 61.8% | -3.6 (-11.6 to +46.9) | 1.348 (0.586 to 4.209) | 61.7% | -3.5 (-11.4 to +46.8) |
| dc | 91 | 42 | 61.5% | 63.9% | -2.4 (-12.4 to +19.1) | 0.072 (-1.288 to 0.514) | 63.7% | -2.1 (-12.0 to +19.4) |
| ah_plus | 387 | 77 | 66.7% | 67.5% | -0.9 (-1.6 to +7.8) | 0.879 (0.728 to 1.519) | 66.7% | -0.1 (-0.8 to +9.0) |
| ah_zero_minus | 199 | 76 | 59.3% | 63.3% | -4.0 (-16.8 to +7.0) | 1.053 (0.831 to 2.297) | 63.3% | -4.0 (-16.8 to +6.9) |
| all | 744 | 77 | 63.3% | 65.4% | -2.1 (-5.0 to +6.1) | 0.921 (0.836 to 1.364) | 65.0% | -1.7 (-4.5 to +6.7) |

### D (context)

175 fixtures over 4 gameweeks, kickoffs 2026-11-06 to 2026-12-01. Bundesliga 17, Eredivisie 18, La Liga 26, Ligue 1 21, Premier League 29, Primeira Liga 16, Serie A 25, Super Lig 23.

Only 4 gameweeks: intervals that resample so few whole gameweeks understate the uncertainty (some collapse to a point), so read them as descriptive.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 10 | 30.0% (14.3 to 57.1) | 27.6% | 31.7% | +2.4 (-12.9 to +29.6) | 0.0% (0.0 to 0.0) | 9.4% | 11.0% | -9.4 (-9.7 to -9.0) |
| Q2 | 28 | 28.6% (22.2 to 37.5) | 31.3% | 34.0% | -2.7 (-9.3 to +6.1) | 3.6% (0.0 to 12.5) | 11.1% | 12.4% | -7.5 (-11.3 to +1.3) |
| Q3 | 47 | 27.7% (20.0 to 40.0) | 34.9% | 36.9% | -7.2 (-15.2 to +5.2) | 10.6% (0.0 to 22.0) | 13.8% | 14.6% | -3.2 (-14.0 to +8.3) |
| Q4 | 57 | 38.6% (25.0 to 41.6) | 40.1% | 41.1% | -1.5 (-15.9 to +1.6) | 12.3% (0.0 to 24.0) | 18.1% | 18.1% | -5.8 (-19.2 to +6.0) |
| Q5 most open | 33 | 48.5% (38.3 to 66.7) | 54.2% | 55.2% | -5.7 (-15.8 to +12.2) | 39.4% (30.2 to 56.2) | 31.4% | 32.0% | +8.0 (-1.3 to +23.7) |
| pooled | 175 | 35.4% (31.6 to 38.5) | 39.3% | 41.0% | -3.8 (-7.9 to +0.1) | 14.9% (7.6 to 22.7) | 17.8% | 18.5% | -3.0 (-10.4 to +4.7) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.64375 | 0.64497 | +1.21 (-3.58 to +8.56) |
| 3+ | 0.38288 | 0.38390 | +1.03 (-4.23 to +6.27) |

Corrected 2+ calibration: slope 0.808 (0.660 to 1.365) (uncorrected 0.935 (0.762 to 1.443)); level (actual - corrected) -3.8 (-7.9 to +0.1) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | +1.6% (-0.3 to +3.7) | +2.5% (+0.8 to +4.7) |
| +1 | -0.2% (-2.5 to +2.9) | +0.8% (-1.6 to +4.0) |
| +1.25 | +1.6% (-0.4 to +2.9) | +2.7% (+1.1 to +4.0) |
| +1.5 | +2.6% (-0.2 to +5.6) | +3.8% (+1.1 to +6.9) |
| +1.75 | +2.2% (-1.1 to +5.9) | +3.1% (-0.4 to +6.8) |
| +2 | +1.8% (-2.6 to +6.1) | +2.3% (-2.2 to +6.7) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 67 | 38 | 58.2% | 60.4% | -2.2 (-9.8 to +47.3) | 1.515 (0.652 to 4.699) | 61.1% | -2.9 (-10.8 to +47.1) |
| dc | 91 | 42 | 61.5% | 64.0% | -2.4 (-12.4 to +18.9) | 0.090 (-1.316 to 0.534) | 63.7% | -2.2 (-12.1 to +19.4) |
| ah_plus | 387 | 77 | 66.7% | 67.9% | -1.3 (-2.0 to +7.4) | 0.876 (0.719 to 1.495) | 67.1% | -0.4 (-1.2 to +8.7) |
| ah_zero_minus | 199 | 76 | 59.3% | 62.2% | -2.9 (-15.5 to +8.2) | 1.041 (0.808 to 2.303) | 62.8% | -3.5 (-16.3 to +7.4) |
| all | 744 | 77 | 63.3% | 65.2% | -1.9 (-4.8 to +6.2) | 0.921 (0.833 to 1.406) | 65.0% | -1.7 (-4.5 to +6.7) |

## UCL/UEL diagnostic (window 3, D)

Live correction monitoring, UCL and UEL kickoffs 3 Nov - 9 Dec 2026, priced by D. Not part of the verdict.

### D

72 fixtures over 3 gameweeks, kickoffs 2026-11-03 to 2026-12-08. UEFA Champions League 36, UEFA Europa League 36.

Only 3 gameweeks: intervals that resample so few whole gameweeks understate the uncertainty (some collapse to a point), so read them as descriptive.

| Quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 2+ actual - corrected (pts) | 3+ actual | 3+ corrected | 3+ uncorrected | 3+ actual - corrected (pts) |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cagiest | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| Q2 | 3 | 33.3% (0.0 to 50.0) | 32.3% | 35.2% | +1.0 (-31.8 to +17.4) | 0.0% (0.0 to 0.0) | 12.0% | 13.3% | -12.0 (-12.4 to -11.8) |
| Q3 | 9 | 33.3% (28.6 to 50.0) | 34.9% | 36.4% | -1.6 (-6.2 to +14.8) | 11.1% (0.0 to 14.3) | 13.5% | 14.1% | -2.4 (-12.8 to +0.6) |
| Q4 | 29 | 34.5% (0.0 to 43.8) | 40.5% | 40.9% | -6.1 (-41.8 to +3.1) | 6.9% (0.0 to 12.5) | 18.4% | 17.9% | -11.5 (-19.1 to -6.1) |
| Q5 most open | 31 | 38.7% (33.3 to 50.0) | 54.5% | 55.0% | -15.8 (-22.2 to -3.5) | 16.1% (0.0 to 30.0) | 31.7% | 31.9% | -15.6 (-30.9 to -1.0) |
| pooled | 72 | 36.1% (22.2 to 41.2) | 45.5% | 46.2% | -9.4 (-27.6 to -1.8) | 11.1% (0.0 to 17.6) | 23.2% | 23.3% | -12.1 (-27.0 to -3.4) |

| Margin | Corrected log loss | Uncorrected log loss | Gain x1000 (uncorrected - corrected; + = correction helps) |
|---|---|---|---|
| 2+ | 0.65623 | 0.65798 | +1.75 (-16.83 to +6.64) |
| 3+ | 0.39754 | 0.40227 | +4.73 (-17.43 to +9.79) |

Corrected 2+ calibration: slope 0.964 (0.282 to 116.647) (uncorrected 1.010 (0.254 to 112.529)); level (actual - corrected) -9.4 (-27.6 to -1.8) pts.

| AH line (both sides) | Return at corrected fair price | Return at uncorrected fair price |
|---|---|---|
| pooled | +9.4% (+1.6 to +25.6) | +10.1% (+2.3 to +24.4) |
| +1 | +10.6% (-0.3 to +34.4) | +11.5% (+0.5 to +33.3) |
| +1.25 | +9.6% (+1.3 to +27.5) | +10.4% (+2.2 to +26.3) |
| +1.5 | +9.2% (+2.2 to +24.3) | +10.0% (+3.2 to +23.0) |
| +1.75 | +8.9% (+2.3 to +22.0) | +9.5% (+2.9 to +20.7) |
| +2 | +8.7% (+2.5 to +19.6) | +8.9% (+2.7 to +18.4) |

| No-loss family | Offers | Fixtures | Observed | Corrected forecast | Level, corrected (pts) | Slope, corrected | Uncorrected forecast | Level, uncorrected (pts) |
|---|---|---|---|---|---|---|---|---|
| win | 10 | 5 | 60.0% | 61.4% | -1.4 (-1.4 to -1.4) | -1.905 (-1.905 to -1.905) | 61.4% | -1.4 (-1.4 to -1.4) |
| dc | 20 | 7 | 55.0% | 64.0% | -9.0 (-12.1 to -8.6) | 8.072 (8.072 to 267.879) | 64.0% | -9.0 (-12.5 to -8.6) |
| ah_plus | 48 | 9 | 52.1% | 66.2% | -14.1 (-16.2 to +0.3) | 2.360 (0.043 to 2.741) | 66.3% | -14.2 (-16.2 to -0.4) |
| ah_zero_minus | 22 | 9 | 68.2% | 61.8% | +6.4 (-66.7 to +9.9) | 0.271 (0.271 to 0.421) | 62.0% | +6.2 (-67.0 to +9.7) |
| all | 100 | 9 | 57.0% | 64.3% | -7.3 (-9.9 to -7.0) | 1.464 (-0.869 to 1.594) | 64.4% | -7.4 (-10.5 to -7.1) |
