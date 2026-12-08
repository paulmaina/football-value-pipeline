# Phase 12 step A3: research shortlist v3 against the no-loss rule

Report only; nothing live changes. Written by `scripts/research_no_loss_compare.py`.

## Main evidence: every saved live run, rebuilt from its frozen inputs

Runs: 56. Rebuilt under both rules from the same predictions, clock, evidence and Pinnacle quotes (the full ladder each run saved), then frozen and graded as the weekly review grades the value list (pre-kickoff runs, the newest generation's pick per fixture and market group, verified results). Results verified up to the clock 2026-12-07T21:08:57.556361+00:00.

v3 rebuilt from the runs recorded under v3 against the stored list, 28 runs: byte-identical 17; same picks, every column agreeing with numbers to a relative 1e-6 or an absolute 1e-9 (cagey fair odds differ in about the tenth decimal: the stored files were written on another platform) 11; different 0.

| | v3 | no-loss rule |
| --- | --- | --- |
| Graded picks | 602 | 564 |
| Fixtures | 315 | 315 |
| Kickoff weeks | 4 | 4 |
| No-loss rate (pushes count) | 68.1% | 69.9% |
| Strict win rate | 67.8% | 62.9% |
| Loss rate | 31.9% | 30.1% |
| Return per bet (Pinnacle price) | -1.5% | 0.3% |
| Average odds | 1.507 | 1.518 |
| Maximum drawdown (units, flat stake) | 17.22 | 15.42 |
| Mean predicted no-loss (research) | 68.7% | 69.3% |
| Mean closing-line value | -2.06% | -1.88% |
| Also nominated by the cagey tier (same offer, same run) | 37.9% | 50.4% |

Week-resampled 95% intervals (points):

- No-loss rate: v3 68.1 (62.7 to 71.4); no-loss rule 69.9 (63.2 to 74.5); difference +1.8 (+0.6 to +3.1).
- Strict win rate difference: -4.8 (-8.0 to -1.9).
- Return per bet: v3 -1.5 (-4.8 to 0.8); no-loss rule 0.3 (-4.8 to 4.5); difference +1.8 (-0.0 to +4.1).
- Same pick under both rules (fixture, group and market): 35.7% of the picks either list made.

### No-loss calibration, v3

Forecast 68.7% against observed 68.1% over 602 picks; no-loss Brier 0.2117.

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.2-0.3 | 1 | 20.0% | 0.0% | under 30 |
| 0.3-0.4 | 8 | 36.4% | 62.5% | under 30 |
| 0.4-0.5 | 51 | 45.4% | 49.0% | no |
| 0.5-0.6 | 93 | 55.1% | 60.2% | no |
| 0.6-0.7 | 111 | 65.3% | 67.6% | no |
| 0.7-0.8 | 237 | 75.6% | 71.3% | no |
| 0.8-0.9 | 97 | 83.2% | 78.4% | no |
| 0.9-1.0 | 4 | 93.3% | 100.0% | under 30 |

### No-loss calibration, No-loss rule

Forecast 69.3% against observed 69.9% over 564 picks; no-loss Brier 0.2026.

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.2-0.3 | 1 | 20.0% | 0.0% | under 30 |
| 0.3-0.4 | 8 | 36.4% | 62.5% | under 30 |
| 0.4-0.5 | 51 | 45.4% | 49.0% | no |
| 0.5-0.6 | 91 | 55.0% | 59.3% | no |
| 0.6-0.7 | 99 | 65.0% | 69.7% | no |
| 0.7-0.8 | 170 | 75.6% | 73.5% | no |
| 0.8-0.9 | 133 | 83.9% | 79.7% | no |
| 0.9-1.0 | 11 | 92.3% | 90.9% | under 30 |

### By market group

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| asian_handicap | 315 | 71.4% | 2.0% | 315 | 74.9% | 3.6% |
| double_chance | 70 | 74.3% | -3.1% | 65 | 75.4% | 1.6% |
| match_winner | 184 | 59.2% | -6.0% | 184 | 59.2% | -6.0% |
| over_1_5 | 33 | 72.7% | -6.7% | 0 | n/a | n/a |

### By odds band

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| 1.20-1.40 | 291 | 77.7% | -0.5% | 241 | 82.2% | 3.4% |
| 1.40-1.60 | 108 | 62.0% | -9.7% | 140 | 64.3% | -8.0% |
| 1.60-1.80 | 84 | 59.5% | -3.7% | 65 | 66.2% | 6.5% |
| 1.80-2.00 | 119 | 56.3% | 5.0% | 118 | 53.4% | 0.2% |

### By league

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| Bundesliga | 65 | 66.2% | -4.3% | 63 | 68.3% | -3.9% |
| Eredivisie | 63 | 65.1% | -4.5% | 61 | 67.2% | -1.5% |
| La Liga | 81 | 65.4% | -3.8% | 75 | 73.3% | 5.4% |
| Ligue 1 | 65 | 72.3% | 4.0% | 61 | 72.1% | 4.5% |
| Premier League | 98 | 66.3% | -2.3% | 92 | 68.5% | 1.5% |
| Primeira Liga | 38 | 68.4% | -2.5% | 33 | 69.7% | -7.9% |
| Serie A | 79 | 68.4% | -3.2% | 75 | 65.3% | -6.6% |
| Super Lig | 56 | 76.8% | 14.8% | 49 | 77.6% | 17.2% |
| UEFA Champions League | 30 | 73.3% | 0.4% | 30 | 76.7% | 2.4% |
| UEFA Europa League | 27 | 59.3% | -20.2% | 25 | 60.0% | -20.0% |

### Master sources (today's master rule on each run's rebuilt decisions)

| | research only | cagey only | both | master picks | runs |
| --- | --- | --- | --- | --- | --- |
| v3 | 157 | 368 | 43 | 568 | 56 |
| No-loss rule | 146 | 205 | 217 | 568 | 56 |

Runs by recorded rule: not rebuilt: 48h-ah-price-edge-cagey-v28 / None: 4; not rebuilt: 48h-ah-price-edge-cagey-v28 / per-market-v2: 1; not rebuilt: 48h-ah-price-edge-cagey-v28 / team-research-profit-v1: 2; not rebuilt: 48h-risk-band-ev1-asian-handicap-1x2-over15-v20 / None: 1; not rebuilt: 48h-top-ten-probability-ev-no-under35-v14 / None: 3; not rebuilt: 48h-top-twelve-1x2-double-chance-over15-v16 / None: 1; not rebuilt: 48h-top-twelve-probability-ev-no-under35-v15 / None: 3; not rebuilt: 48h-top-twelve-profitable-win-probability-v23 / None: 1; not rebuilt: 48h-two-per-market-group-probability-ev-corners-cards-v25 / None: 1; not rebuilt: 48h-two-per-market-group-probability-ev-v24 / None: 3; not rebuilt: 48h-zero-tolerance-ev05-no-loss75-corners-v26 / None: 13; not rebuilt: 48h-zero-tolerance-ev1-common-no-loss75-v22 / None: 3; not rebuilt: 72h-all-markets-ev15-one-book-v6 / None: 4; not rebuilt: 72h-all-markets-net-ev15-execution-v7 / None: 10; not rebuilt: 72h-double-chance-v4 / None: 1; not rebuilt: 72h-double-chance-v5 / None: 1; not rebuilt: 72h-seven-markets-dc12-btts-probability-odds-net-ev15-v10 / None: 1; not rebuilt: 72h-seven-markets-fresh-references-net-ev15-v11 / None: 7; not rebuilt: 72h-six-markets-dc12-probability-odds-net-ev15-v9 / None: 2; not rebuilt: 72h-ucl-v2 / None: 2; not rebuilt: 72h-ucl-v3 / None: 4; not rebuilt: None / None: 3; rebuilt: recorded local-research-profit-115-200-dc12-v2: 28; rebuilt: recorded local-research-profit-120-200-dc12-v3: 28.
