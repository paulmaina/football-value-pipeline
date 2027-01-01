# v27/v28 price-edge tracking

## Lost picks against predicted

**No alarm is on.** A lost pick ended below zero; a refund is not a loss. Predicted lost is what the ratings expected before kickoff. "Fires at" is for the next check. Totals only, because these matches are in locked test periods.

| List | Graded picks | Lost | Predicted lost | Fires at | Next check | Status |
|---|---:|---:|---:|---|---|---|
| Master | 47 of 100 | 10 | 9.3 | about 29 lost | at 100 picks, 53 to go | quiet, no check yet |
| Lucky_Picks | 33 of 50 | 6 | 6.5 | about 17 lost | at 50 picks, 17 to go | quiet, no check yet |
| Cagey list | 53 of 500 | 12 | 11.0 | about 145 lost | at 500 picks, 447 to go | quiet, no check yet |

## One-time reviews

Each is judged once, in the first report that has its picks or matches and its weeks, and the result is saved. Until then this shows progress only. Nothing switches by itself. Totals only, because these matches are in locked test periods.

| Review | Question | Judged once, at | So far | Result |
|---|---|---|---|---|
| Domestic research model | whether the value list loses more picks than today's domestic research model predicts | 600 graded value picks and 12 weeks | 129 of 600 graded value picks, 3 of 12 weeks; 25 lost, 27.7 predicted | — |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | the first report from 8 Jun 2027, after the last final, with at least 189 matches | 72 graded matches, 2 weeks; log loss -0.0221 against the older model, where below zero is better | — |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | 600 graded matches and 12 weeks, in the report that holds the live correction's own review | 560 of 600 graded matches, 8 of 12 weeks; log loss -0.0027 against no correction, where below zero is better | — |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line lose more often than predicted | 200 graded picks and 12 weeks | 27 of 200 graded picks, 3 of 12 weeks; 6 lost, 8.2 predicted | — |
| Championship | whether the master's Championship picks lose more often than predicted | 200 graded master picks and 12 weeks | 30 of 200 graded master picks, 3 of 12 weeks; 6 lost, 5.7 predicted | — |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | 400 graded picks in each line group | 56 of 400 on plus lines and 41 of 400 on other lines; plus lines: 11 lost, 11.1 predicted; other lines: 6 lost, 8.1 predicted | — |

## Prices taken against Pinnacle's closing prices

The price taken divided by Pinnacle's closing price for the same line, minus 1, so Pinnacle's margin cancels. Checked at 300, 600 and 1,200 graded picks with a closing price, never before 3 weeks, and the count starts again on 1 August. The alarm fires at -0.50% or lower when that is also more than 2.85 standard errors below zero. Totals only.

| List | Picks with a closing price | Weeks | Mean so far | Next check | Last check |
|---|---:|---:|---:|---|---|
| Value list | 543 | 8 | +0.21% | at 600 picks | quiet at 300: +0.03% over 300 picks and 5 weeks, +0.13 standard errors from zero |
| Cagey list | 511 | 8 | +0.04% | at 600 picks | quiet at 300: -0.24% over 300 picks and 5 weeks, -0.68 standard errors from zero |

## Headline: closing-line value first, returns second

| List | View | With a close | Raw closing value | 95% interval | Beat the close | After the margin (n) | 95% interval | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 554 | +0.1% | -0.2% to +0.4% | 49% | -1.7% (561) | -2.0% to -1.4% | 992 | -0.6% | -4.3% to +2.4% |
| value shortlist | per fixture (a match's picks averaged) | 389 | +0.2% | -0.2% to +0.6% | 52% | -1.6% (389) | -2.0% to -1.3% | 569 | +0.2% | -2.6% to +3.2% |
| cagey tier | per pick | 525 | -0.0% | -0.5% to +0.5% | 50% | -1.8% (529) | -2.3% to -1.4% | 823 | +0.5% | -3.7% to +4.0% |
| cagey tier | per fixture (a match's picks averaged) | 386 | +0.0% | -0.4% to +0.4% | 53% | -1.7% (386) | -2.1% to -1.4% | 529 | +1.3% | -2.5% to +4.9% |
| master (live) | per pick | 300 | -0.2% | -0.6% to +0.2% | 48% | -1.8% (300) | -2.3% to -1.5% | 377 | +3.6% | -1.0% to +8.4% |
| master (live) | per fixture (a match's picks averaged) | 300 | -0.2% | -0.6% to +0.2% | 48% | -1.8% (300) | -2.3% to -1.5% | 377 | +3.6% | -1.0% to +8.4% |

Raw closing value is the frozen price against Pinnacle's closing price: above zero, the pick beat the close. It leads because it is less noisy than returns and does not wait for results. "After the margin" compares the same prices with the close once Pinnacle's margin is taken out, so it sits about the margin lower: a figure near −2% there is the margin, not a bad price. Returns come last: with few matches they are mostly luck. Intervals resample whole kickoff weeks, and none is shown under 6 weeks. Near-kickoff feed quotes are not verified official closing prices. Both closing figures are clv_report's (the margin removed by the power method). The tables below use this report's own CLV, after the margin and with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 96 of 96 graded master and cagey picks kicking off in the 7 days to 2027-01-01 have a Pinnacle close (100%; floor 80%). master: 45 of 45. cagey tier: 51 of 51.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 6 weeks. 1473 of 2307 graded picks on the four lists have a real Pinnacle close (64%). 177 of 178 graded picks kicking off in the 7 days to 2027-01-01 have a real Pinnacle close (99%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.1%, 95% interval -0.5% to +0.3%, 291 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.2%, 95% interval -2.6% to +0.0%; 37 and 102 picks; the interval spans zero).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.4% to +0.5%, 511 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.4%, 95% interval -1.8% to +2.3%; 29 and 196 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 543 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.6% to +2.0%; 35 and 210 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.2% over 110 picks in 4 kickoff week(s), fewer than 6 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.4% (29 and 27 picks), fewer than 6 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 377 | 377 | 7 | 291 (77%) | closing collector 282, closing collector, 1X2 (same settlement) 8, line history 1 | -0.1% (291) | -0.5% to +0.3% | -1.9% (291) | -2.3% to -1.5% | 3.38% (283) | -0.14 (291) | -0.4 to +0.1 | 41 of 86 (48%; —) |
| cagey tier | 823 | 529 | 8 | 521 (63%) | closing collector 498, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (511) | -0.4% to +0.5% | -1.8% (521) | -2.3% to -1.3% | 3.29% (488) | -0.08 (510) | -0.4 to +0.2 | 50 of 117 (43%; —) |
| research list | 992 | 569 | 8 | 551 (56%) | closing collector 525, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (543) | -0.1% to +0.5% | -1.7% (551) | -2.1% to -1.5% | 3.14% (511) | +0.05 (534) | -0.2 to +0.2 | 55 of 121 (45%; —) |
| Lucky_Picks | 115 | 115 | 4 | 110 (96%) | closing collector 108, closing collector, 1X2 (same settlement) 2 | +0.2% (110) | — | -1.5% (110) | — | 3.37% (108) | +0.11 (110) | — | 34 of 70 (49%; —) |

Picks with no closing price: master 86 of 377 graded picks (79 before it began); cagey tier 302 of 823 graded picks (298 before it began); research list 441 of 992 graded picks (438 before it began); Lucky_Picks 5 of 115 graded picks (1 before it began). The hourly price record began on 11 December 2026; before that only the quotes caught near kickoff gave a close, and many matches had none.

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 121 | 7 | 102 (84%) | +0.1% (102) | -0.4% to +0.9% | -1.6% (102) | -2.2% to -0.9% | 3.38% (98) |
| master | 2-4h | 106 | 7 | 84 (79%) | -0.1% (84) | -0.8% to +0.5% | -1.9% (84) | -2.5% to -1.2% | 3.36% (82) |
| master | 4-8h | 84 | 7 | 68 (81%) | +0.0% (68) | -0.5% to +0.6% | -1.7% (68) | -2.3% to -1.1% | 3.46% (66) |
| master | 8h+ | 66 | 7 | 37 (56%) | -1.0% (37) | -1.8% to -0.1% | -2.8% (37) | -3.5% to -1.8% | 3.31% (37) |
| cagey tier | <2h | 256 | 8 | 199 (78%) | +0.2% (196) | -0.6% to +1.1% | -1.6% (199) | -2.5% to -0.8% | 3.28% (192) |
| cagey tier | 2-4h | 254 | 8 | 142 (56%) | -0.1% (141) | -0.8% to +1.3% | -2.0% (142) | -2.7% to -0.5% | 3.34% (136) |
| cagey tier | 4-8h | 214 | 7 | 148 (69%) | +0.0% (145) | -0.5% to +0.5% | -1.8% (148) | -2.4% to -1.3% | 3.29% (134) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | — | -2.0% (32) | — | 3.13% (26) |
| research list | <2h | 302 | 8 | 212 (70%) | +0.3% (210) | -0.1% to +0.6% | -1.7% (212) | -2.0% to -1.4% | 3.11% (202) |
| research list | 2-4h | 292 | 8 | 156 (53%) | +0.0% (155) | -0.6% to +0.7% | -2.0% (156) | -2.6% to -1.2% | 3.24% (147) |
| research list | 4-8h | 267 | 8 | 145 (54%) | +0.3% (143) | -0.3% to +0.9% | -1.6% (145) | -2.2% to -1.0% | 3.14% (129) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 28 | 4 | 27 (96%) | +0.0% (27) | — | -1.7% (27) | — | 3.41% (26) |
| Lucky_Picks | 2-4h | 34 | 4 | 32 (94%) | +0.3% (32) | — | -1.4% (32) | — | 3.44% (32) |
| Lucky_Picks | 4-8h | 23 | 4 | 22 (96%) | -0.3% (22) | — | -1.8% (22) | — | 3.27% (22) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 62 | 62 | 7 | 44 (71%) | closing collector 43, line history 1 | +0.2% (44) | -0.6% to +0.8% | -1.5% (44) | -2.2% to -0.8% | 3.17% (44) | +0.11 (44) | -0.4 to +0.6 | 8 of 19 (42%; —) |
| master | La Liga | 44 | 44 | 6 | 32 (73%) | closing collector 31, closing collector, 1X2 (same settlement) 1 | -0.2% (32) | -1.2% to +0.6% | -1.8% (32) | -2.8% to -1.0% | 3.10% (31) | -0.25 (32) | -0.8 to +0.3 | 3 of 9 (33%; —) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | — | -0.6% (18) | — | 3.16% (17) | +0.71 (18) | — | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | — | -1.5% (29) | — | 3.04% (28) | +0.05 (29) | — | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | — | -3.0% (19) | — | 3.26% (19) | -1.02 (19) | — | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | — | -1.6% (15) | — | 3.76% (14) | +0.12 (15) | — | 3 of 4 (75%; —) |
| master | Primeira Liga | 33 | 33 | 6 | 30 (91%) | closing collector 30 | -0.3% (30) | -1.3% to +0.7% | -1.9% (30) | -3.0% to -1.0% | 3.58% (30) | -0.14 (30) | -0.9 to +0.6 | 4 of 13 (31%; —) |
| master | Super Lig | 34 | 34 | 5 | 21 (62%) | closing collector 21 | -1.2% (21) | — | -3.1% (21) | — | 3.46% (21) | -0.86 (21) | — | 4 of 9 (44%; —) |
| master | Championship | 30 | 30 | 3 | 28 (93%) | closing collector 28 | -0.1% (28) | — | -1.8% (28) | — | 3.45% (28) | -0.09 (28) | — | 14 of 19 (74%; —) |
| cagey tier | Premier League | 136 | 87 | 8 | 80 (59%) | closing collector 75, closing collector, 1X2 (same settlement) 4, line history 1 | +0.8% (76) | +0.4% to +1.2% | -0.9% (80) | -1.3% to -0.5% | 3.06% (76) | +0.43 (80) | +0.1 to +0.7 | 10 of 26 (38%; —) |
| cagey tier | La Liga | 96 | 57 | 7 | 59 (61%) | closing collector 59 | -0.1% (59) | -0.8% to +0.8% | -1.9% (59) | -2.6% to -0.9% | 3.08% (58) | -0.41 (58) | -0.7 to +0.0 | 6 of 13 (46%; —) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | — | -2.1% (40) | — | 2.98% (37) | -0.16 (38) | — | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | — | -3.1% (57) | — | 3.93% (55) | -0.83 (57) | — | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | — | -1.1% (41) | — | 3.58% (32) | +0.72 (38) | — | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 62 | 48 | 7 | 46 (74%) | closing collector 46 | -0.5% (46) | -1.6% to +0.8% | -2.3% (46) | -3.5% to -1.0% | 3.48% (46) | -0.23 (46) | -1.0 to +0.6 | 5 of 17 (29%; —) |
| cagey tier | Super Lig | 86 | 49 | 7 | 38 (44%) | closing collector 37, closing collector, 1X2 (same settlement) 1 | -0.6% (37) | -1.9% to +1.1% | -2.5% (38) | -3.8% to -1.0% | 3.38% (35) | -0.85 (36) | -1.9 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | Championship | 36 | 36 | 3 | 35 (97%) | closing collector 35 | -0.3% (35) | — | -2.0% (35) | — | 3.45% (35) | -0.23 (35) | — | 17 of 24 (71%; —) |
| research list | Premier League | 150 | 89 | 8 | 86 (57%) | closing collector 82, closing collector, 1X2 (same settlement) 3, line history 1 | +0.5% (83) | -0.0% to +1.0% | -1.3% (86) | -1.8% to -0.8% | 2.95% (81) | +0.20 (84) | -0.2 to +0.5 | 15 of 27 (56%; —) |
| research list | La Liga | 114 | 62 | 7 | 65 (57%) | closing collector 64, closing collector, 1X2 (same settlement) 1 | +0.2% (65) | -0.4% to +0.8% | -1.7% (65) | -2.4% to -1.0% | 2.92% (61) | +0.00 (62) | -0.6 to +0.5 | 5 of 13 (38%; —) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | — | -1.9% (49) | — | 2.97% (46) | +0.12 (47) | — | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | — | -1.6% (49) | — | 3.38% (43) | -0.11 (49) | — | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 69 | 48 | 7 | 45 (65%) | closing collector 45 | +0.1% (45) | -0.9% to +1.0% | -1.9% (45) | -2.9% to -0.9% | 3.42% (45) | +0.11 (45) | -0.6 to +0.7 | 6 of 17 (35%; —) |
| research list | Super Lig | 97 | 52 | 7 | 46 (47%) | closing collector 44, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (44) | -1.7% to +0.1% | -2.8% (46) | -3.9% to -2.0% | 3.36% (41) | -0.56 (42) | -1.3 to -0.1 | 3 of 8 (38%; —) |
| research list | Championship | 36 | 36 | 3 | 36 (100%) | closing collector 36 | -0.1% (36) | — | -2.0% (36) | — | 3.44% (36) | -0.16 (36) | — | 14 of 25 (56%; —) |
| Lucky_Picks | Premier League | 20 | 20 | 4 | 20 (100%) | closing collector 20 | +0.0% (20) | — | -1.6% (20) | — | 3.15% (20) | +0.03 (20) | — | 9 of 17 (53%; —) |
| Lucky_Picks | La Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | +1.3% (8) | — | -0.2% (8) | — | 3.04% (8) | +0.88 (8) | — | 0 of 5 (0%; —) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 16 | 16 | 4 | 16 (100%) | closing collector 16 | +0.1% (16) | — | -1.7% (16) | — | 3.66% (16) | +0.11 (16) | — | 6 of 14 (43%; —) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 18 | 18 | 3 | 16 (89%) | closing collector 16 | -0.3% (16) | — | -1.9% (16) | — | 3.48% (16) | -0.22 (16) | — | 11 of 16 (69%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 113, forward holdout 108, forward holdout 2 176; cagey tier: cagey refit forward holdout 195, forward holdout 353, forward holdout 2 327; research list: cagey refit forward holdout 202, forward holdout 466, forward holdout 2 338; Lucky_Picks: cagey refit forward holdout 76, forward holdout 2 76. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 3228 captured recommendations; 3163 graded; 590 distinct fixtures.
cagey: 2691 captured recommendations; 2627 graded; 550 distinct fixtures.
Placed bets are private: see your own copy of the workbook

Reviewed 2027-01-01T15:59:19.372650+00:00. Frozen v27 picks: 1013.

**Mean CLV vs Pinnacle close:** -1.75% ± 0.29% (n=559). **Flat-stake profit per bet:** -0.59% ± 4.23% (n=992).

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.81% ± 0.29% (n=533) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.54% ± 0.29% (n=440) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.74% ± 0.32% (n=509) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.48% ± 0.43% (n=287) |
| underdog | -1.99% ± 0.42% (n=255) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.65% ± 0.35% (n=421) |
| yes | -2.06% ± 0.52% (n=138) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.75% ± 0.31% (n=523) |
| yes | -1.78% ± 1.10% (n=36) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.68% ± 0.34% (n=442) |
| yes | -2.00% ± 0.57% (n=117) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.74% ± 0.31% (n=519) |
| yes | -1.89% ± 0.84% (n=40) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.01% ± 0.46% (n=185) |
| no tag | -1.62% ± 0.38% (n=374) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -1.84% ± 0.58% (n=104) |
| Q2 | -2.26% ± 0.61% (n=83) |
| Q3 | -1.99% ± 0.61% (n=107) |
| Q4 | -1.37% ± 0.67% (n=102) |
| Q5 most open | -1.19% ± 0.83% (n=101) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.75% ± 0.33% (n=379) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 393; CLV -1.86% ± 0.36% (n=300); realised profit per bet +3.58% ± 5.38% (n=377). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.91% (n=63) | +6.72% ± 14.64% (n=84) |
| safe | -1.96% ± 0.38% (n=237) | +2.68% ± 5.51% (n=293) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -1.91% ± 0.42% (n=150) | -0.30% ± 7.33% (n=192) |
| both agree | -1.56% ± 0.90% (n=42) | +18.94% ± 10.84% (n=49) |
| one view missing | -1.43% ± 1.21% (n=19) | +2.58% ± 24.26% (n=31) |
| one view missing; unvalidated view | -0.81% ± 4.94% (n=3) | +15.95% ± 57.77% (n=5) |
| research strongly disagrees | -3.77% ± 2.63% (n=2) | +20.41% ± 0.08% (n=2) |
| research too optimistic | -1.94% ± 1.30% (n=32) | +3.69% ± 19.24% (n=40) |
| research too optimistic; unvalidated view | -2.71% ± 2.29% (n=22) | -5.55% ± 22.84% (n=24) |
| unvalidated view | -1.55% ± 1.21% (n=30) | +7.73% ± 16.33% (n=34) |

## Lucky_Picks (display only)

Lucky_Picks graded as the master is, from runs since 2026-12-09, each under the rule it was drawn by. Since 19 Dec 2026 a set holds up to nine picks, dealt into trebles; since 17 Dec there is one set per betting round, graded once, as it stood before its first kickoff. Earlier runs each drew six. Display only: the master is unchanged.

| list | settled picks | no-loss rate | win rate | flat-stake return per bet (n) | mean CLV (n) |
|---|---|---|---|---|---|
| Lucky_Picks | 115 | 83.5% | 67.8% | +4.33% ± 8.87% (n=115) | -1.51% ± 0.50% (n=117) |
| master, same runs | 167 | 82.0% | 68.3% | +3.76% ± 7.71% (n=167) | -1.50% ± 0.40% (n=169) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: 5 of 10 settled sets without a losing leg; +3.45 units at 1 unit per multibet (+34.5% per unit staked). The same 57 picks as singles: +4.20 units (+7.4% per unit staked). 1 more not settled. 3 sets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-31 13:32 | 9 | waiting for results (0 graded) | — | — | — | +3.45 | +4.20 |
| 2026-12-30 10:05 | 8 | no | 7.53 | -1.00 | -0.37 | +3.45 | +4.20 |
| 2026-12-29 05:32 | 9 | no | 6.14 | -1.00 | -0.44 | +4.45 | +4.57 |
| 2026-12-28 14:54 | 2 | yes | 1.70 | +0.70 | +0.61 | +5.45 | +5.01 |
| 2026-12-27 12:07 | 3 | no | 2.59 | -1.00 | -0.29 | +4.75 | +4.40 |
| 2026-12-25 12:39 | 9 | no | 3.26 | -1.00 | +0.03 | +5.75 | +4.69 |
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

**Lucky trebles: 10 of 16 settled bets without a losing leg; +1.74 units at 1 unit per bet (+10.9% per unit staked). 3 more not settled. 6 bets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |
|---|---|---|---|---|---|---|
| 2026-12-31 13:32 | 3 | 3 | waiting for results (0 graded) | — | — | +1.74 |
| 2026-12-31 13:32 | 2 | 3 | waiting for results (0 graded) | — | — | +1.74 |
| 2026-12-31 13:32 | 1 | 3 | waiting for results (0 graded) | — | — | +1.74 |
| 2026-12-30 10:05 | 3 | 2 | no | 1.85 | -1.00 | +1.74 |
| 2026-12-30 10:05 | 2 | 3 | yes | 1.99 | +0.99 | +2.74 |
| 2026-12-30 10:05 | 1 | 3 | no | 2.05 | -1.00 | +1.75 |
| 2026-12-29 05:32 | 3 | 3 | yes | 1.80 | +0.80 | +2.75 |
| 2026-12-29 05:32 | 2 | 3 | no | 2.06 | -1.00 | +1.96 |
| 2026-12-29 05:32 | 1 | 3 | no | 1.66 | -1.00 | +2.96 |
| 2026-12-28 14:54 | 1 | 2 | yes | 1.70 | +0.70 | +3.96 |
| 2026-12-27 12:07 | 1 | 3 | no | 2.59 | -1.00 | +3.25 |
| 2026-12-25 12:39 | 3 | 3 | yes | 1.21 | +0.21 | +4.25 |
| 2026-12-25 12:39 | 2 | 3 | yes | 1.39 | +0.39 | +4.04 |
| 2026-12-25 12:39 | 1 | 3 | no | 1.93 | -1.00 | +3.65 |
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
| both agree | 49 | 42 | 88.1% | 80.7% (+7.4) | +7.6% | +0.2%, n=41 | -1.4%, n=41 |
| cagey-backed | 15 | 13 | 84.6% | 79.9% (+4.7) | +4.8% | -0.2%, n=12 | -1.9%, n=12 |
| research fill | 1 | 1 | 100.0% | 85.0% (+15.0) | +21.1% | — | — |
| master's other picks | 41 | 35 | 77.1% | 80.5% (-3.4) | -5.5% | -0.4%, n=32 | -2.1%, n=32 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change are judged once, in "One-time reviews" above; the second master table includes the picks the rule was chosen on and never counts towards it (intervals: whole kickoff weeks resampled, from 6 weeks). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill".

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 46 | 41 | 82.9% | 80.8% (+2.2) | +1.0% | -0.2%, n=38 | -1.8%, n=38 |
| other | 19 | 15 | 100.0% | 80.2% (+19.8) | +24.1% | +0.7%, n=15 | -1.0%, n=15 |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 65 | 56 | 80.4% | 80.2% (+0.2) | -0.5% | -0.3%, n=54 |
| other | 47 | 41 | 85.4% | 80.3% (+5.1) | +5.9% | +0.5%, n=38 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 200 | 190 | 84.7% (78.7 to 89.7) | 79.0% (+5.7) | +7.3% (-0.6 to +15.4) | -0.2% (-0.5 to +0.1), n=153 |
| other | 134 | 128 | 79.7% (72.0 to 83.9) | 79.1% (+0.6) | -0.8% (-7.0 to +3.5) | -0.2% (-1.4 to +0.7), n=97 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 16 | 11 | 90.9% | 79.5% (+11.4) | +12.3% | +1.0%, n=10 | -0.7%, n=10 |
| Tier 1 plus | 25 | 24 | 83.3% | 81.7% (+1.7) | +0.5% | -0.5%, n=23 | -2.0%, n=23 |
| Tier 2 plus | 10 | 9 | 77.8% | 80.7% (-3.0) | -9.8% | -0.7%, n=8 | -2.3%, n=8 |
| Tier 1 other | 7 | 6 | 100.0% | 81.5% (+18.5) | +17.9% | +0.5%, n=6 | -1.2%, n=6 |
| Tier 2 other | 5 | 4 | 100.0% | 78.2% (+21.8) | +37.6% | +0.8%, n=4 | -1.1%, n=4 |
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

Whether preferring home picks helps: graded Asian handicap picks by the side they back. "plus lines": the backed team's line is +0.25 or above. Predicted is the market no-loss each pick was ranked or scored by; return is flat stake at the recorded Pinnacle price; intervals resample whole kickoff weeks, from 6 weeks. The first master table holds only runs made under the home preference, the second every graded master pick. 6 of Lucky's picks were drawn under lucky-picks-v8.

| master's picks under the home preference | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 52 | 42 | 73.8% | 80.5% (-6.7) | -7.4% |
| away | 49 | 44 | 93.2% | 80.4% (+12.7) | +12.3% |
| home plus lines | 24 | 19 | 68.4% | 80.5% (-12.1) | -12.0% |
| away plus lines | 34 | 30 | 93.3% | 80.5% (+12.9) | +11.9% |

Home minus away: no-loss rate -19.4 points (no interval under 6 kickoff weeks), return per bet -19.7% of stake (no interval under 6 kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 175 | 165 | 78.2% (70.0 to 85.0) | 78.5% (-0.4) | -1.0% (-10.2 to +8.2) |
| away | 159 | 153 | 87.6% (83.6 to 90.8) | 79.6% (+8.0) | +9.4% (+5.4 to +12.7) |
| home plus lines | 86 | 81 | 79.0% (68.8 to 88.5) | 78.4% (+0.6) | +0.3% (-13.8 to +14.5) |
| away plus lines | 114 | 109 | 89.0% (83.3 to 92.4) | 79.5% (+9.5) | +12.5% (+6.4 to +17.8) |

Home minus away: no-loss rate -9.4 points (95% interval -18.2 to -1.3), return per bet -10.5% of stake (95% interval -21.6 to -0.0).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 56 | 50 | 82.0% | 81.0% (+1.0) | +3.4% |
| away | 55 | 52 | 90.4% | 80.4% (+10.0) | +9.0% |
| home plus lines | 35 | 32 | 78.1% | 81.0% (-2.9) | -2.2% |
| away plus lines | 39 | 37 | 91.9% | 80.6% (+11.2) | +11.5% |

Home minus away: no-loss rate -8.4 points (no interval under 6 kickoff weeks), return per bet -5.7% of stake (no interval under 6 kickoff weeks).

### No-loss calibration (since 20 Dec 2026; report only)

How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, from 6 weeks.

**all three lists (one row per match and line)**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 911 | 75.8% | 78.5% (75.7 to 81.0) | +2.7 | 0.64 (0.60 to 0.68) |
| research | 548 | 76.7% | 79.6% (76.0 to 82.7) | +2.8 | 0.54 (0.46 to 0.64) |
| research, A2 | 189 | 76.9% | 81.0% (74.8 to 85.9) | +4.1 | 0.67 |
| research, C6S2 | 103 | 78.2% | 78.6% (69.8 to 85.5) | +0.4 | 0.50 |
| research, other | 256 | 76.0% | 78.9% (73.5 to 83.5) | +2.9 | 0.49 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 62.7% of 142 | 74.1% of 201 | 81.8% of 308 | 85.5% of 241 | 100.0% of 19 |
| research | 75.8% of 91 | 79.1% of 91 | 80.0% of 170 | 81.5% of 130 | 80.3% of 66 |

**master**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 318 | 79.0% | 82.7% (78.2 to 86.5) | +3.7 | 0.54 (0.43 to 0.66) |
| research | 318 | 77.1% | 82.7% (78.2 to 86.5) | +5.6 | 0.54 (0.45 to 0.67) |
| research, A2 | 97 | 76.4% | 82.5% (73.7 to 88.8) | +6.1 | 0.70 |
| research, C6S2 | 34 | 78.1% | 88.2% (73.4 to 95.3) | +10.1 | 0.88 |
| research, other | 187 | 77.3% | 81.8% (75.7 to 86.7) | +4.5 | 0.45 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 58.3% of 12 | 88.5% of 26 | 82.3% of 113 | 83.0% of 159 | 100.0% of 8 |
| research | 74.5% of 51 | 86.3% of 51 | 85.1% of 94 | 82.1% of 78 | 84.1% of 44 |

**cagey tier**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 529 | 78.0% | 81.3% (77.7 to 84.4) | +3.3 | 0.60 (0.57 to 0.63) |
| research | 450 | 76.2% | 80.2% (76.3 to 83.6) | +4.0 | 0.54 (0.48 to 0.63) |
| research, A2 | 129 | 77.8% | 81.4% (73.8 to 87.2) | +3.6 | 0.65 |
| research, C6S2 | 72 | 77.6% | 79.2% (68.4 to 86.9) | +1.5 | 0.51 |
| research, other | 249 | 75.1% | 79.9% (74.5 to 84.4) | +4.9 | 0.51 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 66.7% of 21 | 76.0% of 104 | 81.6% of 206 | 84.1% of 182 | 100.0% of 16 |
| research | 75.8% of 99 | 83.1% of 65 | 77.9% of 104 | 85.8% of 120 | 77.4% of 62 |

**research list**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 519 | 73.8% | 76.1% (72.3 to 79.6) | +2.3 | 0.64 (0.60 to 0.70) |
| research | 228 | 79.6% | 78.1% (72.3 to 83.0) | -1.6 | 0.58 |
| research, A2 | 129 | 78.5% | 80.6% (73.0 to 86.5) | +2.1 | 0.70 |
| research, C6S2 | 72 | 80.6% | 75.0% (63.9 to 83.6) | -5.6 | 0.55 |
| research, other | 27 | 82.2% | 74.1% (55.3 to 86.8) | -8.1 | 0.46 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 63.6% of 132 | 72.8% of 125 | 81.2% of 154 | 87.3% of 102 | 100.0% of 6 |
| research | — | 75.0% of 32 | 74.8% of 103 | 81.4% of 59 | 85.3% of 34 |

## Picks still ungraded 48 hours after kickoff (since 20 Dec 2026; report only)

Matches with a pick on any list that kicked off more than 48 hours ago and have no verified result: postponed or moved matches, a late results source, or a team name no source matched. They are left out of every graded figure until a result arrives; after 60 days they are never graded.

Postponed, moved and awarded matches are named from the FotMob collector's stored fixture list and are not in the alert; their picks stay ungraded (a pick is graded only against the match it was priced for).

| kickoff (UTC) | league | match | lists | days left in result window | why |
|---|---|---|---|---|---|
| 2026-11-08 15:30 | Primeira Liga | Estoril v CS Maritimo | cagey tier, research list | 6 (leaving soon) | postponed, now 2027-01-04 20:15 UTC (FotMob); not played yet |
| 2026-12-06 15:45 | Eredivisie | ADO Den Haag v Excelsior | master, cagey tier, research list | 34 | postponed, now 2027-02-05 20:00 UTC (FotMob); not played yet |

## Refunded and late picks (not counted)

Pinnacle refunds a bet when its match starts more than 12 hours after the listed time, so these picks are in no count, alarm or review. A pick made after its match had started is never graded.

| listed kickoff (UTC) | played (UTC) | league | match | lists | why |
|---|---|---|---|---|---|
| 2026-11-07 15:30 | 2026-11-08 15:30 | Primeira Liga | Nacional v Académico de Viseu | research list, cagey tier | refunded: moved by more than 12 hours |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. Whether the league stays is judged once, in "One-time reviews" above.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 36 | 75.0% | 80.1% | -5.1 | -0.098 |
| cagey tier | other leagues | 787 | 75.3% | 72.7% | +2.7 | +0.009 |
| research list | Championship | 36 | 83.3% | 78.9% | +4.4 | +0.063 |
| research list | other leagues | 956 | 70.0% | 70.8% | -0.8 | -0.008 |
| master | Championship | 30 | 80.0% | 81.1% | -1.1 | -0.031 |
| master | other leagues | 347 | 80.7% | 76.9% | +3.8 | +0.042 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 4 | 3 | 100.0% | 83.3% (+16.7) | 79.9% (+20.1) | +0.251 |
| cagey picks | 108 | 94 | 81.9% | 80.1% (+1.8) | — | +0.015 |

## Picks whose price drifted 0.5+ points against the bet, beside the rest (since 22 Dec 2026; report only)

The master and Lucky_Picks no longer skip a pick because its price moved against it (docs/plan.md, Decisions, "No price-drift skip, no fill below 0.75"), so this section shows how those picks do. Drifted against: Pinnacle's margin-free chance for the bet fell by 0.5 points or more between its earliest recorded price and the run. Only picks of runs made without the skip. Predicted is the no-loss each pick was ranked or scored by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| list | picks | count | graded | waiting | lost | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|---|---|
| master | drifted against | 20 | 16 | 4 | 3 | 81.2% | 79.7% (+1.6) | -0.008 |
| master | the rest | 41 | 30 | 11 | 7 | 76.7% | 80.2% (-3.6) | -0.036 |
| master | no recorded move | 1 | 1 | 0 | 0 | 100.0% | 83.3% (+16.7) | +0.227 |
| Lucky_Picks | drifted against | 13 | 9 | 4 | 3 | 66.7% | 79.4% (-12.7) | -0.217 |
| Lucky_Picks | the rest | 29 | 24 | 5 | 3 | 87.5% | 80.6% (+6.9) | +0.086 |
| Lucky_Picks | no recorded move | 0 | 0 | 0 | 0 | — | — (—) | — |

master, drifted minus the rest: no-loss rate +4.6 points (no interval under 6 kickoff weeks), return per bet +2.8% of stake (no interval under 6 kickoff weeks).
Lucky_Picks, drifted minus the rest: no-loss rate -20.8 points (no interval under 6 kickoff weeks), return per bet -30.3% of stake (no interval under 6 kickoff weeks).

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
| match level: skipped matches | 5 | 3 | 2 | 100.0% | 77.0% (+23.0) | +0.359 |
| match level: master picks | 83 | 68 | 15 | 80.9% | 79.7% (+1.2) | +0.006 |
| offer level: skipped offers | 6 | 4 | 2 | 100.0% | 76.8% (+23.2) | +0.269 |
| offer level: master picks | 83 | 68 | 15 | 80.9% | 79.7% (+1.2) | +0.006 |

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks, from 6 weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 40}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 129 | 3 | 78.5% | 80.6% | +2.1 | +0.34%, n=128 | -1.43%, n=128 | 3.7% |
| C6S2 (replayed) | 129 | 3 | 80.1% | 79.8% | -0.2 | +0.54%, n=127 | -1.24%, n=127 | 2.7% |

Graded picks on both lists: 116; only A2's: 13; only C6S2's: 13.
C6S2's no-loss on the A2 list's picks: 80.0% predicted, gap +0.6 points.
A2 minus C6S2, points: no-loss rate +0.8; return per bet +1.0.

## Heads-up vs losses

Graded master picks with a heads-up: 243 (closes known for 196). Status: **collecting** (222 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 222 / 685 | 222 | 37 / 44 | -2.8 | -15.3 to +6.2 | 685 |
| Price movement | 222 / 685 | 194 | 26 / 50 | -1.6 | -13.9 to +7.1 | 1090 |
| Rest / congestion | 222 / 685 | 172 | 20 / 13 | -3.8 | -24.9 to +9.1 | 1423 |
| Table stakes | 222 / 685 | 222 | 2 / 0 | too few flags | n/a | 1214 |
| Absences | 161 / 685 | 158 | 38 / 42 | -4.4 | -17.3 to +4.8 | 528 |
| Research gap (since 15 Dec 2026, A2) | 97 / 685 | 97 | 18 / 2 | +10.8 | -3.9 to +16.8 | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only). Intervals resample whole kickoff weeks, from 6 weeks.
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 43 | 6 | 8.8 | -2.8 | n/a | -2.3 / -0.5 | collecting |
| GREEN | 47 | 8 | 10.3 | -2.3 | n/a | +0.3 / -2.6 | collecting |
| MIXED | 114 | 20 | 24.7 | -4.7 | n/a | -6.0 / +1.3 | collecting |
| No flags | 39 | 5 | 8.0 | -3.0 | n/a | -2.1 / -0.9 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 23 | 3 | 5.2 | -2.2 | n/a | -1.9 / -0.3 | collecting |
| the rest | 220 | 36 | 46.7 | -10.7 | n/a | -8.4 / -2.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 11 | 2 | 2.4 | -0.4 | n/a | -0.1 / -0.2 | collecting |
| the rest | 232 | 37 | 49.5 | -12.5 | n/a | -10.1 / -2.5 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 18 | 2 | 4.5 | -2.5 | n/a | -2.3 / -0.3 | collecting |
| the rest | 225 | 37 | 47.4 | -10.4 | n/a | -7.9 / -2.4 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 10 | 2 | 2.0 | +0.0 | n/a | +0.0 / -0.0 | collecting |
| the rest | 233 | 37 | 49.9 | -12.9 | n/a | -10.2 / -2.7 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 32 | 10 | 8.0 | +2.0 | n/a | +0.3 / +1.8 | collecting |
| the rest | 211 | 29 | 43.9 | -14.9 | n/a | -10.5 / -4.5 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 55 | 10 | 11.7 | -1.7 | n/a | -2.8 / +1.1 | collecting |
| the rest | 188 | 29 | 40.2 | -11.2 | n/a | -7.4 / -3.7 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 2 | 0 | 0.5 | -0.5 | n/a | +0.0 / -0.5 | collecting |
| the rest | 241 | 39 | 51.4 | -12.4 | n/a | -10.2 / -2.2 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 243 | 39 | 51.9 | -12.9 | n/a | -10.2 / -2.7 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 18 | 5 | 3.5 | +1.5 | n/a | +0.0 / +1.5 | collecting |
| the rest | 79 | 12 | 15.7 | -3.7 | n/a | +0.0 / -3.7 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 2 | 0 | 0.5 | -0.5 | n/a | +0.0 / -0.5 | collecting |
| the rest | 95 | 17 | 18.7 | -1.7 | n/a | +0.0 / -1.7 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 44 | 7 | 9.3 | -2.3 | n/a | -2.6 / +0.4 | collecting |
| the rest | 199 | 32 | 42.6 | -10.6 | n/a | -7.6 / -3.1 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 46 | 9 | 10.3 | -1.3 | n/a | -0.7 / -0.6 | collecting |
| the rest | 197 | 30 | 41.6 | -11.6 | n/a | -9.5 / -2.1 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 14 | 2 | 2.6 | -0.6 | n/a | -0.2 / -0.4 | collecting |
| the rest | 229 | 37 | 49.3 | -12.3 | n/a | -10.0 / -2.3 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 19 | 2 | 4.1 | -2.1 | n/a | -0.7 / -1.4 | collecting |
| the rest | 224 | 37 | 47.8 | -10.8 | n/a | -9.5 / -1.3 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | n/a | -0.2 / +0.0 | collecting |
| the rest | 242 | 39 | 51.7 | -12.7 | n/a | -10.0 / -2.7 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 12 | 4 | 2.9 | +1.1 | n/a | +1.5 / -0.4 | collecting |
| the rest | 231 | 35 | 49.0 | -14.0 | n/a | -11.7 / -2.3 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 24 | 5 | 5.4 | -0.4 | n/a | -1.6 / +1.2 | collecting |
| the rest | 219 | 34 | 46.5 | -12.5 | n/a | -8.6 / -3.9 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 18 | 4 | 4.3 | -0.3 | n/a | -0.4 / +0.1 | collecting |
| the rest | 225 | 35 | 47.6 | -12.6 | n/a | -9.8 / -2.8 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 29 | 5 | 6.6 | -1.6 | n/a | -0.5 / -1.1 | collecting |
| the rest | 214 | 34 | 45.3 | -11.3 | n/a | -9.7 / -1.6 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 23 | 5 | 4.8 | +0.2 | n/a | -1.3 / +1.6 | collecting |
| the rest | 220 | 34 | 47.1 | -13.1 | n/a | -8.9 / -4.2 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 32 | 9 | 7.1 | +1.9 | n/a | +0.3 / +1.6 | collecting |
| the rest | 211 | 30 | 44.8 | -14.8 | n/a | -10.5 / -4.3 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 40 | 11 | 9.5 | +1.5 | n/a | +0.3 / +1.2 | collecting |
| the rest | 203 | 28 | 42.4 | -14.4 | n/a | -10.5 / -3.9 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 12 | 3 | 3.0 | +0.0 | n/a | +0.5 / -0.4 | collecting |
| the rest | 231 | 36 | 48.9 | -12.9 | n/a | -10.7 / -2.3 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 17 | 3 | 3.3 | -0.3 | n/a | -1.4 / +1.2 | collecting |
| the rest | 226 | 36 | 48.6 | -12.6 | n/a | -8.8 / -3.8 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 33 | 5 | 6.9 | -1.9 | n/a | -0.9 / -1.0 | collecting |
| the rest | 210 | 34 | 45.0 | -11.0 | n/a | -9.3 / -1.7 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 25 | 4 | 5.1 | -1.1 | n/a | -2.2 / +1.1 | collecting |
| the rest | 218 | 35 | 46.8 | -11.8 | n/a | -8.0 / -3.8 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 43 | 6 | 8.8 | -2.8 | n/a | -2.3 / -0.5 | collecting |
| the rest | 200 | 33 | 43.0 | -10.0 | n/a | -7.9 / -2.2 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 9 | 1 | 1.8 | -0.8 | n/a | -0.4 / -0.4 | collecting |
| absences against the pick, MIXED (amber) | 35 | 6 | 7.5 | -1.5 | n/a | -2.2 / +0.7 | collecting |
| absences for the pick, GREEN | 8 | 3 | 1.9 | +1.1 | n/a | +0.3 / +0.8 | collecting |
| absences for the pick, MIXED (amber) | 38 | 6 | 8.4 | -2.4 | n/a | -1.0 / -1.4 | collecting |
| absences captured, neither way | 86 | 15 | 18.3 | -3.3 | n/a | -0.8 / -2.5 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | n/a | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | n/a | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 26 | 8 | 5.5 | +2.5 | n/a | -0.2 / +2.7 | collecting |
| the rest (or no close) | 217 | 31 | 46.4 | -15.4 | n/a | -10.1 / -5.3 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 843; CLV -1.81% ± 0.31% (n=531); realised profit per bet +0.45% ± 4.15% (n=823).

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-150-v7 (active) | +2.25% ± 11.06% (n=84) | +34.51% ± 10.41% (n=3) | +1.05% ± 11.38% (n=81) |
| no-loss-market-reference-120-200-v6 | -1.14% ± 5.58% (n=483) | +18.91% ± 33.52% (n=8) | -1.48% ± 5.64% (n=475) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.81% ± 0.31% (n=531) | +0.45% ± 4.15% (n=823) |
| value | -1.75% ± 0.29% (n=559) | -0.59% ± 4.23% (n=992) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.78% ± 0.22% (n=1090) | -0.12% ± 2.98% (n=1815) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.85% ± 0.22% (n=1038) | -1.35% ± 3.20% (n=1573) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.76% ± 0.23% (n=1009) | -0.17% ± 3.31% (n=1554) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.09% ± 0.41% (n=200) | +3.20% ± 6.94% (n=326) |
| Q2 | -2.10% ± 0.41% (n=200) | -1.73% ± 6.98% (n=341) |
| Q3 | -1.77% ± 0.42% (n=180) | +4.79% ± 6.91% (n=330) |
| Q4 | -1.17% ± 0.44% (n=239) | -2.66% ± 6.90% (n=343) |
| Q5 most open | -1.80% ± 0.67% (n=209) | -3.35% ± 6.39% (n=343) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.72% ± 0.26% (n=813) | -1.51% ± 3.56% (n=1349) |
| yes | -1.96% ± 0.35% (n=277) | +3.91% ± 5.35% (n=466) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.73% ± 0.22% (n=1019) | -0.50% ± 3.10% (n=1697) |
| yes | -2.41% ± 0.77% (n=71) | +5.30% ± 10.85% (n=118) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.72% ± 0.25% (n=859) | -1.77% ± 3.38% (n=1453) |
| yes | -1.99% ± 0.37% (n=231) | +6.51% ± 6.26% (n=362) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.79% ± 0.23% (n=1012) | -0.58% ± 3.12% (n=1679) |
| yes | -1.63% ± 0.51% (n=78) | +5.55% ± 10.08% (n=136) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.78% ± 0.22% (n=1090) | -0.12% ± 2.98% (n=1815) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.75% ± 0.29% (n=559) | -0.59% ± 4.23% (n=992) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-150-v7 | -1.31% ± 0.58% (n=95) | +2.25% ± 11.06% (n=84) |
| no-loss-market-reference-120-200-v6 | -2.02% ± 0.40% (n=359) | -1.14% ± 5.58% (n=483) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.88% ± 0.32% (n=514) | -0.23% ± 4.23% (n=797) |
| n/a | -1.75% ± 0.29% (n=559) | -0.59% ± 4.23% (n=992) |
| value | +0.15% ± 2.23% (n=17) | +21.30% ± 19.29% (n=26) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Figures only: they are judged once, in "One-time reviews" above. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 6 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts | +9.2% | -0.2% |
| pooled: rest | 864 | 8 | 75.5% | 73.9% | +1.7 pts (-1.4 to +4.4) | +0.7% (-3.1 to +4.2) | -1.9% (-2.3 to -1.4) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts | +12.3% | -0.6% |
| cagey tier: rest | 798 | 8 | 75.2% | 73.8% | +1.4 pts (-1.7 to +4.2) | +0.1% (-4.4 to +3.9) | -1.9% (-2.3 to -1.4) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 367 | 7 | 80.7% | 78.5% | +3.1 pts (-1.3 to +6.2) | +3.2% (-1.1 to +7.6) | -2.0% (-2.3 to -1.6) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 8688 (8688 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.14% ± 1.96% (n=7727); plus lines only: +1.34% ± 1.51% (n=4735).

- balanced: +0.27% ± 2.18% (n=6071)
- low_total: -0.12% ± 4.98% (n=1249)
- high_draw: +0.01% ± 2.67% (n=4224)
- even_odds: -0.70% ± 4.40% (n=1564)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 616, pending 56, graded 560, excluded 100.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 51 |
| no usable market-implied fit (missing input: over_2_5) | 49 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 28 | 28.6% [18.5%, 45.0%] | 27.5% | 30.9% | 7.1% [0.0%, 20.0%] | 8.9% | 10.3% |
| Q2 | 78 | 29.5% [24.4%, 35.9%] | 31.4% | 33.9% | 3.8% [1.0%, 8.1%] | 11.1% | 12.4% |
| Q3 | 118 | 32.2% [22.7%, 43.0%] | 34.9% | 36.8% | 11.9% [5.7%, 18.1%] | 13.7% | 14.5% |
| Q4 | 191 | 38.2% [31.7%, 44.0%] | 40.5% | 41.5% | 16.8% [10.6%, 22.9%] | 18.4% | 18.4% |
| Q5 most open | 145 | 44.8% [42.8%, 48.1%] | 54.4% | 55.3% | 29.0% [26.7%, 32.6%] | 31.6% | 32.2% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6508 | 0.6535 | +2.695 [-0.085, +5.701] (n=560) |
| 3+ margin | 0.4237 | 0.4257 | +2.051 [-0.765, +4.941] (n=560) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +2.901% [+0.375, +5.163] (n=5600)
- at the uncorrected fair price: +3.765% [+1.241, +6.085] (n=5600)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples), from 6 gameweeks; every line of a fixture stays in its gameweek block. Figures only: whether the correction beats none is judged once, in "One-time reviews" above.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
