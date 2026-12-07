# Phase 10 follow-up: F-dominance, specification and choice rule (fixed before any figure)

docs/plan.md, Phase 10, "F-dominance (follow-up)". Paul asked on 7 Dec 2026 for a feature family F-dominance in step 3, tested in step 4 as its own family under the same choice rule, and a Heads-up fact in step 5. Step 4's figures had already been read (`evaluation/fotmob_phase10/candidates/report.md`). So, as Paul set out for that case, F-dominance is tested here as a **separate follow-up candidate**. It is never added to the step 4 results already read: step 4's six candidates, its Bonferroni count of 7, its choice and its outcome (C6F2-xg put forward) stand as written.

This file was written and committed on 7 Dec 2026, before any figure of these candidates was computed. Nothing here changes after a figure is seen.

## The family (step 3 builder)

F-dominance is in `fotmob_features.FotmobFeaturesV2` (family `dominance`, builder version `fotmob-features-v2-2`). It is computed over the same window as the other families: the team's last 8 league matches finished before the cutoff, with the same staleness rule.

- **(a) Dominance against result.**
  - The performance rating is the mean of the team's shares of xG, shots on target, touches in the opposition box, big chances, accurate passes and corners. Each share is sum(own) / sum(own + opponent) over the window.
  - The result rating is the mean of the team's share of the goals and its share of the points available (points / 3).
  - Both ratings are expressed as share minus 0.5.
  - Dominance is the performance rating minus the result rating. A team out-playing its results is positive; a team flattered by them is negative.
  - A rating is missing unless every share in it is present.
- **(b) Expected points against points.**
  - Expected points per match come from the shot map: every regulation-time shot (own goals left out) is an independent chance at its xG. That gives each side's goal distribution, and from those P(win), P(draw) and P(loss); expected points are 3 P(win) + P(draw).
  - The export carries this per match as `shotmap_xpts`, export schema `fotmob-features-4`. It is computed from the stored shot map, so no request is made, and it is null when any regulation shot lacks an xG.
  - The feature is the mean of expected points minus points won, shrunk towards zero over 4 matches (sum / (n + 4)), as finishing is.

Nothing in it reads odds. The export refuses odds-like keys, and randomising every odds column of the histories leaves the features identical (`tests/test_fotmob_features_v2.py`).

## Candidates

They are built exactly as step 4's (`choice_rule.md` in `evaluation/fotmob_phase10/candidates/`; code `research_fotmob_v2.py`, study script `scripts/fotmob_phase10_dominance.py`). Everything else is unchanged:

- C's goal rates adjusted per match, priced on C6's own fitted grid;
- features at the start of the match day;
- stale matches exactly C6;
- penalised Poisson fit on development rows only (before 1 Jul 2025), at least 600 rows, n ≥ 3 on windowed features;
- the eight domestic leagues;
- the same periods and harness rows (run end 16 Jan 2026);
- no UCL/UEL candidate, for the reason in step 4.

The candidates:

- **C6F2-dominance** has two side features:
  - dominance (a): level, windowed, so w = n / (n + 4) and it is centred and scaled on the fit's own rows;
  - expected points minus points (b): residual, already shrunk by the builder.

  That gives four coefficients (alpha and gamma for each), with prior sd 0.20.
- **C6F2-xg+dominance** is the combined candidate under step 4's rule. Step 4's rule builds a combined candidate from every eligible family when at least two are. C6F2-xg was eligible in step 4, so the combined candidate is built **only if C6F2-dominance is eligible**. It has the features of both, with prior sd 0.10, as the step 4 rule fixed.

## Choice rule

This is step 4's rule with F-dominance as a seventh family, so the Bonferroni count is **8**: seven families and the combined candidate.

On development:

- **(a)** C6 minus the candidate on AH all lines is positive, and its week-resampled interval is clear of zero at 1 − 0.05/8 (99.375%).
- **(c-dev)** Calibration rule v3 against C6 passes on development.

A follow-up candidate passing (a) and (c-dev) is eligible.

- C6F2-xg is scored again on development in the same run, as a reproducibility check: its development figures must equal step 4's, now on the schema 4 export.
- Its 1 − 0.05/8 interval is reported for information only. Its eligibility and outcome are step 4's.

**The chosen candidate is the eligible one with the largest development AH-all gain** among C6F2-xg (eligible in step 4, development gain +0.00349) and the eligible follow-up candidates. On a tie, the one with fewer coefficients wins. Development figures alone choose. C6F2-xg's validation figures, already read, play no part.

- **If C6F2-xg stays chosen**, the follow-up adds nothing: C6F2-xg remains the step 4 candidate.
  - If no follow-up candidate is eligible, validation is computed once for C6F2-dominance, for the record only.
  - If a follow-up candidate is eligible but has a smaller gain than C6F2-xg, no validation is computed.
- **If a follow-up candidate is chosen**, validation (1 Jul 2025 to 15 Jan 2026) is computed once for it:
  - **(b)** C6 minus the candidate on AH all lines is not negative.
  - **(c-val)** Calibration rule v3 against C6 passes on validation.

  If both pass, it is **put forward in place of C6F2-xg** for Paul's declaration decision, and C6F2-xg's step 4 result stays on record. If either fails, C6F2-xg stays the step 4 candidate and the follow-up candidate is not put forward.

  There is no tuning after validation and no second choice. The study stops for Paul either way. No declaration is written or run.

## Reported alongside (not part of the rule)

Each follow-up candidate gets the same tables as step 4:

- AH all, AH draw-sensitive, 1X2 and Over 1.5 against C6 and against M, pooled and per league;
- the no-loss results on the same events as C6: cagey-events-v1 (b), double chance (1.15, 2.00], and narrow;
- coefficients with standard errors;
- coverage per league and season.

Leakage checks, all 0:

- no feature match on or after its cutoff;
- no research row or stored match on or after the run end;
- no holdout, forward-holdout or European-holdout match read;
- no fit row on or after 1 Jul 2025.

## Heads-up (step 5)

Step 5 adds F-dominance as a Heads-up fact, display only: "out-playing results" when a side's dominance is clearly positive, and "results flatter performance" when it is clearly negative. Its thresholds are fixed in step 5 before step 6's reliability test reads any outcome. A heads-up may demote or remove a pick, never add one, and only after step 6 and Paul's approval.
