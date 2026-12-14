# What should research be allowed to fill in the master?

Evaluation only (Paul, 14 Dec 2026): nothing live changes and the choice of fill policy is Paul's. Written by `scripts/research_fill_policy.py`. A research fill is a master pick nominated by the value (research) list and not by the cagey tier; the master ranks every pick by the market (cagey) view only. Every graded figure is for kickoffs before 2 Dec 2026, so forward holdout 2 and the cagey refit holdout stay unread. Intervals: 95%, whole kickoff weeks resampled (2,000 draws); for differences a pick-level interval (picks independent) is given beside it. **Graded picks before 2 Dec 2026 fall in few kickoff weeks** (section 1: 3, section 2: 4), so the week-resampled intervals rest on few blocks and are unreliable (too narrow or lopsided); read the pick-level intervals and the power figures. Returns are flat stake at the recorded Pinnacle price.

## 1. Graded live-master picks by source

`football_output_v2/performance/price_edge_v27/master_shortlist_picks.csv` (the weekly review's graded master picks, rule v4 in every era; sha256 ecd22dcba55a), kickoff before 2026-12-02. Before 14 Dec 2026 the master also picked home win, away win, 1X and X2; the second table is Asian handicap picks only.

### all markets

| | Graded picks | No-loss hit rate % | Predicted % (research / cagey) | Delivered minus predicted, points (research / cagey) | Return per bet % | Average odds |
|---|---|---|---|---|---|---|
| all | 138 | 75.4 (66.7 to 100.0) | 72.3 (64.1 to 80.7) / 77.5 (71.5 to 80.8) | +3.0 (+2.2 to +19.3) / -1.0 (-13.6 to +19.2) | -1.0 (-3.4 to +30.7) | 1.38 |
| cagey tier | 93 | 76.3 (57.9 to 100.0) | 76.9 (72.4 to 80.7) / 77.9 (71.5 to 80.8) | -0.6 (-14.5 to +19.3) / -1.6 (-13.6 to +19.2) | -3.3 (-16.8 to +30.7) | 1.35 |
| research fill | 45 | 73.3 (72.4 to 75.0) | 62.9 (58.7 to 70.4) / 72.9 | +10.4 (+4.6 to +13.7) / +4.9 | +3.7 (+0.5 to +5.4) | 1.45 |

Research fill minus cagey tier, no-loss hit rate: -3.0 (-7.5 to +14.5) points; return per bet +6.9 (-2.0 to +22.2). Smallest difference in hit rate detectable with 80% power: 21.9 points (the larger of 15.4 week-resampled and 21.9 pick-level binomial). Graded research fills needed for 80% power: 866 for a 5-point difference, 217 for 10 points.

Picks by master step and source: fill: cagey tier 10, research fill 36; safe: cagey tier 83, research fill 9.

### Asian handicap only

| | Graded picks | No-loss hit rate % | Predicted % (research / cagey) | Delivered minus predicted, points (research / cagey) | Return per bet % | Average odds |
|---|---|---|---|---|---|---|
| all | 100 | 78.0 (60.0 to 100.0) | 76.8 (71.1 to 80.7) / 77.8 (71.9 to 80.8) | +1.2 (-11.1 to +19.3) / +0.7 (-10.8 to +19.2) | -0.4 (-11.7 to +30.7) | 1.36 |
| cagey tier | 89 | 78.7 (61.1 to 100.0) | 77.2 (73.6 to 80.7) / 78.3 (71.9 to 80.8) | +1.4 (-12.5 to +19.3) / +0.3 (-10.8 to +19.2) | -0.4 (-12.2 to +30.7) | 1.35 |
| research fill | 11 | 72.7 (50.0 to 77.8) | 73.2 (48.3 to 78.7) / 72.9 | -0.4 (-0.9 to +1.7) / +4.9 | -0.8 (-7.0 to +0.6) | 1.48 |

Research fill minus cagey tier, no-loss hit rate: -5.9 (-26.7 to -3.8) points; return per bet -0.5 (-12.0 to +5.2). Smallest difference in hit rate detectable with 80% power: 37.1 points (the larger of 20.3 week-resampled and 37.1 pick-level binomial). Graded research fills needed for 80% power: 606 for a 5-point difference, 152 for 10 points.

Picks by master step and source: fill: cagey tier 6, research fill 11; safe: cagey tier 83.

## 2. Five fill policies on every archived run under today's rules

83 archived v28 runs (2026-11-03 to 2026-12-14), each rebuilt from its own forecasts at its own clock under today's value rule, cagey tier rule, quote timing rule and Asian-handicap-only markets (`no-loss-market-reference-120-200-v6`, AH only, `observed-by-cutoff-v2`, `local-research-no-loss-120-200-v1`), then the AH-only master under each policy. Research and the cagey correction are as each run made them (C6 before 8 Dec 2026, C6S2 after). Policies (b)-(d) keep a value-only nomination as a master candidate only when the market no-loss on that same line, as the master ranks it (the cagey tier's, or Pinnacle's margin-free where the cagey correction has no view on the line), is at least the threshold; one threshold for every league.

### Picks (every run, no results needed)

| Policy | Picks | Picks per run | Runs short of 15 | Research-filled slots | Per run | Runs differing from (a) |
|---|---|---|---|---|---|---|
| (a) research fills as now | 816 | 9.83 | 49 | 76 | 0.92 | 0 |
| (b) cagey no-loss >= 0.75 | 780 | 9.40 | 49 | 21 | 0.25 | 24 |
| (c) cagey no-loss >= 0.80 | 778 | 9.37 | 49 | 6 | 0.07 | 35 |
| (d) cagey no-loss >= 0.85 | 778 | 9.37 | 49 | 0 | 0.00 | 38 |
| (e) no research fills | 778 | 9.37 | 49 | 0 | 0.00 | 38 |

### Graded (kickoff before 2026-12-02; graded 2026-12-14)

| | Graded picks | No-loss hit rate % | Predicted % (research / cagey) | Delivered minus predicted, points (research / cagey) | Return per bet % | Average odds |
|---|---|---|---|---|---|---|
| (a) research fills as now | 188 | 81.9 (76.5 to 86.7) | 75.9 (68.2 to 79.0) / 77.8 (71.2 to 79.9) | +6.0 (+4.5 to +9.3) / +4.9 (+3.0 to +9.4) | +4.9 (+1.5 to +16.7) | 1.38 |
| (a) research fills as now: research fills | 19 | 68.4 (60.0 to 100.0) | 70.9 (64.3 to 82.1) / 76.7 (74.2 to 79.0) | -2.5 (-13.8 to +19.5) / -4.0 (-22.7 to +25.8) | +2.3 (-13.9 to +27.5) | 1.58 |
| (b) cagey no-loss >= 0.75 | 181 | 82.3 (75.8 to 87.8) | 76.6 (71.3 to 79.0) / 77.9 (71.7 to 80.1) | +5.7 (+2.8 to +8.8) / +4.4 (+2.0 to +8.1) | +4.2 (+2.3 to +10.3) | 1.36 |
| (b) cagey no-loss >= 0.75: research fills | 7 | 71.4 (50.0 to 100.0) | 82.0 (80.2 to 86.9) / 79.1 (75.9 to 80.5) | -10.6 (-33.3 to +13.1) / -7.6 (-30.5 to +24.1) | -9.1 (-50.0 to +42.0) | 1.33 |
| (c) cagey no-loss >= 0.80 | 180 | 82.8 (75.8 to 89.0) | 76.6 (71.3 to 79.0) / 77.9 (71.7 to 80.1) | +6.2 (+2.8 to +10.1) / +4.9 (+2.0 to +8.9) | +4.7 (+2.4 to +11.2) | 1.35 |
| (c) cagey no-loss >= 0.80: research fills | 2 | 50.0 (0.0 to 100.0) | 79.5 (74.6 to 84.4) / 80.5 (80.1 to 80.9) | -29.5 (-84.4 to +25.4) / -30.5 (-80.9 to +19.9) | -39.0 (-100.0 to +22.0) | 1.27 |
| (d) cagey no-loss >= 0.85 | 180 | 82.8 (75.8 to 89.0) | 76.6 (71.3 to 78.9) / 77.9 (71.7 to 80.1) | +6.2 (+2.8 to +10.1) / +4.9 (+2.0 to +8.9) | +4.9 (+2.4 to +11.5) | 1.35 |
| (d) cagey no-loss >= 0.85: research fills | 0 | | | | | |
| (e) no research fills | 180 | 82.8 (75.8 to 89.0) | 76.6 (71.3 to 78.9) / 77.9 (71.7 to 80.1) | +6.2 (+2.8 to +10.1) / +4.9 (+2.0 to +8.9) | +4.9 (+2.4 to +11.5) | 1.35 |
| (e) no research fills: research fills | 0 | | | | | |

A policy moves the master only through the graded picks it changes: the research fills it drops and the picks that take their slots (a slot no other nomination can fill stays empty, so a short list gets shorter). The policies' power is the comparison of those picks.

| Policy minus (a) | Master hit rate, points | Master return per bet, points | Graded picks dropped (research fills) / added | Hit rate dropped / added | Added minus dropped, points (pick-level) | Smallest detectable (80% power) |
|---|---|---|---|---|---|---|
| (b) cagey no-loss >= 0.75 | +0.4 (-1.2 to +1.2) | -0.7 (-7.3 to +1.4) | 12 (12) / 5 | 66.7% / 60.0% | -6.7 (-62.2 to +48.8) | 71.3 points |
| (c) cagey no-loss >= 0.80 | +0.9 (-1.2 to +2.4) | -0.2 (-7.1 to +2.6) | 17 (17) / 9 | 70.6% / 77.8% | +7.2 (-29.3 to +43.6) | 51.2 points |
| (d) cagey no-loss >= 0.85 | +0.9 (-1.2 to +2.4) | -0.0 (-7.1 to +3.0) | 19 (18) / 11 | 68.4% / 72.7% | +4.3 (-30.7 to +39.3) | 48.6 points |
| (e) no research fills | +0.9 (-1.2 to +2.4) | -0.0 (-7.1 to +3.0) | 19 (18) / 11 | 68.4% / 72.7% | +4.3 (-30.7 to +39.3) | 48.6 points |

Under (a), 19 graded research fills; research fill minus cagey tier hit rate -15.0 (-25.3 to +18.3); pick-level -37.2 to +7.2 points, smallest detectable with 80% power 29.7 points (the larger of 29.7 week-resampled and 26.1 pick-level binomial). Graded research fills needed for 80% power: 669 for 5 points, 168 for 10 points.

## 3. Can the sample separate the policies?

**No. The sample cannot separate the five policies, so this report makes no recommendation.**

- **What a policy changes is small.** A policy acts only on research fills: it drops them, and their slots go to other nominations or stay empty (a reshuffle can occasionally move one other pick). On graded matches before 2 Dec 2026, (e) drops 19 graded picks (18 research fills) and adds 11; (b) drops 12 and adds 5. The master's hit rate moves by +0.4 to +0.9 points, with intervals spanning zero. Its return moves by −0.7 to 0.0 points, also spanning zero.
- **The picks that differ are too few to compare.** Added minus dropped runs from −6.7 points for (b) to +7.2 for (c), with pick-level intervals 70 to 110 points wide. With 80% power, only a difference of 49 to 71 points could be detected. The real difference between two sensible fill rules is a few points.
- **Research fills against cagey picks, under (a):** 19 graded fills hit 68.4% against 83.4% for the cagey picks, −15.0 points (pick-level −37.2 to +7.2). The smallest difference detectable with 80% power is 29.7 points. The recorded live master gives the same answer from other data: 45 graded research fills, −3.0 points against the cagey tier, detectable 21.9; Asian handicap only, 11 fills, −5.9, detectable 37.1.
- **How much data would settle it:** about **170 graded research fills to detect a 10-point difference, and about 670 for 5 points**, at 80% power (5% two-sided). Today's Asian-handicap-only master produces about 5 graded research fills a week (19 across the 4 kickoff weeks graded here). That is roughly 8 months for 10 points and 2½ years for 5 points. The Championship may add some fills, but not enough to change the order of magnitude. Any policy other than (a) slows this further, because it makes fewer research fills.
- **The weeks are few.** The graded kickoffs fall in 4 weeks (3 for the recorded live master), so the week-resampled intervals rest on 3 or 4 blocks. The tables give pick-level intervals beside them, and power uses the larger of the two.
- **How the thresholds were read.** Policies (b)–(d) apply the threshold to the market no-loss probability the master ranks by, on the same line. That is the cagey tier's view where the correction has one, and Pinnacle's margin-free price where it has none. Most research fills (36 of the 45 recorded) had no cagey view, so reading "the cagey tier's market no-loss" strictly would drop nearly all of them and make (b)–(d) almost the same as (e). (d) and (e) are already identical in this sample: no research fill has a market no-loss of 0.85 or more.
- **Nothing here rests on a holdout.** Kickoffs from 2 Dec 2026 (forward holdout 2 and the cagey refit holdout) were not graded or read.

The choice of fill policy is Paul's. The figures above say only that the data cannot yet show that any of them is better or worse than research fills as now.

## 4. The Championship

Every policy is one threshold for all leagues. The Championship has no graded history: it joined the lists on 14 Dec 2026 (Part 1), and every graded figure here is for kickoffs before 2 Dec 2026, so 0 of the graded picks are Championship picks. Its research calibration on quoted main lines is weaker than the eight leagues' (PR #325: slope 0.21 against 0.39); whether its research fills do worse than its cagey picks cannot be judged until it has graded picks. A policy here would apply to it unchanged.

