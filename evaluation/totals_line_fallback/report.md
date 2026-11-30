# Totals-line fallback: offline check (Phase 3c)

Report only. Built by `scripts/totals_line_fallback_check.py`; nothing live reads it. The switch (`cagey_correction_config.json` `totals_line_fallback`) stays off; switching it on is Paul's decision.

## What was compared

Each match is fitted twice through the live cagey path (fit B, else fit A; today's corrections, D_pow2 for domestic leagues and D for UCL/UEL; observed-by-cutoff timing), once on Pinnacle's O/U 2.5 pair and once on another totals line only, with every other input identical and from the same capture. On each AH line Pinnacle quoted at odds above 1.20 and at most 2.00 (the cagey rule's window), both sides, the corrected no-loss probability (win, half win or push) and profit probability (win or half win) are scored against the result. Differences are "other line minus 2.5" in log loss per bet: above zero means the fallback forecasts worse. Matches played after 23 Nov 2026 are left out (they may form the next forward holdout); both locked holdouts end before the first capture.

## How many matches exist

- Closing observations: 609, 609 with Pinnacle. 494 have a main totals line other than 2.5; 116 of them also hold a complete alternate 2.5 pair in the same payload, and 58 of those the main AH line (needed for fit B): 10 matches, the last observation of each kept. These are the exact sample. All come from The Odds API era (6–8 Nov 2026): the closing collector asked for alternate totals only then.
- Run snapshots: none holds a 2.5 pair beside a non-2.5 main line, because until this change the capture kept only the 2.5 and 1.5 points. 65 matches hold both a 2.5 and a 1.5 pair from the same capture; they give the proxy check (1.5 is an alternate, not the main line, and always a half line).

## Results

### Exact: the 2.5 pair against Pinnacle's main totals line (closing observations)

10 matches, 93 bets (AH lines quoted by Pinnacle at odds above 1.20 and at most 2.00, both sides); kickoff weeks 2026-W45. Left out: no result 0, fit 2 5 unusable 0, fit other unusable 0, no bets 0.

Leagues: Premier League 3, La Liga 2, Super Lig 2, Ligue 1 1, Eredivisie 1, Bundesliga 1. Other line used: 2.75 (7), 2.25 (1), 3.25 (1), 3.0 (1).

| | No-loss | Profit |
|---|---|---|
| Log loss, fit on 2.5 | 0.6423 | 0.6522 |
| Log loss, fit on the other line | 0.6424 | 0.6523 |
| Other minus 2.5, weeks resampled | +0.0001 (one week only: no interval) | +0.0001 (one week only: no interval) |
| Other minus 2.5, matches resampled | +0.0001 (-0.0002 to +0.0004; 10 matches) | +0.0001 (-0.0001 to +0.0003; 10 matches) |
| Mean forecast / observed, 2.5 | 0.664 / 0.634 | 0.610 / 0.602 |
| Mean forecast / observed, other line | 0.664 / 0.634 | 0.610 / 0.602 |
| Calibration slope, 2.5 / other | 0.81 / 0.81 | 0.86 / 0.86 |
| Absolute probability difference: mean / median / 95th pct / max | 0.0001 / 0.0000 / 0.0008 / 0.0009 | 0.0001 / 0.0000 / 0.0007 / 0.0009 |
| Mean signed difference (other minus 2.5) | +0.0001 | +0.0001 |

Cagey score P(2+ goal margin), absolute difference: mean 0.0007, max 0.0014.

### Proxy: the 2.5 pair against the 1.5 pair from the same capture (run snapshots)

63 matches, 581 bets (AH lines quoted by Pinnacle at odds above 1.20 and at most 2.00, both sides); kickoff weeks 2026-W45, 2026-W47, 2026-W48. Left out: no result 2, fit 2 5 unusable 0, fit other unusable 0, no bets 0.

Leagues: UEFA Europa League 16, Super Lig 12, Eredivisie 8, Primeira Liga 8, La Liga 7, Premier League 4, Serie A 4, Ligue 1 4. Other line used: 1.5 (63).

| | No-loss | Profit |
|---|---|---|
| Log loss, fit on 2.5 | 0.6194 | 0.6522 |
| Log loss, fit on the other line | 0.6188 | 0.6516 |
| Other minus 2.5, weeks resampled | -0.0006 (-0.0007 to +0.0002; 3 weeks) | -0.0007 (-0.0008 to +0.0002; 3 weeks) |
| Other minus 2.5, matches resampled | -0.0006 (-0.0017 to +0.0004; 63 matches) | -0.0007 (-0.0018 to +0.0005; 63 matches) |
| Mean forecast / observed, 2.5 | 0.662 / 0.647 | 0.607 / 0.590 |
| Mean forecast / observed, other line | 0.663 / 0.647 | 0.607 / 0.590 |
| Calibration slope, 2.5 / other | 1.15 / 1.16 | 0.97 / 0.98 |
| Absolute probability difference: mean / median / 95th pct / max | 0.0014 / 0.0000 / 0.0086 / 0.0163 | 0.0013 / 0.0000 / 0.0085 / 0.0163 |
| Mean signed difference (other minus 2.5) | +0.0007 | +0.0005 |

Cagey score P(2+ goal margin), absolute difference: mean 0.0042, max 0.0153.

## Reading

In the exact sample (10 matches, 93 bets, 1 kickoff week) the two fits give no-loss probabilities that differ by 0.0001 on average and 0.0009 at most (profit: 0.0001 and 0.0009), and log loss differs by +0.0001 (no-loss) and +0.0001 (profit) per bet. With one kickoff week there is no week-resampled interval; the match-resampled one is shown as a stand-in and overstates the precision, because bets on one match, and matches on one weekend, are correlated. In the proxy sample (63 matches, 581 bets, 3 kickoff weeks) the two fits give no-loss probabilities that differ by 0.0014 on average and 0.0163 at most (profit: 0.0013 and 0.0163), and log loss differs by -0.0006 (no-loss) and -0.0007 (profit) per bet. With 3 weeks the week-resampled interval is crude (percentiles of very few resamples). The exact sample is the fallback as built (main line 2.25 to 3.25 against the 2.5 pair) but is far too small to judge forecast quality. The proxy is larger but tests a different line (the 1.5 alternate, always a half line), not the main-line fallback itself. Neither shows a difference in log loss or calibration that can be told apart from zero, and neither can rule one out; what both show is that the probabilities move very little when the totals input changes line. Main lines of 3.75 and above (the case that loses the cagey view today: 2.5 falls off Pinnacle's ladder of the main line plus or minus 1.0) are not in either sample: Pinnacle quotes no 2.5 pair for them, so the two fits cannot be compared on those matches.
