# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 217 | -2.1% | -2.6% to -1.5% | 27% | 569 | +0.5% | -5.1% to +6.2% |
| value shortlist | per fixture (a match's picks averaged) | 117 | -2.1% | -2.8% to -1.4% | 21% | 253 | +0.9% | -5.5% to +7.3% |
| cagey tier | per pick | 178 | -2.2% | -3.0% to -1.5% | 28% | 397 | +0.7% | -6.3% to +7.7% |
| cagey tier | per fixture (a match's picks averaged) | 103 | -2.3% | -3.0% to -1.6% | 25% | 203 | +0.9% | -6.1% to +7.9% |
| master (live) | per pick | 94 | -2.4% | -3.1% to -1.6% | 22% | 132 | -2.4% | -12.7% to +7.9% |
| master (live) | per fixture (a match's picks averaged) | 94 | -2.4% | -3.1% to -1.6% | 22% | 132 | -2.4% | -12.7% to +7.9% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2000 captured recommendations; 1951 graded; 261 distinct fixtures.
cagey: 1404 captured recommendations; 1356 graded; 211 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 214 graded picks with mean CLV -2.17% (below zero). Review the policy before relying on further picks.

Reviewed 2026-11-30T18:50:21.730656+00:00. Frozen v27 picks: 582.

**Mean CLV vs Pinnacle close:** -2.17% ± 0.55% (n=214). **Flat-stake profit per bet:** +0.51% ± 5.81% (n=569).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.40% ± 0.55% (n=188) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.38% ± 1.73% (n=43) |
| 1.90-2.10 | -2.10% ± 1.64% (n=31) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.99% ± 0.53% (n=136) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.19% ± 0.68% (n=168) |
| b | -1.67% ± 0.85% (n=33) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.63% ± 0.72% (n=127) |
| underdog | -2.98% ± 1.02% (n=70) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.84% ± 0.63% (n=165) |
| yes | -3.26% ± 1.11% (n=49) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.13% ± 0.57% (n=207) |
| yes | -3.21% ± 1.70% (n=7) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.95% ± 0.61% (n=175) |
| yes | -3.13% ± 1.24% (n=39) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.08% ± 0.57% (n=200) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.19% ± 0.95% (n=62) |
| no tag | -1.75% ± 0.66% (n=152) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.25% ± 1.28% (n=34) |
| Q2 | -2.17% ± 1.10% (n=27) |
| Q3 | -2.17% ± 0.98% (n=33) |
| Q4 | -1.30% ± 1.58% (n=32) |
| Q5 most open | -2.16% ± 1.98% (n=26) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.45% ± 0.79% (n=108) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -2.02% ± 0.96% (n=73) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 138; CLV -2.41% ± 0.75% (n=94); realised profit per bet -2.44% ± 10.30% (n=132). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.40% ± 0.98% (n=31) | +1.01% ± 21.10% (n=46) |
| safe | -2.91% ± 0.99% (n=63) | -4.29% ± 11.15% (n=86) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.59% ± 0.98% (n=32) | -9.25% ± 16.48% (n=46) |
| both agree | -1.62% ± 2.82% (n=5) | +20.71% ± 36.91% (n=8) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.64% ± 1.28% (n=16) | -10.86% ± 32.88% (n=17) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 0 (closes known for 0). Status: **collecting** (0 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| GREEN | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| MIXED | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| No flags | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest (or no close) | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 409; CLV -2.19% ± 0.62% (n=179); realised profit per bet +0.69% ± 6.07% (n=397). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.25% ± 10.65% (n=141) | +34.69% ± 4.34% (n=2) | -3.79% ± 10.78% (n=139) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.19% ± 0.62% (n=179) | +0.69% ± 6.07% (n=397) |
| value | -2.17% ± 0.55% (n=214) | +0.51% ± 5.81% (n=569) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.18% ± 0.41% (n=393) | +0.58% ± 4.23% (n=966) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.45% ± 0.43% (n=341) | -1.85% ± 4.94% (n=724) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.14% ± 0.48% (n=320) | +0.85% ± 5.20% (n=723) |
| b | -1.95% ± 0.87% (n=52) | -1.14% ± 10.63% (n=108) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.01% ± 0.97% (n=59) | +1.45% ± 11.24% (n=163) |
| Q2 | -2.03% ± 0.68% (n=66) | -1.87% ± 9.97% (n=170) |
| Q3 | -2.25% ± 0.67% (n=68) | +9.44% ± 9.80% (n=167) |
| Q4 | -0.91% ± 0.98% (n=69) | -4.58% ± 9.99% (n=164) |
| Q5 most open | -2.95% ± 1.36% (n=69) | +0.06% ± 8.81% (n=170) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.49% (n=297) | -0.13% ± 5.00% (n=705) |
| yes | -2.89% ± 0.74% (n=96) | +2.50% ± 7.94% (n=261) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.12% ± 0.42% (n=379) | +0.39% ± 4.36% (n=911) |
| yes | -3.69% ± 1.06% (n=14) | +3.85% ± 17.53% (n=55) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.05% ± 0.47% (n=320) | -0.11% ± 4.64% (n=783) |
| yes | -2.76% ± 0.81% (n=73) | +3.54% ± 10.23% (n=183) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.15% ± 0.43% (n=368) | +0.69% ± 4.36% (n=894) |
| yes | -2.60% ± 1.36% (n=25) | -0.70% ± 17.39% (n=72) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.18% ± 0.41% (n=393) | +0.58% ± 4.23% (n=966) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.17% ± 0.55% (n=214) | +0.51% ± 5.81% (n=569) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.76% ± 0.87% (n=102) | -3.25% ± 10.65% (n=141) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.39% ± 0.62% (n=171) | -0.25% ± 6.23% (n=380) |
| n/a | -2.17% ± 0.55% (n=214) | +0.51% ± 5.81% (n=569) |
| value | +1.97% ± 2.79% (n=8) | +21.67% ± 25.55% (n=17) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (0 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 0 | 0 | n/a | n/a | n/a | n/a | n/a |
| pooled: rest | 441 | 3 | 74.4% | 73.1% | +1.5 pts (-4.6 to +6.3) | +0.3% (-4.4 to +5.6) | -2.2% (-2.7 to -0.6) |
| cagey tier: main line (fallback) | 0 | 0 | n/a | n/a | n/a | n/a | n/a |
| cagey tier: rest | 397 | 3 | 75.1% | 73.0% | +2.0 pts (-2.6 to +6.3) | +0.7% (-5.2 to +5.6) | -2.2% (-2.9 to -0.6) |
| master: main line (fallback) | 0 | 0 | n/a | n/a | n/a | n/a | n/a |
| master: rest | 132 | 2 | 74.2% | 77.3% | -2.3 pts | -2.4% | -2.4% |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 3984 (3984 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.47% ± 3.04% (n=3343); plus lines only: +1.00% ± 2.35% (n=1984).

- balanced: +1.94% ± 3.32% (n=2811)
- low_total: +1.61% ± 8.73% (n=414)
- high_draw: +1.80% ± 4.50% (n=1579)
- even_odds: +3.01% ± 7.61% (n=622)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 250, pending 19, graded 231, excluded 81.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 32 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 8 | 37.5% [25.0%, 100.0%] | 27.7% | 31.6% | 0.0% [0.0%, 0.0%] | 9.3% | 10.9% |
| Q2 | 30 | 26.7% [25.0%, 30.0%] | 31.4% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 54 | 27.8% [20.8%, 34.8%] | 34.9% | 36.8% | 11.1% [4.2%, 17.4%] | 13.7% | 14.5% |
| Q4 | 80 | 41.2% [37.5%, 50.0%] | 40.2% | 41.0% | 12.5% [7.1%, 18.8%] | 18.1% | 18.0% |
| Q5 most open | 59 | 42.4% [41.4%, 50.0%] | 54.2% | 55.2% | 28.8% [27.6%, 33.3%] | 31.4% | 32.0% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6546 | 0.6565 | +1.901 [-3.629, +4.233] (n=231) |
| 3+ margin | 0.3924 | 0.3956 | +3.221 [-1.227, +7.870] (n=231) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.277% [-0.062, +4.451] (n=2310)
- at the uncorrected fair price: +4.118% [+0.988, +5.237] (n=2310)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
