# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 193 | -2.1% | -2.7% to -1.5% | 28% | 521 | +0.6% | -5.3% to +6.5% |
| value shortlist | per fixture (a match's picks averaged) | 101 | -2.0% | -2.8% to -1.3% | 22% | 222 | +0.5% | -6.3% to +7.4% |
| cagey tier | per pick | 157 | -2.2% | -3.0% to -1.4% | 28% | 353 | -0.3% | -7.6% to +7.0% |
| cagey tier | per fixture (a match's picks averaged) | 89 | -2.3% | -3.1% to -1.5% | 27% | 174 | -0.3% | -7.8% to +7.1% |
| master (live) | per pick | 78 | -2.5% | -3.3% to -1.6% | 23% | 108 | -4.9% | -16.8% to +7.1% |
| master (live) | per fixture (a match's picks averaged) | 78 | -2.5% | -3.3% to -1.6% | 23% | 108 | -4.9% | -16.8% to +7.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 1969 captured recommendations; 1887 graded; 255 distinct fixtures.
cagey: 1373 captured recommendations; 1296 graded; 205 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 190 graded picks with mean CLV -2.20% (below zero). Review the policy before relying on further picks.

Reviewed 2026-11-29T14:34:46.949936+00:00. Frozen v27 picks: 573.

**Mean CLV vs Pinnacle close:** -2.20% ± 0.61% (n=190). **Flat-stake profit per bet:** +0.59% ± 6.07% (n=521).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.46% ± 0.62% (n=164) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.36% ± 1.93% (n=38) |
| 1.90-2.10 | -2.19% ± 1.69% (n=30) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -2.00% ± 0.59% (n=118) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.22% ± 0.76% (n=147) |
| b | -1.65% ± 0.93% (n=30) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.56% ± 0.80% (n=111) |
| underdog | -3.16% ± 1.13% (n=62) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.83% ± 0.68% (n=147) |
| yes | -3.45% ± 1.24% (n=43) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.16% ± 0.63% (n=183) |
| yes | -3.21% ± 1.70% (n=7) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.94% ± 0.67% (n=155) |
| yes | -3.31% ± 1.36% (n=35) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.11% ± 0.63% (n=177) |
| yes | -3.37% ± 2.21% (n=13) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.40% ± 1.07% (n=54) |
| no tag | -1.72% ± 0.72% (n=136) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.27% ± 1.39% (n=31) |
| Q2 | -2.28% ± 1.27% (n=23) |
| Q3 | -2.25% ± 1.12% (n=28) |
| Q4 | -1.05% ± 1.64% (n=29) |
| Q5 most open | -2.30% ± 2.36% (n=21) |
| n/a | -2.09% ± 1.20% (n=58) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.56% ± 0.89% (n=93) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.99% ± 1.06% (n=64) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 132; CLV -2.49% ± 0.86% (n=78); realised profit per bet -4.87% ± 11.94% (n=108). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.25% ± 1.04% (n=28) | +4.20% ± 22.56% (n=41) |
| safe | -3.19% ± 1.18% (n=50) | -10.42% ± 13.38% (n=67) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.81% ± 1.26% (n=22) | -23.77% ± 22.95% (n=29) |
| both agree | -0.86% ± 0.89% (n=3) | +17.15% ± 49.75% (n=6) |
| one view missing | -1.47% ± 1.36% (n=17) | +5.38% ± 24.92% (n=29) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.76% ± 1.39% (n=14) | -9.84% ± 37.24% (n=14) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 400; CLV -2.17% ± 0.68% (n=158); realised profit per bet -0.32% ± 6.40% (n=353). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -8.69% ± 12.69% (n=97) | +34.69% ± 4.34% (n=2) | -9.60% ± 12.90% (n=95) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.17% ± 0.68% (n=158) | -0.32% ± 6.40% (n=353) |
| value | -2.20% ± 0.61% (n=190) | +0.59% ± 6.07% (n=521) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.18% ± 0.45% (n=348) | +0.23% ± 4.44% (n=874) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.50% ± 0.48% (n=296) | -2.70% ± 5.29% (n=632) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.14% ± 0.54% (n=280) | +0.57% ± 5.56% (n=636) |
| b | -1.94% ± 0.96% (n=47) | -2.32% ± 11.09% (n=103) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.89% ± 0.96% (n=58) | +0.27% ± 11.74% (n=148) |
| Q2 | -2.30% ± 0.89% (n=51) | -4.75% ± 10.78% (n=146) |
| Q3 | -2.17% ± 0.69% (n=64) | +7.72% ± 10.44% (n=150) |
| Q4 | -0.96% ± 1.05% (n=64) | -1.63% ± 10.18% (n=154) |
| Q5 most open | -2.91% ± 1.69% (n=53) | -0.98% ± 9.38% (n=148) |
| n/a | -2.09% ± 1.20% (n=58) | +0.68% ± 13.02% (n=128) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.91% ± 0.53% (n=264) | -0.37% ± 5.24% (n=633) |
| yes | -3.03% ± 0.83% (n=84) | +1.78% ± 8.40% (n=241) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.12% ± 0.47% (n=334) | -0.18% ± 4.59% (n=823) |
| yes | -3.69% ± 1.06% (n=14) | +6.84% ± 17.96% (n=51) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.99% ± 0.52% (n=283) | -0.16% ± 4.86% (n=713) |
| yes | -3.02% ± 0.87% (n=65) | +1.93% ± 10.93% (n=161) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.15% ± 0.47% (n=325) | +0.25% ± 4.57% (n=808) |
| yes | -2.66% ± 1.46% (n=23) | -0.09% ± 18.27% (n=66) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.18% ± 0.45% (n=348) | +0.23% ± 4.44% (n=874) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.20% ± 0.61% (n=190) | +0.59% ± 6.07% (n=521) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.87% ± 1.05% (n=81) | -8.69% ± 12.69% (n=97) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.39% ± 0.69% (n=150) | -1.43% ± 6.58% (n=336) |
| n/a | -2.20% ± 0.61% (n=190) | +0.59% ± 6.07% (n=521) |
| value | +1.97% ± 2.79% (n=8) | +21.67% ± 25.55% (n=17) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 3925 (3925 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.48% ± 3.24% (n=2951); plus lines only: +1.00% ± 2.51% (n=1741).

- balanced: +1.92% ± 3.53% (n=2534)
- low_total: +2.10% ± 9.67% (n=359)
- high_draw: +1.84% ± 4.92% (n=1324)
- even_odds: +2.83% ± 8.42% (n=538)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 235, pending 33, graded 202, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 54 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 32 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 7 | 42.9% [25.0%, 100.0%] | 27.7% | 31.6% | 0.0% [0.0%, 0.0%] | 9.3% | 10.9% |
| Q2 | 27 | 22.2% [14.3%, 25.0%] | 31.4% | 34.0% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 43 | 25.6% [20.8%, 33.3%] | 34.9% | 36.8% | 9.3% [4.2%, 16.7%] | 13.7% | 14.5% |
| Q4 | 71 | 45.1% [42.9%, 50.0%] | 40.2% | 41.0% | 14.1% [7.1%, 26.1%] | 18.1% | 18.1% |
| Q5 most open | 54 | 40.7% [37.5%, 50.0%] | 54.5% | 55.5% | 25.9% [20.8%, 33.3%] | 31.7% | 32.3% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6569 | 0.6600 | +3.064 [-3.629, +4.233] (n=202) |
| 3+ margin | 0.3912 | 0.3959 | +4.735 [+1.029, +7.870] (n=202) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.645% [-0.062, +6.046] (n=2020)
- at the uncorrected fair price: +4.520% [+0.988, +6.909] (n=2020)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
