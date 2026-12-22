# D_pow2's rollback trigger fires too often by chance

22 Dec 2026. Evaluation only; the rule was fixed first (`rule.md`). Made by `scripts/cagey_dpow2_trigger_check.py` from development (1 Aug 2022 to 30 Jun 2025) and validation (1 Jul 2025 to 15 Jan 2026). No locked match is read.

**Result.** Rechecked after every match day, the trigger fires within six weeks 19.1% of the time when D_pow2 and D are equal, and 6.9% when D_pow2 keeps its past advantage. One firing is weak evidence that D_pow2 is worse. A single review at 600 matches and 12 weeks rolls back by mistake 3.3% of the time.

## 1. D_pow2 minus D log loss

Below zero: D_pow2 is better. 95% intervals, whole weeks resampled.

| Period | Matches | AH all lines | Lines within one goal of the main line (as the live check) |
|---|---:|---|---|
| Development | 8,132 | -0.00096 (-0.00141 to -0.00050) | -0.00090 (-0.00147 to -0.00029) |
| Validation | 1,319 | -0.00134 (-0.00260 to -0.00010) | -0.00119 (-0.00274 to +0.00021) |
| Both | 9,451 | -0.00101 (-0.00144 to -0.00061) | -0.00094 (-0.00148 to -0.00043) |

The AH all figures match `evaluation/cagey_dpow2/summary.json`. Both corrections were fitted on matches to June 2025, so only validation is new to them.

## 2. Lost bets per 100 on the safest line

One bet per match at most: the safest line at odds above 1.20 and at most 1.50, no-loss 0.75 or more. Lines other than the main one are priced from the main quotes, not from real quotes.

| Period | D_pow2 | D | Difference (95% interval) | Same bet |
|---|---|---|---|---:|
| Development | 18.7 (1,350 of 7,232) | 19.1 (1,366 of 7,156) | -0.42 (-0.77 to -0.09) | 6,716 matches |
| Validation | 20.0 (238 of 1,189) | 19.9 (236 of 1,183) | +0.07 (-0.77 to +0.82) | 1,113 matches |

## 3. How often a rollback is called

20,000 runs each. The trigger: 150 matches and 3 weeks, rechecked after every match day for 6 weeks. The single review: judged once, at 600 matches and 12 weeks. In each cell, AH all lines, then the live check's lines.

| If in truth | Trigger, within six weeks | Single review |
|---|---|---|
| The two are equal | 19.1% / 20.8% | 3.3% / 3.5% |
| D_pow2 keeps its past advantage | 6.9% / 10.1% | 0.2% / 0.4% |
| D_pow2 is worse by as much as it was better | 43.6% / 36.6% | 29.7% / 18.3% |
| D_pow2 is worse by 0.0026, the live gap on 22 Dec 2026 | 88.1% / 74.0% | 95.6% / 80.7% |

On the 135 real runs of six consecutive weeks the trigger fires 20.7% / 20.0% when equal and 7.4% / 8.1% with the past advantage.

## Conditions fixed in rule.md

- D_pow2 better on AH all lines in both periods: yes
- safest-line lost bets not clearly worse in either period: yes
- fires 12% to 22% of the time, equal: yes
- fires 4% to 14% of the time, past advantage: yes

## Limits

- The trigger does fire more often when D_pow2 really is worse, so the live firing is some evidence, not none.
- The single review is slower, and it would often miss a small real loss: see its third row. It would catch most losses the size of the live gap.
- The matches here are at football-data.co.uk quotes, not the live odds feed.
