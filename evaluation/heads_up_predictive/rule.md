# Do Heads-up flags predict outcomes beyond the cagey probability? Rule

Version `heads-up-predictive-v1`. Paul, 15 Dec 2026. Evaluation only: nothing live reads this study, and no pick,
probability, rank, config or threshold changes. Fixed and committed before any flag was joined to a result. Known
beforehand: the number of graded picks, their overall result counts, how many lack a cagey view, and that only 4 picks
before 2 Dec carry a recorded Heads-up (it went live on 30 Nov 2026). Script: `scripts/heads_up_predictive.py`.

## Sample

- **Primary**: every graded pick in `performance/price_edge_v27/master_shortlist_picks.csv` with kickoff before
  2 Dec 2026 00:00 UTC: one pick per fixture, the newest pre-kickoff generation, as the weekly review grades it.
- **Pooled (sensitivity)**: primary plus the old master's graded picks (`master_shortlist_old_picks.csv`) on fixtures
  the primary sample doesn't hold. Totals and "12" picks are dropped, as they back no side. The old file carries no
  cagey probability, so both views are read from the run's own recorded decision rows (`raw/shortlist_history`) with
  `master_reconciliation.offer_row`.
- **Holdouts**: no harness, declaration or holdout score is run. The first forward holdout (domestic, 11 Oct to
  1 Dec 2026) overlaps these dates; Paul's request names these already graded live picks, and the weekly report
  already grades them. No result of a match kicking off from 2 Dec 2026 is read: such rows are dropped on load, and
  result columns are never loaded for the rows used to check the rebuild or to plan sample sizes.

## Outcome and baseline

- Outcome: no-loss (WON, HALF_WON or REFUNDED), as the weekly review. Home and away wins are graded the same way;
  they settle exactly as Asian handicap -0.5.
- Baseline: the pick's `cagey_no_loss_probability` at selection. Where the cagey view is missing, Pinnacle's
  margin-free no-loss stands in, as in the weekly review. Sensitivity: picks with a cagey view only.

## Flags

Rebuilt for every pick with the live code (`master_heads_up.record` and `assess`, current thresholds) at the pick's own
run clock, so nothing is re-defined:

- **Price movement**: the archived forecast snapshots generated and captured before the clock.
- **Rest / congestion**: ESPN past matches from the run's own research evidence. Upcoming European and cup matches
  were not archived before 30 Nov, so they come from the dates and competitions (never scores) in later archived
  evidence, for matches after the clock. A team whose later evidence doesn't reach 4 days past kickoff is "fetch
  failed", as live. One component: against when either fact is against and neither is for; for in the mirror case.
- **Table stakes**: the season table from results before the clock (football-data.co.uk files).
- **Research gap**: the pick's recorded gap (research minus cagey no-loss, 8 points), under the research model live at
  the time (C6; CE3n for UCL/UEL).
- **Absences**: FotMob pre-kickoff captures. None exists before December, so this is expected to be untestable; history
  captured after kickoff is not used.
- **Verdict**: red, green, mixed or none from those facts. FotMob facts (from 7 Dec) are not part of this study.

A pick whose input is missing is left out of that component, and counted. The rebuild is checked against the flags
recorded live on every pick that has them (30 Nov to 14 Dec), without results.

## Model and tests

- Logistic regression: no-loss ~ intercept + slope x cagey logit + flag. Firth's penalty, because groups are small;
  95% profile-likelihood intervals; effects also as points of no-loss at the sample's own probabilities.
- **Primary, one test per component**: the signed flag (+1 for, 0 neither, -1 against), expected positive if the flags
  mean what they say. Tests: price movement, rest / congestion, table stakes, absences, research gap, verdict (green +1,
  red -1, mixed and none 0). Bonferroni over the components that can be tested.
- Beside it, never deciding: "against vs the rest" and "for vs the rest" each alone; the same with the cagey logit as a
  fixed offset; price movement and research gap as continuous values; delivered minus predicted no-loss per group with
  the 95% range expected if the cagey probability were right; the AH-labelled, cagey-view-only and pooled samples.
- Verdict per component: **predictive** (Bonferroni interval clear of zero), **suggestive** (only the 95% interval is),
  **not distinguishable from zero**, or **untestable** (fewer than 10 flagged picks, or no input).

## Power

For each component: the smallest effect the sample detects with 80% power (two-sided 5%), from the fitted design's
information, and the graded picks needed for effects of 5, 8 and 10 points of no-loss on a flagged pick. A component
with too few flags uses the flag rates recorded live from 30 Nov to 14 Dec 2026 (flags only). Picks are turned into
weeks at the current pace of graded fixtures.

No rule, role or declaration follows from this study. Any use of a flag is Paul's decision, through the release gate.
