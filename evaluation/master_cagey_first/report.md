# Cagey-first master against today's master (offline replay)

master-cagey-first-report-v1; rule master-cagey-first-v1 (`master_cagey_first_config.json`). Offline only: the live master, both shortlists and every pick are unchanged. No holdout row was read (locked harness pass; dataset sha256 `c73eff8c149148ce4e6e2b10d551a40c85ad15a1c3f52736d20999a0849e48f4`, 9,616 matches).

- Cagey tier D_pow2 (D where its power fit failed, as live), research C6, Pinnacle reference M; one pick per match, 15 per gameweek, odds above 1.20 and up to 2.00, flat stakes, no cost.
- Today's master: the live rule (master-new-fill-rule-v4) as the master backtest replays it, on the real quoted offers (Home win, Away win, main AH line both sides).
- Cagey-first, real offers: the same offers. Cagey-first, all lines: plus every AH line -3.00..+3.00 (1X/X2 at +0.5) priced synthetically (M's fair price over Pinnacle's average AH margin), as live sees every alternate line. Synthetic-price returns are model returns, not market returns.
- The cagey correction (D and D_pow2) was fitted on matches to 30 Jun 2025, so on development it is in-sample and favours any rule that follows it more closely: validation (1 Jul 2025 - 15 Jan 2026) is the first clean period.
- Retrospective (from 16 Jan 2026) is priced Bet365-to-Pinnacle synthetically: diagnostic only.
- CLV: offered price x Pinnacle's margin-free closing probability (power) - 1; real Pinnacle-period prices only, AH only when the closing main line is the same line.
- Research fill: 0 replayed matches have no cagey view, so research fill cannot be measured here; live it applies only where the cagey fit fails.

## Development (6,875 matches, 106 weeks)

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| Today's master (v4) | 1533 | 1.44 | 68.5% | 71.2% | 69.9% | +0.0% (-3.0% to +3.0%) | -1.7% (-2.0% to -1.4%) (1472) |
| Cagey-first, real offers | 1533 | 1.50 | 65.2% | 74.3% | 71.0% | +3.4% (-0.0% to +6.7%) | -2.1% (-2.4% to -1.8%) (1349) |
| Cagey-first, all lines | 1533 | 1.22 | 65.2% | 87.0% | 84.5% | +2.0% (-0.1% to +4.0%) | – (0) |

| List | Picks per week | Weeks short of 15 | Candidate minus today: ROI (95%) | CLV (95%) |
|---|---|---|---|---|
| Today's master (v4) | 14.5 | 7 | – | – |
| Cagey-first, real offers | 14.5 | 7 | +3.3% (+0.3% to +6.7%) | -0.4% (-0.6% to -0.2%) |
| Cagey-first, all lines | 14.5 | 7 | +1.9% (-1.6% to +5.7%) | – |

### Today's master (v4): by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 1164 | 1.49 | 64.8% | 68.4% | 67.3% | -0.3% (-4.2% to +3.3%) | -2.0% (-2.3% to -1.6%) (1103) |
| tier: risky fill | 3 | 1.87 | 66.7% | 66.7% | 45.0% | +25.3% (-100.0% to +88.0%) | -3.8% (-3.8% to -3.8%) (3) |
| tier: safe | 366 | 1.26 | 80.3% | 80.3% | 78.3% | +1.0% (-3.8% to +5.6%) | -0.9% (-1.4% to -0.5%) (366) |
| real price | 1533 | 1.44 | 68.5% | 71.2% | 69.9% | +0.0% (-3.0% to +3.0%) | -1.7% (-2.0% to -1.4%) (1472) |

### Cagey-first, real offers: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 1167 | 1.58 | 60.4% | 72.4% | 68.7% | +4.1% (-0.0% to +8.0%) | -2.6% (-2.9% to -2.3%) (983) |
| tier: safe | 366 | 1.26 | 80.3% | 80.3% | 78.3% | +1.0% (-3.8% to +5.6%) | -0.9% (-1.4% to -0.5%) (366) |
| real price | 1533 | 1.50 | 65.2% | 74.3% | 71.0% | +3.4% (-0.0% to +6.7%) | -2.1% (-2.4% to -1.8%) (1349) |
| screen: balanced | 343 | 1.85 | 40.8% | 70.8% | 66.8% | +6.2% (-2.7% to +14.8%) | -5.6% (-6.3% to -4.9%) (213) |
| screen: home_strong_favourite | 527 | 1.38 | 75.0% | 75.0% | 71.1% | +3.4% (-2.4% to +8.7%) | -1.4% (-1.7% to -0.9%) (527) |
| no screen tag | 663 | 1.42 | 70.0% | 75.6% | 73.1% | +1.9% (-2.9% to +7.1%) | -1.6% (-2.1% to -1.2%) (609) |
| research agrees | 570 | 1.53 | 61.1% | 72.5% | 70.7% | +1.1% (-4.1% to +6.1%) | -2.1% (-2.6% to -1.7%) (482) |
| research disagrees | 963 | 1.48 | 67.6% | 75.4% | 71.2% | +4.7% (+0.6% to +8.8%) | -2.1% (-2.5% to -1.8%) (867) |
| research warning (8+ points below) | 462 | 1.41 | 71.4% | 77.9% | 72.4% | +3.9% (-1.5% to +9.3%) | -1.6% (-2.1% to -1.1%) (431) |

### Cagey-first, all lines: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 6 | 1.41 | 33.3% | 66.7% | 73.2% | -13.4% (-100.0% to +38.5%) | – (0) |
| tier: safe | 1527 | 1.22 | 65.3% | 87.1% | 84.5% | +2.0% (-0.0% to +4.1%) | – (0) |
| synthetic price | 1533 | 1.22 | 65.2% | 87.0% | 84.5% | +2.0% (-0.1% to +4.0%) | – (0) |
| screen: balanced | 725 | 1.22 | 65.5% | 87.0% | 84.6% | +1.9% (-1.2% to +5.1%) | – (0) |
| screen: home_mid_favourite | 56 | 1.21 | 66.1% | 89.3% | 84.1% | +3.1% (-6.4% to +11.5%) | – (0) |
| no screen tag | 808 | 1.22 | 64.9% | 87.0% | 84.4% | +2.1% (-0.5% to +4.6%) | – (0) |
| research agrees | 831 | 1.22 | 63.1% | 85.7% | 84.5% | +0.1% (-2.7% to +2.9%) | – (0) |
| research disagrees | 702 | 1.22 | 67.7% | 88.6% | 84.5% | +4.2% (+1.4% to +6.8%) | – (0) |
| research warning (8+ points below) | 178 | 1.22 | 65.7% | 89.3% | 84.4% | +4.6% (-1.1% to +9.6%) | – (0) |

## Validation (1,305 matches, 22 weeks)

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| Today's master (v4) | 315 | 1.47 | 68.6% | 72.1% | 68.8% | +2.7% (-4.8% to +10.1%) | -2.4% (-2.7% to -2.0%) (294) |
| Cagey-first, real offers | 315 | 1.55 | 61.3% | 73.7% | 70.2% | +2.4% (-6.6% to +11.5%) | -2.2% (-2.6% to -1.7%) (275) |
| Cagey-first, all lines | 315 | 1.22 | 65.1% | 84.1% | 84.4% | -0.5% (-6.0% to +4.2%) | – (0) |

| List | Picks per week | Weeks short of 15 | Candidate minus today: ROI (95%) | CLV (95%) |
|---|---|---|---|---|
| Today's master (v4) | 14.3 | 2 | – | – |
| Cagey-first, real offers | 14.3 | 2 | -0.3% (-5.1% to +4.9%) | +0.2% (-0.2% to +0.5%) |
| Cagey-first, all lines | 14.3 | 2 | -3.2% (-13.3% to +6.2%) | – |

### Today's master (v4): by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 254 | 1.52 | 65.4% | 69.7% | 66.6% | +2.5% (-6.7% to +11.6%) | -2.5% (-3.0% to -2.1%) (234) |
| tier: risky fill | 1 | 1.86 | 100.0% | 100.0% | 44.5% | +86.0% | – (0) |
| tier: safe | 60 | 1.25 | 81.7% | 81.7% | 78.4% | +2.1% (-10.8% to +14.2%) | -1.7% (-2.4% to -1.1%) (60) |
| real price | 315 | 1.47 | 68.6% | 72.1% | 68.8% | +2.7% (-4.8% to +10.1%) | -2.4% (-2.7% to -2.0%) (294) |

### Cagey-first, real offers: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 255 | 1.61 | 56.5% | 71.8% | 68.2% | +2.5% (-8.4% to +12.7%) | -2.3% (-2.8% to -1.7%) (215) |
| tier: safe | 60 | 1.25 | 81.7% | 81.7% | 78.4% | +2.1% (-10.8% to +14.2%) | -1.7% (-2.4% to -1.1%) (60) |
| real price | 315 | 1.55 | 61.3% | 73.7% | 70.2% | +2.4% (-6.6% to +11.5%) | -2.2% (-2.6% to -1.7%) (275) |
| screen: balanced | 81 | 1.84 | 35.8% | 69.1% | 66.9% | +0.2% (-11.2% to +11.6%) | -3.5% (-4.3% to -2.7%) (56) |
| screen: home_strong_favourite | 90 | 1.39 | 70.0% | 70.0% | 70.8% | -2.7% (-17.1% to +11.0%) | -1.4% (-2.0% to -0.7%) (90) |
| no screen tag | 144 | 1.48 | 70.1% | 78.5% | 71.7% | +6.8% (-5.0% to +17.9%) | -2.1% (-2.9% to -1.4%) (129) |
| research agrees | 129 | 1.58 | 57.4% | 74.4% | 70.4% | +2.7% (-8.8% to +14.4%) | -2.4% (-3.4% to -1.4%) (110) |
| research disagrees | 186 | 1.52 | 64.0% | 73.1% | 70.1% | +2.2% (-9.8% to +13.2%) | -2.0% (-2.7% to -1.3%) (165) |
| research warning (8+ points below) | 81 | 1.44 | 69.1% | 75.3% | 72.1% | +3.0% (-10.9% to +17.1%) | -2.1% (-3.2% to -1.0%) (77) |

### Cagey-first, all lines: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 2 | 1.55 | 50.0% | 50.0% | 69.0% | -27.7% (-100.0% to +44.7%) | – (0) |
| tier: safe | 313 | 1.22 | 65.2% | 84.3% | 84.5% | -0.3% (-6.0% to +4.5%) | – (0) |
| synthetic price | 315 | 1.22 | 65.1% | 84.1% | 84.4% | -0.5% (-6.0% to +4.2%) | – (0) |
| screen: balanced | 154 | 1.22 | 62.3% | 81.8% | 84.7% | -3.9% (-14.5% to +4.7%) | – (0) |
| screen: home_mid_favourite | 9 | 1.21 | 66.7% | 88.9% | 84.5% | +2.9% (-24.5% to +21.1%) | – (0) |
| no screen tag | 161 | 1.23 | 67.7% | 86.3% | 84.2% | +2.7% (-2.9% to +8.1%) | – (0) |
| research agrees | 183 | 1.22 | 71.0% | 88.5% | 84.7% | +4.7% (-0.6% to +9.4%) | – (0) |
| research disagrees | 132 | 1.23 | 56.8% | 78.0% | 84.1% | -7.7% (-16.7% to -0.5%) | – (0) |
| research warning (8+ points below) | 33 | 1.22 | 51.5% | 75.8% | 84.8% | -11.6% (-28.8% to +7.9%) | – (0) |

## Retrospective (1,436 matches, 29 weeks)

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| Today's master (v4) | 423 | 1.52 | 63.1% | 69.3% | 67.7% | +0.7% (-6.0% to +7.9%) | – (0) |
| Cagey-first, real offers | 423 | 1.59 | 58.4% | 72.3% | 69.6% | +2.1% (-3.7% to +7.8%) | – (0) |
| Cagey-first, all lines | 423 | 1.22 | 62.4% | 83.9% | 84.2% | -1.4% (-5.0% to +2.0%) | – (0) |

| List | Picks per week | Weeks short of 15 | Candidate minus today: ROI (95%) | CLV (95%) |
|---|---|---|---|---|
| Today's master (v4) | 14.6 | 1 | – | – |
| Cagey-first, real offers | 14.6 | 1 | +1.3% (-5.0% to +7.5%) | – |
| Cagey-first, all lines | 14.6 | 1 | -2.1% (-10.7% to +6.1%) | – |

### Today's master (v4): by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 334 | 1.58 | 58.7% | 66.5% | 65.0% | +0.2% (-6.9% to +7.6%) | – (0) |
| tier: risky fill | 1 | 1.76 | 100.0% | 100.0% | 47.7% | +76.1% | – (0) |
| tier: safe | 88 | 1.28 | 79.5% | 79.5% | 78.2% | +1.7% (-11.5% to +13.1%) | – (0) |
| synthetic price | 423 | 1.52 | 63.1% | 69.3% | 67.7% | +0.7% (-6.0% to +7.9%) | – (0) |

### Cagey-first, real offers: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: fill | 335 | 1.67 | 52.8% | 70.4% | 67.4% | +2.2% (-3.8% to +8.1%) | – (0) |
| tier: safe | 88 | 1.28 | 79.5% | 79.5% | 78.2% | +1.7% (-11.5% to +13.1%) | – (0) |
| synthetic price | 423 | 1.59 | 58.4% | 72.3% | 69.6% | +2.1% (-3.7% to +7.8%) | – (0) |
| screen: balanced | 133 | 1.85 | 31.6% | 67.7% | 66.1% | -3.9% (-18.4% to +10.4%) | – (0) |
| screen: home_strong_favourite | 129 | 1.42 | 71.3% | 71.3% | 70.0% | +1.4% (-10.8% to +12.4%) | – (0) |
| no screen tag | 161 | 1.50 | 70.2% | 77.0% | 72.3% | +7.5% (-3.6% to +17.4%) | – (0) |
| research agrees | 162 | 1.64 | 54.9% | 72.2% | 68.4% | +3.3% (-6.6% to +13.4%) | – (0) |
| research disagrees | 261 | 1.55 | 60.5% | 72.4% | 70.4% | +1.3% (-7.2% to +10.1%) | – (0) |
| research warning (8+ points below) | 119 | 1.43 | 67.2% | 72.3% | 72.2% | -0.6% (-10.2% to +9.6%) | – (0) |

### Cagey-first, all lines: by tier and price source

| List | Picks | Mean odds | Full win | No loss | Cagey no-loss (predicted) | Flat ROI per bet (95%) | CLV (95%) (picks with a close) |
|---|---|---|---|---|---|---|---|
| tier: safe | 423 | 1.22 | 62.4% | 83.9% | 84.2% | -1.4% (-5.0% to +2.0%) | – (0) |
| synthetic price | 423 | 1.22 | 62.4% | 83.9% | 84.2% | -1.4% (-5.0% to +2.0%) | – (0) |
| screen: balanced | 187 | 1.22 | 63.6% | 84.5% | 84.4% | -0.6% (-6.6% to +5.3%) | – (0) |
| screen: home_mid_favourite | 24 | 1.21 | 70.8% | 83.3% | 83.9% | -1.7% (-18.6% to +13.2%) | – (0) |
| no screen tag | 236 | 1.22 | 61.4% | 83.5% | 84.1% | -2.0% (-7.1% to +2.3%) | – (0) |
| research agrees | 228 | 1.22 | 61.4% | 84.2% | 84.2% | -1.5% (-5.8% to +3.1%) | – (0) |
| research disagrees | 195 | 1.22 | 63.6% | 83.6% | 84.3% | -1.3% (-6.7% to +4.2%) | – (0) |
| research warning (8+ points below) | 52 | 1.22 | 59.6% | 84.6% | 84.3% | -0.5% (-12.1% to +11.0%) | – (0) |

