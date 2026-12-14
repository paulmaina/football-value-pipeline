# v27/v28 price-edge tracking

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 426 | -1.7% | -2.1% to -1.4% | 28% | 843 | -1.2% | -5.8% to +3.4% |
| value shortlist | per fixture (a match's picks averaged) | 254 | -1.7% | -2.0% to -1.3% | 20% | 427 | -0.7% | -5.6% to +4.2% |
| cagey tier | per pick | 393 | -1.9% | -2.4% to -1.5% | 27% | 678 | -0.2% | -5.6% to +5.2% |
| cagey tier | per fixture (a match's picks averaged) | 250 | -1.9% | -2.4% to -1.5% | 25% | 387 | +1.0% | -4.2% to +6.2% |
| master (live) | per pick | 199 | -2.0% | -2.4% to -1.5% | 24% | 269 | +3.6% | -2.9% to +10.1% |
| master (live) | per fixture (a match's picks averaged) | 199 | -2.0% | -2.4% to -1.5% | 24% | 269 | +3.6% | -2.9% to +10.1% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The STOP REVIEW rule and the tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 206 of 208 graded master and cagey picks kicking off in the 7 days to 2026-12-14 have a Pinnacle close (99%; floor 80%). master: 67 of 68. cagey tier: 139 of 140.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 2705 captured recommendations; 2635 graded; 443 distinct fixtures.
cagey: 2168 captured recommendations; 2099 graded; 403 distinct fixtures.
Actual placed bets: NOT_RECORDED

> **STOP REVIEW**: 423 graded picks with mean CLV -1.84% (below zero). Review the policy before relying on further picks.

Reviewed 2026-12-14T21:37:08.829912+00:00. Frozen v27 picks: 868.

**Mean CLV vs Pinnacle close:** -1.84% ± 0.36% (n=423). **Flat-stake profit per bet:** -1.22% ± 4.73% (n=843).
STOP REVIEW rule: >= 100 graded picks with mean CLV < 0.

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.93% ± 0.35% (n=397) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.52% ± 1.23% (n=65) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.57% ± 0.35% (n=306) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.84% ± 0.39% (n=373) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.53% ± 0.48% (n=244) |
| underdog | -2.22% ± 0.57% (n=162) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.74% ± 0.42% (n=325) |
| yes | -2.18% ± 0.66% (n=98) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.82% ± 0.36% (n=406) |
| yes | -2.38% ± 2.06% (n=17) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.76% ± 0.39% (n=350) |
| yes | -2.26% ± 0.84% (n=73) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.83% ± 0.37% (n=395) |
| yes | -2.10% ± 1.16% (n=28) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.23% ± 0.62% (n=123) |
| no tag | -1.69% ± 0.43% (n=300) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.33% ± 0.84% (n=72) |
| Q2 | -1.75% ± 0.74% (n=58) |
| Q3 | -2.00% ± 0.69% (n=80) |
| Q4 | -1.38% ± 0.83% (n=77) |
| Q5 most open | -1.60% ± 0.98% (n=74) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.92% ± 0.44% (n=243) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 281; CLV -1.96% ± 0.47% (n=199); realised profit per bet +3.62% ± 6.52% (n=269). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.61% ± 0.90% (n=56) | +5.28% ± 15.76% (n=74) |
| safe | -2.10% ± 0.55% (n=143) | +2.99% ± 6.74% (n=195) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -1.98% ± 0.66% (n=77) | +0.79% ± 9.54% (n=114) |
| both agree | -1.44% ± 1.52% (n=19) | +21.90% ± 14.34% (n=27) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -5.11% (n=1) | +20.37% (n=1) |
| research too optimistic | -2.52% ± 0.97% (n=28) | -0.54% ± 21.51% (n=33) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Six picks drawn at random from each run's master (4 Asian handicap, 2 home win / away win / 1X / X2; lucky-picks-v1), graded as the master, from runs since 2026-12-09. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 50 | 80.0% | 68.0% | +0.72% ± 14.49% (n=50) | -1.48% ± 0.73% (n=57) |
| master, same runs | 59 | 81.4% | 72.9% | +4.28% ± 13.37% (n=59) | -1.28% ± 0.59% (n=68) |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. 0 graded Championship master picks (review at 50): whether the league stays in the lists is Paul's decision; nothing switches automatically.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 0 | — | — | — | — |
| cagey tier | other leagues | 678 | 74.2% | 71.8% | +2.4 | -0.002 |
| research list | Championship | 0 | — | — | — | — |
| research list | other leagues | 843 | 68.9% | 69.9% | -0.9 | -0.012 |
| master | Championship | 0 | — | — | — | — |
| master | other leagues | 269 | 79.9% | 76.2% | +3.8 | +0.036 |

## Research shortlist: no-loss rule against v3 replayed on the same runs

Live rule local-research-no-loss-120-200-v1 since Phase 12 step A4; v3 (local-research-profit-120-200-dc12-v3) rebuilt from each run's frozen inputs. After at least 150 graded fixtures across at least 3 kickoff weeks, SWITCH BACK RECOMMENDED when the no-loss rule's no-loss rate minus v3's (v3 replayed on the same runs) has a week-resampled 95% interval entirely below zero. Nothing switches automatically; switching back is setting cagey_correction_config.json value_rule to local-research-profit-120-200-dc12-v3.

Status: **collecting (86 of 150 graded fixtures, 2 of 3 weeks)**. Runs: {'runs': 19}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| no-loss rule (live) | 127 | 86 | 2 | 68.5% | 56.7% | -6.0% | 1.496 |
| v3 (replayed) | 127 | 86 | 2 | 63.0% | 63.0% | -10.5% | 1.517 |

Live minus v3, points (week-resampled 95%): no-loss rate +5.5 (+0.0 to +5.6); strict win rate -6.3 (-6.4 to +0.0); return per bet +4.4 (+3.8 to +4.4).

## Research no-loss model: C6S2 against C6 replayed on the same runs

C6S2 (c6s2-v1) since Phase 12 step B8; C6 rebuilt from each run's frozen inputs with the C6S2 blocks ignored. After at least 150 graded research-shortlist picks over at least 3 kickoff weeks, a rollback banner leads this report when (a) the shortlist no-loss rate, C6S2 minus C6 replayed on the same runs, or (b) the no-loss log loss on graded eligible bets, C6 minus C6S2, has a week-resampled 95% interval entirely below zero. Nothing switches automatically; rolling back is setting research_config.json no_loss.domestic to "C6".

Status: **collecting (127 of 150 graded picks, 2 of 3 weeks)**. Runs: {'runs': 18}.

| list | graded picks | fixtures | weeks | no-loss rate | strict win rate | return per bet | average odds |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 127 | 86 | 2 | 68.5% | 56.7% | -6.0% | 1.496 |
| C6 (replayed) | 127 | 86 | 2 | 68.5% | 59.8% | -4.6% | 1.496 |

(a) Shortlist no-loss rate, C6S2 minus C6, points (week-resampled 95%): +0.0 (+0.0 to +0.0); return per bet -1.4 (-1.5 to +0.0).
(b) No-loss log loss, C6 minus C6S2, on 613 graded eligible bets (week-resampled 95%): -0.0123 (-0.0139 to +0.0827).

Level by line family (forecast minus observed no-loss rate, points; report only):

| family | graded eligible bets | observed no-loss | C6S2 level | C6 level |
|---|---|---|---|---|
| ah_plus | 405 | 68.9% | -0.1 | -0.5 |
| ah_zero_minus | 179 | 53.6% | +8.0 | +3.8 |
| win | 29 | 51.7% | +6.3 | +2.3 |
| dc | 0 | n/a | n/a | n/a |

### Research view: C6S2 everywhere against C6 replayed (report only)

Runs recorded under the research view: 17. No master pick or rank reads the research view; the master columns compare its labels and gaps on the same picks, the stakes the value list's advisory stakes on the same picks.

Master picks: 207 (126 priced by C6S2; gap check changed on 39).

| research view | agree | research too optimistic | research more pessimistic | no research check | both agree | inspection flag | mean gap (points) |
|---|---|---|---|---|---|---|---|
| C6S2 (live) | 72 | 57 | 78 | 0 | 23 | 2 | -1.1 |
| C6 (replayed) | 87 | 50 | 70 | 0 | 13 | 3 | -1.6 |

Value-list advisory stakes on 417 picks: C6S2 170.00 units (268 staked), C6 replayed 167.95 units (224 staked); 223 picks staked differently, 50.84 units of absolute difference.

## Heads-up vs losses

Graded master picks with a heads-up: 135 (closes known for 95). Status: **collecting** (135 of 300 graded picks).
Bar (declared 30 Nov 2026, before any heads-up pick was graded): a proven warning sign needs at least 300 graded master picks in total, at least 40 in the flagged group, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 28 | 3 | 6.1 | -3.1 | -5.1 to -1.2 | -2.7 / -0.4 | collecting |
| GREEN | 24 | 5 | 5.4 | -0.4 | -1.3 to +0.8 | -0.4 / +0.0 | collecting |
| MIXED | 49 | 7 | 11.4 | -4.4 | -6.8 to -2.1 | -1.2 / -3.2 | collecting |
| No flags | 34 | 5 | 7.1 | -2.1 | -4.9 to +0.7 | -1.9 / -0.3 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 18 | 3 | 4.2 | -1.2 | -1.3 to -1.0 | -0.7 / -0.5 | collecting |
| the rest | 117 | 17 | 25.9 | -8.9 | -17.5 to -0.7 | -5.6 / -3.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 6 | 1 | 1.3 | -0.3 | -0.3 to -0.2 | -0.1 / -0.2 | collecting |
| the rest | 129 | 19 | 28.8 | -9.8 | -19.1 to -0.7 | -6.2 / -3.6 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 14 | 2 | 3.7 | -1.7 | -2.5 to -0.9 | -0.6 / -1.1 | collecting |
| the rest | 121 | 18 | 26.4 | -8.4 | -18.2 to -0.7 | -5.7 / -2.7 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 6 | 1 | 1.2 | -0.2 | -0.7 to +0.4 | +0.2 / -0.3 | collecting |
| the rest | 129 | 19 | 28.9 | -9.9 | -20.0 to -0.7 | -6.5 / -3.5 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 17 | 7 | 4.6 | +2.4 | -1.2 to +6.0 | -0.6 / +3.0 | collecting |
| the rest | 118 | 13 | 25.5 | -12.5 | -19.1 to -0.7 | -5.7 / -6.8 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 18 | 1 | 4.1 | -3.1 | -4.4 to -1.8 | -0.9 / -2.2 | collecting |
| the rest | 117 | 19 | 26.0 | -7.0 | -16.7 to -0.7 | -5.4 / -1.6 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 135 | 20 | 30.1 | -10.1 | -19.4 to -0.7 | -6.3 / -3.8 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 135 | 20 | 30.1 | -10.1 | -19.4 to -0.7 | -6.3 / -3.8 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 27 | 2 | 6.0 | -4.0 | -5.1 to -2.9 | -2.9 / -1.1 | collecting |
| the rest | 108 | 18 | 24.1 | -6.1 | -11.9 to -0.7 | -3.3 / -2.7 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 12 | 3 | 3.2 | -0.2 | -1.6 to +1.1 | -0.8 / +0.6 | collecting |
| the rest | 123 | 17 | 26.9 | -9.9 | -17.1 to -0.7 | -5.5 / -4.4 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 21 | 4 | 4.6 | -0.6 | -0.6 to -0.6 | +0.0 / -0.6 | collecting |
| the rest | 114 | 16 | 25.5 | -9.5 | -19.4 to -0.7 | -6.3 / -3.2 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 14 | 2 | 3.7 | -1.7 | -1.7 to -1.7 | +0.0 / -1.7 | collecting |
| the rest | 121 | 18 | 26.4 | -8.4 | -19.4 to -0.7 | -6.3 / -2.1 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 134 | 20 | 29.9 | -9.9 | -19.4 to -0.7 | -6.3 / -3.6 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 8 | 1 | 1.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| the rest | 127 | 19 | 28.3 | -9.3 | -19.4 to -0.7 | -6.3 / -3.1 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | +0.0 / -0.2 | collecting |
| the rest | 134 | 20 | 29.9 | -9.9 | -19.4 to -0.7 | -6.3 / -3.6 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 5 | 3 | 1.5 | +1.5 | +1.5 to +1.5 | -0.2 / +1.7 | collecting |
| the rest | 130 | 17 | 28.6 | -11.6 | -19.4 to -0.7 | -6.1 / -5.5 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 15 | 3 | 3.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 120 | 17 | 26.7 | -9.7 | -19.4 to -0.7 | -6.3 / -3.5 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 15 | 4 | 3.6 | +0.4 | +0.4 to +0.4 | -0.2 / +0.6 | collecting |
| the rest | 120 | 16 | 26.5 | -10.5 | -19.4 to -0.7 | -6.1 / -4.4 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 12 | 2 | 3.3 | -1.3 | -1.3 to -1.3 | +0.0 / -1.3 | collecting |
| the rest | 123 | 18 | 26.8 | -8.8 | -19.4 to -0.7 | -6.3 / -2.5 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 11 | 2 | 2.1 | -0.1 | -0.4 to +0.3 | +0.0 / -0.1 | collecting |
| the rest | 124 | 18 | 28.0 | -10.0 | -13.0 to -7.1 | -6.3 / -3.7 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 10 | 2 | 2.5 | -0.5 | -0.5 to -0.5 | +0.0 / -0.5 | collecting |
| the rest | 125 | 18 | 27.5 | -9.5 | -19.4 to -0.7 | -6.3 / -3.3 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 21 | 8 | 5.4 | +2.6 | +2.6 to +2.6 | +0.0 / +2.6 | collecting |
| the rest | 114 | 12 | 24.6 | -12.6 | -19.4 to -0.7 | -6.3 / -6.4 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 5 | 2 | 1.5 | +0.5 | +0.5 to +0.5 | +0.0 / +0.5 | collecting |
| the rest | 130 | 18 | 28.6 | -10.6 | -19.4 to -0.7 | -6.3 / -4.3 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 9 | 2 | 1.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| the rest | 126 | 18 | 28.3 | -10.3 | -19.4 to -0.7 | -6.3 / -4.1 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 13 | 2 | 3.1 | -1.1 | -1.1 to -1.1 | +0.0 / -1.1 | collecting |
| the rest | 122 | 18 | 27.0 | -9.0 | -19.4 to -0.7 | -6.3 / -2.7 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 13 | 1 | 2.6 | -1.6 | -1.6 to -1.6 | +0.0 / -1.6 | collecting |
| the rest | 122 | 19 | 27.5 | -8.5 | -19.4 to -0.7 | -6.3 / -2.2 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 28 | 3 | 6.1 | -3.1 | -5.1 to -1.2 | -2.7 / -0.4 | collecting |
| the rest | 107 | 17 | 24.0 | -7.0 | -11.8 to -0.7 | -3.5 / -3.4 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 4 | 1 | 0.9 | +0.1 | +0.1 to +0.1 | +0.0 / +0.1 | collecting |
| absences against the pick, MIXED (amber) | 17 | 3 | 3.7 | -0.7 | -0.7 to -0.7 | +0.0 / -0.7 | collecting |
| absences for the pick, GREEN | 3 | 1 | 0.8 | +0.2 | +0.2 to +0.2 | +0.0 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 11 | 1 | 2.9 | -1.9 | -1.9 to -1.9 | +0.0 / -1.9 | collecting |
| absences captured, neither way | 33 | 6 | 7.8 | -1.8 | -3.1 to -0.4 | -0.2 / -1.6 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 11 | 2 | 2.5 | -0.5 | -0.8 to -0.2 | -0.3 / -0.2 | collecting |
| the rest (or no close) | 124 | 18 | 27.6 | -9.6 | -19.1 to -0.7 | -6.0 / -3.6 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 698; CLV -1.95% ± 0.39% (n=395); realised profit per bet -0.17% ± 4.69% (n=678). Correction-only value picks: CLV n/a (0).
Flags: >= 50 graded correction-only value picks with mean CLV < 0; recommends cagey_correction_enabled = false; >= 50 graded value-priced cagey-tier picks made under the active rule (no-loss-market-reference-120-200-v6) with realised ROI 95% interval entirely below 0; recommends cagey_tier_enabled = false.

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-200-v6 (active) | -2.00% ± 6.06% (n=422) | +18.91% ± 33.52% (n=8) | -2.41% ± 6.14% (n=414) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

Only the active rule's value-priced picks count toward CAGEY TIER REVIEW.

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.95% ± 0.39% (n=395) | -0.17% ± 4.69% (n=678) |
| value | -1.84% ± 0.36% (n=423) | -1.22% ± 4.73% (n=843) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.89% ± 0.26% (n=818) | -0.75% ± 3.35% (n=1521) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -2.00% ± 0.27% (n=766) | -2.38% ± 3.67% (n=1279) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.88% ± 0.28% (n=737) | -0.95% ± 3.82% (n=1260) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.33% ± 0.59% (n=139) | +3.47% ± 8.18% (n=264) |
| Q2 | -2.04% ± 0.48% (n=150) | +0.99% ± 7.69% (n=282) |
| Q3 | -1.61% ± 0.53% (n=122) | +2.28% ± 7.66% (n=286) |
| Q4 | -1.39% ± 0.51% (n=188) | -4.02% ± 8.01% (n=277) |
| Q5 most open | -2.15% ± 0.80% (n=157) | -6.02% ± 7.13% (n=280) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.88% ± 0.32% (n=622) | -2.62% ± 3.97% (n=1145) |
| yes | -1.95% ± 0.44% (n=196) | +4.95% ± 6.11% (n=376) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.83% ± 0.27% (n=785) | -1.12% ± 3.45% (n=1441) |
| yes | -3.39% ± 1.45% (n=33) | +5.88% ± 14.00% (n=80) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.82% ± 0.29% (n=676) | -2.44% ± 3.71% (n=1249) |
| yes | -2.24% ± 0.56% (n=142) | +7.00% ± 7.69% (n=272) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.92% ± 0.28% (n=764) | -1.19% ± 3.48% (n=1417) |
| yes | -1.60% ± 0.71% (n=54) | +5.22% ± 12.46% (n=104) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.89% ± 0.26% (n=818) | -0.75% ± 3.35% (n=1521) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.84% ± 0.36% (n=423) | -1.22% ± 4.73% (n=843) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-200-v6 | -2.07% ± 0.43% (n=318) | -2.00% ± 6.06% (n=422) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -2.01% ± 0.39% (n=382) | -0.86% ± 4.79% (n=655) |
| n/a | -1.84% ± 0.36% (n=423) | -1.22% ± 4.73% (n=843) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Status: **WAITING** (23 of 50 fallback picks graded). Rule: graded picks whose fit used the main totals line, pooled over the cagey tier and the master; reviewed at 50: switch off recommended when the no-loss hit rate minus the cagey no-loss prediction has a week-resampled 95% interval entirely below zero. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 23 | 2 | 73.9% | 69.3% | +4.6 pts | +4.1% | -0.5% |
| pooled: rest | 713 | 6 | 74.2% | 72.8% | +1.5 pts (-2.4 to +4.8) | +0.0% (-4.4 to +4.2) | -2.0% (-2.5 to -1.3) |
| cagey tier: main line (fallback) | 21 | 2 | 76.2% | 69.5% | +6.7 pts | +7.2% | -1.0% |
| cagey tier: rest | 657 | 6 | 74.1% | 72.7% | +1.4 pts (-2.4 to +4.9) | -0.4% (-5.8 to +4.2) | -2.0% (-2.6 to -1.3) |
| master: main line (fallback) | 9 | 2 | 77.8% | 68.8% | +9.0 pts | +12.4% | +2.2% |
| master: rest | 260 | 5 | 80.0% | 77.9% | +3.4 pts (-3.7 to +8.2) | +3.3% (-2.3 to +10.4) | -2.1% (-2.6 to -1.6) |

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

Fixtures: eligible 434, pending 16, graded 418, excluded 86.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 37 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 17 | 35.3% [26.3%, 50.0%] | 27.2% | 30.8% | 5.9% [0.0%, 15.0%] | 8.9% | 10.3% |
| Q2 | 49 | 24.5% [20.8%, 28.0%] | 31.3% | 33.8% | 0.0% [0.0%, 0.0%] | 11.0% | 12.3% |
| Q3 | 91 | 27.5% [19.1%, 36.0%] | 35.0% | 36.8% | 9.9% [4.3%, 17.6%] | 13.8% | 14.5% |
| Q4 | 146 | 37.0% [29.2%, 42.4%] | 40.4% | 41.3% | 16.4% [9.5%, 24.1%] | 18.3% | 18.3% |
| Q5 most open | 115 | 43.5% [41.4%, 46.6%] | 54.4% | 55.2% | 27.0% [25.2%, 29.2%] | 31.6% | 32.1% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6453 | 0.6487 | +3.343 [-0.176, +6.949] (n=418) |
| 3+ margin | 0.4088 | 0.4110 | +2.235 [-0.613, +5.829] (n=418) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +4.455% [+2.498, +6.541] (n=4180)
- at the uncorrected fair price: +5.278% [+3.274, +7.447] (n=4180)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. CORRECTION REVIEW: >= 200 graded fixtures with the 2+ paired log-loss gain interval entirely below 0; it recommends review only.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
