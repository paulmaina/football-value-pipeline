# Out-of-date Pinnacle prices

23 December 2026. Report only: nothing live was changed, no locked holdout was opened, no declaration was written. The rule for a
"doubtful" match and the meaning of each verdict were committed before any result was read: [rule.md](rule.md)
(commit `2e296e898`).

## 1. The answer

**The problem is real, but it changes none of your live settings. Both rules you changed on 22 December stand.**

- **It is the closing prices.** After 23 July 2025, Pinnacle's closing 1X2 differs from Bet365's by more than 2 points in 24.6% of
  matches, against 8.8% before. Those are exactly your figures. Totals (2.1% to 18.2%) and handicaps (1.3% to 21.8%) went the same way.
- **The early prices look normal.** football-data.co.uk says they are out of date too, but the gaps to Bet365 hardly moved.
- **It is mostly August to October 2025.** From November the gaps are close to normal.
- **All of validation falls after that date, and none of development does.** Development (August 2022 to June 2025) is sound.
- **The bad prices didn't measurably mislead.** Set against the results, Pinnacle's closing prices still predicted no worse than Bet365's.

I reran 25 findings with Bet365's closing prices and again without the doubtful matches:

| Verdict | Findings | Which |
| --- | ---: | --- |
| Stands | 22 | Both 22 December rules, the A2 checks, the ratings, the Lucky changes and the rest |
| Weaker | 2 | D_pow2's gain on validation; the 15-match limit |
| Needs redoing | 1 | The monthly refits of the correction. The rerun here is the redo, and the answer is still "don't refit" |

"Lost" below means a bet that ends below zero; a refund is not a loss. Figures in brackets are 95% intervals from resampling
whole weeks.

## 2. The two rules changed on 22 December

Change in lost master picks per 100. Below zero means fewer lost bets.

| Prices used | Matches | No price-drift skip | No fill below 0.75 | Both |
| --- | ---: | ---: | ---: | ---: |
| Validation, as published | 1,550 | −2.7 (−4.7 to −0.7) | −1.0 (−2.1 to +0.1) | −3.0 (−5.0 to −0.9) |
| **Validation, Bet365's closing prices** | 1,549 | −3.0 (−5.2 to −0.9) | −1.6 (−2.8 to −0.5) | −3.7 (−5.8 to −1.5) |
| **Validation, doubtful matches left out** | 920 | −4.3 (−6.4 to −1.9) | −2.8 (−4.7 to −1.1) | −5.2 (−7.5 to −2.8) |
| Development, as published (sound prices) | 8,500 | −1.5 (−2.4 to −0.6) | −1.4 (−2.0 to −0.9) | −1.9 (−2.8 to −1.0) |
| Development, Bet365's closing prices | 8,464 | −1.9 (−2.9 to −1.0) | −1.4 (−2.0 to −0.9) | −2.1 (−3.0 to −1.2) |

- **No price-drift skip: stands.** This was the rule most at risk, because a stale closing price could look like a price that hadn't moved.
  It holds in every row, and each interval is clear of zero.
- **No fill below 0.75: stands.** It was not quite clear on validation as published. It is clear in both reruns.
- **Don't read the larger "left out" figures as a larger gain.** Leaving out 40% of the matches makes each day shorter, and that alone changes
  the lists. Leaving out the same number at random gives −3.2, −2.4 and −4.0 on average.
- **The level holds too.** With both changes the master lost 17.5 per 100 as published, 17.4 with Bet365's prices and 18.1 with doubtful
  matches left out. The rating predicted 18.2, 18.2 and 18.9.

## 3. How big the problem is

Nine domestic leagues, seasons 2022/23 to 2025/26. "Before" is about 9,850 matches and "after" about 1,600, from 8 August 2025 to
15 January 2026. A gap is the largest difference between the two bookmakers' chances once their margins are removed, in points.

| Price | Over 2 points: before | after | Over 5 points: before | after | Average gap: before | after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early 1X2 | 8.7% | 5.7% | 0.0% | 0.0% | 1.07 | 0.98 |
| Early over/under 2.5 | 1.3% | 1.6% | 0.1% | 0.2% | 0.58 | 0.61 |
| Early handicap | 0.6% | 1.8% | 0.0% | 0.1% | 0.38 | 0.45 |
| **Closing 1X2** | 8.8% | **24.6%** | 0.1% | 2.8% | 1.07 | 1.54 |
| **Closing over/under 2.5** | 2.1% | **18.2%** | 0.2% | 2.1% | 0.60 | 1.20 |
| **Closing handicap** | 1.3% | **21.8%** | 0.1% | 4.3% | 0.40 | 1.38 |

**The fault is Pinnacle's, not Bet365's.** Betfair Exchange is a third opinion, available from 2024/25. Pinnacle's closing gaps to Betfair
grew from 4.4% to 18.8% (1X2), 3.1% to 14.3% (over/under) and 2.6% to 17.6% (handicap). Bet365's own gaps to Betfair barely changed.

**It looks like old prices, not random errors.** When Bet365's 1X2 price moves by 1 point between early and closing, Pinnacle's used to move
0.94 on average. After July 2025 it moves 0.69. Over/under fell from 0.90 to 0.67, and handicap from 0.94 to 0.63.

### By month

Share of matches with a gap over 2 points. The 2024/25 season is the normal level.

| Month | Early 1X2 | Early O/U | Early handicap | Closing 1X2 | Closing O/U | Closing handicap | Doubtful |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024/25 | 8.7% | 0.7% | 0.5% | 8.6% | 1.7% | 1.0% | 17% |
| August 2025 | 6.2% | 0.7% | 0.0% | 45.2% | 33.2% | 45.2% | 65% |
| September | 9.5% | 2.5% | 2.8% | 33.0% | 29.2% | 31.2% | 57% |
| October | 5.8% | 2.1% | 5.5% | 31.2% | 22.4% | 32.9% | 53% |
| November | 3.7% | 0.4% | 0.0% | 13.2% | 7.1% | 6.8% | 23% |
| December | 3.6% | 1.2% | 0.0% | 8.4% | 6.6% | 3.9% | 21% |
| January 2026, to the 15th | 5.7% | 4.3% | 2.9% | 14.6% | 7.4% | 6.6% | 22% |

### By league

Share with a gap over 2 points, before → after, in percent.

| League | Early 1X2 | Early O/U | Early handicap | Closing 1X2 | Closing O/U | Closing handicap | Doubtful after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Premier League | 4.1 → 1.4 | 1.9 → 0.0 | 0.2 → 1.0 | 5.4 → 20.5 | 2.4 → 16.7 | 1.3 → 17.6 | 37% |
| La Liga | 5.2 → 5.8 | 1.1 → 2.7 | 0.4 → 2.1 | 6.4 → 17.0 | 2.5 → 15.4 | 0.8 → 19.0 | 33% |
| Bundesliga | 3.5 → 3.3 | 1.6 → 6.3 | 0.2 → 2.7 | 6.9 → 22.1 | 3.3 → 21.8 | 0.9 → 18.1 | 41% |
| Serie A | 4.6 → 2.5 | 0.5 → 1.5 | 0.4 → 0.0 | 6.5 → 19.2 | 1.8 → 14.1 | 1.2 → 15.7 | 34% |
| Ligue 1 | 3.1 → 2.6 | 1.3 → 0.0 | 0.1 → 0.7 | 4.3 → 22.9 | 2.6 → 12.5 | 0.7 → 20.9 | 35% |
| Eredivisie | 13.3 → 3.5 | 2.2 → 2.8 | 0.4 → 1.4 | 10.7 → 32.4 | 2.1 → 23.9 | 2.1 → 28.2 | 48% |
| Primeira Liga | 19.0 → 11.8 | 0.9 → 0.0 | 0.3 → 0.0 | 24.5 → 32.7 | 1.3 → 17.0 | 1.6 → 24.2 | 48% |
| Süper Lig | 20.8 → 15.2 | 1.8 → 1.5 | 2.2 → 2.3 | 16.4 → 39.3 | 2.5 → 25.2 | 2.8 → 35.6 | 59% |
| Championship | 7.2 → 7.7 | 1.1 → 1.2 | 0.7 → 4.6 | 3.6 → 23.2 | 1.2 → 19.9 | 0.5 → 22.5 | 43% |

Every league is affected. The Süper Lig is worst. It and the Primeira Liga had wide 1X2 gaps before July 2025 as well.

### Doubtful matches

A match is doubtful when Pinnacle is more than 2 points from Bet365 on any of the three markets, early or closing. That is 650 of the
1,575 validation matches that can be judged (41%), against 17% before. Another 100 have a price missing, so they can't be judged and are left
out too.

### Did the old prices predict worse?

Not measurably. This is the difference in prediction error (log loss × 1,000) between Pinnacle's closing prices and Bet365's. Below zero means
Pinnacle was better.

| Market | Before 23 July 2025 | After |
| --- | ---: | ---: |
| 1X2 | −2.0 (−2.6 to −1.4) | −1.0 (−2.0 to −0.1) |
| Over/under 2.5 | −0.0 (−0.4 to +0.3) | −0.7 (−2.8 to +1.2) |
| Handicap | −0.1 (−0.3 to +0.0) | −0.6 (−2.1 to +0.7) |

Pinnacle's 1X2 lead roughly halved, but it kept the lead. That is why the conclusions hold.

## 4. Verdicts: what I reran

"Published", "Bet365" and "left out" are the three sets of validation prices, as in section 2.

### Pipeline tightening audit (PR #374, closing prices)

Lost master picks per 100 with the rule minus without it. Below zero means the rule helps.

| Rule | Development | Published | Bet365 | Left out | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| Price-drift skip | +1.5 (+0.6 to +2.4) | +2.7 (+0.7 to +4.7) | +3.0 (+0.9 to +5.2) | +4.3 (+1.9 to +6.4) | **Stands** (it hurt; now off) |
| Odds floor 1.20 | +1.3 (+0.8 to +1.8) | +1.7 (+0.4 to +3.0) | +2.0 (+0.8 to +3.4) | +2.1 (+0.7 to +3.5) | **Stands** (it costs lost bets; you kept it) |
| 15 matches at most | −1.6 (−2.3 to −1.0) | −2.6 (−4.2 to −0.8) | −2.2 (−4.1 to −0.4) | −1.1 (−2.5 to +0.1) | **Weaker**, see below |
| Handicap lines only | −0.0 | −0.1 | −0.1 | +0.1 | **Stands**: no effect |
| Odds cap 1.50 | −0.0 | +0.0 | +0.2 | −0.2 | **Stands**: no effect |
| No minus quarter or half lines | −0.3 | −0.4 | −0.1 | +0.0 | **Stands**: no effect |
| Research-fill floor 0.75 | −0.2 | −0.2 | −0.1 | −0.1 | **Stands**: no measurable effect |
| Home preference 0.02 | +0.0 | +0.1 | +0.1 | −0.2 | **Stands**: no effect |
| Research-gap skip | −0.1 | −0.1 | −0.4 | +0.1 | **Stands**: no measurable effect |
| One pick per match | −0.1 | −0.5 | −0.3 | +0.3 | **Stands**: no effect |

**The 15-match limit** is weaker only by the letter of the rule: its gain falls below half the published size with doubtful matches left out.
But a limit of 15 matters less on shorter days. Leaving out as many matches at random gives −0.9 on average, so the prices aren't the cause.
With Bet365's prices the gain is still clear, and so is development. Keep it.

The audit's other findings:

| Finding | Published | Bet365 | Left out | Verdict |
| --- | ---: | ---: | ---: | --- |
| An earlier price move says nothing beyond the current price | nothing clear | nothing clear | nothing clear | **Stands** |
| The rating is right on average (master picks after both changes, how many fewer were lost per 100 than it predicted) | 0.7 | 0.8 | 0.8 | **Stands**: none clear of zero |
| Rating picks from the early price costs nothing clear on validation (log loss × 1,000) | +0.0 | +0.4 | −1.2 | **Stands**: none clear. On development it does cost (+2.9, clear) |
| Lucky picks after both changes, lost per 100 | −3.0 (−5.7 to −0.6) | −4.4 (−6.6 to −2.2) | −4.6 (−7.4 to −1.7) | **Stands** |
| Lucky trebles after both changes, lost per 100 | −4.9 (−10.0 to −0.0) | −5.8 (−9.7 to −1.7) | −9.2 (−14.4 to −4.0) | **Stands** |

Lucky trebles after both changes lost 40.1 per 100 as published, 40.2 with Bet365's prices and 38.5 with doubtful matches left out.

### D_pow2, the live cagey correction (early prices)

Prediction error on all handicap lines against the older correction D (log loss × 1,000). Below zero means D_pow2 is better.

| Development | Published | Bet365 closing | Left out |
| ---: | ---: | ---: | ---: |
| −1.0 (−1.4 to −0.5) | −1.3 (−2.6 to −0.1) | −1.8 (−3.3 to −0.3) | −0.7 (−2.2 to +0.8) |

- **Its gain on validation: weaker.** It is still better in both reruns, but with doubtful matches left out it is just under half the published
  size and no longer clear. Leaving out matches at random gives anything from −2.2 to −0.4, so this can be chance.
- **The release: stands.** D_pow2 was released because it passed on the locked holdout (16 January to 10 October 2026), which is priced with
  Bet365. None of these prices were in that test. It is also clearly better on development.
- **It loses no more safest-line bets than D: stands** (no clear difference in any set).
- **Its drift check, "no clear drift": stands** in all three sets.

### A2, the live research model (early prices)

| Finding | Published | Bet365 | Left out | Verdict |
| --- | ---: | ---: | ---: | --- |
| Release guard passes | yes, slope 0.99 | yes, 0.98 | yes, 1.04 | **Stands** |
| A2 adds nothing beside the market rating | not clear | not clear | not clear | **Stands** |

The guard also passes with Bet365's early prices (slope 1.01). A2's comparison with C6S2 used no bookmaker prices at all, so it stands as it was.

### Other studies rerun

| Finding | Published | Bet365 | Left out | Verdict |
| --- | ---: | ---: | ---: | --- |
| Monthly refits of the correction, version R1 (gain × 1,000 over today's) | −0.03 (−0.11 to +0.05): about the same | −0.07 (−0.14 to −0.01): worse | −0.09 (−0.18 to −0.00): worse | **Needs redoing**, and this is the redo |
| The same, version R2 | −0.09: about the same | −0.18: about the same | −0.22: about the same | **Stands** |
| Mismatch tightness: no group of matches makes money | none | none | none | **Stands** |

R1's published answer was "about the same", and the reruns say "slightly worse". The decision was not to refit, so it is now firmer.

## 5. Every other study that used the period

Not rerun. Verdicts are by reasoning, under section 6 of the rule.

**These read the closing prices, which are the bad ones:**

| Study | How it used them | Verdict |
| --- | --- | --- |
| Lost-pick alarms and trigger review (PRs #381, #383) | Spread and treble figures from past seasons | **Stands.** The spread is set on development. The treble figure is rerun above |
| Price alarm (PR #384) | Its line, 2.85, comes from both periods | **Stands.** Development alone gives 2.65, so the live line is slightly stricter than it needs to be |
| Line ceiling (PR #283) | 171 of its 2,731 historical bets are in the period | **Stands** |
| Audit parts not rerun: other rating ideas; Lucky draw against the nine best ratings | Validation beside development | **Stands.** The ideas already failed on development; the draw's cost is clear there |
| Margin sharpening S1 (PR #253) | Fitted on and checked against these closes | **Weaker.** It failed anyway and is switched off. Its data set wasn't kept |
| Old handicap and price-edge backtests | Closing prices as the target | **Weaker.** Outputs were deleted in November; nothing live uses them |
| Past-results benchmark, October 2026 and weekly since | Its whole test period is here; closes are only a yardstick | **Weaker.** Display only |

**These read only the early prices, which look normal:**

| Study | Verdict |
| --- | --- |
| Research models C2, C3, C5, C6, C6R, C6F-xG, C7, C8 and its variants, C9 | **Stands.** They are compared with each other on results, without prices |
| C6S2 and the no-loss models (PR #310) | **Stands.** Rests on development and the forward holdout, and A2 has replaced it |
| Research calibration fixes A1 to A3 (PR #325) | **Stands.** All fail on the Bet365-priced period by itself too |
| D against M, and the events check | **Stands.** Decided on the holdout, priced with Bet365 |
| Cagey margin-removal methods; choosing D_pow2 over D_pow | **Weaker**, like D_pow2's own validation gain. The holdout result has replaced them |
| D_pow2 trigger check, and its one review at 600 matches | **Stands.** Mostly development, and the review counts live picks |
| Cagey and research blend (PR #248); handicap reliability (PR #319); master reliability (PR #312) | **Stands.** None is clear on development either |
| Championship gate (PR #320) | **Stands.** You included the league later by your own decision |
| Gate false-fail study; release gate v2 and v2.1 (PRs #326, #329, #330) | **Stands.** Set on development |
| Corners K1 (PR #199) and the shadow corner list | **Stands.** Settings were chosen on development; the list isn't bet |
| Standing diagnostics | **Stands.** Descriptive only |
| Replaced master rules: PRs #170, #172, #173, #174, #224, #296 | **Weaker.** Nothing live rests on their validation figures |

**These don't use these prices:**

- **European studies** (CE, CE3n and the European candidates): results only, no prices.
- **Studies of your live picks:** home preference, odds cap, safety changes, minus lines, research gap, fill policy, Lucky tiers, the 22 December replay,
  the Heads-up study, the closing-line scoreboard and the totals-line fallback. They use the live feed.
- **Scored holdouts after 15 January 2026:** Bet365 or no prices.
- **The fits of D and D_pow2:** matches to 1 June 2025.
- **The more-leagues study (PR #388, open):** it stops at June 2025. It already says its future test needs other prices.

## 6. Every live setting that leaned on the period

| Setting | Where | Verdict | Change needed |
| --- | --- | --- | --- |
| No price-drift skip | `master_shortlist_config.json`, Lucky picks | Stands | None |
| No fill below 0.75 | `master_shortlist_config.json` | Stands | None |
| Odds above 1.20 and up to 1.50 | both lists, master, Lucky picks | Stands | None |
| 15 matches at most | master | Weaker by the letter; clear on development | None |
| One pick per match; no minus quarter or half lines; home preference; research-gap skip; research-fill floor | master and lists | Stands | None |
| D_pow2 | `cagey_correction_config.json` | Release stands; its validation gain is weaker | None |
| A2 | `research_config.json` | Stands | None |
| No monthly refit of the correction | – | Redone here; firmer | None |
| Lost-pick alarm lines | `lost_pick_alarms.py` | Stands | None |
| Price alarm line 2.85 | `price_alarm.py` | Stands | None |
| "40 to 41 trebles lost per 100" on the front page | weekly report | Stands (40.1, 40.2 and 38.5) | None |
| Pinnacle's usual handicap margin, 2.70% | harness, master and Championship configs | Stands. Development alone gives 2.67% | None |
| Bet365 to Pinnacle allowance in the release rule | release gate | Stands. It rests mostly on development | None |

Your live forecasts and picks were never touched by this fault. They use live prices, not these files.

## 7. What I suggest

- **Change nothing live.**
- **For new work, don't use Pinnacle's closing prices from August to October 2025.** Use Bet365's closing prices, or Pinnacle's early ones. If you
  want this as a standing rule, it needs a line in `docs/plan.md` and the evaluation rules, in a separate PR. This one adds nothing outside its own folder.

## 8. Limits

- **Validation is small.** With doubtful matches left out there are 920 matches, or 777 for D_pow2. Not finding a difference isn't proof there is none.
- **I knew the price gaps when I wrote the rule,** and the published results of these studies. I had not seen any rerun. The 2-point size is yours.
- **Only the main handicap line is in the files.** Prices for other lines are rebuilt, as in the original studies. The Bet365 rerun gives them
  Pinnacle's usual margin.
- **Whether the early prices are out of date by a few hours can't be ruled out.** If they are, it doesn't show in the gaps.
- **The price alarm check was added after the reruns.** It wasn't in the rule.
- **`docs/plan.md` has no entry for this study**, because you asked for one new folder only.

## 9. How to rebuild it

`study.py` runs in stages: `size`, `build`, `audit`, `dpow2`, `a2`, `refits`, `tightness`, `alarm`, `verdicts` and `check`. `build` and the
reruns also need `--cache <folder>`, a scratch folder outside the repository. `build` takes about 5 minutes, the others about 2 minutes or less.
That folder must first hold two files made by the original studies' scripts, both without any locked holdout: `calfix_build.pkl` and `tables.pkl`.
The top of `study.py` says how to make them.

- `check` recomputes the main figures from the saved rows by a separate route. All 24 agree.
- With the published prices, the audit rerun reproduces the audit's own figures exactly, and D_pow2's match the saved ones.
- Figures are in the `results_*.json` files and [verdicts.json](verdicts.json). The rows behind them are in `gaps.csv.gz`, `picks.csv.gz` and
  `dpow2_matches.csv.gz`.

Source: football-data.co.uk, data page (data.php), as updated on 21 December 2026: since 23/07/2025 Pinnacle's odds are "systematically out of date
relative to odds for other bookmakers", "including both the pre-closing and closing odds".
