# v27/v28 price-edge tracking

> **CLOSING COVERAGE LOW**: 123 of 207 graded master and cagey picks kicking off in the 7 days to 2026-12-11 have a Pinnacle close (59%; floor 80%). The collector's per-session coverage is in `closing_odds/coverage_log.jsonl`.

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 319 | -1.9% | -2.3% to -1.5% | 27% | 742 | -0.8% | -5.6% to +4.1% |
| value shortlist | per fixture (a match's picks averaged) | 182 | -1.9% | -2.3% to -1.4% | 19% | 359 | -0.4% | -5.7% to +4.9% |
| cagey tier | per pick | 293 | -2.2% | -2.7% to -1.6% | 27% | 563 | -0.8% | -6.6% to +5.0% |
| cagey tier | per fixture (a match's picks averaged) | 178 | -2.2% | -2.8% to -1.7% | 24% | 309 | -0.3% | -6.0% to +5.4% |
| master (live) | per pick | 155 | -2.2% | -2.7% to -1.6% | 23% | 219 | +3.3% | -4.1% to +10.6% |
| master (live) | per fixture (a match's picks averaged) | 155 | -2.2% | -2.7% to -1.6% | 23% | 219 | +3.3% | -4.1% to +10.6% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 123 of 207 graded master and cagey picks kicking off in the 7 days to 2026-12-11 have a Pinnacle close (59%; floor 80%). master: 42 of 70. cagey tier: 81 of 137.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2382 captured recommendations; 2303 graded; 376 distinct fixtures.
cagey: 1845 captured recommendations; 1708 graded; 336 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 316 graded picks with mean CLV -2.00% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-11T08:15:51.932651+00:00. Frozen v27 picks: 767.

**Mean CLV vs Pinnacle close:** -2.00% ± 0.43% (n=316). **Flat-stake profit per bet:** -0.78% ± 5.07% (n=742).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.14% ± 0.43% (n=290) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.46% ± 1.47% (n=53) |
| 1.90-2.10 | -2.26% ± 1.56% (n=40) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.76% ± 0.41% (n=219) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.02% ± 0.50% (n=267) |
| b | -1.47% ± 0.82% (n=36) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.52% ± 0.58% (n=184) |
| underdog | -2.65% ± 0.71% (n=115) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.50% (n=245) |
| yes | -2.76% ± 0.84% (n=71) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.96% ± 0.44% (n=304) |
| yes | -3.05% ± 2.81% (n=12) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.86% ± 0.46% (n=265) |
| yes | -2.74% ± 1.16% (n=51) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.95% ± 0.45% (n=299) |
| yes | -2.90% ± 1.75% (n=17) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.74% ± 0.79% (n=90) |
| no tag | -1.71% ± 0.51% (n=226) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.85% ± 1.17% (n=49) |
| Q2 | -2.21% ± 0.91% (n=35) |
| Q3 | -2.19% ± 0.80% (n=62) |
| Q4 | -1.33% ± 1.06% (n=55) |
| Q5 most open | -1.53% ± 1.13% (n=53) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.23% ± 0.56% (n=172) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.77% ± 0.78% (n=111) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 241; CLV -2.19% ± 0.55% (n=155); realised profit per bet +3.25% ± 7.31% (n=219). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.48% ± 0.97% (n=45) | +8.41% ± 16.71% (n=62) |
| safe | -2.49% ± 0.67% (n=110) | +1.21% ± 7.79% (n=157) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.63% ± 0.82% (n=49) | +0.67% ± 10.30% (n=92) |
| both agree | -2.44% ± 2.59% (n=10) | +27.71% ± 16.25% (n=18) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.34% ± 1.17% (n=22) | -3.85% ± 23.34% (n=30) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.02% ± 30.74% (n=15) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +6.51% ± 17.74% (n=28) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (11 of 11 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 18 | 1 | +8.01% | 83.3% | 1.38 |
| previous master (replayed, ratio off) | 18 | 1 | +8.01% | 83.3% | 1.38 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 16 | 81.2% | 62.5% | +2.04% ± 25.85% (n=16) |
| other | 2 | 100.0% | 100.0% | +55.78% ± 68.85% (n=2) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 9 | 77.8% | 55.6% | -6.28% ± 35.72% (n=9) | -1.97% ± 1.24% (n=20) |
| master, same runs | 9 | 77.8% | 66.7% | -0.94% ± 37.50% (n=9) | -1.49% ± 0.89% (n=24) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (18 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 10}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 26 | 18 | 1 | 61.5% | 57.7% | -12.2% | 1.522 |
| v3 (replayed) | 26 | 18 | 1 | 61.5% | 61.5% | -12.7% | 1.542 |

Live minus v3, points (week-resampled 95%): no-loss rate +0.0; strict win rate -3.8; return per bet +0.5.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (26 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 9}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 26 | 18 | 1 | 61.5% | 57.7% | -12.2% | 1.522 |
| C6 (replayed) | 26 | 18 | 1 | 61.5% | 57.7% | -12.2% | 1.522 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0; return per bet +0.0.
(b) No-loss log loss, C6 minus C6S2, on 0 graded eligible bets (week-resampled 95%): n/a.

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 0 | n/a | n/a | n/a |
| ah_zero_minus | 0 | n/a | n/a | n/a |
| win | 0 | n/a | n/a | n/a |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 8. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 90 (13 priced by C6S2; gap check changed on 3).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 27 | 37 | 26 | 0 | 2 | 0 | +0.6 |
| C6 (replayed) | 24 | 39 | 27 | 0 | 0 | 0 | +0.6 |

Value-list advisory stakes on 94 picks: C6S2 80.00 units (57 staked), C6 replayed 80.00 units (58 staked); 10 picks staked differently, 2.93 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 85 (closes known for 46). Status: **collecting** (85 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -1.4 / -1.3 | collecting |
| GREEN | 15 | 4 | 3.3 | +0.7 | -0.9 to +2.2 | -1.1 / +1.8 | collecting |
| MIXED | 18 | 1 | 4.4 | -3.4 | -4.7 to -2.1 | -0.5 / -2.9 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -3.1 / +1.0 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 77 | 10 | 16.9 | -6.9 | -11.6 to -2.2 | -6.1 / -0.8 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.7 / +0.5 | collecting |
| the rest | 80 | 10 | 17.5 | -7.5 | -12.7 to -2.2 | -5.4 / -2.0 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 4 | 0 | 1.1 | -1.1 | -1.4 to -0.9 | -0.2 / -0.9 | collecting |
| the rest | 81 | 11 | 17.5 | -6.5 | -12.1 to -0.8 | -5.8 / -0.6 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 5 | 1 | 1.0 | +0.0 | -0.3 to +0.4 | -0.5 / +0.5 | collecting |
| the rest | 80 | 10 | 17.6 | -7.6 | -13.3 to -1.9 | -5.6 / -1.9 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 8 | 1 | 2.2 | -1.2 | -1.2 to -1.1 | -0.4 / -0.8 | collecting |
| the rest | 77 | 10 | 16.4 | -6.4 | -11.8 to -1.1 | -5.7 / -0.7 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 12 | 1 | 2.6 | -1.6 | -1.8 to -1.4 | -0.6 / -1.0 | collecting |
| the rest | 73 | 10 | 16.0 | -6.0 | -11.1 to -0.8 | -5.4 / -0.5 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 85 | 11 | 18.6 | -7.6 | -13.0 to -2.2 | -6.1 / -1.5 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 85 | 11 | 18.6 | -7.6 | -13.0 to -2.2 | -6.1 / -1.5 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 20 | 0 | 4.6 | -4.6 | -5.1 to -4.2 | -1.7 / -2.9 | collecting |
| the rest | 65 | 11 | 14.0 | -3.0 | -7.9 to +2.0 | -4.4 / +1.4 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 6 | 1 | 1.7 | -0.7 | -1.6 to +0.2 | -0.2 / -0.4 | collecting |
| the rest | 79 | 10 | 16.9 | -6.9 | -11.4 to -2.4 | -5.9 / -1.1 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 82 | 11 | 17.9 | -6.9 | -13.0 to -0.8 | -6.1 / -0.8 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 83 | 11 | 18.0 | -7.0 | -13.0 to -1.1 | -6.1 / -1.0 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 85 | 11 | 18.6 | -7.6 | -13.0 to -2.2 | -6.1 / -1.5 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 83 | 11 | 18.1 | -7.1 | -13.0 to -1.3 | -6.1 / -1.0 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 85 | 11 | 18.6 | -7.6 | -13.0 to -2.2 | -6.1 / -1.5 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 2 | 1 | 0.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 83 | 10 | 18.0 | -8.0 | -13.0 to -3.1 | -6.1 / -1.9 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 6 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 79 | 11 | 17.3 | -6.3 | -13.0 to +0.4 | -6.1 / -0.2 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 8 | 2 | 2.0 | -0.0 | -0.0 to -0.0 | +0.0 / -0.0 | collecting |
| the rest | 77 | 9 | 16.5 | -7.5 | -13.0 to -2.1 | -6.1 / -1.4 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 2 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| the rest | 83 | 10 | 18.0 | -8.0 | -13.0 to -3.0 | -6.1 / -1.9 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 3 | 0 | 0.6 | -0.6 | -0.6 to -0.6 | +0.0 / -0.6 | collecting |
| the rest | 82 | 11 | 18.0 | -7.0 | -13.0 to -1.0 | -6.1 / -0.9 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 4 | 0 | 1.2 | -1.2 | -1.2 to -1.2 | +0.0 / -1.2 | collecting |
| the rest | 81 | 11 | 17.4 | -6.4 | -13.0 to +0.2 | -6.1 / -0.3 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 6 | 2 | 1.4 | +0.6 | +0.6 to +0.6 | +0.0 / +0.6 | collecting |
| the rest | 79 | 9 | 17.1 | -8.1 | -13.0 to -3.3 | -6.1 / -2.0 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 3 | 1 | 0.9 | +0.1 | +0.1 to +0.1 | +0.0 / +0.1 | collecting |
| the rest | 82 | 10 | 17.7 | -7.7 | -13.0 to -2.4 | -6.1 / -1.6 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 4 | 0 | 0.9 | -0.9 | -0.9 to -0.9 | +0.0 / -0.9 | collecting |
| the rest | 81 | 11 | 17.6 | -6.6 | -13.0 to -0.3 | -6.1 / -0.6 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| the rest | 82 | 10 | 17.8 | -7.8 | -13.0 to -2.7 | -6.1 / -1.7 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 82 | 11 | 17.8 | -6.8 | -13.0 to -0.7 | -6.1 / -0.7 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -1.4 / -1.3 | collecting |
| the rest | 67 | 10 | 14.8 | -4.8 | -7.9 to -1.8 | -4.6 / -0.2 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences against the pick, MIXED (amber) | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| absences for the pick, GREEN | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences for the pick, MIXED (amber) | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| absences captured, neither way | 13 | 3 | 3.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.1 / -0.4 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 7 | 1 | 1.6 | -0.6 | -0.9 to -0.2 | -0.1 / -0.4 | collecting |
| the rest (or no close) | 78 | 10 | 17.0 | -7.0 | -12.7 to -1.3 | -6.0 / -1.0 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 604; CLV -2.16% ± 0.48% (n=294); realised profit per bet -0.82% ± 5.14% (n=563). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.88% ± 7.13% (n=307) | +15.67% ± 45.45% (n=6) | -4.27% ± 7.22% (n=301) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.16% ± 0.48% (n=294) | -0.82% ± 5.14% (n=563) |
| value | -2.00% ± 0.43% (n=316) | -0.78% ± 5.07% (n=742) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.08% ± 0.32% (n=610) | -0.79% ± 3.64% (n=1305) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.23% ± 0.33% (n=558) | -2.76% ± 4.06% (n=1063) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.07% ± 0.36% (n=531) | -1.21% ± 4.26% (n=1047) |
| b | -1.72% ± 0.81% (n=58) | +1.24% ± 9.60% (n=123) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.91% ± 0.82% (n=93) | +0.83% ± 9.31% (n=225) |
| Q2 | -2.29% ± 0.56% (n=103) | +3.92% ± 8.23% (n=237) |
| Q3 | -1.89% ± 0.58% (n=90) | +2.75% ± 8.42% (n=241) |
| Q4 | -1.31% ± 0.64% (n=144) | -3.47% ± 8.45% (n=236) |
| Q5 most open | -2.34% ± 0.95% (n=118) | -7.73% ± 7.82% (n=234) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.96% ± 0.38% (n=468) | -2.85% ± 4.28% (n=982) |
| yes | -2.46% ± 0.55% (n=142) | +5.46% ± 6.76% (n=323) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.98% ± 0.32% (n=587) | -1.04% ± 3.74% (n=1233) |
| yes | -4.53% ± 1.87% (n=23) | +3.41% ± 15.45% (n=72) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.35% (n=513) | -1.85% ± 3.98% (n=1077) |
| yes | -2.76% ± 0.78% (n=97) | +4.21% ± 8.88% (n=228) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.07% ± 0.33% (n=578) | -0.97% ± 3.75% (n=1219) |
| yes | -2.17% ± 1.10% (n=32) | +1.77% ± 14.97% (n=86) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.08% ± 0.32% (n=610) | -0.79% ± 3.64% (n=1305) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.00% ± 0.43% (n=316) | -0.78% ± 5.07% (n=742) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.41% ± 0.57% (n=217) | -3.88% ± 7.13% (n=307) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.24% ± 0.48% (n=283) | -1.57% ± 5.25% (n=542) |
| n/a | -2.00% ± 0.43% (n=316) | -0.78% ± 5.07% (n=742) |
| value | +0.11% ± 3.18% (n=11) | +18.72% ± 23.82% (n=21) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (17 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 17 | 2 | 88.2% | 70.1% | +18.1 pts | +24.5% | +0.3% |
| pooled: rest | 602 | 5 | 73.6% | 72.8% | +0.8 pts (-2.9 to +4.8) | -1.1% (-4.9 to +3.6) | -2.1% (-2.6 to -1.2) |
| cagey tier: main line (fallback) | 15 | 2 | 93.3% | 70.5% | +22.8 pts | +31.7% | -0.3% |
| cagey tier: rest | 548 | 5 | 73.5% | 72.8% | +0.7 pts (-2.6 to +4.8) | -1.7% (-7.1 to +3.7) | -2.1% (-2.7 to -1.1) |
| master: main line (fallback) | 8 | 2 | 87.5% | 69.2% | +18.3 pts | +26.4% | +2.1% |
| master: rest | 211 | 4 | 79.1% | 78.1% | +2.5 pts (-5.5 to +8.3) | +2.4% (-2.7 to +10.4) | -2.4% (-2.6 to -2.1) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 5860 (5860 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.54% ± 2.51% (n=4622); plus lines only: +2.58% ± 1.95% (n=2795).

- balanced: +0.91% ± 2.75% (n=3832)
- low_total: +0.39% ± 7.23% (n=606)
- high_draw: +0.45% ± 3.71% (n=2166)
- even_odds: +1.18% ± 6.25% (n=837)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 428, pending 88, graded 340, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 13 | 38.5% [28.6%, 62.5%] | 27.3% | 31.0% | 7.7% [0.0%, 16.7%] | 9.0% | 10.5% |
| Q2 | 39 | 28.2% [25.0%, 36.8%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 72 | 23.6% [14.0%, 31.6%] | 34.9% | 36.8% | 8.3% [1.7%, 15.8%] | 13.8% | 14.6% |
| Q4 | 123 | 36.6% [28.1%, 43.1%] | 40.5% | 41.4% | 13.8% [9.5%, 20.0%] | 18.3% | 18.3% |
| Q5 most open | 93 | 43.0% [37.7%, 46.7%] | 54.0% | 54.9% | 25.8% [17.9%, 29.2%] | 31.3% | 31.8% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6441 | 0.6468 | +2.659 [-4.815, +6.933] (n=340) |
| 3+ margin | 0.3919 | 0.3941 | +2.118 [-2.304, +5.805] (n=340) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.927% [+2.890, +7.458] (n=3400)
- at the uncorrected fair price: +5.741% [+3.507, +8.248] (n=3400)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
