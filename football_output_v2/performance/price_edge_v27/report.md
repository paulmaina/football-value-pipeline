# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 223 | -2.1% | -2.6% to -1.5% | 26% | 596 | +1.4% | -4.1% to +6.8% |
| value shortlist | per fixture (a match's picks averaged) | 121 | -2.1% | -2.8% to -1.4% | 20% | 269 | +1.9% | -4.3% to +8.1% |
| cagey tier | per pick | 184 | -2.2% | -2.9% to -1.5% | 27% | 424 | +2.1% | -4.6% to +8.8% |
| cagey tier | per fixture (a match's picks averaged) | 107 | -2.3% | -3.0% to -1.6% | 24% | 219 | +2.5% | -4.2% to +9.2% |
| master (live) | per pick | 98 | -2.4% | -3.1% to -1.7% | 21% | 148 | +0.8% | -8.6% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 98 | -2.4% | -3.1% to -1.7% | 21% | 148 | +0.8% | -8.6% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2020 captured recommendations; 2000 graded; 272 distinct fixtures.
cagey: 1424 captured recommendations; 1405 graded; 222 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 220 graded picks with mean CLV -2.18% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-03T08:57:52.263335+00:00. Frozen v27 picks: 602.

**Mean CLV vs Pinnacle close:** -2.18% ± 0.54% (n=220). **Flat-stake profit per bet:** +1.36% ± 5.65% (n=596).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.40% ± 0.54% (n=194) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.62% (n=46) |
| 1.90-2.10 | -2.10% ± 1.64% (n=31) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.99% ± 0.52% (n=139) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.20% ± 0.65% (n=174) |
| b | -1.67% ± 0.85% (n=33) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.63% ± 0.70% (n=130) |
| underdog | -3.00% ± 0.98% (n=73) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.87% ± 0.61% (n=171) |
| yes | -3.26% ± 1.11% (n=49) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.14% ± 0.55% (n=212) |
| yes | -3.26% ± 1.47% (n=8) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.96% ± 0.59% (n=180) |
| yes | -3.14% ± 1.21% (n=40) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.10% ± 0.55% (n=206) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.19% ± 0.94% (n=63) |
| no tag | -1.77% ± 0.64% (n=157) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.30% ± 1.21% (n=38) |
| Q2 | -1.85% ± 1.06% (n=23) |
| Q3 | -2.25% ± 0.86% (n=38) |
| Q4 | -1.28% ± 1.53% (n=33) |
| Q5 most open | -2.22% ± 1.98% (n=26) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.47% ± 0.76% (n=112) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -2.00% ± 0.94% (n=75) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 149; CLV -2.41% ± 0.72% (n=98); realised profit per bet +0.76% ± 9.33% (n=148). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.40% ± 0.98% (n=31) | +2.66% ± 20.34% (n=48) |
| safe | -2.88% ± 0.93% (n=67) | -0.15% ± 9.85% (n=100) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.54% ± 0.92% (n=34) | -2.99% ± 13.80% (n=57) |
| both agree | -2.07% ± 2.11% (n=7) | +24.04% ± 26.61% (n=11) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.64% ± 1.28% (n=16) | -5.47% ± 30.22% (n=19) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 14 (closes known for 4). Status: **collecting** (14 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.3 / -0.8 | collecting |
| GREEN | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| MIXED | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | -0.3 / +0.0 | collecting |
| No flags | 7 | 0 | 1.5 | -1.5 | -1.5 to -1.5 | -0.5 / -1.0 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 13 | 0 | 2.9 | -2.9 | -2.9 to -2.9 | -1.2 / -1.7 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | -0.5 / +0.0 | collecting |
| the rest | 12 | 0 | 2.6 | -2.6 | -2.6 to -2.6 | -0.9 / -1.7 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 5 | 0 | 1.2 | -1.2 | -1.2 to -1.2 | -0.5 / -0.8 | collecting |
| the rest | 9 | 0 | 1.9 | -1.9 | -1.9 to -1.9 | -0.9 / -1.0 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 14 | 0 | 3.1 | -3.1 | -3.1 to -3.1 | -1.4 / -1.7 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.3 / -0.8 | collecting |
| the rest | 9 | 0 | 2.0 | -2.0 | -2.0 to -2.0 | -1.0 / -1.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest (or no close) | 13 | 0 | 2.9 | -2.9 | -2.9 to -2.9 | -1.2 / -1.7 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 429; CLV -2.19% ± 0.60% (n=185); realised profit per bet +2.07% ± 5.83% (n=424). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | +0.86% ± 9.53% (n=168) | +34.69% ± 4.34% (n=2) | +0.45% ± 9.63% (n=166) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.19% ± 0.60% (n=185) | +2.07% ± 5.83% (n=424) |
| value | -2.18% ± 0.54% (n=220) | +1.36% ± 5.65% (n=596) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.18% ± 0.40% (n=405) | +1.66% ± 4.09% (n=1020) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.45% ± 0.41% (n=353) | -0.27% ± 4.73% (n=778) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.15% ± 0.47% (n=332) | +2.23% ± 4.96% (n=777) |
| b | -1.95% ± 0.87% (n=52) | -1.14% ± 10.63% (n=108) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.13% ± 0.92% (n=63) | +1.79% ± 10.79% (n=173) |
| Q2 | -1.91% ± 0.68% (n=64) | -1.78% ± 9.85% (n=176) |
| Q3 | -2.24% ± 0.62% (n=74) | +9.35% ± 9.47% (n=179) |
| Q4 | -0.97% ± 0.92% (n=78) | +0.82% ± 9.37% (n=180) |
| Q5 most open | -3.08% ± 1.41% (n=64) | +0.33% ± 8.51% (n=180) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.96% ± 0.47% (n=309) | +1.12% ± 4.81% (n=753) |
| yes | -2.89% ± 0.74% (n=96) | +3.16% ± 7.79% (n=267) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.12% ± 0.41% (n=389) | +1.47% ± 4.22% (n=963) |
| yes | -3.74% ± 0.93% (n=16) | +4.81% ± 16.96% (n=57) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.04% ± 0.46% (n=330) | +1.17% ± 4.47% (n=835) |
| yes | -2.80% ± 0.79% (n=75) | +3.84% ± 10.13% (n=185) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.16% ± 0.42% (n=380) | +1.83% ± 4.20% (n=948) |
| yes | -2.60% ± 1.36% (n=25) | -0.70% ± 17.39% (n=72) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.18% ± 0.40% (n=405) | +1.66% ± 4.09% (n=1020) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.18% ± 0.54% (n=220) | +1.36% ± 5.65% (n=596) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.73% ± 0.82% (n=108) | +0.86% ± 9.53% (n=168) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.38% ± 0.60% (n=177) | +1.25% ± 5.97% (n=407) |
| n/a | -2.18% ± 0.54% (n=220) | +1.36% ± 5.65% (n=596) |
| value | +1.97% ± 2.79% (n=8) | +21.67% ± 25.55% (n=17) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (4 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 4 | 1 | 100.0% | 69.9% | +30.1 pts | +35.2% | n/a |
| pooled: rest | 464 | 4 | 75.0% | 72.9% | +2.2 pts (-3.0 to +7.3) | +1.3% (-4.0 to +7.9) | -2.1% (-2.6 to -0.7) |
| cagey tier: main line (fallback) | 4 | 1 | 100.0% | 69.9% | +30.1 pts | +35.2% | n/a |
| cagey tier: rest | 420 | 4 | 75.7% | 72.9% | +2.8 pts (-2.2 to +8.9) | +1.8% (-4.2 to +9.3) | -2.2% (-2.8 to -0.7) |
| master: main line (fallback) | 2 | 1 | 100.0% | 69.9% | +30.1 pts | +40.6% | n/a |
| master: rest | 146 | 3 | 76.7% | 77.5% | +0.7 pts (-13.6 to +21.1) | +0.2% (-3.4 to +25.2) | -2.4% (-2.6 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 4188 (4188 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.17% ± 2.95% (n=3474); plus lines only: +1.48% ± 2.29% (n=2067).

- balanced: +1.71% ± 3.23% (n=2914)
- low_total: +0.66% ± 8.29% (n=442)
- high_draw: +1.45% ± 4.41% (n=1621)
- even_odds: +3.01% ± 7.61% (n=622)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 292, pending 44, graded 248, excluded 81.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 32 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 9 | 33.3% [16.7%, 66.7%] | 27.7% | 31.5% | 0.0% [0.0%, 0.0%] | 9.4% | 10.8% |
| Q2 | 30 | 26.7% [25.0%, 30.0%] | 31.4% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 61 | 26.2% [17.9%, 33.3%] | 34.9% | 36.8% | 9.8% [3.2%, 16.7%] | 13.8% | 14.5% |
| Q4 | 85 | 40.0% [31.9%, 43.8%] | 40.2% | 41.1% | 11.8% [5.3%, 18.4%] | 18.1% | 18.1% |
| Q5 most open | 63 | 42.9% [41.5%, 50.0%] | 54.3% | 55.3% | 30.2% [28.0%, 40.0%] | 31.5% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6485 | 0.6515 | +3.053 [-0.077, +8.932] (n=248) |
| 3+ margin | 0.3861 | 0.3895 | +3.395 [-0.842, +7.578] (n=248) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.532% [+1.694, +4.831] (n=2480)
- at the uncorrected fair price: +4.391% [+2.624, +5.665] (n=2480)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
