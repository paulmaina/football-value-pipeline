# v27/v28 price-edge tracking

> **CLOSING COVERAGE LOW**: 152 of 210 graded master and cagey picks kicking off in the 7 days to 2026-12-12 have a Pinnacle close (72%; floor 80%). The collector's per-session coverage is in `closing_odds/coverage_log.jsonl`.

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 367 | -1.9% | -2.2% to -1.5% | 26% | 789 | -0.9% | -5.5% to +3.8% |
| value shortlist | per fixture (a match's picks averaged) | 216 | -1.8% | -2.3% to -1.4% | 18% | 391 | -0.6% | -5.7% to +4.5% |
| cagey tier | per pick | 342 | -2.1% | -2.6% to -1.6% | 25% | 626 | +0.1% | -5.4% to +5.6% |
| cagey tier | per fixture (a match's picks averaged) | 213 | -2.1% | -2.6% to -1.6% | 22% | 351 | +1.0% | -4.4% to +6.3% |
| master (live) | per pick | 177 | -2.1% | -2.6% to -1.6% | 21% | 250 | +4.1% | -2.6% to +10.8% |
| master (live) | per fixture (a match's picks averaged) | 177 | -2.1% | -2.6% to -1.6% | 21% | 250 | +4.1% | -2.6% to +10.8% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 152 of 210 graded master and cagey picks kicking off in the 7 days to 2026-12-12 have a Pinnacle close (72%; floor 80%). master: 55 of 74. cagey tier: 97 of 136.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2599 captured recommendations; 2475 graded; 437 distinct fixtures.
cagey: 2062 captured recommendations; 1939 graded; 397 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 364 graded picks with mean CLV -1.98% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-12T21:07:22.970728+00:00. Frozen v27 picks: 857.

**Mean CLV vs Pinnacle close:** -1.98% ± 0.39% (n=364). **Flat-stake profit per bet:** -0.87% ± 4.89% (n=789).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.09% ± 0.39% (n=338) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.60% ± 1.36% (n=58) |
| 1.90-2.10 | -2.28% ± 1.47% (n=43) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.72% ± 0.38% (n=259) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.99% ± 0.44% (n=315) |
| b | -1.47% ± 0.82% (n=36) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.64% ± 0.53% (n=211) |
| underdog | -2.39% ± 0.64% (n=136) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.84% ± 0.46% (n=277) |
| yes | -2.43% ± 0.72% (n=87) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.94% ± 0.39% (n=352) |
| yes | -3.05% ± 2.81% (n=12) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.87% ± 0.43% (n=302) |
| yes | -2.52% ± 0.96% (n=62) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.94% ± 0.41% (n=339) |
| yes | -2.42% ± 1.22% (n=25) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.46% ± 0.69% (n=107) |
| no tag | -1.78% ± 0.47% (n=257) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.62% ± 0.99% (n=59) |
| Q2 | -1.76% ± 0.80% (n=49) |
| Q3 | -2.44% ± 0.75% (n=69) |
| Q4 | -1.32% ± 0.93% (n=62) |
| Q5 most open | -1.65% ± 1.06% (n=63) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.08% ± 0.50% (n=205) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.92% ± 0.72% (n=126) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 273; CLV -2.13% ± 0.50% (n=177); realised profit per bet +4.07% ± 6.70% (n=250). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.62% ± 0.96% (n=50) | +6.65% ± 15.92% (n=70) |
| safe | -2.34% ± 0.59% (n=127) | +3.07% ± 6.97% (n=180) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.49% ± 0.70% (n=64) | +2.27% ± 9.59% (n=103) |
| both agree | -1.93% ± 1.96% (n=14) | +25.83% ± 14.12% (n=21) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.24% ± 1.03% (n=25) | -1.49% ± 22.11% (n=32) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (16 of 16 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 49 | 1 | +9.18% | 85.7% | 1.36 |
| previous master (replayed, ratio off) | 50 | 1 | +9.58% | 88.0% | 1.33 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 38 | 89.5% | 71.1% | +9.70% ± 12.80% (n=38) |
| other | 11 | 72.7% | 72.7% | +7.40% ± 42.22% (n=11) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 35 | 85.7% | 68.6% | +7.46% ± 15.47% (n=35) | -1.91% ± 0.85% (n=39) |
| master, same runs | 40 | 85.0% | 72.5% | +7.43% ± 14.79% (n=40) | -1.60% ± 0.67% (n=46) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (50 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 15}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 73 | 50 | 1 | 69.9% | 54.8% | -5.9% | 1.499 |
| v3 (replayed) | 73 | 50 | 1 | 64.4% | 64.4% | -9.9% | 1.532 |

Live minus v3, points (week-resampled 95%): no-loss rate +5.5; strict win rate -9.6; return per bet +4.0.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (73 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 14}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 73 | 50 | 1 | 69.9% | 54.8% | -5.9% | 1.499 |
| C6 (replayed) | 73 | 50 | 1 | 69.9% | 58.9% | -4.2% | 1.497 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0; return per bet -1.7.
(b) No-loss log loss, C6 minus C6S2, on 240 graded eligible bets (week-resampled 95%): -0.0085.

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 161 | 68.3% | -0.7 | -1.3 |
| ah_zero_minus | 68 | 67.6% | -3.1 | -6.8 |
| win | 11 | 54.5% | +4.1 | +0.8 |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 13. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 165 (84 priced by C6S2; gap check changed on 26).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 54 | 52 | 59 | 0 | 14 | 0 | -0.6 |
| C6 (replayed) | 66 | 47 | 52 | 0 | 11 | 1 | -0.7 |

Value-list advisory stakes on 311 picks: C6S2 130.00 units (205 staked), C6 replayed 130.00 units (170 staked); 159 picks staked differently, 30.07 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 116 (closes known for 77). Status: **collecting** (116 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 22 | 1 | 4.7 | -3.7 | -5.1 to -2.2 | -2.0 / -1.6 | collecting |
| GREEN | 20 | 5 | 4.7 | +0.3 | -0.9 to +1.4 | +0.1 / +0.2 | collecting |
| MIXED | 40 | 4 | 9.5 | -5.5 | -8.9 to -2.1 | -1.0 / -4.5 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -3.1 / +1.0 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 13 | 1 | 2.9 | -1.9 | -2.4 to -1.3 | -0.4 / -1.5 | collecting |
| the rest | 103 | 14 | 23.2 | -9.2 | -11.6 to -6.7 | -5.7 / -3.5 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.1 / +0.0 | collecting |
| the rest | 111 | 14 | 24.9 | -10.9 | -12.7 to -9.1 | -5.9 / -5.0 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 8 | 0 | 2.1 | -2.1 | -3.4 to -0.9 | -0.4 / -1.7 | collecting |
| the rest | 108 | 15 | 23.9 | -8.9 | -12.1 to -5.7 | -5.6 / -3.3 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 5 | 1 | 1.0 | +0.0 | -0.3 to +0.4 | +0.4 / -0.4 | collecting |
| the rest | 111 | 14 | 25.0 | -11.0 | -13.3 to -8.7 | -6.5 / -4.6 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 13 | 4 | 3.7 | +0.3 | -1.2 to +1.7 | -0.6 / +0.9 | collecting |
| the rest | 103 | 11 | 22.3 | -11.3 | -11.8 to -10.8 | -5.5 / -5.8 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 16 | 1 | 3.8 | -2.8 | -3.7 to -1.8 | -0.6 / -2.2 | collecting |
| the rest | 100 | 14 | 22.2 | -8.2 | -11.1 to -5.3 | -5.5 / -2.7 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 116 | 15 | 26.0 | -11.0 | -13.0 to -9.1 | -6.1 / -5.0 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 116 | 15 | 26.0 | -11.0 | -13.0 to -9.1 | -6.1 / -5.0 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 22 | 0 | 5.0 | -5.0 | -5.1 to -5.0 | -2.3 / -2.7 | collecting |
| the rest | 94 | 15 | 21.0 | -6.0 | -7.9 to -4.1 | -3.8 / -2.2 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 12 | 3 | 3.2 | -0.2 | -1.6 to +1.1 | -0.2 / +0.0 | collecting |
| the rest | 104 | 12 | 22.8 | -10.8 | -11.4 to -10.2 | -5.8 / -5.0 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 16 | 1 | 3.5 | -2.5 | -2.5 to -2.5 | +0.0 / -2.5 | collecting |
| the rest | 100 | 14 | 22.6 | -8.6 | -13.0 to -4.2 | -6.1 / -2.5 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 10 | 2 | 2.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 106 | 13 | 23.3 | -10.3 | -13.0 to -7.7 | -6.1 / -4.2 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 115 | 15 | 25.9 | -10.9 | -13.0 to -8.8 | -6.1 / -4.8 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 6 | 1 | 1.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 110 | 14 | 24.6 | -10.6 | -13.0 to -8.3 | -6.1 / -4.5 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 115 | 15 | 25.8 | -10.8 | -13.0 to -8.6 | -6.1 / -4.7 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 5 | 3 | 1.5 | +1.5 | +1.5 to +1.5 | +0.0 / +1.5 | collecting |
| the rest | 111 | 12 | 24.5 | -12.5 | -13.0 to -12.1 | -6.1 / -6.5 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 10 | 1 | 2.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 106 | 14 | 23.7 | -9.7 | -13.0 to -6.5 | -6.1 / -3.7 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 14 | 3 | 3.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 102 | 12 | 22.6 | -10.6 | -13.0 to -8.2 | -6.1 / -4.5 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 10 | 2 | 2.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 106 | 13 | 23.5 | -10.5 | -13.0 to -8.0 | -6.1 / -4.4 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 7 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 109 | 15 | 24.7 | -9.7 | -13.0 to -6.4 | -6.1 / -3.6 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 8 | 1 | 2.0 | -1.0 | -1.0 to -1.0 | +0.0 / -1.0 | collecting |
| the rest | 108 | 14 | 24.0 | -10.0 | -13.0 to -7.0 | -6.1 / -3.9 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 16 | 5 | 4.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 100 | 10 | 21.5 | -11.5 | -13.0 to -10.0 | -6.1 / -5.4 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 5 | 2 | 1.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 111 | 13 | 24.5 | -11.5 | -13.0 to -10.1 | -6.1 / -5.4 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 6 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 110 | 15 | 24.8 | -9.8 | -13.0 to -6.6 | -6.1 / -3.7 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 11 | 2 | 2.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 105 | 13 | 23.3 | -10.3 | -13.0 to -7.7 | -6.1 / -4.3 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 10 | 0 | 2.1 | -2.1 | -2.1 to -2.1 | +0.0 / -2.1 | collecting |
| the rest | 106 | 15 | 24.0 | -9.0 | -13.0 to -5.0 | -6.1 / -2.9 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 22 | 1 | 4.7 | -3.7 | -5.1 to -2.2 | -2.0 / -1.6 | collecting |
| the rest | 94 | 14 | 21.4 | -7.4 | -7.9 to -6.9 | -4.0 / -3.3 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| absences against the pick, MIXED (amber) | 15 | 1 | 3.2 | -2.2 | -2.2 to -2.2 | +0.0 / -2.2 | collecting |
| absences for the pick, GREEN | 2 | 1 | 0.7 | +0.3 | +0.3 to +0.3 | +0.0 / +0.3 | collecting |
| absences for the pick, MIXED (amber) | 8 | 1 | 2.0 | -1.0 | -1.0 to -1.0 | +0.0 / -1.0 | collecting |
| absences captured, neither way | 23 | 4 | 5.8 | -1.8 | -1.8 to -1.8 | +0.0 / -1.8 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.1 / -0.4 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 9 | 2 | 2.2 | -0.2 | -0.2 to -0.1 | -0.1 / -0.0 | collecting |
| the rest (or no close) | 107 | 13 | 23.9 | -10.9 | -12.7 to -9.0 | -6.0 / -4.9 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 692; CLV -2.09% ± 0.43% (n=343); realised profit per bet +0.14% ± 4.83% (n=626). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -1.74% ± 6.39% (n=370) | +15.67% ± 45.45% (n=6) | -2.03% ± 6.45% (n=364) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.09% ± 0.43% (n=343) | +0.14% ± 4.83% (n=626) |
| value | -1.98% ± 0.39% (n=364) | -0.87% ± 4.89% (n=789) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.03% ± 0.29% (n=707) | -0.42% ± 3.46% (n=1415) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.16% ± 0.29% (n=655) | -2.13% ± 3.82% (n=1173) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.02% ± 0.32% (n=628) | -0.74% ± 3.99% (n=1156) |
| b | -1.72% ± 0.81% (n=58) | +1.43% ± 9.53% (n=124) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.62% ± 0.66% (n=118) | +0.87% ± 8.59% (n=251) |
| Q2 | -2.08% ± 0.53% (n=130) | +1.94% ± 7.97% (n=255) |
| Q3 | -1.90% ± 0.56% (n=95) | +2.84% ± 8.13% (n=253) |
| Q4 | -1.41% ± 0.57% (n=162) | -2.61% ± 8.14% (n=260) |
| Q5 most open | -2.31% ± 0.86% (n=140) | -4.41% ± 7.24% (n=264) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.99% ± 0.35% (n=533) | -2.11% ± 4.09% (n=1063) |
| yes | -2.16% ± 0.47% (n=174) | +4.66% ± 6.39% (n=352) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.29% (n=684) | -0.63% ± 3.55% (n=1343) |
| yes | -4.53% ± 1.87% (n=23) | +3.41% ± 15.45% (n=72) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.94% ± 0.32% (n=587) | -1.52% ± 3.81% (n=1165) |
| yes | -2.48% ± 0.64% (n=120) | +4.68% ± 8.26% (n=250) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.04% ± 0.30% (n=659) | -0.76% ± 3.59% (n=1317) |
| yes | -1.88% ± 0.75% (n=48) | +4.08% ± 13.20% (n=98) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.03% ± 0.29% (n=707) | -0.42% ± 3.46% (n=1415) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.98% ± 0.39% (n=364) | -0.87% ± 4.89% (n=789) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.28% ± 0.49% (n=266) | -1.74% ± 6.39% (n=370) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.16% ± 0.43% (n=332) | -0.51% ± 4.92% (n=605) |
| n/a | -1.98% ± 0.39% (n=364) | -0.87% ± 4.89% (n=789) |
| value | +0.11% ± 3.18% (n=11) | +18.72% ± 23.82% (n=21) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (18 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 18 | 2 | 88.9% | 70.2% | +18.7 pts | +25.0% | +0.1% |
| pooled: rest | 664 | 5 | 74.2% | 72.8% | +1.6 pts (-2.4 to +5.2) | -0.3% (-4.5 to +4.1) | -2.2% (-2.6 to -1.4) |
| cagey tier: main line (fallback) | 16 | 2 | 93.8% | 70.6% | +23.2 pts | +31.9% | -0.5% |
| cagey tier: rest | 610 | 5 | 74.3% | 72.7% | +1.5 pts (-2.5 to +5.4) | -0.7% (-5.9 to +4.3) | -2.2% (-2.6 to -1.4) |
| master: main line (fallback) | 8 | 2 | 87.5% | 69.2% | +18.3 pts | +26.4% | +2.1% |
| master: rest | 242 | 4 | 80.2% | 77.7% | +3.8 pts (-3.3 to +9.1) | +3.3% (-2.4 to +10.3) | -2.3% (-2.6 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 6311 (6311 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.35% ± 2.38% (n=5156); plus lines only: +2.25% ± 1.84% (n=3131).

- balanced: +0.59% ± 2.60% (n=4268)
- low_total: +0.39% ± 7.23% (n=606)
- high_draw: +0.31% ± 3.45% (n=2524)
- even_odds: +0.17% ± 5.52% (n=1014)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 434, pending 52, graded 382, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 13 | 38.5% [28.6%, 62.5%] | 27.3% | 31.0% | 7.7% [0.0%, 16.7%] | 9.0% | 10.5% |
| Q2 | 47 | 25.5% [23.4%, 28.0%] | 31.2% | 33.7% | 0.0% [0.0%, 0.0%] | 10.9% | 12.2% |
| Q3 | 80 | 25.0% [17.6%, 32.9%] | 34.9% | 36.8% | 8.8% [2.9%, 15.7%] | 13.8% | 14.5% |
| Q4 | 136 | 36.8% [28.9%, 42.6%] | 40.5% | 41.3% | 15.4% [9.5%, 22.9%] | 18.3% | 18.3% |
| Q5 most open | 106 | 44.3% [42.0%, 47.7%] | 54.1% | 55.0% | 27.4% [25.9%, 29.2%] | 31.4% | 31.8% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6439 | 0.6469 | +3.009 [-1.589, +6.933] (n=382) |
| 3+ margin | 0.4043 | 0.4066 | +2.284 [-0.857, +5.610] (n=382) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.462% [+2.626, +6.746] (n=3820)
- at the uncorrected fair price: +5.271% [+3.399, +7.664] (n=3820)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
