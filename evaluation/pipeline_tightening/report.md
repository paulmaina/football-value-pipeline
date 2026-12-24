# Pipeline tightening audit

22 December 2026. Report only: nothing live was changed, no holdout was opened, no declaration was written. The rule
was committed before any outcome was computed: [rule.md](rule.md). Every figure comes from the `results_*.json` files
beside this report, built by `scripts/pipeline_tightening.py`.

"Lost" means a bet whose net settlement is below zero; a refund is not a loss. "Per 100" means per 100 picks (or bets).
Figures in brackets are 95% intervals from resampling whole weeks. **Development** is August 2022 to June 2025 and
**validation** is July 2025 to 15 January 2026, nine domestic leagues.

## 1. One page

**The ratings are sound. The filters after them cost you bets.**

**What is working**

- **The market rating.** Over 4,757 picks on development it predicted 20.4 lost
  per 100 and 19.5 lost. On validation it was 20.0 against 20.5. The extra 4 points in the
  live results look like a good month, not a fault to correct.
- **The 15-match limit.** Without it, 1.6 more picks per 100 would lose.
- **The 0.75 safe bar.** Picks above it lost 18.0 per 100. Picks used to fill the list below it lost 28.8.

**What is weak**

- **The price-drift skip makes you lose more, not less.** With it, the master lost 19.5 per 100. Without it,
  18.0. On validation, 20.5 against 17.9. Bets whose price had moved against them lost no more
  often than their current price said. The skip throws away good, safe bets and weaker ones take their places.
- **Lucky picks don't draw the safest picks first.** Simply taking the nine highest ratings lost 2.0 fewer
  per 100 picks, and 4.5 fewer per 100 trebles, on the days where the draw has a choice.
- **Filling towards 15 with picks below 0.75** adds 1.4 lost picks per 100.
- **The research model adds nothing to the market rating.** It doesn't hurt either, because it rarely decides a pick.

**The most important thing to do: take the price-drift skip out of the master and out of Lucky picks.** Then stop
filling below 0.75, and draw Lucky picks by rating. The three together:

| | Lost per 100 today | After all three | Change, development | Change, validation |
| --- | ---: | ---: | ---: | ---: |
| Master picks (first two changes) | 19.5 / 20.5 | 17.6 / 17.5 | −1.9 (−2.8 to −1.0) | −3.0 (−5.0 to −0.9) |
| Lucky picks | 20.1 / 20.5 | 16.6 / 17.8 | −3.4 (−4.7 to −2.3) | −2.7 (−4.7 to −0.8) |
| Lucky bets (trebles, or shorter on small days) | 44.6 / 45.0 | 38.8 / 42.3 | −5.8 (−8.4 to −3.3) | −2.7 (−6.5 to +1.3) |

**Three limits to keep in mind**

- The gain comes from picking higher-rated lines at slightly shorter odds (the master's average falls from 1.31 to 1.29).
  Returns didn't get worse, but they stay a little below zero: −0.7% on development and −1.2% on validation.
- The results are real, but at these odds the historical prices are rebuilt from Pinnacle's main quotes. They are not
  real quotes.
- At odds above 1.20, about 16 to 18 lost bets per 100 is as low as selection can go. After the changes the master
  would be close to that.

## 2. Ranked findings

Changes are lost bets per 100. "Corrected" intervals allow for the number of tests in that part.

### 1. The price-drift skip: REMOVE

- **Where:** the master (`master_shortlist_config.json`, `price_drift`, 0.5 point) and Lucky picks' own check (1 point).
- **Evidence:** 4,813 of the 7,601 nominations it withdrew on past seasons were safe picks. Offers that had moved two or more
  points against the bet lost 23.1 per 100, with 23.7 predicted. Once the current price is known, the earlier move tells
  you nothing more. The same holds on real quotes (Part D, D3).
- **Expected change:** −1.5 (−2.4 to −0.6) on development (corrected −2.8 to −0.2), −2.7 (−4.7 to −0.7) on validation.
  Expect nearer 1 live: the skip withdrew 41% of nominations here, but about a quarter in the live runs of 20 and 21 December.
- **Risk:** low. The live rule compares the opening price with the price hours before kickoff; history can only compare an
  earlier quote with the close. The rule was chosen from 36 drifted picks, 31% of which lost, against 11% of 89 others.
  Here there are 5,435 offers that moved a point or more, and the effect isn't there. The first graded live skips agree: none
  of the 11 skipped offers in the weekly report lost.
- **Size:** small. Setting the master's limit to null is its documented rollback. Lucky picks need a new rule version without the check, which can
  be the same one as finding 2.

### 2. Lucky picks' draw order: TIGHTEN NOW

- **Where:** `lucky_picks.tiered_draw`. The draw goes group by group (both agree, plus lines, and so on), and rating
  only matters inside a group.
- **Evidence:** the nine highest ratings beat today's draw on both periods. No step of the draw order lowers losses,
  and "both agree first" and "plus lines first" lean the wrong way. The extra random pool isn't the cost; the group order is.
- **Expected change:** −2.0 (−3.4 to −0.7) picks (corrected −3.95 to 0.00, so only just clear) and
  −4.5 (−7.6 to −1.6) trebles on development; −2.9 (−5.7 to −0.1) and −4.5 (−10.0 to +0.5) on validation. This applies to days
  with more than nine master picks (257 of 716).
- **Risk:** low. Average odds fall from 1.29 to 1.27. The set becomes predictable, unless some randomness is kept (E3).
- **Size:** a new draw rule version; small code and config change.

### 3. Filling below the 0.75 safe bar: TIGHTEN NOW

- **Where:** steps 2 and 3 of `master_reconciliation.select`.
- **Evidence:** fill picks lost 28.8 (25.5 to 32.3) per 100, as their own rating predicts (29.0).
- **Expected change:** −1.4 (−2.0 to −0.9) on development (corrected −2.3 to −0.6), −1.0 (−2.1 to +0.1) on
  validation. After finding 1 there is less left to gain, about 0.4, because safe picks fill the list by themselves.
- **Risk:** shorter lists on quiet days. 95% of normal match days (15 or more matches) still have nine picks. Live fill picks
  have paid well so far (+6.3% on 83 graded in the weekly report, give or take 15 points); history says to expect no better than their rating.
- **Size:** a switch in the master's config and a few lines in `select`.

### 4. The odds floor of 1.20: LEAVE ALONE (your choice)

- **Where:** `master_shortlist_config.json` `odds_window`, the cagey tier and the research list.
- **Evidence:** against the old floor of 1.15, it costs +1.3 (+0.8 to +1.8) lost bets per 100 on development and +1.7 (+0.4 to +3.0) on
  validation. By the letter of the rule this counts as "hurts".
- **Why leave it:** this is a price, not a mistake. Shorter odds lose less and pay less. The return didn't
  measurably change (+0.1 (−0.5 to +0.7) points).
- **Risk of lowering it:** each lost bet takes longer to win back. **Size:** one number in each list's rule.

### 5. Trebles or doubles: LEAVE ALONE (your choice)

- **Where:** `lucky_picks.bets`.
- **Evidence:** 35 of 100 doubles lost against 47 of 100 trebles: −12.5 (−13.2 to −11.7). The typical longest losing run falls from
  8.5 bets to 5.
- **Why it isn't an accuracy fix:** it's arithmetic. The same picks lose either way, and nine picks make five bets instead of
  three, so the number of lost bets a day goes from 1.4 to 1.6. Pinnacle's margin is paid once per leg, so doubles also lose
  a little less per unit staked (−2.9% against −4.4%; the difference isn't clear of zero).
- **Risk:** smaller payouts. **Size:** one number (legs per bet).

### 6. Rules that no longer do anything: REMOVE, when convenient

- **Where:** the research-gap skip, the home preference (master and Lucky), the 1.50 odds cap and the research-fill floor.
- **Evidence:** dropping any of them changes lost bets by at most 0.2 per 100 on development. 99% of what the
  odds cap removes is already below the safe bar, and so is everything the research-fill floor removes.
- **Expected change:** none that can be measured (research-gap skip −0.1 (−0.3 to +0.2); home preference 0.0 (−0.3 to +0.4)).
- **Risk:** low, but the cap and the fill floor become idle only once finding 3 is done. Until then, keep them.
- **Size:** settings only (each has a documented "off" value). The gain is a simpler chain, not fewer lost bets.

### 7. UCL and UEL: LEAVE ALONE

- **Where:** the correction used for European fixtures, the European research model, and the master's 0.75 bar.
- **Evidence:** on 81 graded live European matches, today's correction is at least as good as the two alternatives. The 48
  European master picks lost 14.6 per 100 against 21.9 predicted, so nothing calls for a stricter bar.
- **Expected change:** none. The one new idea, a separate step per line type for the European research model, made predictions slightly worse in both
  periods (C2).
- **Risk of acting now:** choosing on noise. A change needs about 300 graded matches (autumn 2027).

### 8. Pinnacle's unused handicap prices: LEAVE ALONE

- **Where:** `market_implied.fit` reads one handicap line; Pinnacle quotes about nine.
- **Evidence:** the rating is 0.6 points away from Pinnacle's own price on the lines you bet, below the 1 point set as the size that
  matters. 29 of 671 lines would cross the safe bar.
- **Expected change:** too small to measure. Even if Pinnacle's own price were exactly right, one holdout couldn't show it (January section).
- **Risk of acting:** spending a holdout, which can only be scored once, for almost no gain. **Size:** medium (a new rating, refitted correction).

### 9. The market rating's level, ranking and timing: LEAVE ALONE

- **Where:** the narrow-margin correction and the master's ranking figure.
- **Evidence:** the live gap of 4 points fits a good month (A3). The weak ranking inside the master is what a perfect model would show in so narrow
  a band (A4). Early prices cost no measurable losses (A5).
- **Expected change:** none. Raising the level would only let weaker lines over the 0.75 bar.

### 10. The research model as a rater: LEAVE ALONE

- **Where:** the research list and the research columns in the master.
- **Evidence:** using only the market tier's nominations changes the master's losses by +0.1 (−0.2 to +0.3) per 100. The research
  rating is less accurate than the market's in nearly every league, and no extra idea (squad value, fatigue, line-ups) adds information yet.
- **Expected change:** none, either way. Keep it as a second opinion on the page, not as a vote (B5).

## 3. Rule scorecard

One row per live rule. Changes are the full chain minus the chain without that rule, so **above zero means the rule adds
lost bets**. "Helps" and "hurts" need development clear of zero after the correction and the same direction on
validation. Today's full chain has 14.6 picks and nine or more on 100% of normal match days (15 or more matches).

| Rule | Compared with | Change in lost bets per 100, development | Validation | Smallest effect it could show | Change in return, points (dev / val) | Without it: picks and days with nine | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asian handicap only | home, away, 1X, X2 also allowed | 0.0 (−0.4 to +0.3) | −0.1 (−0.6 to +0.4) | 0.6 | −0.3 / −0.2 | 14.8 / 100% | No measurable effect; keep, it is your policy |
| Odds above 1.20 | floor 1.15 | +1.3 (+0.8 to +1.8) | +1.7 (+0.4 to +3.0) | 1.1 | −0.1 / −0.3 | 14.7 / 100% | **Hurts** (a payout choice) |
| Odds up to 1.50 | cap 2.00 | 0.0 (−0.1 to +0.1) | 0.0 (−0.2 to +0.4) | 0.3 | 0.0 / −0.2 | 14.7 / 100% | No measurable effect; nearly always idle |
| No minus quarter or half lines | allowed | −0.3 (−0.7 to 0.0) | −0.4 (−0.9 to +0.2) | 0.6 | +0.1 / +0.1 | 14.8 / 100% | No measurable effect; leans to helping; keep |
| Research fill needs 0.75 | no floor | −0.2 (−0.3 to −0.1) | −0.2 (−0.6 to 0.0) | 0.2 | +0.1 / +0.4 | 14.7 / 100% | No measurable effect after the correction; idle once fill stops |
| Home preference 0.02 | none | 0.0 (−0.3 to +0.4) | +0.1 (−0.7 to +0.9) | 0.7 | −0.1 / −0.1 | 14.6 / 100% | No measurable effect |
| Price-drift skip, 0.5 point | no skip | +1.5 (+0.6 to +2.4) | +2.7 (+0.7 to +4.7) | 1.7 | −0.1 / −2.1 | 15.0 / 100% | **Hurts** |
| Research-gap skip, 4 points | no skip | −0.1 (−0.3 to +0.2) | −0.1 (−0.8 to +0.7) | 0.5 | +0.1 / 0.0 | 14.7 / 100% | No measurable effect |
| At most 15 matches | no limit | −1.6 (−2.3 to −1.0) | −2.6 (−4.2 to −0.8) | 1.3 | +0.1 / +1.6 | 23.2 / 100% | **Helps** |
| One pick per match | several allowed | −0.1 (−0.7 to +0.5) | −0.5 (−2.4 to +1.3) | 1.1 | −0.1 / +0.1 | 14.9 / 100% | Not shown (it could miss an effect of 1); keep, one bet per result |

"No measurable effect" means any effect is smaller than 1 lost bet per 100. The 0.75 safe bar is tested in D5. No rule was untestable, but the drift skip's history differs from the live version (D3), and UCL/UEL isn't in these
seasons at all.

The rules of the Lucky draw are in Part E (E2).

## 4. Part A: how the market rating is made

### The trace

Casa Pia v Braga, Primeira Liga, 30 November 2026, from the run of 18:49 UTC. The pick was Home +2.00 at 1.2597.

| Step | Function | Result |
| --- | --- | --- |
| Pinnacle's quotes | `price_edge_shortlist.pinnacle_quotes` | 1X2 7.45 / 4.40 / 1.49; over/under 2.5 2.01 / 1.89; main handicap |
| Margin removed | `market_implied.devig_three_way`, `devig_two_way` (power method) | 12.4 / 21.4 / 66.2%; Pinnacle's margin was 3.47% |
| Score grid fitted | `market_implied.fit` | home / draw / away 12.8 / 21.6 / 65.7%; won by 2+ goals 43.5%, by 3+ 20.3% |
| Narrow-margin correction | `price_edge_cagey_shortlist.cagey_basis`, `narrow_margin.corrected_tails` | 2+ goals 39.5%, 3+ 17.7%; home / draw / away 12.3 / 21.7 / 66.0% |
| No-loss on the line | `narrow_margin.price_distribution` | win 63.4%, refund 19.5%, loss 17.1%: no-loss 82.85% (80.36% before the correction) |
| Master's figure | `master_reconciliation.offer_row`, `classify`, `select` | `ranking_no_loss_probability` 0.8285, rank 2 |

My recomputed figure equals the stored one to ten decimals.

### A1. Unused ladder prices

Prices only, no results read: 176 domestic matches before 2 December with Pinnacle's full ladder.

- **The grid reproduces Pinnacle's ladder well.** With the same simple margin removal on both sides, it is within
  0.27 points on average on the lines you can take today.
- **On the lines the lists nominate, the rating sits 0.6 points below Pinnacle's own price** (−0.6 (−0.7 to −0.5); 232 lines, 149 matches).
  That is under the 1 point set in advance as the size that matters. The sign depends on how the margin is removed: with the
  simple method it is +0.6.
- **By line:** about half a point on every line up to +1.75, then 1.0 to 1.4 points on +2.00 to +2.50, where there are few lines.
- **By league:** largest in the Eredivisie (−1.2) and Bundesliga (−1.0), smallest in the Primeira Liga (−0.2).
- **By odds:** −0.6 at 1.20 to 1.30, −0.5 at 1.40 to 1.50, and close to zero near even money.
- **It would change few picks:** 29 of 671 eligible lines would cross the 0.75 bar on Pinnacle's own price.
- In UCL and UEL the rating sits 0.2 points above Pinnacle's own price (96 matches).

The full-ladder grid you asked for, and a simpler alternative, are specified in the January section.

### A2. Favourites, underdogs, home, away, plus and minus lines

Actual minus predicted no-loss, in points, on lines you can take today:

| Contrast | Development | Corrected interval | Validation |
| --- | ---: | ---: | ---: |
| Favourites minus underdogs | +1.7 (+0.2 to +3.4) | −0.5 to +4.0 | +1.5 (−1.6 to +4.9) |
| Home minus away | −0.9 (−2.3 to +0.5) | −2.8 to +1.0 | −0.3 (−4.3 to +3.7) |
| Plus lines minus level and minus lines | −1.2 (−2.5 to +0.2) | −3.0 to +0.7 | −1.8 (−4.2 to +0.9) |

**Not shown.** The rating may be about 1.5 points too low on favourites, in both periods, but it doesn't survive the
correction. The smallest gap this test could show is 3.0 points. If real, today's picks on favourites are a little
safer than they look, which costs you nothing.

### A3. Is the live gap of 4 points real?

**It looks like a good month.** The chain's own gap was +0.9 (−0.2 to +2.0) on development and −0.5 (−2.7 to +1.6) on
validation. Among all runs of 268 picks in a row (the live sample's size), 6% reached the live gap or more. A perfectly
calibrated rating would do so 4% of the time.

| Season | Picks | Predicted no-loss | Actual | Actual minus predicted, points |
| --- | ---: | ---: | ---: | ---: |
| 2022/23 | 1,328 | 79.2% | 77.7% | −1.5 (−3.4 to +0.2) |
| 2023/24 | 1,735 | 79.8% | 82.0% | +2.2 (+0.2 to +4.1) |
| 2024/25 | 1,694 | 79.8% | 81.2% | +1.4 (−0.2 to +3.1) |
| 2025/26 | 863 | 80.0% | 79.5% | −0.5 (−2.7 to +1.6) |

| League | Picks, dev | Actual minus predicted no-loss, points | Picks, val | Actual minus predicted |
| --- | ---: | ---: | ---: | ---: |
| Premier League | 517 | +1.5 (−2.1 to +5.0) | 118 | −0.4 (−6.3 to +5.8) |
| La Liga | 573 | −0.1 (−3.1 to +2.9) | 116 | +0.2 (−5.7 to +6.3) |
| Serie A | 617 | +1.0 (−1.9 to +3.8) | 113 | −3.3 (−13.8 to +5.6) |
| Bundesliga | 290 | −0.4 (−5.3 to +4.4) | 63 | +7.6 (+0.7 to +14.2) |
| Ligue 1 | 491 | 0.0 (−3.7 to +3.6) | 76 | −8.3 (−17.1 to +2.4) |
| Championship | 1034 | −1.0 (−3.7 to +1.5) | 157 | +1.2 (−6.3 to +9.2) |
| Eredivisie | 326 | +2.9 (−1.3 to +6.9) | 59 | −4.4 (−13.4 to +4.4) |
| Primeira Liga | 381 | +3.5 (+0.3 to +6.5) | 93 | +3.5 (−5.0 to +10.9) |
| Süper Lig | 528 | +3.3 (+0.1 to +6.2) | 68 | −1.8 (−11.8 to +9.6) |

**On real quotes:** the 78 graded domestic master picks before 2 December lost 24.4 per 100 against 23.1 predicted,
and the cagey tier's 173 lost 20.8 against 22.3. That is on level, in small samples.

The league gaps change sign between periods, so none is worth acting on. A shift in level alone would change no ranking
anyway; it would only move picks across the 0.75 bar.

### A4. Why doesn't the rating separate good from bad inside the master?

**Because the picks are all alike, not because the model is weak.** "Ranking" here is the chance that a pick that didn't lose was
rated above one that lost; 0.50 is a coin toss.

| Sample | Picks | Actual ranking | What a perfect rating would show (95% range) |
| --- | ---: | ---: | ---: |
| Every offer at 1.20 to 2.00, development | 77,067 | 0.638 | 0.632 |
| Master, development | 4,757 | 0.573 | 0.573 (0.553 to 0.593) |
| Master, validation | 863 | 0.542 | 0.572 (0.523 to 0.619) |
| Live master (weekly report) | 268 | 0.54 | 0.58 (0.49 to 0.66) |

Nine in ten master picks are rated between 70% and 85%. In a band that narrow, even a perfect model looks close to a coin toss.

### A5. What does an early price cost?

- **In accuracy:** the rating from the earlier quote is slightly worse than the closing one on development (log loss
  +0.0029 (+0.0017 to +0.0041)) and no different on validation (0.0000 (−0.0018 to +0.0019)).
- **In lost bets:** nothing measurable. Early minus late: 0.0 (−0.9 to +0.8) per 100 on development, +0.4 (−1.6 to +2.2) on validation.
- 7% of early picks had fallen below the 0.75 bar by the close. They lost 24 per 100 against 17 for the rest, which is what
  their closing rating says.

So a worse closing-line value on picks taken 8 or more hours early costs a little price, not more lost bets. The earlier
quotes here were collected on Friday or Tuesday afternoon, so they are usually more than 8 hours early.

## 5. Part D: the filters

The chain was rebuilt with the live functions on 10,050 matches. Prices away from the main line are built from Pinnacle's main
quotes at its live margins, so **returns in this part are not on real quotes**; whether a bet lost is real. The chain picks once per
match day at closing prices, and results at the earlier quotes are given where they matter.

### D1. Each rule alone

See the scorecard in section 3.

### D2. Nearby values

Lost bets per 100 at each value. Description only: no value here is a recommendation.

| Price-drift skip (points against) | none | 2.00 | 1.50 | 1.00 | 0.75 | 0.50 | 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 18.0 | 18.2 | 18.4 | 18.9 | 19.3 | 19.5 | 19.7 |
| Validation | 17.9 | 19.4 | 20.0 | 20.9 | 20.5 | 20.5 | 20.2 |

| Odds floor | 1.10 | 1.15 | 1.20 | 1.25 | 1.30 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 18.0 | 18.2 | 19.5 | 21.9 | 24.1 |
| Validation | 18.4 | 18.8 | 20.5 | 22.6 | 25.6 |

| Odds cap | 1.40 | 1.45 | 1.50 | 1.55 | 1.60 | 1.70 | 1.80 | 2.00 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 18.9 | 19.3 | 19.5 | 19.5 | 19.5 | 19.5 | 19.5 | 19.5 |
| Validation | 19.8 | 20.4 | 20.5 | 20.5 | 20.5 | 20.5 | 20.5 | 20.5 |

| Safe bar (with fill) | 0.70 | 0.725 | 0.75 | 0.775 | 0.80 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 19.5 | 19.5 | 19.5 | 19.5 | 20.1 |
| Validation | 20.3 | 20.3 | 20.5 | 20.5 | 21.4 |

| Research-fill floor | none | 0.70 | 0.725 | 0.75 | 0.775 | 0.80 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 19.7 | 19.6 | 19.6 | 19.5 | 19.4 | 19.5 |
| Validation | 20.7 | 20.6 | 20.6 | 20.5 | 20.5 | 20.7 |

| Home preference | none | 0.01 | 0.02 | 0.03 | 0.04 | 0.05 | always |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 19.4 | 19.3 | 19.5 | 19.5 | 19.4 | 19.4 | 19.7 |
| Validation | 20.4 | 20.3 | 20.5 | 20.5 | 20.6 | 20.6 | 20.5 |

| Research-gap skip (points) | none | 8 | 6 | 5 | 4 | 3 | 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 19.6 | 19.5 | 19.5 | 19.5 | 19.5 | 19.5 | 19.5 |
| Validation | 20.6 | 20.4 | 20.3 | 20.1 | 20.5 | 20.6 | 19.9 |

| Matches at most | 9 | 12 | 15 | 18 | 20 | no limit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 19.3 | 19.2 | 19.5 | 19.9 | 20.3 | 21.1 |
| Validation | 18.4 | 19.9 | 20.5 | 20.6 | 21.2 | 23.1 |

The odds floor and the match limit change smoothly, as real effects do. The drift skip also moves smoothly on development: the
stricter it is, the more picks lose. The others are flat. The safe bar looks flat too because fill picks
replace whatever it removes; D5 shows it without fill.

### D3. Does an earlier move against the bet predict a loss?

**No, not once the current price is known.** If it did, the drifted offers below would lose more than predicted.

| Move since the earlier quote, points | Offers, dev | Lost per 100 | Predicted | Offers, val | Lost per 100 | Predicted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2+ against | 3,677 | 23.1 | 23.7 | 543 | 21.0 | 23.4 |
| 1 to 2 against | 1,758 | 23.0 | 23.4 | 343 | 21.0 | 23.2 |
| 0.5 to 1 against | 1,081 | 23.2 | 23.5 | 199 | 23.1 | 23.6 |
| up to 0.5 against | 1,016 | 23.7 | 23.5 | 322 | 25.2 | 24.0 |
| up to 0.5 towards | 1,016 | 21.2 | 23.2 | 263 | 22.1 | 23.6 |
| 0.5 to 1 towards | 1,083 | 21.9 | 23.2 | 250 | 24.4 | 23.5 |
| 1+ towards | 6,096 | 22.3 | 23.3 | 973 | 24.6 | 23.1 |

- Weight of a one-point move beside the current rating: +0.005 (−0.010 to +0.019) on development and −0.024 (−0.057 to +0.007) on validation. A drift
  rule would need this to be clearly above zero.
- **Real quotes only** (the main handicap line where it didn't change, real prices both times): −0.004 (−0.026 to +0.019) on 10,790 offers, and
  −0.035 (−0.078 to +0.009) on validation. Same answer.
- **How the live version differs.** Live compares the opening price with the price at the run, often hours before kickoff. History
  compares a quote from a day or more before with the closing price. A move could in theory carry on between the run and kickoff,
  which history can't show. But an early price as such costs nothing measurable (A5).
- **Why the skip hurts instead of doing nothing:** its places go to lower-rated picks. The picks only the skip lets in lost 22.3 per 100;
  the ones it pushed out lost 17.7.

### D4. Overlap

| Rule | Nominations withdrawn (of 18,620) | By this rule alone | Of them, safe picks |
| --- | ---: | ---: | ---: |
| Price-drift skip | 7,601 | 5,998 | 4,813 |
| Research-gap skip | 1,720 | 401 | 548 |
| Research-fill floor | 1,507 | 405 | 0 |

- **The safe bar does most of the work.** It covers 99% of what the odds cap removes, 92% of the minus quarter and half lines,
  84% of the research-gap skip and all of the research-fill floor.
- **Nearly idle:** the odds cap (0.5% of what it removes is removed by it alone).
- **Could go with no loss of accuracy:** the odds cap, the research-fill floor (both once fill stops), the home preference, the
  research-gap skip, and the drift skip.
- **Checked together:** dropping every rule that passed the removal test on its own (those five, Asian handicap only, and the 1.20
  floor) gives −2.5 (−3.5 to −1.6) on development and −2.6 (−4.8 to −0.4) on validation. Nothing hidden appears when they go at the same time.

### D5. Safe picks against fill picks

| Master | Lost per 100, dev | Val | Change, dev | Change, val | Picks on a normal day (dev) | Normal days with nine (dev / val) | Passes the rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today (fills towards 15) | 19.5 | 20.5 |  |  | 14.6 | 100% / 97% |  |
| No fill, floor 0.75 | 18.0 | 19.5 | −1.4 (−2.0 to −0.9) | −1.0 (−2.1 to +0.1) | 13.7 | 95% / 95% | yes |
| No fill, floor 0.78 | 17.2 | 19.4 | −2.3 (−3.0 to −1.5) | −1.1 (−2.4 to +0.2) | 11.9 | 82% / 87% | no: too few picks |
| No fill, floor 0.80 | 16.6 | 18.2 | −2.9 (−3.9 to −1.9) | −2.3 (−4.7 to +0.2) | 9.1 | 56% / 58% | no: too few picks |
| No fill, floor 0.82 | 15.8 | 18.2 | −3.7 (−5.4 to −2.0) | −2.3 (−5.1 to +0.9) | 5.7 | 16% / 18% | no: too few picks |

A higher floor keeps lowering losses, as the rating predicts, but above 0.75 many days no longer reach nine picks. The
return doesn't improve with the floor.

### D6. New criteria

I proposed four, each with its reason fixed in the rule before testing. **None passes**, and none should be tried again as it stands.

| Idea | Change in lost bets per 100, dev | Validation | Smallest effect it could show | Picks and days with nine (dev) | Passes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rate each line by the lower of the market rating and Pinnacle's own price | 0.0 (−0.3 to +0.3) | +0.1 (−0.4 to +0.6) | 0.6 | 14.6 / 100% | no |
| Skip matches where Pinnacle's own quotes disagree | 0.0 (−0.1 to +0.1) | 0.0 (0.0 to +0.1) | 0.1 | 14.6 / 100% | no |
| Skip a team's first five matches | −0.1 (−0.4 to +0.2) | +1.2 (−0.1 to +3.0) | 0.5 | 13.3 / 91% | no |
| Skip matches with an unusually wide margin | +0.6 (+0.2 to +1.1) | 0.0 (−1.2 to +1.2) | 0.9 | 14.4 / 99% | no |

### D7. The ceiling

| Per normal match day | Predicted lost, dev | Actual, dev | Predicted lost, val | Actual, val | Average odds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nine best available (one per match) | 16.5 | 14.5 (12.9 to 16.2) | 16.5 | 19.0 (16.5 to 21.4) | 1.25 |
| Fifteen best available | 17.7 | 16.3 (14.9 to 17.6) | 17.6 | 18.2 (15.7 to 20.8) | 1.27 |
| The master's first nine | 17.8 | 17.4 (15.8 to 19.0) | 17.8 | 19.1 (15.1 to 23.0) | 1.27 |
| The whole master | 19.5 | 18.3 (16.9 to 19.7) | 19.3 | 21.6 (18.4 to 24.6) | 1.30 |

- **Arithmetic:** at odds of 1.20 and Pinnacle's margin on these lines, a bet that can't be refunded loses 19.7 times in 100. With a typical refund
  chance (20%) it loses 15.8 times.
- **So 16 to 18 per 100 is the realistic floor**, and today's master is 2 to 3 above the best fifteen. The first three findings close most of that.
- Going lower needs odds below 1.20 or fewer picks. No selection rule can do it at these prices.

## 6. Part E: Lucky picks

Today's rule was replayed on 716 match days with 200 random draws a day. One match day stands for one Lucky set.

### E1. Loss rates against what the ratings predict

| Days with nine picks | Development | Validation |
| --- | ---: | ---: |
| Days | 235 | 43 |
| Picks lost per 100 | 19.3 (17.7 to 20.9); predicted 19.2 | 21.5 (17.7 to 25.6); predicted 19.0 |
| Trebles lost per 100 | 47.2 (44.0 to 50.5); predicted 47.3 | 51.2 (43.5 to 58.5); predicted 46.9 |
| Return per treble | −4.4% | −15.6% |

The ratings predict both almost exactly on development. On validation a little more was lost than predicted, within chance. **About 47 trebles in 100 lose, as three legs at about 19 lost per 100 must.** The first live trebles
(3 won of 3 in the weekly report) say nothing yet.

### E2. Does each step help?

Only on days with more than nine master picks does the draw choose anything.

| Step | Picks lost per 100 with it minus without, dev | Corrected interval | Validation | Smallest effect it could show | Trebles lost, dev |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both-agree picks first | +0.6 (+0.1 to +1.1) | −0.2 to +1.4 | 0.0 (−1.9 to +2.0) | 1.0 | +1.4 (+0.2 to +2.7) |
| Plus lines first | +0.5 (−0.3 to +1.4) | −0.7 to +1.8 | +0.2 (−2.1 to +2.4) | 1.6 | +1.2 (−0.6 to +3.1) |
| Home preference | 0.0 (0.0 to 0.0) | 0.0 to 0.0 | 0.0 (0.0 to 0.0) | 0.0 | 0.0 (0.0 to 0.0) |
| `xi_value` and `referee` weights | +0.1 (0.0 to +0.2) | −0.1 to +0.2 | +0.1 (−0.1 to +0.3) | 0.2 | +0.2 (0.0 to +0.4) |
| Lucky's own drift check | 0.0 (0.0 to 0.0) | 0.0 to 0.0 | 0.0 (0.0 to 0.0) | 0.0 | 0.0 (0.0 to 0.0) |

**None helps.** The drift check skips no pick at all after the master's own stricter skip. If you remove the master's skip, remove this one too:
with only the master's removed, Lucky losses fall by 1.7 per 100 on development and 1.1 on validation; with both removed, by 1.9 and 3.0.

### E3. What does the randomness cost?

| Way of drawing | Picks lost per 100, dev | Val | Trebles lost per 100, dev | Val | Treble return (dev / val) | Average odds | Randomness left |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today | 19.0 | 21.8 | 46.9 | 51.2 | −5.0% / −16.9% | 1.294 | 70% of the nine best |
| Nine best, random trebles | 17.0 | 18.9 | 42.4 | 46.7 | −1.6% / −12.6% | 1.273 | the grouping only |
| Nine drawn from the best 11 | 17.5 | 20.2 | 43.3 | 48.9 | −1.1% / −15.1% | 1.283 | some |
| Nine drawn from the best 13 | 18.0 | 20.6 | 44.5 | 49.1 | −2.2% / −14.7% | 1.291 | more |
| Today's groups, no extra pool | 18.8 | 21.7 | 46.8 | 51.3 | −5.4% / −17.9% | 1.290 | less |

- **The cost comes from the group order, not the random pool.** Taking the extra pool away inside today's groups changes nothing.
- **The cheapest way to keep randomness** is to draw by rating and make only the trebles random. It costs nothing in picks lost.
- **If you want the picks themselves to vary,** draw nine at random from the eleven best. It costs about half a pick per 100 on development and
  1.3 on validation. The two "drawn from" rows were added after the first results were read, so treat them as description.

### E4. Six or nine, doubles or trebles, random or grouped

Days with nine picks.

| Bet shape | Bets lost per 100, dev | Val | Return per unit, dev | Val | Longest losing run, typical | Longest over all draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nine picks, three trebles (today) | 47.2 | 51.1 | −4.4% | −15.5% | 8.5 | 12 |
| Six picks, two trebles | 46.5 | 49.8 | −3.5% | −15.3% | 7.0 | 13 |
| Nine picks, doubles and a single | 34.8 | 38.5 | −2.9% | −11.1% | 5.0 | 9 |
| Nine singles | 19.3 | 21.5 | −1.5% | −5.6% | 4.0 | 7 |
| Nine picks, safest grouped together | 47.1 | 52.6 | −4.7% | −19.0% | 10.0 | 10 |

- **Six against nine:** no measurable difference in trebles lost, −0.7 (−2.7 to +1.0) on development and −1.3 (−5.9 to +3.8) on validation.
- **Doubles against trebles:** a clear difference, but arithmetic (finding 5).
- **Safest three together:** no gain (−0.1 (−1.4 to +1.3) on development). The safest treble did best on development (39 lost per 100) and worst on validation (58).

Losing runs are counted in bets, and doubles make five bets a day instead of three.

### E5. Do legs lose together?

| Pairs | Number, dev | Correlation above other pairs, dev | Validation | Smallest it could show |
| --- | ---: | ---: | ---: | ---: |
| Same league | 5,101 | +0.009 (−0.021 to +0.042) | +0.003 (−0.054 to +0.075) | 0.06 |
| Same kickoff time | 3,765 | +0.002 (−0.030 to +0.036) | +0.015 (−0.048 to +0.103) | 0.06 |
| Same line type | 12,890 | −0.001 (−0.024 to +0.022) | −0.038 (−0.083 to +0.014) | 0.04 |

**No more than chance.** Random grouping is fine; there's no need to spread leagues, kickoff times or line types across trebles.

### Lucky picks after the Part D changes

Description, all days with picks:

| Lucky picks when | Lost per 100, dev | Val | Change, dev | Change, val | Bets lost, change, dev | Bets lost, change, val | Average odds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today | 20.1 | 20.5 |  |  |  |  | 1.31 |
| No drift skip in the master or in Lucky | 18.2 | 17.5 | −1.9 (−3.0 to −0.8) | −3.0 (−5.8 to −0.7) | −2.7 (−5.0 to −0.7) | −4.2 (−9.2 to +0.2) | 1.30 |
| No fill in the master | 18.8 | 20.0 | −1.3 (−2.0 to −0.7) | −0.5 (−1.5 to +0.4) | −3.0 (−4.2 to −1.7) | −1.7 (−4.3 to +0.7) | 1.30 |
| Both | 17.6 | 17.5 | −2.4 (−3.6 to −1.4) | −3.0 (−5.7 to −0.6) | −3.9 (−6.3 to −1.7) | −4.9 (−10.0 to 0.0) | 1.29 |
| Both, and the nine best drawn | 16.6 | 17.8 | −3.4 (−4.7 to −2.3) | −2.7 (−4.7 to −0.8) | −5.8 (−8.4 to −3.3) | −2.7 (−6.5 to +1.3) | 1.28 |

## 7. Part C: UCL and UEL

No price history exists for European matches before 3 November 2026, so C1 and C4 rest on live captures only. The configs hold no lock on
UCL/UEL matches from 13 October 2026. With only 3 matchweeks, matches were resampled instead of weeks.

### C1. Which correction?

81 matches (34 UEFA Champions League and 47 UEFA Europa League), 739 offers at odds of 1.20 to 2.00:

| Correction | Prediction error (log loss, lower is better) | Error minus today's | Matches |
| --- | ---: | ---: | ---: |
| Today's (D) | 0.6121 | | 81 |
| The domestic one (D_pow2) | 0.6166 | +0.0045 (+0.0009 to +0.0082) | 81 |
| None | 0.6156 | +0.0035 (−0.0011 to +0.0078) | 81 |

**Keep today's.** The domestic correction looks slightly worse here, but 81 matches can't settle it; the rule asks for 300. On the lines you can
bet today, 7 points fewer bets lost than predicted (80 matches), whichever correction is used.

### C2. A separate step per line family for the European research model

Not tried before: earlier work used one slope for all lines, or carried nothing over. I tested it as the rule specified, each family's step shrunk towards no change, on the
fixed menu of lines (no European prices exist).

| | Development | Validation |
| --- | ---: | ---: |
| Matches | 1,094 | 188 |
| Gain in log loss, thousandths (above zero is better) | −0.4 (−2.4 to +1.9) | −0.9 (−3.6 to +2.0) |
| Slope on plus lines, before and after | 0.84, 0.93 | 1.34, 1.54 |
| Slope on level and minus lines, before and after | 0.70, 0.75 | 0.89, 1.05 |

**It fails.** There's no gain in either period, and on validation it pushes plus lines further from 1. The reason is useful: the flat plus lines you mention (slope about 1.44)
come from the few hundred matches since August 2023. Over all 1,094 development matches the slope is 0.84, the opposite problem. The pattern isn't
stable enough to correct.

### C3. Can the domestic structure carry over?

Not yet. Missing:

1. **Prices.** There are no historical European odds, so there are no real betting events to fit or judge on, only a fixed menu of lines.
2. **Matches.** The domestic scale and steps rest on more than 8,000 matches; Europe has 1,094 on development and 188 on validation.
3. **Fresh FotMob data for every club.** Many European opponents play in leagues outside the collector, so their recent form isn't stored.
4. **A supremacy scale of its own.** The domestic 0.896 corrects the domestic model's goal rates. The European model builds rates differently.
5. **A release gate.** `release-gate-v2.1` covers domestic candidates only.
6. **Unused test data.** The European holdout can be scored once per candidate, and holds fewer than 300 matches.

### C4. A stricter bar for European picks?

| Live graded picks | European: picks | Lost per 100 | Predicted | Domestic before 2 Dec: picks | Lost per 100 | Predicted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Master | 48 | 14.6 (4.2 to 25.0) | 21.9 | 78 | 24.4 (15.4 to 34.6) | 23.1 |
| Cagey tier | 65 | 13.8 (6.2 to 23.1) | 22.9 | 173 | 20.8 (15.0 to 26.6) | 22.3 |
| Research list | 42 | 28.6 (16.7 to 42.9) | 26.8 | 158 | 25.9 (19.6 to 32.9) | 27.7 |

**No.** European market picks have lost less than predicted so far. The samples are small, so this doesn't show they are safer either. The research list
is the only one that lost at about its predicted rate, on 42 picks. If you ever want more caution, start there.

## 8. Part B: the domestic research model

### B1. From goal rates to no-loss, and the fallback

1. **Goal rates.** Two models give expected goals, one from results only and one that adds FotMob xG. They are blended (80% weight on
   the xG one) where both teams' FotMob data are fresh (`research_no_loss_live._block`).
2. **Fallback.** Without fresh FotMob data, the results-only rates are used alone.
3. **Scale.** The difference between the teams is multiplied by 0.896, total goals kept (`research_no_loss_live.a2_block`).
4. **Grid, then a step per line type.** The score grid gives a no-loss chance per line, adjusted by a fitted step per handicap family
   (`research_no_loss_live.calibrated`). No odds enter at any point.

"Extra error" below is how much worse than the market rating the research rating predicts, in log loss times 1,000. Above zero is worse.

| League | Fallback share 2023/24, 2024/25, 2025/26 | Extra error against the market, dev | Validation | Research slope (dev / val) |
| --- | ---: | ---: | ---: | ---: |
| Premier League | 21% / 4% / 4% | +8.7 (+2.7 to +14.6) | −2.2 (−17.9 to +12.3) | 0.96 / 1.21 |
| La Liga | 21% / 4% / 8% | +11.8 (+6.1 to +17.4) | +5.4 (−6.8 to +16.6) | 1.13 / 1.30 |
| Serie A | 21% / 2% / 4% | +11.5 (+5.9 to +16.8) | +14.4 (+6.6 to +22.0) | 1.13 / 0.89 |
| Bundesliga | 22% / 0% / 0% | +13.1 (+4.3 to +22.0) | +24.9 (+9.3 to +41.0) | 0.74 / 0.54 |
| Ligue 1 | 24% / 8% / 0% | +5.9 (−1.0 to +12.7) | +0.5 (−12.6 to +14.2) | 0.91 / 1.02 |
| Championship | 15% / 5% / 0% | +6.0 (+1.1 to +10.7) | +14.3 (+2.3 to +29.5) | 1.01 / 0.86 |
| Eredivisie | 24% / 5% / 0% | +12.7 (+4.7 to +21.3) | +10.5 (−9.7 to +30.9) | 0.74 / 0.87 |
| Primeira Liga | 23% / 3% / 5% | +15.0 (+7.0 to +23.6) | +10.1 (−6.9 to +24.0) | 0.93 / 1.06 |
| Süper Lig | 21% / 2% / 0% | +18.0 (+9.9 to +26.1) | +17.8 (+1.4 to +35.1) | 0.73 / 0.79 |

- **How often the fallback runs:** every match in 2022/23 (no FotMob data stored), 21% in 2023/24, 4% in 2024/25 and 2.5% in 2025/26.
- **How much worse it is:** not shown. Within the same league and season the extra error was +7.4 (−1.4 to +17.7) on development and
  −8.5 (−59.4 to +24.6) on validation (39 matches). It leans one way, then the other, so nothing is
  settled.

### B2. Where is it weakest?

**Everywhere, by about the same amount:** +10.8 (+8.5 to +13.2) on development and +10.2 (+5.4 to +15.0) on validation. The Süper Lig and Bundesliga are the weakest
leagues in both periods. A slope below 1 means the ratings are too confident; it is lowest at level handicap and on lines of +2.00 or more.

| Line | Extra error, dev | Validation | Research slope (dev / val) | Market slope (dev / val) |
| --- | ---: | ---: | ---: | ---: |
| +2.00 and more | +8.3 (+0.8 to +16.7) | +8.9 (−7.0 to +24.7) | 0.58 / 0.46 | 0.92 / 0.74 |
| +1.00 to +1.75 | +9.4 (+6.4 to +12.4) | +11.8 (+5.5 to +17.7) | 0.92 / 1.02 | 1.00 / 1.19 |
| +0.25 to +0.75 | +12.3 (+8.6 to +16.1) | +8.4 (+2.0 to +14.1) | 0.98 / 0.81 | 1.16 / 0.96 |
| 0 | +9.9 (+6.4 to +13.2) | +9.7 (+3.1 to +17.3) | 0.63 / 0.64 | 1.05 / 1.15 |
| minus lines | +11.4 (+7.4 to +15.7) | +12.0 (+5.0 to +18.9) | 0.80 / 1.17 | 1.00 / 1.32 |

| Group against the rest | Extra error, dev | Corrected interval | Validation |
| --- | ---: | ---: | ---: |
| Promoted teams | +3.7 (−2.6 to +10.6) | −5.8 to +13.2 | +0.7 (−8.8 to +10.6) |
| First five matches | +10.3 (−2.3 to +23.5) | −8.0 to +28.6 | +9.2 (−4.2 to +17.2) |
| Three or fewer days of rest | +0.7 (−5.8 to +7.0) | −8.4 to +9.7 | −0.4 (−10.5 to +11.1) |
| Plus lines | −0.2 (−3.1 to +2.8) | −4.5 to +4.1 | −1.6 (−7.1 to +3.6) |
| Championship | −6.0 (−10.9 to −0.9) | −13.2 to +1.3 | +4.9 (−8.2 to +22.0) |
| New manager (description) | −2.8 (−8.9 to +3.4) | not tested | −3.4 (−12.5 to +5.6) |

No group passes. Early season is the largest gap, but the test could only have shown 24. Stored FotMob records name coaches, so I could check the first
five matches under a new one: no sign of extra error.

### B3. Does any idea add information beside the market rating?

| Idea | Weight beside the market rating, dev | Validation | Effect of a typical difference, no-loss points (dev) | Smallest effect it could show |
| --- | ---: | ---: | ---: | ---: |
| Squad value gap | +0.03 (−0.02 to +0.07) | +0.05 (−0.01 to +0.10) | +0.7 | 2.1 |
| Extreme fatigue | −0.14 (−0.29 to −0.01) | +0.09 (−0.22 to +0.65) | −3.1 | 5.5 |
| Weakened expected line-up | +0.21 (−0.10 to +0.51) | +0.27 (−0.39 to +0.86) | +0.7 | 1.9 |

**None does.** Each weight would need to be clearly above zero. Squad value (open item 19) and weakened line-ups lean the right way in both periods, worth about half a point to
a point. Extreme fatigue (open item 14) leans the wrong way on development, on 364 matches.

### B4. Can the stored history answer it?

About 2,830 domestic matches are played a season.

| Idea | In history? | Matches needed | When |
| --- | --- | ---: | --- |
| Squad value | Partly: 2 points could be shown, 1 point can't | about 23,800 to show 1 point | about six more seasons |
| Weakened line-up | The same | about 20,100 to show 1 point | about five more seasons |
| Extreme fatigue | No: too few such matches | about 18,700 to show 3 points | about four more seasons |
| Absences before kickoff | No: captured only since 8 December 2026 | about 5,500 to show 2 points | late 2028 |
| New manager | Yes, as description: nothing seen | | |

An effect worth 1 point on a typical match would change few picks, so none of these is worth waiting for.

### B5. What is research's best job today?

**A second opinion to look at. Not a rater, and not a tie-breaker.**

- **Not a rater:** the market's rating is better, and mixing research in was already tested and adds nothing.
- **Not a tie-breaker:** putting "both agree" picks first in Lucky doesn't lower losses (E2).
- **Barely a warning flag:** the research-gap skip has no measurable effect (D1).
- **Its nominations are harmless.** Building the master from market nominations alone changes lost bets per 100 by +0.1 (−0.2 to +0.3) on development and
  +0.1 (−0.3 to +0.6) on validation. That is close enough to zero to call "no effect".
- A master from research nominations alone loses 0.9 fewer per 100, but only because its 0.75 floor allows no fill, and it leaves far fewer days with nine picks. Finding 3 gets that gain directly.

## 9. The January rerun

**Short version: don't spend a holdout in January.** Nothing found here needs one. The first three findings already stand on past seasons that never
informed the December rules, and the handicap-ladder candidates are too small to show up in one holdout. January is worth using for a price-only
check of the ladder and for counting how the live picks do after the changes.

### What the new data can answer, and when

A fair test needs 300 matches and six weeks.

| Question | Data | Earliest date | Enough? |
| --- | --- | --- | --- |
| J0. Do real ladder prices still agree with the grid? (prices only, no results) | Line history of Championship, UCL and UEL matches, which no holdout covers | 29 January 2027 | Yes, for prices |
| J1, J2. Is a rating read from the whole ladder better? | Eight domestic leagues from 10 December 2026 (cagey refit forward holdout) | 29 January 2027 | No: see below |
| J3. The full-ladder rerun of the handicap reliability study (your decision of 14 December) | Line history of the eight leagues | 29 January 2027 | For levels per line, roughly; for candidates, no |
| J4. Do drifted offers lose more, live? | The weekly report's skipped-offer table or, if you remove the skip, picks split by their recorded price move | mid-March 2027 at the earliest, for a 10-point difference (about 250 matches) | Not in January |
| J5. Which correction suits Europe? | Graded UCL and UEL matches | about autumn 2027 (300 matches) | Not in January |

- **Why 29 January and not 25 January.** Your prompt counts six weeks of line history from 14 December. The coverage log shows none of that day's 12
  hourly snapshots were recorded; full coverage starts on 18 December. Six weeks from then is 29 January 2027.
- **Winter breaks:** count the matches first. Forward holdout 2 (from 2 December) reaches six weeks on 13 January and the cagey refit forward holdout (from
  10 December) on 21 January, but several leagues pause, so 300 matches may come later.

### Candidates, frozen now

| Name | Frozen specification | Measure | Holdout it would use | Needs your approval |
| --- | --- | --- | --- | --- |
| **J1, half-line rating** | A line's no-loss is Pinnacle's own margin-free chance (power method, two-way) that the same team covers the half line just above it: line L reads the price of floor(L) + 0.5, so +1.00 and +1.25 read +1.50, and 0 reads +0.50. If that half line isn't quoted on both sides, today's rating is used. Nothing is fitted. | No-loss log loss against today's rating on nominated lines; then lost bets per 100 of the master | Cagey refit forward holdout, once | Yes |
| **J2, full-ladder grid** (the one you asked for) | Today's grid fit with the same 1X2 and totals targets and the power method, but every handicap line within one goal of the main line, quoted on both sides, as a target. The handicap lines share today's single handicap weight equally. Read **without** the narrow-margin correction, which was fitted on another grid and may not be used on this one. | The same | The same, as a separate candidate | Yes |
| **J3, reliability rerun** | `evaluation/ah_reliability/rule.md` unchanged (same bands, odds window, candidates K1, L1 and R1), with real ladder prices in place of rebuilt ones | As that rule | Forward holdout 2, if K1, L1 or R1 are scored. A levels-only rerun scores no candidate but still opens locked matches | Yes, and a rule saying which, committed first |

There's no European candidate: the per-family step failed (C2), and so did every earlier one.

**Why I'd skip J1 and J2.** The two ratings differ by about 1 point on a typical line. Even if the ladder is exactly right, that is worth about 0.0003 log loss
per offer. One holdout of 300 to 640 matches can only show 0.0024 or more. It would take tens of thousands of matches. The uncorrected grid of J2 also starts
1.3 points away from Pinnacle's own prices on nominated lines.

**One more catch.** Only the cagey refit forward holdout has live Pinnacle ladders, and you reserved it for a refit of the correction. J1 and J2 aren't refits, so
scoring them there would need you to widen its purpose first.

**What needs no approval:** J0, J4 and J5 while they only count; they read no locked match. **What does:** J1, J2 and J3, because each reads locked matches,
and a holdout is scored once per candidate.

### Commands

Run from the repository root. The first block works today.

```bash
# Is the line history complete? "recorded" should equal "expected" from 18 December on
tail -45 football_output_v2/line_history/coverage_log.jsonl

# J4, J5 and the live results after any change: the weekly report
python performance_tracking.py review --api-key-source environment
python workflow_checks.py reports

# This audit again (the European build alone takes about 25 minutes on eight cores)
python scripts/research_calibration_fix.py --stage build --cache CALFIX.pkl
python scripts/pipeline_tightening.py build --calfix CALFIX.pkl --cache TABLES.pkl
python scripts/pipeline_tightening.py facts --cache TABLES.pkl
python scripts/pipeline_tightening.py captures --captures CAPTURES.pkl
python scripts/pipeline_tightening.py a --cache TABLES.pkl --captures CAPTURES.pkl
python scripts/pipeline_tightening.py d --cache TABLES.pkl
python scripts/pipeline_tightening.py e --cache TABLES.pkl
python scripts/pipeline_tightening.py c --captures CAPTURES.pkl --europe-cache EUROPE_FOLDER
python scripts/pipeline_tightening.py b --cache TABLES.pkl
python scripts/pipeline_tightening.py together --cache TABLES.pkl
python scripts/pipeline_tightening.py check
```

These need a small piece of code first, so there's no command to run yet:

- **J0** (built on 24 December 2026: `python scripts/january_ladder_check.py`, [rule](../january_ladder_check/rule.md)): the `captures` stage stops at 2 December for domestic matches. It needs an option to read Championship matches after that date. It must keep
  refusing the eight leagues.
- **J3:** `scripts/ah_reliability.py --cache BUILD.pkl --stage development` reads a build made by `scripts/master_reliability.py --stage build --cache BUILD.pkl` from
  football-data.co.uk files. A build from the line history has to be written, after the rule.
- **J1 and J2:** a harness candidate, a rule, and a declaration under `release-gate-v2.1` naming the holdout. Only then would the scoring command be
  `python evaluation_harness.py --declaration FILE --output FOLDER`. Don't run it before you approve the declaration.

## 10. Already settled, not run again

I found no error that would reopen any of these.

| Study | Result | Link |
| --- | --- | --- |
| Research beyond the market | Nothing measurable; where the two disagree, results land on the market's side | [report](../a2_beyond_market/report.md) |
| Blending market and research | Research's weight was never clearly above zero | [report](../ah_blend/report.md) |
| K1 per-band calibration, L1 main-line anchor, R1 research per-band | All three fail on development | [report](../ah_reliability/report.md) |
| S1 margin sharpening | About the same as today | [report](../cagey_margin_sharpen/report.md) |
| Monthly refit of the correction | About the same as today | [report](../cagey_refit/report.md) |
| Drift of the correction | No clear drift | [report](../cagey_drift/report.md) |
| Master fill ranking, fill floor, more nominations | No candidate qualified. Its fill floor was 0.60 for step 2; finding 3 asks a different question, no fill at all | [report](../master_reliability/report.md) |
| Heads-up facts as rules | Not shown, on 138 picks | [report](../heads_up_predictive/report.md) |
| FotMob facts as rules | No reliable fact against a pick, and no role improves the master | [report](../fotmob_phase10/reliability/report.md) |
| Mismatch tightness | No group is profitable with its interval clear of zero | [report](../mismatch_tightness/report.md) |
| Line ceiling | Evaluation only; no rule came from it | [report](../line_ceiling/report.md) |
| Strong-team master | No measurable difference offline; dormant since 28 November | [plan, Phase 4c](../../docs/plan.md) |
| Cagey-first master | Not distinguishable from today's master; dropped | [plan, Phase 8](../../docs/plan.md) |
| C7, C8 | C7 dropped; C8 not released (away calibration slope) | [report](../c7_c8_rate_calibration/report.md), [holdout](../holdout_c8/outcome.json) |
| C9 | Not released (both calibration slopes) | [holdout](../c9_forward_holdout/outcome.json) |
| C6R, rest and congestion | Failed its choice rule | [report](../c6_rest/report.md) |
| C6F-xG | Failed calibration on validation | [report](../c6f_xg/report.md) |
| European CE3n-xg, CE3n-NL | Both worse than today's | [report](../research_no_loss_model/europe/report.md) |

## 11. Decisions for you

1. **Remove the price-drift skip from the master and from Lucky picks?** Yes, both together. It's the largest and safest gain here.
2. **Stop filling the master below 0.75?** Yes. The list will be shorter on quiet days, which is the point.
3. **How should Lucky picks be drawn?** Take the nine highest ratings and make only the trebles random. If you want the picks to vary too, draw nine
   from the best eleven.
4. **Keep the 1.20 odds floor?** Yes, unless losing fewer bets matters more to you than the size of each win. Going back to 1.15 should save about 1.3 lost
   bets per 100 at the same return.
5. **Trebles or doubles?** Doubles, if long losing runs bother you: 35 lost per 100 instead of 47, with smaller payouts. Otherwise keep trebles. Neither changes
   how good the picks are.
6. **Remove the idle rules** (research-gap skip, home preference, odds cap, research-fill floor)? Yes, but after 1 to 3, in one separate change.
7. **January:** approve the price-only ladder check (J0), and leave every holdout closed? Yes.
8. **UCL and UEL:** leave as they are until about 300 matches are graded? Yes.

If you do 1 to 3, change them together and let the weekly report judge the result. After 150 graded picks it can tell a 10-point difference, not a 2-point one, so
judge these changes on the evidence above, not on the first weeks.

## 12. Notes on method

**What is in sample.** The narrow-margin correction and the research model were fitted on development, so levels there flatter both. Validation has been read by earlier
studies. No December threshold was chosen on either period, so the comparisons between chains are fair tests of those rules.

**Careful readings I chose**

- *Graded picks before 2 December.* These domestic matches also lie in the first forward holdout. I read only the committed graded pick files, scored no model on them, and
  joined no result to the archived quotes in A1.
- *Real quotes.* At odds up to 1.50, no historical handicap line is a real quote. The repeats on real quotes are therefore the main line in D3 and the live picks
  in A3 and C4.
- *One selection per match day,* at closing prices. Live makes several runs a day.
- *UCL and UEL aren't in the historical chain,* so live match days hold somewhat more matches than these.
- *Facts for the Lucky weights* were taken at noon UTC. Locked UCL matches are missing from the rest counts.
- *Europe:* matches were resampled instead of weeks, because there are only 3 matchweeks.

**Added after the first results were read** (description only, no verdict rests on them alone): the combined tables in sections 1 and 6, and the "drawn from the best 11 or 13"
rows in E3.

**Where your prompt and the repository differ:** the line history has no snapshots for 14 December, and the release gate doesn't cover UCL or UEL.

**Checks passed**

- The traced match reproduces its stored rating to ten decimals (A, trace).
- The rebuilt master equals the earlier study's (`a2_beyond_market`) pick for pick, and the rebuilt offers match its ladder function on 1,314 offers.
- The Lucky replay equals `lucky_picks.tiered_draw` on sampled days.
- Every leakage counter is zero: no locked match was built or read.
- A separate recheck recomputed 64 headline figures from the saved pick files with other random draws: all 64 agree (`pipeline_tightening.py check`).
- The 16 tests in `tests/test_pipeline_tightening.py` pass.

**How many tests.** 51 comparisons were counted across the parts, and intervals were corrected within each part. The two strongest findings (1 and 3) stay clear of zero even if
corrected for all 51; finding 2 doesn't.
