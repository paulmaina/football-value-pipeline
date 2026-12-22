# Forward-only football performance dashboard

Only immutable **Git-archived before-kickoff predictions** are scored.
Asian handicaps settle full/half wins, refunds and full/half losses. ROI includes every settled stake; refunds are not wins. Probability/Brier follows the event each pick's rule predicts: v23-v25 and v28 until 7 Dec 2026 a profitable outcome; v22, v26, older Asian and v28 since the no-loss rule (8 Dec 2026) no net loss, so a refund counts as a hit.
Actual results come from football-data.org v4 FINISHED matches;
normal 90-minute results are used, never extra-time/penalty scorelines.
**PROVISIONAL candidates are not audited betting recommendations.**

The main totals use the latest eligible pre-kickoff shortlist entry for each match,
with that prediction's original market, probability, odds and costs. Each match counts once.
Later uploads of an older generation never replace a newer prediction.
Earlier predictions remain in shortlist_run_history.csv;
history rows are correlated records and are excluded from main win-rate/ROI totals.
Whole-fixture model metrics and research experiments retain their unique-fixture cohorts.

## Every trigger and review

**Firing or due now: Value list closing prices, Backup odds credits.** Nothing switches by itself: you decide. Expected dates assume the pace so far, breaks not counted.

| Trigger | What it watches | Status | Progress | Can it still finish? | Expected | If it fires, you would | Setting |
|---|---|---|---|---|---|---|---|
| Lost picks, master | whether the master loses more picks than its ratings predict, at every 100 graded picks | not firing | 0 of 100 graded picks; 0 lost and 0.0 predicted; fires at about 29 | an alarm: it has no end | next check: too early to say | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, Lucky_Picks | whether Lucky_Picks loses more picks than its ratings predict, at every 50 graded picks | not firing | 0 of 50 graded picks; 0 lost and 0.0 predicted; fires at about 17 | an alarm: it has no end | next check: too early to say | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, cagey list | whether the cagey list loses more picks than its ratings predict: its last 500, at every 250 graded picks | not firing | 0 of 500 graded picks; 0 lost and 0.0 predicted; fires at about 146 | an alarm: it has no end | next check: too early to say | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Value list closing prices | whether the value list's prices end up below Pinnacle's closing price once Pinnacle's margin is taken out | **FIRING** | 495 graded picks with a closing price (100 needed) | no end: checked again at every report | — | look at the value list before relying on it; nothing to switch | nothing to switch |
| Goal-margin correction, one review | whether the live goal-margin correction (domestic leagues) prices Asian handicaps worse than the one before it | collecting | 317 of 600 domestic matches, 6 of 12 weeks | yes | about 2 Feb 2027 | go back to the correction before it | cagey_correction_config.json cagey_correction_live.domestic "D" |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | not firing | 507 graded matches (200 needed) | no end: checked again at every report | — | turn the correction off | cagey_correction_config.json cagey_correction_enabled false |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line avoid a loss less often than predicted | collecting | 27 of 50 graded picks | yes | about 11 Jan 2027 | turn the stand-in off, so matches without a 2.5 line go unpriced | cagey_correction_config.json totals_line_fallback false |
| Domestic research model | whether the domestic research models since 14 Nov 2026, taken together, price Asian handicaps worse than the older one | not firing | 370 domestic matches (150 needed), 6 weeks (3 needed) | no end: checked again at every report | — | go back to the older research model | research_config.json live.domestic "v4" |
| Domestic research no-loss ratings | whether today's research no-loss ratings match the results; it only says "look", with no rule for what follows | collecting | 116 of 150 graded bets | yes | about 25 Dec 2026 | go back to the research model before it | research_config.json research_model.domestic "C6S2" |
| The research model before today's | whether that model made the value list lose more often, or rated no-loss less accurately, than the one before it | stopped on 16 Dec 2026 | last figures: 147 of 150 graded value picks, 2 of 3 weeks | no: a newer research model replaced it, so nothing new counts | — | go back to the older research no-loss | research_config.json no_loss.domestic "C6" |
| Value list rule | whether ranking the value list by no-loss makes it lose more often than ranking by profit | stopped on 20 Dec 2026 | last figures: 170 graded matches (150 needed), 2 of 3 weeks | no: the value list moved to a newer rule, so nothing new counts | — | go back to the profit rule | cagey_correction_config.json value_rule "local-research-profit-120-200-dc12-v3" |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | collecting | 72 of 150 European matches, 2 of 3 weeks | yes | about 2 Feb 2027 | go back to the older European model | research_config.json live.european "v4" |
| European research model, one competition | an early sign that the European model is worse in the Champions League or the Europa League alone | not firing | UCL: 36 matches; UEL: 36 matches | an alarm: it has no end | — | look at the row above; nothing to switch | nothing to switch |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | collecting | 29 of 150 master plus lines, 21 of 150 master other lines | yes | about 2 Feb 2027 | your choice: nothing says Lucky_Picks should change | lucky_picks_config.json tiers.line_order |
| Lucky_Picks groups | whether picks both ratings back lose less often than picks one rating backs | collecting | 17 of 150 picks both ratings back, 6 of 150 picks one rating backs | yes | about 27 Jun 2027 | your choice: nothing says Lucky_Picks should change | lucky_picks_config.json tiers |
| Championship | whether the Championship's picks avoid a loss as often as the other leagues' | collecting | 9 of 50 graded master picks | yes | about 31 Jan 2027 | take the Championship out of the lists | championship_config.json shortlists "excluded" |
| Heads-up facts | whether a Heads-up warning goes with more losses than the rating predicts | collecting | 175 of 685 graded master picks | yes | about 27 Feb 2027 | nothing yet: a fact that passes may only be proposed as a rule | nothing to switch |
| Two master lists side by side | whether a new master list returns less than the one it replaced | off | — | off: only one master list runs | — | go back to the other master list | master_shortlist_config.json live |
| Closing prices collected | graded master and cagey picks of the last 7 days that have a Pinnacle closing price | not firing | 116 of 126 graded master and cagey picks kicking off in the 7 days to 2026-12-22 have a Pinnacle close (92%; floor 80%). | an alarm: it has no end | — | check the closing-price collector | closing-odds.yml |
| Line history collected | hourly Pinnacle price snapshots of the last 7 days that were recorded | not firing | 61 of 61 hourly line-history snapshots expected in the 4 window(s) closed in the 7 days to 2026-12-22 were recorded (100%; alarm under 80%). | an alarm: it has no end | — | check the line-history collector | line-history.yml |
| Backup odds credits | credits left at the backup odds provider, and whether it was needed | **FIRING** | 457 Odds API credits left on all keys (warning under 600, email under 300); 0 spent in the last 24 hours. | an alarm: it has no end | — | check the two free price feeds, then the credits | odds_provider_config.json |
| Matches without a forecast | matches on Pinnacle's board that kicked off without a forecast | not firing | 0 of 76 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff. | an alarm: it has no end | — | add the missing team name or check the forecast runs | odds_provider_team_aliases.json |
| Picks without a result | listed picks still ungraded 48 hours after kickoff | not firing | 0 match(es) without a result 48 hours after kickoff; 3 more are postponed or moved. | an alarm: it has no end | — | find the result's source | performance/result_sources/ |
| Published file sizes | published files close to GitHub's size limit | not firing | largest published file 16.2 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB. | an alarm: it has no end | — | make the file smaller | performance/pipeline_health.json published_files |
| Old model fits | forecasts made with a research fit that should have been refreshed | not firing | Every research model runs on its current fit. | an alarm: it has no end | — | run the refit again | research-c6-fits.yml |

## Headline: closing-line value first, returns second

| View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| per pick | 553 | -1.7% | -2.1% to -1.4% | 28% | 1022 | -0.4% | -4.5% to +3.7% |
| per fixture (a match's picks averaged) | 381 | -1.7% | -2.1% to -1.3% | 22% | 599 | +0.4% | -3.8% to +4.7% |

1029 picks on 604 matches. A match can hold several picks (one per market group); the per-fixture row averages them, so each match counts once. Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices.

## Research v5 (C6, C6S2 and A2 together) against v4: rollback check

v5 is every domestic research model since 14 Nov 2026: C6, C6S2 from 9 Dec 2026 and A2 from 15 Dec 2026. Each match is scored with the model that made its forecast (222 by C6, 72 by C6S2, 76 by A2), so the figure judges none of them alone. C6 was released without holdout proof (Paul's exception). After at least 150 graded matches across at least 3 weeks, roll back research v5 if its research log loss on AH all lines minus v4's, on the same frozen inputs, matches and offers, has a week-resampled 95% interval entirely above zero.

| Graded matches | Weeks | v5 − v4 log loss (AH all) | 95% interval | Status |
|---|---|---|---|---|
| 370 | 6 | -0.00052 | -0.01018 to +0.00910 | not triggered |

## Home favourites in Eredivisie, Primeira Liga and Süper Lig (value picks under C6, C6S2 or A2)

C6 was too confident on these leagues' home sides in the holdout (home slope 0.79). Value-shortlist picks backing the home side when the domestic research (C6, C6S2 or A2, named v5) makes it favourite; latest pre-kickoff pick per match.

| League | Matches | Picks | Graded | v5 predicted home win | v4 on the same forecasts | Actual home win |
|---|---|---|---|---|---|---|
| Eredivisie | 16 | 20 | 15 | 57.9% | 57.1% | 53.3% |
| Primeira Liga | 12 | 16 | 11 | 50.2% | 50.1% | 45.5% |
| Super Lig | 24 | 33 | 24 | 57.6% | 57.5% | 66.7% |
| All three | 52 | 69 | 50 | 56.1% | 55.7% | 58.0% |

## Research v6 (CE3n, UCL/UEL) rollback check

Released on 14 Nov 2026 without holdout proof (Paul's exception; not proven on the European holdout). European rows stay flagged "unvalidated view". After at least 150 graded European matches across at least 3 weeks, roll back research v6 (CE3n, UCL/UEL) if CE3n's research log loss on AH all lines minus CE's, on the same frozen inputs, matches and offers, has a week-resampled 95% interval entirely above zero (pooled over UCL and UEL). Rolling back is setting research_config.json live.european to "v4". Per competition: reported, and a warning (not a rollback) when one competition's interval is entirely above zero before the pooled trigger is eligible.

| Graded European matches | Weeks | CE3n − CE log loss (AH all) | 95% interval | Status |
|---|---|---|---|---|
| 72 | 2 | -0.02211 | -0.05432 to +0.01010 | not yet eligible (needs 150 matches and 3 weeks) |

Calibration on 72 graded European matches (26 with domestic form for both teams); logistic slopes, 1 = calibrated, below 1 too sharp. Reported, not a trigger.

| | Home slope | Away slope |
|---|---|---|
| CE3n | 0.47 | 0.75 |
| CE | 0.40 | 0.74 |

By competition (reported; a competition whose interval is entirely above zero before the pooled trigger is eligible gets a warning, not a rollback):

| Competition | Graded matches | Weeks | CE3n − CE log loss (AH all) | 95% interval | CE3n home / away slope | CE home / away slope | Warning |
|---|---|---|---|---|---|---|---|
| UCL | 36 | 2 | -0.04766 | -0.10523 to +0.00990 | 0.42 / 0.46 | 0.28 / 0.46 | no |
| UEL | 36 | 2 | +0.00344 | -0.00341 to +0.01029 | 0.49 / 0.99 | 0.50 / 0.97 | no |

UCL live check of research v6: passed on the run of 2026-11-23T18:16 UTC (18 UCL fixtures; snapshot 6ad0ac014ab6ed4951104a9b707d33aa10aca058).

## Cagey correction D_pow2 rollback check

Released for domestic leagues on 17 Nov 2026 after passing its declared holdout test against D (a Bet365 safety check, not a measure of the live effect); UCL and UEL keep D. Judged once, at the first weekly report with at least 600 graded domestic matches and 12 weeks: roll back to D if D_pow2's log loss on AH all lines minus D's, on the same frozen Pinnacle quotes, matches and offers, has a week-resampled 95% interval entirely above zero. Rolling back is setting cagey_correction_config.json cagey_correction_live.domestic to "D". Earlier reports only show the figures.

| Graded domestic matches | Weeks | D_pow2 − D log loss (AH all) | 95% interval | Status |
|---|---|---|---|---|
| 317 | 6 | +0.00239 | +0.00003 to +0.00548 | under review (317 of 600 matches, 6 of 12 weeks) |

Fallbacks to D: where D_pow2's power grid failed its fit check, the run priced the fixture with D (flagged in cagey_correction_fallback) and the match is left out of the comparison above.

| D_pow2 runs | Domestic fixture forecasts | Priced by D (fallback) | Domestic fixtures | Fixtures with a fallback | Graded matches left out |
|---|---|---|---|---|---|
| 87 | 3301 | 0 | 387 | 0 | 0 |

## Cumulative shortlist — latest prediction per match

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| All selections | 1022 | 688-301 | 67.3% | -0.4% |

Unsettled / unverified entries: **7**.
Whole-fixture 1X2 multiclass Brier (n=824): 0.5707

## First-prediction reference — historical comparison

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| Unique fixtures | 599 | 436-133 | 72.8% | +3.7% |

## Latest selections by prediction run (generation UTC)

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| 2026-10-11T06:38:36.451450+00:00 | 2 | 2-0 | 100.0% | +32.0% |
| 2026-10-11T08:16:48.175077+00:00 | 1 | 1-0 | 100.0% | +28.0% |
| 2026-10-11T11:26:44.338551+00:00 | 5 | 2-3 | 40.0% | -42.6% |
| 2026-10-12T16:32:02.915037+00:00 | 2 | 1-1 | 50.0% | -29.0% |
| 2026-10-13T11:03:50.762232+00:00 | 1 | 1-0 | 100.0% | +45.0% |
| 2026-10-13T17:02:53.437005+00:00 | 1 | 1-0 | 100.0% | +18.0% |
| 2026-10-14T11:23:06.552356+00:00 | 1 | 1-0 | 100.0% | +11.0% |
| 2026-10-14T18:13:48.803955+00:00 | 2 | 2-0 | 100.0% | +64.5% |
| 2026-10-14T21:07:53.015698+00:00 | 1 | 1-0 | 100.0% | +27.0% |
| 2026-10-16T22:16:28.500933+00:00 | 1 | 1-0 | 100.0% | +27.0% |
| 2026-10-17T09:46:12.155774+00:00 | 2 | 1-1 | 50.0% | -36.0% |
| 2026-10-17T14:11:18.520879+00:00 | 1 | 1-0 | 100.0% | +61.0% |
| 2026-10-18T09:58:14.607821+00:00 | 1 | 1-0 | 100.0% | +20.0% |
| 2026-10-18T14:35:10.311946+00:00 | 8 | 7-1 | 87.5% | +16.5% |
| 2026-10-19T11:20:16.296665+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-10-19T16:28:42.464993+00:00 | 12 | 8-4 | 66.7% | -11.4% |
| 2026-10-22T10:58:13.963804+00:00 | 1 | 1-0 | 100.0% | +20.0% |
| 2026-10-23T14:36:42.857608+00:00 | 7 | 7-0 | 100.0% | +33.4% |
| 2026-10-23T16:24:03.614429+00:00 | 1 | 1-0 | 100.0% | +15.0% |
| 2026-10-24T14:22:17.608235+00:00 | 2 | 2-0 | 100.0% | +81.0% |
| 2026-10-24T14:27:12.490111+00:00 | 2 | 0-2 | 0.0% | -100.0% |
| 2026-10-25T10:24:47.847996+00:00 | 16 | 12-4 | 75.0% | +2.6% |
| 2026-10-26T11:01:43.961218+00:00 | 1 | 0-0 | 0.0% | +0.0% |
| 2026-10-26T11:45:55.025240+00:00 | 1 | 1-0 | 100.0% | +46.0% |
| 2026-10-29T12:08:22.532184+00:00 | 1 | 1-0 | 100.0% | +34.0% |
| 2026-10-30T12:03:48.308948+00:00 | 1 | 0-0 | 0.0% | +0.0% |
| 2026-10-31T12:03:11.165007+00:00 | 5 | 4-0 | 80.0% | +22.6% |
| 2026-11-01T07:37:30.159727+00:00 | 3 | 1-2 | 33.3% | -58.7% |
| 2026-11-03T13:23:43.479885+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-11-03T13:58:02.173298+00:00 | 2 | 2-0 | 100.0% | +48.0% |
| 2026-11-04T09:31:03.622249+00:00 | 1 | 1-0 | 100.0% | +107.0% |
| 2026-11-04T10:20:33.895771+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-11-05T13:37:38.336530+00:00 | 58 | 43-15 | 74.1% | +14.6% |
| 2026-11-05T16:50:22.659919+00:00 | 20 | 14-6 | 70.0% | -8.2% |
| 2026-11-06T12:17:20.125743+00:00 | 2 | 2-0 | 100.0% | +18.0% |
| 2026-11-06T13:40:19.404227+00:00 | 30 | 20-10 | 66.7% | -10.0% |
| 2026-11-07T11:48:25.259368+00:00 | 15 | 11-4 | 73.3% | -1.8% |
| 2026-11-07T13:54:13.645217+00:00 | 84 | 63-21 | 75.0% | +1.7% |
| 2026-11-08T09:01:04.075316+00:00 | 9 | 7-2 | 77.8% | +13.6% |
| 2026-11-08T12:20:11.356382+00:00 | 84 | 64-20 | 76.2% | +5.5% |
| 2026-11-20T14:29:07.564363+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-11-20T16:53:14.319920+00:00 | 13 | 8-5 | 61.5% | -19.4% |
| 2026-11-21T10:01:28.692132+00:00 | 13 | 7-6 | 53.8% | -11.8% |
| 2026-11-21T14:06:56.472831+00:00 | 23 | 14-8 | 60.9% | +8.5% |
| 2026-11-21T16:19:45.112160+00:00 | 26 | 16-9 | 61.5% | +12.4% |
| 2026-11-22T12:26:43.290856+00:00 | 17 | 11-6 | 64.7% | +7.1% |
| 2026-11-22T13:50:47.131378+00:00 | 20 | 11-9 | 55.0% | -3.4% |
| 2026-11-23T06:15:00.240474+00:00 | 2 | 2-0 | 100.0% | +64.7% |
| 2026-11-23T18:16:57.482339+00:00 | 4 | 2-2 | 50.0% | -28.8% |
| 2026-11-24T08:10:20.197784+00:00 | 3 | 2-1 | 66.7% | -15.3% |
| 2026-11-24T16:35:48.587606+00:00 | 15 | 12-3 | 80.0% | +7.5% |
| 2026-11-25T14:22:45.129589+00:00 | 13 | 9-4 | 69.2% | -3.0% |
| 2026-11-26T15:49:19.625728+00:00 | 9 | 4-5 | 44.4% | -38.5% |
| 2026-11-27T16:30:32.302317+00:00 | 13 | 8-5 | 61.5% | -16.8% |
| 2026-11-28T11:22:15.171041+00:00 | 12 | 7-5 | 58.3% | -10.0% |
| 2026-11-28T14:32:23.269158+00:00 | 56 | 39-17 | 69.6% | -3.2% |
| 2026-11-29T14:34:24.062750+00:00 | 22 | 15-7 | 68.2% | -3.6% |
| 2026-11-30T15:56:26.988665+00:00 | 2 | 2-0 | 100.0% | +56.9% |
| 2026-11-30T17:26:50.328001+00:00 | 1 | 1-0 | 100.0% | +35.0% |
| 2026-11-30T18:49:48.076617+00:00 | 6 | 4-2 | 66.7% | +0.3% |
| 2026-12-02T00:30:31.706056+00:00 | 18 | 15-3 | 83.3% | +20.6% |
| 2026-12-03T05:36:33.721479+00:00 | 2 | 1-1 | 50.0% | -26.0% |
| 2026-12-04T06:22:25.062299+00:00 | 3 | 2-1 | 66.7% | -8.1% |
| 2026-12-04T16:47:22.330225+00:00 | 9 | 6-3 | 66.7% | -5.0% |
| 2026-12-05T10:37:21.292971+00:00 | 21 | 10-11 | 47.6% | -36.1% |
| 2026-12-05T14:48:21.409757+00:00 | 35 | 24-11 | 68.6% | +0.2% |
| 2026-12-06T10:43:27.680316+00:00 | 22 | 13-9 | 59.1% | -15.0% |
| 2026-12-06T14:42:42.784977+00:00 | 20 | 15-5 | 75.0% | +5.1% |
| 2026-12-07T17:32:58.826617+00:00 | 6 | 4-2 | 66.7% | +4.7% |
| 2026-12-08T01:20:38.546523+00:00 | 2 | 1-1 | 50.0% | -0.5% |
| 2026-12-08T17:12:18.964042+00:00 | 13 | 9-3 | 69.2% | +10.2% |
| 2026-12-09T08:49:18.599687+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-12-09T17:06:24.394380+00:00 | 3 | 2-1 | 66.7% | -5.3% |
| 2026-12-09T19:29:33.915995+00:00 | 9 | 4-5 | 44.4% | -36.9% |
| 2026-12-10T17:13:26.005761+00:00 | 12 | 8-2 | 66.7% | +14.7% |
| 2026-12-11T08:14:40.384266+00:00 | 1 | 1-0 | 100.0% | +23.9% |
| 2026-12-11T18:30:20.161889+00:00 | 8 | 3-4 | 37.5% | -35.9% |
| 2026-12-12T06:16:14.552344+00:00 | 3 | 3-0 | 100.0% | +22.4% |
| 2026-12-12T13:33:10.820197+00:00 | 39 | 19-13 | 48.7% | -12.8% |
| 2026-12-13T06:40:13.300802+00:00 | 4 | 3-0 | 75.0% | +38.3% |
| 2026-12-13T12:25:22.033172+00:00 | 43 | 26-14 | 60.5% | -3.2% |
| 2026-12-13T20:34:25.844123+00:00 | 5 | 3-2 | 60.0% | -2.5% |
| 2026-12-14T16:00:13.411142+00:00 | 6 | 4-1 | 66.7% | +6.2% |
| 2026-12-18T16:26:25.943558+00:00 | 7 | 5-2 | 71.4% | +1.4% |
| 2026-12-19T09:25:43.425674+00:00 | 1 | 1-0 | 100.0% | +50.0% |
| 2026-12-19T10:56:43.231138+00:00 | 35 | 20-8 | 57.1% | -3.2% |
| 2026-12-20T08:39:39.497915+00:00 | 2 | 1-1 | 50.0% | -39.1% |
| 2026-12-20T11:00:04.404419+00:00 | 3 | 3-0 | 100.0% | +36.4% |
| 2026-12-20T12:51:38.466015+00:00 | 23 | 16-2 | 69.6% | +13.8% |
| 2026-12-21T16:38:19.232331+00:00 | 1 | 0-1 | 0.0% | -100.0% |
| 2026-12-21T17:42:44.455175+00:00 | 4 | 4-0 | 100.0% | +39.0% |
| 2026-12-22T13:00:45.551327+00:00 | 0 | 0-0 | — | — |

## STRICT versus PROVISIONAL

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| PROVISIONAL | 29 | 20-9 | 69.0% | -9.0% |
| STRICT | 993 | 668-292 | 67.3% | -0.2% |

## By policy

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| 48h-ah-price-edge-cagey-v28 | 939 | 627-282 | 66.8% | -0.8% |
| 48h-top-ten-probability-ev-no-under35-v14 | 9 | 7-2 | 77.8% | +3.6% |
| 48h-top-twelve-probability-ev-no-under35-v15 | 12 | 8-4 | 66.7% | -11.4% |
| 48h-top-twelve-profitable-win-probability-v23 | 1 | 1-0 | 100.0% | +15.0% |
| 48h-two-per-market-group-probability-ev-corners-cards-v25 | 16 | 12-4 | 75.0% | +2.6% |
| 48h-two-per-market-group-probability-ev-v24 | 4 | 2-2 | 50.0% | -9.5% |
| 48h-zero-tolerance-ev05-no-loss75-corners-v26 | 12 | 7-2 | 58.3% | +1.4% |
| 48h-zero-tolerance-ev1-common-no-loss75-v22 | 8 | 8-0 | 100.0% | +31.7% |
| 72h-all-markets-ev15-one-book-v6 | 1 | 1-0 | 100.0% | +45.0% |
| 72h-all-markets-net-ev15-execution-v7 | 5 | 5-0 | 100.0% | +37.0% |
| 72h-seven-markets-fresh-references-net-ev15-v11 | 5 | 4-1 | 80.0% | +7.2% |
| 72h-ucl-v2 | 1 | 1-0 | 100.0% | +28.0% |
| 72h-ucl-v3 | 7 | 3-4 | 42.9% | -38.7% |
| legacy/unspecified | 2 | 2-0 | 100.0% | +32.0% |

## By market

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| Asian Handicap Away +0.00 | 14 | 8-5 | 57.1% | -0.1% |
| Asian Handicap Away +0.25 | 40 | 33-7 | 82.5% | +18.7% |
| Asian Handicap Away +0.50 | 4 | 3-1 | 75.0% | +44.5% |
| Asian Handicap Away +0.75 | 2 | 1-1 | 50.0% | -8.0% |
| Asian Handicap Away +1.00 | 50 | 30-11 | 60.0% | -2.9% |
| Asian Handicap Away +1.25 | 68 | 52-16 | 76.5% | +2.2% |
| Asian Handicap Away +1.50 | 7 | 5-2 | 71.4% | +1.0% |
| Asian Handicap Away +1.75 | 1 | 0-1 | 0.0% | -100.0% |
| Asian Handicap Away +2.00 | 30 | 19-6 | 63.3% | +3.5% |
| Asian Handicap Away +2.25 | 49 | 34-15 | 69.4% | -2.1% |
| Asian Handicap Away +2.50 | 3 | 2-1 | 66.7% | +2.7% |
| Asian Handicap Away +2.75 | 1 | 1-0 | 100.0% | +97.0% |
| Asian Handicap Away +3.00 | 7 | 4-1 | 57.1% | +3.2% |
| Asian Handicap Away +3.25 | 4 | 3-1 | 75.0% | +3.1% |
| Asian Handicap Away +3.50 | 1 | 1-0 | 100.0% | +46.3% |
| Asian Handicap Away -0.25 | 0 | 0-0 | — | — |
| Asian Handicap Away -0.50 | 0 | 0-0 | — | — |
| Asian Handicap Away -0.75 | 5 | 4-1 | 80.0% | +31.2% |
| Asian Handicap Away -1.00 | 2 | 0-2 | 0.0% | -100.0% |
| Asian Handicap Away -1.25 | 0 | 0-0 | — | — |
| Asian Handicap Away -1.50 | 0 | 0-0 | — | — |
| Asian Handicap Away -1.75 | 1 | 1-0 | 100.0% | +84.0% |
| Asian Handicap Away -2.00 | 1 | 1-0 | 100.0% | +50.8% |
| Asian Handicap Away -2.25 | 0 | 0-0 | — | — |
| Asian Handicap Away -2.50 | 0 | 0-0 | — | — |
| Asian Handicap Away -2.75 | 0 | 0-0 | — | — |
| Asian Handicap Away -3.00 | 0 | 0-0 | — | — |
| Asian Handicap Home +0.00 | 34 | 18-9 | 52.9% | +0.1% |
| Asian Handicap Home +0.25 | 45 | 37-8 | 82.2% | +9.0% |
| Asian Handicap Home +0.50 | 10 | 7-3 | 70.0% | -1.7% |
| Asian Handicap Home +0.75 | 3 | 2-1 | 66.7% | +20.0% |
| Asian Handicap Home +1.00 | 38 | 26-8 | 68.4% | +4.0% |
| Asian Handicap Home +1.25 | 44 | 36-8 | 81.8% | +12.3% |
| Asian Handicap Home +1.50 | 10 | 6-4 | 60.0% | -18.7% |
| Asian Handicap Home +1.75 | 0 | 0-0 | — | — |
| Asian Handicap Home +2.00 | 10 | 6-2 | 60.0% | +0.7% |
| Asian Handicap Home +2.25 | 13 | 9-4 | 69.2% | -1.6% |
| Asian Handicap Home +2.50 | 5 | 3-2 | 60.0% | -25.7% |
| Asian Handicap Home +2.75 | 0 | 0-0 | — | — |
| Asian Handicap Home +3.00 | 2 | 0-1 | 0.0% | -50.0% |
| Asian Handicap Home +3.25 | 2 | 1-1 | 50.0% | -28.6% |
| Asian Handicap Home +3.50 | 1 | 1-0 | 100.0% | +48.8% |
| Asian Handicap Home -0.25 | 2 | 0-2 | 0.0% | -75.0% |
| Asian Handicap Home -0.50 | 9 | 7-2 | 77.8% | +42.6% |
| Asian Handicap Home -0.75 | 9 | 4-5 | 44.4% | -45.5% |
| Asian Handicap Home -1.00 | 5 | 1-2 | 20.0% | -31.7% |
| Asian Handicap Home -1.25 | 0 | 0-0 | — | — |
| Asian Handicap Home -1.50 | 4 | 2-2 | 50.0% | -9.5% |
| Asian Handicap Home -1.75 | 1 | 0-1 | 0.0% | -100.0% |
| Asian Handicap Home -2.00 | 2 | 0-2 | 0.0% | -100.0% |
| Asian Handicap Home -2.25 | 0 | 0-0 | — | — |
| Asian Handicap Home -2.50 | 0 | 0-0 | — | — |
| Asian Handicap Home -2.75 | 0 | 0-0 | — | — |
| Asian Handicap Home -3.00 | 0 | 0-0 | — | — |
| Away win | 97 | 53-44 | 54.6% | -6.1% |
| Both Teams to Score - Yes | 3 | 2-1 | 66.7% | +0.7% |
| Corners Over 10.5 | 0 | 0-0 | — | — |
| Corners Over 11.5 | 0 | 0-0 | — | — |
| Corners Over 12.5 | 0 | 0-0 | — | — |
| Corners Over 7.5 | 0 | 0-0 | — | — |
| Corners Over 8.5 | 0 | 0-0 | — | — |
| Corners Over 9.5 | 0 | 0-0 | — | — |
| Corners Under 10.5 | 2 | 2-0 | 100.0% | +51.0% |
| Corners Under 11.5 | 0 | 0-0 | — | — |
| Corners Under 12.5 | 0 | 0-0 | — | — |
| Corners Under 7.5 | 0 | 0-0 | — | — |
| Corners Under 8.5 | 0 | 0-0 | — | — |
| Corners Under 9.5 | 0 | 0-0 | — | — |
| Double Chance 12 | 66 | 52-14 | 78.8% | +0.3% |
| Double Chance 1X | 32 | 26-6 | 81.2% | +0.5% |
| Double Chance X2 | 19 | 14-5 | 73.7% | +3.2% |
| Draw | 0 | 0-0 | — | — |
| Home win | 186 | 114-72 | 61.3% | -2.4% |
| Over 1.5 | 73 | 55-18 | 75.3% | -6.9% |
| Under 3.5 | 5 | 2-3 | 40.0% | -46.0% |

## By league

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| Bundesliga | 102 | 65-31 | 63.7% | -3.3% |
| Championship | 12 | 8-1 | 66.7% | +16.3% |
| Eredivisie | 94 | 60-32 | 63.8% | -6.4% |
| La Liga | 128 | 83-39 | 64.8% | -3.2% |
| Ligue 1 | 88 | 61-26 | 69.3% | -0.3% |
| Premier League | 142 | 96-43 | 67.6% | +1.1% |
| Primeira Liga | 65 | 49-14 | 75.4% | +10.8% |
| Serie A | 126 | 80-41 | 63.5% | -6.1% |
| Super Lig | 99 | 72-25 | 72.7% | +10.8% |
| UEFA Champions League | 78 | 54-23 | 69.2% | -0.9% |
| UEFA Europa League | 88 | 60-26 | 68.2% | -3.7% |

## Gameweeks

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| 2026-W41 | 5 | 2-3 | 40.0% | -49.6% |
| 2026-W42 | 24 | 21-3 | 87.5% | +19.5% |
| 2026-W43 | 41 | 30-11 | 73.2% | +0.5% |
| 2026-W44 | 13 | 8-2 | 61.5% | +2.6% |
| 2026-W45 | 307 | 227-80 | 73.9% | +3.7% |
| 2026-W47 | 113 | 67-44 | 59.3% | +0.6% |
| 2026-W48 | 149 | 100-49 | 67.1% | -6.0% |
| 2026-W49 | 139 | 93-46 | 66.9% | -4.2% |
| 2026-W50 | 144 | 83-46 | 57.6% | -5.5% |
| 2026-W51 | 82 | 53-16 | 64.6% | +3.9% |
| 2026-W52 | 5 | 4-1 | 80.0% | +11.2% |

## Gameweeks: closing-line value first, per pick and per fixture

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-W41 | per pick | 0 | — | — | — | 5 | -49.6% | -110.1% to +10.9% |
| 2026-W41 | per fixture (a match's picks averaged) | 0 | — | — | — | 5 | -49.6% | -110.1% to +10.9% |
| 2026-W42 | per pick | 14 | -1.4% | -2.9% to +0.1% | 36% | 24 | +19.5% | -0.2% to +39.1% |
| 2026-W42 | per fixture (a match's picks averaged) | 14 | -1.4% | -2.9% to +0.1% | 36% | 24 | +19.5% | -0.2% to +39.1% |
| 2026-W43 | per pick | 30 | -3.1% | -6.0% to -0.3% | 23% | 41 | +0.5% | -20.4% to +21.3% |
| 2026-W43 | per fixture (a match's picks averaged) | 30 | -3.1% | -6.0% to -0.3% | 23% | 41 | +0.5% | -20.4% to +21.3% |
| 2026-W44 | per pick | 12 | -0.1% | -2.7% to +2.5% | 42% | 13 | +2.6% | -23.3% to +28.5% |
| 2026-W44 | per fixture (a match's picks averaged) | 12 | -0.1% | -2.7% to +2.5% | 42% | 13 | +2.6% | -23.3% to +28.5% |
| 2026-W45 | per pick | 49 | -1.6% | -2.9% to -0.3% | 27% | 307 | +3.7% | -3.8% to +11.1% |
| 2026-W45 | per fixture (a match's picks averaged) | 19 | -0.2% | -2.2% to +1.7% | 37% | 96 | +2.8% | -5.3% to +10.9% |
| 2026-W47 | per pick | 67 | -2.2% | -3.3% to -1.1% | 28% | 113 | +0.6% | -13.8% to +15.0% |
| 2026-W47 | per fixture (a match's picks averaged) | 34 | -2.6% | -4.1% to -1.1% | 21% | 62 | +5.7% | -10.4% to +21.7% |
| 2026-W48 | per pick | 98 | -2.2% | -3.0% to -1.5% | 26% | 149 | -6.0% | -16.4% to +4.4% |
| 2026-W48 | per fixture (a match's picks averaged) | 62 | -2.3% | -3.1% to -1.6% | 15% | 95 | -4.1% | -14.8% to +6.6% |
| 2026-W49 | per pick | 59 | -1.3% | -2.1% to -0.6% | 37% | 139 | -4.2% | -14.4% to +6.1% |
| 2026-W49 | per fixture (a match's picks averaged) | 38 | -1.3% | -2.1% to -0.5% | 24% | 85 | -2.1% | -12.6% to +8.5% |
| 2026-W50 | per pick | 142 | -1.5% | -1.9% to -1.1% | 25% | 144 | -5.5% | -17.0% to +6.0% |
| 2026-W50 | per fixture (a match's picks averaged) | 95 | -1.4% | -1.8% to -1.0% | 17% | 96 | -4.6% | -15.6% to +6.4% |
| 2026-W51 | per pick | 77 | -1.3% | -2.0% to -0.6% | 27% | 82 | +3.9% | -8.4% to +16.2% |
| 2026-W51 | per fixture (a match's picks averaged) | 72 | -1.3% | -2.0% to -0.6% | 25% | 77 | +4.2% | -7.6% to +15.9% |
| 2026-W52 | per pick | 5 | -1.4% | -3.3% to +0.4% | 20% | 5 | +11.2% | -44.1% to +66.5% |
| 2026-W52 | per fixture (a match's picks averaged) | 5 | -1.4% | -3.3% to +0.4% | 20% | 5 | +11.2% | -44.1% to +66.5% |

## Confidence calibration of shortlisted markets

| Forecast bin | Samples | Average forecast | Observed event rate (frozen probability basis) | Binary Brier |
|---|---:|---:|---:|---:|
| 0%–50% | 113 | 42.3% | 48.7% | 0.2526 |
| 50%–60% | 119 | 55.1% | 62.2% | 0.2399 |
| 60%–70% | 140 | 65.1% | 67.9% | 0.2184 |
| 70%–80% | 383 | 75.9% | 71.8% | 0.2022 |
| 80%–90% | 234 | 83.5% | 80.8% | 0.1563 |
| 90%–100% | 33 | 93.2% | 93.9% | 0.0552 |

Calibration bins report observed outcomes against the originally
recorded reliability-adjusted chance; small buckets are unstable.

## Result-source problems

No provider errors detected.

Accuracy is not calibration or profit. Simulated ROI assumes
one unit staked separately on each settled selection with recorded
pre-kickoff bookmaker decimal odds. These are **not real stakes**;
it is not the return from a ten-leg accumulator.
New execution-policy simulations deduct frozen per-stake costs. Legacy snapshots retain their original gross assumptions; compare policy cohorts separately.
Small samples and stale/invalid prices can undermine conclusions.
A missing, ambiguous or unverified result is **never called a win**.

## Data, execution and experiment health

| League | Model training end | Matches | Days since result | Source check |
|---|---|---:|---:|---|
| Bundesliga | 2026-12-20 | 1658 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Championship | 2026-12-19 | 3024 | 3 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| EPL | 2026-12-21 | 2060 | 1 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Eredivisie | 2026-12-20 | 1681 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| LaLiga | 2026-12-21 | 2072 | 1 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Ligue1 | 2026-12-13 | 1806 | 9 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| PrimeiraLiga | 2026-12-21 | 1662 | 1 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SerieA | 2026-12-20 | 2060 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SuperLig | 2026-12-21 | 1894 | 1 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| UCL | 2026-12-09 | 611 | 13 | CURRENT_WITHIN_PROVIDER_SCHEDULE |
| UEL | 2026-12-10 | 768 | 12 | VERIFIED_WITHIN_24_HOURS |

Latest shortlist audit: {"selected_quotes": 2, "exchange_quotes": 0, "missing_quote_age": 0, "quote_age_over_24h": 0, "costs_recorded": 2, "bookmakers": {"Pinnacle": 2}, "account_availability": "NOT_VERIFIED_WITH_BOOKMAKER_ACCOUNTS", "past_kickoff_count": 0, "upcoming_kickoff_count": 2, "unknown_kickoff_count": 0}.

Source refresh does not retrain stored forecasts. Days since the last match do not by themselves establish missing data.

No forward model trials are generated or captured. The retired trials, their code and their reports were removed on 25 Nov 2026; they are in git history.

Closing coverage: 116 of 126 graded master and cagey picks kicking off in the 7 days to 2026-12-22 have a Pinnacle close (92%; floor 80%).

Line-history coverage: 61 of 61 hourly line-history snapshots expected in the 4 window(s) closed in the 7 days to 2026-12-22 were recorded (100%; alarm under 80%).

**BACKUP ODDS CREDITS LOW**: 457 Odds API credits left on all keys (warning under 600, email under 300); 0 spent in the last 24 hours.

0 of 76 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff.

CLV coverage (real Pinnacle closes): 1288 of 2121 graded picks on the four lists have a real Pinnacle close (61%). 214 of 225 graded picks kicking off in the 7 days to 2026-12-22 have a real Pinnacle close (95%).

Published file sizes: largest published file 16.2 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB.

Fastest-growing files: shown once a second day of sizes is recorded.

Dependency versions at review: {"python": "3.14.11", "numpy": "2.5.5", "pandas": "3.1.2", "scipy": "1.18.1", "requests": "2.34.2", "rapidfuzz": "4.0.1", "python-dotenv": "1.2.4", "coverage": "7.18.0", "PyYAML": "6.0.5"}. Forecast-generation versions are recorded in new frozen snapshot health; legacy generation environments are unknown.

Closing odds: [report](closing_odds/report.md). Latest-selection comparison aligned with headline ROI, with a separate first-entry reference; official close and accepted execution are unverified.

Daily observations: [health_history.json](health_history.json). Frozen forecast health: [pipeline_health.json](pipeline_health.json).

Policy and gameweek results above show sample counts, ROI and calibration. Compare experiments on paired settled forecasts; small samples and changing cohorts cannot establish improvement. Historical missing experimental data is not backfilled.
