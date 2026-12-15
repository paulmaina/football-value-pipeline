# Do Heads-up flags predict outcomes beyond the cagey probability?

Paul, 15 Dec 2026. Evaluation only: no pick, probability, config or threshold changed. Rule, fixed before any flag was
joined to a result: `rule.md`. Script: `scripts/heads_up_predictive.py`. Figures: `results.json`; picks: `picks.csv`.

## Answer

**Not shown, and the sample is too small to say no.** On 138 graded master picks (20 to 30 Nov 2026), no component is
clear of zero once the cagey probability is accounted for. The overall verdict leans the right way (each step from red
to neutral to green adds 9.4 points of no-loss, 95% interval +0.8 to +15.6), but that doesn't survive correction for
four tests (-2.0 to +17.0) or any of the three sensitivity samples. Table stakes and absences could not be tested.

Confirming a real 8-point effect takes about **690 graded picks for the verdict and 940 to 1,420 for price movement,
rest / congestion or the research gap**. Nothing here supports giving a flag a role.

## Sample

| | |
|---|---|
| Graded master picks before 2 Dec | 138, one per fixture |
| Markets | 100 Asian handicap; 38 home or away wins, which settle as AH -0.5 |
| Delivered against predicted no-loss, all picks | 75.4% against 74.9% (+0.5; -7.5 to +7.0 expected by chance) |
| Picks with a cagey view | 102; for the other 36 Pinnacle's margin-free no-loss stands in, as in the weekly review |
| Picks with a Heads-up recorded live | 4, as it went live on 30 Nov |

The flags were therefore **rebuilt with the live code** at each pick's own run clock. Against every flag recorded live
from 30 Nov to 14 Dec, the rebuild agrees on all picks where both know the input: price 120 of 120, rest 45 of 45,
congestion 45 of 45, table 114 of 114, research gap 147 of 147. Results of those later picks were not read.

## Results

Effect of one step of the flag (against, neither, for) on no-loss, holding the cagey probability fixed. A positive
figure means the flag points the right way.

| component | picks with input | against / for | effect, points | 95% interval | corrected for 4 tests | verdict |
|---|---|---|---|---|---|---|
| Price movement | 104 | 10 / 24 | +10.8 | -1.9 to +18.9 | -6.1 to +20.4 | not distinguishable from zero |
| Rest / congestion | 97 | 22 / 9 | +10.6 | -2.7 to +18.5 | -7.3 to +19.9 | not distinguishable from zero |
| Research gap | 102 | 14 / 12 | +4.4 | -12.4 to +14.3 | -18.2 to +16.0 | not distinguishable from zero |
| Table stakes | 108 | 0 / 0 | - | - | - | untestable |
| Absences | 0 | - | - | - | - | untestable |
| **Verdict (red / green)** | 138 | 35 / 34 | **+9.4** | +0.8 to +15.6 | -2.0 to +17.0 | suggestive only |

Delivered against predicted no-loss, by group. The last column is the gap chance alone would give if the cagey
probability were right.

| group | picks | delivered | predicted | gap, points | 95% range by chance |
|---|---|---|---|---|---|
| Red | 35 | 68.6% | 75.8% | -7.3 | -13.0 to +12.7 |
| Mixed or no flags | 69 | 72.5% | 75.2% | -2.7 | -9.9 to +10.3 |
| Green | 34 | 88.2% | 73.2% | +15.0 | -14.4 to +15.0 |
| Price moved against | 10 | 80.0% | 68.8% | +11.2 | -28.8 to +21.2 |
| Price moved towards | 24 | 95.8% | 73.6% | +22.2 | -19.5 to +18.0 |
| Rest / congestion against | 22 | 68.2% | 76.0% | -7.8 | -16.9 to +14.9 |
| Rest / congestion for | 9 | 100.0% | 76.1% | +23.9 | -31.6 to +23.9 |
| Research lower | 14 | 71.4% | 79.0% | -7.6 | -21.9 to +21.0 |
| Research higher | 12 | 75.0% | 73.8% | +1.2 | -23.8 to +17.9 |

- **The signal, if any, is on the green side.** Red on its own is not clear: 11.1 points lower than the rest, interval
  31.0 lower to 5.4 higher. A red cell is not evidence to skip a pick.
- **One group stands out: price moved towards the pick**, 23 of 24 no-loss (+21.7 against the rest, interval +9.7 to
  +25.8, p = 0.003). The rule does not let this one-sided split decide, and it does not repeat. On the old master's 48
  other picks, checked afterwards, the 15 with the same flag did about as well against their prediction (+3.8) as the
  rest (+4.7). The 10 picks with price moved *against* also beat their prediction, the wrong way round for a price
  effect.
- **Size of the move or gap adds nothing clear**: +4.1 points per 2 points of price movement (-2.9 to +10.4); +0.8 per
  8 points of research gap (-7.5 to +7.0).

### Sensitivity: effect of the signed flag, points (95% interval)

| sample | price movement | rest / congestion | research gap | verdict |
|---|---|---|---|---|
| Asian handicap only (100) | +9.7 (-7.8 to +18.7) | +8.3 (-8.7 to +17.0) | +5.2 (-13.3 to +15.3) | +8.5 (-1.9 to +15.3) |
| Cagey view only (102) | +8.4 (-9.5 to +17.8) | +9.3 (-6.0 to +17.2) | +4.4 (-12.4 to +14.3) | +8.0 (-2.3 to +14.9) |
| Pooled with the old master (194) | +6.9 (-5.3 to +15.9) | +13.4 (+1.3 to +20.4) | -1.6 (-19.9 to +10.4) | +7.0 (-1.7 to +13.8) |

Fixing the cagey slope at 1 instead of fitting it moves no signed estimate by more than 0.3 points. Rest / congestion
is clear of zero in the pooled sample only, before any correction for the number of tests.

## Power: how many picks are needed

With 80% power, this sample could only have found effects of about 17 points for the verdict, 25 for price, 27 for
rest / congestion and 29 for the research gap. Effects that size are not plausible on top of a Pinnacle-based probability.

Graded picks needed, from the flag rates recorded live on Asian handicap picks from 30 Nov to 14 Dec. These counts
include picks whose input will be missing. Weeks are at the 60 graded Asian handicap picks a week of 30 Nov to 13 Dec;
the Asian-handicap-only list and the 15 Dec fill floor may lower that pace.

| component | 5-point effect | 8-point effect | 10-point effect | weeks for 8 points |
|---|---|---|---|---|
| Verdict | 1,621 | 685 | 460 | 11 |
| Price movement | 2,573 | 1,090 | 732 | 18 |
| Rest / congestion | 3,364 | 1,423 | 956 | 24 |
| Research gap | 2,231 | 944 | 633 | 16 |
| Absences | 1,247 | 528 | 355 | 9 |
| Table stakes, if 10% flagged each way | 2,871 | 1,214 | 815 | from about January |

- Simulation agrees: with 530 picks like this sample's and a true 8-point effect, the test finds it 80% of the time;
  with no effect it raises a false alarm in 5 to 6% of samples.
- At the flag rates of this study's own sample, the verdict needs 530 picks for 8 points instead of 685, and the
  research gap 1,025 picks with both views, or about 1,390 graded picks.
- Testing **"against" alone**, which is what the weekly report's warning-sign test does, needs 2 to 3 times as many:
  1,681 picks for the verdict and 1,284 to 2,744 for a component, at 8 points.
- **The weekly "Heads-up vs losses" bar (300 picks) is low for this question.** At 300 picks it can reliably find only
  effects of about 21 points for a red verdict and 18 to 25 for a single fact. "Not proven" at 300 will not mean "no
  effect".

## Limits

- **Table stakes** cannot fire yet: "fighting" starts in the second half of the season and "nothing to play for" in the
  last six rounds. **Absences** have no pre-kickoff capture before December, and later-captured lists were not used.
- **Upcoming cup and European matches were rebuilt from later archived evidence** (dates and competitions only), as the
  live fixture lists were not stored before 30 Nov. 41 of 138 picks had no usable schedule and are left out there.
- **The research gap tested is the old model's** (C6; CE3n in Europe). Domestic picks now use A2, so this result does
  not carry over and the count restarts. FotMob facts joined the Heads-up on 7 Dec and absences on 3 Dec, so today's
  red and green are also not quite the ones tested here.
- All picks come from 11 match days. Results by day vary no more than chance (chi-square 11.8 on 11 days).
- These dates overlap the first forward holdout. No harness, declaration or ledger was touched; only picks the weekly
  report already grades were used, and no result from 2 Dec 2026 on was read.
