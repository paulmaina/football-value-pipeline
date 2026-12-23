# Forward-only football performance dashboard

The lists you bet, on one screen: [front page](README.md).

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

**Nothing is firing or due now.** Nothing switches by itself: you decide. Expected dates assume the pace so far, breaks not counted. An alarm that has counted for under two weeks uses its list's pace over the last four weeks.

| Trigger | What it watches | Status | Progress | Can it still finish? | Expected | If it fires, you would | Setting |
|---|---|---|---|---|---|---|---|
| Lost picks, master | whether the master loses more picks than its ratings predict, at every 100 graded picks | not firing | 2 of 100 graded picks; 0 lost and 0.4 predicted; fires at about 29 | an alarm: it has no end | next check about 2 Jan 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, Lucky_Picks | whether Lucky_Picks loses more picks than its ratings predict, at every 50 graded picks | not firing | 2 of 50 graded picks; 0 lost and 0.4 predicted; fires at about 17 | an alarm: it has no end | next check about 8 Jan 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, cagey list | whether the cagey list loses more picks than its ratings predict: its last 500, at every 250 graded picks | not firing | 2 of 500 graded picks; 0 lost and 0.4 predicted; fires at about 146 | an alarm: it has no end | next check about 19 Jan 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Prices taken, value list | whether the value list's prices end up below Pinnacle's closing prices, at 300, 600 and 1,200 graded picks | not firing | 492 of 600 picks with a closing price; quiet at 300: +0.03% over 300 picks and 5 weeks, +0.13 standard errors from zero | an alarm: it has no end | next check about 3 Jan 2027 | check how old the quotes are and how long before kickoff you bet; nothing to switch | nothing to switch |
| Prices taken, cagey list | whether the cagey list's prices end up below Pinnacle's closing prices, at 300, 600 and 1,200 graded picks | not firing | 460 of 600 picks with a closing price; quiet at 300: -0.24% over 300 picks and 5 weeks, -0.68 standard errors from zero | an alarm: it has no end | next check about 7 Jan 2027 | check how old the quotes are and how long before kickoff you bet; nothing to switch | nothing to switch |
| Goal-margin correction, one review | whether the live goal-margin correction (domestic leagues) prices Asian handicaps worse than the one before it | collecting | 317 of 600 domestic matches, 6 of 12 weeks | yes | about 3 Feb 2027 | go back to the correction before it | cagey_correction_config.json cagey_correction_live.domestic "D" |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | collecting | 509 of 600 graded matches, 7 of 12 weeks; log loss -0.0031 against no correction, where below zero is better | yes | with the live correction's own review | turn the correction off | cagey_correction_config.json cagey_correction_enabled false |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line lose more often than predicted | collecting | 27 of 200 graded picks, 3 of 12 weeks; 6 lost, 8.2 predicted | yes | about 22 May 2027 | turn the stand-in off, so matches without a 2.5 line go unpriced | cagey_correction_config.json totals_line_fallback false |
| Domestic research model | whether the value list loses more picks than today's domestic research model predicts | collecting | 78 of 600 graded value picks, 2 of 12 weeks; 14 lost, 16.8 predicted | yes | about 3 Mar 2027 | go back to the research model before it | research_config.json research_model.domestic "C6S2" |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | collecting | 72 of 189 graded matches; log loss -0.0221 against the older model, where below zero is better | yes | about 8 Jun 2027 | go back to the older European model | research_config.json live.european "v4" |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | collecting | 30 of 400 on plus lines, 22 of 400 on other lines; plus lines: 4 lost, 5.8 predicted; other lines: 3 lost, 4.4 predicted | yes | about 29 Apr 2027 | your choice: nothing says Lucky_Picks should change | lucky_picks_config.json tiers.line_order |
| Championship | whether the master's Championship picks lose more often than predicted | collecting | 9 of 200 graded master picks, 1 of 12 weeks; 1 lost, 1.5 predicted | yes | about 10 Jul 2027 | take the Championship out of the lists | championship_config.json shortlists "excluded" |
| Heads-up facts | whether a Heads-up warning goes with more losses than the rating predicts | collecting | 177 of 685 graded master picks | yes | about 28 Feb 2027 | nothing yet: a fact that passes may only be proposed as a rule | nothing to switch |
| Closing prices collected | graded master and cagey picks of the last 7 days that have a Pinnacle closing price | not firing | 120 of 130 graded master and cagey picks kicking off in the 7 days to 2026-12-23 have a Pinnacle close (92%; floor 80%). | an alarm: it has no end | — | check the closing-price collector | closing-odds.yml |
| Line history collected | hourly Pinnacle price snapshots of the last 7 days that were recorded | not firing | 72 of 72 hourly line-history snapshots expected in the 5 window(s) closed in the 7 days to 2026-12-23 were recorded (100%; alarm under 80%). | an alarm: it has no end | — | check the line-history collector | line-history.yml |
| Backup odds credits | credits left at the backup odds provider, and whether it was needed | not firing | 457 Odds API credits left on all keys (warning under 300); 0 spent in the last 24 hours. | an alarm: it has no end | — | check the two free price feeds, then the credits | odds_provider_config.json |
| Matches without a forecast | matches on Pinnacle's board that kicked off without a forecast | not firing | 0 of 78 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff. | an alarm: it has no end | — | add the missing team name or check the forecast runs | odds_provider_team_aliases.json |
| Picks without a result | listed picks still ungraded 48 hours after kickoff | not firing | 0 match(es) without a result 48 hours after kickoff; 3 more are postponed or moved. | an alarm: it has no end | — | find the result's source | performance/result_sources/ |
| Published file sizes | published files close to GitHub's size limit | not firing | largest published file 16.2 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB. | an alarm: it has no end | — | make the file smaller | performance/pipeline_health.json published_files |
| Old model fits | forecasts made with a research fit that should have been refreshed | not firing | Every research model runs on its current fit. | an alarm: it has no end | — | run the refit again | research-c6-fits.yml |

## Headline: closing-line value first, returns second

| View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| per pick | 555 | -1.7% | -2.1% to -1.4% | 28% | 1024 | -0.4% | -4.4% to +3.7% |
| per fixture (a match's picks averaged) | 383 | -1.7% | -2.1% to -1.3% | 22% | 601 | +0.5% | -3.7% to +4.8% |

1029 picks on 604 matches. A match can hold several picks (one per market group); the per-fixture row averages them, so each match counts once. Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices.

## Home favourites in Eredivisie, Primeira Liga and Süper Lig (value picks under C6, C6S2 or A2)

C6 was too confident on these leagues' home sides in the holdout (home slope 0.79). Value-shortlist picks backing the home side when the domestic research (C6, C6S2 or A2, named v5) makes it favourite; latest pre-kickoff pick per match.

| League | Matches | Picks | Graded | v5 predicted home win | v4 on the same forecasts | Actual home win |
|---|---|---|---|---|---|---|
| Eredivisie | 16 | 20 | 15 | 57.9% | 57.1% | 53.3% |
| Primeira Liga | 12 | 16 | 12 | 52.9% | 52.9% | 50.0% |
| Super Lig | 24 | 33 | 24 | 57.6% | 57.5% | 66.7% |
| All three | 52 | 69 | 51 | 56.6% | 56.3% | 58.8% |

## Research v6 (CE3n, UCL/UEL) against CE

Released on 14 Nov 2026 without holdout proof (Paul's exception; not proven on the European holdout). European rows stay flagged "unvalidated view". Figures only until the season ends. Judged once, in the first report after the last final (June 2027), on every graded match: see "One-time reviews" in the weekly price-edge report.

| Graded European matches | Weeks | CE3n − CE log loss (AH all) | 95% interval |
|---|---|---|---|
| 72 | 2 | -0.02211 | -0.05432 to +0.01010 |

Calibration on 72 graded European matches (26 with domestic form for both teams); logistic slopes, 1 = calibrated, below 1 too sharp. Reported, not a trigger.

| | Home slope | Away slope |
|---|---|---|
| CE3n | 0.47 | 0.75 |
| CE | 0.40 | 0.74 |

By competition:

| Competition | Graded matches | Weeks | CE3n − CE log loss (AH all) | 95% interval | CE3n home / away slope | CE home / away slope |
|---|---|---|---|---|---|---|
| UCL | 36 | 2 | -0.04766 | -0.10523 to +0.00990 | 0.42 / 0.46 | 0.28 / 0.46 |
| UEL | 36 | 2 | +0.00344 | -0.00341 to +0.01029 | 0.49 / 0.99 | 0.50 / 0.97 |

UCL live check of research v6: passed on the run of 2026-11-23T18:16 UTC (18 UCL fixtures; snapshot 6ad0ac014ab6ed4951104a9b707d33aa10aca058).

## Cagey correction D_pow2 rollback check

Released for domestic leagues on 17 Nov 2026 after passing its declared holdout test against D (a Bet365 safety check, not a measure of the live effect); UCL and UEL keep D. Judged once, at the first weekly report with at least 600 graded domestic matches and 12 weeks: roll back to D if D_pow2's log loss on AH all lines minus D's, on the same frozen Pinnacle quotes, matches and offers, has a week-resampled 95% interval entirely above zero. Rolling back is setting cagey_correction_config.json cagey_correction_live.domestic to "D". Earlier reports only show the figures.

| Graded domestic matches | Weeks | D_pow2 − D log loss (AH all) | 95% interval | Status |
|---|---|---|---|---|
| 317 | 6 | +0.00249 | +0.00008 to +0.00554 | under review (317 of 600 matches, 6 of 12 weeks) |

Fallbacks to D: where D_pow2's power grid failed its fit check, the run priced the fixture with D (flagged in cagey_correction_fallback) and the match is left out of the comparison above.

| D_pow2 runs | Domestic fixture forecasts | Priced by D (fallback) | Domestic fixtures | Fixtures with a fallback | Graded matches left out |
|---|---|---|---|---|---|
| 87 | 3301 | 0 | 387 | 0 | 0 |

## Cumulative shortlist — latest prediction per match

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| All selections | 1024 | 690-301 | 67.4% | -0.4% |

Unsettled / unverified entries: **5**.
Whole-fixture 1X2 multiclass Brier (n=826): 0.5696

## First-prediction reference — historical comparison

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| Unique fixtures | 601 | 438-133 | 72.9% | +3.8% |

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
| 2026-12-22T13:00:45.551327+00:00 | 2 | 2-0 | 100.0% | +28.9% |

## STRICT versus PROVISIONAL

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| PROVISIONAL | 29 | 20-9 | 69.0% | -9.0% |
| STRICT | 995 | 670-292 | 67.3% | -0.1% |

## By policy

| Group | Graded | W-L | Win rate | Simulated ROI |
|---|---:|---:|---:|---:|
| 48h-ah-price-edge-cagey-v28 | 941 | 629-282 | 66.8% | -0.7% |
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
| Asian Handicap Away +2.00 | 31 | 20-6 | 64.5% | +4.4% |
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
| Asian Handicap Home -1.00 | 6 | 2-2 | 33.3% | -22.4% |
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
| Primeira Liga | 67 | 51-14 | 76.1% | +11.4% |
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
| 2026-W52 | 7 | 6-1 | 85.7% | +16.3% |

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
| 2026-W52 | per pick | 7 | -1.5% | -2.8% to -0.2% | 14% | 7 | +16.3% | -22.5% to +55.0% |
| 2026-W52 | per fixture (a match's picks averaged) | 7 | -1.5% | -2.8% to -0.2% | 14% | 7 | +16.3% | -22.5% to +55.0% |

## Confidence calibration of shortlisted markets

| Forecast bin | Samples | Average forecast | Observed event rate (frozen probability basis) | Binary Brier |
|---|---:|---:|---:|---:|
| 0%–50% | 113 | 42.3% | 48.7% | 0.2526 |
| 50%–60% | 119 | 55.1% | 62.2% | 0.2399 |
| 60%–70% | 140 | 65.1% | 67.9% | 0.2184 |
| 70%–80% | 384 | 75.9% | 71.9% | 0.2018 |
| 80%–90% | 235 | 83.5% | 80.9% | 0.1558 |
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
| Bundesliga | 2026-12-20 | 1658 | 3 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Championship | 2026-12-19 | 3024 | 4 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| EPL | 2026-12-21 | 2060 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Eredivisie | 2026-12-20 | 1681 | 3 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| LaLiga | 2026-12-21 | 2072 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Ligue1 | 2026-12-13 | 1806 | 10 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| PrimeiraLiga | 2026-12-21 | 1662 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SerieA | 2026-12-20 | 2060 | 3 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SuperLig | 2026-12-21 | 1894 | 2 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| UCL | 2026-12-09 | 611 | 14 | REFRESH_OVERDUE |
| UEL | 2026-12-10 | 768 | 13 | VERIFIED_WITHIN_24_HOURS |

Latest shortlist audit: {"selected_quotes": 2, "exchange_quotes": 0, "missing_quote_age": 0, "quote_age_over_24h": 0, "costs_recorded": 2, "bookmakers": {"Pinnacle": 2}, "account_availability": "NOT_VERIFIED_WITH_BOOKMAKER_ACCOUNTS", "past_kickoff_count": 2, "upcoming_kickoff_count": 0, "unknown_kickoff_count": 0}.

Source refresh does not retrain stored forecasts. Days since the last match do not by themselves establish missing data.

No forward model trials are generated or captured. The retired trials, their code and their reports were removed on 25 Nov 2026; they are in git history.

Closing coverage: 120 of 130 graded master and cagey picks kicking off in the 7 days to 2026-12-23 have a Pinnacle close (92%; floor 80%).

Line-history coverage: 72 of 72 hourly line-history snapshots expected in the 5 window(s) closed in the 7 days to 2026-12-23 were recorded (100%; alarm under 80%).

Backup odds feed: 457 Odds API credits left on all keys (warning under 300); 0 spent in the last 24 hours.

0 of 78 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff.

CLV coverage (real Pinnacle closes): 1296 of 2129 graded picks on the four lists have a real Pinnacle close (61%). 222 of 233 graded picks kicking off in the 7 days to 2026-12-23 have a real Pinnacle close (95%).

Published file sizes: largest published file 16.2 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB.

Fastest-growing files over the last 1 day(s):

| File | Size (MB) | Growth (MB) | Days to the limit at this pace |
|---|---:|---:|---:|
| football_output_v2/performance/health_history.json | 2.4 | +0.0 | 3183 |
| football_output_v2/performance/clv_report/candidates.csv | 3.8 | +0.0 | 6037 |
| football_output_v2/performance/closing_odds/selections.json | 16.2 | +0.0 | 68767 |
| football_output_v2/performance/closing_odds/first_prediction_selections.json | 15.5 | +0.0 | 69387 |
| football_output_v2/performance/workflow_health.json | 4.2 | +0.0 | 94531 |

Dependency versions at review: {"python": "3.14.11", "numpy": "2.5.5", "pandas": "3.1.2", "scipy": "1.18.1", "requests": "2.34.2", "rapidfuzz": "4.0.1", "python-dotenv": "1.2.4", "coverage": "7.18.0", "PyYAML": "6.0.5"}. Forecast-generation versions are recorded in new frozen snapshot health; legacy generation environments are unknown.

Closing odds: [report](closing_odds/report.md). Latest-selection comparison aligned with headline ROI, with a separate first-entry reference; official close and accepted execution are unverified.

Daily observations: [health_history.json](health_history.json). Frozen forecast health: [pipeline_health.json](pipeline_health.json).

Policy and gameweek results above show sample counts, ROI and calibration. Compare experiments on paired settled forecasts; small samples and changing cohorts cannot establish improvement. Historical missing experimental data is not backfilled.
