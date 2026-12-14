# Asian handicap reliability: metrics, baselines, candidates and choice rule

Paul, 14 Dec 2026 (Asian-handicap-only pipeline, Part 2). Evaluation only: nothing live reads this study, and no
production file changes. This rule is fixed, committed and pushed before any figure of the study is computed.

Goal: the most reliable Asian handicap (AH) predictions, measured as no-loss reliability per AH line (P(net
settlement >= 0), the probability every live list ranks by), not 1X2 accuracy.

## Data

- Matches: the locked master backtest (`scripts/master_reliability.py --stage build`, Phase 13's build, unchanged):
  the eight domestic leagues, the harness's development (1 Aug 2022 - 30 Jun 2025), validation (1 Jul 2025 - 15 Jan
  2026) and retrospective (every other match from 16 Jan 2026 to 1 Dec 2026: the five big leagues to 10 Oct, all eight from 11 Oct, as a plain
  run labels them; diagnostics only,
  never release evidence) periods. The locked holdout and both forward holdouts are not built.
- Prices: Pinnacle to 15 Jan 2026, Bet365 after (Pinnacle's history ends there), each with the margin removed for the
  benchmark. The files quote only the main AH line: it is priced at its real quote; every other ladder line (the live
  ladder, main line +/- 1 goal in quarters, Phase 11 step 2b method (a)) is priced from M at live Pinnacle's margins.
  **Every figure that depends on a price (which bets fall in the odds window, pick choice, returns, the benchmark on
  non-main lines) rests on main-line-only odds and is flagged**; each table also gives the quoted-main-line subset.
- Events: every AH offer on that ladder with odds in (1.20, 2.00] (the window every live list bets in), both sides.
  Home win, away win, 1X, X2 and draw no bet are not events (they are Asian handicap equivalents, but the lists no
  longer bet their labels). A secondary table gives every ladder AH line at any price.
- Outcome: y = 1 when the bet's net settlement is >= 0 (won, half won or pushed), from the final score.

## Line bands (the bet's own line, side-relative)

| Band | Lines |
| --- | --- |
| minus_big | <= -1.5 |
| minus | -1.25 to -0.25 (AH -0.5 included) |
| zero | 0 |
| plus | +0.25 to +1.25 (AH +0.5 included) |
| plus_big | >= +1.5 |

## Metrics (per band and for all bands)

Events, fixtures, mean forecast, observed no-loss rate, no-loss Brier and log loss per event, the logistic calibration
slope and intercept (logit P(y) = a + b logit p, unpenalised maximum likelihood), the standing band test (`bands`:
tenths of probability, at least 30 events, failing when more than 5 points off AND Bonferroni-clear over the bands
checked; Phase 12's `research_no_loss_model.bands`) and the line band's level gap (mean forecast minus observed).
Picks in (1.20, 2.00], graded: no-loss hit rate, win rate, mean predicted no-loss and flat-stake return at the
backtest price, for (i) the cagey tier's pick per fixture (best AH offer by its no-loss probability, then expected
return, then odds; price guard 1.15 x fair as live), (ii) the research list's pick per fixture (best AH offer by C6S2's
calibrated no-loss, then expected return, positive-return chance, odds) and (iii) for the baselines, the
Asian-handicap-only master (`master-new-fill-rule-v4` on AH offers, 15 picks per kickoff day, Phase 13's B0 without the
ratio). Intervals resample whole kickoff weeks (2,000 samples, seed 136).

Benchmark (reported beside every model, never a candidate): the period bookmaker's margin-free AH, M: the quoted main
line's own pair with the margin removed where the line has no push or half result, otherwise M's margin-free grid.

## Baselines (the live views, Phase 13's)

- Cagey tier: D_pow2's corrected goal-margin distribution (D where its power fit fails), no-loss per line.
- Research: live C6S2's calibrated no-loss (`c6s2-v1`, frozen parameters; the blend with fresh FotMob features, C6
  with the fallback calibration otherwise). Its calibration was fitted on matches before 16 Jan 2026, so on
  validation it is partly in-sample; this is reported, not corrected.

## Candidates (each against its own baseline; Bonferroni over 3)

- **K1, cagey per-band calibration**: p' = sigmoid(a_b + b_b logit p_cagey) per line band b, fitted walk-forward on
  development events only (at each harness fold origin, events of fixtures that kicked off before it; a band with
  fewer than 300 events is the identity), frozen from 1 Jul 2025 (`research_no_loss_calibration.walk_forward` with
  the band as the family). Target: the AH no-loss outcomes directly.
- **L1, cagey distribution anchored to the AH main line**: per fixture, D_pow2's goal-margin distribution tilted,
  q(m) proportional to p(m) exp(s m), with s solved so that its fair price for the home side of the quoted main AH line
  equals that line's margin-free price (proportional de-vig of the pair); every other line follows from q. Nothing is
  fitted. A fixture without a usable main-line pair keeps D_pow2. Target: weighting the score-matrix toward the AH
  ladder (the cagey tier is the market view, so reading the AH quote is allowed).
- **R1, research per-band calibration**: K1's step on C6S2's calibrated no-loss (fitted the same way on development
  events). The research model stays independent of odds: the step reads outcomes only; prices only decide which bets
  are events, as in Phase 12.

## Choice rule

Development (all events in the window, all bands):

1. Gain: baseline minus candidate no-loss log loss per event, week-resampled interval at alpha 0.05 / 3 entirely
   above zero.
2. Calibration, in every line band with at least 30 fixtures: slope in 0.90-1.10 or closer to 1 than the baseline's
   on the same events; no failing tenth band (standing test); and the line band's mean forecast within 5 points of
   its observed rate.

Validation, once, for candidates that pass development: gain point estimate above zero and calibration (2) holds.

Holdout: candidates passing both are declared (a committed, pushed declaration naming each candidate, its baseline,
these metrics and this rule) and then scored once on the locked holdout (Eredivisie, Primeira Liga and Super Lig, 16
Jan - 10 Oct 2026, Bet365 with the margin removed: Pinnacle history is missing there), together with both baselines
and the benchmark, in one run. A candidate qualifies only if, on the holdout, its gain's 95% week-resampled interval
is entirely above zero and calibration (2) holds. If no candidate passes development and validation, the holdout is
not opened: the baselines are scored on development, validation and retrospective only, and the report says so.

The release decision is Paul's. Nothing switches, and no live file changes, whatever the result.
