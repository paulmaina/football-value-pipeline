# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 233 | -2.1% | -2.6% to -1.6% | 27% | 606 | +1.0% | -4.4% to +6.5% |
| value shortlist | per fixture (a match's picks averaged) | 127 | -2.1% | -2.8% to -1.4% | 19% | 275 | +1.7% | -4.5% to +7.8% |
| cagey tier | per pick | 193 | -2.3% | -3.0% to -1.6% | 27% | 433 | +1.7% | -4.9% to +8.4% |
| cagey tier | per fixture (a match's picks averaged) | 113 | -2.4% | -3.1% to -1.7% | 24% | 225 | +2.4% | -4.2% to +9.0% |
| master (live) | per pick | 104 | -2.6% | -3.3% to -1.9% | 21% | 154 | +1.0% | -8.1% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 104 | -2.6% | -3.3% to -1.9% | 21% | 154 | +1.0% | -8.1% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2125 captured recommendations; 2017 graded; 314 distinct fixtures.
cagey: 1529 captured recommendations; 1422 graded; 264 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 230 graded picks with mean CLV -2.21% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-05T10:38:29.030074+00:00. Frozen v27 picks: 669.

**Mean CLV vs Pinnacle close:** -2.21% ± 0.53% (n=230). **Flat-stake profit per bet:** +1.03% ± 5.60% (n=606).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.43% ± 0.54% (n=204) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.65% ± 1.65% (n=47) |
| 1.90-2.10 | -1.87% ± 1.65% (n=32) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -2.02% ± 0.52% (n=147) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.23% ± 0.64% (n=184) |
| b | -1.67% ± 0.85% (n=33) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.64% ± 0.71% (n=135) |
| underdog | -3.05% ± 0.93% (n=78) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.92% ± 0.60% (n=180) |
| yes | -3.23% ± 1.09% (n=50) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.18% ± 0.55% (n=220) |
| yes | -2.85% ± 2.34% (n=10) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -2.02% ± 0.59% (n=188) |
| yes | -3.05% ± 1.24% (n=42) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.13% ± 0.55% (n=216) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.11% ± 0.94% (n=66) |
| no tag | -1.84% ± 0.64% (n=164) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.20% ± 1.25% (n=40) |
| Q2 | -1.96% ± 0.92% (n=29) |
| Q3 | -2.37% ± 1.13% (n=41) |
| Q4 | -1.14% ± 1.54% (n=30) |
| Q5 most open | -2.35% ± 1.83% (n=28) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.57% ± 0.73% (n=118) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.94% ± 0.96% (n=79) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 176; CLV -2.61% ± 0.72% (n=104); realised profit per bet +0.97% ± 9.10% (n=154). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.52% ± 0.98% (n=34) | +3.74% ± 19.59% (n=50) |
| safe | -3.13% ± 0.94% (n=70) | -0.36% ± 9.71% (n=104) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.84% ± 0.93% (n=37) | -3.92% ± 13.55% (n=60) |
| both agree | -3.27% ± 2.98% (n=8) | +25.61% ± 24.48% (n=12) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.58% ± 1.34% (n=18) | -2.14% ± 27.69% (n=21) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 20 (closes known for 9). Status: **collecting** (20 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.8 / -0.3 | collecting |
| GREEN | 2 | 0 | 0.4 | -0.4 | -0.4 to -0.4 | -0.2 / -0.2 | collecting |
| MIXED | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | -0.3 / +0.0 | collecting |
| No flags | 12 | 1 | 2.7 | -1.7 | -1.7 to -1.7 | -0.8 / -0.9 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 19 | 1 | 4.3 | -3.3 | -3.3 to -3.3 | -1.9 / -1.4 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 19 | 1 | 4.3 | -3.3 | -3.3 to -3.3 | -2.1 / -1.2 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | -0.5 / +0.0 | collecting |
| the rest | 18 | 1 | 4.0 | -3.0 | -3.0 to -3.0 | -1.6 / -1.4 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 5 | 0 | 1.2 | -1.2 | -1.2 to -1.2 | -0.9 / -0.3 | collecting |
| the rest | 15 | 1 | 3.3 | -2.3 | -2.3 to -2.3 | -1.1 / -1.1 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.8 / -0.3 | collecting |
| the rest | 15 | 1 | 3.4 | -2.4 | -2.4 to -2.4 | -1.2 / -1.1 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.2 / +0.1 | collecting |
| the rest (or no close) | 15 | 0 | 3.4 | -3.4 | -3.4 to -3.4 | -1.9 / -1.5 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 495; CLV -2.30% ± 0.60% (n=194); realised profit per bet +1.72% ± 5.78% (n=433). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | +0.08% ± 9.30% (n=177) | +37.43% ± 5.94% (n=3) | -0.56% ± 9.43% (n=174) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.30% ± 0.60% (n=194) | +1.72% ± 5.78% (n=433) |
| value | -2.21% ± 0.53% (n=230) | +1.03% ± 5.60% (n=606) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.25% ± 0.40% (n=424) | +1.32% ± 4.05% (n=1039) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.51% ± 0.41% (n=372) | -0.67% ± 4.67% (n=797) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.24% ± 0.46% (n=351) | +1.78% ± 4.89% (n=796) |
| b | -1.95% ± 0.87% (n=52) | -1.14% ± 10.63% (n=108) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.16% ± 0.88% (n=74) | +0.96% ± 10.16% (n=192) |
| Q2 | -2.30% ± 0.69% (n=81) | +2.01% ± 9.06% (n=200) |
| Q3 | -2.14% ± 0.77% (n=63) | +4.93% ± 9.47% (n=188) |
| Q4 | -1.31% ± 0.96% (n=76) | +0.97% ± 9.82% (n=164) |
| Q5 most open | -2.58% ± 1.35% (n=68) | -0.72% ± 8.83% (n=163) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.07% ± 0.47% (n=326) | +0.59% ± 4.76% (n=770) |
| yes | -2.87% ± 0.72% (n=98) | +3.40% ± 7.74% (n=269) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.17% ± 0.41% (n=405) | +1.15% ± 4.18% (n=979) |
| yes | -3.89% ± 1.57% (n=19) | +4.09% ± 16.54% (n=60) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.11% ± 0.45% (n=346) | +0.81% ± 4.43% (n=851) |
| yes | -2.87% ± 0.83% (n=78) | +3.62% ± 10.04% (n=188) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.23% ± 0.41% (n=399) | +1.47% ± 4.16% (n=967) |
| yes | -2.60% ± 1.36% (n=25) | -0.70% ± 17.39% (n=72) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.25% ± 0.40% (n=424) | +1.32% ± 4.05% (n=1039) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.21% ± 0.53% (n=230) | +1.03% ± 5.60% (n=606) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.87% ± 0.82% (n=117) | +0.08% ± 9.30% (n=177) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.44% ± 0.60% (n=185) | +0.81% ± 5.93% (n=415) |
| n/a | -2.21% ± 0.53% (n=230) | +1.03% ± 5.60% (n=606) |
| value | +0.45% ± 3.86% (n=9) | +22.85% ± 24.20% (n=18) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (6 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 6 | 1 | 100.0% | 70.0% | +30.0 pts | +37.9% | +1.7% |
| pooled: rest | 473 | 4 | 74.8% | 72.9% | +2.1 pts (-3.0 to +6.9) | +0.9% (-4.0 to +6.1) | -2.3% (-2.9 to -1.0) |
| cagey tier: main line (fallback) | 5 | 1 | 100.0% | 70.0% | +30.0 pts | +37.3% | +1.0% |
| cagey tier: rest | 428 | 4 | 75.5% | 72.8% | +2.6 pts (-2.2 to +6.8) | +1.3% (-4.3 to +6.1) | -2.3% (-2.9 to -0.9) |
| master: main line (fallback) | 3 | 1 | 100.0% | 69.9% | +30.1 pts | +40.8% | +2.4% |
| master: rest | 151 | 3 | 76.8% | 77.5% | +0.8 pts (-13.6 to +16.1) | +0.2% (-3.4 to +18.4) | -2.6% (-4.5 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 4632 (4632 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.09% ± 2.91% (n=3532); plus lines only: +1.98% ± 2.26% (n=2103).

- balanced: +1.65% ± 3.21% (n=2943)
- low_total: +0.20% ± 7.91% (n=469)
- high_draw: +1.35% ± 4.35% (n=1650)
- even_odds: +3.01% ± 7.61% (n=622)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 325, pending 71, graded 254, excluded 90.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 41 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 9 | 33.3% [16.7%, 66.7%] | 27.7% | 31.5% | 0.0% [0.0%, 0.0%] | 9.4% | 10.8% |
| Q2 | 31 | 25.8% [20.0%, 28.9%] | 31.3% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 62 | 25.8% [16.7%, 33.3%] | 35.0% | 36.8% | 9.7% [3.1%, 16.7%] | 13.8% | 14.6% |
| Q4 | 87 | 39.1% [28.3%, 43.8%] | 40.2% | 41.1% | 11.5% [4.8%, 18.4%] | 18.1% | 18.1% |
| Q5 most open | 65 | 43.1% [41.5%, 50.0%] | 54.4% | 55.4% | 29.2% [28.0%, 33.3%] | 31.6% | 32.2% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6475 | 0.6509 | +3.414 [-0.077, +9.902] (n=254) |
| 3+ margin | 0.3830 | 0.3865 | +3.502 [-0.722, +7.594] (n=254) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.904% [+2.143, +6.839] (n=2540)
- at the uncorrected fair price: +4.770% [+3.209, +7.765] (n=2540)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
