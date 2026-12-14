# Research model (C6S2) calibration fix: results

Report only: nothing live reads this study and no production file changed. Written by `scripts/research_calibration_fix.py --stage report` from `results.json` (step 3, `--stage score`) and `picks.json` (step 5, `--stage picks`). Rule: `rule.md` (committed and pushed before any candidate was scored). Frozen candidate parameters: `frozen_parameters.json`.

## Verdict

**No candidate qualifies.** A1, A2, A3 all lower the no-loss log loss on validation and the retrospective period (A1 and A2 with Bonferroni intervals clear of zero in both groups; A3 not in the eight leagues), but none passes calibration in either group, so no holdout is opened and no declaration is written (rule.md, "Holdout"). C6S2 stays as it is.

- Eight leagues: the overall slope rises from 0.756 to 0.919 (A2) and the 0.8-0.9 overconfidence goes, but AH 0 and the big minus lines keep slopes near 0.4 and low tenths (0.3-0.7) stay 5-20 points below what happens: one step per AH family cannot fit bands that disagree with each other.
- Championship: the slope rises only from 0.566 to 0.716 (A2); its 0.8-0.9 tenth is still about 9 points overstated, and its retrospective slopes are far below validation's for C6S2 and every candidate, while M stays near 1.
- On the quoted main line alone (the line whose price is real), C6S2's slope is 0.389 (eight leagues) and 0.205 (Championship), and the best candidate reaches only 0.489 and 0.292; M is 0.869 and 0.809. Where the market makes a line close to even, the research model's departures from even are mostly wrong. A calibration that may not read prices cannot see that selection, and the research list picks exactly where research and price disagree, so the shortfall between predicted and delivered no-loss on picks is not something these candidates remove (an interpretation, not a tested rule).

| Candidate | Group | Gain, val + retro (alpha 0.05/3 interval) | Validation | Retrospective | Interval clear | Each period > 0 | Calibration | Passes |
|---|---|---|---|---|---|---|---|---|
| A1 | Eight leagues | +0.00152 (+0.00003 to +0.00316) | +0.00047 | +0.00238 | yes | yes | fail | no |
| A1 | Championship | +0.00376 (+0.00150 to +0.00661) | +0.00258 | +0.00441 | yes | yes | fail | no |
| A2 | Eight leagues | +0.00171 (+0.00003 to +0.00349) | +0.00063 | +0.00258 | yes | yes | fail | no |
| A2 | Championship | +0.00491 (+0.00216 to +0.00824) | +0.00393 | +0.00545 | yes | yes | fail | no |
| A3 | Eight leagues | +0.00161 (-0.00015 to +0.00349) | +0.00078 | +0.00228 | no | yes | fail | no |
| A3 | Championship | +0.00369 (+0.00151 to +0.00625) | +0.00259 | +0.00430 | yes | yes | fail | no |

Gain is C6S2 minus candidate no-loss log loss per event (positive: the candidate is better), week-resampled, 2,000 samples, seed 136.

The candidate with the largest pooled eight-league gain is **A2**; it is the one replayed on the archived runs in step 5 (rule.md), whether or not it qualifies.

## Why calibration fails

Per line band, validation and retrospective pooled: the logistic slope (candidate against C6S2 on the same events; a slope passes inside 0.90-1.10 or when closer to 1 than C6S2's) and the tenths of probability with 30+ distinct matches that are more than 5 points off (forecast vs observed). Bands with fewer than 30 fixtures are shown but not judged.

### Eight leagues

| Band | Judged | C6S2 slope | A1 slope | A2 slope | A3 slope | C6S2 failing tenths | A2 failing tenths |
|---|---|---|---|---|---|---|---|
| all | yes | 0.756 | 0.930 | 0.919 | 0.892 | 0.3-0.4: 37.0% vs 48.8% (124 matches); 0.4-0.5: 46.3% vs 52.3% (975 matches); 0.8-0.9: 83.2% vs 78.0% (1433 matches); 0.9-1.0: 93.4% vs 87.2% (65 matches) | 0.3-0.4: 36.8% vs 50.8% (45 matches); 0.4-0.5: 46.8% vs 51.9% (637 matches) |
| minus_big | yes | 0.336 | 0.408 | 0.404 | 0.517 | 0.4-0.5: 46.1% vs 60.9% (68 matches) | 0.4-0.5: 46.2% vs 56.4% (75 matches) |
| minus | yes | 0.873 | 1.069 | 1.090 | 1.065 | 0.3-0.4: 37.0% vs 44.4% (75 matches) | 0.3-0.4: 36.8% vs 47.8% (37 matches) |
| zero | yes | 0.318 | 0.395 | 0.417 | 0.358 | 0.5-0.6: 56.8% vs 74.2% (97 matches); 0.6-0.7: 66.0% vs 72.1% (600 matches) | 0.5-0.6: 57.1% vs 76.7% (60 matches); 0.6-0.7: 66.4% vs 71.8% (667 matches) |
| plus | yes | 0.733 | 0.934 | 0.950 | 0.891 | 0.3-0.4: 37.1% vs 63.8% (33 matches); 0.4-0.5: 46.4% vs 52.7% (335 matches); 0.8-0.9: 83.1% vs 77.6% (947 matches); 0.9-1.0: 94.0% vs 84.4% (35 matches) | 0.4-0.5: 47.4% vs 56.8% (149 matches) |
| plus_big | yes | 0.683 | 0.871 | 0.842 | 0.798 | 0.4-0.5: 46.4% vs 58.4% (75 matches); 0.8-0.9: 83.2% vs 77.0% (412 matches) | none |

### Championship

| Band | Judged | C6S2 slope | A1 slope | A2 slope | A3 slope | C6S2 failing tenths | A2 failing tenths |
|---|---|---|---|---|---|---|---|
| all | yes | 0.566 | 0.693 | 0.716 | 0.671 | 0.3-0.4: 36.9% vs 56.2% (39 matches); 0.4-0.5: 46.6% vs 55.8% (245 matches); 0.8-0.9: 83.0% vs 74.2% (378 matches) | 0.8-0.9: 82.8% vs 73.6% (262 matches) |
| minus_big | no | -3.907 | -4.644 (fails) | -4.259 (fails) | -4.480 (fails) | none | none |
| minus | yes | 0.240 | 0.285 | 0.293 | 0.275 | 0.3-0.4: 36.9% vs 54.3% (30 matches); 0.6-0.7: 64.6% vs 55.1% (91 matches) | 0.6-0.7: 64.0% vs 55.6% (95 matches) |
| zero | yes | 0.077 | 0.092 | 0.095 | 0.089 | 0.5-0.6: 56.1% vs 72.2% (36 matches); 0.7-0.8: 74.5% vs 68.9% (338 matches); 0.8-0.9: 83.0% vs 76.5% (98 matches) | 0.8-0.9: 82.6% vs 73.7% (57 matches) |
| plus | yes | 0.485 | 0.604 | 0.637 | 0.585 | 0.4-0.5: 47.2% vs 62.8% (70 matches); 0.5-0.6: 56.1% vs 62.7% (278 matches); 0.8-0.9: 83.0% vs 73.9% (311 matches) | 0.5-0.6: 56.6% vs 62.6% (272 matches); 0.8-0.9: 82.6% vs 73.2% (182 matches) |
| plus_big | yes | 0.298 | 0.371 | 0.394 | 0.360 | 0.8-0.9: 83.5% vs 73.0% (88 matches) | 0.8-0.9: 83.6% vs 75.0% (65 matches) |

The tenth rule is judged within line bands; over every event (row "all") only the slope is judged.

## Figures by period

Every in-window event (odds in (1.20, 2.00]), all line bands. M is the margin-free market benchmark (never a target or input).

### Eight leagues

| Period | Model | Events | Fixtures | Log loss | Brier | Slope | Intercept | Forecast | Observed | Failing tenths |
|---|---|---|---|---|---|---|---|---|---|---|
| development | C6S2 (baseline) | 62,948 | 6,875 | 0.62142 | 0.21501 | 0.766 | +0.147 | 67.1% | 66.9% | 3 |
| development | A1 | 62,948 | 6,875 | 0.61980 | 0.21465 | 0.995 | +0.010 | 66.7% | 66.9% | 1 |
| development | A2 | 62,948 | 6,875 | 0.61920 | 0.21443 | 0.994 | +0.010 | 66.7% | 66.9% | 1 |
| development | A3 | 62,948 | 6,875 | 0.61894 | 0.21434 | 1.004 | -0.003 | 66.9% | 66.9% | 2 |
| development | M (benchmark) | 62,948 | 6,875 | 0.60977 | 0.21044 | 1.112 | -0.017 | 65.7% | 66.9% | 0 |
| validation | C6S2 (baseline) | 11,977 | 1,305 | 0.61516 | 0.21257 | 0.823 | +0.129 | 67.3% | 67.4% | 2 |
| validation | A1 | 11,977 | 1,305 | 0.61469 | 0.21242 | 0.993 | +0.021 | 67.1% | 67.4% | 1 |
| validation | A2 | 11,977 | 1,305 | 0.61453 | 0.21236 | 0.980 | +0.029 | 67.1% | 67.4% | 1 |
| validation | A3 | 11,977 | 1,305 | 0.61439 | 0.21229 | 0.969 | +0.034 | 67.2% | 67.4% | 1 |
| validation | M (benchmark) | 11,977 | 1,305 | 0.60491 | 0.20817 | 1.137 | -0.009 | 65.8% | 67.4% | 0 |
| retrospective | C6S2 (baseline) | 14,852 | 1,579 | 0.62645 | 0.21751 | 0.708 | +0.169 | 66.9% | 66.3% | 3 |
| retrospective | A1 | 14,852 | 1,579 | 0.62408 | 0.21674 | 0.883 | +0.060 | 66.7% | 66.3% | 2 |
| retrospective | A2 | 14,852 | 1,579 | 0.62387 | 0.21663 | 0.875 | +0.066 | 66.7% | 66.3% | 1 |
| retrospective | A3 | 14,852 | 1,579 | 0.62417 | 0.21674 | 0.839 | +0.086 | 66.8% | 66.3% | 2 |
| retrospective | M (benchmark) | 14,852 | 1,579 | 0.61484 | 0.21264 | 1.066 | +0.008 | 65.3% | 66.3% | 0 |
| validation and retrospective | C6S2 (baseline) | 26,829 | 2,884 | 0.62141 | 0.21531 | 0.756 | +0.154 | 67.1% | 66.8% | 4 |
| validation and retrospective | A1 | 26,829 | 2,884 | 0.61989 | 0.21481 | 0.930 | +0.045 | 66.9% | 66.8% | 2 |
| validation and retrospective | A2 | 26,829 | 2,884 | 0.61970 | 0.21472 | 0.919 | +0.051 | 66.9% | 66.8% | 2 |
| validation and retrospective | A3 | 26,829 | 2,884 | 0.61980 | 0.21475 | 0.892 | +0.066 | 66.9% | 66.8% | 2 |
| validation and retrospective | M (benchmark) | 26,829 | 2,884 | 0.61041 | 0.21065 | 1.098 | +0.000 | 65.5% | 66.8% | 0 |

### Championship

| Period | Model | Events | Fixtures | Log loss | Brier | Slope | Intercept | Forecast | Observed | Failing tenths |
|---|---|---|---|---|---|---|---|---|---|---|
| development | C6S2 (baseline) | 14,824 | 1,628 | 0.62209 | 0.21555 | 0.772 | +0.110 | 67.7% | 66.6% | 2 |
| development | A1 | 14,824 | 1,628 | 0.62023 | 0.21500 | 1.024 | -0.043 | 67.1% | 66.6% | 0 |
| development | A2 | 14,824 | 1,628 | 0.61967 | 0.21479 | 1.028 | -0.044 | 67.1% | 66.6% | 0 |
| development | A3 | 14,824 | 1,628 | 0.62016 | 0.21494 | 0.991 | +0.005 | 66.6% | 66.6% | 0 |
| development | M (benchmark) | 14,824 | 1,628 | 0.61425 | 0.21249 | 1.010 | +0.001 | 66.4% | 66.6% | 0 |
| validation | C6S2 (baseline) | 2,364 | 258 | 0.62569 | 0.21686 | 0.713 | +0.149 | 67.8% | 66.6% | 2 |
| validation | A1 | 2,364 | 258 | 0.62311 | 0.21603 | 0.880 | +0.038 | 67.6% | 66.6% | 1 |
| validation | A2 | 2,364 | 258 | 0.62177 | 0.21546 | 0.908 | +0.021 | 67.5% | 66.6% | 1 |
| validation | A3 | 2,364 | 258 | 0.62311 | 0.21601 | 0.851 | +0.081 | 67.0% | 66.6% | 1 |
| validation | M (benchmark) | 2,364 | 258 | 0.60900 | 0.21008 | 1.148 | -0.087 | 66.4% | 66.6% | 2 |
| retrospective | C6S2 (baseline) | 4,270 | 452 | 0.64645 | 0.22626 | 0.488 | +0.269 | 67.4% | 65.4% | 4 |
| retrospective | A1 | 4,270 | 452 | 0.64204 | 0.22466 | 0.596 | +0.199 | 67.2% | 65.4% | 2 |
| retrospective | A2 | 4,270 | 452 | 0.64100 | 0.22423 | 0.617 | +0.184 | 67.2% | 65.4% | 2 |
| retrospective | A3 | 4,270 | 452 | 0.64215 | 0.22472 | 0.576 | +0.228 | 66.6% | 65.4% | 2 |
| retrospective | M (benchmark) | 4,270 | 452 | 0.62323 | 0.21665 | 0.980 | -0.005 | 65.7% | 65.4% | 0 |
| validation and retrospective | C6S2 (baseline) | 6,634 | 710 | 0.63905 | 0.22291 | 0.566 | +0.228 | 67.5% | 65.8% | 3 |
| validation and retrospective | A1 | 6,634 | 710 | 0.63530 | 0.22158 | 0.693 | +0.145 | 67.4% | 65.8% | 1 |
| validation and retrospective | A2 | 6,634 | 710 | 0.63414 | 0.22110 | 0.716 | +0.130 | 67.3% | 65.8% | 1 |
| validation and retrospective | A3 | 6,634 | 710 | 0.63536 | 0.22162 | 0.671 | +0.179 | 66.8% | 65.8% | 2 |
| validation and retrospective | M (benchmark) | 6,634 | 710 | 0.61816 | 0.21431 | 1.038 | -0.033 | 66.0% | 65.8% | 0 |

## Line bands, validation and retrospective pooled

### Eight leagues

| Band | Model | Events | Fixtures | Log loss | Slope | Forecast | Observed |
|---|---|---|---|---|---|---|---|
| minus_big | C6S2 (baseline) | 655 | 302 | 0.69034 | 0.336 | 58.1% | 57.1% |
| minus_big | A1 | 655 | 302 | 0.68604 | 0.408 | 58.5% | 57.1% |
| minus_big | A2 | 655 | 302 | 0.68577 | 0.404 | 56.7% | 57.1% |
| minus_big | A3 | 655 | 302 | 0.68244 | 0.517 | 58.4% | 57.1% |
| minus_big | M (benchmark) | 655 | 302 | 0.67907 | 0.709 | 57.8% | 57.1% |
| minus | C6S2 (baseline) | 5,488 | 2,233 | 0.65645 | 0.873 | 60.0% | 60.0% |
| minus | A1 | 5,488 | 2,233 | 0.65586 | 1.069 | 60.0% | 60.0% |
| minus | A2 | 5,488 | 2,233 | 0.65606 | 1.090 | 59.8% | 60.0% |
| minus | A3 | 5,488 | 2,233 | 0.65456 | 1.065 | 60.0% | 60.0% |
| minus | M (benchmark) | 5,488 | 2,233 | 0.64692 | 1.286 | 58.1% | 60.0% |
| zero | C6S2 (baseline) | 2,429 | 2,261 | 0.56671 | 0.318 | 73.3% | 75.2% |
| zero | A1 | 2,429 | 2,261 | 0.56597 | 0.395 | 71.4% | 75.2% |
| zero | A2 | 2,429 | 2,261 | 0.56343 | 0.417 | 72.6% | 75.2% |
| zero | A3 | 2,429 | 2,261 | 0.56676 | 0.358 | 71.7% | 75.2% |
| zero | M (benchmark) | 2,429 | 2,261 | 0.55448 | 0.859 | 73.1% | 75.2% |
| plus | C6S2 (baseline) | 13,719 | 2,520 | 0.61392 | 0.733 | 68.3% | 68.2% |
| plus | A1 | 13,719 | 2,520 | 0.61228 | 0.934 | 68.3% | 68.2% |
| plus | A2 | 13,719 | 2,520 | 0.61176 | 0.950 | 67.9% | 68.2% |
| plus | A3 | 13,719 | 2,520 | 0.61229 | 0.891 | 68.4% | 68.2% |
| plus | M (benchmark) | 13,719 | 2,520 | 0.60272 | 1.097 | 67.1% | 68.2% |
| plus_big | C6S2 (baseline) | 4,538 | 1,775 | 0.62103 | 0.683 | 69.9% | 67.7% |
| plus_big | A1 | 4,538 | 1,775 | 0.61869 | 0.871 | 69.5% | 67.7% |
| plus_big | A2 | 4,538 | 1,775 | 0.62031 | 0.842 | 70.6% | 67.7% |
| plus_big | A3 | 4,538 | 1,775 | 0.61984 | 0.798 | 69.7% | 67.7% |
| plus_big | M (benchmark) | 4,538 | 1,775 | 0.60954 | 1.101 | 66.9% | 67.7% |

### Championship

| Band | Model | Events | Fixtures | Log loss | Slope | Forecast | Observed |
|---|---|---|---|---|---|---|---|
| minus_big | C6S2 (baseline) | 37 | 19 | 0.80395 | -3.907 | 53.0% | 43.2% |
| minus_big | A1 | 37 | 19 | 0.79063 | -4.644 | 54.1% | 43.2% |
| minus_big | A2 | 37 | 19 | 0.78079 | -4.259 | 52.5% | 43.2% |
| minus_big | A3 | 37 | 19 | 0.78955 | -4.480 | 53.0% | 43.2% |
| minus_big | M (benchmark) | 37 | 19 | 0.77917 | -2.336 | 56.6% | 43.2% |
| minus | C6S2 (baseline) | 1,037 | 500 | 0.70492 | 0.240 | 56.1% | 52.3% |
| minus | A1 | 1,037 | 500 | 0.70195 | 0.285 | 56.7% | 52.3% |
| minus | A2 | 1,037 | 500 | 0.70131 | 0.293 | 56.6% | 52.3% |
| minus | A3 | 1,037 | 500 | 0.70108 | 0.275 | 55.8% | 52.3% |
| minus | M (benchmark) | 1,037 | 500 | 0.68062 | 0.940 | 55.0% | 52.3% |
| zero | C6S2 (baseline) | 717 | 649 | 0.62299 | 0.077 | 72.0% | 70.2% |
| zero | A1 | 717 | 649 | 0.61823 | 0.092 | 70.3% | 70.2% |
| zero | A2 | 717 | 649 | 0.61779 | 0.095 | 71.6% | 70.2% |
| zero | A3 | 717 | 649 | 0.61894 | 0.089 | 70.0% | 70.2% |
| zero | M (benchmark) | 717 | 649 | 0.59912 | 1.116 | 71.8% | 70.2% |
| plus | C6S2 (baseline) | 4,170 | 685 | 0.63196 | 0.485 | 69.0% | 67.4% |
| plus | A1 | 4,170 | 685 | 0.62828 | 0.604 | 68.9% | 67.4% |
| plus | A2 | 4,170 | 685 | 0.62691 | 0.637 | 68.5% | 67.4% |
| plus | A3 | 4,170 | 685 | 0.62836 | 0.585 | 68.4% | 67.4% |
| plus | M (benchmark) | 4,170 | 685 | 0.61154 | 0.993 | 67.3% | 67.4% |
| plus_big | C6S2 (baseline) | 673 | 338 | 0.58957 | 0.298 | 72.4% | 73.1% |
| plus_big | A1 | 673 | 338 | 0.58568 | 0.371 | 71.7% | 73.1% |
| plus_big | A2 | 673 | 338 | 0.58482 | 0.394 | 72.6% | 73.1% |
| plus_big | A3 | 673 | 338 | 0.58652 | 0.360 | 71.3% | 73.1% |
| plus_big | M (benchmark) | 673 | 338 | 0.57434 | 0.996 | 68.7% | 73.1% |

## Leagues, validation and retrospective pooled

Per-league gains use a plain 95% week-resampled interval (no Bonferroni); nothing is judged per league. Eredivisie, Primeira Liga and Süper Lig enter only from 11 Oct 2026 (their 16 Jan - 10 Oct 2026 holdout is never built).

| League | Events | C6S2 slope | A1 slope | A2 slope | A3 slope | A1 gain (95%) | A2 gain (95%) | A3 gain (95%) |
|---|---|---|---|---|---|---|---|---|
| Bundesliga | 3,686 | 0.594 | 0.719 | 0.717 | 0.926 | +0.00262 (-0.00084 to +0.00611) | +0.00271 (-0.00146 to +0.00676) | +0.00389 (-0.00277 to +0.01054) |
| Championship | 6,634 | 0.566 | 0.693 | 0.716 | 0.671 | +0.00376 (+0.00178 to +0.00598) | +0.00491 (+0.00260 to +0.00748) | +0.00369 (+0.00185 to +0.00567) |
| EPL | 4,662 | 0.831 | 1.010 | 1.011 | 0.954 | +0.00134 (-0.00114 to +0.00353) | +0.00194 (-0.00099 to +0.00453) | +0.00141 (-0.00060 to +0.00321) |
| Eredivisie | 1,867 | 0.580 | 0.804 | 0.860 | 0.879 | +0.00519 (-0.00093 to +0.01122) | +0.00706 (-0.00048 to +0.01458) | +0.00446 (-0.00349 to +0.01246) |
| LaLiga | 4,659 | 0.900 | 1.079 | 1.053 | 0.902 | -0.00050 (-0.00231 to +0.00126) | -0.00056 (-0.00300 to +0.00172) | -0.00028 (-0.00154 to +0.00091) |
| Ligue1 | 3,856 | 0.810 | 0.979 | 0.980 | 0.960 | +0.00103 (-0.00122 to +0.00333) | +0.00167 (-0.00113 to +0.00459) | +0.00133 (-0.00144 to +0.00404) |
| PrimeiraLiga | 1,731 | 0.964 | 1.254 | 1.181 | 1.216 | -0.00028 (-0.00552 to +0.00504) | -0.00145 (-0.00817 to +0.00525) | -0.00017 (-0.00465 to +0.00444) |
| SerieA | 4,642 | 0.735 | 0.860 | 0.832 | 0.725 | +0.00070 (-0.00121 to +0.00274) | +0.00044 (-0.00163 to +0.00274) | -0.00108 (-0.00218 to +0.00006) |
| SuperLig | 1,726 | 0.502 | 0.687 | 0.671 | 1.008 | +0.00632 (+0.00075 to +0.01180) | +0.00601 (-0.00013 to +0.01202) | +0.00893 (-0.00054 to +0.01829) |

## Quoted main lines only (price-dependence check)

Which offers are events depends on prices, and 85.0% of development events, 82.9% of retrospective events, 84.6% of validation events are AH lines priced from M at live Pinnacle margins, not quoted (PR #321 method (a)). **Every figure above rests mostly on model-priced lines for its event selection** (the outcome and the model probability never depend on a price). Below, the same comparison on the quoted main line only, validation and retrospective pooled, all bands:

| Group | Model | Events | Fixtures | Log loss | Slope | Forecast | Observed | Failing tenths |
|---|---|---|---|---|---|---|---|---|
| Eight leagues | C6S2 (baseline) | 4,375 | 2,882 | 0.69475 | 0.389 | 57.6% | 54.6% | 3 |
| Eight leagues | A1 | 4,375 | 2,882 | 0.69317 | 0.467 | 58.8% | 54.6% | 3 |
| Eight leagues | A2 | 4,375 | 2,882 | 0.69269 | 0.489 | 58.8% | 54.6% | 3 |
| Eight leagues | A3 | 4,375 | 2,882 | 0.69315 | 0.465 | 58.7% | 54.6% | 3 |
| Eight leagues | M (benchmark) | 4,375 | 2,882 | 0.68077 | 0.869 | 54.2% | 54.6% | 0 |
| Championship | C6S2 (baseline) | 1,096 | 710 | 0.70582 | 0.205 | 57.7% | 53.8% | 3 |
| Championship | A1 | 1,096 | 710 | 0.70275 | 0.259 | 58.8% | 53.8% | 2 |
| Championship | A2 | 1,096 | 710 | 0.70226 | 0.292 | 58.9% | 53.8% | 2 |
| Championship | A3 | 1,096 | 710 | 0.70181 | 0.250 | 57.9% | 53.8% | 2 |
| Championship | M (benchmark) | 1,096 | 710 | 0.68288 | 0.809 | 54.5% | 53.8% | 0 |

## Frozen parameters (development only)

A1 and A2 steps: logit p' = a + b logit p on C6S2's raw AH no-loss, per C6S2 group and AH family. C6S2's frozen step bounds b at 0.85 or above; the free fits land well below it.

| Step | A1 a | A1 b | A2 a | A2 b | A3 a | A3 b | Events |
|---|---|---|---|---|---|---|---|
| blend|ah_plus | 0.275 | 0.683 | 0.211 | 0.731 | 0.274 | 0.681 | 35,576 |
| blend|ah_zero_minus | 0.207 | 0.715 | 0.252 | 0.764 | 0.206 | 0.717 | 16,446 |
| c6_fallback|ah_plus | 0.312 | 0.530 | 0.267 | 0.567 | 0.313 | 0.525 | 17,985 |
| c6_fallback|ah_zero_minus | 0.326 | 0.570 | 0.350 | 0.629 | 0.333 | 0.562 | 7,765 |

A2's supremacy scale: pooled slope 0.896; between-league variance beyond sampling noise tau^2 = 0.0000, so empirical Bayes shrinks every league fully to the pooled value and A2 is one supremacy scale for all nine leagues. Raw league slopes (standard error): Bundesliga 0.845 (0.073), Championship 0.801 (0.063), EPL 0.894 (0.059), Eredivisie 0.910 (0.056), LaLiga 0.995 (0.060), Ligue1 0.932 (0.067), PrimeiraLiga 0.910 (0.055), SerieA 0.941 (0.059), SuperLig 0.825 (0.063).

A3 league offsets (prior sd 0.20): Bundesliga +0.060 / -0.156, Championship -0.041 / +0.024, EPL -0.054 / +0.042, Eredivisie -0.042 / -0.053, LaLiga -0.020 / +0.141, Ligue1 -0.068 / +0.015, PrimeiraLiga +0.028 / +0.023, SerieA -0.011 / +0.136, SuperLig +0.152 / -0.182 (intercept / slope).

## Holdout (step 4)

Not opened: nothing qualified. No declaration was written; the locked holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan - 10 Oct 2026), forward holdout 2 (from 2 Dec 2026) and the cagey refit holdout (from 10 Dec 2026) stay unread and their ledgers unchanged. A Championship holdout would have been prospective: the PR #320 gate scored every completed Championship match from 1 Aug 2022 to 9 Dec 2026 (2,362), so none is outside it. UCL and UEL were not scored (rule.md: only if a candidate qualifies domestically).

## Effect on picks (step 5, report only)

A2 replayed beside C6S2 on 64 archived runs (2026-11-18 21:46 to 2026-12-13 20:34 UTC: every run since 16 Nov 2026), each from its frozen forecasts at its own clock (FotMob as collected before it), under today's rules: value rule `local-research-no-loss-120-200-v1` on Asian handicap lines and the AH-only master (`master_shortlist.previous_live(..., ah_only=True)`). Recorded C6S2 blocks are ignored in both arms (`research_no_loss_live.c6_only`), so the arms differ only in the research list's AH no-loss columns. The value list picks one offer per fixture and market group, so its Asian handicap picks are those of an AH-only list.

| Count (all runs) | C6S2 | A2 |
|---|---|---|
| Research list AH picks | 1,012 | 1,012 |
| Master picks | 600 | 600 |
| Research-filled master slots (value list only, not the cagey tier) | 59 | 58 |
| Master picks passing research no-loss >= 70% (counterfactual) | 471 of 600 | 451 of 600 |

Research list: 58 picks added and 58 removed under A2 (the same total: the arm changes which offer is picked, not how many). Master: 2 picks added and 2 removed, in 2 of 64 runs; research-filled slots gained 1, lost 2.

**The live AH-only master has no research no-loss >= 70% check.** Its inclusion and fill read the market view only; research reaches it only through the value list's nominations. The 70% row applies the dormant strong master's `research_gate` to each arm's master picks as a counterfactual.

### Predicted against delivered no-loss (research list picks, kickoff before 2026-12-02)

Graded on verified results as the weekly review grades the value list (graded 2026-12-14); forward holdout 2 (from 2 Dec 2026) is not read. Prices are the run's recorded Pinnacle quotes, so these figures do not rest on lines priced from M.

| Arm | Picks | Fixtures | Weeks | Predicted no-loss | Delivered no-loss | Return per bet | Average odds |
|---|---|---|---|---|---|---|---|
| C6S2 | 163 | 163 | 3 | 72.9% | 66.9% | -0.028 | 1.59 |
| A2 | 163 | 163 | 3 | 73.0% | 67.5% | -0.021 | 1.59 |

Small samples: a few weeks of graded picks; no interval is claimed and nothing is judged on them.

