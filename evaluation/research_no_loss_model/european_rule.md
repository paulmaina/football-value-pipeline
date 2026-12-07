# Phase 12 step B4: European no-loss research model, specification and choice rule (fixed before any figure)

docs/plan.md, Phase 12 Part B. Written, committed and pushed on 7 Dec 2026 before any figure of the candidates below was computed. Nothing here changes after a figure is seen. Offline only; nothing live reads any of it until Paul decides at step B6. The European holdout (UCL, 21 Jan 2025 to 12 Oct 2026) is never read, and neither is any UEL match from 21 Jan 2025 (retrospective).

**What has already been read.** CE, CE3 and CE3n on European development and validation in the harness's 1X2 and AH terms (Phase 2c, PR #160; `evaluation/european_*`): CE is far too sharp on European development (home and away slopes 0.75 and 0.76), and CE3n was not proven on the European holdout (12 Nov 2026, AH all +0.0027, interval spanning zero). Phase 10's European coverage table counted the stored UCL/UEL matches with fresh FotMob windows; no European candidate was fitted there. Not yet computed by anyone: the European no-loss events below, any no-loss score of CE3n, and every candidate below.

## Candidates (UCL and UEL)

| Name | Probabilities | New European numbers |
| --- | --- | --- |
| **CE3n** | Research v6 as the harness runs it (`european_candidates.build`, `CE3n`: CE's goal rates blended 0.85 with goals-only domestic strength, league factors fitted walk-forward on earlier European results). Baseline. | — |
| **CE3n-xg** | CE3n with domestic form on FotMob xG: `european_candidates`' CE3 path (kind `xg`), with each domestic league match's xG taken from the FotMob store (`fotmob_features`, stat `xg`, both sides, matched by league key, date and pipeline names) in place of Understat's, in all eight leagues alike (Understat xG is not read). A team's form uses xG when at least five of its last ten domestic matches carry it, and goals otherwise (`team_strength`'s existing rule). The league factors are refitted on these strengths (kind `xg`), as CE3 refits them; the blend weight stays 0.85. A fixture where either team lacks a domestic strength or the factors are unfitted is CE exactly, as for CE3n. | none (CE3n's own structure, refitted) |
| **CE3n-NL** | CE3n plus the European no-loss step below. | one: the slope b |
| **CE3n-xg-NL** | CE3n-xg plus the same step, fitted on CE3n-xg's own probabilities. | one: the slope b |

### The European no-loss step (`european-no-loss-calibration-v1`)

- **Input:** a bet's no-loss probability under the base model, p = P(net settlement ≥ 0) at zero cost from the base model's goal-margin distribution (as domestic, `no-loss-calibration-v1`).
- **Output:** p' = σ(b · logit p), p clipped to [1e−6, 1 − 1e−6]: one slope, pooled over every line family and both competitions, no intercept. This is the single new European number; the domestic step's four families and two parameters each would be eight.
- **Fit:** unpenalised logistic maximum likelihood of y on logit p (no intercept), walk-forward on the European 14-day fold windows (`evaluation_harness.fold_windows` on `cfg['european']`).
  - At each origin, the fit uses the events of every European fixture the base model forecast that kicked off before the origin and before 1 Jul 2024 (the European development end), from each competition's development start (UCL 4 Sep 2017, UEL 25 Oct 2021). These fixtures need no FotMob data: the base model forecasts them all.
  - Fewer than 500 such events: the identity (b = 1).
  - From the first origin on or after 1 Jul 2024: the fit on every development event. No validation event is ever fitted.
- **What it changes:** only each bet's no-loss probability; the settlement distribution is unchanged, so AH and 1X2 scores equal the base model's.
- **Recorded fits:** b, event count and fit date per window.

## Events

There are no historical European prices (`european_results`: results-only test matches), so the bets are a fixed menu, and a price-free rule decides which ones are events.

- **Menu per fixture:** home win, away win, double chance 1X and X2, and Asian handicap lines −1.00 to +1.00 in quarters, both sides. These are the value list's market groups under the no-loss rule; Over 1.5 and Double Chance 12 are excluded.
- **Event rule:** a bet is an event when CE's fair price for it, 1 / CE's effective probability (`ah_close_backtest.effective_probability`: the half outcomes split, the push removed), is in (1.20, 2.00].
  - CE is research v4 for Europe, not a candidate here. It reads no odds.
  - The same events are used for every candidate, and no candidate's probability decides which bets are events.
- **Outcome:** y = 1 when the bet's net settlement at the regulation-time result is ≥ 0 (a push counts; a half loss does not).
- **Fixtures scored (the evaluation set):** every European fixture in European development (from 1 Aug 2023, the FotMob store's first season, to 30 Jun 2024) and validation (1 Jul 2024 to 20 Jan 2025) that has FotMob data.
  - A fixture has FotMob data when the store holds the match: same competition, kickoff date within one day, both pipeline names through `fotmob_team_aliases.json`.
  - It must also be forecast by CE and CE3n.
- **Calibration-fit fixtures:** the step's walk-forward fits (above) read every development fixture's events from each competition's development start. They are fitted, never scored.

## Measures

1. **No-loss log loss and Brier score per event**, the mean over events; "CE3n minus candidate" is positive when the candidate is better.
   - Computed per period and on the combined set (development plus validation).
   - Week-resampled 95% interval (2,000 samples, seed 136, whole calendar weeks, the same weeks for both models), with the 1 − 0.05/3 interval (Bonferroni over the three candidates) reported beside it.
2. **Calibration v3 on the no-loss forecasts** (the harness's `slopes-0.90-1.10-or-closer-than-baseline-bands-30-5pp-bonferroni-v3` read on no-loss events per line family, as domestic measure 2):
   - per family (`ah_plus`, `ah_zero_minus`, `win`, `dc`), the slope b of logit P(y) = a + b logit p passes when it is in 0.90–1.10 or closer to 1 than CE3n's on the same events;
   - bands of tenths with at least 30 events fail when the gap exceeds 5 points and the Bonferroni z bar for the family's checked bands;
   - **passes** when every family with events passes its slope and no band fails;
   - a family with fewer than 30 events is reported, not judged.
3. **AH all lines log loss** (secondary): CE3n minus candidate, combined, week-resampled 95%. For the -NL candidates it equals the base model's.

## Choice rule

A candidate replaces CE3n only if all three hold:

- **(1)** On the combined set, CE3n minus candidate on no-loss log loss is positive (point estimate).
- **(2)** Neither period's point estimate is worse than −0.002.
- **(3)** Calibration v3 (measure 2) passes on the combined set.

If more than one qualifies, the one with the largest combined gain is chosen; otherwise CE3n stays. Development and validation are computed together, once, after this file is committed and pushed. There is no tuning after any figure and no second choice. The result stops for Paul at B6.

## Diagnostics only (F-rest, F-team, F-shots)

These are not candidates, nothing is fitted, and they decide nothing.

- **Features:** for each family, on the evaluation set, the home-minus-away difference of each feature `research_fotmob_v2.SIDE_FEATURES` lists for it, from `fotmob_features.FotmobFeaturesV2` at the kickoff.
  - rest: all competitions;
  - team and shots: the team's domestic league in the FotMob store, the league its domestic strength names, as the europe family reads domestic form.
- **Measure:** the correlation of each difference with CE3n's goal-margin residual (actual margin minus CE3n's expected margin), with a week-resampled 95% interval.
- Fixtures with a stale side or a missing value are left out and counted.

## Reported alongside (not part of the rule)

- Per competition (UCL, UEL) and per period: events, fixtures, gains and levels.
- No-loss levels by line family, forecast against observed.
- The step's fits per window, and CE3n-xg's coverage: fixtures where the FotMob xG form was used for both teams, and fixtures that are CE exactly.
- **Leakage checks, all zero:**
  - no European holdout match, and no UEL match from 21 Jan 2025, read as an event, fit row or factor row;
  - no domestic holdout or forward-holdout result in any domestic strength;
  - no FotMob match used on or after its fixture's fold origin;
  - no calibration fit event on or after 1 Jul 2024.
- **Odds independence:** no candidate, event rule or fit reads a price. Test in `tests/test_research_no_loss_model.py`.

## Files

- Code: `scripts/research_no_loss_europe.py` (the study), reusing `research_no_loss_calibration` (the families and log loss) and `european_candidates`.
- Outputs in `evaluation/research_no_loss_model/europe/`: `results.json` and `report.md`.
