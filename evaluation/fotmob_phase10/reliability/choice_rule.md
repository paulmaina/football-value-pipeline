# Phase 10 step 6: Heads-up reliability test and roles (choice rule)

Committed and pushed before any figure of this step is computed or read (docs/plan.md, Phase 10 step 6). Nothing
live changes. A fact gets a say in selection only if Paul approves a role after this step (STOP).

## Picks

- The locked offline master backtest that the 28 Nov 2026 comparison and Phase 11 step 2 used:
  `evaluation_harness.master_league` with `master_attach_c6` and `master_frame(fixtures, 'C6', 'fill_current')`.
  - research view C6, cagey view D, both lists' nominations per gameweek;
  - today's master (`master-new-fill-rule-v4`, 15 picks a gameweek, each gameweek selected on its own matches);
  - holdouts never read.
- Three pick lists from the same rows:
  - the value shortlist (`in_value_shortlist`);
  - the cagey tier (`in_cagey_tier`);
  - the master (`new_master_decision` SHORTLISTED).
- Periods, as the harness labels them:
  - development: matches before 1 Jul 2025; FotMob facts exist from 1 Aug 2023, the store's first season;
  - validation: 1 Jul 2025 to 15 Jan 2026;
  - retrospective (from 16 Jan 2026, holdout matches excluded): reported for information only, never decides.
- Rows without FotMob facts (before 1 Aug 2023, a stale side, an unmapped team) are in no fact's group.
- Caveat: the files quote home win, away win and the main AH line only. The live ladder's alternate lines and 1X/X2
  are not in this backtest (Phase 11 step 2's caveat), so the roles' figures are on main lines only.

## Facts as of the cutoff

- Cutoff: the start of the match day (`research_xg.cutoff`), as the thresholds and step 4 take it.
- Seven FotMob facts, each from `master_heads_up.fotmob_facts` with the config's `fotmob_facts` thresholds (fixed in
  step 5 from feature distributions only): `xi_value`, `squad_gap`, `travel`, `xg_form`, `second_half`, `referee`,
  `dominance`. Inputs:
  - `FotmobFeaturesV2.match` at the cutoff, over the export with the European holdout's matches removed;
  - the referee: the one the store names for the match. Live, a referee is only known from a pre-kickoff capture,
    so the backtest knows more referees than the live run does.
- Not testable here, so not tested:
  - weather (the stored blocks are the conditions at the match, step 2);
  - absences (no historical pre-kickoff captures);
  - price movement (no archived snapshots before Nov 2026);
  - rest and congestion (the live facts come from ESPN fixture lists, which are not archived);
  - stakes and the research gap (they are not FotMob facts and keep the weekly review's own bar).

## Reliability test (per fact, per direction, per list)

- A pick's own probability is its list's no-loss probability for the bet:
  - value shortlist: the research view's (C6) `research_no_loss_probability`;
  - cagey tier and master: the cagey view's (D) `cagey_no_loss_probability`, the probability the master ranks
    safe picks by and the weekly review's expected loss uses.
- Statistic: mean of observed no-loss (1 when the bet did not lose) minus the pick's own probability, over the picks
  the fact points against (or for). Its 95% interval comes from resampling whole kickoff weeks, 2,000 samples,
  seed 4251 (the review's seed), as `evaluation_harness._resampled`.
- A fact pointing **against** the bet is reliable on a list when all of these hold:
  - on development the group has at least 40 picks (the review's `min_flagged_picks`);
  - on development the point estimate is below zero and the interval lies entirely below zero;
  - on validation the point estimate is below zero (the sign holds).
- A fact pointing **for** the bet is reliable on the mirror conditions (above zero).
- Every result is reported: per fact, direction and list, the picks, observed and predicted no-loss rates, the
  difference with its interval, and validation's.
- 7 facts × 2 directions × 3 lists = 42 tests at 95%. About 2 false passes on development are expected by chance;
  the validation sign is the replication guard. No other correction is applied (the plan's test, as written).

## Roles (only for facts reliable on at least one list)

Tested on the 15-pick master backtest against today's master, every gameweek re-selected with
`master_reconciliation.select` on the same rows:

- (a) **drop red**: a pick the fact points against is removed from the pool (not nominated), and the gameweek is
  re-selected so the next offer fills its slot.
- (b) **green before red within each tier**: inside each step's candidate order (safe, fill, risky fill), the
  fact's for-picks come first, then picks with neither direction, then against-picks, today's order kept within
  each.
- (c) **no red in the top tier**: today's master has no "proven" tier. Its top tier is safe (step 1), so a pick
  the fact points against cannot be a step-1 pick and competes only in the fill steps.

Each role is compared with today's master on development and validation:
- no-loss rate;
- flat-stake return per bet at the files' prices (Pinnacle quotes; Bet365 period at a synthetic Pinnacle-like
  price, as the backtest prices it);
- how often all 15 slots fill.

Role minus today's master comes with whole kickoff weeks resampled (the same weeks for both), 95%. The report states
each role's reading. It recommends nothing: **STOP, Paul decides whether any fact gets a say**. A release would go
through the release gate with a rollback rule in the master's form (150 graded matches over 3+ weeks), and a Heads-up
may demote or remove a pick, never add one.

## Leakage checks (reported; all must be 0)

- facts computed from any match not finished before the cutoff;
- European holdout matches in the store;
- holdout rows in the backtest.
