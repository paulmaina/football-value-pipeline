# Line-ceiling study: method (fixed 7 Dec 2026, before any result was read)

Phase 11 step 4 (docs/plan.md; Decisions, "Line-ceiling study (7 Dec 2026)"). Evaluation only: nothing live reads it
and no rule changes from it.

**Question.** In lopsided matches where the underdog plus-line the models prefer is at or past the end of Pinnacle's
ladder, or below the 1.20 odds floor, does the favourite at AH −1, −1.25 or −1.5 win more often than Pinnacle's
margin-free price implies?

This file was committed before the study script existed or any outcome was joined to these bets. The script
(`scripts/line_ceiling_study.py`) implements exactly what is written here; anything changed after results were read
would be listed under "Changes after results" at the end of the report, with the reason.

## Common definitions

- **Settlement.** Asian handicap rules (`asian_handicap.settlement`): a quarter line is two half-stakes on its
  neighbouring lines; a whole line can push.
- **Effective hit rate.** Over all half-stakes of the bets in a cell: winning half-stakes / (winning + losing
  half-stakes); pushed half-stakes are left out. A bet at decimal odds o breaks even exactly when this share equals
  1/o, whatever the line (whole, half or quarter), so it is the rate to compare with a price.
- **Margin-free implied rate.** For each bet, 1/fair odds, where the fair odds come from its own two-way pair (the
  favourite at −x and the underdog at +x, same snapshot or same file row) with the margin removed proportionally
  (each side's 1/odds divided by their sum). The cell's implied rate is the mean of 1/fair weighted like the hit rate
  (by the bet's non-pushed half-stakes). If the margin-free price is right, hit rate minus implied rate is zero on
  average.
- **Flat return at the quoted price.** Unit stake per bet, settled at the quoted price; mean per bet. The return at the
  margin-free price is reported beside it (zero on average if that price is right).
- **Models' own probability.** For the same bet: the model's chance of profit (win plus half win) and chance of no loss
  (win, half win or push) against the observed rates. Hit rate, return and the model gaps are all per bet.
- **Intervals.** 95%, whole kickoff weeks (ISO week of the kickoff, UTC) resampled with replacement, 2,000 samples,
  seed 136 (the harness's master backtest seed); the statistic is recomputed on each resample from the pooled bets.
  An interval entirely above zero reads "favourite better than the price", entirely below "worse", otherwise "no
  measurable difference". Cells with fewer than 30 bets or 4 weeks are shown but read "too few".
- **Leagues and locks.** No holdout is read: football-data rows of Eredivisie, Primeira Liga and Süper Lig from
  16 Jan 2026 to 10 Oct 2026 (the locked holdout) and every football-data row from 11 Oct 2026 (the forward holdouts)
  are left out of (b). Set (a) is the live record the weekly review already grades (runs since November), as the
  phase's instruction asks; it scores no candidate and no harness run is made.

## (a) Saved live snapshots since November (Pinnacle's ladder)

- **Source.** Each forecast run's recorded decision rows (`football_output_v2/raw/shortlist_history/
  conservative_decisions_<stamp>.csv.gz`), runs generated from 1 Nov 2026 00:00 UTC, every league in the run
  (the eight domestic leagues and UCL/UEL; reported also by scope). These rows hold every Asian handicap line Pinnacle
  quoted for the fixture at that run, both sides, with the live cagey tier's probabilities (`cagey_p_*`,
  `cagey_no_loss_probability`) and research's (`research_p_*`) for each line. Rows without a Pinnacle price are
  ignored.
- **Snapshot per fixture.** The newest run generated at least 20 minutes before kickoff (the weekly review's lead,
  `price_edge_tracking.MIN_LEAD_MINUTES`) in which the fixture has a quoted pair at any of −1, −1.25 or −1.5 for the
  favourite. One snapshot per fixture.
- **Favourite.** The side giving goals on the main line, the quoted pair (same line, opposite sides) whose two prices
  are closest to each other. A fixture whose main line is level (0) has no favourite and is left out.
- **Lopsided.** The favourite's main line is −0.75 or bigger.
- **Ceiling condition (the study set).** No underdog plus-line is open to the master as a safe pick: no quoted
  underdog line with a positive handicap has the cagey tier's no-loss probability at least 0.75 (the master's safe bar)
  and a price above 1.20 and at most 2.00 (the live odds window). Then every underdog plus-line the cagey tier
  rates safe is either priced at or below 1.20 or not on Pinnacle's ladder at all. If the cagey view is missing
  for every underdog line of the fixture, the fixture is left out (counted).
- **Comparison set.** Lopsided fixtures where the ceiling condition does not hold (a safe underdog plus-line was open),
  reported with the same measures, so the study set can be read against it.
- **Bets.** The favourite at −1, −1.25 and −1.5, each where its pair is quoted in the snapshot: three cells by line
  and one pooled cell (a fixture contributes up to three bets to the pooled cell; the week resampling keeps them
  together).
- **Outcome.** The verified final result (`football_output_v2/performance/verified_results.json` through
  `price_edge_tracking.verified_final`, the weekly review's matching); fixtures without one are left out (counted).
- **Model probabilities.** Cagey: `cagey_p_win + cagey_p_half_win` (profit) and that plus `cagey_p_push` (no loss).
  Research: the same from `research_p_*`. Missing values leave the bet out of that model's comparison only.

## (b) football-data proxy: main AH line −1.5 or bigger

- **Source.** football-data.co.uk files of the eight domestic leagues in `.football_cache/` and
  `.football_cache/domestic_backfill/` from 2019/20 (the first season with closing Asian handicap columns), minus the
  locked rows above; duplicates (the same match in both folders) counted once.
- **Bet.** Matches whose closing main line `AHCh` (the home side's handicap) is −1.5 or bigger for either side
  (`AHCh` ≤ −1.5: home favourite; `AHCh` ≥ +1.5: away favourite). The favourite is settled at that line from the full
  time score (`FTHG`, `FTAG`).
- **Prices.** Pinnacle closing `PCAHH`/`PCAHA` where both exist. Where Pinnacle's closing pair is missing on a match
  after 15 Jan 2026 (Pinnacle prices end in the files then), Bet365 closing `B365CAHH`/`B365CAHA`, margin removed the
  same way; those bets are reported as their own price source, as bets are placed at Pinnacle only. Rows with neither
  pair are left out (counted).
- **Cells.** By line: −1.5, −1.75, −2, −2.25, and −2.5 or bigger pooled; one pooled cell; by price source.
- **Model probabilities.** From the locked master backtest (`evaluation_harness.master_league`, research C6 and cagey
  D; development, validation and retrospective periods only, so no holdout), whose offers use the pre-closing line
  `AHh` and Pinnacle's pre-closing price. A bet gets the models' chance of profit and of no loss only when that match's
  favourite offer in the harness is the same line and side as the closing bet (`AHh` equal to `AHCh`); the count of
  bets with a model view is reported. The harness gives chance of profit and of no loss directly
  (`research_profit_probability`, `research_no_loss_probability`, `cagey_profit_probability`,
  `cagey_no_loss_probability`).

## What is reported

For each cell: bets, kickoff weeks, effective hit rate, margin-free implied rate, hit minus implied (95%), flat return at
the quoted price (95%) and at the margin-free price, average quoted odds, and for each model with a view: bets,
predicted against observed chance of profit and of no loss, observed minus predicted (95%). Counts of fixtures left out
at each filter. No rule changes from this step: the report ends at a STOP for Paul.
