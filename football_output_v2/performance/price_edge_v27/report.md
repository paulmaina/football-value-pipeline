# v27/v28 price-edge tracking

## Lost picks against predicted

**No alarm is on.** A lost pick ended below zero; a refund is not a loss. Predicted lost is what the ratings expected before kickoff. "Fires at" is for the next check. Totals only, because these matches are in locked test periods.

| List | Graded picks | Lost | Predicted lost | Fires at | Next check | Status |
|---|---:|---:|---:|---|---|---|
| Master | 2 of 100 | 0 | 0.4 | about 29 lost | at 100 picks, 98 to go | quiet, no check yet |
| Lucky_Picks | 2 of 50 | 0 | 0.4 | about 17 lost | at 50 picks, 48 to go | quiet, no check yet |
| Cagey list | 2 of 500 | 0 | 0.4 | about 146 lost | at 500 picks, 498 to go | quiet, no check yet |

## One-time reviews

Each is judged once, in the first report that has its picks or matches and its weeks, and the result is saved. Until then this shows progress only. Nothing switches by itself. Totals only, because these matches are in locked test periods.

| Review | Question | Judged once, at | So far | Result |
|---|---|---|---|---|
| Domestic research model | whether the value list loses more picks than today's domestic research model predicts | 600 graded value picks and 12 weeks | 78 of 600 graded value picks, 2 of 12 weeks; 14 lost, 16.8 predicted | — |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | the first report from 8 Jun 2027, after the last final, with at least 189 matches | 72 graded matches, 2 weeks; log loss -0.0221 against the older model, where below zero is better | — |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | 600 graded matches and 12 weeks, in the report that holds the live correction's own review | 509 of 600 graded matches, 7 of 12 weeks; log loss -0.0031 against no correction, where below zero is better | — |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line lose more often than predicted | 200 graded picks and 12 weeks | 27 of 200 graded picks, 3 of 12 weeks; 6 lost, 8.2 predicted | — |
| Championship | whether the master's Championship picks lose more often than predicted | 200 graded master picks and 12 weeks | 9 of 200 graded master picks, 1 of 12 weeks; 1 lost, 1.5 predicted | — |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | 400 graded picks in each line group | 30 of 400 on plus lines and 22 of 400 on other lines; plus lines: 4 lost, 5.8 predicted; other lines: 3 lost, 4.4 predicted | — |

## Prices taken against Pinnacle's closing prices

The price taken divided by Pinnacle's closing price for the same line, minus 1, so Pinnacle's margin cancels. Checked at 300, 600 and 1,200 graded picks with a closing price, never before 3 weeks, and the count starts again on 1 August. The alarm fires at -0.50% or lower when that is also more than 2.85 standard errors below zero. Totals only.

| List | Picks with a closing price | Weeks | Mean so far | Next check | Last check |
|---|---:|---:|---:|---|---|
| Value list | 492 | 7 | +0.21% | at 600 picks | quiet at 300: +0.03% over 300 picks and 5 weeks, +0.13 standard errors from zero |
| Cagey list | 460 | 7 | -0.02% | at 600 picks | quiet at 300: -0.24% over 300 picks and 5 weeks, -0.68 standard errors from zero |

## Headline: closing-line value first, returns second

| List | View | With a close | Mean CLV | 95% interval | Beat the close | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 499 | -1.7% | -2.0% to -1.4% | 27% | 941 | -0.7% | -5.0% to +3.6% |
| value shortlist | per fixture (a match's picks averaged) | 327 | -1.6% | -1.9% to -1.3% | 20% | 518 | +0.1% | -4.4% to +4.6% |
| cagey tier | per pick | 467 | -1.9% | -2.3% to -1.5% | 27% | 772 | +0.8% | -4.1% to +5.7% |
| cagey tier | per fixture (a match's picks averaged) | 324 | -1.8% | -2.2% to -1.5% | 25% | 478 | +2.0% | -2.7% to +6.6% |
| master (live) | per pick | 245 | -2.0% | -2.4% to -1.5% | 22% | 332 | +4.5% | -1.2% to +10.2% |
| master (live) | per fixture (a match's picks averaged) | 245 | -2.0% | -2.4% to -1.5% | 22% | 332 | +4.5% | -1.2% to +10.2% |

Closing-line value (CLV) leads because it is the less noisy measure: it compares the frozen price with the Pinnacle fair close and does not wait for results. Returns come second: with few matches they are mostly luck. Intervals are mean ± 1.96 standard errors, clustered by fixture. Near-kickoff feed quotes are not verified official closing prices. The headline CLV is clv_report's (the Pinnacle close with the margin removed by the power method). The tables below use this report's own CLV, with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 120 of 130 graded master and cagey picks kicking off in the 7 days to 2026-12-23 have a Pinnacle close (92%; floor 80%). master: 46 of 52. cagey tier: 74 of 78.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 3 weeks. 1296 of 2129 graded picks on the four lists have a real Pinnacle close (61%). 222 of 233 graded picks kicking off in the 7 days to 2026-12-23 have a real Pinnacle close (95%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.7% to +0.2%, 246 picks; the interval spans zero). Lead time: Yes: it grows with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.3%, 95% interval -2.7% to -0.5%; 35 and 84 picks).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.5% to +0.5%, 460 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.5%, 95% interval -2.0% to +2.5%; 29 and 176 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 492 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.6% to +1.9%; 35 and 190 picks; the interval spans zero).
- Lucky_Picks: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.6% to +0.7%, 80 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.2%, 95% interval -0.3% to +1.0%; 29 and 22 picks; the interval spans zero).

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 332 | 332 | 6 | 246 (74%) | closing collector 237, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (246) | -0.7% to +0.2% | -2.0% (246) | -2.5% to -1.6% | 3.40% (238) | -0.22 (246) | -0.6 to +0.1 | 25 of 54 (46%; 25% to 51%) |
| cagey tier | 772 | 478 | 7 | 470 (61%) | closing collector 447, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (460) | -0.5% to +0.5% | -1.9% (470) | -2.4% to -1.4% | 3.28% (437) | -0.13 (459) | -0.5 to +0.1 | 34 of 81 (42%; 20% to 46%) |
| research list | 941 | 518 | 7 | 500 (53%) | closing collector 474, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (492) | -0.1% to +0.5% | -1.8% (500) | -2.1% to -1.5% | 3.12% (460) | +0.03 (483) | -0.3 to +0.2 | 37 of 85 (44%; 25% to 48%) |
| Lucky_Picks | 84 | 84 | 3 | 80 (95%) | closing collector 78, closing collector, 1X2 (same settlement) 2 | +0.2% (80) | -0.6% to +0.7% | -1.5% (80) | -2.6% to -0.9% | 3.40% (78) | +0.12 (80) | -0.5 to +0.5 | 19 of 40 (48%; 35% to 61%) |

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 103 | 6 | 84 (82%) | +0.2% (84) | -0.6% to +1.0% | -1.5% (84) | -2.3% to -0.7% | 3.39% (80) |
| master | 2-4h | 90 | 6 | 68 (76%) | -0.4% (68) | -1.2% to +0.2% | -2.2% (68) | -2.9% to -1.6% | 3.34% (66) |
| master | 4-8h | 75 | 6 | 59 (79%) | +0.0% (59) | -0.5% to +0.6% | -1.7% (59) | -2.3% to -1.1% | 3.52% (57) |
| master | 8h+ | 64 | 5 | 35 (55%) | -1.1% (35) | -1.8% to -0.4% | -2.9% (35) | -3.5% to -2.2% | 3.31% (35) |
| cagey tier | <2h | 236 | 7 | 179 (76%) | +0.2% (176) | -0.7% to +1.2% | -1.6% (179) | -2.6% to -0.7% | 3.27% (172) |
| cagey tier | 2-4h | 235 | 7 | 123 (52%) | -0.3% (122) | -1.0% to +1.4% | -2.2% (123) | -2.8% to -0.5% | 3.32% (117) |
| cagey tier | 4-8h | 202 | 6 | 136 (67%) | -0.1% (133) | -0.6% to +0.4% | -1.9% (136) | -2.6% to -1.5% | 3.30% (122) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | -0.9% to +2.0% | -2.0% (32) | -2.6% to +0.0% | 3.13% (26) |
| research list | <2h | 282 | 7 | 192 (68%) | +0.3% (190) | -0.1% to +0.7% | -1.7% (192) | -2.0% to -1.4% | 3.08% (182) |
| research list | 2-4h | 273 | 7 | 137 (50%) | -0.1% (136) | -0.8% to +0.8% | -2.0% (137) | -2.8% to -1.1% | 3.22% (128) |
| research list | 4-8h | 255 | 7 | 133 (52%) | +0.3% (131) | -0.4% to +0.9% | -1.6% (133) | -2.3% to -1.0% | 3.13% (117) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 23 | 3 | 22 (96%) | +0.1% (22) | -4.7% to +0.5% | -1.6% (22) | -7.7% to -1.0% | 3.43% (21) |
| Lucky_Picks | 2-4h | 17 | 3 | 16 (94%) | +0.4% (16) | -1.4% to +3.4% | -1.4% (16) | -3.3% to +1.7% | 3.47% (16) |
| Lucky_Picks | 4-8h | 14 | 3 | 13 (93%) | -0.4% (13) | -0.5% to +0.1% | -2.0% (13) | -2.1% to -1.8% | 3.40% (13) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 44 | 44 | 6 | 26 (59%) | closing collector 25, line history 1 | +0.0% (26) | -1.1% to +1.1% | -1.7% (26) | -2.7% to -0.6% | 3.19% (26) | -0.01 (26) | -0.8 to +0.8 | 2 of 5 (40%; —) |
| master | La Liga | 44 | 44 | 6 | 32 (73%) | closing collector 31, closing collector, 1X2 (same settlement) 1 | -0.2% (32) | -1.2% to +0.6% | -1.8% (32) | -2.8% to -1.0% | 3.10% (31) | -0.25 (32) | -0.8 to +0.3 | 3 of 9 (33%; 0% to 50%) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | -0.7% to +3.7% | -0.6% (18) | -2.3% to +1.8% | 3.16% (17) | +0.71 (18) | -0.6 to +2.5 | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | -1.3% to +1.0% | -1.5% (29) | -3.0% to -0.6% | 3.04% (28) | +0.05 (29) | -1.1 to +0.7 | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | -2.5% to -0.6% | -3.0% (19) | -4.2% to -2.3% | 3.26% (19) | -1.02 (19) | -1.8 to -0.5 | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | -1.5% to +3.3% | -1.6% (15) | -3.4% to +1.1% | 3.76% (14) | +0.12 (15) | -1.1 to +1.9 | 3 of 4 (75%; —) |
| master | Primeira Liga | 27 | 27 | 5 | 24 (89%) | closing collector 24 | -0.6% (24) | -1.7% to +0.5% | -2.3% (24) | -3.5% to -1.1% | 3.61% (24) | -0.39 (24) | -1.2 to +0.5 | 2 of 7 (29%; 0% to 33%) |
| master | Super Lig | 34 | 34 | 5 | 21 (62%) | closing collector 21 | -1.2% (21) | -2.5% to +0.2% | -3.1% (21) | -4.3% to -1.8% | 3.46% (21) | -0.86 (21) | -1.9 to +0.1 | 4 of 9 (44%; —) |
| master | Championship | 9 | 9 | 1 | 7 (78%) | closing collector 7 | -0.6% (7) | — | -2.2% (7) | — | 3.50% (7) | -0.52 (7) | — | 6 of 7 (86%; —) |
| cagey tier | Premier League | 116 | 67 | 7 | 60 (52%) | closing collector 55, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (56) | +0.2% to +1.2% | -1.0% (60) | -1.6% to -0.6% | 3.02% (56) | +0.34 (60) | -0.1 to +0.7 | 4 of 10 (40%; —) |
| cagey tier | La Liga | 96 | 57 | 7 | 59 (61%) | closing collector 59 | -0.1% (59) | -0.8% to +0.8% | -1.9% (59) | -2.6% to -0.9% | 3.08% (58) | -0.41 (58) | -0.7 to +0.0 | 6 of 13 (46%; 0% to 67%) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | -1.2% to +0.3% | -2.1% (40) | -3.2% to -1.4% | 2.98% (37) | -0.16 (38) | -0.8 to +0.4 | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | -4.3% to -0.8% | -3.1% (57) | -6.4% to -3.1% | 3.93% (55) | -0.83 (57) | -3.3 to -0.7 | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | -0.3% to +2.4% | -1.1% (41) | -2.1% to -0.1% | 3.58% (32) | +0.72 (38) | -0.2 to +2.0 | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 55 | 41 | 6 | 39 (71%) | closing collector 39 | -0.8% (39) | -1.9% to +0.4% | -2.7% (39) | -3.9% to -1.4% | 3.46% (39) | -0.47 (39) | -1.2 to +0.3 | 3 of 10 (30%; 0% to 40%) |
| cagey tier | Super Lig | 86 | 49 | 7 | 38 (44%) | closing collector 37, closing collector, 1X2 (same settlement) 1 | -0.6% (37) | -1.9% to +1.1% | -2.5% (38) | -3.8% to -1.0% | 3.38% (35) | -0.85 (36) | -1.9 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | Championship | 12 | 12 | 1 | 11 (92%) | closing collector 11 | -0.9% (11) | — | -2.5% (11) | — | 3.50% (11) | -0.67 (11) | — | 9 of 11 (82%; —) |
| research list | Premier League | 130 | 69 | 7 | 66 (51%) | closing collector 62, closing collector, 1X2 (same settlement) 3, line history 1 | +0.6% (63) | +0.2% to +0.9% | -1.3% (66) | -1.6% to -1.0% | 2.88% (61) | +0.20 (64) | +0.0 to +0.4 | 6 of 11 (55%; 44% to 100%) |
| research list | La Liga | 114 | 62 | 7 | 65 (57%) | closing collector 64, closing collector, 1X2 (same settlement) 1 | +0.2% (65) | -0.4% to +0.8% | -1.7% (65) | -2.4% to -1.0% | 2.92% (61) | +0.00 (62) | -0.6 to +0.5 | 5 of 13 (38%; 33% to 100%) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | -1.6% to +1.1% | -1.9% (49) | -3.7% to -0.7% | 2.97% (46) | +0.12 (47) | -1.0 to +0.8 | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | -1.1% to +7.2% | -1.6% (49) | -3.3% to +5.5% | 3.38% (43) | -0.11 (49) | -0.9 to +1.0 | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 62 | 41 | 6 | 38 (61%) | closing collector 38 | -0.2% (38) | -1.3% to +0.8% | -2.2% (38) | -3.2% to -1.3% | 3.39% (38) | -0.06 (38) | -0.8 to +0.6 | 3 of 10 (30%; 0% to 60%) |
| research list | Super Lig | 97 | 52 | 7 | 46 (47%) | closing collector 44, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (44) | -1.7% to +0.1% | -2.8% (46) | -3.9% to -2.0% | 3.36% (41) | -0.56 (42) | -1.3 to -0.1 | 3 of 8 (38%; —) |
| research list | Championship | 12 | 12 | 1 | 12 (100%) | closing collector 12 | -0.3% (12) | — | -2.1% (12) | — | 3.39% (12) | -0.36 (12) | — | 8 of 12 (67%; —) |
| Lucky_Picks | Premier League | 7 | 7 | 3 | 7 (100%) | closing collector 7 | +0.7% (7) | -1.1% to +1.4% | -1.0% (7) | -2.7% to -0.2% | 3.28% (7) | +0.49 (7) | -0.8 to +0.9 | 2 of 4 (50%; 0% to 100%) |
| Lucky_Picks | La Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | +1.3% (8) | +0.6% to +2.7% | -0.2% (8) | -0.9% to +1.1% | 3.04% (8) | +0.88 (8) | +0.2 to +2.0 | 0 of 5 (0%; 0% to 0%) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 10 | 10 | 3 | 10 (100%) | closing collector 10 | -0.6% (10) | -1.5% to +0.5% | -2.4% (10) | -3.8% to -1.1% | 3.78% (10) | -0.34 (10) | -1.2 to +0.5 | 4 of 8 (50%; 33% to 100%) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 6 | 6 | 1 | 5 (83%) | closing collector 5 | -0.8% (5) | — | -2.4% (5) | — | 3.53% (5) | -0.63 (5) | — | 5 of 5 (100%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (2); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 89, forward holdout 108, forward holdout 2 152; cagey tier: cagey refit forward holdout 168, forward holdout 353, forward holdout 2 300; research list: cagey refit forward holdout 175, forward holdout 466, forward holdout 2 311; Lucky_Picks: cagey refit forward holdout 57, forward holdout 2 57. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 3032 captured recommendations; 3013 graded; 521 distinct fixtures.
cagey: 2495 captured recommendations; 2477 graded; 481 distinct fixtures.
Placed bets are private: see your own copy of the workbook

Reviewed 2026-12-23T07:57:46.150626+00:00. Frozen v27 picks: 946.

**Mean CLV vs Pinnacle close:** -1.77% ± 0.32% (n=497). **Flat-stake profit per bet:** -0.69% ± 4.38% (n=941).

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.84% ± 0.32% (n=471) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.54% ± 0.31% (n=378) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.76% ± 0.35% (n=447) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.50% ± 0.46% (n=266) |
| underdog | -2.03% ± 0.47% (n=214) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.67% ± 0.38% (n=373) |
| yes | -2.08% ± 0.56% (n=124) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.78% ± 0.33% (n=471) |
| yes | -1.70% ± 1.48% (n=26) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.72% ± 0.36% (n=400) |
| yes | -1.98% ± 0.67% (n=97) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.34% (n=461) |
| yes | -2.02% ± 0.91% (n=36) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.04% ± 0.52% (n=159) |
| no tag | -1.65% ± 0.40% (n=338) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.04% ± 0.71% (n=90) |
| Q2 | -1.85% ± 0.62% (n=71) |
| Q3 | -2.07% ± 0.67% (n=94) |
| Q4 | -1.42% ± 0.77% (n=90) |
| Q5 most open | -1.30% ± 0.83% (n=90) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.79% ± 0.38% (n=317) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 333; CLV -1.96% ± 0.41% (n=245); realised profit per bet +4.53% ± 5.72% (n=332). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.91% (n=63) | +6.72% ± 14.64% (n=84) |
| safe | -2.13% ± 0.46% (n=182) | +3.78% ± 5.86% (n=248) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.04% ± 0.53% (n=110) | +1.33% ± 7.93% (n=160) |
| both agree | -1.66% ± 1.09% (n=28) | +22.85% ± 10.72% (n=37) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -3.77% ± 2.63% (n=2) | +20.41% ± 0.08% (n=2) |
| research too optimistic | -2.16% ± 1.26% (n=31) | +2.93% ± 19.68% (n=39) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Each run's six Lucky_Picks, graded as the master, from runs since 2026-12-09, each run under the rule it drew by (since 17 Dec 2026 lucky-picks-v7: one set per betting round, graded once, as it stood before its first kickoff; v6 of 16 Dec: plus lines first, then research agreement; v4 and v5 of 15 Dec: research agreement first; before them, six at random from the master). Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 84 | 84.5% | 71.4% | +6.48% ± 10.21% (n=84) | -1.50% ± 0.58% (n=80) |
| master, same runs | 122 | 83.6% | 71.3% | +6.41% ± 8.82% (n=122) | -1.55% ± 0.50% (n=114) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: 4 of 5 settled sets without a losing leg; +6.75 units at 1 unit per multibet (+135.0% per unit staked). The same 26 picks as singles: +4.66 units (+17.9% per unit staked). 3 sets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-22 11:37 | 2 | yes | 1.66 | +0.66 | +0.58 | +6.75 | +4.66 |
| 2026-12-21 08:47 | 3 | yes | 2.89 | +1.89 | +1.27 | +6.09 | +4.09 |
| 2026-12-20 12:51 | 9 | yes | 4.46 | +3.46 | +1.71 | +4.20 | +2.81 |
| 2026-12-20 11:00 | 9 | replaced by a newer set before its lock (9 graded) | — | — | — | +0.75 | +1.10 |
| 2026-12-20 08:39 | 9 | replaced by a newer set before its lock (9 graded) | — | — | — | +0.75 | +1.10 |
| 2026-12-19 10:56 | 6 | yes | 2.75 | +1.75 | +1.12 | +0.75 | +1.10 |
| 2026-12-19 09:25 | 6 | replaced by a newer set before its lock (6 graded) | — | — | — | -1.00 | -0.02 |
| 2026-12-18 07:06 | 6 | no | 3.12 | -1.00 | -0.02 | -1.00 | -0.02 |

### Lucky trebles (lucky-picks-v9, since 19 Dec 2026; report only)

Each set's picks dealt at random into trebles (a short set's last bet a double or a single), 1 unit per bet at the recorded Pinnacle prices, settled like the multibet above.

**Lucky trebles: 5 of 5 settled bets without a losing leg; +4.65 units at 1 unit per bet (+93.0% per unit staked). 6 bets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |
|---|---|---|---|---|---|---|
| 2026-12-22 11:37 | 1 | 2 | yes | 1.66 | +0.66 | +4.65 |
| 2026-12-21 08:47 | 1 | 3 | yes | 2.89 | +1.89 | +3.99 |
| 2026-12-20 12:51 | 3 | 3 | yes | 1.62 | +0.62 | +2.10 |
| 2026-12-20 12:51 | 2 | 3 | yes | 1.21 | +0.21 | +1.48 |
| 2026-12-20 12:51 | 1 | 3 | yes | 2.27 | +1.27 | +1.27 |
| 2026-12-20 11:00 | 3 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 2 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 11:00 | 1 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 3 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 2 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |
| 2026-12-20 08:39 | 1 | 3 | replaced by a newer set before its lock (3 graded) | — | — | +0.00 |

### Lucky_Picks by tier (lucky-picks-v4, lucky-picks-v5, lucky-picks-v6, lucky-picks-v7, lucky-picks-v8, lucky-picks-v9, lucky-picks-v10, lucky-picks-v11, lucky-picks-v12, lucky-picks-v13, since 15 Dec 2026; report only)

A test of whether picks both views back do better. "both agree": from the cagey tier, with the research model close to it on the same line and the research list not on the other team; "cagey-backed": the other cagey-tier picks; "research fill": the rest. Predicted is the market no-loss each pick was scored by; return is flat stake at the recorded Pinnacle price; closing-line value is the CLV scoreboard's (raw: against the raw Pinnacle close; margin-free: against the close with its margin removed).

| picks | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| both agree | 19 | 19 | 100.0% | 81.1% (+18.9) | +22.1% | +0.4%, n=18 | -1.2%, n=18 |
| cagey-backed | 6 | 6 | 83.3% | 80.5% (+2.9) | +4.5% | -1.0%, n=5 | -2.9%, n=5 |
| research fill | 0 | 0 | — | — | — | — | — |
| master's other picks | 21 | 21 | 81.0% | 80.7% (+0.3) | -3.8% | -1.0%, n=18 | -2.7%, n=18 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change are judged once, in "One-time reviews" above; the second master table includes the picks the rule was chosen on and never counts towards it (intervals: whole kickoff weeks resampled). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill".

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 21 | 21 | 95.2% | 81.6% (+13.7) | +14.2% | -0.1%, n=19 | -1.6%, n=19 |
| other | 4 | 4 | 100.0% | 77.9% (+22.1) | +37.1% | +1.0%, n=4 | -1.1%, n=4 |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 30 | 30 | 86.7% | 80.7% (+6.0) | +5.3% | -0.5%, n=28 |
| other | 22 | 22 | 86.4% | 79.8% (+6.5) | +9.4% | +0.3%, n=19 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 165 | 164 | 86.6% (81.0 to 91.7) | 78.9% (+7.7) | +9.6% (+1.9 to +18.8) | -0.2% (-0.6 to +0.1), n=127 |
| other | 109 | 109 | 78.9% (68.8 to 83.3) | 78.8% (+0.1) | -1.3% (-9.1 to +3.9) | -0.4% (-1.8 to +0.6), n=78 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 2 | 2 | 100.0% | 78.3% (+21.7) | +16.6% | +0.0%, n=2 | -1.7%, n=2 |
| Tier 1 plus | 14 | 14 | 100.0% | 82.2% (+17.8) | +19.9% | +0.1%, n=13 | -1.4%, n=13 |
| Tier 2 plus | 4 | 4 | 75.0% | 82.8% (-7.8) | -14.2% | -0.9%, n=3 | -2.6%, n=3 |
| Tier 1 other | 1 | 1 | 100.0% | 83.0% (+17.0) | +24.6% | -0.0%, n=1 | -1.9%, n=1 |
| Tier 2 other | 2 | 2 | 100.0% | 75.9% (+24.1) | +41.8% | -1.0%, n=2 | -3.3%, n=2 |
| Tier 3 plus | 0 | 0 | — | — | — | — | — |
| Tier 3 other | 0 | 0 | — | — | — | — | — |
| Fill | 1 | 1 | 100.0% | 74.4% (+25.6) | +43.7% | -1.1%, n=1 | -2.7%, n=1 |

### Lucky_Picks research-confirmed group (lucky-picks-v11, since 20 Dec 2026; report only)

Picks drawn under this rule only. "research-confirmed": its "Research-backed" draw group, where the research no-loss is more than 0 and less than 4 points above the cagey tier's on the same line; the other row is every other draw group of the same rule. Lost: lost or half lost. The draw-group table above mixes this group with the earlier rules' "Research-backed" (research and the cagey tier agree); this one does not. The band rests mostly on picks from before A2 became the research model (15 Dec 2026), so this is where to see whether it holds.

| group | drawn | graded | lost | no-loss hit rate | predicted no-loss | return per bet |
|---|---|---|---|---|---|---|
| Lucky v11: research-confirmed | 0 | 0 | 0 | — | — | — |
| Lucky v11: other draw groups | 0 | 0 | 0 | — | — | — |

### Lucky_Picks both agree, then research-confirmed (lucky-picks-v12, since 20 Dec 2026; report only)

Picks drawn under this rule only. "both agree": its "Research-backed" draw group (the master's both_agree), drawn first; "other research-confirmed": the rest of the band (research more than 0 and less than 4 points above the cagey tier's), drawn second; the last row is every other draw group of the same rule. Lost: lost or half lost.

| group | drawn | graded | lost | no-loss hit rate | predicted no-loss | return per bet |
|---|---|---|---|---|---|---|
| Lucky v12: both agree | 1 | 1 | 0 | 100.0% | 79.4% | +0.0% |
| Lucky v12: other research-confirmed | 1 | 1 | 0 | 100.0% | 76.6% | +40.2% |
| Lucky v12: other draw groups | 7 | 7 | 0 | 100.0% | 81.7% | +18.7% |

### Home against away picks (since 19 Dec 2026; report only)

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 20 | 20 | 80.0% | 81.0% (-1.0) | -1.2% |
| away | 21 | 21 | 100.0% | 80.8% (+19.2) | +19.3% |
| home plus lines | 6 | 6 | 83.3% | 82.5% (+0.8) | +2.5% |
| away plus lines | 17 | 17 | 100.0% | 81.1% (+18.9) | +17.8% |

Home minus away: no-loss rate -20.0 points (no interval under three kickoff weeks), return per bet -20.5% of stake (no interval under three kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 143 | 143 | 79.7% (70.8 to 87.5) | 78.3% (+1.4) | +0.8% (-9.2 to +11.1) |
| away | 131 | 130 | 87.7% (83.7 to 90.1) | 79.5% (+8.2) | +10.1% (+7.0 to +12.9) |
| home plus lines | 68 | 68 | 82.4% (73.4 to 92.1) | 78.1% (+4.2) | +3.9% (-9.2 to +18.8) |
| away plus lines | 97 | 96 | 89.6% (83.3 to 92.9) | 79.4% (+10.1) | +13.6% (+7.4 to +19.1) |

Home minus away: no-loss rate -8.0 points (95% interval -15.5 to +0.2), return per bet -9.2% of stake (95% interval -19.7 to +1.1).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 33 | 33 | 84.8% (80.8 to 100.0) | 81.2% (+3.7) | +6.9% (+1.0 to +35.1) |
| away | 38 | 38 | 92.1% (90.5 to 100.0) | 80.6% (+11.5) | +12.0% (+9.4 to +38.3) |
| home plus lines | 20 | 20 | 85.0% | 81.4% (+3.6) | +4.3% |
| away plus lines | 29 | 29 | 96.6% (94.4 to 100.0) | 81.1% (+15.5) | +18.2% (+13.0 to +38.4) |

Home minus away: no-loss rate -7.3 points (95% interval -12.1 to +9.5), return per bet -5.1% of stake (95% interval -13.2 to +16.8).

### No-loss calibration (since 20 Dec 2026; report only)

How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, from 4 weeks.

**all three lists (one row per match and line)**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 840 | 75.6% | 78.6% (75.7 to 81.2) | +3.0 | 0.64 (0.61 to 0.69) |
| research | 477 | 76.7% | 79.9% (76.0 to 83.2) | +3.2 | 0.53 (0.45 to 0.65) |
| research, A2 | 118 | 76.7% | 83.1% (75.3 to 88.8) | +6.3 | 0.72 |
| research, C6S2 | 103 | 78.2% | 78.6% (69.8 to 85.5) | +0.4 | 0.50 |
| research, other | 256 | 76.0% | 78.9% (73.5 to 83.5) | +2.9 | 0.49 (0.41 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 62.6% of 139 | 74.2% of 186 | 82.4% of 284 | 85.8% of 212 | 100.0% of 19 |
| research | 76.2% of 84 | 79.7% of 79 | 81.8% of 137 | 80.7% of 114 | 79.4% of 63 |

**master**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 273 | 78.9% | 83.5% (78.7 to 87.4) | +4.6 | 0.53 (0.38 to 0.67) |
| research | 273 | 77.1% | 83.5% (78.7 to 87.4) | +6.4 | 0.53 (0.40 to 0.68) |
| research, A2 | 52 | 75.8% | 86.5% (74.7 to 93.3) | +10.7 | 0.84 |
| research, C6S2 | 34 | 78.1% | 88.2% (73.4 to 95.3) | +10.1 | 0.88 |
| research, other | 187 | 77.3% | 81.8% (75.7 to 86.7) | +4.5 | 0.45 (0.31 to 0.53) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 58.3% of 12 | 88.5% of 26 | 83.9% of 93 | 83.6% of 134 | 100.0% of 8 |
| research | 73.9% of 46 | 86.7% of 45 | 89.9% of 69 | 81.7% of 71 | 83.3% of 42 |

**cagey tier**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 478 | 77.9% | 81.8% (78.1 to 85.0) | +3.9 | 0.60 (0.56 to 0.63) |
| research | 399 | 76.0% | 80.7% (76.5 to 84.3) | +4.7 | 0.53 (0.47 to 0.63) |
| research, A2 | 78 | 77.4% | 84.6% (75.0 to 91.0) | +7.2 | 0.69 |
| research, C6S2 | 72 | 77.6% | 79.2% (68.4 to 86.9) | +1.5 | 0.51 |
| research, other | 249 | 75.1% | 79.9% (74.5 to 84.4) | +4.9 | 0.51 (0.43 to 0.54) |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 66.7% of 21 | 76.3% of 97 | 82.4% of 187 | 84.7% of 157 | 100.0% of 16 |
| research | 76.1% of 92 | 83.1% of 59 | 80.4% of 92 | 85.9% of 99 | 77.2% of 57 |

**research list**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 468 | 73.4% | 75.9% (71.8 to 79.5) | +2.5 | 0.65 (0.60 to 0.72) |
| research | 177 | 79.9% | 78.0% (71.3 to 83.4) | -2.0 | 0.57 |
| research, A2 | 78 | 78.5% | 82.1% (72.1 to 89.0) | +3.6 | 0.75 |
| research, C6S2 | 72 | 80.6% | 75.0% (63.9 to 83.6) | -5.6 | 0.55 |
| research, other | 27 | 82.2% | 74.1% (55.3 to 86.8) | -8.1 | 0.46 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 63.6% of 129 | 71.7% of 113 | 82.6% of 138 | 87.8% of 82 | 100.0% of 6 |
| research | — | 76.0% of 25 | 74.3% of 74 | 80.9% of 47 | 83.9% of 31 |

## Picks still ungraded 48 hours after kickoff (since 20 Dec 2026; report only)

Matches with a pick on any list that kicked off more than 48 hours ago and have no verified result: postponed or moved matches, a late results source, or a team name no source matched. They are left out of every graded figure until a result arrives; after 60 days they are never graded.

Postponed and moved matches are named from the FotMob collector's stored fixture list and are not in the alert; their picks stay ungraded (a pick is graded only against the match it was priced for).

| kickoff (UTC) | league | match | lists | days left in result window | why |
|---|---|---|---|---|---|
| 2026-11-07 15:30 | Primeira Liga | Nacional v Académico de Viseu | cagey tier, research list | 14 | played 2026-11-08 15:30 UTC; the pick under that kickoff is graded |
| 2026-11-08 15:30 | Primeira Liga | Estoril v CS Maritimo | cagey tier, research list | 15 | postponed, now 2027-01-04 20:15 UTC (FotMob); not played yet |
| 2026-12-06 15:45 | Eredivisie | ADO Den Haag v Excelsior | master, cagey tier, research list | 43 | postponed (FotMob), no new date |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. Whether the league stays is judged once, in "One-time reviews" above.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 12 | 83.3% | 81.9% | +1.5 | -0.015 |
| cagey tier | other leagues | 760 | 75.1% | 72.4% | +2.7 | +0.008 |
| research list | Championship | 12 | 91.7% | 79.9% | +11.8 | +0.163 |
| research list | other leagues | 929 | 69.8% | 70.5% | -0.8 | -0.009 |
| master | Championship | 9 | 88.9% | 83.3% | +5.6 | +0.042 |
| master | other leagues | 323 | 80.8% | 76.6% | +4.2 | +0.045 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 2 | 2 | 100.0% | 83.5% (+16.5) | 80.9% (+19.1) | +0.232 |
| cagey picks | 50 | 50 | 86.0% | 80.2% (+5.8) | — | +0.064 |

## Picks whose price drifted 0.5+ points against the bet, beside the rest (since 22 Dec 2026; report only)

The master and Lucky_Picks no longer skip a pick because its price moved against it (docs/plan.md, Decisions, "No price-drift skip, no fill below 0.75"), so this section shows how those picks do. Drifted against: Pinnacle's margin-free chance for the bet fell by 0.5 points or more between its earliest recorded price and the run. Only picks of runs made without the skip. Predicted is the no-loss each pick was ranked or scored by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| list | picks | count | graded | waiting | lost | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|---|---|
| master | drifted against | 0 | 0 | 0 | 0 | — | — (—) | — |
| master | the rest | 2 | 2 | 0 | 0 | 100.0% | 80.1% (+19.9) | +0.289 |
| master | no recorded move | 0 | 0 | 0 | 0 | — | — (—) | — |
| Lucky_Picks | drifted against | 0 | 0 | 0 | 0 | — | — (—) | — |
| Lucky_Picks | the rest | 2 | 2 | 0 | 0 | 100.0% | 80.1% (+19.9) | +0.289 |
| Lucky_Picks | no recorded move | 0 | 0 | 0 | 0 | — | — (—) | — |

## Master picks skipped for price drift (runs of 19-22 Dec 2026; report only)

The skip has been off since 22 Dec 2026; these are the offers the master withdrew while it was on, because Pinnacle's margin-free chance moved half a point or more (a point or more on 19-20 Dec 2026) against the bet since its earliest recorded price (master_shortlist_config.json price_drift; Lucky_Picks draws from the master only, so they were out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under the skip. Judge the skip by the match-level rows: one observation per fixture in both groups (a skipped match has no master pick and counts once, by its skipped offer with the highest predicted no-loss). The offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 6 | 6 | 0 | 83.3% | 78.3% (+5.1) | +0.134 |
| match level: master picks | 25 | 25 | 0 | 88.0% | 79.4% (+8.6) | +0.085 |
| offer level: skipped offers | 13 | 13 | 0 | 92.3% | 77.3% (+15.0) | +0.249 |
| offer level: master picks | 25 | 25 | 0 | 88.0% | 79.4% (+8.6) | +0.085 |

## Master picks skipped for the research gap (since 20 Dec 2026; report only)

Offers the master withdrew because the research view rated the line at least master_shortlist_config.json research_gap.min_points_above_cagey points safer than the cagey tier while the cagey tier rated it safer than Pinnacle's margin-free price (Lucky_Picks draws from the master only, so they are out of it too), one per match and line from the newest run that withdrew it, beside the master's picks of runs made under this skip. Offers the price-drift skip withdrew are in that section, never here. Judge the skip by the match-level rows (one observation per fixture in both groups); the offer-level rows count every skipped line, for auditing. Predicted is the no-loss the master ranked by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| picks | count | graded | waiting | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|
| match level: skipped matches | 1 | 1 | 0 | 100.0% | 82.2% (+17.8) | +0.258 |
| match level: master picks | 23 | 23 | 0 | 87.0% | 78.8% (+8.1) | +0.085 |
| offer level: skipped offers | 1 | 1 | 0 | 100.0% | 82.2% (+17.8) | +0.258 |
| offer level: master picks | 23 | 23 | 0 | 87.0% | 78.8% (+8.1) | +0.085 |

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 22}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 78 | 2 | 78.5% | 82.1% | +3.6 (+3.2 to +7.9) | +0.40%, n=77 | -1.40%, n=77 | 5.3% |
| C6S2 (replayed) | 78 | 2 | 79.9% | 79.5% | -0.4 (-1.1 to +6.7) | +0.75%, n=76 | -1.07%, n=76 | 2.1% |

Graded picks on both lists: 70; only A2's: 8; only C6S2's: 8.
C6S2's no-loss on the A2 list's picks: 79.9% predicted, gap +2.2 (+1.7 to +6.7) points.
A2 minus C6S2, points: no-loss rate +2.6 (+0.0 to +2.8); return per bet +3.2 (+0.0 to +3.5).

## Heads-up vs losses

Graded master picks with a heads-up: 198 (closes known for 151). Status: **collecting** (177 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 177 / 685 | 177 | 28 / 35 | -0.1 | -14.3 to +9.2 | 685 |
| Price movement | 177 / 685 | 150 | 16 / 34 | +2.4 | -12.5 to +11.5 | 1090 |
| Rest / congestion | 177 / 685 | 128 | 20 / 12 | -4.8 | -28.6 to +9.5 | 1423 |
| Table stakes | 177 / 685 | 177 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 116 / 685 | 113 | 28 / 26 | -2.6 | -18.9 to +8.1 | 528 |
| Research gap (since 15 Dec 2026, A2) | 52 / 685 | 52 | 13 / 1 | +15.5 | +2.3 to +19.0 | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only).
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 34 | 5 | 7.1 | -2.1 | -7.6 to +0.9 | -2.7 / +0.6 | collecting |
| GREEN | 38 | 5 | 8.5 | -3.5 | -6.9 to -1.6 | +0.3 / -3.7 | collecting |
| MIXED | 91 | 14 | 20.0 | -6.0 | -12.7 to -1.9 | -3.4 / -2.7 | collecting |
| No flags | 35 | 5 | 7.3 | -2.3 | -7.4 to +1.0 | -2.1 / -0.2 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 23 | 3 | 5.2 | -2.2 | -2.9 to -1.5 | -0.7 / -1.5 | collecting |
| the rest | 175 | 26 | 37.8 | -11.8 | -19.0 to -4.9 | -7.3 / -4.4 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 10 | 2 | 2.1 | -0.1 | -0.5 to +0.5 | -0.1 / -0.0 | collecting |
| the rest | 188 | 27 | 40.8 | -13.8 | -21.6 to -7.2 | -7.8 / -6.0 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 18 | 2 | 4.5 | -2.5 | -4.2 to -1.3 | -1.1 / -1.4 | collecting |
| the rest | 180 | 27 | 38.4 | -11.4 | -19.9 to -5.2 | -6.9 / -4.5 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 10 | 2 | 2.0 | +0.0 | -1.0 to +0.5 | +0.0 / -0.0 | collecting |
| the rest | 188 | 27 | 41.0 | -14.0 | -22.5 to -7.1 | -8.0 / -6.0 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 22 | 8 | 5.8 | +2.2 | -1.8 to +9.0 | +0.3 / +1.9 | collecting |
| the rest | 176 | 21 | 37.1 | -16.1 | -25.7 to -6.5 | -8.2 / -7.9 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 39 | 5 | 8.5 | -3.5 | -8.7 to +0.6 | -1.8 / -1.6 | collecting |
| the rest | 159 | 24 | 34.5 | -10.5 | -17.9 to -4.1 | -6.1 / -4.4 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 198 | 29 | 42.9 | -13.9 | -21.8 to -7.0 | -8.0 / -6.0 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 198 | 29 | 42.9 | -13.9 | -21.8 to -7.0 | -8.0 / -6.0 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 13 | 4 | 2.5 | +1.5 | -0.5 to +3.4 | +0.0 / +1.5 | collecting |
| the rest | 39 | 3 | 7.7 | -4.7 | -7.6 to -1.8 | +0.0 / -4.7 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 1 | 0 | 0.3 | -0.3 | -0.3 to -0.3 | +0.0 / -0.3 | collecting |
| the rest | 51 | 7 | 10.0 | -3.0 | -3.7 to -2.3 | +0.0 / -3.0 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 34 | 5 | 7.3 | -2.3 | -2.4 to -2.2 | -1.4 / -0.9 | collecting |
| the rest | 164 | 24 | 35.6 | -11.6 | -20.7 to -4.7 | -6.6 / -5.0 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 30 | 4 | 7.0 | -3.0 | -5.0 to -1.4 | -0.3 / -2.7 | collecting |
| the rest | 168 | 25 | 36.0 | -11.0 | -20.9 to -4.3 | -7.7 / -3.3 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 7 | 1 | 1.3 | -0.3 | -0.3 to -0.2 | +0.0 / -0.3 | collecting |
| the rest | 191 | 28 | 41.7 | -13.7 | -21.7 to -6.7 | -8.0 / -5.7 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 15 | 1 | 3.3 | -2.3 | -2.4 to -2.2 | -0.5 / -1.8 | collecting |
| the rest | 183 | 28 | 39.7 | -11.7 | -20.7 to -4.8 | -7.5 / -4.1 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | -0.2 to -0.2 | -0.2 / +0.0 | collecting |
| the rest | 197 | 29 | 42.7 | -13.7 | -21.8 to -7.0 | -7.8 / -6.0 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 11 | 4 | 2.8 | +1.2 | -1.2 to +4.5 | +1.5 / -0.3 | collecting |
| the rest | 187 | 25 | 40.2 | -15.2 | -24.0 to -6.4 | -9.5 / -5.7 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 24 | 5 | 5.4 | -0.4 | -1.9 to +1.2 | -0.8 / +0.4 | collecting |
| the rest | 174 | 24 | 37.6 | -13.6 | -22.4 to -6.4 | -7.2 / -6.4 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 17 | 4 | 4.1 | -0.1 | -0.7 to +1.1 | +0.0 / -0.1 | collecting |
| the rest | 181 | 25 | 38.8 | -13.8 | -21.7 to -6.0 | -8.0 / -5.8 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 20 | 3 | 4.8 | -1.8 | -3.8 to -0.3 | +0.4 / -2.2 | collecting |
| the rest | 178 | 26 | 38.1 | -12.1 | -21.7 to -4.7 | -8.3 / -3.8 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 21 | 5 | 4.4 | +0.6 | -0.6 to +1.7 | -0.8 / +1.4 | collecting |
| the rest | 177 | 24 | 38.5 | -14.5 | -22.6 to -7.1 | -7.1 / -7.4 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 26 | 7 | 6.0 | +1.0 | -0.7 to +2.7 | -0.9 / +1.8 | collecting |
| the rest | 172 | 22 | 36.9 | -14.9 | -23.1 to -7.1 | -7.1 / -7.8 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 37 | 9 | 8.9 | +0.1 | -4.0 to +6.4 | +1.0 / -0.9 | collecting |
| the rest | 161 | 20 | 34.1 | -14.1 | -25.2 to -3.0 | -9.0 / -5.1 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 10 | 2 | 2.5 | -0.5 | -1.7 to +1.5 | +0.5 / -1.0 | collecting |
| the rest | 188 | 27 | 40.4 | -13.4 | -21.9 to -4.9 | -8.5 / -4.9 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 15 | 3 | 2.9 | +0.1 | +0.1 to +0.1 | -0.9 / +1.0 | collecting |
| the rest | 183 | 26 | 40.0 | -14.0 | -21.8 to -7.0 | -7.0 / -7.0 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 24 | 3 | 5.1 | -2.1 | -3.9 to -0.5 | +0.2 / -2.3 | collecting |
| the rest | 174 | 26 | 37.8 | -11.8 | -21.2 to -5.4 | -8.2 / -3.7 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 21 | 3 | 4.4 | -1.4 | -4.1 to +1.3 | -0.9 / -0.5 | collecting |
| the rest | 177 | 26 | 38.5 | -12.5 | -21.4 to -6.2 | -7.0 / -5.5 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 34 | 5 | 7.1 | -2.1 | -7.6 to +0.9 | -2.7 / +0.6 | collecting |
| the rest | 164 | 24 | 35.8 | -11.8 | -16.1 to -7.4 | -5.2 / -6.6 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 6 | 1 | 1.2 | -0.2 | -0.3 to -0.1 | +0.0 / -0.2 | collecting |
| absences against the pick, MIXED (amber) | 28 | 4 | 6.1 | -2.1 | -2.2 to -1.9 | -1.4 / -0.7 | collecting |
| absences for the pick, GREEN | 4 | 1 | 1.0 | -0.0 | -0.5 to +0.4 | -0.2 / +0.1 | collecting |
| absences for the pick, MIXED (amber) | 26 | 3 | 5.9 | -2.9 | -5.6 to -0.7 | -0.1 / -2.8 | collecting |
| absences captured, neither way | 67 | 12 | 14.6 | -2.6 | -4.6 to -1.1 | -0.2 / -2.4 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | +0.4 to +0.4 | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | -6.5 to -6.5 | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 20 | 5 | 4.2 | +0.8 | -1.2 to +4.3 | +0.2 / +0.6 | collecting |
| the rest (or no close) | 178 | 24 | 38.7 | -14.7 | -22.7 to -6.5 | -8.1 / -6.6 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 776; CLV -1.89% ± 0.34% (n=469); realised profit per bet +0.78% ± 4.31% (n=772).

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-150-v7 (active) | +12.77% ± 15.31% (n=33) | n/a (0) | +12.77% ± 15.31% (n=33) |
| no-loss-market-reference-120-200-v6 | -1.14% ± 5.58% (n=483) | +18.91% ± 33.52% (n=8) | -1.48% ± 5.64% (n=475) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.89% ± 0.34% (n=469) | +0.78% ± 4.31% (n=772) |
| value | -1.77% ± 0.32% (n=497) | -0.69% ± 4.38% (n=941) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.83% ± 0.23% (n=966) | -0.03% ± 3.09% (n=1713) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.91% ± 0.24% (n=914) | -1.32% ± 3.34% (n=1471) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.81% ± 0.25% (n=885) | -0.07% ± 3.47% (n=1452) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.21% ± 0.48% (n=175) | +5.24% ± 7.10% (n=311) |
| Q2 | -1.99% ± 0.44% (n=175) | -0.21% ± 7.28% (n=316) |
| Q3 | -1.47% ± 0.54% (n=151) | +4.39% ± 7.16% (n=318) |
| Q4 | -1.51% ± 0.44% (n=214) | -5.14% ± 7.32% (n=318) |
| Q5 most open | -1.91% ± 0.70% (n=189) | -3.71% ± 6.61% (n=318) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.80% ± 0.29% (n=717) | -1.80% ± 3.71% (n=1271) |
| yes | -1.93% ± 0.38% (n=249) | +5.07% ± 5.47% (n=442) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.24% (n=915) | -0.48% ± 3.20% (n=1613) |
| yes | -2.67% ± 1.04% (n=51) | +7.29% ± 11.78% (n=100) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.27% (n=775) | -1.82% ± 3.49% (n=1383) |
| yes | -2.03% ± 0.44% (n=191) | +7.51% ± 6.59% (n=330) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.84% ± 0.25% (n=896) | -0.62% ± 3.24% (n=1585) |
| yes | -1.66% ± 0.55% (n=70) | +7.28% ± 10.31% (n=128) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.83% ± 0.23% (n=966) | -0.03% ± 3.09% (n=1713) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.77% ± 0.32% (n=497) | -0.69% ± 4.38% (n=941) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-150-v7 | -1.56% ± 1.09% (n=33) | +12.77% ± 15.31% (n=33) |
| no-loss-market-reference-120-200-v6 | -2.02% ± 0.40% (n=359) | -1.14% ± 5.58% (n=483) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.94% ± 0.35% (n=456) | +0.20% ± 4.39% (n=749) |
| n/a | -1.77% ± 0.32% (n=497) | -0.69% ± 4.38% (n=941) |
| value | -0.14% ± 2.69% (n=13) | +19.58% ± 21.74% (n=23) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Figures only: they are judged once, in "One-time reviews" above. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 3 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts (-7.0 to +28.7) | +9.2% (-11.7 to +38.9) | -0.2% (-0.7 to +1.1) |
| pooled: rest | 811 | 7 | 75.3% | 73.5% | +1.9 pts (-1.4 to +4.9) | +1.0% (-3.1 to +5.0) | -2.0% (-2.4 to -1.5) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts (-2.1 to +28.7) | +12.3% (-4.4 to +38.9) | -0.6% (-1.1 to +1.1) |
| cagey tier: rest | 747 | 7 | 75.1% | 73.4% | +1.7 pts (-1.6 to +4.8) | +0.4% (-4.4 to +4.7) | -2.0% (-2.5 to -1.4) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 322 | 6 | 81.1% | 78.3% | +3.9 pts (-0.9 to +7.9) | +4.2% (-0.7 to +10.2) | -2.1% (-2.5 to -1.8) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 7504 (7504 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.21% ± 2.06% (n=6937); plus lines only: +1.49% ± 1.59% (n=4241).

- balanced: +0.43% ± 2.28% (n=5592)
- low_total: -0.19% ± 5.56% (n=1000)
- high_draw: +0.19% ± 2.85% (n=3706)
- even_odds: -0.33% ± 4.57% (n=1446)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 512, pending 3, graded 509, excluded 88.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 39 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 25 | 28.0% [18.8%, 43.8%] | 27.5% | 30.8% | 4.0% [0.0%, 12.5%] | 8.8% | 10.3% |
| Q2 | 64 | 28.1% [23.4%, 34.8%] | 31.4% | 33.9% | 1.6% [0.0%, 4.7%] | 11.1% | 12.3% |
| Q3 | 108 | 31.5% [20.6%, 43.4%] | 34.9% | 36.8% | 12.0% [5.3%, 19.0%] | 13.7% | 14.5% |
| Q4 | 172 | 37.8% [31.2%, 42.5%] | 40.5% | 41.4% | 16.9% [10.7%, 23.3%] | 18.3% | 18.3% |
| Q5 most open | 140 | 45.0% [42.7%, 48.0%] | 54.4% | 55.4% | 29.3% [27.0%, 33.3%] | 31.7% | 32.3% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6495 | 0.6526 | +3.135 [+0.453, +6.466] (n=509) |
| 3+ margin | 0.4209 | 0.4233 | +2.441 [-0.563, +5.698] (n=509) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.200% [+0.521, +5.483] (n=5090)
- at the uncorrected fair price: +4.037% [+1.401, +6.462] (n=5090)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples); every line of a fixture stays in its gameweek block. Figures only: whether the correction beats none is judged once, in "One-time reviews" above.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
