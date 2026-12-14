# Championship research baseline with real C6S2 (step 0)

The Championship release gate (`championship-ah-no-loss-v1`, PR #320) scored the research tier as C6S2 ran without FotMob history (`c6_fallback`). With the FotMob backfill stored (PR #323), C6S2 blends wherever both sides have fresh features. This re-scores the gate's own events (`evaluation/championship_gate/events.csv.gz`: 2,362 matches to 2026-12-10 exclusive, 23,821 events, the gate's lines, prices and outcomes) with real C6S2; nothing else changes. Report only: the gate's recorded result stands and is not re-recorded.

C6S2 blends on 1,715 of 2,362 matches (by period: development 981 of 1,628, retrospective 476 of 476, validation 258 of 258; 2022/23 has no FotMob history, so it stays on the fallback). Check: C6 rebuilt here equals the gate's C6 to 5.0e-11; leakage counters all zero.

## The gate's rule (slope 0.90-1.10 over every event; per floor family no tenth band of 30+ matches more than 5 points off)

| Research model | Mean forecast | Observed | Slope | Failing bands | Passes |
|---|---:|---:|---:|---:|---|
| C6S2 as gated (c6_fallback) | 68.5% | 67.5% | 0.707 | 10 | no |
| C6S2, real (blend where fresh) | 68.6% | 67.5% | 0.733 | 9 | no |
| Cagey (D_pow2), context | 68.1% | 67.5% | 0.975 | 2 | no |
| Market M, reference | 67.3% | 67.5% | 1.028 | 3 | no |

Real C6S2's failing bands: -2 0.4-0.5: 46 matches, 46.0% vs 63.9%; -1 0.3-0.4: 53 matches, 36.6% vs 50.8%; -1 0.6-0.7: 358 matches, 64.4% vs 57.4%; -1 0.7-0.8: 95 matches, 73.8% vs 67.2%; +0 0.8-0.9: 400 matches, 83.3% vs 76.1%; +0 0.9-1.0: 30 matches, 92.2% vs 73.8%; +1 0.5-0.6: 97 matches, 56.4% vs 68.1%; +1 0.9-1.0: 36 matches, 94.0% vs 81.9%; +2 0.6-0.7: 32 matches, 66.4% vs 77.5%.

## PR #321's AH metrics per line band (every gate event)

| Band | Model | Events (fixtures) | Mean forecast | Observed | Brier | Log loss | Slope | Intercept | Failing tenths |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| all | C6S2 real | 23,821 (2,362) | 68.6% | 67.5% | 0.2132 | 0.6174 | 0.73 | 0.15 | 2 |
| all | cagey (D_pow2) | 23,821 (2,362) | 68.1% | 67.5% | 0.2087 | 0.6059 | 0.98 | -0.01 | 0 |
| all | C6S2 as gated (fallback) | 23,821 (2,362) | 68.5% | 67.5% | 0.2139 | 0.6190 | 0.71 | 0.17 | 2 |
| all | M benchmark | 23,821 (2,362) | 67.3% | 67.5% | 0.2086 | 0.6058 | 1.03 | -0.01 | 0 |
| minus | C6S2 real | 3,448 (1,624) | 58.0% | 54.3% | 0.2471 | 0.6886 | 0.58 | -0.02 | 3 |
| minus | cagey (D_pow2) | 3,448 (1,624) | 56.4% | 54.3% | 0.2414 | 0.6751 | 0.91 | -0.07 | 2 |
| minus | C6S2 as gated (fallback) | 3,448 (1,624) | 58.4% | 54.3% | 0.2486 | 0.6917 | 0.52 | -0.01 | 4 |
| minus | M benchmark | 3,448 (1,624) | 55.7% | 54.3% | 0.2411 | 0.6744 | 0.99 | -0.06 | 2 |
| minus_big | C6S2 real | 93 (56) | 55.5% | 54.8% | 0.2577 | 0.7086 | -0.32 | 0.27 | 0 |
| minus_big | cagey (D_pow2) | 93 (56) | 55.3% | 54.8% | 0.2558 | 0.7061 | -0.43 | 0.29 | 0 |
| minus_big | C6S2 as gated (fallback) | 93 (56) | 52.8% | 54.8% | 0.2452 | 0.6831 | 0.83 | 0.10 | 1 |
| minus_big | M benchmark | 93 (56) | 55.8% | 54.8% | 0.2526 | 0.6991 | -0.22 | 0.25 | 0 |
| plus | C6S2 real | 14,318 (2,274) | 69.1% | 68.4% | 0.2117 | 0.6140 | 0.69 | 0.21 | 1 |
| plus | cagey (D_pow2) | 14,318 (2,274) | 68.8% | 68.4% | 0.2072 | 0.6027 | 0.95 | 0.02 | 0 |
| plus | C6S2 as gated (fallback) | 14,318 (2,274) | 68.6% | 68.4% | 0.2122 | 0.6150 | 0.67 | 0.24 | 1 |
| plus | M benchmark | 14,318 (2,274) | 68.2% | 68.4% | 0.2073 | 0.6029 | 1.01 | 0.01 | 0 |
| plus_big | C6S2 real | 3,633 (1,797) | 74.0% | 74.3% | 0.1900 | 0.5679 | 0.53 | 0.49 | 2 |
| plus_big | cagey (D_pow2) | 3,633 (1,797) | 73.5% | 74.3% | 0.1867 | 0.5595 | 0.87 | 0.17 | 0 |
| plus_big | C6S2 as gated (fallback) | 3,633 (1,797) | 74.9% | 74.3% | 0.1911 | 0.5712 | 0.45 | 0.56 | 3 |
| plus_big | M benchmark | 3,633 (1,797) | 72.0% | 74.3% | 0.1868 | 0.5596 | 0.93 | 0.19 | 1 |
| zero | C6S2 real | 2,329 (2,179) | 73.1% | 71.1% | 0.2073 | 0.6062 | 0.36 | 0.53 | 2 |
| zero | cagey (D_pow2) | 2,329 (2,179) | 73.2% | 71.1% | 0.2016 | 0.5916 | 1.02 | -0.12 | 0 |
| zero | C6S2 as gated (fallback) | 2,329 (2,179) | 74.1% | 71.1% | 0.2079 | 0.6077 | 0.35 | 0.53 | 3 |
| zero | M benchmark | 2,329 (2,179) | 72.7% | 71.1% | 0.2014 | 0.5912 | 1.06 | -0.13 | 0 |

## By period

| Period | Model | Fixtures | Log loss | Slope | Level gap |
|---|---|---:|---:|---:|---:|
| development | c6s2 | 1,628 | 0.6110 | 0.796 | +0.8 pts |
| development | fallback | 1,628 | 0.6139 | 0.744 | +0.8 pts |
| development | market | 1,628 | 0.6033 | 1.023 | -0.3 pts |
| retrospective | c6s2 | 476 | 0.6403 | 0.519 | +2.1 pts |
| retrospective | fallback | 476 | 0.6390 | 0.544 | +2.1 pts |
| retrospective | market | 476 | 0.6183 | 0.984 | +0.4 pts |
| validation | c6s2 | 258 | 0.6150 | 0.730 | +1.0 pts |
| validation | fallback | 258 | 0.6138 | 0.769 | +0.9 pts |
| validation | market | 258 | 0.5988 | 1.132 | -0.3 pts |

Blend matches only: c6s2 slope 0.736, log loss 0.6160; fallback slope 0.700, log loss 0.6182; market slope 1.065, log loss 0.6032 (1,715 matches).

**Price dependence.** The gate prices the quoted main line at the period bookmaker's real quote and every other line from M at an average margin, so which lines are events rests mostly on model-priced lines; probabilities and outcomes do not depend on a price.
