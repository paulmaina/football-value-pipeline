# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 282 | -1.9% | -2.4% to -1.5% | 28% | 715 | -0.4% | -5.3% to +4.6% |
| value shortlist | per fixture (a match's picks averaged) | 158 | -1.9% | -2.5% to -1.4% | 20% | 342 | +0.2% | -5.2% to +5.6% |
| cagey tier | per pick | 243 | -2.2% | -2.8% to -1.6% | 28% | 539 | -0.5% | -6.5% to +5.5% |
| cagey tier | per fixture (a match's picks averaged) | 145 | -2.2% | -2.8% to -1.6% | 25% | 292 | -0.2% | -6.1% to +5.7% |
| master (live) | per pick | 124 | -2.4% | -3.0% to -1.7% | 23% | 202 | +3.0% | -4.6% to +10.6% |
| master (live) | per fixture (a match's picks averaged) | 124 | -2.4% | -3.0% to -1.7% | 23% | 202 | +3.0% | -4.6% to +10.6% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2288 captured recommendations; 2232 graded; 353 distinct fixtures.
cagey: 1692 captured recommendations; 1637 graded; 303 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 279 graded picks with mean CLV -2.04% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-08T19:46:13.966161+00:00. Frozen v27 picks: 734.

**Mean CLV vs Pinnacle close:** -2.04% ± 0.47% (n=279). **Flat-stake profit per bet:** -0.36% ± 5.15% (n=715).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -2.20% ± 0.47% (n=253) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.53% ± 1.53% (n=51) |
| 1.90-2.10 | -2.19% ± 1.72% (n=33) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.79% ± 0.44% (n=191) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -2.06% ± 0.55% (n=230) |
| b | -1.47% ± 0.82% (n=36) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.57% ± 0.62% (n=164) |
| underdog | -2.69% ± 0.79% (n=98) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.77% ± 0.52% (n=220) |
| yes | -3.05% ± 0.98% (n=59) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.99% ± 0.47% (n=267) |
| yes | -3.05% ± 2.81% (n=12) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.87% ± 0.50% (n=231) |
| yes | -2.85% ± 1.22% (n=48) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.97% ± 0.48% (n=265) |
| yes | -3.39% ± 2.04% (n=14) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.95% ± 0.90% (n=78) |
| no tag | -1.69% ± 0.54% (n=201) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.98% ± 1.24% (n=46) |
| Q2 | -2.20% ± 1.01% (n=31) |
| Q3 | -2.32% ± 0.91% (n=52) |
| Q4 | -1.10% ± 1.15% (n=43) |
| Q5 most open | -1.57% ± 1.23% (n=45) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -2.30% ± 0.62% (n=148) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.81% ± 0.83% (n=98) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 211; CLV -2.40% ± 0.64% (n=124); realised profit per bet +3.01% ± 7.63% (n=202). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.46% ± 0.96% (n=35) | +7.94% ± 17.79% (n=56) |
| safe | -2.78% ± 0.80% (n=89) | +1.12% ± 8.08% (n=146) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.63% ± 0.82% (n=49) | +0.67% ± 10.30% (n=92) |
| both agree | -2.44% ± 2.59% (n=10) | +27.71% ± 16.25% (n=18) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research too optimistic | -2.34% ± 1.17% (n=22) | -3.85% ± 23.34% (n=30) |
| research too optimistic; unvalidated view | -5.23% ± 5.84% (n=8) | -13.52% ± 37.90% (n=10) |
| unvalidated view | -1.72% ± 1.75% (n=13) | +8.64% ± 21.77% (n=16) |

## Market ratio (live since 7 Dec 2026): rollback check

The live master is the previous master with the market ratio (master-market-ratio-v1: 10 Asian handicap and 5 home win / away win / 1X / X2 picks), released by Paul on 7 Dec 2026 for market variety. No shadow list runs: the previous master with the ratio off is replayed from each ratio run's frozen inputs (3 of 3 runs replayed).

Rollback rule (Paul, 7 Dec 2026): Each weekly report replays today's previous master (master-new-fill-rule-v4, ratio off) from the same frozen inputs as every run the ratio master made (the run's recorded decision rows, its frozen predictions, cagey settings and totals-line switch), grades both lists the same way and, after at least 150 graded matches over at least 3 calendar weeks on each list, compares ratio minus previous: flat-stake return per bet at Pinnacle prices and no-loss rate, whole kickoff weeks resampled (the same weeks for both), 95% interval. If either interval is entirely below zero, the report says ROLLBACK TRIGGERED at the top. Nothing switches automatically: Paul decides, and rolling back is setting market_ratio to "off".

**Rollback status: WAITING.** Not triggered: waiting for at least 150 graded matches over at least 3 weeks on each list.

| list | graded matches | weeks | flat-stake return per bet | no-loss rate | average price |
|---|---|---|---|---|---|
| ratio master (live) | 1 | 1 | +40.32% | 100.0% | 1.40 |
| previous master (replayed, ratio off) | 1 | 1 | +40.32% | 100.0% | 1.40 |

Ratio master by group (context only; the rule never reads it):

| group | settled picks | no-loss rate | win rate | flat-stake return per bet (n) |
|---|---|---|---|---|
| asian_handicap | 1 | 100.0% | 100.0% | +40.32% (n=1) |
| other | 0 | — | — | n/a (0) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 0 | — | — | n/a (0) | n/a (0) |
| master, same runs | 0 | — | — | n/a (0) | n/a (0) |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (1 of 150 graded fixtures, 1 of 3 weeks)**. Runs: {'runs': 2}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 1 | 1 | 1 | 100.0% | 0.0% | 0.0% | 1.654 |
| v3 (replayed) | 1 | 1 | 1 | 100.0% | 100.0% | 25.4% | 1.508 |

Live minus v3, points (week-resampled 95%): no-loss rate +0.0; strict win rate -100.0; return per bet -25.4.

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (1 of 150 graded picks, 1 of 3 weeks)**. Runs: {'runs': 1}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 1 | 1 | 1 | 100.0% | 0.0% | 0.0% | 1.654 |
| C6 (replayed) | 1 | 1 | 1 | 100.0% | 0.0% | 0.0% | 1.654 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0; return per bet +0.0.
(b) No-loss log loss, C6 minus C6S2, on 0 graded eligible bets (week-resampled 95%): n/a.

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 0 | n/a | n/a | n/a |
| ah_zero_minus | 0 | n/a | n/a | n/a |
| win | 0 | n/a | n/a | n/a |
| dc | 0 | n/a | n/a | n/a |

## Heads-up vs losses

Graded master picks with a heads-up: 68 (closes known for 29). Status: **collecting** (68 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -0.7 / -2.0 | collecting |
| GREEN | 11 | 2 | 2.4 | -0.4 | -0.4 to -0.4 | -1.1 / +0.7 | collecting |
| MIXED | 6 | 0 | 1.3 | -1.3 | -2.1 to -0.5 | -0.5 / -0.8 | collecting |
| No flags | 33 | 5 | 6.9 | -1.9 | -4.9 to +1.2 | -2.1 / +0.3 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.2 / -0.9 | collecting |
| the rest | 60 | 7 | 12.7 | -5.7 | -11.6 to +0.3 | -4.6 / -1.1 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 5 | 1 | 1.1 | -0.1 | -0.1 to -0.1 | -0.7 / +0.5 | collecting |
| the rest | 63 | 7 | 13.2 | -6.2 | -12.7 to +0.3 | -3.7 / -2.5 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 2 | 0 | 0.4 | -0.4 | -0.4 to -0.4 | -0.2 / -0.2 | collecting |
| the rest | 66 | 8 | 13.9 | -5.9 | -12.1 to +0.3 | -4.2 / -1.7 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 4 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | -0.5 / +0.6 | collecting |
| the rest | 64 | 7 | 13.5 | -6.5 | -13.3 to +0.3 | -4.0 / -2.6 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 4 | 0 | 0.9 | -0.9 | -1.2 to -0.5 | +0.0 / -0.9 | collecting |
| the rest | 64 | 8 | 13.5 | -5.5 | -11.8 to +0.8 | -4.4 / -1.1 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 9 | 1 | 1.9 | -0.9 | -0.9 to -0.9 | -0.6 / -0.3 | collecting |
| the rest | 59 | 7 | 12.4 | -5.4 | -11.1 to +0.3 | -3.8 / -1.7 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 14 | 0 | 3.0 | -3.0 | -5.1 to -0.9 | -1.4 / -1.6 | collecting |
| the rest | 54 | 8 | 11.3 | -3.3 | -7.9 to +1.2 | -3.0 / -0.3 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 3 | 0 | 0.8 | -0.8 | -0.8 to -0.8 | -0.2 / -0.6 | collecting |
| the rest | 65 | 8 | 13.6 | -5.6 | -11.4 to +0.3 | -4.2 / -1.4 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 67 | 8 | 14.1 | -6.1 | -13.0 to +0.8 | -4.4 / -1.7 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 67 | 8 | 14.1 | -6.1 | -13.0 to +0.8 | -4.4 / -1.7 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 67 | 8 | 14.1 | -6.1 | -13.0 to +0.8 | -4.4 / -1.7 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 68 | 8 | 14.3 | -6.3 | -13.0 to +0.3 | -4.4 / -1.9 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 67 | 8 | 14.1 | -6.1 | -13.0 to +0.8 | -4.4 / -1.7 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 18 | 1 | 3.7 | -2.7 | -5.1 to -0.4 | -0.7 / -2.0 | collecting |
| the rest | 50 | 7 | 10.6 | -3.6 | -7.9 to +0.7 | -3.7 / +0.1 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences against the pick, MIXED (amber) | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| absences for the pick, GREEN | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences for the pick, MIXED (amber) | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences captured, neither way | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.0 / +0.4 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -4.4 / -2.1 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 6 | 1 | 1.3 | -0.3 | -0.4 to -0.2 | -0.1 / -0.2 | collecting |
| the rest (or no close) | 62 | 7 | 13.0 | -6.0 | -12.7 to +0.7 | -4.3 / -1.7 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 555; CLV -2.17% ± 0.51% (n=244); realised profit per bet -0.49% ± 5.25% (n=539). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -3.51% ± 7.44% (n=283) | +15.67% ± 45.45% (n=6) | -3.93% ± 7.54% (n=277) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -2.17% ± 0.51% (n=244) | -0.49% ± 5.25% (n=539) |
| value | -2.04% ± 0.47% (n=279) | -0.36% ± 5.15% (n=715) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -2.10% ± 0.34% (n=523) | -0.42% ± 3.70% (n=1254) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.29% ± 0.35% (n=471) | -2.40% ± 4.15% (n=1012) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -2.09% ± 0.39% (n=445) | -0.71% ± 4.36% (n=998) |
| b | -1.72% ± 0.82% (n=57) | +0.91% ± 9.75% (n=121) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -3.10% ± 0.88% (n=85) | +0.83% ± 9.31% (n=225) |
| Q2 | -2.37% ± 0.63% (n=90) | +3.11% ± 8.49% (n=227) |
| Q3 | -1.97% ± 0.67% (n=77) | +6.17% ± 8.42% (n=231) |
| Q4 | -1.26% ± 0.70% (n=112) | -4.57% ± 8.74% (n=217) |
| Q5 most open | -2.08% ± 1.00% (n=97) | -7.48% ± 8.02% (n=222) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.92% ± 0.40% (n=406) | -2.12% ± 4.34% (n=947) |
| yes | -2.71% ± 0.65% (n=117) | +4.84% ± 7.01% (n=307) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.99% ± 0.35% (n=500) | -0.65% ± 3.82% (n=1182) |
| yes | -4.53% ± 1.87% (n=23) | +3.41% ± 15.45% (n=72) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.93% ± 0.38% (n=432) | -1.39% ± 4.07% (n=1028) |
| yes | -2.87% ± 0.82% (n=91) | +4.04% ± 8.96% (n=226) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.08% ± 0.36% (n=497) | -0.50% ± 3.81% (n=1172) |
| yes | -2.47% ± 1.32% (n=26) | +0.71% ± 15.67% (n=82) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -2.10% ± 0.34% (n=523) | -0.42% ± 3.70% (n=1254) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -2.04% ± 0.47% (n=279) | -0.36% ± 5.15% (n=715) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.50% ± 0.63% (n=167) | -3.51% ± 7.44% (n=283) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.27% ± 0.51% (n=233) | -1.27% ± 5.37% (n=518) |
| n/a | -2.04% ± 0.47% (n=279) | -0.36% ± 5.15% (n=715) |
| value | +0.11% ± 3.18% (n=11) | +18.72% ± 23.82% (n=21) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (10 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 10 | 1 | 90.0% | 70.3% | +19.7 pts | +24.6% | +0.2% |
| pooled: rest | 582 | 5 | 73.9% | 72.9% | +1.1 pts (-2.7 to +5.3) | -0.5% (-4.5 to +5.1) | -2.2% (-2.7 to -1.2) |
| cagey tier: main line (fallback) | 9 | 1 | 88.9% | 70.3% | +18.5 pts | +22.7% | -0.5% |
| cagey tier: rest | 530 | 5 | 74.0% | 72.8% | +1.1 pts (-2.5 to +5.8) | -0.9% (-6.2 to +5.8) | -2.2% (-2.9 to -1.1) |
| master: main line (fallback) | 4 | 1 | 100.0% | 71.4% | +28.6 pts | +40.7% | +2.4% |
| master: rest | 198 | 4 | 78.8% | 78.1% | +2.2 pts (-11.8 to +8.6) | +2.2% (-3.0 to +11.6) | -2.5% (-2.6 to -2.1) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 5175 (5175 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.57% ± 2.60% (n=4357); plus lines only: +2.01% ± 2.02% (n=2623).

- balanced: +0.99% ± 2.87% (n=3567)
- low_total: +0.39% ± 7.23% (n=606)
- high_draw: +0.58% ± 3.75% (n=2140)
- even_odds: +1.74% ± 6.63% (n=780)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 362, pending 39, graded 323, excluded 89.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 40 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 13 | 38.5% [28.6%, 62.5%] | 27.3% | 31.0% | 7.7% [0.0%, 16.7%] | 9.0% | 10.5% |
| Q2 | 39 | 28.2% [25.0%, 36.8%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 72 | 23.6% [14.0%, 31.6%] | 34.9% | 36.8% | 8.3% [1.7%, 15.8%] | 13.8% | 14.6% |
| Q4 | 112 | 37.5% [28.1%, 48.3%] | 40.4% | 41.4% | 13.4% [8.8%, 20.8%] | 18.3% | 18.4% |
| Q5 most open | 87 | 43.7% [39.5%, 47.7%] | 54.0% | 55.1% | 27.6% [25.4%, 29.6%] | 31.3% | 31.8% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6461 | 0.6494 | +3.313 [-3.794, +7.684] (n=323) |
| 3+ margin | 0.3895 | 0.3922 | +2.633 [-1.477, +6.364] (n=323) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.409% [+1.218, +6.785] (n=3230)
- at the uncorrected fair price: +5.300% [+2.071, +7.791] (n=3230)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
