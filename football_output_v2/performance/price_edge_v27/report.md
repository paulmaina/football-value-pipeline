# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 415 | -1.8% | -2.1% to -1.4% | 27% | 841 | -1.4% | -6.0% to +3.2% |
| value shortlist | per fixture (a match's picks averaged) | 248 | -1.7% | -2.1% to -1.3% | 19% | 426 | -0.8% | -5.8% to +4.1% |
| cagey tier | per pick | 388 | -2.0% | -2.4% to -1.5% | 27% | 677 | -0.2% | -5.6% to +5.2% |
| cagey tier | per fixture (a match's picks averaged) | 245 | -2.0% | -2.4% to -1.5% | 24% | 386 | +0.9% | -4.3% to +6.1% |
| master (live) | per pick | 194 | -2.0% | -2.5% to -1.5% | 22% | 268 | +3.5% | -3.0% to +10.0% |
| master (live) | per fixture (a match's picks averaged) | 194 | -2.0% | -2.5% to -1.5% | 22% | 268 | +3.5% | -3.0% to +10.0% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 213 of 215 graded master and cagey picks kicking off in the 7 days to 2026-12-13 have a Pinnacle close (99%; floor 80%). master: 69 of 70. cagey tier: 144 of 145.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2699 captured recommendations; 2632 graded; 443 distinct fixtures.
cagey: 2162 captured recommendations; 2096 graded; 403 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 412 graded picks with mean CLV -1.88% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-13T23:01:20.864597+00:00. Frozen v27 picks: 868.

**Mean CLV vs Pinnacle close:** -1.88% ± 0.36% (n=412). **Flat-stake profit per bet:** -1.37% ± 4.73% (n=841).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.97% ± 0.36% (n=386) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.64% ± 1.26% (n=63) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.58% ± 0.35% (n=297) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.88% ± 0.40% (n=362) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.59% ± 0.49% (n=237) |
| underdog | -2.21% ± 0.58% (n=158) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.77% ± 0.42% (n=315) |
| yes | -2.22% ± 0.66% (n=97) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.85% ± 0.37% (n=396) |
| yes | -2.67% ± 2.11% (n=16) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.40% (n=340) |
| yes | -2.32% ± 0.84% (n=72) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.85% ± 0.38% (n=385) |
| yes | -2.26% ± 1.16% (n=27) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.27% ± 0.62% (n=122) |
| no tag | -1.71% ± 0.44% (n=290) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.40% ± 0.84% (n=71) |
| Q2 | -1.75% ± 0.76% (n=56) |
| Q3 | -2.09% ± 0.70% (n=78) |
| Q4 | -1.42% ± 0.83% (n=75) |
| Q5 most open | -1.58% ± 1.01% (n=70) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.91% ± 0.45% (n=237) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.90% ± 0.67% (n=142) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 281; CLV -2.03% ± 0.47% (n=194); realised profit per bet +3.49% ± 6.53% (n=268). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.55% ± 0.91% (n=55) | +5.28% ± 15.76% (n=74) |
| safe | -2.22% ± 0.55% (n=139) | +2.80% ± 6.76% (n=194) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.09% ± 0.66% (n=75) | +0.79% ± 9.54% (n=114) |
| both agree | -1.79% ± 1.62% (n=17) | +21.26% ± 14.85% (n=26) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -5.11% (n=1) | +20.37% (n=1) |
| research too optimistic | -2.43% ± 0.99% (n=27) | -0.54% ± 21.51% (n=33) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (19 of 19 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 67 | 1 | +5.47% | 82.1% | 1.35 |
| previous master (replayed, ratio off) | 71 | 1 | +8.05% | 85.9% | 1.32 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 51 | 88.2% | 74.5% | +9.02% ± 11.47% (n=51) |
| other | 16 | 62.5% | 62.5% | -5.85% ± 38.13% (n=16) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 49 | 79.6% | 67.3% | -0.05% ± 14.71% (n=49) | -1.67% ± 0.75% (n=52) |
| master, same runs | 58 | 81.0% | 72.4% | +3.69% ± 13.55% (n=58) | -1.42% ± 0.60% (n=63) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (85 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 18}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 125 | 85 | 1 | 68.0% | 56.0% | -7.1% | 1.494 |
| v3 (replayed) | 125 | 85 | 1 | 62.4% | 62.4% | -11.6% | 1.516 |

Live minus v3, points (week-resampled 95%): no-loss rate +5.6; strict win rate -6.4; return per bet +4.4.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (125 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 17}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 125 | 85 | 1 | 68.0% | 56.0% | -7.1% | 1.494 |
| C6 (replayed) | 125 | 85 | 1 | 68.0% | 59.2% | -5.7% | 1.494 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0; return per bet -1.5.
(b) No-loss log loss, C6 minus C6S2, on 603 graded eligible bets (week-resampled 95%): -0.0139.

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 399 | 69.7% | -0.8 | -1.3 |
| ah_zero_minus | 176 | 52.8% | +8.7 | +4.5 |
| win | 28 | 50.0% | +7.9 | +4.0 |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 16. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 201 (120 priced by C6S2; gap check changed on 38).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 69 | 56 | 76 | 0 | 21 | 2 | -1.1 |
| C6 (replayed) | 83 | 50 | 68 | 0 | 13 | 3 | -1.5 |

Value-list advisory stakes on 411 picks: C6S2 160.00 units (262 staked), C6 replayed 160.00 units (220 staked); 217 picks staked differently, 44.27 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 134 (closes known for 94). Status: **collecting** (134 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 28 | 3 | 6.1 | -3.1 | -5.1 to -1.2 | -2.7 / -0.4 | collecting |
| GREEN | 23 | 5 | 5.2 | -0.2 | -0.9 to +0.5 | -0.4 / +0.3 | collecting |
| MIXED | 49 | 7 | 11.4 | -4.4 | -6.8 to -2.1 | -1.0 / -3.4 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -1.9 / -0.3 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 18 | 3 | 4.2 | -1.2 | -1.3 to -1.0 | -0.7 / -0.5 | collecting |
| the rest | 116 | 17 | 25.7 | -8.7 | -11.6 to -5.8 | -5.4 / -3.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 6 | 1 | 1.3 | -0.3 | -0.3 to -0.2 | -0.1 / -0.2 | collecting |
| the rest | 128 | 19 | 28.6 | -9.6 | -12.7 to -6.4 | -6.0 / -3.6 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 14 | 2 | 3.7 | -1.7 | -2.5 to -0.9 | -0.4 / -1.3 | collecting |
| the rest | 120 | 18 | 26.2 | -8.2 | -12.1 to -4.2 | -5.7 / -2.5 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 6 | 1 | 1.2 | -0.2 | -0.7 to +0.4 | +0.2 / -0.3 | collecting |
| the rest | 128 | 19 | 28.7 | -9.7 | -13.3 to -6.1 | -6.3 / -3.4 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 17 | 7 | 4.6 | +2.4 | -1.2 to +6.0 | -0.6 / +3.0 | collecting |
| the rest | 117 | 13 | 25.3 | -12.3 | -12.8 to -11.8 | -5.5 / -6.8 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 18 | 1 | 4.1 | -3.1 | -4.4 to -1.8 | -0.9 / -2.2 | collecting |
| the rest | 116 | 19 | 25.8 | -6.8 | -11.1 to -2.4 | -5.2 / -1.6 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 134 | 20 | 29.9 | -9.9 | -13.0 to -6.8 | -6.1 / -3.8 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 134 | 20 | 29.9 | -9.9 | -13.0 to -6.8 | -6.1 / -3.8 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 27 | 2 | 6.0 | -4.0 | -5.1 to -2.9 | -2.7 / -1.3 | collecting |
| the rest | 107 | 18 | 23.9 | -5.9 | -7.9 to -3.8 | -3.3 / -2.5 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 12 | 3 | 3.2 | -0.2 | -1.6 to +1.1 | -0.8 / +0.6 | collecting |
| the rest | 122 | 17 | 26.6 | -9.6 | -11.4 to -7.9 | -5.3 / -4.4 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 21 | 4 | 4.6 | -0.6 | -0.6 to -0.6 | +0.0 / -0.6 | collecting |
| the rest | 113 | 16 | 25.3 | -9.3 | -13.0 to -5.6 | -6.1 / -3.2 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 14 | 2 | 3.7 | -1.7 | -1.7 to -1.7 | +0.0 / -1.7 | collecting |
| the rest | 120 | 18 | 26.2 | -8.2 | -13.0 to -3.4 | -6.1 / -2.1 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 133 | 20 | 29.7 | -9.7 | -13.0 to -6.4 | -6.1 / -3.6 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 126 | 19 | 28.1 | -9.1 | -13.0 to -5.3 | -6.1 / -3.0 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 133 | 20 | 29.6 | -9.6 | -13.0 to -6.3 | -6.1 / -3.6 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 5 | 3 | 1.5 | +1.5 | +1.5 to +1.5 | +0.0 / +1.5 | collecting |
| the rest | 129 | 17 | 28.4 | -11.4 | -13.0 to -9.8 | -6.1 / -5.3 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 15 | 3 | 3.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 119 | 17 | 26.5 | -9.5 | -13.0 to -6.1 | -6.1 / -3.4 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 15 | 4 | 3.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| the rest | 119 | 16 | 26.2 | -10.2 | -13.0 to -7.5 | -6.1 / -4.2 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 12 | 2 | 3.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 122 | 18 | 26.6 | -8.6 | -13.0 to -4.2 | -6.1 / -2.5 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 10 | 2 | 1.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| the rest | 124 | 18 | 28.0 | -10.0 | -13.0 to -7.1 | -6.1 / -3.9 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 10 | 2 | 2.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 124 | 18 | 27.3 | -9.3 | -13.0 to -5.7 | -6.1 / -3.2 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 21 | 8 | 5.4 | +2.6 | +2.6 to +2.6 | +0.0 / +2.6 | collecting |
| the rest | 113 | 12 | 24.4 | -12.4 | -13.0 to -11.9 | -6.1 / -6.3 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 5 | 2 | 1.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 129 | 18 | 28.4 | -10.4 | -13.0 to -7.7 | -6.1 / -4.3 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 9 | 2 | 1.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| the rest | 125 | 18 | 28.1 | -10.1 | -13.0 to -7.3 | -6.1 / -4.0 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 13 | 2 | 3.1 | -1.1 | -1.1 to -1.1 | +0.0 / -1.1 | collecting |
| the rest | 121 | 18 | 26.7 | -8.7 | -13.0 to -4.5 | -6.1 / -2.7 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 13 | 1 | 2.6 | -1.6 | -1.6 to -1.6 | +0.0 / -1.6 | collecting |
| the rest | 121 | 19 | 27.3 | -8.3 | -13.0 to -3.6 | -6.1 / -2.2 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 28 | 3 | 6.1 | -3.1 | -5.1 to -1.2 | -2.7 / -0.4 | collecting |
| the rest | 106 | 17 | 23.7 | -6.7 | -7.9 to -5.6 | -3.3 / -3.4 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 4 | 1 | 0.9 | +0.1 | +0.1 to +0.1 | +0.0 / +0.1 | collecting |
| absences against the pick, MIXED (amber) | 17 | 3 | 3.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| absences for the pick, GREEN | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 11 | 1 | 2.9 | -1.9 | -1.9 to -1.9 | +0.0 / -1.9 | collecting |
| absences captured, neither way | 32 | 6 | 7.5 | -1.5 | -1.5 to -1.5 | +0.0 / -1.5 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 11 | 2 | 2.5 | -0.5 | -0.8 to -0.2 | -0.3 / -0.2 | collecting |
| the rest (or no close) | 123 | 18 | 27.4 | -9.4 | -12.7 to -6.0 | -5.8 / -3.6 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 703; CLV -1.98% ± 0.39% (n=390); realised profit per bet -0.22% ± 4.69% (n=677). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -2.10% ± 6.07% (n=421) | +18.91% ± 33.52% (n=8) | -2.50% ± 6.15% (n=413) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.98% ± 0.39% (n=390) | -0.22% ± 4.69% (n=677) |
| value | -1.88% ± 0.36% (n=412) | -1.37% ± 4.73% (n=841) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.93% ± 0.26% (n=802) | -0.86% ± 3.35% (n=1518) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.03% ± 0.27% (n=750) | -2.51% ± 3.68% (n=1276) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.91% ± 0.29% (n=721) | -1.08% ± 3.83% (n=1257) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.44% ± 0.59% (n=134) | +3.47% ± 8.18% (n=264) |
| Q2 | -2.07% ± 0.48% (n=148) | +0.60% ± 7.75% (n=279) |
| Q3 | -1.66% ± 0.53% (n=122) | +2.19% ± 7.63% (n=287) |
| Q4 | -1.38% ± 0.52% (n=182) | -4.49% ± 8.08% (n=274) |
| Q5 most open | -2.16% ± 0.81% (n=154) | -5.67% ± 7.10% (n=282) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.91% ± 0.32% (n=608) | -2.77% ± 3.97% (n=1142) |
| yes | -1.99% ± 0.44% (n=194) | +4.95% ± 6.11% (n=376) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.85% ± 0.27% (n=771) | -1.23% ± 3.45% (n=1438) |
| yes | -3.75% ± 1.46% (n=31) | +5.88% ± 14.00% (n=80) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.85% ± 0.30% (n=662) | -2.58% ± 3.72% (n=1246) |
| yes | -2.30% ± 0.56% (n=140) | +7.00% ± 7.69% (n=272) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.94% ± 0.28% (n=750) | -1.31% ± 3.48% (n=1414) |
| yes | -1.75% ± 0.71% (n=52) | +5.22% ± 12.46% (n=104) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.93% ± 0.26% (n=802) | -0.86% ± 3.35% (n=1518) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.88% ± 0.36% (n=412) | -1.37% ± 4.73% (n=841) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.11% ± 0.44% (n=313) | -2.10% ± 6.07% (n=421) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.04% ± 0.39% (n=377) | -0.92% ± 4.79% (n=654) |
| n/a | -1.88% ± 0.36% (n=412) | -1.37% ± 4.73% (n=841) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (23 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 23 | 2 | 73.9% | 69.3% | +4.6 pts | +4.1% | -0.5% |
| pooled: rest | 712 | 5 | 74.2% | 72.8% | +1.4 pts (-2.4 to +4.8) | -0.0% (-4.5 to +4.0) | -2.0% (-2.5 to -1.3) |
| cagey tier: main line (fallback) | 21 | 2 | 76.2% | 69.5% | +6.7 pts | +7.2% | -1.0% |
| cagey tier: rest | 656 | 5 | 74.1% | 72.7% | +1.4 pts (-2.5 to +4.7) | -0.5% (-5.9 to +4.1) | -2.0% (-2.6 to -1.3) |
| master: main line (fallback) | 9 | 2 | 77.8% | 68.8% | +9.0 pts | +12.4% | +2.2% |
| master: rest | 259 | 4 | 79.9% | 77.9% | +3.3 pts (-3.3 to +7.5) | +3.2% (-2.4 to +9.1) | -2.1% (-2.6 to -1.7) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 6390 (6390 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.59% ± 2.29% (n=5651); plus lines only: +2.25% ± 1.76% (n=3439).

- balanced: +0.98% ± 2.53% (n=4623)
- low_total: +0.88% ± 6.75% (n=722)
- high_draw: +0.51% ± 3.29% (n=2841)
- even_odds: +0.76% ± 5.47% (n=1104)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 434, pending 17, graded 417, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 17 | 35.3% [26.3%, 50.0%] | 27.2% | 30.8% | 5.9% [0.0%, 15.0%] | 8.9% | 10.3% |
| Q2 | 49 | 24.5% [20.8%, 28.0%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 90 | 26.7% [18.4%, 34.4%] | 34.9% | 36.8% | 8.9% [3.4%, 14.7%] | 13.7% | 14.5% |
| Q4 | 146 | 37.0% [29.2%, 42.4%] | 40.4% | 41.3% | 16.4% [9.5%, 24.1%] | 18.3% | 18.3% |
| Q5 most open | 115 | 43.5% [41.4%, 46.6%] | 54.4% | 55.2% | 27.0% [25.2%, 29.2%] | 31.6% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6445 | 0.6480 | +3.472 [+0.289, +6.952] (n=417) |
| 3+ margin | 0.4053 | 0.4076 | +2.298 [-0.402, +5.446] (n=417) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.576% [+2.890, +6.708] (n=4170)
- at the uncorrected fair price: +5.400% [+3.705, +7.664] (n=4170)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
