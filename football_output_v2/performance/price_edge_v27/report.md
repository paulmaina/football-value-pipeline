# v27/v28 price-edge tracking

## Lost picks against predicted

**No alarm is on.** A lost pick ended below zero; a refund is not a loss. Predicted lost is what the ratings expected before kickoff. "Fires at" is for the next check. Totals only, because these matches are in locked test periods.

| List | Graded picks | Lost | Predicted lost | Fires at | Next check | Status |
|---|---:|---:|---:|---|---|---|
| Master | 22 of 100 | 5 | 4.6 | about 29 lost | at 100 picks, 78 to go | quiet, no check yet |
| Lucky_Picks | 14 of 50 | 2 | 2.9 | about 17 lost | at 50 picks, 36 to go | quiet, no check yet |
| Cagey list | 25 of 500 | 6 | 5.4 | about 146 lost | at 500 picks, 475 to go | quiet, no check yet |

## One-time reviews

Each is judged once, in the first report that has its picks or matches and its weeks, and the result is saved. Until then this shows progress only. Nothing switches by itself. Totals only, because these matches are in locked test periods.

| Review | Question | Judged once, at | So far | Result |
|---|---|---|---|---|
| Domestic research model | whether the value list loses more picks than today's domestic research model predicts | 600 graded value picks and 12 weeks | 101 of 600 graded value picks, 2 of 12 weeks; 19 lost, 21.7 predicted | — |
| European research model | whether the Champions League and Europa League research model prices Asian handicaps worse than the one before it | the first report from 8 Jun 2027, after the last final, with at least 189 matches | 72 graded matches, 2 weeks; log loss -0.0221 against the older model, where below zero is better | — |
| Goal-margin correction, against none | whether the correction predicts wins by two or more goals worse than no correction | 600 graded matches and 12 weeks, in the report that holds the live correction's own review | 532 of 600 graded matches, 7 of 12 weeks; log loss -0.0031 against no correction, where below zero is better | — |
| Goals line stand-in | whether picks priced without Pinnacle's 2.5 goals line lose more often than predicted | 200 graded picks and 12 weeks | 27 of 200 graded picks, 3 of 12 weeks; 6 lost, 8.2 predicted | — |
| Championship | whether the master's Championship picks lose more often than predicted | 200 graded master picks and 12 weeks | 20 of 200 graded master picks, 2 of 12 weeks; 3 lost, 3.8 predicted | — |
| Lucky_Picks plus lines first | whether plus lines really lose less often than other lines, on the master's picks | 400 graded picks in each line group | 42 of 400 on plus lines and 30 of 400 on other lines; plus lines: 7 lost, 8.3 predicted; other lines: 5 lost, 6.1 predicted | — |

## Prices taken against Pinnacle's closing prices

The price taken divided by Pinnacle's closing price for the same line, minus 1, so Pinnacle's margin cancels. Checked at 300, 600 and 1,200 graded picks with a closing price, never before 3 weeks, and the count starts again on 1 August. The alarm fires at -0.50% or lower when that is also more than 2.85 standard errors below zero. Totals only.

| List | Picks with a closing price | Weeks | Mean so far | Next check | Last check |
|---|---:|---:|---:|---|---|
| Value list | 515 | 7 | +0.22% | at 600 picks | quiet at 300: +0.03% over 300 picks and 5 weeks, +0.13 standard errors from zero |
| Cagey list | 483 | 7 | +0.01% | at 600 picks | quiet at 300: -0.24% over 300 picks and 5 weeks, -0.68 standard errors from zero |

## Headline: closing-line value first, returns second

| List | View | With a close | Raw closing value | 95% interval | Beat the close | After the margin (n) | 95% interval | Settled | Return per unit | 95% interval |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| value shortlist | per pick | 518 | +0.2% | -0.2% to +0.5% | 50% | -1.7% (525) | -2.0% to -1.4% | 964 | -0.7% | -4.6% to +2.5% |
| value shortlist | per fixture (a match's picks averaged) | 353 | +0.3% | -0.2% to +0.7% | 53% | -1.6% (353) | -2.0% to -1.2% | 541 | +0.1% | -2.7% to +3.4% |
| cagey tier | per pick | 489 | -0.1% | -0.6% to +0.5% | 50% | -1.8% (493) | -2.3% to -1.4% | 795 | +0.5% | -3.7% to +4.1% |
| cagey tier | per fixture (a match's picks averaged) | 350 | +0.0% | -0.4% to +0.4% | 52% | -1.8% (350) | -2.2% to -1.4% | 501 | +1.5% | -2.5% to +5.2% |
| master (live) | per pick | 267 | -0.2% | -0.7% to +0.1% | 47% | -1.9% (267) | -2.4% to -1.6% | 352 | +3.8% | -1.1% to +8.9% |
| master (live) | per fixture (a match's picks averaged) | 267 | -0.2% | -0.7% to +0.1% | 47% | -1.9% (267) | -2.4% to -1.6% | 352 | +3.8% | -1.1% to +8.9% |

Raw closing value is the frozen price against Pinnacle's closing price: above zero, the pick beat the close. It leads because it is less noisy than returns and does not wait for results. "After the margin" compares the same prices with the close once Pinnacle's margin is taken out, so it sits about the margin lower: a figure near −2% there is the margin, not a bad price. Returns come last: with few matches they are mostly luck. Intervals resample whole kickoff weeks, and none is shown under 6 weeks. Near-kickoff feed quotes are not verified official closing prices. Both closing figures are clv_report's (the margin removed by the power method). The tables below use this report's own CLV, after the margin and with the same margin removal, priced from the latest near-kickoff observation after each pick was captured, so the two can still differ slightly.

Closing coverage: 47 of 47 graded master and cagey picks kicking off in the 7 days to 2026-12-29 have a Pinnacle close (100%; floor 80%). master: 22 of 22. cagey tier: 25 of 25.

## Closing-line value scoreboard (report only)

Every graded pick of each list against Pinnacle's close on the same line: the closing collector first, else the line history's last snapshot before kickoff when it is at most 90 minutes before kickoff. A pick without a close says so; none is priced from a model. Every table shows both bases: raw (price taken against the raw close) and margin-free (price taken against the close with the margin removed), with Pinnacle's mean AH overround at close for the same picks. Raw CLV = price taken / Pinnacle's raw closing price for the same selection - 1: below zero, the price drifted against the pick after its forecast run (the margin is in both prices). Margin-free CLV = price taken x Pinnacle margin-free close probability - 1 (power method): the margin counts against the pick. AH overround = 1/home + 1/away - 1 on the closing AH pair. Lead time = hours from the pick's forecast run to kickoff. Probability change = margin-free close probability minus the margin-free probability of the pick's run quote for the same line, in points. Moved against = the line history's last snapshot before kickoff shows a lower margin-free probability than the run quote. Intervals: 95%, whole kickoff weeks resampled; none under 6 weeks. 1373 of 2207 graded picks on the four lists have a real Pinnacle close (62%). 85 of 86 graded picks kicking off in the 7 days to 2026-12-29 have a real Pinnacle close (99%).

### Do prices move against the picks after the forecast?

Raw basis. Moved against: raw CLV's 95% interval entirely below zero. Grows with lead time: raw CLV of picks taken 8h+ before kickoff minus those taken <2h before, entirely below zero.

- master: Not clearly: no clear move either way (raw CLV -0.2%, 95% interval -0.6% to +0.2%, 266 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -1.1%, 95% interval -2.4% to +0.2%; 36 and 100 picks; the interval spans zero).
- cagey tier: Not clearly: no clear move either way (raw CLV +0.0%, 95% interval -0.5% to +0.5%, 483 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: -0.4%, 95% interval -1.9% to +2.4%; 29 and 194 picks; the interval spans zero).
- research list: Not clearly: no clear move either way (raw CLV +0.2%, 95% interval -0.1% to +0.5%, 515 picks; the interval spans zero). Lead time: No clear change with lead time (raw CLV of picks taken 8h+ before kickoff minus those under 2h: +0.0%, 95% interval -1.5% to +1.9%; 35 and 208 picks; the interval spans zero).
- Lucky_Picks: Not answerable yet: raw CLV +0.0% over 91 picks in 3 kickoff week(s), fewer than 6 for an interval. Lead time: Not answerable yet: 8h+ minus <2h is +0.3% (29 and 26 picks), fewer than 6 kickoff weeks for an interval.

### By list

| List | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | 352 | 352 | 6 | 266 (76%) | closing collector 257, closing collector, 1X2 (same settlement) 8, line history 1 | -0.2% (266) | -0.6% to +0.2% | -1.9% (266) | -2.4% to -1.6% | 3.39% (258) | -0.20 (266) | -0.5 to +0.1 | 29 of 62 (47%; —) |
| cagey tier | 795 | 501 | 7 | 493 (62%) | closing collector 470, closing collector, 1X2 (same settlement) 22, line history 1 | +0.0% (483) | -0.5% to +0.5% | -1.9% (493) | -2.4% to -1.3% | 3.29% (460) | -0.11 (482) | -0.4 to +0.1 | 37 of 90 (41%; —) |
| research list | 964 | 541 | 7 | 523 (54%) | closing collector 497, closing collector, 1X2 (same settlement) 23, line history 3 | +0.2% (515) | -0.1% to +0.5% | -1.8% (523) | -2.1% to -1.4% | 3.13% (483) | +0.05 (506) | -0.2 to +0.2 | 41 of 94 (44%; —) |
| Lucky_Picks | 96 | 96 | 3 | 91 (95%) | closing collector 89, closing collector, 1X2 (same settlement) 2 | +0.0% (91) | — | -1.7% (91) | — | 3.38% (89) | +0.01 (91) | — | 25 of 51 (49%; —) |

Picks with no closing price: master 86 of 352 graded picks (79 before it began); cagey tier 302 of 795 graded picks (298 before it began); research list 441 of 964 graded picks (438 before it began); Lucky_Picks 5 of 96 graded picks (1 before it began). The hourly price record began on 11 December 2026; before that only the quotes caught near kickoff gave a close, and many matches had none.

### By lead time (hours from the forecast run to kickoff)

| List | Hours from forecast run to kickoff | Graded picks | Weeks | With a close | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master | <2h | 119 | 6 | 100 (84%) | +0.2% (100) | -0.4% to +0.9% | -1.6% (100) | -2.2% to -0.9% | 3.37% (96) |
| master | 2-4h | 92 | 6 | 70 (76%) | -0.4% (70) | -1.1% to +0.2% | -2.2% (70) | -2.8% to -1.6% | 3.34% (68) |
| master | 4-8h | 76 | 6 | 60 (79%) | -0.1% (60) | -0.7% to +0.5% | -1.8% (60) | -2.6% to -1.2% | 3.50% (58) |
| master | 8h+ | 65 | 6 | 36 (55%) | -0.9% (36) | -1.6% to +0.2% | -2.7% (36) | -3.3% to -1.6% | 3.32% (36) |
| cagey tier | <2h | 254 | 7 | 197 (78%) | +0.2% (194) | -0.6% to +1.0% | -1.6% (197) | -2.5% to -0.8% | 3.28% (190) |
| cagey tier | 2-4h | 237 | 7 | 125 (53%) | -0.2% (124) | -0.9% to +1.6% | -2.1% (125) | -2.8% to -0.3% | 3.32% (119) |
| cagey tier | 4-8h | 205 | 6 | 139 (68%) | +0.0% (136) | -0.6% to +0.5% | -1.9% (139) | -2.5% to -1.4% | 3.29% (125) |
| cagey tier | 8h+ | 99 | 6 | 32 (32%) | -0.2% (29) | — | -2.0% (32) | — | 3.13% (26) |
| research list | <2h | 300 | 7 | 210 (70%) | +0.3% (208) | -0.1% to +0.6% | -1.7% (210) | -2.0% to -1.4% | 3.10% (200) |
| research list | 2-4h | 275 | 7 | 139 (51%) | +0.0% (138) | -0.7% to +0.9% | -2.0% (139) | -2.7% to -1.0% | 3.22% (130) |
| research list | 4-8h | 258 | 7 | 136 (53%) | +0.3% (134) | -0.3% to +0.9% | -1.6% (136) | -2.3% to -1.0% | 3.13% (120) |
| research list | 8h+ | 131 | 6 | 38 (29%) | +0.3% (35) | -1.0% to +1.7% | -2.0% (38) | -3.1% to -0.5% | 2.94% (33) |
| Lucky_Picks | <2h | 27 | 3 | 26 (96%) | +0.1% (26) | — | -1.6% (26) | — | 3.40% (25) |
| Lucky_Picks | 2-4h | 24 | 3 | 22 (92%) | +0.0% (22) | — | -1.8% (22) | — | 3.42% (22) |
| Lucky_Picks | 4-8h | 15 | 3 | 14 (93%) | -0.8% (14) | — | -2.4% (14) | — | 3.35% (14) |
| Lucky_Picks | 8h+ | 30 | 2 | 29 (97%) | +0.4% (29) | — | -1.2% (29) | — | 3.34% (28) |

### By league

| List | League | Graded picks | Fixtures | Weeks | With a close | Close sources | Raw CLV (n) | 95% interval | Margin-free CLV (n) | 95% interval | Pinnacle AH overround at close (n) | Probability change, points (n) | 95% interval | Moved against before kickoff (line history) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| master | Premier League | 52 | 52 | 6 | 34 (65%) | closing collector 33, line history 1 | +0.1% (34) | -0.8% to +0.9% | -1.6% (34) | -2.4% to -0.8% | 3.17% (34) | +0.05 (34) | -0.6 to +0.7 | 4 of 9 (44%; —) |
| master | La Liga | 44 | 44 | 6 | 32 (73%) | closing collector 31, closing collector, 1X2 (same settlement) 1 | -0.2% (32) | -1.2% to +0.6% | -1.8% (32) | -2.8% to -1.0% | 3.10% (31) | -0.25 (32) | -0.8 to +0.3 | 3 of 9 (33%; —) |
| master | Bundesliga | 28 | 28 | 5 | 18 (64%) | closing collector 17, closing collector, 1X2 (same settlement) 1 | +1.2% (18) | — | -0.6% (18) | — | 3.16% (17) | +0.71 (18) | — | 3 of 5 (60%; —) |
| master | Serie A | 36 | 36 | 5 | 29 (81%) | closing collector 28, closing collector, 1X2 (same settlement) 1 | +0.1% (29) | — | -1.5% (29) | — | 3.04% (28) | +0.05 (29) | — | 2 of 7 (29%; —) |
| master | Ligue 1 | 23 | 23 | 4 | 19 (83%) | closing collector 19 | -1.3% (19) | — | -3.0% (19) | — | 3.26% (19) | -1.02 (19) | — | 0 of 1 (0%; —) |
| master | UEFA Champions League | 33 | 33 | 2 | 27 (82%) | closing collector 25, closing collector, 1X2 (same settlement) 2 | +0.1% (27) | — | -1.8% (27) | — | 3.56% (25) | -0.09 (27) | — | — |
| master | UEFA Europa League | 30 | 30 | 2 | 28 (93%) | closing collector 26, closing collector, 1X2 (same settlement) 2 | -0.2% (28) | — | -2.1% (28) | — | 3.94% (26) | -0.28 (28) | — | — |
| master | Eredivisie | 24 | 24 | 5 | 15 (62%) | closing collector 14, closing collector, 1X2 (same settlement) 1 | +0.4% (15) | — | -1.6% (15) | — | 3.76% (14) | +0.12 (15) | — | 3 of 4 (75%; —) |
| master | Primeira Liga | 28 | 28 | 5 | 25 (89%) | closing collector 25 | -0.5% (25) | — | -2.2% (25) | — | 3.59% (25) | -0.34 (25) | — | 2 of 8 (25%; —) |
| master | Super Lig | 34 | 34 | 5 | 21 (62%) | closing collector 21 | -1.2% (21) | — | -3.1% (21) | — | 3.46% (21) | -0.86 (21) | — | 4 of 9 (44%; —) |
| master | Championship | 20 | 20 | 2 | 18 (90%) | closing collector 18 | -0.4% (18) | — | -2.1% (18) | — | 3.45% (18) | -0.33 (18) | — | 8 of 10 (80%; —) |
| cagey tier | Premier League | 126 | 77 | 7 | 70 (56%) | closing collector 65, closing collector, 1X2 (same settlement) 4, line history 1 | +0.9% (66) | +0.4% to +1.2% | -0.8% (70) | -1.4% to -0.5% | 3.04% (66) | +0.44 (70) | +0.0 to +0.7 | 6 of 16 (38%; —) |
| cagey tier | La Liga | 96 | 57 | 7 | 59 (61%) | closing collector 59 | -0.1% (59) | -0.8% to +0.8% | -1.9% (59) | -2.6% to -0.9% | 3.08% (58) | -0.41 (58) | -0.7 to +0.0 | 6 of 13 (46%; —) |
| cagey tier | Bundesliga | 72 | 44 | 6 | 36 (50%) | closing collector 34, closing collector, 1X2 (same settlement) 2 | +0.4% (35) | -2.2% to +2.4% | -1.5% (36) | -4.2% to +0.5% | 3.08% (33) | +0.18 (35) | -1.7 to +1.7 | 2 of 9 (22%; —) |
| cagey tier | Serie A | 92 | 54 | 6 | 55 (60%) | closing collector 51, closing collector, 1X2 (same settlement) 4 | +0.6% (55) | -0.1% to +1.1% | -1.1% (55) | -1.8% to -0.6% | 2.95% (49) | +0.42 (53) | -0.1 to +0.8 | 4 of 10 (40%; —) |
| cagey tier | Ligue 1 | 64 | 39 | 5 | 40 (62%) | closing collector 39, closing collector, 1X2 (same settlement) 1 | -0.3% (40) | — | -2.1% (40) | — | 2.98% (37) | -0.16 (38) | — | 0 of 2 (0%; —) |
| cagey tier | UEFA Champions League | 43 | 30 | 3 | 34 (79%) | closing collector 32, closing collector, 1X2 (same settlement) 2 | +0.1% (34) | — | -1.9% (34) | — | 3.41% (32) | -0.13 (34) | — | — |
| cagey tier | UEFA Europa League | 64 | 42 | 3 | 57 (89%) | closing collector 55, closing collector, 1X2 (same settlement) 2 | -0.9% (57) | — | -3.1% (57) | — | 3.93% (55) | -0.83 (57) | — | — |
| cagey tier | Eredivisie | 72 | 43 | 5 | 41 (57%) | closing collector 35, closing collector, 1X2 (same settlement) 6 | +0.9% (37) | — | -1.1% (41) | — | 3.58% (32) | +0.72 (38) | — | 4 of 8 (50%; —) |
| cagey tier | Primeira Liga | 56 | 42 | 6 | 40 (71%) | closing collector 40 | -0.8% (40) | — | -2.7% (40) | — | 3.45% (40) | -0.44 (40) | — | 3 of 11 (27%; —) |
| cagey tier | Super Lig | 86 | 49 | 7 | 38 (44%) | closing collector 37, closing collector, 1X2 (same settlement) 1 | -0.6% (37) | -1.9% to +1.1% | -2.5% (38) | -3.8% to -1.0% | 3.38% (35) | -0.85 (36) | -1.9 to +0.2 | 2 of 8 (25%; —) |
| cagey tier | Championship | 24 | 24 | 2 | 23 (96%) | closing collector 23 | -0.5% (23) | — | -2.2% (23) | — | 3.46% (23) | -0.39 (23) | — | 10 of 13 (77%; —) |
| research list | Premier League | 140 | 79 | 7 | 76 (54%) | closing collector 72, closing collector, 1X2 (same settlement) 3, line history 1 | +0.7% (73) | +0.4% to +1.1% | -1.1% (76) | -1.5% to -0.7% | 2.92% (71) | +0.34 (74) | +0.1 to +0.6 | 8 of 17 (47%; —) |
| research list | La Liga | 114 | 62 | 7 | 65 (57%) | closing collector 64, closing collector, 1X2 (same settlement) 1 | +0.2% (65) | -0.4% to +0.8% | -1.7% (65) | -2.4% to -1.0% | 2.92% (61) | +0.00 (62) | -0.6 to +0.5 | 5 of 13 (38%; —) |
| research list | Bundesliga | 94 | 54 | 6 | 48 (51%) | closing collector 45, closing collector, 1X2 (same settlement) 3 | +0.8% (47) | -0.0% to +1.9% | -1.2% (48) | -2.1% to -0.0% | 2.83% (44) | +0.49 (47) | -0.1 to +1.3 | 3 of 10 (30%; —) |
| research list | Serie A | 109 | 59 | 6 | 61 (56%) | closing collector 57, closing collector, 1X2 (same settlement) 3, line history 1 | +0.1% (61) | -0.6% to +0.7% | -1.7% (61) | -2.5% to -1.1% | 2.89% (56) | +0.06 (59) | -0.5 to +0.5 | 3 of 10 (30%; —) |
| research list | Ligue 1 | 81 | 45 | 5 | 49 (60%) | closing collector 48, closing collector, 1X2 (same settlement) 1 | +0.0% (49) | — | -1.9% (49) | — | 2.97% (46) | +0.12 (47) | — | 0 of 2 (0%; —) |
| research list | UEFA Champions League | 64 | 41 | 3 | 49 (77%) | closing collector 43, closing collector, 1X2 (same settlement) 6 | +0.5% (49) | — | -1.6% (49) | — | 3.38% (43) | -0.11 (49) | — | — |
| research list | UEFA Europa League | 88 | 31 | 3 | 19 (22%) | closing collector 18, closing collector, 1X2 (same settlement) 1 | +0.2% (19) | — | -2.2% (19) | — | 3.87% (18) | -0.10 (19) | — | — |
| research list | Eredivisie | 90 | 52 | 6 | 47 (52%) | closing collector 43, closing collector, 1X2 (same settlement) 4 | +0.4% (45) | -0.5% to +1.7% | -1.9% (47) | -2.7% to -0.7% | 3.41% (40) | +0.16 (44) | -0.5 to +0.9 | 6 of 9 (67%; —) |
| research list | Primeira Liga | 63 | 42 | 6 | 39 (62%) | closing collector 39 | -0.2% (39) | — | -2.2% (39) | — | 3.39% (39) | -0.06 (39) | — | 4 of 11 (36%; —) |
| research list | Super Lig | 97 | 52 | 7 | 46 (47%) | closing collector 44, closing collector, 1X2 (same settlement) 1, line history 1 | -0.6% (44) | -1.7% to +0.1% | -2.8% (46) | -3.9% to -2.0% | 3.36% (41) | -0.56 (42) | -1.3 to -0.1 | 3 of 8 (38%; —) |
| research list | Championship | 24 | 24 | 2 | 24 (100%) | closing collector 24 | -0.3% (24) | — | -2.1% (24) | — | 3.44% (24) | -0.31 (24) | — | 9 of 14 (64%; —) |
| Lucky_Picks | Premier League | 12 | 12 | 3 | 12 (100%) | closing collector 12 | +0.1% (12) | — | -1.6% (12) | — | 3.18% (12) | +0.05 (12) | — | 5 of 9 (56%; —) |
| Lucky_Picks | La Liga | 8 | 8 | 3 | 8 (100%) | closing collector 8 | +1.3% (8) | — | -0.2% (8) | — | 3.04% (8) | +0.88 (8) | — | 0 of 5 (0%; —) |
| Lucky_Picks | Bundesliga | 6 | 6 | 2 | 6 (100%) | closing collector 6 | +0.9% (6) | — | -0.8% (6) | — | 3.26% (6) | +0.56 (6) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Serie A | 12 | 12 | 2 | 12 (100%) | closing collector 12 | +1.0% (12) | — | -0.5% (12) | — | 3.10% (12) | +0.78 (12) | — | 4 of 7 (57%; —) |
| Lucky_Picks | Ligue 1 | 4 | 4 | 1 | 4 (100%) | closing collector 4 | -3.6% (4) | — | -5.2% (4) | — | 2.72% (4) | -2.39 (4) | — | 0 of 4 (0%; —) |
| Lucky_Picks | UEFA Champions League | 9 | 9 | 1 | 8 (89%) | closing collector 8 | +0.2% (8) | — | -1.4% (8) | — | 3.34% (8) | +0.24 (8) | — | — |
| Lucky_Picks | UEFA Europa League | 12 | 12 | 1 | 12 (100%) | closing collector 11, closing collector, 1X2 (same settlement) 1 | -0.3% (12) | — | -2.3% (12) | — | 3.97% (11) | -0.51 (12) | — | — |
| Lucky_Picks | Eredivisie | 4 | 4 | 2 | 3 (75%) | closing collector 2, closing collector, 1X2 (same settlement) 1 | +3.2% (3) | — | +1.5% (3) | — | 3.74% (2) | +2.37 (3) | — | 0 of 1 (0%; —) |
| Lucky_Picks | Primeira Liga | 11 | 11 | 3 | 11 (100%) | closing collector 11 | -0.4% (11) | — | -2.2% (11) | — | 3.72% (11) | -0.23 (11) | — | 4 of 9 (44%; —) |
| Lucky_Picks | Super Lig | 6 | 6 | 2 | 5 (83%) | closing collector 5 | -0.2% (5) | — | -2.0% (5) | — | 3.41% (5) | -0.01 (5) | — | 2 of 3 (67%; —) |
| Lucky_Picks | Championship | 12 | 12 | 2 | 10 (83%) | closing collector 10 | -1.4% (10) | — | -3.0% (10) | — | 3.46% (10) | -1.05 (10) | — | 8 of 10 (80%; —) |

Picks without a close, by reason:

- master: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (5); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (81)
- cagey tier: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (299)
- research list: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (1); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (440)
- Lucky_Picks: no Pinnacle close for the line (closing collector: none; line history: line not quoted) (3); no Pinnacle close for the line (closing collector: none; line history: no snapshot after the pick) (2)

Locked holdouts: master: cagey refit forward holdout 98, forward holdout 108, forward holdout 2 161; cagey tier: cagey refit forward holdout 179, forward holdout 353, forward holdout 2 311; research list: cagey refit forward holdout 186, forward holdout 466, forward holdout 2 322; Lucky_Picks: cagey refit forward holdout 63, forward holdout 2 63. Picks inside a locked holdout are counted in these aggregates only (not in picks.csv); no model or rule decision reads this scoreboard.

## Recommendation history and placed bets

Every captured generation is graded at its own offered odds; re-uploads deduplicate. Repeated fixtures and overlapping lists are correlated recommendations, not independent bets. Unit returns are hypothetical, not actual betting ROI. Latest-view reports remain separate.

Latest-view tables below are simulated recommendations, not executed-bet ROI.
value: 3132 captured recommendations; 3093 graded; 564 distinct fixtures.
cagey: 2595 captured recommendations; 2557 graded; 524 distinct fixtures.
Placed bets are private: see your own copy of the workbook

Reviewed 2026-12-29T05:33:04.896187+00:00. Frozen v27 picks: 987.

**Mean CLV vs Pinnacle close:** -1.74% ± 0.31% (n=523). **Flat-stake profit per bet:** -0.68% ± 4.31% (n=964).

## CLV by bookmaker

| group | mean CLV (n) |
|---|---|
| 1xBet | -0.50% ± 2.05% (n=26) |
| Pinnacle | -1.81% ± 0.31% (n=497) |

## CLV by odds_band

| group | mean CLV (n) |
|---|---|
| 1.70-1.90 | -2.43% ± 1.20% (n=67) |
| 1.90-2.10 | -2.32% ± 1.34% (n=48) |
| 2.10-2.40 | -10.12% (n=1) |
| <1.70 | -1.51% ± 0.30% (n=404) |
| >=2.40 | -5.31% ± 6.49% (n=3) |

## CLV by reference_type

| group | mean CLV (n) |
|---|---|
|  | -3.19% ± 0.71% (n=13) |
| a | -1.73% ± 0.33% (n=473) |
| b | -1.41% ± 0.81% (n=37) |
| c-cagey | n/a (0) |

## CLV by side_role

| group | mean CLV (n) |
|---|---|
|  | -2.80% ± 0.72% (n=17) |
| favourite | -1.48% ± 0.45% (n=274) |
| underdog | -1.97% ± 0.45% (n=232) |

## CLV by balanced

| group | mean CLV (n) |
|---|---|
| no | -1.63% ± 0.37% (n=395) |
| yes | -2.09% ± 0.55% (n=128) |

## CLV by low_total

| group | mean CLV (n) |
|---|---|
| no | -1.74% ± 0.32% (n=493) |
| yes | -1.72% ± 1.30% (n=30) |

## CLV by high_draw

| group | mean CLV (n) |
|---|---|
| no | -1.68% ± 0.35% (n=418) |
| yes | -1.97% ± 0.62% (n=105) |

## CLV by even_odds

| group | mean CLV (n) |
|---|---|
| no | -1.72% ± 0.32% (n=487) |
| yes | -2.02% ± 0.91% (n=36) |

## CLV by tagged

| group | mean CLV (n) |
|---|---|
| any tag | -2.05% ± 0.49% (n=168) |
| no tag | -1.60% ± 0.39% (n=355) |

## CLV by cagey_quintile

| group | mean CLV (n) |
|---|---|
| Q1 cagiest | -2.01% ± 0.66% (n=96) |
| Q2 | -1.94% ± 0.60% (n=75) |
| Q3 | -2.04% ± 0.64% (n=101) |
| Q4 | -1.42% ± 0.72% (n=94) |
| Q5 most open | -1.12% ± 0.84% (n=95) |
| n/a | -2.03% ± 1.13% (n=62) |

## CLV by value_market_group

| group | mean CLV (n) |
|---|---|
| asian_handicap | -1.74% ± 0.36% (n=343) |
| double_chance | -3.02% ± 0.70% (n=23) |
| match_winner | -1.78% ± 0.66% (n=147) |
| n/a | +5.47% ± 3.69% (n=5) |
| over_1_5 | -1.91% ± 1.42% (n=5) |

## Master shortlist: the previous master (the only master list since 28 Nov 2026)

Frozen picks: 370; CLV -1.93% ± 0.39% (n=267); realised profit per bet +3.81% ± 5.58% (n=352). Picks since 14 Nov 2026 under rule master-new-fill-rule-v4: live, then in shadow beside the strong-team master (23-28 Nov 2026), and live alone since; no shadow list runs, so nothing is compared with it (Paul, 28 Nov 2026).

By tier:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| fill | -1.47% ± 0.91% (n=63) | +6.72% ± 14.64% (n=84) |
| safe | -2.08% ± 0.42% (n=204) | +2.89% ± 5.73% (n=268) |

By labels:

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -2.07% ± 0.49% (n=124) | +0.06% ± 7.74% (n=173) |
| both agree | -1.56% ± 0.87% (n=35) | +19.78% ± 10.94% (n=43) |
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
| Lucky_Picks | 96 | 84.4% | 67.7% | +5.39% ± 9.55% (n=96) | -1.65% ± 0.54% (n=93) |
| master, same runs | 142 | 82.4% | 68.3% | +4.36% ± 8.35% (n=142) | -1.56% ± 0.45% (n=136) |

### Lucky multibet (lucky-picks-v7, since 17 Dec 2026; report only)

Each set's frozen picks as one 1-unit multibet at the recorded Pinnacle prices, beside 1 unit on each pick. Combined odds count a refunded leg at 1.00; a half-won leg pays half its price, a half-lost leg halves the multibet, a lost leg loses it.

**Lucky multibet: 4 of 7 settled sets without a losing leg; +4.75 units at 1 unit per multibet (+67.9% per unit staked). The same 38 picks as singles: +4.40 units (+11.6% per unit staked). 2 more not settled. 3 sets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | picks | no losing leg | combined odds | multibet return | singles return | multibet running | singles running |
|---|---|---|---|---|---|---|---|
| 2026-12-29 05:32 | 9 | waiting for results (0 graded) | — | — | — | +4.75 | +4.40 |
| 2026-12-28 14:54 | 2 | waiting for results (0 graded) | — | — | — | +4.75 | +4.40 |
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

**Lucky trebles: 7 of 9 settled bets without a losing leg; +3.25 units at 1 unit per bet (+36.2% per unit staked). 4 more not settled. 6 bets will never settle (replaced by a newer set before the lock, or a pick archived too late).**

| set (first run, UTC) | bet | legs | no losing leg | combined odds | return | running |
|---|---|---|---|---|---|---|
| 2026-12-29 05:32 | 3 | 3 | waiting for results (0 graded) | — | — | +3.25 |
| 2026-12-29 05:32 | 2 | 3 | waiting for results (0 graded) | — | — | +3.25 |
| 2026-12-29 05:32 | 1 | 3 | waiting for results (0 graded) | — | — | +3.25 |
| 2026-12-28 14:54 | 1 | 2 | waiting for results (0 graded) | — | — | +3.25 |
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
| both agree | 36 | 27 | 92.6% | 80.6% (+12.0) | +10.8% | -0.2%, n=26 | -1.8%, n=26 |
| cagey-backed | 9 | 9 | 88.9% | 79.7% (+9.1) | +12.1% | -0.8%, n=8 | -2.6%, n=8 |
| research fill | 3 | 1 | 100.0% | 85.0% (+15.0) | +21.1% | — | — |
| master's other picks | 35 | 29 | 75.9% | 80.4% (-4.6) | -7.7% | -0.4%, n=26 | -2.2%, n=26 |

### Lucky_Picks by line group and draw group (lucky-picks-v6, since 16 Dec 2026; report only)

The Lucky tables hold picks drawn in this order only (one set per betting round since 17 Dec 2026), with the same figures as the tier table. The master's Asian handicap picks are not chosen by line group, so those from runs since the change are judged once, in "One-time reviews" above; the second master table includes the picks the rule was chosen on and never counts towards it (intervals: whole kickoff weeks resampled, from 6 weeks). "plus": the backed team's Asian handicap line is +0.25 or above; "other": AH 0 and minus lines. Draw groups are in the order they are drawn from: Tier 1 is "both agree", 2 "cagey-backed", 3 "research fill".

| Lucky line group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| plus | 38 | 28 | 89.3% | 80.9% (+8.4) | +7.2% | -0.6%, n=25 | -2.2%, n=25 |
| other | 10 | 9 | 100.0% | 79.3% (+20.7) | +24.3% | +0.5%, n=9 | -1.3%, n=9 |

| master's picks since 2026-12-16 | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 54 | 42 | 83.3% | 80.1% (+3.2) | +2.3% | -0.4%, n=40 |
| other | 35 | 30 | 83.3% | 79.8% (+3.6) | +3.6% | +0.3%, n=27 |

| master's picks, all history (includes the picks the rule was chosen on) | drawn | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) | raw CLV (95% interval) |
|---|---|---|---|---|---|---|
| plus | 189 | 176 | 85.8% (80.0 to 90.5) | 78.9% (+6.9) | +8.6% (+1.2 to +16.8) | -0.2% (-0.6 to +0.0), n=139 |
| other | 122 | 117 | 78.6% (69.4 to 82.1) | 78.9% (-0.2) | -2.1% (-9.4 to +1.3) | -0.4% (-1.6 to +0.6), n=86 |

| Lucky draw group | drawn | graded | no-loss hit rate | predicted no-loss (gap, points) | return per bet | raw CLV | margin-free CLV |
|---|---|---|---|---|---|---|---|
| Research-backed | 12 | 6 | 100.0% | 80.1% (+19.9) | +16.1% | -0.2%, n=5 | -1.9%, n=5 |
| Tier 1 plus | 21 | 17 | 88.2% | 81.4% (+6.9) | +4.6% | -0.5%, n=16 | -2.1%, n=16 |
| Tier 2 plus | 6 | 6 | 83.3% | 81.5% (+1.9) | -2.9% | -1.1%, n=5 | -2.8%, n=5 |
| Tier 1 other | 4 | 3 | 100.0% | 81.6% (+18.4) | +17.5% | +0.0%, n=3 | -1.7%, n=3 |
| Tier 2 other | 3 | 3 | 100.0% | 76.3% (+23.7) | +42.2% | -0.3%, n=3 | -2.4%, n=3 |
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
| home | 38 | 28 | 78.6% | 80.2% (-1.7) | -2.3% |
| away | 40 | 33 | 90.9% | 80.4% (+10.6) | +8.6% |
| home plus lines | 17 | 10 | 80.0% | 80.4% (-0.4) | +3.1% |
| away plus lines | 30 | 25 | 92.0% | 80.6% (+11.4) | +8.9% |

Home minus away: no-loss rate -12.3 points (no interval under 6 kickoff weeks), return per bet -10.9% of stake (no interval under 6 kickoff weeks).

| master's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 161 | 151 | 79.5% (71.1 to 86.3) | 78.3% (+1.2) | +0.5% (-8.9 to +9.6) |
| away | 150 | 142 | 86.6% (82.2 to 88.8) | 79.5% (+7.1) | +8.4% (+3.8 to +10.5) |
| home plus lines | 79 | 72 | 81.9% (73.5 to 90.5) | 78.1% (+3.8) | +3.9% (-8.4 to +17.9) |
| away plus lines | 110 | 104 | 88.5% (82.0 to 91.7) | 79.4% (+9.0) | +11.8% (+4.8 to +16.9) |

Home minus away: no-loss rate -7.1 points (95% interval -13.9 to +0.7), return per bet -7.8% of stake (95% interval -17.6 to +2.0).

| Lucky's picks, all history | picks | graded | no-loss hit rate (95% interval) | predicted no-loss (gap, points) | return per bet (95% interval) |
|---|---|---|---|---|---|
| home | 45 | 39 | 87.2% | 81.0% (+6.2) | +9.5% |
| away | 49 | 44 | 88.6% | 80.3% (+8.3) | +6.4% |
| home plus lines | 29 | 23 | 87.0% | 81.3% (+5.7) | +8.2% |
| away plus lines | 37 | 33 | 90.9% | 80.6% (+10.3) | +9.9% |

Home minus away: no-loss rate -1.5 points (no interval under 6 kickoff weeks), return per bet +3.1% of stake (no interval under 6 kickoff weeks).

### No-loss calibration (since 20 Dec 2026; report only)

How well the no-loss ratings match the results on graded Asian handicap picks. "market" is the no-loss the master ranks by and Lucky_Picks scores by; "research" the research no-loss, overall and by the model that priced it. Hit rate: won, half won or refunded. Gap: hit rate minus predicted (positive means the rating was too low). Ranking: the chance that a pick which avoided a loss was rated above one that lost; 0.5 means the rating does not tell them apart; its interval resamples whole kickoff weeks, from 6 weeks.

**all three lists (one row per match and line)**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 872 | 75.6% | 78.4% (75.6 to 81.0) | +2.8 | 0.64 (0.61 to 0.68) |
| research | 509 | 76.7% | 79.6% (75.8 to 82.8) | +2.9 | 0.54 (0.46 to 0.65) |
| research, A2 | 150 | 76.7% | 81.3% (74.3 to 86.8) | +4.6 | 0.70 |
| research, C6S2 | 103 | 78.2% | 78.6% (69.8 to 85.5) | +0.4 | 0.50 |
| research, other | 256 | 76.0% | 78.9% (73.5 to 83.5) | +2.9 | 0.49 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 62.4% of 141 | 74.5% of 192 | 81.6% of 299 | 86.0% of 221 | 100.0% of 19 |
| research | 74.7% of 87 | 79.5% of 88 | 81.3% of 150 | 80.7% of 119 | 80.0% of 65 |

**master**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 293 | 78.9% | 82.9% (78.2 to 86.8) | +4.0 | 0.55 (0.43 to 0.67) |
| research | 293 | 77.1% | 82.9% (78.2 to 86.8) | +5.8 | 0.54 (0.44 to 0.68) |
| research, A2 | 72 | 76.3% | 83.3% (73.1 to 90.2) | +7.1 | 0.75 |
| research, C6S2 | 34 | 78.1% | 88.2% (73.4 to 95.3) | +10.1 | 0.88 |
| research, other | 187 | 77.3% | 81.8% (75.7 to 86.7) | +4.5 | 0.45 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 58.3% of 12 | 88.5% of 26 | 81.9% of 105 | 83.8% of 142 | 100.0% of 8 |
| research | 72.9% of 48 | 86.0% of 50 | 88.3% of 77 | 81.1% of 74 | 84.1% of 44 |

**cagey tier**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 501 | 77.9% | 81.4% (77.8 to 84.6) | +3.5 | 0.60 (0.57 to 0.64) |
| research | 422 | 76.1% | 80.3% (76.3 to 83.8) | +4.2 | 0.54 (0.48 to 0.63) |
| research, A2 | 101 | 77.6% | 82.2% (73.6 to 88.4) | +4.5 | 0.68 |
| research, C6S2 | 72 | 77.6% | 79.2% (68.4 to 86.9) | +1.5 | 0.51 |
| research, other | 249 | 75.1% | 79.9% (74.5 to 84.4) | +4.9 | 0.51 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 66.7% of 21 | 76.0% of 100 | 81.4% of 199 | 84.8% of 165 | 100.0% of 16 |
| research | 74.7% of 95 | 84.1% of 63 | 78.8% of 99 | 86.5% of 104 | 77.0% of 61 |

**research list**

| rating | graded | predicted no-loss | no-loss hit rate (95% interval) | gap, points | ranking (95% interval) |
|---|---|---|---|---|---|
| market | 491 | 73.5% | 76.0% (72.0 to 79.5) | +2.5 | 0.65 (0.60 to 0.72) |
| research | 200 | 79.8% | 78.0% (71.8 to 83.2) | -1.8 | 0.58 |
| research, A2 | 101 | 78.5% | 81.2% (72.5 to 87.6) | +2.7 | 0.72 |
| research, C6S2 | 72 | 80.6% | 75.0% (63.9 to 83.6) | -5.6 | 0.55 |
| research, other | 27 | 82.2% | 74.1% (55.3 to 86.8) | -8.1 | 0.46 |

| rating band | under 0.70 | 0.70-0.75 | 0.75-0.80 | 0.80-0.85 | 0.85 and over |
|---|---|---|---|---|---|
| market | 63.4% of 131 | 72.9% of 118 | 81.1% of 148 | 88.6% of 88 | 100.0% of 6 |
| research | — | 74.2% of 31 | 75.3% of 85 | 80.4% of 51 | 84.8% of 33 |

## Picks still ungraded 48 hours after kickoff (since 20 Dec 2026; report only)

Matches with a pick on any list that kicked off more than 48 hours ago and have no verified result: postponed or moved matches, a late results source, or a team name no source matched. They are left out of every graded figure until a result arrives; after 60 days they are never graded.

Postponed, moved and awarded matches are named from the FotMob collector's stored fixture list and are not in the alert; their picks stay ungraded (a pick is graded only against the match it was priced for).

| kickoff (UTC) | league | match | lists | days left in result window | why |
|---|---|---|---|---|---|
| 2026-11-08 15:30 | Primeira Liga | Estoril v CS Maritimo | cagey tier, research list | 9 | postponed, now 2027-01-04 20:15 UTC (FotMob); not played yet |
| 2026-12-06 15:45 | Eredivisie | ADO Den Haag v Excelsior | master, cagey tier, research list | 37 | postponed, now 2027-02-05 20:00 UTC (FotMob); not played yet |

## Refunded and late picks (not counted)

Pinnacle refunds a bet when its match starts more than 12 hours after the listed time, so these picks are in no count, alarm or review. A pick made after its match had started is never graded.

| listed kickoff (UTC) | played (UTC) | league | match | lists | why |
|---|---|---|---|---|---|
| 2026-11-07 15:30 | 2026-11-08 15:30 | Primeira Liga | Nacional v Académico de Viseu | research list, cagey tier | refunded: moved by more than 12 hours |

## Championship (included since 14 Dec 2026; report only)

The Championship joined the lists on the same terms as every domestic league after failing its own gate (a direct release). Graded picks beside every other league combined; predicted is the no-loss each list chose its picks by, return is flat stake at the recorded Pinnacle price. Whether the league stays is judged once, in "One-time reviews" above.

| list | leagues | graded picks | no-loss hit rate | predicted no-loss | gap (points) | return per bet |
|---|---|---|---|---|---|---|
| cagey tier | Championship | 24 | 79.2% | 80.4% | -1.3 | -0.050 |
| cagey tier | other leagues | 771 | 75.1% | 72.5% | +2.6 | +0.007 |
| research list | Championship | 24 | 91.7% | 79.6% | +12.1 | +0.146 |
| research list | other leagues | 940 | 69.7% | 70.6% | -0.9 | -0.011 |
| master | Championship | 20 | 85.0% | 81.2% | +3.8 | +0.020 |
| master | other leagues | 332 | 80.4% | 76.7% | +3.7 | +0.039 |

## Master research fills under the floor (since 15 Dec 2026; report only)

Research may fill a master slot only when the market no-loss on that line is at least 0.75 (master_shortlist_config.json research_fill; rolling back is null). Picks made under the floor, research fills beside the cagey picks; predicted is the no-loss the master ranked by (the cagey tier's, or Pinnacle's margin-free) and, for research fills, the research list's own (gap in points); return is flat stake at the recorded Pinnacle price. Nothing switches automatically.

| source | picks | graded | no-loss hit rate | predicted, market (gap) | predicted, research (gap) | return per bet |
|---|---|---|---|---|---|---|
| research fills | 5 | 3 | 100.0% | 83.3% (+16.7) | 79.9% (+20.1) | +0.251 |
| cagey picks | 84 | 69 | 82.6% | 79.8% (+2.8) | — | +0.019 |

## Picks whose price drifted 0.5+ points against the bet, beside the rest (since 22 Dec 2026; report only)

The master and Lucky_Picks no longer skip a pick because its price moved against it (docs/plan.md, Decisions, "No price-drift skip, no fill below 0.75"), so this section shows how those picks do. Drifted against: Pinnacle's margin-free chance for the bet fell by 0.5 points or more between its earliest recorded price and the run. Only picks of runs made without the skip. Predicted is the no-loss each pick was ranked or scored by (gap in points); return is flat stake at the recorded Pinnacle price; waiting: no verified result yet. Nothing switches automatically.

| list | picks | count | graded | waiting | lost | no-loss hit rate | predicted (gap) | return per bet |
|---|---|---|---|---|---|---|---|---|
| master | drifted against | 15 | 9 | 6 | 2 | 77.8% | 78.9% (-1.2) | -0.076 |
| master | the rest | 22 | 12 | 10 | 3 | 75.0% | 79.1% (-4.1) | -0.050 |
| master | no recorded move | 2 | 1 | 1 | 0 | 100.0% | 83.3% (+16.7) | +0.227 |
| Lucky_Picks | drifted against | 9 | 5 | 4 | 2 | 60.0% | 78.3% (-18.3) | -0.316 |
| Lucky_Picks | the rest | 15 | 9 | 6 | 0 | 100.0% | 80.2% (+19.8) | +0.210 |
| Lucky_Picks | no recorded move | 1 | 0 | 1 | 0 | — | — (—) | — |

master, drifted minus the rest: no-loss rate +2.8 points (no interval under 6 kickoff weeks), return per bet -2.6% of stake (no interval under 6 kickoff weeks).
Lucky_Picks, drifted minus the rest: no-loss rate -40.0 points (no interval under 6 kickoff weeks), return per bet -52.5% of stake (no interval under 6 kickoff weeks).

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
| match level: skipped matches | 3 | 2 | 1 | 100.0% | 78.8% (+21.2) | +0.332 |
| match level: master picks | 60 | 43 | 17 | 81.4% | 79.0% (+2.4) | +0.007 |
| offer level: skipped offers | 4 | 3 | 1 | 100.0% | 78.0% (+22.0) | +0.221 |
| offer level: master picks | 60 | 43 | 17 | 81.4% | 79.0% (+2.4) | +0.007 |

## Research model: A2 against C6S2 replayed on the same runs (since 15 Dec 2026; report only)

A2 is the live domestic research model; C6S2 is each run rebuilt from its own frozen inputs. Predicted is the list's research no-loss on its own picks; the gap is delivered minus predicted, in points (below zero: overconfident); CLV as in the CLV scoreboard: raw (price against closing price) and margin-free (against the close without its margin, so negative by about the margin when the price has not moved). Intervals are 95%, resampling weeks, from 6 weeks. Nothing switches automatically; rolling back is research_config.json research_model.domestic "C6S2".

Runs: {'runs': 32}.

| research list | graded picks | weeks | predicted no-loss | delivered | gap (points) | raw CLV | margin-free CLV | return per bet |
|---|---|---|---|---|---|---|---|---|
| A2 (live) | 101 | 2 | 78.5% | 81.2% | +2.7 | +0.43%, n=100 | -1.37%, n=100 | 4.0% |
| C6S2 (replayed) | 101 | 2 | 80.0% | 80.2% | +0.2 | +0.69%, n=99 | -1.11%, n=99 | 2.8% |

Graded picks on both lists: 89; only A2's: 12; only C6S2's: 12.
C6S2's no-loss on the A2 list's picks: 79.9% predicted, gap +1.2 points.
A2 minus C6S2, points: no-loss rate +1.0; return per bet +1.2.

## Heads-up vs losses

Graded master picks with a heads-up: 218 (closes known for 171). Status: **collecting** (197 of 685 graded Asian handicap picks).

Running effect of each component beyond the cagey probability (Asian handicap picks only):

| component | graded picks / target | with input | against / for | effect, points | 95% interval | own need for 8 points |
|---|---|---|---|---|---|---|
| Overall red / green | 197 / 685 | 197 | 29 / 39 | -0.7 | -14.1 to +8.4 | 685 |
| Price movement | 197 / 685 | 169 | 22 / 41 | +2.1 | -10.4 to +10.3 | 1090 |
| Rest / congestion | 197 / 685 | 148 | 20 / 13 | -3.7 | -25.4 to +9.5 | 1423 |
| Table stakes | 197 / 685 | 197 | 0 / 0 | too few flags | n/a | 1214 |
| Absences | 136 / 685 | 133 | 33 / 36 | -3.7 | -17.8 to +6.1 | 528 |
| Research gap (since 15 Dec 2026, A2) | 72 / 685 | 72 | 15 / 2 | +14.1 | +1.4 to +18.5 | 944 |

Effect: change in no-loss for one step of the flag (against, neither, for) at the same cagey probability; plus means the flag points the right way. No effect is shown below 10 flagged picks. The target is what an 8-point red / green effect needs at 80% power; most single components need more (last column), and a flag tested on one side only needs two to three times as many. Intervals are per row and looked at every week, so one can clear zero by chance before the review. FotMob facts count in the overall row and have their own tables below.

Losses by group, every graded pick with a heads-up (research gap: since the A2 release only). Intervals resample whole kickoff weeks, from 6 weeks.
Bar (declared 30 Nov 2026, before any heads-up pick was graded; its 300-pick minimum replaced by the review target on 15 Dec 2026): from 685 graded Asian handicap picks, a group is a proven warning sign with at least 40 flagged picks, actual minus expected losses with a 95% interval (whole kickoff weeks resampled) entirely above zero, and actual minus expected above zero in both halves of the sample split by kickoff date.
Expected losses: 1 - the cagey no-loss probability (Pinnacle stand-in where the cagey view is missing); riskier groups are supposed to lose more, so only actual minus expected counts. Many facts are tested at once, so one can pass by chance. A fact that passes becomes a candidate rule for Paul's decision through the release gate; nothing changes automatically.

Verdicts:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 35 | 5 | 7.3 | -2.3 | n/a | -2.5 / +0.2 | collecting |
| GREEN | 42 | 6 | 9.3 | -3.3 | n/a | +0.5 / -3.8 | collecting |
| MIXED | 105 | 18 | 23.0 | -5.0 | n/a | -4.1 / -0.9 | collecting |
| No flags | 36 | 5 | 7.5 | -2.5 | n/a | -2.1 / -0.4 | collecting |

Against: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion against the pick | 23 | 3 | 5.2 | -2.2 | n/a | -0.7 / -1.5 | collecting |
| the rest | 195 | 31 | 41.9 | -10.9 | n/a | -7.6 / -3.3 | collecting |

For: congestion:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| congestion for the pick | 11 | 2 | 2.4 | -0.4 | n/a | -0.1 / -0.2 | collecting |
| the rest | 207 | 32 | 44.8 | -12.8 | n/a | -8.1 / -4.6 | collecting |

Against: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest against the pick | 18 | 2 | 4.5 | -2.5 | n/a | -1.1 / -1.4 | collecting |
| the rest | 200 | 32 | 42.6 | -10.6 | n/a | -7.2 / -3.4 | collecting |

For: rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| rest for the pick | 10 | 2 | 2.0 | +0.0 | n/a | +0.0 / -0.0 | collecting |
| the rest | 208 | 32 | 45.1 | -13.1 | n/a | -8.3 / -4.9 | collecting |

Against: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price against the pick | 28 | 10 | 7.1 | +2.9 | n/a | +0.3 / +2.6 | collecting |
| the rest | 190 | 24 | 40.0 | -16.0 | n/a | -8.5 / -7.5 | collecting |

For: price:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price for the pick | 46 | 7 | 9.9 | -2.9 | n/a | -2.4 / -0.5 | collecting |
| the rest | 172 | 27 | 37.2 | -10.2 | n/a | -5.9 / -4.3 | collecting |

Against: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes against the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 218 | 34 | 47.1 | -13.1 | n/a | -8.3 / -4.9 | collecting |

For: stakes:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| stakes for the pick | 0 | 0 | 0.0 | +0.0 | n/a | +0.0 / +0.0 | collecting |
| the rest | 218 | 34 | 47.1 | -13.1 | n/a | -8.3 / -4.9 | collecting |

Against: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research against the pick | 15 | 5 | 3.0 | +2.0 | n/a | +0.0 / +2.0 | collecting |
| the rest | 57 | 7 | 11.4 | -4.4 | n/a | +0.0 / -4.4 | collecting |

For: research:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| research for the pick | 2 | 0 | 0.5 | -0.5 | n/a | +0.0 / -0.5 | collecting |
| the rest | 70 | 12 | 13.9 | -1.9 | n/a | +0.0 / -1.9 | collecting |

Against: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick | 39 | 6 | 8.3 | -2.3 | n/a | -2.1 / -0.2 | collecting |
| the rest | 179 | 28 | 38.8 | -10.8 | n/a | -6.1 / -4.7 | collecting |

For: absences:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences for the pick | 40 | 7 | 9.1 | -2.1 | n/a | +0.2 / -2.4 | collecting |
| the rest | 178 | 27 | 38.0 | -11.0 | n/a | -8.5 / -2.5 | collecting |

Against: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value against the pick | 10 | 2 | 1.9 | +0.1 | n/a | +0.0 / +0.1 | collecting |
| the rest | 208 | 32 | 45.2 | -13.2 | n/a | -8.3 / -5.0 | collecting |

For: xi_value:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xi_value for the pick | 18 | 2 | 3.9 | -1.9 | n/a | -0.1 / -1.8 | collecting |
| the rest | 200 | 32 | 43.2 | -11.2 | n/a | -8.2 / -3.0 | collecting |

Against: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap against the pick | 1 | 0 | 0.2 | -0.2 | n/a | -0.2 / +0.0 | collecting |
| the rest | 217 | 34 | 46.9 | -12.9 | n/a | -8.0 / -4.9 | collecting |

For: squad_gap:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| squad_gap for the pick | 11 | 4 | 2.8 | +1.2 | n/a | +1.5 / -0.3 | collecting |
| the rest | 207 | 30 | 44.4 | -14.4 | n/a | -9.8 / -4.6 | collecting |

Against: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel against the pick | 24 | 5 | 5.4 | -0.4 | n/a | -0.9 / +0.6 | collecting |
| the rest | 194 | 29 | 41.8 | -12.8 | n/a | -7.3 / -5.4 | collecting |

For: travel:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| travel for the pick | 18 | 4 | 4.3 | -0.3 | n/a | -0.3 / -0.1 | collecting |
| the rest | 200 | 30 | 42.8 | -12.8 | n/a | -8.0 / -4.8 | collecting |

Against: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form against the pick | 25 | 4 | 5.9 | -1.9 | n/a | +0.2 / -2.1 | collecting |
| the rest | 193 | 30 | 41.2 | -11.2 | n/a | -8.5 / -2.7 | collecting |

For: xg_form:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| xg_form for the pick | 21 | 5 | 4.4 | +0.6 | n/a | -0.8 / +1.4 | collecting |
| the rest | 197 | 29 | 42.7 | -13.7 | n/a | -7.4 / -6.3 | collecting |

Against: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half against the pick | 28 | 7 | 6.4 | +0.6 | n/a | -0.4 / +1.0 | collecting |
| the rest | 190 | 27 | 40.7 | -13.7 | n/a | -7.9 / -5.8 | collecting |

For: second_half:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| second_half for the pick | 39 | 11 | 9.3 | +1.7 | n/a | +1.5 / +0.1 | collecting |
| the rest | 179 | 23 | 37.8 | -14.8 | n/a | -9.8 / -5.0 | collecting |

Against: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee against the pick | 10 | 2 | 2.5 | -0.5 | n/a | +0.5 / -1.0 | collecting |
| the rest | 208 | 32 | 44.6 | -12.6 | n/a | -8.7 / -3.8 | collecting |

For: referee:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| referee for the pick | 16 | 3 | 3.1 | -0.1 | n/a | -1.1 / +1.0 | collecting |
| the rest | 202 | 31 | 44.0 | -13.0 | n/a | -7.1 / -5.9 | collecting |

Against: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance against the pick | 27 | 4 | 5.8 | -1.8 | n/a | -0.2 / -1.6 | collecting |
| the rest | 191 | 30 | 41.3 | -11.3 | n/a | -8.1 / -3.2 | collecting |

For: dominance:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| dominance for the pick | 22 | 3 | 4.6 | -1.6 | n/a | -1.4 / -0.2 | collecting |
| the rest | 196 | 31 | 42.5 | -11.5 | n/a | -6.9 / -4.7 | collecting |

Verdict: red flags vs the rest:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| RED FLAG | 35 | 5 | 7.3 | -2.3 | n/a | -2.5 / +0.2 | collecting |
| the rest | 183 | 29 | 39.8 | -10.8 | n/a | -5.8 / -5.0 | collecting |

Absences: by verdict:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| absences against the pick, RED FLAG (red) | 6 | 1 | 1.2 | -0.2 | n/a | -0.4 / +0.1 | collecting |
| absences against the pick, MIXED (amber) | 33 | 5 | 7.1 | -2.1 | n/a | -1.7 / -0.4 | collecting |
| absences for the pick, GREEN | 6 | 2 | 1.5 | +0.5 | n/a | +0.3 / +0.2 | collecting |
| absences for the pick, MIXED (amber) | 34 | 5 | 7.7 | -2.7 | n/a | -0.1 / -2.6 | collecting |
| absences captured, neither way | 72 | 13 | 15.6 | -2.6 | n/a | -0.2 / -2.3 | collecting |
| absences not captured, not mapped or unavailable | 3 | 1 | 0.6 | +0.4 | n/a | +0.4 / +0.0 | collecting |
| runs before absences were recorded (3 Dec 2026) | 64 | 7 | 13.5 | -6.5 | n/a | -6.5 / +0.0 | collecting |

Grading fact: selection-to-close movement:

| group | picks | lost | expected | actual minus expected | 95% interval | halves | status |
|---|---|---|---|---|---|---|---|
| price moved 2+ pts against the pick after selection | 22 | 6 | 4.7 | +1.3 | n/a | +0.2 / +1.1 | collecting |
| the rest (or no close) | 196 | 28 | 42.4 | -14.4 | n/a | -8.4 / -6.0 | collecting |

## Both tiers (value and cagey)

Cagey-tier picks frozen: 817; CLV -1.85% ± 0.33% (n=495); realised profit per bet +0.53% ± 4.24% (n=795).

### Cagey-tier realised profit per bet by rule

| rule | all picks | value-priced | below fair |
|---|---|---|---|
| narrow-63-flagged-v2 | +14.29% ± 11.83% (n=7) | +0.00% (n=2) | +20.00% ± 13.57% (n=5) |
| no-loss-market-reference-120-150-v7 (active) | +4.24% ± 13.40% (n=56) | +24.04% (n=1) | +3.88% ± 13.62% (n=55) |
| no-loss-market-reference-120-200-v6 | -1.14% ± 5.58% (n=483) | +18.91% ± 33.52% (n=8) | -1.48% ± 5.64% (n=475) |
| no-loss-market-reference-v5 | +2.54% ± 7.57% (n=249) | +23.00% ± 33.26% (n=13) | +1.41% ± 7.76% (n=236) |

### By tier

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| cagey | -1.85% ± 0.33% (n=495) | +0.53% ± 4.24% (n=795) |
| value | -1.74% ± 0.31% (n=523) | -0.68% ± 4.31% (n=964) |

### By policy

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| v28 | -1.79% ± 0.23% (n=1018) | -0.13% ± 3.04% (n=1759) |

### By bookmaker

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| 1xBet | -0.38% ± 1.23% (n=52) | +7.86% ± 8.11% (n=242) |
| Pinnacle | -1.87% ± 0.23% (n=966) | -1.41% ± 3.28% (n=1517) |

### By reference_type

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
|  | -3.27% ± 0.55% (n=21) | -1.49% ± 9.55% (n=118) |
| a | -1.77% ± 0.24% (n=937) | -0.19% ± 3.40% (n=1498) |
| b | -1.64% ± 0.79% (n=60) | -0.18% ± 9.64% (n=126) |
| c-cagey | n/a (0) | +14.82% ± 3.70% (n=17) |

### By corrected_cagey_quintile

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| Q1 cagiest | -2.11% ± 0.44% (n=184) | +3.92% ± 7.02% (n=316) |
| Q2 | -2.09% ± 0.44% (n=185) | -1.28% ± 7.16% (n=328) |
| Q3 | -1.70% ± 0.46% (n=164) | +4.55% ± 6.97% (n=328) |
| Q4 | -1.35% ± 0.45% (n=224) | -3.05% ± 7.19% (n=324) |
| Q5 most open | -1.73% ± 0.69% (n=199) | -4.14% ± 6.51% (n=331) |
| n/a | -2.03% ± 1.13% (n=62) | -1.43% ± 12.89% (n=132) |

### By balanced

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.74% ± 0.28% (n=761) | -1.83% ± 3.64% (n=1309) |
| yes | -1.95% ± 0.37% (n=257) | +4.79% ± 5.41% (n=450) |

### By low_total

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.75% ± 0.23% (n=959) | -0.69% ± 3.16% (n=1653) |
| yes | -2.51% ± 0.91% (n=59) | +8.52% ± 11.17% (n=106) |

### By high_draw

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.74% ± 0.26% (n=811) | -1.93% ± 3.44% (n=1415) |
| yes | -2.01% ± 0.41% (n=207) | +7.25% ± 6.43% (n=344) |

### By even_odds

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.80% ± 0.24% (n=948) | -0.72% ± 3.18% (n=1631) |
| yes | -1.66% ± 0.55% (n=70) | +7.28% ± 10.31% (n=128) |

### By qualified_only_by_correction

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| no | -1.79% ± 0.23% (n=1018) | -0.13% ± 3.04% (n=1759) |

### By cagey_tier_rule

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| n/a | -1.74% ± 0.31% (n=523) | -0.68% ± 4.31% (n=964) |
| narrow-63-flagged-v2 | -6.39% (n=1) | +14.29% ± 11.83% (n=7) |
| no-loss-market-reference-120-150-v7 | -1.32% ± 0.77% (n=59) | +4.24% ± 13.40% (n=56) |
| no-loss-market-reference-120-200-v6 | -2.02% ± 0.40% (n=359) | -1.14% ± 5.58% (n=483) |
| no-loss-market-reference-v5 | -1.37% ± 0.84% (n=76) | +2.54% ± 7.57% (n=249) |

### By price_flag

| group | mean CLV (n) | realised profit per bet (n) |
|---|---|---|
| below fair | -1.90% ± 0.33% (n=480) | -0.07% ± 4.32% (n=771) |
| n/a | -1.74% ± 0.31% (n=523) | -0.68% ± 4.31% (n=964) |
| value | -0.18% ± 2.35% (n=15) | +19.76% ± 20.81% (n=24) |

## Totals-line fallback (on since 30 Nov 2026)

Graded picks whose market fit used Pinnacle's main totals line instead of the O/U 2.5 pair, apart from the rest. Figures only: they are judged once, in "One-time reviews" above. Intervals (95%, whole kickoff weeks resampled) once 20 picks over 6 weeks are graded.

| picks | graded | weeks | no-loss hit rate | cagey no-loss predicted | hit minus predicted | flat-stake ROI | mean CLV |
|---|---|---|---|---|---|---|---|
| pooled: main line (fallback) | 27 | 3 | 77.8% | 69.6% | +8.2 pts | +9.2% | -0.2% |
| pooled: rest | 835 | 7 | 75.3% | 73.7% | +1.7 pts (-1.5 to +4.6) | +0.8% (-3.2 to +4.6) | -1.9% (-2.3 to -1.4) |
| cagey tier: main line (fallback) | 25 | 3 | 80.0% | 69.7% | +10.3 pts | +12.3% | -0.6% |
| cagey tier: rest | 770 | 7 | 75.1% | 73.6% | +1.5 pts (-1.7 to +4.5) | +0.1% (-4.6 to +4.2) | -1.9% (-2.4 to -1.4) |
| master: main line (fallback) | 10 | 3 | 80.0% | 69.2% | +10.8 pts | +16.1% | +3.3% |
| master: rest | 342 | 6 | 80.7% | 78.3% | +3.4 pts (-1.2 to +6.6) | +3.4% (-1.1 to +8.1) | -2.1% (-2.4 to -1.8) |

## Tagged candidates (narrow-margin hypothesis)

Frozen tagged candidates: 8153 (8153 with an offered price).
1xBet edge vs fair at capture: -3.80% ± 0.21% (n=529).
Return at the capture fair price, all tagged lines: +0.27% ± 2.01% (n=7298); plus lines only: +1.43% ± 1.56% (n=4466).

- balanced: +0.42% ± 2.23% (n=5784)
- low_total: -0.30% ± 5.29% (n=1082)
- high_draw: +0.22% ± 2.76% (n=3963)
- even_odds: -0.38% ± 4.56% (n=1448)

## Correction monitoring

Forward monitoring of cagey-correction-monitoring-v1 started 2026-11-03T13:58:25Z (first eligible capture). Earlier forecasts are not backfilled. One record per fixture: its first pre-kickoff capture at least 20 minutes before kickoff. Quintiles use the fixed training-period boundaries stored with the model.

Fixtures: eligible 563, pending 31, graded 532, excluded 89.

| excluded because | fixtures |
|---|---:|
| no usable market-implied fit (missing input: over_2_5) | 49 |
| no usable market-implied fit (missing input: home; missing input: draw; missing input: away; missing input: over_2_5; missing input: ah_main; missing input: ah_line) | 40 |

| quintile | n | 2+ actual | 2+ corrected | 2+ uncorrected | 3+ actual | 3+ corrected | 3+ uncorrected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 cagiest | 27 | 25.9% [16.1%, 39.3%] | 27.4% | 30.8% | 3.7% [0.0%, 11.1%] | 8.9% | 10.3% |
| Q2 | 70 | 30.0% [24.3%, 37.1%] | 31.4% | 33.9% | 2.9% [0.0%, 6.9%] | 11.1% | 12.4% |
| Q3 | 113 | 31.9% [22.2%, 43.0%] | 34.9% | 36.8% | 12.4% [6.4%, 19.0%] | 13.7% | 14.5% |
| Q4 | 181 | 37.0% [30.5%, 41.8%] | 40.5% | 41.4% | 16.0% [9.7%, 22.5%] | 18.4% | 18.4% |
| Q5 most open | 141 | 44.7% [42.5%, 47.1%] | 54.4% | 55.3% | 29.1% [26.7%, 33.0%] | 31.6% | 32.2% |

| log loss | corrected | uncorrected | paired gain x 1e-3 [95%] |
|---|---:|---:|---|
| 2+ margin | 0.6493 | 0.6524 | +3.116 [+0.553, +6.288] (n=532) |
| 3+ margin | 0.4170 | 0.4194 | +2.367 [-0.494, +5.512] (n=532) |

Calibration diagnostic, NOT achievable bookmaker ROI: return per bet when every AH +1 to +2 line on both sides is settled at its own fair price (no margin). A calibrated price returns about 0.
- at the corrected fair price: +3.298% [+0.896, +5.482] (n=5320)
- at the uncorrected fair price: +4.151% [+1.723, +6.470] (n=5320)

Actual rates show their 95% interval in brackets. Intervals: gameweek-block bootstrap (2000 resamples), from 6 gameweeks; every line of a fixture stays in its gameweek block. Figures only: whether the correction beats none is judged once, in "One-time reviews" above.


CLV = entry odds x Pinnacle near-kickoff fair win-share on the same AH line - 1 (power method, as clv_report). Near-kickoff feed quotes, not verified official closes or executed bets. Tagged candidates are tracked for the narrow-margin hypothesis only; they never change a decision.
