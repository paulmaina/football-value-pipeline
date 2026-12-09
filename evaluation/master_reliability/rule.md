# Phase 13: master reliability study — rule fixed before any outcome

Paul, 9 Dec 2026 (docs/plan.md Phase 13). Evaluation only: production, every config and the live master are
untouched. This file was committed and pushed before `scripts/master_reliability.py` computed any outcome; no
threshold below is tuned after a result is read.

Goal: the master should hold the best, most reliable picks from both the value shortlist and the cagey tier.
"Reliable" means the highest observed no-loss rate (the bet returns at least the stake: win, half win or push),
without paying for it with much worse return or very low odds. Paul's 14 Nov 2026 rule stands: the master draws
only from the two lists' nominations.

## Harness (shared by every candidate)

- Fixtures: the locked master backtest (`evaluation_harness.evaluate_league` with `master_rows`, holdout refused),
  eight domestic leagues, development (1 Aug 2022 - 30 Jun 2025), validation (1 Jul 2025 - 15 Jan 2026) and
  retrospective (every other match from 16 Jan 2026; the locked holdout's three leagues from 16 Jan to 10 Oct 2026
  are never read). The run's end is set in memory to 2 Dec 2026 (the day forward holdout 2 starts), so forward
  holdout 1 (11 Oct - 1 Dec 2026, labelled retrospective in a plain run) can be reported as a diagnostic; no match
  from 2 Dec 2026 is built, trained on or read. C6's fits at an origin do not depend on the run's end.
- Offers: `scripts/master_ratio_ladder_backtest.py` method (a), unchanged: real quotes for home win, away win and
  the main AH line (Pinnacle to 15 Jan 2026, Bet365 after); every other AH line within one goal of the main line and
  1X/X2 priced from M at live Pinnacle margins by distance from the main line. Odds above 1.20 and up to 2.00.
- 15 picks per kickoff day; intervals resample whole kickoff weeks (the harness's gameweeks), 2,000 samples,
  seed 136, 95% percentile intervals; differences are paired (the same resampled weeks for both lists).
- Views as live:
  - cagey tier: D_pow2 (the released domestic correction; harness cagey candidate D_pow2). Where D_pow2's power fit
    fails, the fixture falls back to D (grid and correction), as live; the share is reported. Every fixture is
    domestic, so D for UCL/UEL does not arise.
  - value list: rule `local-research-no-loss-120-200-v1`: one pick per match and value group (AH, match winner,
    double chance; by label), ranked by the research no-loss probability, then expected return, positive-return
    probability and odds; Double Chance 12 never nominated. The research view is live C6S2
    (`research_no_loss_live`, frozen parameters `c6s2_frozen_parameters.json`, sha256 checked): where both teams
    have fresh FotMob features at the match day, C6's and C6F2xg's goal rates blended (w frozen) on C6's grid,
    C6F2xg's rates from the frozen development coefficients, no-loss calibrated with the blend group's parameters;
    otherwise C6's distribution with the fallback group's parameters (exactly what the live value list ranks by).
    Expected return and positive-return probability come from the same distribution (blend or C6). FotMob features
    come from the compact export, matches finished before the match day only, holdout matches of every kind dropped
    from the store.
  - the master's research view (labels only; it never decides inclusion or rank) is C6S2's calibrated no-loss on
    blended fixtures and C6 otherwise, as live.
- The master: Pinnacle only (the offers above), one pick per match, the 2:1 market ratio (10 Asian handicap / 5
  home win, away win, 1X, X2) with today's fill rules (`master_reconciliation.select_ratio`, rule
  `master-market-ratio-v1`: cross-group fills only with safe or fill picks), master rule `master-new-fill-rule-v4`:
  step 1 safe (market no-loss >= 0.75), ranked by market no-loss; step 2 fill (market no-loss >= 0.50), ranked by
  market chance of profit; step 3 risky fill, ranked by chance of profit. "Market" means the cagey figure (every
  offline offer has one).
- The candidate selections run through one parametrised copy of `select_ratio`; with B0's parameters it must
  reproduce `master_reconciliation.select_ratio` exactly on every pool (checked, the run stops otherwise).

## Part A/B: master rule candidates (each compared with B0 on the same days)

- **B0**: today's live master (master-new-fill-rule-v4 + market ratio v1), top-1 nominations per list.
- **A1**: step 2 (the "fill" tier) ranks by cagey no-loss instead of chance of profit, both for each match's best
  fill offer and for the order across matches (ties as today's step 1: higher odds, kickoff, league, teams, market,
  side, line). Step 1 (safe) and step 3 (risky fill) unchanged.
- **A2**: A1 plus a fill floor of cagey no-loss >= 0.60 instead of 0.50 (an offer between 0.50 and 0.60 can then be
  a risky-fill pick only). Step 3 unchanged.
- **B2 / B3**: each list nominates its top 2 / top 3 distinct lines per match and market group by its own ranking
  (value list: no-loss ranking above, groups by label; cagey tier: no-loss, expected return, odds, groups as the
  live tier, its 1.15x price guard). Distinct lines: two offers settling identically (same side and line: Home win
  and AH home -0.5; 1X and AH home +0.5; X2 and AH away +0.5; Away win and AH away -0.5) count as one line; the
  higher-ranked one is nominated and the next distinct line takes the next place. Master rule as B0.
- **A1B2, A1B3**: A1's ranking with B2's / B3's nominations.

Periods: development is the main evidence, validation the sign check, retrospective a diagnostic only.

Choice rule (Part A/B). A candidate qualifies when all hold:
1. development no-loss rate difference (candidate minus B0) has a 95% interval entirely above zero;
2. validation's difference is above zero (point estimate);
3. return per bet difference from B0 is no worse than -0.5 points (point estimate) in development and in validation;
4. mean odds of its picks >= 1.25 in development and in validation;
5. its share of days filling all 15 is no more than 5 points below B0's in development and in validation.
If several qualify: the largest development no-loss gain; gains equal to 0.1 point are a tie, which goes to the
simpler rule in the order A1, A2, B2, B3, A1B2, A1B3.

## Part R: does C6S2 complement the cagey tier? (gatekeeper first)

Window: only matches C6S2's frozen parameters never saw (they were fitted on matches before 16 Jan 2026): fit
window 16 Jan - 30 Jun 2026, test window 1 Jul - 10 Oct 2026, both before both forward holdouts; the five leagues
outside the locked holdout (EPL, LaLiga, Bundesliga, SerieA, Ligue1), Bet365 prices. Only fixtures with a real C6S2
blend (both teams fresh); counts of fixtures, events and weeks reported for both windows.

Events: every master-eligible offer (the offers either list nominates under B0, Double Chance 12 excluded) and its
no-loss outcome, on the method (a) ladder. Probabilities: the cagey tier's no-loss (D_pow2, D where its fit fails)
and C6S2's calibrated no-loss (blend group).

- **R0, information test.** Per line family f (AH plus; AH 0 and minus; home and away win; 1X/X2, as
  `research_no_loss_calibration.family`), fitted by maximum likelihood on the fit window only:
  logit P(no loss) = a_f + b_f logit(cagey no-loss) + c logit(C6S2 no-loss), c shared across families
  (probabilities clipped to [1e-6, 1 - 1e-6]). Research complements the cagey tier only if
  (i) c > 0 with its 95% interval (fit window, whole weeks resampled and refitted) entirely above zero, AND
  (ii) the stacked model beats the cagey tier alone (its raw no-loss probability) on test-window no-loss log loss
  per event: gain (cagey minus stacked) > 0, interval reported.
  Also reported, not deciding: c per family (a model with c_f in place of c), and the cagey-alone recalibration
  (the same model with c = 0, fitted on the fit window) with its own test-window gain, and the stacked model's gain
  over that recalibration (the research view's own part), so a gain from recalibrating the cagey tier is not
  credited to research.
- If R0 fails: reported, R1-R3 are not run; research stays labels only.
- If R0 passes, master candidates on the test window (blend fixtures only, B0 rebuilt on the same pools):
  - **R1**: the stacked no-loss (R0's fit-window model, frozen) replaces the cagey no-loss in every step: the tier
    thresholds (safe 0.75, fill floor 0.50) apply to it, and every tier (safe, fill, risky fill) ranks by it.
  - **R2**: tiers and figures as B0; in every step the step's cagey ranking figure (no-loss in step 1, chance of
    profit in steps 2 and 3) is grouped in 2.5-point bands from 0 (floor(100 p / 2.5)); within a band the higher
    C6S2 no-loss ranks first, then today's key. A tie-break only: no tier changes.
  - **R3**: a step 2 (fill) pick also needs C6S2 no-loss >= 0.50, the fill floor (both views agree it is
    fill-worthy); places freed go to the next qualifying pick (another step 2 pick, else risky fill as today).
  - Choice rule (Part R): test-window no-loss rate difference over B0 with a 95% interval entirely above zero;
    return per bet difference no worse than -0.5 points; mean odds >= 1.25; share of days filling all 15 no more
    than 5 points below B0's. Several qualify: the largest test-window gain (0.1-point ties to R2, then R3, then R1:
    the smallest change first).
  - Forward holdout 1 (11 Oct - 1 Dec 2026), already read for C6S2 (B8.4): R0's frozen fit and R1-R3 reported as a
    diagnostic only, never deciding.

## Metrics for every candidate

- Picks, observed no-loss rate and its difference from B0 (95%); observed minus predicted no-loss (predicted: the
  master's market no-loss, i.e. the cagey figure) overall, by tier (safe, fill, risky fill) and by line family;
  return per bet at the offer's price and its difference from B0 (95%); mean odds; share of days filling all 15;
  picks changed against B0 (day, fixture and market). Strict win rate as context. Every figure flags the share of
  picks priced from M.
- Contribution: picks nominated by the value shortlist only, the cagey tier only, both; observed minus predicted
  no-loss for each; for B2/B3, where the extra picks come from (list and nomination place 2 or 3).
- For R: how often C6S2 and the cagey tier disagree by 5 points or more on the events and on each list's picks, and
  who was right (observed no-loss rate against each view's mean in each group: C6S2 higher by 5+, cagey higher by
  5+, within 5).

## Secondary checks (report only)

- Archived live runs since 28 Nov 2026 with Pinnacle's real ladder: each qualifying selection-only candidate (A1,
  A2, R2, R3; R1 needs a stacked model, B2/B3 need the lists rebuilt) rebuilt from each run's recorded decision rows
  and frozen inputs against the live master: picks changed. Outcomes only for fixtures kicking off before 2 Dec 2026
  (forward holdout 2 is never read). No qualifying candidate: nothing rebuilt.
- Master calibration diagnostic on graded live master picks (`performance/price_edge_v27/master_shortlist_picks.csv`,
  kickoffs before 2 Dec 2026 only): observed minus predicted no-loss (ranking no-loss) by tier and line family;
  any band of 30+ picks off by more than 5 points is flagged.

## Leakage checks (reported, all must be zero)

Holdout-phase fixtures built; fixtures on or after 2 Dec 2026; research rows on or after the run end; FotMob feature
matches not finished before their cutoff; stored domestic or European holdout matches in the feature store; Part R
events before 16 Jan 2026 (C6S2's fit end); R0 fit rows on or after the test window's start; frozen parameter file
not the released one (sha256).

## STOP

Report which candidates qualify (A/B and R separately) with the evidence. Combining a qualifying A/B rule with a
qualifying R rule is Paul's decision and gets its own declared check. A release would sit behind a switch in
`master_reconciliation_config.json` with today's rule as the rollback and a rollback trigger after 150 graded
matches over 3 weeks; not part of this phase.
