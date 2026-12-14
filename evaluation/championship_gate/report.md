# Championship release gate

Rule `championship-ah-no-loss-v1` (championship_config.json, decided 2026-12-14 before any Championship forecast was scored). Matches: every E1 match from 1 Aug 2022 to 2026-12-10 (exclusive), walk-forward (90 folds). Written by `scripts/championship_release_gate.py`.

**Result: FAIL. Shortlists: excluded.**

| Tier | Events | Matches | Mean forecast | Observed | Slope | Slope 0.90-1.10 | Failing bands | Passes |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| Research (C6S2, c6_fallback) | 23,821 | 2,362 | 68.5% | 67.5% | 0.707 | no | 10 | no |
| Cagey (D_pow2) | 23,821 | 2,362 | 68.1% | 67.5% | 0.975 | yes | 2 | no |
| Research, C6 uncalibrated (context) | 23,821 | 2,362 | 67.3% | 67.5% | 0.594 | no | 13 | no |
| Market M (reference) | 23,821 | 2,362 | 67.3% | 67.5% | 1.028 | yes | 3 | no |

Matches by period: development 1,628, retrospective 476, validation 258. Events by bookmaker: bet365 4,819, pinnacle 19,002.

## Research (C6S2, c6_fallback): per line band

| Line band | Events | Matches | Mean forecast | Observed | Slope (not gated) | Failing bands |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| -3 | 3 | 3 | 38.0% | 0.0% | 0.000 | none |
| -2 | 209 | 119 | 50.9% | 52.6% | 0.357 | 0.4-0.5: 54 matches, 46.0% vs 55.0% (z 1.61); 0.5-0.6: 44 matches, 54.6% vs 44.1% (z 2.04) |
| -1 | 3,329 | 1,623 | 58.7% | 54.4% | 0.530 | 0.3-0.4: 41 matches, 36.6% vs 59.3% (z 3.46); 0.5-0.6: 745 matches, 55.6% vs 49.8% (z 4.32); 0.6-0.7: 400 matches, 64.3% vs 58.7% (z 3.97); 0.7-0.8: 97 matches, 73.4% vs 66.7% (z 2.73) |
| +0 | 12,309 | 2,179 | 66.9% | 65.6% | 0.512 | 0.7-0.8: 1509 matches, 74.3% vs 69.0% (z 7.69); 0.8-0.9: 465 matches, 83.1% vs 77.6% (z 4.35); 0.9-1.0: 30 matches, 92.6% vs 74.5% (z 4.96) |
| +1 | 7,060 | 2,324 | 75.0% | 76.0% | 0.480 | 0.5-0.6: 75 matches, 56.5% vs 67.3% (z 3.06) |
| +2 | 888 | 360 | 80.3% | 78.0% | 0.269 | none |
| +3 | 23 | 23 | 86.1% | 91.3% | 1.849 | none |

## Cagey (D_pow2): per line band

| Line band | Events | Matches | Mean forecast | Observed | Slope (not gated) | Failing bands |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| -3 | 3 | 3 | 40.5% | 0.0% | -0.000 | none |
| -2 | 209 | 119 | 51.5% | 52.6% | 0.102 | none |
| -1 | 3,329 | 1,623 | 56.7% | 54.4% | 0.928 | 0.6-0.7: 213 matches, 64.0% vs 56.6% (z 4.35); 0.7-0.8: 81 matches, 73.9% vs 79.4% (z 2.18) |
| +0 | 12,309 | 2,179 | 66.7% | 65.6% | 0.881 | none |
| +1 | 7,060 | 2,324 | 75.2% | 76.0% | 0.889 | none |
| +2 | 888 | 360 | 77.7% | 78.0% | 0.619 | none |
| +3 | 23 | 23 | 81.1% | 91.3% | -0.962 | none |

## Research, C6 uncalibrated (context): per line band

| Line band | Events | Matches | Mean forecast | Observed | Slope (not gated) | Failing bands |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| -3 | 3 | 3 | 28.8% | 0.0% | 0.000 | none |
| -2 | 209 | 119 | 43.2% | 52.6% | 0.304 | 0.3-0.4: 43 matches, 35.6% vs 50.8% (z 2.45); 0.4-0.5: 49 matches, 44.6% vs 51.6% (z 1.37) |
| -1 | 3,329 | 1,623 | 52.4% | 54.4% | 0.450 | 0.2-0.3: 32 matches, 26.7% vs 63.6% (z 5.53); 0.3-0.4: 223 matches, 36.2% vs 45.8% (z 3.35) |
| +0 | 12,309 | 2,179 | 65.8% | 65.6% | 0.440 | 0.3-0.4: 70 matches, 37.0% vs 54.5% (z 3.83); 0.4-0.5: 424 matches, 46.2% vs 53.2% (z 4.03); 0.7-0.8: 1075 matches, 74.4% vs 69.1% (z 7.23); 0.8-0.9: 358 matches, 83.4% vs 76.5% (z 5.74); 0.9-1.0: 31 matches, 93.4% vs 79.4% (z 4.46) |
| +1 | 7,060 | 2,324 | 75.9% | 76.0% | 0.408 | 0.5-0.6: 91 matches, 56.3% vs 66.5% (z 3.25); 0.8-0.9: 852 matches, 83.7% vs 78.2% (z 6.99); 0.9-1.0: 84 matches, 93.4% vs 82.2% (z 6.05) |
| +2 | 888 | 360 | 81.7% | 78.0% | 0.229 | 0.9-1.0: 36 matches, 92.3% vs 78.3% (z 4.35) |
| +3 | 23 | 23 | 88.0% | 91.3% | 1.572 | none |

## Market M (reference): per line band

| Line band | Events | Matches | Mean forecast | Observed | Slope (not gated) | Failing bands |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| -3 | 3 | 3 | 43.3% | 0.0% | -0.000 | none |
| -2 | 209 | 119 | 52.3% | 52.6% | 0.347 | none |
| -1 | 3,329 | 1,623 | 55.9% | 54.4% | 1.001 | 0.6-0.7: 201 matches, 63.8% vs 58.1% (z 3.30); 0.7-0.8: 68 matches, 73.2% vs 78.7% (z 1.93) |
| +0 | 12,309 | 2,179 | 66.4% | 65.6% | 0.914 | none |
| +1 | 7,060 | 2,324 | 73.6% | 76.0% | 0.922 | 0.4-0.5: 30 matches, 47.3% vs 40.5% (z 0.82) |
| +2 | 888 | 360 | 76.5% | 78.0% | 0.828 | none |
| +3 | 23 | 23 | 80.2% | 91.3% | -0.246 | none |

## Coverage

- matches: 2,362
- no_market_quote: 49

Line band k holds the lines k to k + 0.75, which share the no-loss event "side margin >= -k". Events of one match are nested; each counts once in its probability band, and a band is checked only when it holds at least 30 distinct matches. The z column is context: the rule gates on the 5-point gap alone.
