# D_pow2's rollback trigger: does it fire by chance? (rule)

Fixed on 22 Dec 2026 before any figure below was computed. Evaluation only.

**Question (Paul, 22 Dec 2026).** The weekly report says ROLLBACK TRIGGERED for the domestic cagey correction D_pow2. The
trigger is recomputed at every report. Is a firing within six weeks good evidence that D_pow2 is worse than D, or does
checking so often make it likely by chance?

**Matches.** Development (1 Aug 2022 to 30 Jun 2025) and validation (1 Jul 2025 to 15 Jan 2026) only: the eight leagues of
`evaluation_harness_config.json`, football-data.co.uk, priced by Pinnacle's pre-match quotes. Nothing from 16 Jan 2026 on is
loaded, so no locked match (any holdout) is read. Both corrections were fitted on matches to June 2025, so development is
in-sample for both and validation is not.

**Figures**

1. D_pow2 minus D log loss on AH all lines (the harness's 17 lines, -2 to +2; one mean per match), per period, whole weeks
   resampled (`evaluation_harness.paired`). Below zero: D_pow2 is better. Checked against `evaluation/cagey_dpow2/summary.json`.
2. Lost bets per 100 on the safest line. Per match and correction: the Asian handicap line within one goal of the main line, at
   odds above 1.20 and at most 1.50, with the highest no-loss chance under that correction, taken only at 0.75 or more. The
   main line is at its real price, the others at the uncorrected market grid's fair odds with live Pinnacle's margins
   (`master_ratio_ladder_backtest.LIVE_MARGINS`), so both corrections see the same prices. A bet is lost when its net return
   is below zero. Equal no-loss: the higher price.
3. How often the current trigger fires within six weeks. One run is six weeks drawn at random, whole, from the matches above.
   After every match day the trigger is computed exactly as live (`research_monitoring._trigger`: at least 150 matches and 3
   weeks, 2,000 resamples of whole weeks, seed 136, lower end above zero). It counts as fired if it fires on any day. 20,000 runs:
   - **equal**: each match's difference minus the overall mean, so neither correction is better;
   - **past advantage**: the differences as they were.

**The figures support Paul's expectation when all of these hold.** Otherwise the work stops and nothing in the trigger changes.

- Figure 1 is below zero in both periods.
- Figure 2 is not clearly worse for D_pow2 in either period (its 95% interval is not entirely above zero).
- Figure 3 is within 5 points of what he expects: 12% to 22% when equal (expected 17%), and 4% to 14% with the past advantage
  (expected 9%).

**Also reported, not deciding**

- Figure 3 on the lines the live check scores: every line within one goal of the main line, both sides.
- Figure 3 on real runs of six consecutive weeks instead of random ones.
- The proposed single review (first report with at least 600 matches and 12 weeks; roll back if the interval is entirely above
  zero): how often it would roll back when the two are equal, with the past advantage, and when D_pow2 really is worse.
