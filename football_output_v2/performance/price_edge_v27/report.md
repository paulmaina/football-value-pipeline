# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 172 | -2.0% | -2.6% to -1.4% | 27% | 480 | +1.2% | -5.0% to +7.3% |
| value shortlist | per fixture (a match's picks averaged) | 88 | -1.9% | -2.8% to -1.0% | 23% | 195 | +1.0% | -6.2% to +8.3% |
| cagey tier | per pick | 139 | -2.2% | -3.0% to -1.4% | 27% | 314 | +0.6% | -7.1% to +8.3% |
| cagey tier | per fixture (a match's picks averaged) | 76 | -2.3% | -3.1% to -1.4% | 25% | 148 | +1.2% | -6.6% to +9.1% |
| strong master (live) | per pick | 20 | -1.9% | -3.6% to -0.1% | 35% | 21 | -17.2% | -43.4% to +9.0% |
| strong master (live) | per fixture (a match's picks averaged) | 20 | -1.9% | -3.6% to -0.1% | 35% | 21 | -17.2% | -43.4% to +9.0% |
| today's master (shadow) | per pick | 70 | -2.2% | -3.1% to -1.3% | 24% | 90 | -5.1% | -18.5% to +8.4% |
| today's master (shadow) | per fixture (a match's picks averaged) | 70 | -2.2% | -3.1% to -1.3% | 24% | 90 | -5.1% | -18.5% to +8.4% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 1947 captured recommendations; 1743 graded; 241 distinct fixtures.
cagey: 1355 captured recommendations; 1162 graded; 193 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 169 graded picks with mean CLV -2.12% (below zero). Review the policy before relying on further picks.

Reviewed 2026-11-28T16:20:30.788559+00:00. Frozen v27 picks: 551.

**Mean CLV vs Pinnacle close:** -2.12% ± 0.63% (n=169). **Flat-stake profit per bet:** +1.18% ± 6.35% (n=480).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.41% ± 0.63% (n=143) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -1.91% ± 2.11% (n=33) |
| 1.90-2.10 | -2.13% ± 1.68% (n=28) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -2.01% ± 0.59% (n=104) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.10% ± 0.80% (n=127) |
| b | -1.74% ± 0.95% (n=29) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.52% ± 0.83% (n=98) |
| underdog | -2.98% ± 1.21% (n=54) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.77% ± 0.71% (n=129) |
| yes | -3.26% ± 1.32% (n=40) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -2.07% ± 0.65% (n=162) |
| yes | -3.21% ± 1.70% (n=7) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.90% ± 0.69% (n=137) |
| yes | -3.07% ± 1.45% (n=32) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -2.05% ± 0.65% (n=157) |
| yes | -3.04% ± 2.29% (n=12) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -3.26% ± 1.12% (n=51) |
| no tag | -1.63% ± 0.74% (n=118) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -3.01% ± 1.44% (n=27) |
| Q2 | -2.15% ± 1.30% (n=22) |
| Q3 | -1.82% ± 0.98% (n=24) |
| Q4 | -1.21% ± 1.96% (n=23) |
| Q5 most open | -2.21% ± 2.40% (n=17) |
| n/a | -2.15% ± 1.24% (n=56) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.39% ± 0.96% (n=80) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -2.05% ± 1.09% (n=56) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist (10 best bets per run)

Frozen picks: 112; CLV -1.02% ± 1.37% (n=41); realised profit per bet -0.81% ± 12.79% (n=112).

| price flag | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below value threshold | -0.95% ± 6.95% (n=4) | -21.95% ± 44.11% (n=19) |
| negative market EV nomination | -1.61% ± 0.99% (n=33) | +3.05% ± 13.14% (n=81) |
| value | +3.82% ± 9.37% (n=4) | +6.67% ± 39.87% (n=12) |

## New master (shadow, fill rule) beside the live master

Frozen picks: 118; CLV -2.28% ± 0.92% (n=70); realised profit per bet -5.06% ± 13.48% (n=90). Live master: 112 frozen picks, realised profit per bet -0.81% ± 12.79% (n=112).

Comparison rule (decided 13 Nov 2026, before any live result of the new master): After at least 150 graded matches over at least 3 calendar weeks (on each list), compare flat-stake return per bet at Pinnacle prices: new master minus live master, whole kickoff weeks resampled (the same weeks for both lists), 95% interval. Hit rate, average price, vetoed, ignored and missing-view counts are context only. The new master is better only if the interval is entirely above zero.

Rollback rule (release, decided by Paul 14 Nov 2026): After at least 150 graded matches over at least 3 calendar weeks on each list, compare flat-stake return per bet at Pinnacle prices, new master minus old master, whole kickoff weeks resampled (the same weeks for both), 95% interval. If the interval is entirely below zero, the weekly report says ROLLBACK TRIGGERED at the top and in the run summary. Nothing switches automatically: Paul decides, and rolling back is setting live to "old".

**Rollback status: OLD MASTER LIVE.** The old master is live (master_shortlist_config.json, live "old"); the rollback rule does not apply.

Release incidents: new master failed (old master published) in 0 runs; comparison baseline missing (old master shadow failed) in 0 runs.

| list | graded matches | weeks | flat-stake return per bet | hit rate | average price |
|---|---|---|---|---|---|
| new master | 90 | 2 | -5.06% | 62.2% | 1.41 |
| live master | 112 | 3 | -0.81% | 67.0% | 1.53 |

**Status:** waiting for at least 150 graded matches over at least 3 weeks on each list (not yet comparable).
Context, new master offers (newest pre-kickoff generation per fixture): 314 offers on 155 fixtures; included (cagey safe) 111; labels: both agree 10, research too optimistic 75, research strongly disagrees 0, one view missing 95, no research check 0, unvalidated view 73; no view 0.

By tier (context only; the comparison rule never reads it):

| tier | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.25% ± 1.04% (n=28) | +4.20% ± 22.56% (n=41) |
| safe | -2.97% ± 1.33% (n=42) | -12.80% ± 15.92% (n=49) |

| labels | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.05% ± 1.22% (n=16) | -41.46% ± 34.47% (n=15) |
| both agree | -0.72% ± 1.46% (n=2) | +14.07% ± 60.48% (n=5) |
| one view missing | -1.47% ± 1.36% (n=17) | +5.38% ± 24.92% (n=29) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.61% ± 1.47% (n=13) | -9.28% ± 43.44% (n=11) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.99% ± 2.03% (n=11) | +6.52% ± 22.84% (n=15) |

## Strong-team master (live since 23 Nov 2026) beside today's master (shadow, the rollback baseline)

Frozen picks: 34; CLV -1.78% ± 1.72% (n=20); realised profit per bet -17.21% ± 26.22% (n=21). Research gate (research no-loss at least 0.70 on every pick, since 24 Nov 2026): 21 graded picks (reviewed at 50).

Weak-link flags (flag only, since 24 Nov 2026): 11 flagged picks graded; each reason is reviewed once 50 flagged picks are graded.

| picks | graded | realised profit per bet (n) | mean CLV (n) | observed minus market no-loss (points) |
|---|---|---|---|---|
| weak link | 11 | -17.20% ± 39.48% (n=11) | -1.11% ± 3.49% (n=8) | -9.1 |
| not flagged | 10 | -17.21% ± 36.11% (n=10) | -2.41% ± 2.68% (n=8) | -11.3 |
| reason (a) | 0 | n/a (0) | n/a (0) | n/a |
| reason (b) | 8 | -34.82% ± 49.32% (n=8) | +1.20% ± 2.04% (n=5) | -20.5 |
| reason (c) | 0 | n/a (0) | n/a (0) | n/a |
| reason (d) | 1 | +27.25% (n=1) | -1.16% (n=1) | +18.8 |
| reason (e) | 1 | +37.59% (n=1) | n/a (0) | +38.9 |
| reason (f) | 6 | -29.75% ± 61.82% (n=6) | +0.18% ± 2.92% (n=3) | -17.5 |
| reason (g) | 4 | -34.49% ± 74.28% (n=4) | -3.38% ± 6.32% (n=4) | -23.3 |

Comparison rule (decided 23 Nov 2026): Decided 23 Nov 2026, before any strong-master pick: after at least 150 graded matches over at least 3 calendar weeks on each list, flat-stake return per bet at Pinnacle prices, strong master minus live master, whole kickoff weeks resampled (the same weeks for both), 95% interval. The strong master is better only if the interval is entirely above zero. Results by market group, tier and research label are context only.

| list | graded matches | weeks | flat-stake return per bet | hit rate | average price |
|---|---|---|---|---|---|
| strong master | 21 | 1 | -17.21% | 52.4% | 1.34 |
| today's master | 90 | 2 | -5.06% | 62.2% | 1.41 |

Rollback rule (strong release, decided by Paul 23 Nov 2026): After at least 150 graded matches over at least 3 calendar weeks on each list, compare flat-stake return per bet at Pinnacle prices, strong master minus today's master, whole kickoff weeks resampled (the same weeks for both), 95% interval. If the interval is entirely below zero, the weekly report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting live to "new".

**Rollback status: WAITING.** waiting for at least 150 graded matches over at least 3 weeks on each list

**Status:** waiting for at least 150 graded matches over at least 3 weeks on each list (not yet comparable).

By tier (context only; the comparison rule never reads it):

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| not proven: fill | -0.54% ± 2.50% (n=4) | -29.75% ± 61.82% (n=6) |
| not proven: safe | -2.94% ± 2.83% (n=11) | -5.41% ± 32.06% (n=10) |
| proven | -0.21% ± 1.35% (n=5) | -25.74% ± 59.69% (n=5) |

By market group (context only; the comparison rule never reads it):

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| asian_handicap | -1.37% ± 1.47% (n=17) | -10.36% ± 27.18% (n=18) |
| match_result | -4.10% ± 8.71% (n=3) | -58.29% ± 81.75% (n=3) |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 382; CLV -2.14% ± 0.71% (n=139); realised profit per bet +0.59% ± 6.74% (n=314). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -9.42% ± 16.40% (n=58) | +34.69% ± 4.34% (n=2) | -11.00% ± 16.84% (n=56) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.14% ± 0.71% (n=139) | +0.59% ± 6.74% (n=314) |
| value | -2.12% ± 0.63% (n=169) | +1.18% ± 6.35% (n=480) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.13% ± 0.47% (n=308) | +0.94% ± 4.67% (n=794) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.48% ± 0.50% (n=256) | -2.09% ± 5.69% (n=552) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.04% ± 0.56% (n=242) | +1.71% ± 5.99% (n=558) |
| b | -2.06% ± 0.99% (n=45) | -2.79% ± 11.30% (n=101) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.49% ± 0.96% (n=50) | +3.97% ± 12.47% (n=132) |
| Q2 | -2.25% ± 0.91% (n=48) | -4.64% ± 10.88% (n=143) |
| Q3 | -1.75% ± 0.56% (n=56) | +9.95% ± 11.62% (n=119) |
| Q4 | -1.38% ± 1.22% (n=51) | -1.64% ± 10.80% (n=137) |
| Q5 most open | -2.86% ± 1.77% (n=47) | -1.76% ± 9.83% (n=137) |
| n/a | -2.15% ± 1.24% (n=56) | +1.35% ± 13.13% (n=126) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.85% ± 0.55% (n=231) | +0.52% ± 5.51% (n=573) |
| yes | -2.96% ± 0.87% (n=77) | +2.05% ± 8.84% (n=221) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.05% ± 0.49% (n=294) | +0.50% ± 4.84% (n=745) |
| yes | -3.69% ± 1.06% (n=14) | +7.75% ± 18.02% (n=49) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.96% ± 0.54% (n=249) | +0.27% ± 5.12% (n=645) |
| yes | -2.83% ± 0.92% (n=59) | +3.84% ± 11.33% (n=149) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.09% ± 0.49% (n=287) | +0.84% ± 4.81% (n=734) |
| yes | -2.61% ± 1.50% (n=21) | +2.22% ± 18.99% (n=60) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.13% ± 0.47% (n=308) | +0.94% ± 4.67% (n=794) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.12% ± 0.63% (n=169) | +1.18% ± 6.35% (n=480) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -3.01% ± 1.16% (n=62) | -9.42% ± 16.40% (n=58) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.39% ± 0.71% (n=131) | -0.62% ± 6.96% (n=297) |
| n/a | -2.12% ± 0.63% (n=169) | +1.18% ± 6.35% (n=480) |
| value | +1.97% ± 2.79% (n=8) | +21.67% ± 25.55% (n=17) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 3825 (3825 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +1.26% ± 3.42% (n=2592); plus lines only: +1.78% ± 2.66% (n=1521).

- balanced: +1.88% ± 3.74% (n=2204)
- low_total: -1.68% ± 9.35% (n=302)
- high_draw: +0.64% ± 5.15% (n=1127)
- even_odds: +1.18% ± 8.72% (n=453)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 226, pending 50, graded 176, excluded 94.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 62 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 32 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 6 | 33.3% [0.0%, 100.0%] | 28.0% | 32.0% | 0.0% [0.0%, 0.0%] | 9.6% | 11.1% |
| Q2 | 24 | 25.0% [25.0%, 25.0%] | 31.4% | 34.1% | 0.0% [0.0%, 0.0%] | 11.2% | 12.5% |
| Q3 | 36 | 25.0% [20.8%, 40.0%] | 34.8% | 36.6% | 8.3% [4.2%, 20.0%] | 13.6% | 14.4% |
| Q4 | 63 | 42.9% [40.0%, 50.0%] | 40.3% | 41.1% | 7.9% [6.7%, 16.7%] | 18.2% | 18.1% |
| Q5 most open | 47 | 40.4% [35.3%, 50.0%] | 54.2% | 55.2% | 25.5% [17.6%, 33.3%] | 31.4% | 31.9% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6532 | 0.6571 | +3.901 [-3.629, +8.081] (n=176) |
| 3+ margin | 0.3530 | 0.3591 | +6.075 [+1.029, +7.870] (n=176) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.293% [-0.062, +10.247] (n=1760)
- at the uncorrected fair price: +5.231% [+0.988, +11.369] (n=1760)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
