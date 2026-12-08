# Phase 12 step A3, support: historical periods on Phase 11 step 2b's ladder

**Support only, not the main evidence.** Prices are real quotes for home win, away win and the main AH line and **priced from M (not quoted)** for every other line and 1X/X2 (main line +/-1 goal, live Pinnacle margins by distance; Bet365 without its margin where Pinnacle is missing after 15 Jan 2026). Research C6 probabilities; odds (1.20, 2.00]; one pick per match and market group; Over 1.5 and Double Chance 12 not offered. Whole kickoff weeks resampled (2,000 samples), 95%. Written by `scripts/research_no_loss_support.py` at a084a8e4316c.

## 15 picks per kickoff day (step 2b's setup)

### All

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 8790 | 156 | 74.7 (73.7 to 75.7) | 74.7% | 25.3% | -0.9 (-2.1 to 0.3) | 1.379 | 82.5 | 88% | 19% | 0.1891 | 77.0% / 74.7% |
| No-loss rule | 8790 | 156 | 77.0 (76.1 to 78.0) | 62.2% | 23.0% | -1.0 (-2.2 to 0.3) | 1.372 | 107.6 | 88% | 62% | 0.1765 | 79.1% / 77.0% |

No-loss minus v3: no-loss rate +2.3 (+1.6 to +2.9) points; strict win -12.5 (-13.4 to -11.6); return per bet -0.1 (-0.9 to +0.7).

By market group:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| asian_handicap | 5459 | 76.2% | -1.6% | 5911 | 79.5% | -1.8% |
| double_chance | 2295 | 75.9% | 0.6% | 1884 | 76.1% | 1.4% |
| match_winner | 1036 | 64.5% | -0.4% | 995 | 63.9% | -0.4% |

By odds band:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| 1.20-1.40 | 6099 | 78.9% | -0.9% | 6180 | 80.9% | -0.8% |
| 1.40-1.60 | 1589 | 69.5% | -0.1% | 1677 | 72.3% | -0.5% |
| 1.60-1.80 | 802 | 61.8% | -1.5% | 633 | 62.9% | -2.8% |
| 1.80-2.00 | 300 | 51.7% | -3.5% | 300 | 53.3% | -3.5% |

By price kind:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| priced from M | 7714 | 76.2% | -1.0% | 7744 | 78.7% | -1.1% |
| real quote | 1076 | 64.4% | -0.1% | 1046 | 64.3% | -0.1% |

By league:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| Bundesliga | 776 | 74.5% | -2.1% | 761 | 77.7% | -1.0% |
| EPL | 1346 | 72.4% | -2.9% | 1347 | 75.8% | -2.3% |
| Eredivisie | 549 | 76.9% | 1.4% | 610 | 79.5% | 1.1% |
| LaLiga | 1557 | 75.7% | -0.0% | 1563 | 77.5% | -0.7% |
| Ligue1 | 1061 | 72.1% | -5.0% | 1047 | 73.9% | -5.5% |
| PrimeiraLiga | 806 | 77.4% | 2.3% | 811 | 78.8% | 1.4% |
| SerieA | 1484 | 75.3% | -0.6% | 1488 | 78.4% | 0.5% |
| SuperLig | 1211 | 75.2% | 1.1% | 1163 | 75.9% | -0.4% |

No-loss calibration, v3:

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.2-0.3 | 2 | 28.9% | 100.0% | under 30 |
| 0.3-0.4 | 21 | 37.1% | 47.6% | under 30 |
| 0.4-0.5 | 179 | 46.1% | 57.5% | yes |
| 0.5-0.6 | 322 | 55.2% | 59.3% | no |
| 0.6-0.7 | 1117 | 66.2% | 69.2% | no |
| 0.7-0.8 | 3176 | 76.4% | 75.6% | no |
| 0.8-0.9 | 3762 | 83.4% | 77.8% | yes |
| 0.9-1.0 | 211 | 92.9% | 76.8% | yes |

No-loss calibration, No-loss rule:

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.2-0.3 | 2 | 28.9% | 100.0% | under 30 |
| 0.3-0.4 | 21 | 37.1% | 47.6% | under 30 |
| 0.4-0.5 | 179 | 46.1% | 57.5% | yes |
| 0.5-0.6 | 322 | 55.2% | 59.3% | no |
| 0.6-0.7 | 787 | 66.1% | 70.5% | no |
| 0.7-0.8 | 2196 | 76.2% | 77.0% | no |
| 0.8-0.9 | 4848 | 84.3% | 79.9% | no |
| 0.9-1.0 | 435 | 92.4% | 79.3% | yes |

### Development

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 6160 | 106 | 74.9 (73.7 to 76.1) | 74.8% | 25.1% | -0.8 (-2.2 to 0.8) | 1.379 | 69.8 | 88% | 20% | 0.1881 | 77.0% / 74.9% |
| No-loss rule | 6160 | 106 | 76.9 (75.9 to 78.0) | 62.1% | 23.1% | -1.2 (-2.5 to 0.3) | 1.371 | 100.5 | 88% | 63% | 0.1777 | 79.1% / 76.9% |

No-loss minus v3: no-loss rate +2.0 (+1.2 to +2.8) points; strict win -12.6 (-13.7 to -11.6); return per bet -0.4 (-1.5 to +0.6).

### Validation

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 1134 | 22 | 75.7 (73.1 to 78.2) | 75.6% | 24.3% | -0.1 (-3.6 to 3.4) | 1.370 | 24.5 | 88% | 17% | 0.1851 | 77.3% / 75.7% |
| No-loss rule | 1134 | 22 | 78.7 (76.2 to 81.0) | 62.1% | 21.3% | 0.0 (-3.3 to 3.3) | 1.362 | 27.7 | 89% | 61% | 0.1674 | 79.4% / 78.7% |

No-loss minus v3: no-loss rate +3.0 (+1.5 to +4.6) points; strict win -13.5 (-15.9 to -10.7); return per bet +0.2 (-1.6 to +2.1).

### Retrospective

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 1496 | 29 | 73.5 (70.5 to 76.5) | 73.5% | 26.5% | -2.0 (-6.1 to 1.8) | 1.385 | 32.9 | 88% | 16% | 0.1961 | 76.7% / 73.5% |
| No-loss rule | 1496 | 29 | 76.5 (73.6 to 79.3) | 62.5% | 23.5% | -0.9 (-4.7 to 2.5) | 1.380 | 31.2 | 88% | 58% | 0.1788 | 78.8% / 76.5% |

No-loss minus v3: no-loss rate +2.9 (+1.7 to +4.2) points; strict win -11.0 (-13.4 to -8.9); return per bet +1.0 (-0.8 to +2.7).

## Every match's group picks (no daily cap; context)

### All

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 20789 | 156 | 70.6 (69.8 to 71.3) | 70.4% | 29.4% | -1.5 (-2.5 to -0.5) | 1.453 | 340.1 | 75% | 24% | 0.2052 | 71.1% / 70.6% |
| No-loss rule | 20789 | 156 | 72.7 (72.0 to 73.4) | 63.1% | 27.3% | -1.3 (-2.3 to -0.4) | 1.437 | 310.8 | 75% | 51% | 0.1949 | 72.9% / 72.7% |

No-loss minus v3: no-loss rate +2.1 (+1.9 to +2.4) points; strict win -7.4 (-7.8 to -7.0); return per bet +0.2 (-0.2 to +0.5).

By market group:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| asian_handicap | 9616 | 73.7% | -1.9% | 9616 | 78.3% | -1.5% |
| double_chance | 6120 | 72.5% | -1.2% | 6120 | 72.5% | -1.2% |
| match_winner | 5053 | 62.2% | -1.1% | 5053 | 62.2% | -1.1% |

By odds band:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| 1.20-1.40 | 10843 | 78.3% | -0.5% | 11549 | 79.8% | -0.4% |
| 1.40-1.60 | 4868 | 67.1% | -2.3% | 5043 | 69.1% | -2.3% |
| 1.60-1.80 | 3491 | 59.6% | -3.5% | 2595 | 60.5% | -2.4% |
| 1.80-2.00 | 1587 | 52.3% | -1.8% | 1602 | 52.4% | -3.6% |

By price kind:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| priced from M | 15605 | 73.4% | -1.7% | 15571 | 76.2% | -1.3% |
| real quote | 5184 | 62.2% | -1.0% | 5218 | 62.1% | -1.5% |

By league:

| | v3 picks | v3 no-loss | v3 return | no-loss picks | no-loss no-loss | no-loss return |
| --- | --- | --- | --- | --- | --- | --- |
| Bundesliga | 2335 | 69.0% | -3.3% | 2335 | 71.0% | -3.1% |
| EPL | 3224 | 69.1% | -2.6% | 3224 | 71.1% | -2.6% |
| Eredivisie | 1885 | 68.9% | -3.4% | 1885 | 71.8% | -2.4% |
| LaLiga | 3194 | 72.4% | 0.3% | 3194 | 74.2% | -0.1% |
| Ligue1 | 2781 | 68.5% | -3.7% | 2781 | 70.5% | -3.5% |
| PrimeiraLiga | 1825 | 72.6% | 0.1% | 1825 | 75.0% | 0.3% |
| SerieA | 3195 | 72.1% | 0.2% | 3195 | 74.2% | 0.3% |
| SuperLig | 2350 | 71.7% | -0.2% | 2350 | 73.9% | 0.4% |

No-loss calibration, v3:

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.0-0.1 | 3 | 4.1% | 0.0% | under 30 |
| 0.1-0.2 | 3 | 15.3% | 66.7% | under 30 |
| 0.2-0.3 | 27 | 26.5% | 59.3% | under 30 |
| 0.3-0.4 | 172 | 36.8% | 57.6% | yes |
| 0.4-0.5 | 1011 | 46.1% | 54.9% | yes |
| 0.5-0.6 | 1851 | 55.1% | 59.2% | no |
| 0.6-0.7 | 5194 | 66.1% | 67.1% | no |
| 0.7-0.8 | 8302 | 75.4% | 73.9% | no |
| 0.8-0.9 | 4015 | 83.3% | 77.7% | yes |
| 0.9-1.0 | 211 | 92.9% | 76.8% | yes |

No-loss calibration, No-loss rule:

| Band | Picks | Forecast | Observed | Fails |
| --- | --- | --- | --- | --- |
| 0.0-0.1 | 3 | 4.1% | 0.0% | under 30 |
| 0.1-0.2 | 3 | 15.3% | 66.7% | under 30 |
| 0.2-0.3 | 27 | 26.5% | 59.3% | under 30 |
| 0.3-0.4 | 172 | 36.8% | 57.6% | yes |
| 0.4-0.5 | 1011 | 46.1% | 54.9% | yes |
| 0.5-0.6 | 1849 | 55.1% | 59.2% | no |
| 0.6-0.7 | 3746 | 65.9% | 68.2% | no |
| 0.7-0.8 | 7747 | 75.7% | 75.1% | no |
| 0.8-0.9 | 5796 | 83.8% | 79.8% | no |
| 0.9-1.0 | 435 | 92.4% | 79.3% | yes |

### Development

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 14778 | 106 | 70.7 (69.9 to 71.6) | 70.6% | 29.3% | -1.3 (-2.4 to -0.1) | 1.453 | 205.5 | 75% | 26% | 0.2050 | 71.2% / 70.7% |
| No-loss rule | 14778 | 106 | 72.8 (72.1 to 73.6) | 63.2% | 27.2% | -1.1 (-2.2 to -0.0) | 1.437 | 184.2 | 75% | 53% | 0.1948 | 73.0% / 72.8% |

No-loss minus v3: no-loss rate +2.1 (+1.8 to +2.4) points; strict win -7.4 (-7.9 to -7.0); return per bet +0.2 (-0.2 to +0.6).

### Validation

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 2837 | 22 | 70.5 (69.1 to 72.0) | 70.4% | 29.5% | -2.1 (-4.2 to 0.3) | 1.450 | 84.4 | 76% | 20% | 0.2026 | 71.2% / 70.5% |
| No-loss rule | 2837 | 22 | 73.1 (71.7 to 74.6) | 63.2% | 26.9% | -1.4 (-3.3 to 0.7) | 1.432 | 66.7 | 75% | 47% | 0.1898 | 73.0% / 73.1% |

No-loss minus v3: no-loss rate +2.5 (+1.9 to +3.2) points; strict win -7.1 (-8.3 to -5.8); return per bet +0.7 (-0.2 to +1.6).

### Retrospective

| | Picks | Weeks | No-loss rate (95%) | Strict win | Loss | Return per bet (95%) | Average odds | Max drawdown | Priced from M | Also cagey | Brier (no loss) | Forecast / observed no loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v3 | 3174 | 29 | 69.8 (67.2 to 72.4) | 69.7% | 30.2% | -2.1 (-5.8 to 1.4) | 1.459 | 89.2 | 74% | 18% | 0.2087 | 70.6% / 69.8% |
| No-loss rule | 3174 | 29 | 71.6 (69.0 to 74.0) | 62.4% | 28.4% | -2.3 (-5.8 to 0.8) | 1.443 | 99.7 | 74% | 44% | 0.1994 | 72.3% / 71.6% |

No-loss minus v3: no-loss rate +1.8 (+1.3 to +2.3) points; strict win -7.3 (-8.5 to -6.1); return per bet -0.2 (-1.0 to +0.7).

