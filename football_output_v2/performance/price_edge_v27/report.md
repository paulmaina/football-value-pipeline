# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 247 | -2.0% | -2.5% to -1.5% | 27% | 610 | +1.0% | -4.4% to +6.4% |
| value shortlist | per fixture (a match's picks averaged) | 135 | -2.0% | -2.6% to -1.4% | 19% | 278 | +1.7% | -4.3% to +7.8% |
| cagey tier | per pick | 207 | -2.2% | -2.9% to -1.5% | 27% | 437 | +1.7% | -4.9% to +8.3% |
| cagey tier | per fixture (a match's picks averaged) | 121 | -2.3% | -2.9% to -1.6% | 23% | 228 | +2.6% | -4.0% to +9.1% |
| master (live) | per pick | 110 | -2.5% | -3.2% to -1.8% | 21% | 155 | +1.2% | -7.9% to +10.2% |
| master (live) | per fixture (a match's picks averaged) | 110 | -2.5% | -3.2% to -1.8% | 21% | 155 | +1.2% | -7.9% to +10.2% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2179 captured recommendations; 2025 graded; 326 distinct fixtures.
cagey: 1583 captured recommendations; 1430 graded; 276 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 244 graded picks with mean CLV -2.15% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-05T16:30:43.378719+00:00. Frozen v27 picks: 689.

**Mean CLV vs Pinnacle close:** -2.15% ± 0.51% (n=244). **Flat-stake profit per bet:** +1.01% ± 5.57% (n=610).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.34% ± 0.51% (n=218) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.65% ± 1.61% (n=48) |
| 1.90-2.10 | -1.87% ± 1.65% (n=32) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.94% ± 0.48% (n=160) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.18% ± 0.61% (n=197) |
| b | -1.58% ± 0.85% (n=34) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.59% ± 0.68% (n=143) |
| underdog | -2.96% ± 0.87% (n=84) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.87% ± 0.57% (n=194) |
| yes | -3.23% ± 1.09% (n=50) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.12% ± 0.52% (n=234) |
| yes | -2.85% ± 2.34% (n=10) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.96% ± 0.55% (n=202) |
| yes | -3.05% ± 1.24% (n=42) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.07% ± 0.52% (n=230) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.11% ± 0.94% (n=66) |
| no tag | -1.79% ± 0.59% (n=178) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.20% ± 1.25% (n=40) |
| Q2 | -1.96% ± 0.92% (n=29) |
| Q3 | -2.36% ± 1.07% (n=43) |
| Q4 | -1.20% ± 1.33% (n=36) |
| Q5 most open | -2.02% ± 1.52% (n=34) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.52% ± 0.69% (n=125) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.82% ± 0.90% (n=86) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 184; CLV -2.55% ± 0.69% (n=110); realised profit per bet +1.16% ± 9.05% (n=155). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.52% ± 0.98% (n=34) | +3.74% ± 19.59% (n=50) |
| safe | -3.01% ± 0.88% (n=76) | -0.06% ± 9.64% (n=105) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.65% ± 0.88% (n=41) | -3.35% ± 13.37% (n=61) |
| both agree | -3.27% ± 2.98% (n=8) | +25.61% ± 24.48% (n=12) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.63% ± 1.21% (n=20) | -2.14% ± 27.69% (n=21) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Heads-up vs losses

Graded master picks with a heads-up: 21 (closes known for 9). Status: **collecting** (21 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.8 / -0.3 | collecting |
| GREEN | 2 | 0 | 0.4 | -0.4 | -0.4 to -0.4 | -0.2 / -0.2 | collecting |
| MIXED | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | -0.3 / +0.0 | collecting |
| No flags | 13 | 1 | 2.9 | -1.9 | -1.9 to -1.9 | -1.0 / -0.9 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.1 / -1.4 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 20 | 1 | 4.5 | -3.5 | -3.5 to -3.5 | -2.3 / -1.2 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | -0.5 / +0.0 | collecting |
| the rest | 19 | 1 | 4.2 | -3.2 | -3.2 to -3.2 | -1.8 / -1.4 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 5 | 0 | 1.2 | -1.2 | -1.2 to -1.2 | -0.9 / -0.3 | collecting |
| the rest | 16 | 1 | 3.5 | -2.5 | -2.5 to -2.5 | -1.4 / -1.1 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 21 | 1 | 4.7 | -3.7 | -3.7 to -3.7 | -2.3 / -1.4 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 5 | 0 | 1.1 | -1.1 | -1.1 to -1.1 | -0.8 / -0.3 | collecting |
| the rest | 16 | 1 | 3.6 | -2.6 | -2.6 to -2.6 | -1.5 / -1.1 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.2 / +0.1 | collecting |
| the rest (or no close) | 16 | 0 | 3.6 | -3.6 | -3.6 to -3.6 | -2.1 / -1.5 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 514; CLV -2.20% ± 0.57% (n=208); realised profit per bet +1.74% ± 5.75% (n=437). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | +0.16% ± 9.18% (n=181) | +37.43% ± 5.94% (n=3) | -0.47% ± 9.31% (n=178) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.20% ± 0.57% (n=208) | +1.74% ± 5.75% (n=437) |
| value | -2.15% ± 0.51% (n=244) | +1.01% ± 5.57% (n=610) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.17% ± 0.38% (n=452) | +1.31% ± 4.04% (n=1047) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.41% ± 0.39% (n=400) | -0.65% ± 4.64% (n=805) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.15% ± 0.43% (n=378) | +1.77% ± 4.86% (n=804) |
| b | -1.88% ± 0.87% (n=53) | -1.14% ± 10.63% (n=108) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.16% ± 0.88% (n=74) | +1.10% ± 10.19% (n=190) |
| Q2 | -2.26% ± 0.67% (n=83) | +1.71% ± 9.09% (n=201) |
| Q3 | -2.11% ± 0.75% (n=66) | +6.62% ± 9.12% (n=197) |
| Q4 | -1.21% ± 0.80% (n=92) | +0.33% ± 9.88% (n=162) |
| Q5 most open | -2.46% ± 1.24% (n=75) | -2.09% ± 8.86% (n=165) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.98% ± 0.44% (n=354) | +0.41% ± 4.75% (n=774) |
| yes | -2.87% ± 0.72% (n=98) | +3.88% ± 7.64% (n=273) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.10% ± 0.39% (n=433) | +1.15% ± 4.16% (n=987) |
| yes | -3.89% ± 1.57% (n=19) | +4.09% ± 16.54% (n=60) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.03% ± 0.42% (n=374) | +0.81% ± 4.40% (n=859) |
| yes | -2.87% ± 0.83% (n=78) | +3.62% ± 10.04% (n=188) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.15% ± 0.39% (n=427) | +1.46% ± 4.14% (n=975) |
| yes | -2.60% ± 1.36% (n=25) | -0.70% ± 17.39% (n=72) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.17% ± 0.38% (n=452) | +1.31% ± 4.04% (n=1047) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.15% ± 0.51% (n=244) | +1.01% ± 5.57% (n=610) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.65% ± 0.74% (n=131) | +0.16% ± 9.18% (n=181) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.33% ± 0.57% (n=197) | +0.83% ± 5.90% (n=419) |
| n/a | -2.15% ± 0.51% (n=244) | +1.01% ± 5.57% (n=610) |
| value | +0.11% ± 3.18% (n=11) | +22.85% ± 24.20% (n=18) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (6 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 6 | 1 | 100.0% | 70.0% | +30.0 pts | +37.9% | +1.7% |
| pooled: rest | 477 | 4 | 74.8% | 72.9% | +2.1 pts (-3.0 to +6.8) | +1.0% (-4.0 to +6.1) | -2.3% (-2.9 to -1.0) |
| cagey tier: main line (fallback) | 5 | 1 | 100.0% | 70.0% | +30.0 pts | +37.3% | +1.0% |
| cagey tier: rest | 432 | 4 | 75.5% | 72.8% | +2.6 pts (-2.2 to +6.7) | +1.3% (-4.2 to +6.0) | -2.3% (-2.9 to -0.9) |
| master: main line (fallback) | 3 | 1 | 100.0% | 69.9% | +30.1 pts | +40.8% | +2.4% |
| master: rest | 152 | 3 | 77.0% | 77.5% | +1.0 pts (-13.6 to +16.4) | +0.4% (-3.4 to +19.0) | -2.6% (-4.5 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 4707 (4707 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.16% ± 2.90% (n=3588); plus lines only: +1.90% ± 2.25% (n=2139).

- balanced: +1.73% ± 3.19% (n=2999)
- low_total: +0.20% ± 7.91% (n=469)
- high_draw: +1.35% ± 4.35% (n=1650)
- even_odds: +3.01% ± 7.61% (n=622)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 325, pending 68, graded 257, excluded 90.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 41 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 9 | 33.3% [16.7%, 66.7%] | 27.7% | 31.5% | 0.0% [0.0%, 0.0%] | 9.4% | 10.8% |
| Q2 | 31 | 25.8% [20.0%, 28.9%] | 31.3% | 33.9% | 0.0% [0.0%, 0.0%] | 11.1% | 12.4% |
| Q3 | 62 | 25.8% [16.7%, 33.3%] | 35.0% | 36.8% | 9.7% [3.1%, 16.7%] | 13.8% | 14.6% |
| Q4 | 89 | 39.3% [30.5%, 43.8%] | 40.2% | 41.1% | 12.4% [7.6%, 18.4%] | 18.1% | 18.1% |
| Q5 most open | 66 | 43.9% [41.5%, 53.8%] | 54.3% | 55.3% | 28.8% [27.8%, 31.0%] | 31.5% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6481 | 0.6514 | +3.222 [-0.077, +8.780] (n=257) |
| 3+ margin | 0.3871 | 0.3907 | +3.618 [-0.722, +7.728] (n=257) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.842% [+2.048, +6.418] (n=2570)
- at the uncorrected fair price: +4.704% [+3.098, +7.321] (n=2570)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
