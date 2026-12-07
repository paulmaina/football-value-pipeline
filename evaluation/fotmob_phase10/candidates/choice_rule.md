# Phase 10 step 4: research candidates, specification and choice rule (fixed before any figure)

docs/plan.md, Phase 10 step 4. Written and committed on 7 Dec 2026 before any figure of these candidates was computed. Research was reopened for Phase 10 by Paul on 7 Dec 2026 (Decisions, "Research reopened for Phase 10 (7 Dec 2026)"). Nothing here changes after a figure is seen.

## Candidates

Every candidate is C6 plus FotMob features from `fotmob_features.FotmobFeaturesV2` (step 3), for the eight domestic leagues. Code: `research_fotmob_v2.py`. Study script: `scripts/fotmob_phase10_candidates.py`. The baselines are C6 for domestic leagues and CE3n for UCL/UEL. M is a benchmark only.

- **Rates and grid** (as C6F-xG, `research_xg.py`). C's goal rates are adjusted per match:
  - `log home' = log home + alpha . S_home + gamma . S_away + delta_home . M`
  - `log away' = log away + alpha . S_away + gamma . S_home + delta_away . M`

  S are the side features and M the match features. The adjusted rates are priced on C6's own fitted grid for the window (its (rho, delta) and slope, not refitted), so a match without features is exactly C6.
- **Features**: at the start of the match day (00:00 UTC), so only matches finished before that day count. Settings: `fotmob_features_v2_config.json` (window 8, shrinkage 4, expected-XI variant (a), lineups at most 120 days old).
  - **Level features** enter as w × (value − centre) / scale:
    - w = n / (n + 4) for values averaged over the window, and w = 1 otherwise;
    - centre and scale are the mean and standard deviation over the fit's own rows (development only, both sides pooled).
  - **Residual features** enter as they are: finishing and goalkeeping are already shrunk to zero by the builder, the log of XI value against the usual XI is 0 when the XI is the usual one, and the European away trip is 0 or 1.
- **One candidate per family**:
  - **C6F2-xg**: npxG for and against (level); finishing, goals minus xG (residual); goalkeeping, xGOT faced minus goals conceded (residual).
  - **C6F2-shots**, all level:
    - inside-box share of shots (pages with box flags only), for and against;
    - xG per shot, for and against;
    - set-piece share of xG, for and against;
    - header share of shots, for and against;
    - fast-break share of shots, for and against.
  - **C6F2-team**, all level:
    - possession, pass accuracy, passes into the final third;
    - share of duels won;
    - tackles, interceptions, clearances;
    - xG difference in the first half, xG difference in the second half;
    - the second-half goal swing.
  - **C6F2-squad**:
    - log of the expected XI's value (level);
    - log of XI value against the usual XI (residual);
    - XI average age (level);
    - XI minutes in the last 7 and 14 days (level);
    - regular starters missing from the latest squad (level).

    With alpha on the own side and gamma on the opponent, the log value terms carry the XI value ratio to the opponent.
  - **C6F2-rest**:
    - days since the last match, capped at 14 (level);
    - matches in the last 7 and 14 days (level);
    - travel from the last match's stadium in 100 km (level);
    - a UCL/UEL away match ending within 4 days (residual).
  - **C6F2-context**, match features with separate home and away coefficients:
    - the referee's shrunk home-win share, goals, cards and penalties per match, each minus the competition rate over the same earlier matches (level);
    - artificial surface (residual);
    - the home side's average attendance share of capacity (level).

    The referee is the one the store names for the match (live: a referee named on a record captured before the clock). No weather (step 2).
- **Combined candidate C6F2-combined**: the features of every family candidate that is eligible on development, (a) and (c-dev) below, all in one fit.
  - Its regularisation is fixed now: prior sd **0.10** on every coefficient (the family candidates use 0.20, C6F-xG's value).
  - It is built only when at least two families are eligible. With exactly one eligible family, that family's candidate is the combined one.
- **Stale features**: a match gets a candidate's features only when both sides' windows are fresh (v1's staleness check) and every feature of the candidate is present on both sides (n ≥ 1 for windowed values). Otherwise its rates are C's and its grid is C6's, so the candidate equals C6 exactly. Coverage is reported per league and season.
- **Fit**: penalised Poisson maximum likelihood with C's log rates as offsets.
  - Fit rows are research rows played before each 14-day fold origin **and before 1 Jul 2025**: development only, whatever the run.
  - A fit row needs n ≥ 3 on every windowed feature on both sides; the eight leagues are pooled with equal weights.
  - The fit is neutral (C6 exactly) below 600 rows.
  - From the first window after development, every parameter is the development fit.
- **Independence**: no odds, market fit or published grid enters a candidate. The export refuses odds-like keys, and randomising every odds column of the histories leaves the features identical (`tests/test_fotmob_features_v2.py`). The odds-perturbation test stays.

## UCL and UEL (CE3n's successor)

There is not enough data to build a European candidate under these rules. The European development period ends on 30 Jun 2024 (`evaluation_harness_config.json`, `european.development_end`), and FotMob's store starts in 2023/24. That leaves at most one UCL season and one UEL season of development matches, and with an eight-match window even fewer with fresh features, which is below the 600-row fit minimum. The fit would be neutral throughout, so the candidate would be CE3n exactly.

The study reports, per competition, the development and validation matches stored and how many have fresh FotMob windows for both teams. No European candidate is fitted or scored. The F-europe family (domestic form for a European fixture) stays in the builder for when there is enough data, and for the Heads-up (step 5).

## Periods and runs

- **Development**: 1 Aug 2023 to 30 Jun 2025, eight leagues, Pinnacle. Every family candidate is scored, then the combined candidate if it is built.
- **Validation**: 1 Jul 2025 to 15 Jan 2026. Only the candidate chosen on development is computed here, once.
- **Runs**: the harness's own folds, training rows and research rows (`evaluation_harness.evaluate_league`, keeping C, C6's inputs, D and M), with the run end set in memory to 16 Jan 2026. Features come from `evaluation_harness.fotmob_feature_builder`'s store: the committed export, matches kicking off before the run end, holdout periods dropped. No holdout match, no match of either forward holdout and no retrospective match is forecast, fitted or read. Development is written first (`development.json`, with the choice), then validation once (`validation.json`, `choice_rule.json`). Report: `report.md`.

## Choice rule

On development, for each family candidate and then the combined candidate:

- **(a)** C6 minus the candidate on AH all lines (log loss; positive means the candidate is better) is positive, and its week-resampled interval is clear of zero at 1 − 0.05/7 (99.29%, Bonferroni over the six families and the combined candidate).
- **(c-dev)** Calibration rule v3 against C6 (`slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3`) passes on development.

A candidate passing (a) and (c-dev) is eligible. **The chosen candidate is the eligible one with the largest development AH-all gain.** On a tie, the one with fewer coefficients wins. If none is eligible, the rule fails: validation is computed once for the candidate with the largest development gain, for the record only, and nothing is declared.

On validation, once, for the chosen candidate:

- **(b)** C6 minus the candidate on AH all lines is not negative.
- **(c-val)** Calibration rule v3 against C6 passes on validation.

The chosen candidate is **put forward** only if it passes (b) and (c-val). Then the study **stops for Paul**, who decides whether to declare it and on which holdout (forward holdout 2, `eight-leagues-from-2026-12-02-v1`, by default). There is no tuning after validation and no second choice.

## Reported alongside (not part of the rule)

- Per league, for every candidate on development and the chosen one on validation: AH all, AH draw-sensitive, 1X2 and Over 1.5 against C6 and against M.
- **No-loss results beside the release-gate metric** (Decisions, "No-loss orientation after Phase 10"), per league and pooled, candidate and C6 on the same events:
  - **(b) no-loss events of cagey-events-v1**: on each fixture, the side the cagey tier (D) prefers and its AH lines priced in (1.15, 2.00] (the main line at Pinnacle's quote, the others synthetic from M with Pinnacle's average margin). Each line family is one event, "side margin ≥ −k".
  - **Double chance**: 1X and X2 events for each fixture whose price, from M with the same margin, is in (1.15, 2.00].
  - **Narrow**: P(|margin| ≤ 1).

  For each family: the logistic calibration slope (candidate and C6), the failing bands (v3's logic: 10-point bands with at least 30 events, more than 5 points off and statistically clear), and the mean forecast against the observed rate.
- The coefficients per window with standard errors, the coverage per league and season, and the European coverage above.
- **Leakage checks**, all of which must be zero:
  - no feature match on or after its cutoff;
  - no research row, and no stored match, on or after the run end;
  - no holdout or forward-holdout match read;
  - no fit row on or after 1 Jul 2025.
