# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 273 | -1.9% | -2.4% to -1.5% | 29% | 670 | +0.0% | -5.1% to +5.2% |
| value shortlist | per fixture (a match's picks averaged) | 153 | -1.9% | -2.5% to -1.3% | 21% | 315 | +0.4% | -5.3% to +6.1% |
| cagey tier | per pick | 234 | -2.1% | -2.7% to -1.5% | 29% | 495 | -0.3% | -6.6% to +6.0% |
| cagey tier | per fixture (a match's picks averaged) | 140 | -2.2% | -2.8% to -1.6% | 25% | 265 | +0.3% | -5.9% to +6.5% |
| master (live) | per pick | 119 | -2.4% | -3.0% to -1.7% | 24% | 179 | +1.8% | -6.5% to +10.0% |
| master (live) | per fixture (a match's picks averaged) | 119 | -2.4% | -3.0% to -1.7% | 24% | 179 | +1.8% | -6.5% to +10.0% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2242 captured recommendations; 2152 graded; 341 distinct fixtures.
cagey: 1646 captured recommendations; 1557 graded; 291 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 270 graded picks with mean CLV -2.02% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-06T16:31:48.997489+00:00. Frozen v27 picks: 713.

**Mean CLV vs Pinnacle close:** -2.02% ± 0.47% (n=270). **Flat-stake profit per bet:** +0.02% ± 5.31% (n=670).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.18% ± 0.47% (n=244) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.52% ± 1.56% (n=50) |
| 1.90-2.10 | -1.87% ± 1.65% (n=32) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.81% ± 0.45% (n=184) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.03% ± 0.56% (n=222) |
| b | -1.48% ± 0.84% (n=35) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.46% ± 0.63% (n=158) |
| underdog | -2.81% ± 0.80% (n=95) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.53% (n=212) |
| yes | -3.01% ± 1.00% (n=58) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.99% ± 0.48% (n=260) |
| yes | -2.85% ± 2.34% (n=10) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.86% ± 0.51% (n=224) |
| yes | -2.80% ± 1.17% (n=46) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.94% ± 0.48% (n=256) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.89% ± 0.88% (n=75) |
| no tag | -1.68% ± 0.55% (n=195) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.91% ± 1.21% (n=43) |
| Q2 | -2.02% ± 0.90% (n=30) |
| Q3 | -2.34% ± 1.02% (n=48) |
| Q4 | -1.10% ± 1.14% (n=43) |
| Q5 most open | -1.68% ± 1.27% (n=44) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.36% ± 0.64% (n=143) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.66% ± 0.84% (n=94) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 199; CLV -2.41% ± 0.65% (n=119); realised profit per bet +1.79% ± 8.26% (n=179). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.52% ± 0.98% (n=34) | +3.74% ± 19.59% (n=50) |
| safe | -2.76% ± 0.81% (n=85) | +1.03% ± 8.64% (n=129) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.50% ± 0.79% (n=47) | -1.96% ± 11.63% (n=78) |
| both agree | -2.44% ± 2.59% (n=10) | +26.00% ± 20.86% (n=14) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.44% ± 1.21% (n=21) | -0.52% ± 24.11% (n=26) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 45 (closes known for 21). Status: **collecting** (45 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 13 | 1 | 2.6 | -1.6 | -1.6 to -1.6 | -1.1 / -0.5 | collecting |
| GREEN | 6 | 1 | 1.3 | -0.3 | -0.3 to -0.3 | -0.6 / +0.4 | collecting |
| MIXED | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | -0.3 / +0.0 | collecting |
| No flags | 25 | 3 | 5.1 | -2.1 | -2.1 to -2.1 | -2.1 / -0.1 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 6 | 1 | 1.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 39 | 4 | 8.2 | -4.2 | -4.2 to -4.2 | -4.0 / -0.2 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | -0.5 / -0.2 | collecting |
| the rest | 42 | 5 | 8.7 | -3.7 | -3.7 to -3.7 | -3.7 / +0.0 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 2 | 0 | 0.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 43 | 5 | 8.9 | -3.9 | -3.9 to -3.9 | -4.1 / +0.2 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | -0.2 / -0.2 | collecting |
| the rest | 43 | 5 | 8.9 | -3.9 | -3.9 to -3.9 | -3.9 / +0.0 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 2 | 0 | 0.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 43 | 5 | 8.9 | -3.9 | -3.9 to -3.9 | -4.1 / +0.2 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | -0.5 / +0.8 | collecting |
| the rest | 42 | 4 | 8.7 | -4.7 | -4.7 to -4.7 | -3.7 / -1.0 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 45 | 5 | 9.3 | -4.3 | -4.3 to -4.3 | -4.1 / -0.2 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 45 | 5 | 9.3 | -4.3 | -4.3 to -4.3 | -4.1 / -0.2 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 7 | 0 | 1.6 | -1.6 | -1.6 to -1.6 | -1.2 / -0.3 | collecting |
| the rest | 38 | 5 | 7.8 | -2.8 | -2.8 to -2.8 | -2.9 / +0.1 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 44 | 5 | 9.1 | -4.1 | -4.1 to -4.1 | -4.1 / +0.1 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 45 | 5 | 9.3 | -4.3 | -4.3 to -4.3 | -4.1 / -0.2 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 45 | 5 | 9.3 | -4.3 | -4.3 to -4.3 | -4.1 / -0.2 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 13 | 1 | 2.6 | -1.6 | -1.6 to -1.6 | -1.1 / -0.5 | collecting |
| the rest | 32 | 4 | 6.7 | -2.7 | -2.7 to -2.7 | -3.0 / +0.3 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.1 / +0.0 | collecting |
| the rest (or no close) | 40 | 4 | 8.2 | -4.2 | -4.2 to -4.2 | -4.0 / -0.2 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 536; CLV -2.11% ± 0.52% (n=235); realised profit per bet -0.26% ± 5.47% (n=495). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.59% ± 8.12% (n=239) | +38.81% ± 3.76% (n=5) | -4.50% ± 8.25% (n=234) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.11% ± 0.52% (n=235) | -0.26% ± 5.47% (n=495) |
| value | -2.02% ± 0.47% (n=270) | +0.02% ± 5.31% (n=670) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.06% ± 0.35% (n=505) | -0.10% ± 3.84% (n=1165) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.25% ± 0.36% (n=453) | -2.18% ± 4.34% (n=923) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.04% ± 0.39% (n=429) | -0.16% ± 4.55% (n=915) |
| b | -1.75% ± 0.85% (n=55) | -0.36% ± 10.20% (n=115) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.98% ± 0.87% (n=77) | -0.85% ± 9.93% (n=201) |
| Q2 | -2.25% ± 0.64% (n=88) | +3.35% ± 8.74% (n=211) |
| Q3 | -2.13% ± 0.66% (n=76) | +7.42% ± 8.79% (n=209) |
| Q4 | -1.18% ± 0.73% (n=107) | -0.24% ± 8.82% (n=204) |
| Q5 most open | -2.10% ± 1.02% (n=95) | -9.44% ± 8.40% (n=208) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.87% ± 0.41% (n=390) | -1.59% ± 4.50% (n=874) |
| yes | -2.72% ± 0.66% (n=115) | +4.39% ± 7.29% (n=291) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.99% ± 0.36% (n=486) | -0.37% ± 3.95% (n=1103) |
| yes | -3.89% ± 1.57% (n=19) | +4.78% ± 16.03% (n=62) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.94% ± 0.39% (n=418) | -1.00% ± 4.20% (n=963) |
| yes | -2.66% ± 0.77% (n=87) | +4.21% ± 9.44% (n=202) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.04% ± 0.36% (n=479) | -0.04% ± 3.93% (n=1091) |
| yes | -2.47% ± 1.32% (n=26) | -1.00% ± 16.98% (n=74) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.06% ± 0.35% (n=505) | -0.10% ± 3.84% (n=1165) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.02% ± 0.47% (n=270) | +0.02% ± 5.31% (n=670) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.44% ± 0.65% (n=158) | -3.59% ± 8.12% (n=239) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.22% ± 0.52% (n=224) | -1.31% ± 5.61% (n=475) |
| n/a | -2.02% ± 0.47% (n=270) | +0.02% ± 5.31% (n=670) |
| value | +0.11% ± 3.18% (n=11) | +24.65% ± 21.86% (n=20) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (10 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 10 | 1 | 90.0% | 70.3% | +19.7 pts | +24.6% | +0.2% |
| pooled: rest | 533 | 4 | 73.7% | 73.0% | +0.8 pts (-3.6 to +5.2) | -0.7% (-5.2 to +4.1) | -2.2% (-2.6 to -1.1) |
| cagey tier: main line (fallback) | 9 | 1 | 88.9% | 70.3% | +18.5 pts | +22.7% | -0.5% |
| cagey tier: rest | 486 | 4 | 74.1% | 72.9% | +1.1 pts (-2.7 to +5.1) | -0.7% (-5.9 to +4.2) | -2.2% (-2.8 to -1.0) |
| master: main line (fallback) | 4 | 1 | 100.0% | 71.4% | +28.6 pts | +40.7% | +2.4% |
| master: rest | 175 | 3 | 77.7% | 78.1% | +1.1 pts (-13.6 to +8.5) | +0.9% (-3.4 to +11.1) | -2.5% (-2.8 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 4935 (4935 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.83% ± 2.73% (n=3958); plus lines only: +2.02% ± 2.12% (n=2370).

- balanced: +1.31% ± 3.01% (n=3284)
- low_total: -0.29% ± 7.55% (n=497)
- high_draw: +0.80% ± 4.03% (n=1851)
- even_odds: +3.06% ± 7.38% (n=652)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 334, pending 40, graded 294, excluded 83.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 34 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 10 | 30.0% [11.1%, 60.0%] | 27.7% | 31.5% | 0.0% [0.0%, 0.0%] | 9.3% | 10.8% |
| Q2 | 35 | 25.7% [22.2%, 28.6%] | 31.4% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.3% |
| Q3 | 66 | 24.2% [13.3%, 33.3%] | 35.0% | 36.9% | 9.1% [2.3%, 16.7%] | 13.8% | 14.6% |
| Q4 | 102 | 37.3% [27.6%, 43.8%] | 40.3% | 41.3% | 11.8% [7.6%, 18.4%] | 18.2% | 18.2% |
| Q5 most open | 81 | 44.4% [41.5%, 50.0%] | 54.2% | 55.2% | 27.2% [24.2%, 30.0%] | 31.5% | 32.0% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6423 | 0.6471 | +4.763 [-0.077, +11.296] (n=294) |
| 3+ margin | 0.3804 | 0.3839 | +3.560 [-0.722, +7.317] (n=294) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.842% [+2.357, +8.501] (n=2940)
- at the uncorrected fair price: +5.733% [+3.265, +9.477] (n=2940)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
