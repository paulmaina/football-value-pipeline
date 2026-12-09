# Cagey correction drift check: rule

Version `cagey-drift-check-v1`. Fixed on 9 Dec 2026, before any figure of this check was computed, and committed
and pushed before the script ran. Evaluation only: no refit, no candidate, no holdout read, nothing live changes.
The script is `scripts/cagey_drift_check.py`; its output is `report.md` and `results.json` in this folder.

## Question

Is the live cagey correction mis-calibrated on matches played after its fit window? The correction's two models
were fitted on matches up to 1 Jun 2025 (everything before 1 Jul 2025):

- domestic leagues: **D_pow2**, `cagey-correction-through-2425-power-1x2-v1`, on the power-method grid, live since
  17 Nov 2026. The verdict is about this correction.
- UCL and UEL: **D**, `cagey-correction-through-2425-v1`, on the proportional grid. Reported as a separate
  diagnostic only.

D is also reported beside D_pow2 for domestic matches, as context. Domestic matches were priced by D until 17 Nov 2026.

"Uncorrected" is the grid each correction corrects: the power grid for D_pow2, the proportional grid for D, each
fitted to the same 1X2, O/U 2.5 and main AH quotes with the margin removed by that correction's method. "Corrected"
is the final grid (for D_pow2, after its 1X2 step), as `evaluation_harness.cagey_matrix` and
`price_edge_cagey_shortlist.corrected_context` build it.

## Matches never read

- The locked holdout: Eredivisie, Primeira Liga and Süper Lig, 16 Jan to 10 Oct 2026.
- Forward holdout 2: domestic matches kicking off from 2 Dec 2026 00:00 UTC.
- The cagey refit's forward holdout, reserved today (`docs/plan.md`, Decisions; ledger
  `evaluation/cagey_refit_forward_holdout_ledger.json`): domestic matches kicking off from 10 Dec 2026 00:00 UTC,
  priced from live Pinnacle.
- The European holdout (UCL, 21 Jan 2025 to 12 Oct 2026). No window below reaches it.

The script drops these rows before it uses any price or result, and stops if one gets through.

## Windows

All three windows come after the fit window. Domestic means the eight leagues.

1. **Window 1, Pinnacle (historical):** domestic matches dated 1 Jul 2025 to 15 Jan 2026, the last date with
   Pinnacle prices in the football-data.co.uk files. Inputs are Pinnacle's closing 1X2, O/U 2.5 and main AH prices
   (`PSCH/PSCD/PSCA`, `PC>2.5/PC<2.5`, `AHCh/PCAHH/PCAHA`), the price type the correction was fitted on. A match is
   kept when those prices pass the training filter (`market_implied_calibration.drop_reason`) and both grids fit.
2. **Window 2, Bet365 stand-in (the softer check):** domestic matches dated 16 Jan to 10 Oct 2026. In practice that
   is the five big leagues: the other three are the locked holdout. Inputs are Bet365's closing prices
   (`B365CH/B365CD/B365CA`, `B365C>2.5/B365C<2.5`, `AHCh/B365CAHH/B365CAHA`) with the margin removed by each
   correction's method, mapped onto Pinnacle's columns exactly as the Phase 3d refit study mapped its training rows.
   This window is reported separately, as the softer check.
3. **Window 3, live correction monitoring:** fixtures in the live correction-monitoring archive
   (`cagey-correction-monitoring-v1`) from its start on 3 Nov 2026. Each fixture uses its first eligible pre-kickoff
   capture, chosen as the weekly review chooses it (`price_edge_tracking.first_monitoring_records`): a usable fit,
   captured at least 20 minutes before kickoff, with inputs observed before the run.
   - Domestic: kickoff 3 Nov to 1 Dec 2026 inclusive. The request said to 9 Dec, but domestic matches from 2 Dec are
     forward holdout 2, which is never read, so the window ends on 1 Dec.
   - UCL/UEL diagnostic: kickoff 3 Nov to 9 Dec 2026 inclusive. These competitions are not in forward holdout 2 or the
     cagey refit holdout, and the European holdout ended on 12 Oct 2026.
   - Results come from the verified results already stored (`performance/verified_results.json`, Süper Lig records
     only with their retained evidence), matched as the weekly review matches them; nothing is fetched. A fixture
     with no verified result is left out and counted.
   - Both corrections are rebuilt from the capture's frozen Pinnacle quotes at its run clock, with the run's own
     quote-timing rule and totals-line switch (as `research_monitoring.cagey_contexts` does). Runs before
     17 Nov 2026 recorded no D_pow2 settings, so D_pow2 is rebuilt there with today's `cagey_corrections` entry
     (same model file). As a check, the rebuilt corrected P(margin 2+) of the correction the run actually used must
     equal the recorded `corrected_p2` within 1e-9. A fixture that fails the check is dropped and counted.
   - Where D_pow2's power fit fails its check, the live run priced the fixture with D. Such a fixture has no D_pow2
     view and is counted.

## Metrics (per window, per correction)

Gameweek means the ISO week of the kickoff date. Every interval is a 95% interval from 2,000 resamples of whole
gameweeks (`ah_close_backtest.block_bootstrap`, seed 0). For a slope, each resample refits the slope.

1. **Tail rates by quintile:** actual, corrected and uncorrected P(|margin| >= 2) and P(|margin| >= 3) in the fixed
   training quintiles of the corrected 2+ score. The boundaries are stored with each model (`*.quintiles.json`).
   Each quintile and the pooled figure give the actual rate (with interval), the mean corrected and the mean
   uncorrected figure, and actual minus corrected in points (with interval).
2. **Paired log-loss gain**, for 2+ and for 3+: uncorrected log loss minus corrected log loss, per fixture, then the
   mean with interval. Positive means the correction helps; this is "corrected minus uncorrected" as a gain, the sign
   the live monitoring uses.
3. **Calibration of the corrected 2+ probability:**
   - Slope: b in logit P(2+) = a + b logit(p), from `evaluation_harness.calibration_slope`. b > 1 means too flat,
     b < 1 too sharp.
   - Level: the actual 2+ rate minus the mean corrected P(2+), in points. This is the pooled figure of metric 1.
4. **Fair-price settlement, AH +1 to +2:** lines +1, +1.25, +1.5, +1.75 and +2, both sides, each settled at its own
   fair price (no margin) under the corrected grid and under the uncorrected grid. The figure is the mean return per
   bet, pooled over lines and sides, with each fixture's bets kept in its gameweek, plus per line. A calibrated price
   returns about 0. This is a calibration diagnostic, not a bookmaker return.
5. **Cagey no-loss calibration on cagey-tier-style offers, by line family.**
   - Offers are the cagey tier's markets (home win, away win, Double Chance 1X and X2, Asian handicap) with a price in
     the live odds window (1.20, 2.00].
   - The event is "the bet does not lose" (win, half win or push). The forecast is the no-loss probability under the
     corrected grid; the uncorrected grid's figure is reported beside it.
   - Families follow `research_no_loss_calibration.family`: `win`, `dc`, `ah_plus` (AH line above 0) and
     `ah_zero_minus` (AH 0 and minus lines).
   - Per family: offers, fixtures, mean forecast, observed rate, level (observed minus forecast, points, with
     interval) and slope (with interval).
   - Windows 1 and 2: the files quote only the main AH line, so offers are rule `cagey-events-v1`'s ladder.
     - Every AH line from -3 to +3 in quarters, both sides, except -0.5 and +0.5, which are priced as the win and
       double-chance bets on that side.
     - The main line takes the quoted price. In window 2 that price is made Pinnacle-like: Bet365 with the margin
       removed, plus Pinnacle's average main-line AH margin from the rule.
     - Every other offer takes the proportional grid's fair price divided by 1 plus that margin.
     - These prices only decide which offers fall in the odds window.
   - Window 3: the real Pinnacle offers frozen in the run (`evaluation_harness.scoped_offers`: stamped within 24 hours
     before kickoff and no later than the run).

## Verdict (fixed now)

A window **qualifies** when, for D_pow2 on its domestic matches, both of these hold:

- (i) actual P(2+) pooled over all quintiles is below the mean corrected P(2+), with the 95% interval of actual minus
  corrected entirely below zero; and
- (ii) the paired 2+ log-loss gain (uncorrected minus corrected, metric 2) is not positive: its point estimate is at
  most zero.

**DRIFT** when window 1 qualifies and at least one of windows 2 and 3 qualifies. Otherwise **NO CLEAR DRIFT**.

Every other figure is context and cannot change the verdict: 3+ figures, slopes, settlement, offer calibration, D
beside D_pow2, and the UCL/UEL diagnostic. There is no minimum sample size; a small window simply has wide intervals.

## After the verdict

STOP. If the verdict is DRIFT, Paul decides whether to plan a refit. A refit would be built without reading the
cagey refit forward holdout, and declared before that holdout is scored. If the verdict is NO CLEAR DRIFT, nothing
follows.
