# C6F-xG: specification and choice rule (fixed before any figure)

docs/plan.md, Phase 9 step 7. Written and committed on 3 Dec 2026 before any C6F-xG development or validation figure was computed. Research was reopened for this step by Paul on 3 Dec 2026; Paul decided the same day that a candidate that passes is declared on the **first forward holdout** (`eight-leagues-from-2026-10-11-v1`), not forward holdout 2. Nothing here changes after a figure is seen.

## Candidate and variants

C6F-xG is C6 plus rolling pre-kickoff team features from the FotMob store, for the eight domestic leagues (UCL and UEL stay with CE3n). Code: `research_xg.py`; harness candidates `C6F-xG-F1`, `C6F-xG-F2`, `C6F-xG-F3` (`evaluation_harness.FEATURE_CANDIDATES`, `fotmob_xg_candidate`), computed only when asked or declared.

- **Rates**: C's goal rates (the rates C6 starts from), adjusted per match: `log home' = log home + alpha . F_home + gamma . F_away`, `log away' = log away + alpha . F_away + gamma . F_home`.
- **Grid**: C6's own fitted grid for the window (C2's (rho, delta) and C6's slope, exactly as C6 fits them on C's rates), applied to the adjusted rates. It is not refitted on the adjusted rates (C6X refitted it). This way a match without features is C6 exactly, and a live version needs only C6's live fits plus the candidate's parameters.
- **Features per side**: `fotmob_features.FotmobFeatures.as_of` at the start of the match day (00:00 UTC). The side's last N = 8 league matches in the training history (`fotmob_features_config.json`) must each be a stored FotMob match finished before the cutoff (kickoff plus 180 minutes). For each feature, n is the number of those matches with all its inputs, and w = n / (n + 4) (C6X's shrinkage, fixed, not fitted).
  - Residual features, w times the mean, so shrunk towards 0 (C6X's structure: the xG form shrunk towards the goals form):
    - `npxg_for`, `npxg_against`: non-penalty xG minus non-penalty goals (goals minus regulation-time penalty goals from the shot map).
    - `finishing_for`: xGOT minus xG of the side's own shots (finishing regression). Paul's wording was "xGOT minus npxG". FotMob's xGOT includes penalty shots, so it is set against xG on the same shots, penalties included. npxG would count every penalty won as finishing skill.
    - `keeping_against`: goals conceded minus xGOT faced (keeping regression).
  - Level features (F3 only), each as w × (mean − centre) / scale. The centre and scale are the mean and standard deviation of the raw means over the fit's own rows (development only, both sides pooled), so the value is shrunk towards that centre:
    - open-play xG, set-piece xG, big chances and touches in the opposition box, each for and against.
- **Variants**:
  - **F1**: `npxg_for`, `npxg_against` (4 coefficients).
  - **F2**: F1 plus `finishing_for`, `keeping_against` (8 coefficients).
  - **F3**: F1 plus the eight level features (20 coefficients).
- **Stale features**: a match gets features only when both sides' windows are fresh and every feature of the variant has n ≥ 1 on both sides. Otherwise its rates are C's and its grid is C6's, so the candidate **equals C6 exactly** for that match. This holds identically in development, validation, any holdout and live. Such a row also enters no fit: the alternative, excluding the match from scoring, would change the scored population between periods and live. Coverage is reported per league and season.
- **Fit**: the coefficients of each variant (and F3's centres and scales) by penalised Poisson maximum likelihood with C's log rates as offsets. The prior on each coefficient is normal with mean 0 and sd 0.20. The fit rows are research rows played before each 14-day fold origin **and before 1 Jul 2025** (`cfg['development_end']`): development only, whatever the run. Each fit row has both sides fresh with n ≥ 3 on every feature, the eight leagues pooled, equal weights. The fit is neutral (every coefficient 0, so C6 exactly) below 600 such rows. From the first window after development every parameter is the development fit, so validation and the forward holdout use the parameters fitted on development matches. The FotMob store starts at 2023/24, so the first fresh windows appear about October 2023.
- **Independence**: no odds, market fit or published grid enters anything above. The export refuses odds-like keys and the reader reads allowlisted fields only. The odds-perturbation test stays.
- **Pre-kickoff only**: features come only from matches finished before the cutoff. A locked run drops every stored match of a holdout period and every match on or after the run end.

## Periods and runs

- **Development**: 1 Aug 2023 to 30 Jun 2025 (the harness development period from the store's first season), eight leagues, Pinnacle. Every variant is scored here.
- **Validation**: 1 Jul 2025 to 15 Jan 2026 (the harness validation period), eight leagues, Pinnacle. Only the variant chosen on development is computed here, once.
- **Runs**: the harness's own folds, training rows and research rows (`evaluation_harness.evaluate_league`), with the run end set in memory to 16 Jan 2026. No holdout match, no match of either forward holdout and no retrospective match is forecast, fitted or read. Script: `scripts/c6f_xg_report.py`. Development is written first (`development.json`, with the choice). Validation is then computed once (`validation.json`, `choice_rule.json`). Report: `report.md`.
- C6's figures are the harness's own C6 on the same fixtures.

## Choice rule

On development, for each variant:

- **(a)** C6 minus the variant on AH all lines (log loss, positive = the variant is better) is positive, and its week-resampled interval is clear of zero at 1 − 0.05/3 (98.33%, Bonferroni over the three variants).
- **(c-dev)** Calibration rule v3 against C6 (`slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3`) passes on development.
- **(d)** No league is clearly worse: no league's C6 minus variant on AH all lines has a week-resampled interval entirely below zero at 1 − 0.05/8 (99.375%, Bonferroni over the eight leagues).

A variant passing (a), (c-dev) and (d) is eligible. **The chosen variant is the eligible variant with the largest development AH-all gain** (on a tie, the one with fewer features: F1, then F2, then F3). If no variant is eligible, the rule fails. In that case validation is computed once for the variant with the largest development gain, for the record only, and nothing is declared.

On validation, once, for the chosen variant:

- **(b)** C6 minus the variant on AH all lines is not negative.
- **(c-val)** Calibration rule v3 against C6 passes on validation.

The variant is **put forward for declaration** only if it was chosen on development and passes (b) and (c-val). Otherwise it is reported and not declared. There is no tuning after validation and no second choice.

Reported alongside, not part of the rule: the draw-sensitive lines, 1X2 and Over 1.5; each variant against M; the segment where both teams are fresh; the coefficients per window with their standard errors; and the coverage per league and season. Leakage checks, all of which must be zero:
- no feature match on or after its cutoff;
- no research row, and no stored match, on or after the run end;
- no holdout or forward-holdout match read;
- no fit row on or after 1 Jul 2025.

A placebo also runs, which should show no gain: within each league-season, every FotMob statistic except goals and penalty goals is shuffled across matches (fixed seed).

## Declaration if put forward

`evaluation/declarations/c6f_xg_forward_holdout_1.json`, in the form of `c9_forward_holdout.json`:
- candidate: the chosen variant's harness name; baseline C6; market reference M;
- `holdout_period` `eight-leagues-from-2026-10-11-v1` (the first forward holdout, 11 Oct to 2 Dec 2026; its ledger is `evaluation/forward_holdout_ledger.json`);
- primary metric AH all lines; draw-sensitive lines −0.5, 0, +0.5; calibration rule v3;
- sample minimum 300 fixtures and 6 weeks;
- the three outcomes of C9's declaration.

Only one variant is ever declared, and never on the 16 Jan to 10 Oct 2026 holdout as well. The scoring run is Paul's, after the PR merges.

Known before this rule was written, and relevant to reading a forward-holdout result:
- C9 was scored on that period on 24 Nov 2026 (11 Oct to 23 Nov), so C6's figures there have been read: slopes 1.090 / 1.213 against C9's 1.205 / 1.300. The weekly live grading of research v5 (C6) over those weeks was also visible.
- None of that was used to design the variants, choose the features or set this rule.
- Paul's decision to score there rather than wait for forward holdout 2 is recorded in docs/plan.md.
