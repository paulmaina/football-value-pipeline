# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 270 | -1.9% | -2.4% to -1.5% | 29% | 657 | +0.0% | -5.2% to +5.2% |
| value shortlist | per fixture (a match's picks averaged) | 151 | -1.9% | -2.5% to -1.3% | 21% | 308 | +0.4% | -5.4% to +6.1% |
| cagey tier | per pick | 230 | -2.2% | -2.8% to -1.6% | 27% | 483 | -0.0% | -6.4% to +6.3% |
| cagey tier | per fixture (a match's picks averaged) | 137 | -2.3% | -2.9% to -1.7% | 23% | 258 | +0.5% | -5.8% to +6.7% |
| master (live) | per pick | 116 | -2.5% | -3.1% to -1.8% | 22% | 174 | +2.5% | -5.8% to +10.8% |
| master (live) | per fixture (a match's picks averaged) | 116 | -2.5% | -3.1% to -1.8% | 22% | 174 | +2.5% | -5.8% to +10.8% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2242 captured recommendations; 2127 graded; 341 distinct fixtures.
cagey: 1646 captured recommendations; 1532 graded; 291 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 267 graded picks with mean CLV -2.03% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-06T14:43:17.367853+00:00. Frozen v27 picks: 713.

**Mean CLV vs Pinnacle close:** -2.03% ± 0.48% (n=267). **Flat-stake profit per bet:** +0.01% ± 5.37% (n=657).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.19% ± 0.48% (n=241) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.52% ± 1.56% (n=50) |
| 1.90-2.10 | -1.87% ± 1.65% (n=32) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.82% ± 0.45% (n=181) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.05% ± 0.56% (n=219) |
| b | -1.48% ± 0.84% (n=35) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.48% ± 0.63% (n=157) |
| underdog | -2.81% ± 0.81% (n=93) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.74% ± 0.53% (n=210) |
| yes | -3.07% ± 1.01% (n=57) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.00% ± 0.49% (n=257) |
| yes | -2.85% ± 2.34% (n=10) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.86% ± 0.52% (n=222) |
| yes | -2.87% ± 1.19% (n=45) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.95% ± 0.49% (n=253) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.94% ± 0.88% (n=74) |
| no tag | -1.68% ± 0.56% (n=193) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.99% ± 1.23% (n=42) |
| Q2 | -2.02% ± 0.90% (n=30) |
| Q3 | -2.34% ± 1.02% (n=48) |
| Q4 | -1.06% ± 1.16% (n=41) |
| Q5 most open | -1.68% ± 1.27% (n=44) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.35% ± 0.64% (n=141) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.70% ± 0.84% (n=93) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 199; CLV -2.48% ± 0.66% (n=116); realised profit per bet +2.49% ± 8.32% (n=174). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.52% ± 0.98% (n=34) | +3.74% ± 19.59% (n=50) |
| safe | -2.88% ± 0.83% (n=82) | +1.98% ± 8.66% (n=124) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.63% ± 0.81% (n=45) | -0.16% ± 11.62% (n=74) |
| both agree | -2.77% ± 2.81% (n=9) | +26.00% ± 20.86% (n=14) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.44% ± 1.21% (n=21) | -1.68% ± 24.98% (n=25) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 40 (closes known for 21). Status: **collecting** (40 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 11 | 1 | 2.2 | -1.2 | -1.2 to -1.2 | -1.1 / -0.1 | collecting |
| GREEN | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.4 / -0.7 | collecting |
| MIXED | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | -0.3 / +0.0 | collecting |
| No flags | 23 | 2 | 4.8 | -2.8 | -2.8 to -2.8 | -1.7 / -1.1 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 4 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | -0.2 / +0.4 | collecting |
| the rest | 36 | 2 | 7.6 | -5.6 | -5.6 to -5.6 | -3.3 / -2.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | -0.2 / -0.5 | collecting |
| the rest | 37 | 3 | 7.7 | -4.7 | -4.7 to -4.7 | -3.3 / -1.5 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 39 | 3 | 8.2 | -5.2 | -5.2 to -5.2 | -3.5 / -1.7 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 38 | 3 | 8.0 | -5.0 | -5.0 to -5.0 | -3.5 / -1.5 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 39 | 3 | 8.2 | -5.2 | -5.2 to -5.2 | -3.5 / -1.7 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | -0.5 / +0.0 | collecting |
| the rest | 38 | 3 | 7.9 | -4.9 | -4.9 to -4.9 | -3.0 / -1.9 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 40 | 3 | 8.4 | -5.4 | -5.4 to -5.4 | -3.5 / -1.9 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 40 | 3 | 8.4 | -5.4 | -5.4 to -5.4 | -3.5 / -1.9 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 7 | 0 | 1.6 | -1.6 | -1.6 to -1.6 | -1.2 / -0.3 | collecting |
| the rest | 33 | 3 | 6.9 | -3.9 | -3.9 to -3.9 | -2.3 / -1.6 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 39 | 3 | 8.2 | -5.2 | -5.2 to -5.2 | -3.5 / -1.7 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 40 | 3 | 8.4 | -5.4 | -5.4 to -5.4 | -3.5 / -1.9 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 40 | 3 | 8.4 | -5.4 | -5.4 to -5.4 | -3.5 / -1.9 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 11 | 1 | 2.2 | -1.2 | -1.2 to -1.2 | -1.1 / -0.1 | collecting |
| the rest | 29 | 2 | 6.2 | -4.2 | -4.2 to -4.2 | -2.4 / -1.8 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.1 / +0.0 | collecting |
| the rest (or no close) | 35 | 2 | 7.3 | -5.3 | -5.3 to -5.3 | -3.4 / -1.9 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 536; CLV -2.16% ± 0.52% (n=231); realised profit per bet -0.04% ± 5.52% (n=483). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.31% ± 8.31% (n=227) | +38.81% ± 3.76% (n=5) | -4.26% ± 8.45% (n=222) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.16% ± 0.52% (n=231) | -0.04% ± 5.52% (n=483) |
| value | -2.03% ± 0.48% (n=267) | +0.01% ± 5.37% (n=657) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.09% ± 0.35% (n=498) | -0.01% ± 3.88% (n=1140) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.29% ± 0.36% (n=446) | -2.13% ± 4.40% (n=898) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.08% ± 0.40% (n=422) | +0.02% ± 4.61% (n=892) |
| b | -1.75% ± 0.85% (n=55) | -0.91% ± 10.36% (n=113) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.12% ± 0.89% (n=74) | +0.20% ± 10.13% (n=192) |
| Q2 | -2.25% ± 0.64% (n=88) | +3.35% ± 8.74% (n=211) |
| Q3 | -2.13% ± 0.66% (n=76) | +6.66% ± 8.93% (n=205) |
| Q4 | -1.22% ± 0.75% (n=103) | -1.20% ± 8.93% (n=200) |
| Q5 most open | -2.10% ± 1.02% (n=95) | -8.48% ± 8.51% (n=200) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.88% ± 0.41% (n=386) | -1.46% ± 4.56% (n=851) |
| yes | -2.80% ± 0.67% (n=112) | +4.24% ± 7.33% (n=289) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.02% ± 0.36% (n=479) | -0.29% ± 4.00% (n=1078) |
| yes | -3.89% ± 1.57% (n=19) | +4.78% ± 16.03% (n=62) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.39% (n=414) | -0.82% ± 4.23% (n=942) |
| yes | -2.77% ± 0.79% (n=84) | +3.83% ± 9.62% (n=198) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.06% ± 0.36% (n=473) | +0.06% ± 3.98% (n=1066) |
| yes | -2.60% ± 1.36% (n=25) | -1.00% ± 16.98% (n=74) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.09% ± 0.35% (n=498) | -0.01% ± 3.88% (n=1140) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.03% ± 0.48% (n=267) | +0.01% ± 5.37% (n=657) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.52% ± 0.66% (n=154) | -3.31% ± 8.31% (n=227) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.28% ± 0.53% (n=220) | -1.11% ± 5.67% (n=463) |
| n/a | -2.03% ± 0.48% (n=267) | +0.01% ± 5.37% (n=657) |
| value | +0.11% ± 3.18% (n=11) | +24.65% ± 21.86% (n=20) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (10 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 10 | 1 | 90.0% | 70.3% | +19.7 pts | +24.6% | +0.2% |
| pooled: rest | 521 | 4 | 73.9% | 73.0% | +1.0 pts (-3.6 to +5.4) | -0.6% (-4.8 to +4.3) | -2.2% (-2.6 to -1.1) |
| cagey tier: main line (fallback) | 9 | 1 | 88.9% | 70.3% | +18.5 pts | +22.7% | -0.5% |
| cagey tier: rest | 474 | 4 | 74.3% | 73.0% | +1.3 pts (-2.5 to +5.3) | -0.5% (-5.6 to +4.2) | -2.2% (-2.8 to -1.0) |
| master: main line (fallback) | 4 | 1 | 100.0% | 71.4% | +28.6 pts | +40.7% | +2.4% |
| master: rest | 170 | 3 | 78.2% | 77.9% | +1.9 pts (-13.6 to +12.4) | +1.6% (-3.4 to +15.6) | -2.5% (-2.8 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 4935 (4935 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.92% ± 2.77% (n=3902); plus lines only: +1.87% ± 2.15% (n=2336).

- balanced: +1.39% ± 3.04% (n=3255)
- low_total: -0.29% ± 7.55% (n=497)
- high_draw: +1.01% ± 4.13% (n=1795)
- even_odds: +3.06% ± 7.38% (n=652)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 334, pending 47, graded 287, excluded 83.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 34 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 10 | 30.0% [11.1%, 60.0%] | 27.7% | 31.5% | 0.0% [0.0%, 0.0%] | 9.3% | 10.8% |
| Q2 | 34 | 26.5% [25.0%, 28.9%] | 31.4% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 64 | 25.0% [14.8%, 33.3%] | 35.0% | 36.9% | 9.4% [2.7%, 16.7%] | 13.8% | 14.6% |
| Q4 | 101 | 37.6% [28.4%, 43.8%] | 40.3% | 41.2% | 11.9% [7.6%, 18.4%] | 18.2% | 18.2% |
| Q5 most open | 78 | 44.9% [41.5%, 52.0%] | 54.3% | 55.4% | 26.9% [23.3%, 30.0%] | 31.6% | 32.2% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6453 | 0.6497 | +4.399 [-0.077, +10.653] (n=287) |
| 3+ margin | 0.3815 | 0.3851 | +3.661 [-0.722, +7.317] (n=287) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.676% [+2.357, +8.252] (n=2870)
- at the uncorrected fair price: +5.573% [+3.265, +9.256] (n=2870)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
