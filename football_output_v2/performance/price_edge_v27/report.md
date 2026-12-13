# v27/v28 price-edge tracking

> **CLOSING COVERAGE LOW**: 166 of 218 graded master and cagey picks kicking off in the 7 days to 2026-12-13 have a Pinnacle close (76%; floor 80%). The collector's per-session coverage is in `closing_odds/coverage_log.jsonl`.

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 371 | -1.9% | -2.2% to -1.5% | 26% | 800 | -1.2% | -5.9% to +3.5% |
| value shortlist | per fixture (a match's picks averaged) | 219 | -1.8% | -2.2% to -1.4% | 18% | 398 | -0.9% | -5.9% to +4.2% |
| cagey tier | per pick | 346 | -2.1% | -2.6% to -1.6% | 25% | 637 | -0.3% | -5.8% to +5.2% |
| cagey tier | per fixture (a match's picks averaged) | 216 | -2.1% | -2.6% to -1.6% | 22% | 358 | +0.7% | -4.6% to +6.0% |
| master (live) | per pick | 178 | -2.1% | -2.6% to -1.6% | 21% | 253 | +3.8% | -2.9% to +10.5% |
| master (live) | per fixture (a match's picks averaged) | 178 | -2.1% | -2.6% to -1.6% | 21% | 253 | +3.8% | -2.9% to +10.5% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 166 of 218 graded master and cagey picks kicking off in the 7 days to 2026-12-13 have a Pinnacle close (76%; floor 80%). master: 58 of 75. cagey tier: 108 of 143.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2688 captured recommendations; 2508 graded; 437 distinct fixtures.
cagey: 2151 captured recommendations; 1972 graded; 397 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 368 graded picks with mean CLV -1.97% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-13T12:26:16.344551+00:00. Frozen v27 picks: 857.

**Mean CLV vs Pinnacle close:** -1.97% ± 0.39% (n=368). **Flat-stake profit per bet:** -1.21% ± 4.85% (n=800).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.08% ± 0.39% (n=342) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.64% ± 1.34% (n=59) |
| 1.90-2.10 | -2.28% ± 1.47% (n=43) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.70% ± 0.37% (n=262) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.98% ± 0.44% (n=319) |
| b | -1.47% ± 0.82% (n=36) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.67% ± 0.52% (n=213) |
| underdog | -2.33% ± 0.64% (n=138) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.83% ± 0.46% (n=281) |
| yes | -2.43% ± 0.72% (n=87) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.93% ± 0.39% (n=356) |
| yes | -3.05% ± 2.81% (n=12) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.86% ± 0.42% (n=306) |
| yes | -2.52% ± 0.96% (n=62) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.94% ± 0.41% (n=343) |
| yes | -2.42% ± 1.22% (n=25) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.46% ± 0.69% (n=107) |
| no tag | -1.77% ± 0.47% (n=261) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.61% ± 0.96% (n=61) |
| Q2 | -1.74% ± 0.81% (n=50) |
| Q3 | -2.38% ± 0.77% (n=67) |
| Q4 | -1.41% ± 0.91% (n=64) |
| Q5 most open | -1.60% ± 1.05% (n=64) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.04% ± 0.49% (n=208) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.95% ± 0.72% (n=127) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 275; CLV -2.15% ± 0.50% (n=178); realised profit per bet +3.82% ± 6.67% (n=253). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.70% ± 0.95% (n=51) | +5.15% ± 15.96% (n=71) |
| safe | -2.34% ± 0.59% (n=127) | +3.30% ± 6.90% (n=182) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.49% ± 0.70% (n=64) | +2.68% ± 9.42% (n=105) |
| both agree | -1.93% ± 1.96% (n=14) | +20.11% ± 17.52% (n=22) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | n/a (0) | n/a (0) |
| research too optimistic | -2.36% ± 1.02% (n=26) | -1.49% ± 22.11% (n=32) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (18 of 18 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 52 | 1 | +7.65% | 84.6% | 1.36 |
| previous master (replayed, ratio off) | 54 | 1 | +8.47% | 87.0% | 1.32 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 40 | 90.0% | 72.5% | +10.41% ± 12.19% (n=40) |
| other | 12 | 66.7% | 66.7% | -1.55% ± 42.34% (n=12) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 38 | 84.2% | 68.4% | +5.49% ± 15.34% (n=38) | -1.93% ± 0.83% (n=40) |
| master, same runs | 43 | 83.7% | 72.1% | +5.70% ± 14.64% (n=43) | -1.68% ± 0.67% (n=47) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (57 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 17}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 84 | 57 | 1 | 67.9% | 54.8% | -8.4% | 1.496 |
| v3 (replayed) | 84 | 57 | 1 | 61.9% | 61.9% | -13.5% | 1.530 |

Live minus v3, points (week-resampled 95%): no-loss rate +6.0; strict win rate -7.1; return per bet +5.1.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (84 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 16}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 84 | 57 | 1 | 67.9% | 54.8% | -8.4% | 1.496 |
| C6 (replayed) | 84 | 57 | 1 | 67.9% | 58.3% | -7.0% | 1.491 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0; return per bet -1.4.
(b) No-loss log loss, C6 minus C6S2, on 310 graded eligible bets (week-resampled 95%): -0.0069.

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 207 | 69.1% | -1.3 | -2.0 |
| ah_zero_minus | 88 | 56.8% | +7.7 | +4.3 |
| win | 15 | 46.7% | +12.6 | +9.3 |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 15. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 195 (114 priced by C6S2; gap check changed on 36).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 67 | 54 | 74 | 0 | 20 | 2 | -1.0 |
| C6 (replayed) | 79 | 50 | 66 | 0 | 13 | 3 | -1.3 |

Value-list advisory stakes on 400 picks: C6S2 150.00 units (254 staked), C6 replayed 150.00 units (215 staked); 209 picks staked differently, 35.72 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 119 (closes known for 80). Status: **collecting** (119 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 23 | 2 | 5.0 | -3.0 | -5.1 to -0.9 | -2.0 / -1.0 | collecting |
| GREEN | 20 | 5 | 4.7 | +0.3 | -0.9 to +1.4 | -0.2 / +0.5 | collecting |
| MIXED | 42 | 4 | 9.8 | -5.8 | -9.6 to -2.1 | -1.0 / -4.8 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -3.3 / +1.1 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 13 | 1 | 2.9 | -1.9 | -2.4 to -1.3 | -0.4 / -1.5 | collecting |
| the rest | 106 | 15 | 23.8 | -8.8 | -11.6 to -6.1 | -6.2 / -2.7 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.1 / +0.0 | collecting |
| the rest | 114 | 15 | 25.6 | -10.6 | -12.7 to -8.4 | -6.4 / -4.1 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 9 | 0 | 2.3 | -2.3 | -3.7 to -0.9 | -0.4 / -1.8 | collecting |
| the rest | 110 | 16 | 24.4 | -8.4 | -12.1 to -4.7 | -6.1 / -2.3 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 5 | 1 | 1.0 | +0.0 | -0.3 to +0.4 | +0.4 / -0.4 | collecting |
| the rest | 114 | 15 | 25.7 | -10.7 | -13.3 to -8.1 | -7.0 / -3.7 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 13 | 4 | 3.7 | +0.3 | -1.2 to +1.7 | -0.6 / +0.9 | collecting |
| the rest | 106 | 12 | 23.0 | -11.0 | -11.8 to -10.2 | -6.0 / -5.0 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 16 | 1 | 3.8 | -2.8 | -3.7 to -1.8 | -0.9 / -1.9 | collecting |
| the rest | 103 | 15 | 22.9 | -7.9 | -11.1 to -4.7 | -5.7 / -2.3 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 119 | 16 | 26.7 | -10.7 | -13.0 to -8.4 | -6.6 / -4.1 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 119 | 16 | 26.7 | -10.7 | -13.0 to -8.4 | -6.6 / -4.1 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 24 | 0 | 5.4 | -5.4 | -5.7 to -5.1 | -2.3 / -3.1 | collecting |
| the rest | 95 | 16 | 21.3 | -5.3 | -7.9 to -2.8 | -4.3 / -1.1 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 12 | 3 | 3.2 | -0.2 | -1.6 to +1.1 | -0.6 / +0.4 | collecting |
| the rest | 107 | 13 | 23.5 | -10.5 | -11.4 to -9.6 | -6.0 / -4.5 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 16 | 1 | 3.5 | -2.5 | -2.5 to -2.5 | +0.0 / -2.5 | collecting |
| the rest | 103 | 15 | 23.2 | -8.2 | -13.0 to -3.5 | -6.6 / -1.7 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 10 | 2 | 2.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 109 | 14 | 24.0 | -10.0 | -13.0 to -7.0 | -6.6 / -3.4 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 118 | 16 | 26.5 | -10.5 | -13.0 to -8.1 | -6.6 / -4.0 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 111 | 15 | 25.0 | -10.0 | -13.0 to -7.0 | -6.6 / -3.4 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 118 | 16 | 26.5 | -10.5 | -13.0 to -8.0 | -6.6 / -3.9 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 5 | 3 | 1.5 | +1.5 | +1.5 to +1.5 | +0.0 / +1.5 | collecting |
| the rest | 114 | 13 | 25.2 | -12.2 | -13.0 to -11.5 | -6.6 / -5.6 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 11 | 1 | 2.4 | -1.4 | -1.4 to -1.4 | +0.0 / -1.4 | collecting |
| the rest | 108 | 15 | 24.3 | -9.3 | -13.0 to -5.6 | -6.6 / -2.7 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 14 | 3 | 3.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 105 | 13 | 23.3 | -10.3 | -13.0 to -7.6 | -6.6 / -3.7 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 10 | 2 | 2.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 109 | 14 | 24.2 | -10.2 | -13.0 to -7.4 | -6.6 / -3.6 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 7 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 112 | 16 | 25.4 | -9.4 | -13.0 to -5.8 | -6.6 / -2.8 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 9 | 2 | 2.4 | -0.4 | -0.4 to -0.4 | +0.0 / -0.4 | collecting |
| the rest | 110 | 14 | 24.3 | -10.3 | -13.0 to -7.7 | -6.6 / -3.8 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 17 | 5 | 4.7 | +0.3 | +0.3 to +0.3 | +0.0 / +0.3 | collecting |
| the rest | 102 | 11 | 22.0 | -11.0 | -13.0 to -9.0 | -6.6 / -4.4 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 5 | 2 | 1.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 114 | 14 | 25.2 | -11.2 | -13.0 to -9.4 | -6.6 / -4.6 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 6 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 113 | 16 | 25.4 | -9.4 | -13.0 to -5.9 | -6.6 / -2.9 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 11 | 2 | 2.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 108 | 14 | 24.0 | -10.0 | -13.0 to -7.0 | -6.6 / -3.4 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 11 | 0 | 2.2 | -2.2 | -2.2 to -2.2 | +0.0 / -2.2 | collecting |
| the rest | 108 | 16 | 24.5 | -8.5 | -13.0 to -4.0 | -6.6 / -1.9 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 23 | 2 | 5.0 | -3.0 | -5.1 to -0.9 | -2.0 / -1.0 | collecting |
| the rest | 96 | 14 | 21.7 | -7.7 | -7.9 to -7.5 | -4.5 / -3.2 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| absences against the pick, MIXED (amber) | 15 | 1 | 3.2 | -2.2 | -2.2 to -2.2 | +0.0 / -2.2 | collecting |
| absences for the pick, GREEN | 2 | 1 | 0.7 | +0.3 | +0.3 to +0.3 | +0.0 / +0.3 | collecting |
| absences for the pick, MIXED (amber) | 8 | 1 | 2.0 | -1.0 | -1.0 to -1.0 | +0.0 / -1.0 | collecting |
| absences captured, neither way | 26 | 5 | 6.4 | -1.4 | -1.4 to -1.4 | +0.0 / -1.4 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.6 / +0.1 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 9 | 2 | 2.2 | -0.2 | -0.2 to -0.1 | -0.1 / -0.0 | collecting |
| the rest (or no close) | 110 | 14 | 24.5 | -10.5 | -12.7 to -8.3 | -6.5 / -4.1 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 692; CLV -2.11% ± 0.42% (n=347); realised profit per bet -0.30% ± 4.81% (n=637). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -2.43% ± 6.33% (n=381) | +15.67% ± 45.45% (n=6) | -2.72% ± 6.39% (n=375) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.11% ± 0.42% (n=347) | -0.30% ± 4.81% (n=637) |
| value | -1.97% ± 0.39% (n=368) | -1.21% ± 4.85% (n=800) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.04% ± 0.29% (n=715) | -0.81% ± 3.44% (n=1437) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.17% ± 0.29% (n=663) | -2.56% ± 3.79% (n=1195) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.02% ± 0.31% (n=636) | -1.20% ± 3.96% (n=1178) |
| b | -1.72% ± 0.81% (n=58) | +1.43% ± 9.53% (n=124) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.65% ± 0.68% (n=115) | +1.24% ± 8.67% (n=246) |
| Q2 | -2.08% ± 0.54% (n=129) | +0.37% ± 7.89% (n=264) |
| Q3 | -1.80% ± 0.52% (n=107) | +1.80% ± 7.92% (n=269) |
| Q4 | -1.46% ± 0.57% (n=160) | -2.25% ± 8.16% (n=258) |
| Q5 most open | -2.33% ± 0.85% (n=142) | -4.77% ± 7.21% (n=268) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.99% ± 0.35% (n=541) | -2.77% ± 4.07% (n=1079) |
| yes | -2.16% ± 0.47% (n=174) | +5.09% ± 6.29% (n=358) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.29% (n=692) | -1.03% ± 3.53% (n=1365) |
| yes | -4.53% ± 1.87% (n=23) | +3.41% ± 15.45% (n=72) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.32% (n=595) | -2.01% ± 3.79% (n=1185) |
| yes | -2.48% ± 0.64% (n=120) | +4.84% ± 8.20% (n=252) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.05% ± 0.30% (n=667) | -1.20% ± 3.57% (n=1337) |
| yes | -1.88% ± 0.75% (n=48) | +4.49% ± 12.94% (n=100) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.04% ± 0.29% (n=715) | -0.81% ± 3.44% (n=1437) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.97% ± 0.39% (n=368) | -1.21% ± 4.85% (n=800) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.30% ± 0.49% (n=270) | -2.43% ± 6.33% (n=381) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.18% ± 0.42% (n=336) | -0.95% ± 4.90% (n=616) |
| n/a | -1.97% ± 0.39% (n=368) | -1.21% ± 4.85% (n=800) |
| value | +0.11% ± 3.18% (n=11) | +18.72% ± 23.82% (n=21) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (20 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 20 | 2 | 85.0% | 70.0% | +15.0 pts | +19.7% | -0.1% |
| pooled: rest | 673 | 5 | 74.0% | 72.7% | +1.3 pts (-2.4 to +4.8) | -0.6% (-4.5 to +3.7) | -2.1% (-2.5 to -1.4) |
| cagey tier: main line (fallback) | 18 | 2 | 88.9% | 70.3% | +18.6 pts | +25.1% | -0.7% |
| cagey tier: rest | 619 | 5 | 74.0% | 72.7% | +1.3 pts (-2.5 to +4.9) | -1.0% (-5.9 to +3.7) | -2.1% (-2.6 to -1.4) |
| master: main line (fallback) | 9 | 2 | 77.8% | 68.8% | +9.0 pts | +12.4% | +2.2% |
| master: rest | 244 | 4 | 80.3% | 77.8% | +3.9 pts (-3.0 to +9.2) | +3.5% (-2.4 to +10.5) | -2.3% (-2.6 to -2.0) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 6375 (6375 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.49% ± 2.37% (n=5242); plus lines only: +2.12% ± 1.83% (n=3185).

- balanced: +0.75% ± 2.59% (n=4354)
- low_total: +0.39% ± 7.23% (n=606)
- high_draw: +0.44% ± 3.45% (n=2553)
- even_odds: +0.50% ± 5.52% (n=1043)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 434, pending 45, graded 389, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 13 | 38.5% [28.6%, 62.5%] | 27.3% | 31.0% | 7.7% [0.0%, 16.7%] | 9.0% | 10.5% |
| Q2 | 47 | 25.5% [23.4%, 28.0%] | 31.2% | 33.7% | 0.0% [0.0%, 0.0%] | 10.9% | 12.2% |
| Q3 | 85 | 25.9% [18.4%, 33.7%] | 34.9% | 36.8% | 8.2% [2.9%, 14.7%] | 13.8% | 14.6% |
| Q4 | 137 | 36.5% [28.5%, 42.4%] | 40.5% | 41.3% | 15.3% [9.5%, 22.4%] | 18.3% | 18.3% |
| Q5 most open | 107 | 43.9% [41.8%, 47.0%] | 54.1% | 55.0% | 27.1% [25.2%, 29.2%] | 31.4% | 31.8% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6447 | 0.6478 | +3.128 [-1.003, +6.933] (n=389) |
| 3+ margin | 0.4005 | 0.4029 | +2.330 [-0.639, +5.599] (n=389) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.605% [+2.708, +6.785] (n=3890)
- at the uncorrected fair price: +5.413% [+3.507, +7.773] (n=3890)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
