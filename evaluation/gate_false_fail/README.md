# Gate false-fail study: findings (14 Dec 2026)

Evaluation only, for Paul's decision on the gate; nothing live, no config, gate or ledger changed, no holdout read.
Rule fixed before any figure: `rule.md` (commit 8ea11b7ed). Full tables: `report.md`; every number: `results.json`.
Script: `scripts/gate_false_fail.py`. Inputs check: the build reproduces the Championship gate's published
development and validation events exactly (19,002 events; outcomes identical, probabilities within 5e-11), and the
eight leagues' 6,875 development and 1,305 validation matches are the counts the plan records.

"False fail" = the share of 1,000 simulated seasons in which a perfectly calibrated model (outcomes drawn from its
own probabilities, on the real development matches, events and prices) fails the rule. Two truths: cagey-shaped
(D_pow2, log-loss baseline D) and research-shaped (C6, baseline C).

## 1. The current gate fails a perfect model almost always

| Rule (current) | Per league (9 leagues) | Eight leagues pooled |
| --- | --- | --- |
| S0 slope 0.90-1.10 | 1-6% cagey-shaped; 5-27% research-shaped | 0% |
| B0 bands (>5 points at 30+ matches, no test) | **88-100%** | **92-100%** |
| L0 log loss "better" (at the true gains, +0.0002 to +0.0012) | 80-93% | 30-63% |
| Whole gate G0 | **99-100%** | 97-100% |
| Context: main gate's 1X2 calibration v2 | 41-62% | 4-5% |

- **The band rule is the cause.** 16-35 bands are checked, many with 30-60 matches, where one standard error is
  6-9 points; a band of 30 matches at 50% is more than 5 points off by chance about 58% of the time. So the
  Championship gate's FAIL (research and cagey, and M too) is not evidence that either model is miscalibrated.
- The slope rule is reasonable pooled and for market-shaped forecasts; per league it fails research-shaped
  forecasts up to 27% of the time (Bundesliga, 684 matches).
- The main gate's 1X2 v2 rule works pooled (4-5%) but would fail a perfect model about half the time if applied
  per league.

## 2. Pinnacle itself fails the current gate (19 or 20 of 20 league x period cells)

- On the quoted main line Pinnacle's margin-free probabilities sit near 50%, so the slope is essentially
  unidentified (per-league slopes from -1.8 to +2.8; pooled 1.38 development, 0.78 validation): S0 fails on noise.
- B0 fails in most cells (1-7 failing bands).
- Log loss: Pinnacle beats C6 clearly when pooled (+0.021 development, +0.017 validation), in every league on
  development but in only 2 of 9 on validation (130-260 matches); against M it is level (M is built from Pinnacle's prices), so "better than M" cannot pass.
- Picks: observed no-loss within a few points of Pinnacle's forecast; ROI about -2% (the margin), as expected.

## 3. The log-loss rule cannot see realistic gains per league

Minimum detectable gain at 80% power (AH all lines, per fixture):

| Dataset | Fixtures | D_pow2 vs D | C6 vs C |
| --- | ---: | ---: | ---: |
| One league, development | 684-1,004 | 0.0019-0.0023 | 0.0029-0.0035 |
| Eight leagues pooled, development | 6,875 | 0.0007 | 0.0011 |
| Validation, pooled | 1,305 | 0.0017 | 0.0025 |
| First domestic holdout | ~640 | 0.0024 | 0.0036 |
| First forward holdout | 401 | 0.0030 | 0.0045 |
| Minimum holdout | 300 | 0.0035 | 0.0052 |

The real development gains of past releases were +0.0010 (D_pow2 over D) and +0.0007 (C6 over C): 2-7 times below
what a holdout can detect. The simulation agrees: at true gains of +0.0003 to +0.0012, L0 fails 80-93% per league.

## 4. Revised gates (false fail on the simulation; Pinnacle cells passed, L against C6)

| Version | False fail per league | Pooled | Pinnacle |
| --- | --- | --- | --- |
| G0 current: S0 + B0 + L0 | 99-100% | 97-100% | 1 of 20 |
| S0 + B2 (bands need >5 points AND Bonferroni-clear; calibration only) | 7-11% cagey; 13-32% research | 3-8% | - |
| G2: S0 + B2 + L0 | 83-94% | 35-65% | 2 of 20 |
| G3: S0 + B3 (100+ matches) + L0 | 94-100% | 83-90% | 1 of 20 |
| G4: S1 (slope clearly outside) + B2 + L1 ("no worse") | 5-9% | 3-8% | 20 of 20 |
| G5: G4 + pick-level graded no-loss | 7-12% | 7-11% | 20 of 20 |
| G6: G5 + pick ROI | 9-18% | 11-37% | 19 of 20 |

The price of loosening, from the known-bad models (a miss = a bad model passes):

- Per league, no version reliably tells a moderately miscalibrated model (margin distribution tempered to slope
  about 0.87 or 1.15) from a perfect one. G4 lets it through 15-64% of the time, G5 3-64%, the current
  calibration rules S0 + B0 almost never (because they fail everything). One league's development data is simply too
  small for that resolution.
- Pooled over the eight leagues the loose versions still catch them: G4 and G5 pass the tempered models in at most
  5.6% of repetitions, because the "no worse" log-loss rule sees their cost.
- P-NL (pick no-loss, one-sided) catches over-confidence, never under-confidence (a too-flat model always passes it).
- P-ROI measures the edge against the price, not calibration: a perfect cagey-shaped model fails it 4-35% of the
  time because the prices carry the bookmaker margin. It does not belong in a calibration gate.

## What this means for decisions already taken

- The Championship gate (`championship-ah-no-loss-v1`) would have failed a perfect model with about 90-98%
  probability; its result says nothing about whether the Championship forecasts are calibrated. It was not re-scored
  here under any other rule: choosing a rule after seeing its result on the Championship would be choosing by result.
- Release decisions on the domestic holdouts (300-640 fixtures) can only detect gains of 0.0024-0.0052, so a "not
  clear of zero" log-loss result on a holdout is expected for every realistic improvement.

## Options for Paul (nothing is changed until he decides)

1. Bands: replace the plain 5-point rule with the main gate's v2 test (more than 5 points AND Bonferroni-clear), as
   was done for 1X2 on 11 Nov 2026.
2. Slope: keep 0.90-1.10 where data are pooled; per league either accept 5-27% false fails or use "clearly outside"
   (S1), knowing a moderately miscalibrated model then passes one league's data often.
3. Log loss: for a league-inclusion gate, "no worse" (L1) instead of "better"; for releases, a "better" test on a
   holdout of 300-640 fixtures needs a true gain of 0.0024-0.0052 to be seen with 80% power.
4. Judge calibration pooled across leagues where possible, and per league only for what is per league.

## Adopted (14 Dec 2026)

Paul adopted `release-gate-v2` from these findings (`docs/release-gate.md`). `report.md` section 5 and `adopted_release_gate_v2.json` give v2's decisions on the same draws; sections 1-4 and `results.json` are unchanged (byte-identical on rerun). The study's statistics moved to `release_gate.py`, which the harness runs. Test files: `adopted_decisions.npz` (each repetition's PR #326 rules and v2 decisions, bit-packed), `fixture_championship_simulation.npz` (the Championship's events and first 20 draws) and `fixture_pinnacle.json.gz` (every development and validation match's quote view), all read by `tests/test_release_gate.py`.

## release-gate-v2.1 (15 Dec 2026)

Paul fixed v2's slope rule where the slope cannot be measured (`docs/release-gate.md`). `report.md` section 6 and `adopted_release_gate_v2_1.json` give v2.1 beside v2 on the same draws and Pinnacle views; `adopted_decisions.npz` adds each repetition's v2.1 slope, assessability and gate decision. Sections 1-5, `results.json` and every v2 figure are unchanged (the v2 file's embedded gate definition now records "superseded 15 Dec 2026"). Exactly three figures differ (Bundesliga and Eredivisie perfect model, PrimeiraLiga too-flat model); see `docs/release-gate.md`.
