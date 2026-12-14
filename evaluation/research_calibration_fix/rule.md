# Research model (C6S2) calibration fix: candidates and choice rule

Paul, 14 Dec 2026. Evaluation only: nothing live reads this study and no production file changes. This rule is
committed and pushed after the development diagnosis (`diagnosis.md`, development only) and the Championship
re-measure (`championship_baseline.md`, step 0), and before any candidate is scored on validation or the
retrospective period.

The research model stays independent of bookmaker odds. No candidate reads a price or a market probability, and no
calibration target is a market probability: every fit reads C6S2's own probabilities, goal rates and final scores.
Prices only decide which AH offers are events (the lists' odds window), as in the AH reliability study (PR #321).

## Data

- Build: `scripts/research_calibration_fix.py --stage build`. The eight leagues and the Championship come from a
  locked harness run ending 2 Dec 2026, so forward holdout 2, the cagey refit holdout (from 10 Dec 2026) and the locked
  16 Jan - 10 Oct 2026 holdout (Eredivisie, Primeira Liga, Süper Lig) are never built. Every leakage counter is
  zero. The eight leagues use C6's walk-forward windows exactly as the harness fits them. The Championship reads the
  harness's frozen eight-league window fits, as the release gate and live v5 do. C6S2 is the live model (`c6s2-v1`,
  frozen parameters, sha256-checked): blend at w 0.8 where both sides have fresh FotMob features, C6 with the
  fallback calibration otherwise.
- Periods: development 1 Aug 2022 - 30 Jun 2025 (fit), validation 1 Jul 2025 - 15 Jan 2026, retrospective 16 Jan -
  1 Dec 2026 (the five big leagues and the Championship throughout; Eredivisie, Primeira Liga and Süper Lig only from
  11 Oct 2026, as a plain run labels them). C6S2's frozen calibration read matches before 16 Jan 2026, so validation
  is partly in sample for the baseline; the retrospective period is out of sample for both.
- Events: PR #321's, unchanged. Every AH offer of the live-like ladder (the quoted main line at its real price, the
  main line +/- 1 goal in quarters priced from M at live Pinnacle margins), both sides, with odds in (1.20, 2.00].
  The outcome is 1 when the bet does not lose (net settlement >= 0). **Which offers are events depends on prices that
  mostly come from M (main-line-only odds); every pick figure in step 5 that uses a ladder price is flagged.**
- Line bands: PR #321's (minus_big <= -1.5; minus -1.25 to -0.25; zero; plus +0.25 to +1.25; plus_big >= +1.5).

## Baseline

The current C6S2: C6S2's grid, then its frozen calibration step per line family (ah_plus, ah_zero_minus) and group
(blend, c6_fallback).

## Candidates (chosen from the diagnosis; Bonferroni over 3)

The diagnosis (development only) found C6S2's predicted supremacy too wide: the actual margin regressed on the
predicted mean margin has slope 0.906 (eight leagues) and 0.801 (Championship), against M's 1.02 and 0.97. It is worse
in the leagues with the worst AH calibration (Bundesliga 0.85, Süper Lig 0.83, Championship 0.80) and on fallback
fixtures (0.85, 0.74). The distribution's spread is not too narrow (variance ratio about 0.98), draws and low scores
are within about 1 point, and league evenness does not explain the league differences. The frozen calibration step
fits slopes of 0.64-0.73 (blend) and 0.28-0.36 (fallback) but is bounded at 0.85, so it leaves C6S2 at about 0.77; a
free-slope refit on AH events alone beats the calibrated baseline in sample, while no one-number change to the grid
(supremacy scale, supremacy noise, extra draw mass) does.

Each candidate replaces C6S2's no-loss probability on AH lines only (the lists bet nothing else since 14 Dec 2026).
All parameters are fitted once on development events or development results (1 Aug 2022 - 30 Jun 2025) and then
frozen.

- **A1: AH calibration refit.** p' = sigmoid(a + b logit p) on C6S2's raw no-loss (its grid, before the frozen step),
  one (a, b) per AH family (ah_plus, ah_zero_minus) and C6S2 group (blend, c6_fallback), unbounded unpenalised
  maximum likelihood, pooled over the nine domestic leagues' development events.
- **A2: league supremacy scale, then A1's refit.** Per league, the predicted supremacy is scaled by k_L with the
  expected total kept (the goal rates' difference times k_L, then C6's grid as usual). k_L is the OLS slope of the
  actual goal margin on C6S2's predicted mean margin over the league's development fixtures, shrunk to the pooled
  nine-league slope by empirical Bayes (weight tau^2 / (tau^2 + se_L^2), tau^2 the between-league variance of the raw
  slopes beyond their sampling variance). It reads results only. A1's step (four (a, b)) is then refitted on
  development events of the scaled grid.
- **A3: partially pooled calibration by league.** A1's step plus a league offset on the intercept and the slope,
  logit p' = (a_fg + da_L) + (b_fg + db_L) logit p, fitted jointly by penalised maximum likelihood on development
  events with a normal prior of standard deviation 0.20 on every offset (the Championship gets its own offsets).

UCL and UEL, where research forecasts with CE3n (no C6S2 block): each candidate's European form is its step applied
to CE3n's raw no-loss with one European group fitted the same way on European development events (the B5 bet menu,
AH lines -1 to +1, events kept by CE's fair price in (1.20, 2.00]; UCL 2023/24 and UEL to 30 Jun 2024). For A2, k is
one European scale fitted from European development results; for A3, the offsets are per competition. The European form
is scored on European development and validation only if a candidate qualifies domestically. The European holdout
stays locked.

## Scoring and choice rule

Per group, the eight leagues pooled and the Championship, on validation and the retrospective period (each
candidate against the baseline on the same events):

1. Gain: baseline minus candidate no-loss log loss per event, validation and retrospective pooled, with the
   week-resampled interval at alpha 0.05 / 3 (2,000 samples, seed 136, whole kickoff weeks) entirely above zero; and
   the point estimate above zero in each period separately.
2. Calibration, on the same pooled events: the logistic slope over every event, and in every line band with at
   least 30 fixtures, is between 0.90 and 1.10 or closer to 1 than the baseline's on the same events; and in every
   line band no tenth of probability holding at least 30 distinct matches is more than 5 points from its observed
   rate (the gate's band rule: no significance test, z reported only).

A candidate qualifies for the holdout only when 1 and 2 hold for both groups. Reported beside it: Brier gain, each
period's calibration, per-league figures, M as benchmark (never a target).

## Holdout (step 4)

At most one candidate, the qualifier with the larger pooled eight-league gain, through a committed and pushed
declaration naming the candidate, its frozen parameters, this baseline, these metrics and this rule. Holdouts:

- the locked holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan - 10 Oct 2026);
- a Championship holdout declared before any scoring. The PR #320 gate scored **every** Championship match from
  1 Aug 2022 to 9 Dec 2026 (2,362 matches, end exclusive 10 Dec 2026), so no completed Championship match is outside
  it. The only untouched Championship matches are those from 10 Dec 2026 on: 0 with a result in the committed E1 file
  today (it ends on 9 Dec 2026). A Championship holdout would therefore be prospective: Championship matches kicking
  off from the declaration's date, scored once when 300 have results (about 12 matches a round).

Forward holdout 2 (the eight leagues from 2 Dec 2026) and the cagey refit holdout (from 10 Dec 2026) stay locked. If
nothing qualifies, no holdout is opened and no declaration is written.

## Effect on picks (step 5, report only)

The candidate with the largest pooled eight-league validation and retrospective gain (whether or not it qualifies)
is replayed with the baseline over every archived run from 16 Nov 2026 under today's rules: the value rule
`local-research-no-loss-120-200-v1` on AH lines and the AH-only master (`master_shortlist.previous_live(...,
ah_only=True)`). Both arms are recomputed from each run's frozen forecasts (C6S2 at the run's clock: FotMob
collected before it), so the comparison is C6S2 against the candidate, never against what the run recorded.

- The live AH-only master has no research no-loss >= 70% check. Its inclusion and fill read the market view only;
  research reaches it through the value list's nominations. Reported: master picks changed, and research-filled slots
  (master picks nominated by the value list only) lost and gained. As a counterfactual, the dormant strong master's
  `research_gate` (research no-loss >= 0.70) is applied to each arm's master picks: how many would pass under each.
- Predicted against delivered no-loss for the research list's picks under each arm, graded only for matches that
  kicked off before 2 Dec 2026, so forward holdout 2 stays unread. Live prices are Pinnacle's full ladder (quoted
  lines), so these figures do not rest on model-priced lines.

Release and the Championship inclusion decision are Paul's. Nothing switches, and no live file changes, whatever the
result.
