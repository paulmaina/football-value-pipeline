# v27/v28 price-edge tracking

> **CLOSING COVERAGE LOW**: 102 of 202 graded master and cagey picks kicking off in the 7 days to 2026-12-09 have a Pinnacle close (50%; floor 80%). The collector's per-session coverage is in `closing_odds/coverage_log.jsonl`.

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 297 | -1.9% | -2.3% to -1.5% | 29% | 729 | -0.2% | -5.1% to +4.7% |
| value shortlist | per fixture (a match's picks averaged) | 167 | -1.9% | -2.4% to -1.3% | 20% | 350 | +0.4% | -5.0% to +5.7% |
| cagey tier | per pick | 256 | -2.1% | -2.7% to -1.5% | 28% | 551 | -0.3% | -6.2% to +5.6% |
| cagey tier | per fixture (a match's picks averaged) | 154 | -2.2% | -2.8% to -1.6% | 24% | 300 | +0.0% | -5.8% to +5.8% |
| master (live) | per pick | 133 | -2.3% | -2.9% to -1.6% | 24% | 210 | +3.4% | -4.0% to +10.9% |
| master (live) | per fixture (a match's picks averaged) | 133 | -2.3% | -2.9% to -1.6% | 24% | 210 | +3.4% | -4.0% to +10.9% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 102 of 202 graded master and cagey picks kicking off in the 7 days to 2026-12-09 have a Pinnacle close (50%; floor 80%). master: 33 of 67. cagey tier: 69 of 135.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2329 captured recommendations; 2269 graded; 367 distinct fixtures.
cagey: 1741 captured recommendations; 1674 graded; 321 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 294 graded picks with mean CLV -2.01% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-09T19:30:34.662467+00:00. Frozen v27 picks: 754.

**Mean CLV vs Pinnacle close:** -2.01% ± 0.46% (n=294). **Flat-stake profit per bet:** -0.18% ± 5.11% (n=729).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.16% ± 0.46% (n=268) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.53% ± 1.53% (n=51) |
| 1.90-2.10 | -2.13% ± 1.65% (n=37) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.77% ± 0.44% (n=202) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.03% ± 0.54% (n=245) |
| b | -1.47% ± 0.82% (n=36) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.49% ± 0.61% (n=173) |
| underdog | -2.75% ± 0.78% (n=104) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.52% (n=231) |
| yes | -2.88% ± 0.93% (n=63) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.97% ± 0.47% (n=282) |
| yes | -3.05% ± 2.81% (n=12) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.85% ± 0.50% (n=245) |
| yes | -2.82% ± 1.20% (n=49) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.95% ± 0.48% (n=278) |
| yes | -3.05% ± 1.83% (n=16) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.83% ± 0.86% (n=82) |
| no tag | -1.70% ± 0.54% (n=212) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.94% ± 1.22% (n=47) |
| Q2 | -2.14% ± 0.99% (n=32) |
| Q3 | -2.21% ± 0.87% (n=54) |
| Q4 | -1.33% ± 1.16% (n=50) |
| Q5 most open | -1.52% ± 1.22% (n=49) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.28% ± 0.61% (n=157) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.75% ± 0.83% (n=104) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 229; CLV -2.28% ± 0.63% (n=133); realised profit per bet +3.43% ± 7.47% (n=210). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.19% ± 0.99% (n=40) | +7.93% ± 16.96% (n=61) |
| safe | -2.76% ± 0.77% (n=93) | +1.59% ± 7.94% (n=149) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.63% ± 0.82% (n=49) | +0.67% ± 10.30% (n=92) |
| both agree | -2.44% ± 2.59% (n=10) | +27.71% ± 16.25% (n=18) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.34% ± 1.17% (n=22) | -3.85% ± 23.34% (n=30) |
| research too optimistic; unvalidated view | -3.96% ± 4.96% (n=10) | -15.35% ± 36.29% (n=12) |
| unvalidated view | -1.51% ± 1.61% (n=20) | +13.61% ± 17.45% (n=22) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (6 of 6 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 9 | 1 | +16.97% | 88.9% | 1.43 |
| previous master (replayed, ratio off) | 9 | 1 | +16.97% | 88.9% | 1.43 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 7 | 85.7% | 57.1% | +5.88% ± 37.30% (n=7) |
| other | 2 | 100.0% | 100.0% | +55.78% ± 68.85% (n=2) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 0 | — | — | n/a (0) | +0.50% ± 1.55% (n=2) |
| master, same runs | 0 | — | — | n/a (0) | +0.17% ± 0.91% (n=2) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (9 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 5}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 13 | 9 | 1 | 76.9% | 69.2% | 10.2% | 1.532 |
| v3 (replayed) | 13 | 9 | 1 | 76.9% | 76.9% | 10.1% | 1.505 |

Live minus v3, points (week-resampled 95%): no-loss rate +0.0; strict win rate -7.7; return per bet +0.0.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (13 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 4}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 13 | 9 | 1 | 76.9% | 69.2% | 10.2% | 1.532 |
| C6 (replayed) | 13 | 9 | 1 | 76.9% | 69.2% | 10.2% | 1.532 |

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

Runs recorded under the research view: 3. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 33 (0 priced by C6S2; gap check changed on 0).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 10 | 11 | 12 | 0 | 0 | 0 | -2.0 |
| C6 (replayed) | 10 | 11 | 12 | 0 | 0 | 0 | -2.0 |

Value-list advisory stakes on 41 picks: C6S2 30.00 units (29 staked), C6 replayed 30.00 units (29 staked); 0 picks staked differently, 0.00 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 76 (closes known for 37). Status: **collecting** (76 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -1.1 / -1.7 | collecting |
| GREEN | 12 | 2 | 2.7 | -0.7 | -0.9 to -0.6 | -1.1 / +0.4 | collecting |
| MIXED | 13 | 1 | 3.3 | -2.3 | -2.6 to -2.1 | -0.5 / -1.9 | collecting |
| No flags | 33 | 5 | 6.9 | -1.9 | -4.9 to +1.2 | -2.5 / +0.7 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.2 / -0.9 | collecting |
| the rest | 68 | 8 | 15.0 | -7.0 | -11.6 to -2.3 | -5.4 / -1.6 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.7 / +0.5 | collecting |
| the rest | 71 | 8 | 15.5 | -7.5 | -12.7 to -2.3 | -4.5 / -3.1 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 4 | 0 | 1.1 | -1.1 | -1.4 to -0.9 | -0.2 / -0.9 | collecting |
| the rest | 72 | 9 | 15.5 | -6.5 | -12.1 to -1.0 | -4.9 / -1.6 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 4 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | -0.5 / +0.6 | collecting |
| the rest | 72 | 8 | 15.8 | -7.8 | -13.3 to -2.3 | -4.7 / -3.1 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 6 | 1 | 1.7 | -0.7 | -1.2 to -0.2 | -0.2 / -0.5 | collecting |
| the rest | 70 | 8 | 15.0 | -7.0 | -11.8 to -2.1 | -4.9 / -2.0 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 12 | 1 | 2.6 | -1.6 | -1.8 to -1.4 | -0.6 / -1.0 | collecting |
| the rest | 64 | 8 | 14.0 | -6.0 | -11.1 to -1.0 | -4.5 / -1.5 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 76 | 9 | 16.7 | -7.7 | -13.0 to -2.3 | -5.1 / -2.5 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 76 | 9 | 16.7 | -7.7 | -13.0 to -2.3 | -5.1 / -2.5 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 17 | 0 | 4.0 | -4.0 | -5.1 to -2.9 | -1.6 / -2.4 | collecting |
| the rest | 59 | 9 | 12.7 | -3.7 | -7.9 to +0.5 | -3.6 / -0.1 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 5 | 1 | 1.4 | -0.4 | -1.6 to +0.7 | -0.2 / -0.2 | collecting |
| the rest | 71 | 8 | 15.2 | -7.2 | -11.4 to -3.1 | -4.9 / -2.3 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 75 | 9 | 16.4 | -7.4 | -13.0 to -1.8 | -5.1 / -2.2 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 75 | 9 | 16.4 | -7.4 | -13.0 to -1.8 | -5.1 / -2.2 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 76 | 9 | 16.7 | -7.7 | -13.0 to -2.3 | -5.1 / -2.5 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 74 | 9 | 16.2 | -7.2 | -13.0 to -1.4 | -5.1 / -2.1 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 76 | 9 | 16.7 | -7.7 | -13.0 to -2.3 | -5.1 / -2.5 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 2 | 1 | 0.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 74 | 8 | 16.1 | -8.1 | -13.0 to -3.2 | -5.1 / -3.0 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 3 | 0 | 0.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 73 | 9 | 16.0 | -7.0 | -13.0 to -1.0 | -5.1 / -1.8 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 4 | 0 | 1.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 72 | 9 | 15.4 | -6.4 | -13.0 to +0.2 | -5.1 / -1.2 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 1 | 1 | 0.4 | +0.6 | +0.6 to +0.6 | +0.0 / +0.6 | collecting |
| the rest | 75 | 8 | 16.3 | -8.3 | -13.0 to -3.6 | -5.1 / -3.2 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 74 | 9 | 16.2 | -7.2 | -13.0 to -1.4 | -5.1 / -2.1 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 3 | 0 | 1.0 | -1.0 | -1.0 to -1.0 | +0.0 / -1.0 | collecting |
| the rest | 73 | 9 | 15.6 | -6.6 | -13.0 to -0.3 | -5.1 / -1.5 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 3 | 1 | 0.9 | +0.1 | +0.1 to +0.1 | +0.0 / +0.1 | collecting |
| the rest | 73 | 8 | 15.8 | -7.8 | -13.0 to -2.6 | -5.1 / -2.6 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 2 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| the rest | 74 | 8 | 16.0 | -8.0 | -13.0 to -3.1 | -5.1 / -2.9 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 2 | 0 | 0.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 74 | 9 | 16.1 | -7.1 | -13.0 to -1.3 | -5.1 / -2.0 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 1 | 1 | 0.4 | +0.6 | +0.6 to +0.6 | +0.0 / +0.6 | collecting |
| the rest | 75 | 8 | 16.3 | -8.3 | -13.0 to -3.6 | -5.1 / -3.2 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 2 | 0 | 0.6 | -0.6 | -0.6 to -0.6 | +0.0 / -0.6 | collecting |
| the rest | 74 | 9 | 16.1 | -7.1 | -13.0 to -1.2 | -5.1 / -1.9 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -1.1 / -1.7 | collecting |
| the rest | 58 | 8 | 12.9 | -4.9 | -7.9 to -1.9 | -4.1 / -0.8 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences against the pick, MIXED (amber) | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| absences for the pick, GREEN | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences for the pick, MIXED (amber) | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| absences captured, neither way | 7 | 1 | 2.0 | -1.0 | -1.0 to -1.0 | +0.0 / -1.0 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -5.1 / -1.3 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 7 | 1 | 1.6 | -0.6 | -0.9 to -0.2 | -0.1 / -0.4 | collecting |
| the rest (or no close) | 69 | 8 | 15.1 | -7.1 | -12.7 to -1.5 | -5.0 / -2.1 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 582; CLV -2.11% ± 0.51% (n=257); realised profit per bet -0.33% ± 5.18% (n=551). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.09% ± 7.25% (n=295) | +15.67% ± 45.45% (n=6) | -3.48% ± 7.34% (n=289) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.11% ± 0.51% (n=257) | -0.33% ± 5.18% (n=551) |
| value | -2.01% ± 0.46% (n=294) | -0.18% ± 5.11% (n=729) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.06% ± 0.34% (n=551) | -0.24% ± 3.66% (n=1280) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.23% ± 0.35% (n=499) | -2.13% ± 4.10% (n=1038) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.05% ± 0.38% (n=473) | -0.52% ± 4.30% (n=1022) |
| b | -1.72% ± 0.82% (n=57) | +1.24% ± 9.60% (n=123) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.10% ± 0.88% (n=85) | +0.67% ± 9.14% (n=232) |
| Q2 | -2.35% ± 0.56% (n=102) | +2.68% ± 8.38% (n=235) |
| Q3 | -1.85% ± 0.71% (n=73) | +7.14% ± 8.64% (n=217) |
| Q4 | -1.25% ± 0.70% (n=125) | -2.64% ± 8.49% (n=231) |
| Q5 most open | -2.04% ± 0.99% (n=104) | -7.91% ± 7.84% (n=233) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.89% ± 0.40% (n=426) | -2.08% ± 4.30% (n=967) |
| yes | -2.62% ± 0.62% (n=125) | +5.45% ± 6.90% (n=313) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.95% ± 0.34% (n=528) | -0.46% ± 3.77% (n=1208) |
| yes | -4.53% ± 1.87% (n=23) | +3.41% ± 15.45% (n=72) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.90% ± 0.37% (n=458) | -1.21% ± 4.02% (n=1052) |
| yes | -2.85% ± 0.81% (n=93) | +4.21% ± 8.88% (n=228) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.05% ± 0.35% (n=521) | -0.35% ± 3.77% (n=1196) |
| yes | -2.28% ± 1.16% (n=30) | +1.27% ± 15.32% (n=84) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.06% ± 0.34% (n=551) | -0.24% ± 3.66% (n=1280) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.01% ± 0.46% (n=294) | -0.18% ± 5.11% (n=729) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.40% ± 0.62% (n=180) | -3.09% ± 7.25% (n=295) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.21% ± 0.51% (n=246) | -1.08% ± 5.29% (n=530) |
| n/a | -2.01% ± 0.46% (n=294) | -0.18% ± 5.11% (n=729) |
| value | +0.11% ± 3.18% (n=11) | +18.72% ± 23.82% (n=21) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (17 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 17 | 2 | 88.2% | 70.1% | +18.1 pts | +24.5% | +0.3% |
| pooled: rest | 589 | 5 | 73.9% | 72.8% | +1.1 pts (-2.7 to +5.2) | -0.8% (-4.5 to +4.2) | -2.2% (-2.7 to -1.2) |
| cagey tier: main line (fallback) | 15 | 2 | 93.3% | 70.5% | +22.8 pts | +31.7% | -0.3% |
| cagey tier: rest | 536 | 5 | 73.9% | 72.8% | +1.1 pts (-2.5 to +5.6) | -1.2% (-6.4 to +4.7) | -2.2% (-2.8 to -1.1) |
| master: main line (fallback) | 8 | 2 | 87.5% | 69.2% | +18.3 pts | +26.4% | +2.1% |
| master: rest | 202 | 4 | 79.2% | 78.0% | +2.7 pts (-6.4 to +9.5) | +2.5% (-2.8 to +11.9) | -2.5% (-2.8 to -2.1) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 5513 (5513 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.53% ± 2.56% (n=4441); plus lines only: +2.25% ± 1.99% (n=2677).

- balanced: +0.93% ± 2.82% (n=3651)
- low_total: +0.39% ± 7.23% (n=606)
- high_draw: +0.45% ± 3.71% (n=2166)
- even_odds: +1.42% ± 6.43% (n=808)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 389, pending 58, graded 331, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 13 | 38.5% [28.6%, 62.5%] | 27.3% | 31.0% | 7.7% [0.0%, 16.7%] | 9.0% | 10.5% |
| Q2 | 39 | 28.2% [25.0%, 36.8%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 72 | 23.6% [14.0%, 31.6%] | 34.9% | 36.8% | 8.3% [1.7%, 15.8%] | 13.8% | 14.6% |
| Q4 | 115 | 36.5% [27.6%, 43.6%] | 40.4% | 41.4% | 13.0% [8.7%, 18.8%] | 18.4% | 18.4% |
| Q5 most open | 92 | 43.5% [39.6%, 47.1%] | 54.1% | 55.0% | 26.1% [18.9%, 29.2%] | 31.4% | 31.8% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6436 | 0.6465 | +2.939 [-4.534, +6.962] (n=331) |
| 3+ margin | 0.3883 | 0.3905 | +2.139 [-2.667, +6.016] (n=331) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.920% [+2.626, +7.636] (n=3310)
- at the uncorrected fair price: +5.763% [+3.507, +8.511] (n=3310)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
