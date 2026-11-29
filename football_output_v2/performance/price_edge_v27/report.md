# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 202 | -2.1% | -2.7% to -1.5% | 27% | 537 | +0.3% | -5.5% to +6.2% |
| value shortlist | per fixture (a match's picks averaged) | 107 | -2.1% | -2.8% to -1.3% | 21% | 232 | +0.6% | -6.1% to +7.2% |
| cagey tier | per pick | 163 | -2.2% | -3.0% to -1.4% | 28% | 369 | -0.8% | -8.1% to +6.5% |
| cagey tier | per fixture (a match's picks averaged) | 93 | -2.3% | -3.1% to -1.5% | 26% | 184 | -0.4% | -7.8% to +7.0% |
| master (live) | per pick | 84 | -2.4% | -3.2% to -1.6% | 23% | 113 | -5.1% | -16.6% to +6.5% |
| master (live) | per fixture (a match's picks averaged) | 84 | -2.4% | -3.2% to -1.6% | 23% | 113 | -5.1% | -16.6% to +6.5% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 1969 captured recommendations; 1903 graded; 255 distinct fixtures.
cagey: 1373 captured recommendations; 1312 graded; 205 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 199 graded picks with mean CLV -2.19% (below zero). Review the policy before relying on further picks.

Reviewed 2026-11-29T16:27:28.464271+00:00. Frozen v27 picks: 573.

**Mean CLV vs Pinnacle close:** -2.19% ± 0.58% (n=199). **Flat-stake profit per bet:** +0.34% ± 5.99% (n=537).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.45% ± 0.59% (n=173) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.32% ± 1.88% (n=39) |
| 1.90-2.10 | -2.19% ± 1.69% (n=30) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -2.02% ± 0.56% (n=126) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.23% ± 0.72% (n=154) |
| b | -1.62% ± 0.87% (n=32) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.60% ± 0.76% (n=118) |
| underdog | -3.12% ± 1.10% (n=64) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.85% ± 0.65% (n=155) |
| yes | -3.39% ± 1.22% (n=44) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.16% ± 0.60% (n=192) |
| yes | -3.21% ± 1.70% (n=7) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.95% ± 0.64% (n=164) |
| yes | -3.31% ± 1.36% (n=35) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.11% ± 0.60% (n=186) |
| yes | -3.37% ± 2.21% (n=13) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.36% ± 1.05% (n=55) |
| no tag | -1.75% ± 0.68% (n=144) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.27% ± 1.39% (n=31) |
| Q2 | -2.28% ± 1.27% (n=23) |
| Q3 | -2.33% ± 1.07% (n=30) |
| Q4 | -1.05% ± 1.64% (n=29) |
| Q5 most open | -2.35% ± 2.08% (n=24) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.54% ± 0.85% (n=98) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -2.00% ± 1.01% (n=68) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 132; CLV -2.43% ± 0.81% (n=84); realised profit per bet -5.05% ± 11.56% (n=113). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.38% ± 1.01% (n=30) | +4.20% ± 22.56% (n=41) |
| safe | -3.02% ± 1.10% (n=54) | -10.32% ± 12.78% (n=72) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.80% ± 1.14% (n=25) | -22.87% ± 21.04% (n=33) |
| both agree | -0.86% ± 0.89% (n=3) | +17.64% ± 42.05% (n=7) |
| one view missing | -1.43% ± 1.21% (n=19) | +5.38% ± 24.92% (n=29) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.55% ± 1.36% (n=15) | -9.84% ± 37.24% (n=14) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 400; CLV -2.18% ± 0.66% (n=164); realised profit per bet -0.78% ± 6.32% (n=369). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -9.01% ± 12.03% (n=113) | +34.69% ± 4.34% (n=2) | -9.80% ± 12.20% (n=111) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.18% ± 0.66% (n=164) | -0.78% ± 6.32% (n=369) |
| value | -2.19% ± 0.58% (n=199) | +0.34% ± 5.99% (n=537) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.19% ± 0.44% (n=363) | -0.12% ± 4.38% (n=906) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.49% ± 0.46% (n=311) | -3.02% ± 5.18% (n=664) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.16% ± 0.52% (n=292) | +0.09% ± 5.44% (n=668) |
| b | -1.89% ± 0.90% (n=50) | -2.32% ± 11.09% (n=103) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.89% ± 0.96% (n=58) | +2.07% ± 11.39% (n=156) |
| Q2 | -2.30% ± 0.89% (n=51) | -6.37% ± 10.72% (n=150) |
| Q3 | -2.25% ± 0.67% (n=68) | +8.47% ± 10.12% (n=160) |
| Q4 | -0.96% ± 1.05% (n=64) | -4.69% ± 9.99% (n=164) |
| Q5 most open | -2.83% ± 1.50% (n=60) | -0.98% ± 9.38% (n=148) |
| n/a | -2.03% ± 1.13% (n=62) | +0.68% ± 13.02% (n=128) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.94% ± 0.51% (n=277) | -1.03% ± 5.16% (n=661) |
| yes | -2.99% ± 0.82% (n=86) | +2.36% ± 8.28% (n=245) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.13% ± 0.45% (n=349) | -0.60% ± 4.53% (n=853) |
| yes | -3.69% ± 1.06% (n=14) | +7.77% ± 17.32% (n=53) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.01% ± 0.49% (n=298) | -0.95% ± 4.80% (n=737) |
| yes | -3.02% ± 0.87% (n=65) | +3.51% ± 10.64% (n=169) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.16% ± 0.46% (n=340) | -0.21% ± 4.51% (n=838) |
| yes | -2.66% ± 1.46% (n=23) | +1.11% ± 17.82% (n=68) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.19% ± 0.44% (n=363) | -0.12% ± 4.38% (n=906) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.19% ± 0.58% (n=199) | +0.34% ± 5.99% (n=537) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.85% ± 0.98% (n=87) | -9.01% ± 12.03% (n=113) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.40% ± 0.66% (n=156) | -1.86% ± 6.49% (n=352) |
| n/a | -2.19% ± 0.58% (n=199) | +0.34% ± 5.99% (n=537) |
| value | +1.97% ± 2.79% (n=8) | +21.67% ± 25.55% (n=17) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 3925 (3925 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.34% ± 3.17% (n=3064); plus lines only: +1.11% ± 2.45% (n=1811).

- balanced: +1.83% ± 3.47% (n=2590)
- low_total: +1.39% ± 9.10% (n=387)
- high_draw: +1.65% ± 4.74% (n=1409)
- even_odds: +2.74% ± 8.11% (n=566)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 235, pending 23, graded 212, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 54 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 32 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 8 | 37.5% [25.0%, 100.0%] | 27.7% | 31.6% | 0.0% [0.0%, 0.0%] | 9.3% | 10.9% |
| Q2 | 28 | 25.0% [25.0%, 25.0%] | 31.4% | 34.0% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 45 | 24.4% [20.8%, 28.6%] | 34.9% | 36.7% | 8.9% [4.2%, 14.3%] | 13.7% | 14.5% |
| Q4 | 77 | 42.9% [41.4%, 50.0%] | 40.2% | 41.1% | 13.0% [7.1%, 20.7%] | 18.1% | 18.1% |
| Q5 most open | 54 | 40.7% [37.5%, 50.0%] | 54.5% | 55.5% | 25.9% [20.8%, 33.3%] | 31.7% | 32.3% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6541 | 0.6574 | +3.269 [-3.629, +4.433] (n=212) |
| 3+ margin | 0.3810 | 0.3857 | +4.670 [+1.029, +7.870] (n=212) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.035% [-0.062, +6.796] (n=2120)
- at the uncorrected fair price: +4.907% [+0.988, +7.654] (n=2120)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
