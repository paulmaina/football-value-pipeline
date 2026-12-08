# Phase 12 step B8.4: C6-NL0 and C6S2 on the first forward holdout, scored once

Declaration `evaluation/declarations/c6_nl0_c6s2_forward_holdout.json` (sha256 2d852a5731f67b97), committed and pushed before any holdout row was read; scored once on 2026-12-08T10:21 UTC from commit 4c5c29f34 (setup 758f92538b870bbd); recorded in evaluation/forward_holdout_ledger.json. Period 2026-10-11 to 2026-12-01 (Bet365), run end 2026-12-02; forward holdout 2 and the European holdout not read. Gains are C6 minus model (positive = model better); intervals at 97.5% (Bonferroni over the two models), whole weeks resampled.

**Outcome: neither passes. C6 stays. Nothing live changes; the report is saved.**

Both models pass condition 1 (C6S2 clear of zero even at 97.5%) and condition 3, and both fail condition 2: on these matches C6 itself is 3.5 points high on AH plus lines and 9.2 low on wins (on development it was 0.3 low and 4.8 low), so intercepts fixed on development plus validation move AH 0 and minus lines and wins most of the way but leave AH plus lines and 1X/X2 about 3.7 points high and wins about 5 points low. The win family has 272 events, so its level carries a standard error of about 3 points.

Sample: 477 fixtures, 5336 events, 8 weeks (count before scoring: 477 priced fixtures, 8 weeks; minimum 300 and 6: met). Events by family: ah_plus 3002, ah_zero_minus 1515, dc 547, win 272. C6S2 on the blend: 469 fixtures, C6 fallback 8. Priced from M: 80% of events.

## The three conditions

| Model | (1) No-loss log loss gain (97.5%) | (1) | (2) Levels within 2 points | (3) Slopes | Passes |
| --- | --- | --- | --- | --- | --- |
| C6-NL0 | +0.00251 (-0.00099 to +0.00641) | pass | fail | pass | no |
| C6S2 | +0.00760 (+0.00036 to +0.01367) | pass | fail | pass | no |

Per line family: level (mean forecast minus observed, points) and slope (C6's slope on the same events); a failing cell is marked:

| Model | ah_plus | ah_zero_minus | win | dc |
| --- | --- | --- | --- | --- |
| C6 | +3.5; 0.569 | -6.5; 0.608 | -9.2; 0.564 | +1.7; 0.835 |
| C6-NL0 | +3.8 (fails); 0.569 (0.569) | -2.0 (fails); 0.608 (0.608) | -4.5 (fails); 0.564 (0.564) | +3.9 (fails); 0.835 (0.835) |
| C6S2 | +3.7 (fails); 0.720 (0.569) | -1.9; 0.695 (0.608) | -5.1 (fails); 0.607 (0.564) | +3.7 (fails); 1.069 (0.835) |

Observed no-loss rates: ah_plus 0.651 (3002 events), ah_zero_minus 0.644 (1515 events), win 0.643 (272 events), dc 0.629 (547 events).

## Reported only

- C6-NL0 no-loss Brier gain: +0.00129 (-0.00026 to +0.00298).
- C6S2 no-loss Brier gain: +0.00315 (+0.00018 to +0.00572).
- AH all lines, C6 minus C6S2: +0.00264 (95% -0.00382 to +0.00802; 97.5% -0.00497 to +0.00856), 477 fixtures. C6-NL0 prices on C6's grid, so its AH all lines are C6's.

| League | C6-NL0 gain (97.5%) | C6S2 gain (97.5%) |
| --- | --- | --- |
| Bundesliga | +0.00159 (-0.00792 to +0.01356) | -0.00273 (-0.02229 to +0.02000) |
| EPL | -0.00240 (-0.00796 to +0.00306) | +0.02144 (-0.00066 to +0.04247) |
| Eredivisie | -0.00397 (-0.01220 to +0.00247) | -0.01028 (-0.02549 to +0.00338) |
| LaLiga | +0.00311 (-0.00570 to +0.01233) | +0.01353 (-0.00723 to +0.03521) |
| Ligue1 | +0.00286 (-0.00532 to +0.01155) | +0.00456 (-0.02003 to +0.03065) |
| PrimeiraLiga | -0.00320 (-0.01707 to +0.01284) | -0.00028 (-0.02016 to +0.02275) |
| SerieA | +0.00927 (+0.00415 to +0.01440) | +0.01104 (-0.01054 to +0.03422) |
| SuperLig | +0.00935 (-0.00105 to +0.01702) | +0.01664 (+0.00073 to +0.03259) |

## Practical comparison (reported only)

(a) Step A3's support setup on the 477 holdout fixtures (Bet365 real quotes, the rest priced from M), the no-loss rule with each model's probabilities, 15 picks per kickoff day; differences against C6, whole weeks resampled (95%). Points and percent per bet.

| List | Picks | No-loss rate | Strict win rate | Return per bet | Average odds | AH plus / AH 0 and minus / wins / 1X-X2 | Also cagey tier |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C6 | 378 | 74.1 (67.8 to 80.2) | 61.6 (55.1 to 69.3) | -3.5 (-13.3 to +6.5) | 1.376 | 55% / 16% / 10% / 19% | 56% |
| C6-NL0 | 378 | 75.4 (69.5 to 81.2) | 61.6 (55.3 to 69.4) | -2.2 (-11.4 to +7.4) | 1.378 | 48% / 23% / 10% / 19% | 58% |
| C6S2 | 378 | 74.9 (70.7 to 78.4) | 63.0 (58.8 to 67.6) | -2.5 (-9.2 to +3.5) | 1.369 | 47% / 20% / 11% / 22% | 57% |
| C6-NL0 minus C6 | changed 29 | +1.3 (+0.0 to +2.9) | +0.0 (-1.5 to +1.5) | +1.3 (-0.5 to +3.3) | | | |
| C6S2 minus C6 | changed 84 | +0.8 (-2.5 to +3.1) | +1.3 (-2.1 to +4.6) | +1.0 (-3.6 to +4.7) | | | |

(b) The saved live runs (46) rebuilt under each model (B8.2), graded on verified results for fixtures kicking off before 2026-12-02 only (graded 2026-12-08T10:32 UTC):

| List | Picks | No-loss rate | Strict win rate | Return per bet | Average odds |
| --- | --- | --- | --- | --- | --- |
| C6 | 266 | 65.8 | 58.6 | -2.5 | 1.579 |
| C6-NL0 | 266 | 63.9 | 56.0 | -5.2 | 1.584 |
| C6S2 | 266 | 63.9 | 56.0 | -5.1 | 1.585 |

3 kickoff weeks only, and most of these runs predate the FotMob store, so C6S2 mostly falls back to the grid of C6 there; too few weeks for a reliable interval.

- C6-NL0 minus C6: no-loss -1.9 (-2.7 to +0.0); strict win -2.6 (-4.1 to +0.0); return -2.7 (-3.5 to +0.0).
- C6S2 minus C6: no-loss -1.9 (-2.7 to +0.0); strict win -2.6 (-4.1 to +0.0); return -2.6 (-3.4 to +0.0).

## Leakage checks (all zero)

- feature_matches_not_finished_before_cutoff: 0
- fixtures_on_or_after_forward_holdout_2: 0
- research_rows_on_or_after_run_end: 0
- stored_matches_on_or_after_run_end: 0
- stored_european_holdout_matches_read: 0
- xg_fits_reading_rows_on_or_after_fit_end: 0
- holdout_xg_folds_not_equal_to_frozen_fit: 0
