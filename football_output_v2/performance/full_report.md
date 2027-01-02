# Forward-only football performance dashboard

The lists you bet, on one screen: [front page](README.md).

Only immutable **Git-archived before-kickoff predictions** are scored.
Asian handicaps settle full/half wins, refunds and full/half losses. ROI includes every settled stake. Won includes half wins, lost includes half losses, and a refund is neither: it didn't lose. Probability/Brier follows the event each pick's rule predicts: v23-v25 and v28 until 7 Dec 2026 a profitable outcome; v22, v26, older Asian and v28 since the no-loss rule (8 Dec 2026) no net loss, so a refund counts as a hit.
Actual results come from football-data.org v4 FINISHED matches;
normal 90-minute results are used, never extra-time/penalty scorelines.
**PROVISIONAL candidates are not audited betting recommendations.**

The main totals use the latest eligible pre-kickoff shortlist entry for each match,
with that prediction's original market, probability, odds and costs. Each match counts once.
Later uploads of an older generation never replace a newer prediction.
Earlier predictions remain in shortlist_run_history.csv;
history rows are correlated records and are excluded from the main totals.
Whole-fixture model metrics and research experiments retain their unique-fixture cohorts.

## Every trigger and review

**Nothing is firing or due now.** Nothing switches by itself: you decide. Expected dates assume the pace so far, breaks not counted. An alarm that has counted for under two weeks uses its list's pace over the last four weeks.

| Trigger | What it watches | Status | Progress | Can it still finish? | Expected | If it fires, you would | Setting |
|---|---|---|---|---|---|---|---|
| Lost picks, master | whether the master loses more picks than its ratings predict, at every 100 graded picks | not firing | 59 of 100 graded picks; 10 lost and 11.7 predicted; fires at about 30 | an alarm: it has no end | next check about 7 Jan 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, Lucky_Picks | whether Lucky_Picks loses more picks than its ratings predict, at every 50 graded picks | not firing | 42 of 50 graded picks; 6 lost and 8.2 predicted; fires at about 17 | an alarm: it has no end | next check about 4 Jan 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Lost picks, cagey list | whether the cagey list loses more picks than its ratings predict: its last 500, at every 250 graded picks | not firing | 66 of 500 graded picks; 13 lost and 13.6 predicted; fires at about 145 | an alarm: it has no end | next check about 1 Feb 2027 | stop betting or halve your stakes, then follow the steps at the top of the weekly report | cagey_correction_config.json, only if the steps say so; clear it in forward-performance.yml |
| Prices taken, value list | whether the value list's prices end up below Pinnacle's closing prices, at 300, 600 and 1,200 graded picks | not firing | 556 of 600 picks with a closing price; quiet at 300: +0.03% over 300 picks and 5 weeks, +0.13 standard errors from zero | an alarm: it has no end | next check about 7 Jan 2027 | check how old the quotes are and how long before kickoff you bet; nothing to switch | nothing to switch |
| Prices taken, cagey list | whether the cagey list's prices end up below Pinnacle's closing prices, at 300, 600 and 1,200 graded picks | not firing | 524 of 600 picks with a closing price; quiet at 300: -0.24% over 300 picks and 5 weeks, -0.68 standard errors from zero | an alarm: it has no end | next check about 11 Jan 2027 | check how old the quotes are and how long before kickoff you bet; nothing to switch | nothing to switch |
| Goal-margin correction, one review | whether the live goal-margin correction (domestic leagues) prices Asian handicaps worse than the one before it | collecting | 383 of 600 domestic matches, 7 of 12 weeks | yes | about 6 Feb 2027 | go back to the correction before it | cagey_correction_config.json cagey_correction_live.domestic "D" |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | collecting | 573 of 600 graded matches, 8 of 12 weeks; log loss -0.0023 against no correction, where below zero is better | yes | with the live correction's own review | turn the correction off | cagey_correction_config.json cagey_correction_enabled false |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line lose more often than predicted | collecting | 27 of 200 graded picks, 3 of 12 weeks; 6 lost, 8.2 predicted | yes | about 3 Aug 2027 | turn the stand-in off, so matches without a 2.5 line go unpriced | cagey_correction_config.json totals_line_fallback false |
| Domestic research model | whether the value list loses more picks than today's domestic research model predicts | collecting | 142 of 600 graded value picks, 3 of 12 weeks; 28 lost, 30.5 predicted | yes | about 6 Mar 2027 | go back to the research model before it | research_config.json research_model.domestic "C6S2" |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | collecting | 72 of 189 graded matches; log loss -0.0221 against the older model, where below zero is better | yes | about 8 Jun 2027 | go back to the older European model | research_config.json live.european "v4" |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | collecting | 63 of 400 on plus lines, 46 of 400 on other lines; plus lines: 11 lost, 12.5 predicted; other lines: 6 lost, 9.1 predicted | yes | about 15 May 2027 | your choice: nothing says Lucky_Picks should change | lucky_picks_config.json tiers.line_order |
| Championship | whether the master's Championship picks lose more often than predicted | collecting | 41 of 200 graded master picks, 3 of 12 weeks; 6 lost, 7.8 predicted | yes | about 18 Mar 2027 | take the Championship out of the lists | championship_config.json shortlists "excluded" |
| Heads-up facts | whether a Heads-up warning goes with more losses than the rating predicts | collecting | 234 of 685 graded master picks | yes | about 7 Mar 2027 | nothing yet: a fact that passes may only be proposed as a rule | nothing to switch |
| Handicap ladder, January check | whether our rating still agrees with Pinnacle's own handicap prices: Championship, Champions League and Europa League matches from 18 December, prices only | collecting | 48 of 100 matches | yes | about 29 Jan 2027 | run python scripts/january_ladder_check.py once; whatever it shows, nothing changes | nothing to switch |
| Closing prices collected | graded master and cagey picks of the last 7 days that have a Pinnacle closing price | not firing | 121 of 121 graded master and cagey picks kicking off in the 7 days to 2027-01-02 have a Pinnacle close (100%; floor 80%). | an alarm: it has no end | — | check the closing-price collector | closing-odds.yml |
| Line history collected | hourly Pinnacle price snapshots of the last 7 days that were recorded | not firing | 77 of 77 hourly line-history snapshots expected in the 6 window(s) closed in the 7 days to 2027-01-02 were recorded (100%; alarm under 80%). | an alarm: it has no end | — | check the line-history collector | line-history.yml |
| Backup odds credits | credits left at the backup odds provider, and whether it was needed | not firing | 501 Odds API credits left on all keys (warning under 300); 0 spent since 01 Jan 07:01 UTC. | an alarm: it has no end | — | check the two free price feeds, then the credits | odds_provider_config.json |
| Matches without a forecast | matches on Pinnacle's board that kicked off without a forecast | not firing | 0 of 64 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff. | an alarm: it has no end | — | add the missing team name or check the forecast runs | odds_provider_team_aliases.json |
| Days without a forecast run | days without a forecast run when matches the lists could have used kicked off | not firing | Days without a forecast run: none in the last 7 days with matches the lists could have used. | an alarm: it has no end | — | check why the scheduled forecast run did not come, and start it by hand | scheduled-forecasts.yml |
| Picks without a result | listed picks still ungraded 48 hours after kickoff | not firing | 0 match(es) without a result 48 hours after kickoff; 2 more are postponed or moved. | an alarm: it has no end | — | find the result's source | performance/result_sources/ |
| Published file sizes | published files close to GitHub's size limit | not firing | largest published file 18.1 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB. | an alarm: it has no end | — | make the file smaller | performance/pipeline_health.json published_files |
| Old model fits | forecasts made with a research fit that should have been refreshed | not firing | Every research model runs on its current fit. | an alarm: it has no end | — | run the refit again | research-c6-fits.yml |
| European matches checked | Champions League and Europa League forecasts with a missing team or model | not firing | No coming match of the newest Champions League and Europa League runs lacks a team or a model. | an alarm: it has no end | — | add the missing team name, or run the refit again, before betting those matches | odds_provider_team_aliases.json, research-c6-fits.yml |

## Headline: closing-line value first, returns second

| View | With a close | Raw closing value | 95% interval | Beat the close | After the margin (n) | 95% interval | Settled | Return per unit | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| per pick | 612 | +0.1% | -0.2% to +0.4% | 49% | -1.7% (619) | -2.0% to -1.5% | 1088 | -0.3% | -3.8% to +2.9% |
| per fixture (a match's picks averaged) | 447 | +0.2% | -0.2% to +0.6% | 51% | -1.7% (447) | -2.1% to -1.3% | 665 | +0.6% | -2.2% to +4.0% |

1113 picks on 689 matches. A match can hold several picks (one per market group); the per-fixture row averages them, so each match counts once. Raw closing value is the frozen price against Pinnacle's closing price: above zero, the pick beat the close. It leads because it is less noisy than returns and does not wait for results. "After the margin" compares the same prices with the close once Pinnacle's margin is taken out, so it sits about the margin lower: a figure near −2% there is the margin, not a bad price. Returns come last: with few matches they are mostly luck. Intervals resample whole kickoff weeks, and none is shown under 6 weeks. Near-kickoff feed quotes are not verified official closing prices.

## Home favourites in Eredivisie, Primeira Liga and Süper Lig (value picks under C6, C6S2 or A2)

C6 was too confident on these leagues' home sides in the holdout (home slope 0.79). Value-shortlist picks backing the home side when the domestic research (C6, C6S2 or A2, named v5) makes it favourite; latest pre-kickoff pick per match.

| League | Matches | Picks | Graded | v5 predicted home win | v4 on the same forecasts | Actual home win |
|---|---|---|---|---|---|---|
| Eredivisie | 16 | 20 | 15 | 57.9% | 57.1% | 53.3% |
| Primeira Liga | 13 | 17 | 13 | 52.7% | 52.6% | 53.8% |
| Super Lig | 24 | 33 | 24 | 57.6% | 57.5% | 66.7% |
| All three | 53 | 70 | 52 | 56.5% | 56.1% | 59.6% |

## Research v6 (CE3n, UCL/UEL) against CE

Released on 14 Nov 2026 without holdout proof (Paul's exception; not proven on the European holdout). European rows stay flagged "unvalidated view". Figures only until the season ends. Judged once, in the first report after the last final (June 2027), on every graded match: see "One-time reviews" in the weekly price-edge report.

| Graded European matches | Weeks | CE3n − CE log loss (AH all) | 95% interval |
|---|---|---|---|
| 72 | 2 | -0.02211 | — |

Intervals resample whole weeks, from 6 weeks.

Calibration on 72 graded European matches (26 with domestic form for both teams); logistic slopes, 1 = calibrated, below 1 too sharp. Reported, not a trigger.

| | Home slope | Away slope |
|---|---|---|
| CE3n | 0.47 | 0.75 |
| CE | 0.40 | 0.74 |

By competition:

| Competition | Graded matches | Weeks | CE3n − CE log loss (AH all) | 95% interval | CE3n home / away slope | CE home / away slope |
|---|---|---|---|---|---|---|
| UCL | 36 | 2 | -0.04766 | — | 0.42 / 0.46 | 0.28 / 0.46 |
| UEL | 36 | 2 | +0.00344 | — | 0.49 / 0.99 | 0.50 / 0.97 |

UCL live check of research v6: passed on the run of 2026-11-23T18:16 UTC (18 UCL fixtures; snapshot 6ad0ac014ab6ed4951104a9b707d33aa10aca058).

UEL live check of research v6: passed on the run of 2026-11-23T18:16 UTC (8 UEL fixtures; snapshot 6ad0ac014ab6ed4951104a9b707d33aa10aca058).

## Cagey correction D_pow2 rollback check

Released for domestic leagues on 17 Nov 2026 after passing its declared holdout test against D (a Bet365 safety check, not a measure of the live effect); UCL and UEL keep D. Judged once, at the first weekly report with at least 600 graded domestic matches and 12 weeks: roll back to D if D_pow2's log loss on AH all lines minus D's, on the same frozen Pinnacle quotes, matches and offers, has a week-resampled 95% interval entirely above zero. Rolling back is setting cagey_correction_config.json cagey_correction_live.domestic to "D". Earlier reports only show the figures.

| Graded domestic matches | Weeks | D_pow2 − D log loss (AH all) | 95% interval | Status |
|---|---|---|---|---|
| 383 | 7 | +0.00192 | -0.00090 to +0.00485 | under review (383 of 600 matches, 7 of 12 weeks) |

Fallbacks to D: where D_pow2's power grid failed its fit check, the run priced the fixture with D (flagged in cagey_correction_fallback) and the match is left out of the comparison above.

| D_pow2 runs | Domestic fixture forecasts | Priced by D (fallback) | Domestic fixtures | Fixtures with a fallback | Graded matches left out |
|---|---|---|---|---|---|
| 106 | 3873 | 0 | 505 | 0 | 0 |

## Cumulative shortlist — latest prediction per match

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| All selections | 71.0% | 733 | 40 | 315 | 1088 | -0.3% |

Unsettled / unverified entries: **25**.
Whole-fixture 1X2 multiclass Brier (n=890): 0.5716

## First-prediction reference — historical comparison

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| Unique fixtures | 78.0% | 482 | 37 | 146 | 665 | +3.7% |

## Latest selections by prediction run (generation UTC)

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| 2026-10-11T06:38:36.451450+00:00 | 100.0% | 2 | 0 | 0 | 2 | +32.0% |
| 2026-10-11T08:16:48.175077+00:00 | 100.0% | 1 | 0 | 0 | 1 | +28.0% |
| 2026-10-11T11:26:44.338551+00:00 | 40.0% | 2 | 0 | 3 | 5 | -42.6% |
| 2026-10-12T16:32:02.915037+00:00 | 50.0% | 1 | 0 | 1 | 2 | -29.0% |
| 2026-10-13T11:03:50.762232+00:00 | 100.0% | 1 | 0 | 0 | 1 | +45.0% |
| 2026-10-13T17:02:53.437005+00:00 | 100.0% | 1 | 0 | 0 | 1 | +18.0% |
| 2026-10-14T11:23:06.552356+00:00 | 100.0% | 1 | 0 | 0 | 1 | +11.0% |
| 2026-10-14T18:13:48.803955+00:00 | 100.0% | 2 | 0 | 0 | 2 | +64.5% |
| 2026-10-14T21:07:53.015698+00:00 | 100.0% | 1 | 0 | 0 | 1 | +27.0% |
| 2026-10-16T22:16:28.500933+00:00 | 100.0% | 1 | 0 | 0 | 1 | +27.0% |
| 2026-10-17T09:46:12.155774+00:00 | 50.0% | 1 | 0 | 1 | 2 | -36.0% |
| 2026-10-17T14:11:18.520879+00:00 | 100.0% | 1 | 0 | 0 | 1 | +61.0% |
| 2026-10-18T09:58:14.607821+00:00 | 100.0% | 1 | 0 | 0 | 1 | +20.0% |
| 2026-10-18T14:35:10.311946+00:00 | 87.5% | 7 | 0 | 1 | 8 | +16.5% |
| 2026-10-19T11:20:16.296665+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-10-19T16:28:42.464993+00:00 | 66.7% | 8 | 0 | 4 | 12 | -11.4% |
| 2026-10-22T10:58:13.963804+00:00 | 100.0% | 1 | 0 | 0 | 1 | +20.0% |
| 2026-10-23T14:36:42.857608+00:00 | 100.0% | 7 | 0 | 0 | 7 | +33.4% |
| 2026-10-23T16:24:03.614429+00:00 | 100.0% | 1 | 0 | 0 | 1 | +15.0% |
| 2026-10-24T14:22:17.608235+00:00 | 100.0% | 2 | 0 | 0 | 2 | +81.0% |
| 2026-10-24T14:27:12.490111+00:00 | 0.0% | 0 | 0 | 2 | 2 | -100.0% |
| 2026-10-25T10:24:47.847996+00:00 | 75.0% | 12 | 0 | 4 | 16 | +2.6% |
| 2026-10-26T11:01:43.961218+00:00 | 100.0% | 0 | 1 | 0 | 1 | +0.0% |
| 2026-10-26T11:45:55.025240+00:00 | 100.0% | 1 | 0 | 0 | 1 | +46.0% |
| 2026-10-29T12:08:22.532184+00:00 | 100.0% | 1 | 0 | 0 | 1 | +34.0% |
| 2026-10-30T12:03:48.308948+00:00 | 100.0% | 0 | 1 | 0 | 1 | +0.0% |
| 2026-10-31T12:03:11.165007+00:00 | 100.0% | 4 | 1 | 0 | 5 | +22.6% |
| 2026-11-01T07:37:30.159727+00:00 | 33.3% | 1 | 0 | 2 | 3 | -58.7% |
| 2026-11-03T13:23:43.479885+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-11-03T13:58:02.173298+00:00 | 100.0% | 2 | 0 | 0 | 2 | +48.0% |
| 2026-11-04T09:31:03.622249+00:00 | 100.0% | 1 | 0 | 0 | 1 | +107.0% |
| 2026-11-04T10:20:33.895771+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-11-05T13:37:38.336530+00:00 | 74.1% | 43 | 0 | 15 | 58 | +14.6% |
| 2026-11-05T16:50:22.659919+00:00 | 70.0% | 14 | 0 | 6 | 20 | -8.2% |
| 2026-11-06T12:17:20.125743+00:00 | 100.0% | 2 | 0 | 0 | 2 | +18.0% |
| 2026-11-06T13:40:19.404227+00:00 | 66.7% | 20 | 0 | 10 | 30 | -10.0% |
| 2026-11-07T11:48:25.259368+00:00 | 73.3% | 11 | 0 | 4 | 15 | -1.8% |
| 2026-11-07T13:54:13.645217+00:00 | 75.0% | 63 | 0 | 21 | 84 | +1.7% |
| 2026-11-08T09:01:04.075316+00:00 | 77.8% | 7 | 0 | 2 | 9 | +13.6% |
| 2026-11-08T12:20:11.356382+00:00 | 76.2% | 64 | 0 | 20 | 84 | +5.5% |
| 2026-11-20T14:29:07.564363+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-11-20T16:53:14.319920+00:00 | 61.5% | 8 | 0 | 5 | 13 | -19.4% |
| 2026-11-21T10:01:28.692132+00:00 | 53.8% | 7 | 0 | 6 | 13 | -11.8% |
| 2026-11-21T14:06:56.472831+00:00 | 65.2% | 14 | 1 | 8 | 23 | +8.5% |
| 2026-11-21T16:19:45.112160+00:00 | 65.4% | 16 | 1 | 9 | 26 | +12.4% |
| 2026-11-22T12:26:43.290856+00:00 | 64.7% | 11 | 0 | 6 | 17 | +7.1% |
| 2026-11-22T13:50:47.131378+00:00 | 55.0% | 11 | 0 | 9 | 20 | -3.4% |
| 2026-11-23T06:15:00.240474+00:00 | 100.0% | 2 | 0 | 0 | 2 | +64.7% |
| 2026-11-23T18:16:57.482339+00:00 | 50.0% | 2 | 0 | 2 | 4 | -28.8% |
| 2026-11-24T08:10:20.197784+00:00 | 66.7% | 2 | 0 | 1 | 3 | -15.3% |
| 2026-11-24T16:35:48.587606+00:00 | 80.0% | 12 | 0 | 3 | 15 | +7.5% |
| 2026-11-25T14:22:45.129589+00:00 | 69.2% | 9 | 0 | 4 | 13 | -3.0% |
| 2026-11-26T15:49:19.625728+00:00 | 44.4% | 4 | 0 | 5 | 9 | -38.5% |
| 2026-11-27T16:30:32.302317+00:00 | 61.5% | 8 | 0 | 5 | 13 | -16.8% |
| 2026-11-28T11:22:15.171041+00:00 | 58.3% | 7 | 0 | 5 | 12 | -10.0% |
| 2026-11-28T14:32:23.269158+00:00 | 69.6% | 39 | 0 | 17 | 56 | -3.2% |
| 2026-11-29T14:34:24.062750+00:00 | 68.2% | 15 | 0 | 7 | 22 | -3.6% |
| 2026-11-30T15:56:26.988665+00:00 | 100.0% | 2 | 0 | 0 | 2 | +56.9% |
| 2026-11-30T17:26:50.328001+00:00 | 100.0% | 1 | 0 | 0 | 1 | +35.0% |
| 2026-11-30T18:49:48.076617+00:00 | 66.7% | 4 | 0 | 2 | 6 | +0.3% |
| 2026-12-02T00:30:31.706056+00:00 | 83.3% | 15 | 0 | 3 | 18 | +20.6% |
| 2026-12-03T05:36:33.721479+00:00 | 50.0% | 1 | 0 | 1 | 2 | -26.0% |
| 2026-12-04T06:22:25.062299+00:00 | 66.7% | 2 | 0 | 1 | 3 | -8.1% |
| 2026-12-04T16:47:22.330225+00:00 | 66.7% | 6 | 0 | 3 | 9 | -5.0% |
| 2026-12-05T10:37:21.292971+00:00 | 47.6% | 10 | 0 | 11 | 21 | -36.1% |
| 2026-12-05T14:48:21.409757+00:00 | 68.6% | 24 | 0 | 11 | 35 | +0.2% |
| 2026-12-06T10:43:27.680316+00:00 | 59.1% | 13 | 0 | 9 | 22 | -15.0% |
| 2026-12-06T14:42:42.784977+00:00 | 75.0% | 15 | 0 | 5 | 20 | +5.1% |
| 2026-12-07T17:32:58.826617+00:00 | 66.7% | 4 | 0 | 2 | 6 | +4.7% |
| 2026-12-08T01:20:38.546523+00:00 | 50.0% | 1 | 0 | 1 | 2 | -0.5% |
| 2026-12-08T17:12:18.964042+00:00 | 76.9% | 9 | 1 | 3 | 13 | +10.2% |
| 2026-12-09T08:49:18.599687+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-12-09T17:06:24.394380+00:00 | 66.7% | 2 | 0 | 1 | 3 | -5.3% |
| 2026-12-09T19:29:33.915995+00:00 | 44.4% | 4 | 0 | 5 | 9 | -36.9% |
| 2026-12-10T17:13:26.005761+00:00 | 83.3% | 8 | 2 | 2 | 12 | +14.7% |
| 2026-12-11T08:14:40.384266+00:00 | 100.0% | 1 | 0 | 0 | 1 | +23.9% |
| 2026-12-11T18:30:20.161889+00:00 | 50.0% | 3 | 1 | 4 | 8 | -35.9% |
| 2026-12-12T06:16:14.552344+00:00 | 100.0% | 3 | 0 | 0 | 3 | +22.4% |
| 2026-12-12T13:33:10.820197+00:00 | 66.7% | 19 | 7 | 13 | 39 | -12.8% |
| 2026-12-13T06:40:13.300802+00:00 | 100.0% | 3 | 1 | 0 | 4 | +38.3% |
| 2026-12-13T12:25:22.033172+00:00 | 67.4% | 26 | 3 | 14 | 43 | -3.2% |
| 2026-12-13T20:34:25.844123+00:00 | 60.0% | 3 | 0 | 2 | 5 | -2.5% |
| 2026-12-14T16:00:13.411142+00:00 | 83.3% | 4 | 1 | 1 | 6 | +6.2% |
| 2026-12-18T16:26:25.943558+00:00 | 71.4% | 5 | 0 | 2 | 7 | +1.4% |
| 2026-12-19T09:25:43.425674+00:00 | 100.0% | 1 | 0 | 0 | 1 | +50.0% |
| 2026-12-19T10:56:43.231138+00:00 | 77.1% | 20 | 7 | 8 | 35 | -3.2% |
| 2026-12-20T08:39:39.497915+00:00 | 50.0% | 1 | 0 | 1 | 2 | -39.1% |
| 2026-12-20T11:00:04.404419+00:00 | 100.0% | 3 | 0 | 0 | 3 | +36.4% |
| 2026-12-20T12:51:38.466015+00:00 | 91.3% | 16 | 5 | 2 | 23 | +13.8% |
| 2026-12-21T16:38:19.232331+00:00 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| 2026-12-21T17:42:44.455175+00:00 | 100.0% | 4 | 0 | 0 | 4 | +39.0% |
| 2026-12-22T13:00:45.551327+00:00 | 100.0% | 2 | 0 | 0 | 2 | +28.9% |
| 2026-12-26T11:57:42.809503+00:00 | 66.7% | 2 | 0 | 1 | 3 | -14.8% |
| 2026-12-26T14:23:40.854897+00:00 | 87.5% | 10 | 4 | 2 | 16 | +10.6% |
| 2026-12-27T12:07:57.651762+00:00 | 50.0% | 2 | 0 | 2 | 4 | -32.9% |
| 2026-12-28T14:54:56.667430+00:00 | 100.0% | 3 | 0 | 0 | 3 | +34.2% |
| 2026-12-29T17:29:23.917996+00:00 | 70.6% | 11 | 1 | 5 | 17 | -7.1% |
| 2026-12-30T13:11:52.624884+00:00 | 87.5% | 6 | 1 | 1 | 8 | +10.7% |
| 2027-01-01T10:50:48.521380+00:00 | 100.0% | 1 | 0 | 0 | 1 | +37.9% |
| 2027-01-01T14:37:37.013332+00:00 | 75.0% | 8 | 1 | 3 | 12 | -2.7% |
| 2027-01-02T07:01:12.875222+00:00 | — | 0 | 0 | 0 | 0 | — |

## STRICT versus PROVISIONAL

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| PROVISIONAL | 69.0% | 20 | 0 | 9 | 29 | -9.0% |
| STRICT | 71.1% | 713 | 40 | 306 | 1059 | -0.0% |

## By policy

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| 48h-ah-price-edge-cagey-v28 | 70.5% | 672 | 37 | 296 | 1005 | -0.6% |
| 48h-top-ten-probability-ev-no-under35-v14 | 77.8% | 7 | 0 | 2 | 9 | +3.6% |
| 48h-top-twelve-probability-ev-no-under35-v15 | 66.7% | 8 | 0 | 4 | 12 | -11.4% |
| 48h-top-twelve-profitable-win-probability-v23 | 100.0% | 1 | 0 | 0 | 1 | +15.0% |
| 48h-two-per-market-group-probability-ev-corners-cards-v25 | 75.0% | 12 | 0 | 4 | 16 | +2.6% |
| 48h-two-per-market-group-probability-ev-v24 | 50.0% | 2 | 0 | 2 | 4 | -9.5% |
| 48h-zero-tolerance-ev05-no-loss75-corners-v26 | 83.3% | 7 | 3 | 2 | 12 | +1.4% |
| 48h-zero-tolerance-ev1-common-no-loss75-v22 | 100.0% | 8 | 0 | 0 | 8 | +31.7% |
| 72h-all-markets-ev15-one-book-v6 | 100.0% | 1 | 0 | 0 | 1 | +45.0% |
| 72h-all-markets-net-ev15-execution-v7 | 100.0% | 5 | 0 | 0 | 5 | +37.0% |
| 72h-seven-markets-fresh-references-net-ev15-v11 | 80.0% | 4 | 0 | 1 | 5 | +7.2% |
| 72h-ucl-v2 | 100.0% | 1 | 0 | 0 | 1 | +28.0% |
| 72h-ucl-v3 | 42.9% | 3 | 0 | 4 | 7 | -38.7% |
| legacy/unspecified | 100.0% | 2 | 0 | 0 | 2 | +32.0% |

## By market

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| Asian Handicap Away +0.00 | 77.3% | 13 | 4 | 5 | 22 | +6.3% |
| Asian Handicap Away +0.25 | 82.9% | 34 | 0 | 7 | 41 | +19.2% |
| Asian Handicap Away +0.50 | 75.0% | 3 | 0 | 1 | 4 | +44.5% |
| Asian Handicap Away +0.75 | 50.0% | 1 | 0 | 1 | 2 | -8.0% |
| Asian Handicap Away +1.00 | 77.8% | 40 | 9 | 14 | 63 | -1.5% |
| Asian Handicap Away +1.25 | 76.4% | 55 | 0 | 17 | 72 | +2.1% |
| Asian Handicap Away +1.50 | 75.0% | 6 | 0 | 2 | 8 | +6.5% |
| Asian Handicap Away +1.75 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| Asian Handicap Away +2.00 | 81.1% | 24 | 6 | 7 | 37 | +4.5% |
| Asian Handicap Away +2.25 | 68.0% | 34 | 0 | 16 | 50 | -4.0% |
| Asian Handicap Away +2.50 | 66.7% | 2 | 0 | 1 | 3 | +2.7% |
| Asian Handicap Away +2.75 | 100.0% | 1 | 0 | 0 | 1 | +97.0% |
| Asian Handicap Away +3.00 | 85.7% | 4 | 2 | 1 | 7 | +3.2% |
| Asian Handicap Away +3.25 | 80.0% | 4 | 0 | 1 | 5 | +10.8% |
| Asian Handicap Away +3.50 | 100.0% | 1 | 0 | 0 | 1 | +46.3% |
| Asian Handicap Away -0.25 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -0.50 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -0.75 | 80.0% | 4 | 0 | 1 | 5 | +31.2% |
| Asian Handicap Away -1.00 | 0.0% | 0 | 0 | 2 | 2 | -100.0% |
| Asian Handicap Away -1.25 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -1.50 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -1.75 | 100.0% | 1 | 0 | 0 | 1 | +84.0% |
| Asian Handicap Away -2.00 | 100.0% | 1 | 0 | 0 | 1 | +50.8% |
| Asian Handicap Away -2.25 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -2.50 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -2.75 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Away -3.00 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home +0.00 | 75.6% | 22 | 9 | 10 | 41 | +1.0% |
| Asian Handicap Home +0.25 | 80.9% | 38 | 0 | 9 | 47 | +7.5% |
| Asian Handicap Home +0.50 | 75.0% | 9 | 0 | 3 | 12 | +4.8% |
| Asian Handicap Home +0.75 | 66.7% | 2 | 0 | 1 | 3 | +20.0% |
| Asian Handicap Home +1.00 | 75.0% | 31 | 5 | 12 | 48 | -1.7% |
| Asian Handicap Home +1.25 | 80.4% | 37 | 0 | 9 | 46 | +10.1% |
| Asian Handicap Home +1.50 | 58.3% | 7 | 0 | 5 | 12 | -20.9% |
| Asian Handicap Home +1.75 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home +2.00 | 85.7% | 10 | 2 | 2 | 14 | +9.4% |
| Asian Handicap Home +2.25 | 69.2% | 9 | 0 | 4 | 13 | -1.6% |
| Asian Handicap Home +2.50 | 60.0% | 3 | 0 | 2 | 5 | -25.7% |
| Asian Handicap Home +2.75 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home +3.00 | 50.0% | 0 | 1 | 1 | 2 | -50.0% |
| Asian Handicap Home +3.25 | 50.0% | 1 | 0 | 1 | 2 | -28.6% |
| Asian Handicap Home +3.50 | 100.0% | 1 | 0 | 0 | 1 | +48.8% |
| Asian Handicap Home -0.25 | 0.0% | 0 | 0 | 2 | 2 | -75.0% |
| Asian Handicap Home -0.50 | 77.8% | 7 | 0 | 2 | 9 | +42.6% |
| Asian Handicap Home -0.75 | 44.4% | 4 | 0 | 5 | 9 | -45.5% |
| Asian Handicap Home -1.00 | 66.7% | 2 | 2 | 2 | 6 | -22.4% |
| Asian Handicap Home -1.25 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home -1.50 | 50.0% | 2 | 0 | 2 | 4 | -9.5% |
| Asian Handicap Home -1.75 | 0.0% | 0 | 0 | 1 | 1 | -100.0% |
| Asian Handicap Home -2.00 | 0.0% | 0 | 0 | 2 | 2 | -100.0% |
| Asian Handicap Home -2.25 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home -2.50 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home -2.75 | — | 0 | 0 | 0 | 0 | — |
| Asian Handicap Home -3.00 | — | 0 | 0 | 0 | 0 | — |
| Away win | 54.6% | 53 | 0 | 44 | 97 | -6.1% |
| Both Teams to Score - Yes | 66.7% | 2 | 0 | 1 | 3 | +0.7% |
| Corners Over 10.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Over 11.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Over 12.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Over 7.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Over 8.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Over 9.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Under 10.5 | 100.0% | 2 | 0 | 0 | 2 | +51.0% |
| Corners Under 11.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Under 12.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Under 7.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Under 8.5 | — | 0 | 0 | 0 | 0 | — |
| Corners Under 9.5 | — | 0 | 0 | 0 | 0 | — |
| Double Chance 12 | 78.8% | 52 | 0 | 14 | 66 | +0.3% |
| Double Chance 1X | 81.2% | 26 | 0 | 6 | 32 | +0.5% |
| Double Chance X2 | 73.7% | 14 | 0 | 5 | 19 | +3.2% |
| Draw | — | 0 | 0 | 0 | 0 | — |
| Home win | 61.3% | 114 | 0 | 72 | 186 | -2.4% |
| Over 1.5 | 75.3% | 55 | 0 | 18 | 73 | -6.9% |
| Under 3.5 | 40.0% | 2 | 0 | 3 | 5 | -46.0% |

## By league

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| Bundesliga | 69.6% | 65 | 6 | 31 | 102 | -3.3% |
| Championship | 81.2% | 31 | 8 | 9 | 48 | +4.1% |
| Eredivisie | 66.0% | 60 | 2 | 32 | 94 | -6.4% |
| La Liga | 69.5% | 83 | 6 | 39 | 128 | -3.2% |
| Ligue 1 | 70.5% | 61 | 1 | 26 | 88 | -0.3% |
| Premier League | 70.6% | 110 | 5 | 48 | 163 | +0.9% |
| Primeira Liga | 79.7% | 57 | 2 | 15 | 74 | +11.4% |
| Serie A | 67.5% | 80 | 5 | 41 | 126 | -6.1% |
| Super Lig | 74.7% | 72 | 2 | 25 | 99 | +10.8% |
| UEFA Champions League | 70.5% | 54 | 1 | 23 | 78 | -0.9% |
| UEFA Europa League | 70.5% | 60 | 2 | 26 | 88 | -3.7% |

## Gameweeks

| Group | Didn't lose | Won | Refunded | Lost | Graded | Simulated ROI |
|---|---:|---:|---:|---:|---:|---:|
| 2026-W41 | 40.0% | 2 | 0 | 3 | 5 | -49.6% |
| 2026-W42 | 87.5% | 21 | 0 | 3 | 24 | +19.5% |
| 2026-W43 | 73.2% | 30 | 0 | 11 | 41 | +0.5% |
| 2026-W44 | 84.6% | 8 | 3 | 2 | 13 | +2.6% |
| 2026-W45 | 73.9% | 227 | 0 | 80 | 307 | +3.7% |
| 2026-W47 | 61.1% | 67 | 2 | 44 | 113 | +0.6% |
| 2026-W48 | 67.1% | 100 | 0 | 49 | 149 | -6.0% |
| 2026-W49 | 66.9% | 93 | 0 | 46 | 139 | -4.2% |
| 2026-W50 | 68.1% | 83 | 15 | 46 | 144 | -5.5% |
| 2026-W51 | 80.5% | 53 | 13 | 16 | 82 | +3.9% |
| 2026-W52 | 80.0% | 20 | 4 | 6 | 30 | +3.6% |
| 2026-W53 | 78.0% | 29 | 3 | 9 | 41 | +1.8% |

## Gameweeks: closing-line value first, per pick and per fixture

| List | View | With a close | Raw closing value | 95% interval | Beat the close | After the margin (n) | 95% interval | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-W41 | per pick | 0 | — | — | — | — | — | 5 | -49.6% | — |
| 2026-W41 | per fixture (a match's picks averaged) | 0 | — | — | — | — | — | 5 | -49.6% | — |
| 2026-W42 | per pick | 14 | +0.9% | — | 43% | -1.4% (14) | — | 24 | +19.5% | — |
| 2026-W42 | per fixture (a match's picks averaged) | 14 | +0.9% | — | 43% | -1.4% (14) | — | 24 | +19.5% | — |
| 2026-W43 | per pick | 30 | -0.9% | — | 43% | -3.1% (30) | — | 41 | +0.5% | — |
| 2026-W43 | per fixture (a match's picks averaged) | 30 | -0.9% | — | 43% | -3.1% (30) | — | 41 | +0.5% | — |
| 2026-W44 | per pick | 12 | +1.6% | — | 50% | -0.1% (12) | — | 13 | +2.6% | — |
| 2026-W44 | per fixture (a match's picks averaged) | 12 | +1.6% | — | 50% | -0.1% (12) | — | 13 | +2.6% | — |
| 2026-W45 | per pick | 45 | +0.6% | — | 51% | -1.6% (49) | — | 307 | +3.7% | — |
| 2026-W45 | per fixture (a match's picks averaged) | 19 | +1.8% | — | 63% | -0.2% (19) | — | 96 | +2.8% | — |
| 2026-W47 | per pick | 67 | -0.3% | — | 43% | -2.2% (67) | — | 113 | +0.6% | — |
| 2026-W47 | per fixture (a match's picks averaged) | 34 | -0.6% | — | 44% | -2.6% (34) | — | 62 | +5.7% | — |
| 2026-W48 | per pick | 95 | -0.5% | — | 46% | -2.2% (98) | — | 149 | -6.0% | — |
| 2026-W48 | per fixture (a match's picks averaged) | 62 | -0.5% | — | 42% | -2.3% (62) | — | 95 | -4.1% | — |
| 2026-W49 | per pick | 59 | +0.4% | — | 56% | -1.3% (59) | — | 139 | -4.2% | — |
| 2026-W49 | per fixture (a match's picks averaged) | 38 | +0.5% | — | 74% | -1.3% (38) | — | 85 | -2.1% | — |
| 2026-W50 | per pick | 142 | +0.3% | — | 49% | -1.5% (142) | — | 144 | -5.5% | — |
| 2026-W50 | per fixture (a match's picks averaged) | 95 | +0.4% | — | 51% | -1.4% (95) | — | 96 | -4.6% | — |
| 2026-W51 | per pick | 77 | +0.5% | — | 56% | -1.3% (77) | — | 82 | +3.9% | — |
| 2026-W51 | per fixture (a match's picks averaged) | 72 | +0.5% | — | 58% | -1.3% (72) | — | 77 | +4.2% | — |
| 2026-W52 | per pick | 30 | +0.5% | — | 50% | -1.3% (30) | — | 30 | +3.6% | — |
| 2026-W52 | per fixture (a match's picks averaged) | 30 | +0.5% | — | 50% | -1.3% (30) | — | 30 | +3.6% | — |
| 2026-W53 | per pick | 41 | +0.0% | — | 44% | -1.7% (41) | — | 41 | +1.8% | — |
| 2026-W53 | per fixture (a match's picks averaged) | 41 | +0.0% | — | 44% | -1.7% (41) | — | 41 | +1.8% | — |

## Confidence calibration of shortlisted markets

| Forecast bin | Samples | Average forecast | Observed event rate (frozen probability basis) | Binary Brier |
|---|---:|---:|---:|---:|
| 0%–50% | 113 | 42.3% | 48.7% | 0.2526 |
| 50%–60% | 119 | 55.1% | 62.2% | 0.2399 |
| 60%–70% | 140 | 65.1% | 67.9% | 0.2184 |
| 70%–80% | 429 | 76.0% | 72.3% | 0.1998 |
| 80%–90% | 254 | 83.4% | 81.1% | 0.1539 |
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
| Bundesliga | 2026-12-20 | 1658 | 13 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Championship | 2026-12-29 | 3048 | 4 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| EPL | 2027-01-01 | 2081 | 1 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Eredivisie | 2026-12-20 | 1681 | 13 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| LaLiga | 2026-12-21 | 2072 | 12 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Ligue1 | 2026-12-13 | 1806 | 20 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| PrimeiraLiga | 2026-12-30 | 1671 | 3 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SerieA | 2026-12-20 | 2060 | 13 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| SuperLig | 2026-12-21 | 1894 | 12 | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| UCL | 2026-12-09 | 611 | 24 | CURRENT_WITHIN_PROVIDER_SCHEDULE |
| UEL | 2026-12-10 | 768 | 23 | VERIFIED_WITHIN_24_HOURS |

Latest shortlist audit: {"selected_quotes": 22, "exchange_quotes": 0, "missing_quote_age": 0, "quote_age_over_24h": 0, "costs_recorded": 22, "bookmakers": {"Pinnacle": 22}, "account_availability": "NOT_VERIFIED_WITH_BOOKMAKER_ACCOUNTS", "past_kickoff_count": 0, "upcoming_kickoff_count": 22, "unknown_kickoff_count": 0}.

Source refresh does not retrain stored forecasts. Days since the last match do not by themselves establish missing data.

No forward model trials are generated or captured. The retired trials, their code and their reports were removed on 25 Nov 2026; they are in git history.

Closing coverage: 121 of 121 graded master and cagey picks kicking off in the 7 days to 2027-01-02 have a Pinnacle close (100%; floor 80%).

Line-history coverage: 77 of 77 hourly line-history snapshots expected in the 6 window(s) closed in the 7 days to 2027-01-02 were recorded (100%; alarm under 80%).

Backup odds feed: 501 Odds API credits left on all keys (warning under 300); 0 spent since 01 Jan 07:01 UTC.

0 of 64 matches on Pinnacle's board that kicked off in the last 7 days had no forecast before kickoff.

Days without a forecast run: none in the last 7 days with matches the lists could have used.

CLV coverage (real Pinnacle closes): 1520 of 2354 graded picks on the four lists have a real Pinnacle close (65%). 224 of 225 graded picks kicking off in the 7 days to 2027-01-02 have a real Pinnacle close (100%).

Published file sizes: largest published file 18.1 MB (football_output_v2/performance/closing_odds/selections.json); GitHub refuses files over 100 MiB.

Fastest-growing files over the last 7 day(s):

| File | Size (MB) | Growth (MB) | Days to the limit at this pace |
|---|---:|---:|---:|
| football_output_v2/performance/closing_odds/selections.json | 18.1 | +1.5 | 418 |
| football_output_v2/performance/closing_odds/first_prediction_selections.json | 17.2 | +1.3 | 455 |
| football_output_v2/raw/all_leagues_predictions.csv | 5.0 | +1.3 | 549 |
| football_output_v2/performance/price_edge_v27/all_recommendation_generations.csv | 16.7 | +1.0 | 600 |
| football_output_v2/performance/price_edge_v27/picks.csv | 11.8 | +1.0 | 650 |

Dependency versions at review: {"python": "3.14.11", "numpy": "2.6.0", "pandas": "3.1.2", "scipy": "1.18.1", "requests": "2.34.2", "rapidfuzz": "4.0.1", "python-dotenv": "1.2.5", "coverage": "7.18.1", "PyYAML": "6.0.5"}. Forecast-generation versions are recorded in new frozen snapshot health; legacy generation environments are unknown.

Closing odds: [report](closing_odds/report.md). Latest-selection comparison aligned with headline ROI, with a separate first-entry reference; official close and accepted execution are unverified.

Daily observations: [health_history.json](health_history.json). Frozen forecast health: [pipeline_health.json](pipeline_health.json).

Policy and gameweek results above show sample counts, ROI and calibration. Compare experiments on paired settled forecasts; small samples and changing cohorts cannot establish improvement. Historical missing experimental data is not backfilled.
