# A2 against C6S2 under release-gate-v2.1: development and validation

Paul, 15 Dec 2026. A2 (PR #325: C6S2's supremacy scaled by 0.896 with the expected total kept, then an unbounded AH
no-loss calibration step per family and C6S2 group, both fitted on development only) was to be declared against
C6S2 as a release-gate-v2.1 **improvement** claim. Paul's terms: run the gate on development and validation first;
if the pooled gain is not clear of zero, stop and report. Holdout chosen by Paul (15 Dec 2026) if it had been reached:
the locked holdout (Eredivisie, Primeira Liga, Süper Lig, 16 Jan to 10 Oct 2026). Development and validation scope:
the eight harness leagues (Paul, 15 Dec 2026). The Championship is not in the harness.

**Result: the pooled development and validation gain is not clear of zero, so the improvement claim stops here.**
No declaration was written and no holdout match was read. `evaluation_harness.validate_v2_evidence` refuses an
improvement declaration whose evidence does not show a gain clear of zero. Nothing live changes.

## The run

```
python evaluation_harness.py --output <dir> --no-loss-candidates C6S2 A2 --release-gate A2:C6S2
```

- Locked historical run at `0cec72e8e`, the commit that registers both candidates (`NO_LOSS_CANDIDATES`). That SHA
  is recorded in `release_gate.json` and predates a rebase onto main; the same commit on main is `675e0cc74`. The
  rebase changed no scoring code (harness, gate, research or FotMob modules, config). The FotMob export on main has
  moved on since, so a rerun today reads newer data.
- `release_gate.json` (sha256 `287474e74cfb94a846b2bf12ed83b9122040ef83a50c72e58a00dc34b00252eb`) and `results.json` are
  the run's own files. The large per-fixture CSVs are not committed; the command rebuilds them.
- Both candidates read C6's walk-forward fits, the FotMob export (C6F2xg's xG family under its frozen development fit;
  no stored match of a domestic or the European holdout) and their frozen parameter files, sha256-checked:
  `evaluation/research_no_loss_model/c6s2_frozen_parameters.json` (`e648cb2a...`) and
  `evaluation/research_calibration_fix/frozen_parameters.json` (`e892db9b...`). No odds.
- How the gate reads them, as v2.1 defines it (Paul, 15 Dec 2026):
  - Log loss (c) is AH all lines on each grid. The calibration step never enters it, so (c) measures the supremacy
    scale alone.
  - Calibration (a), the per-league warnings (b) and picks (d) read each forecast's no-loss on the gate's events,
    after its frozen step (`gate_no_loss` on the calib rows).
- **Reproduction:** on every fixture both this run and PR #325's build scored (development 6,875, validation 1,305,
  retrospective 1,437), the harness's C6S2 and A2 margin distributions equal PR #325's exactly (largest absolute
  difference 0.0), and every fixture's calibration step is identical (9,617 of 9,617 for each). Fixture counts
  differ slightly at the edges: the harness scores 278 fixtures that PR #325's build left out (168 development, 98 validation, 12 retrospective), and PR #325 built 142
  retrospective fixtures this run's end leaves out.

## Verdict (release-gate-v2.1, improvement claim)

Period bookmaker Pinnacle; eight leagues; A2's calibrated no-loss against C6S2's.

| Scope | Fixtures (log loss) | Gain, baseline minus candidate, AH all | 95% interval | Clear of zero | Smallest detectable gain (80%) |
| --- | --- | --- | --- | --- | --- |
| Development | 6,959 | −0.00006 | −0.00095 to +0.00098 | no | 0.00140 |
| Validation | 1,354 | −0.00013 | −0.00215 to +0.00226 | no | 0.00317 |
| **Development + validation** | **8,313** | **−0.00007** | **−0.00092 to +0.00080** | **no** | 0.00125 |

The step 1 precondition fails (`improvement_evidence.gain_clear_of_zero` false). The other parts are reported for
information. Under an improvement claim they would not have opened the holdout either.

| Scope | Events / matches | A2 slope (interval width) | C6S2 slope (width) | Bands failing (of checked) | Picks: observed − predicted (95%) | Pick return (95%), never gating |
| --- | --- | --- | --- | --- | --- | --- |
| Development | 72,034 / 6,875 | 1.010 (0.16) | 0.783 (0.14) | 0 of 28 | +1.2 pts (+0.3 to +2.1) | −0.4% (−1.5% to +0.7%) |
| Validation | 13,630 / 1,305 | 1.003 (0.32) | 0.843 (0.28) | 0 of 20 | +0.2 pts (−2.5 to +2.9) | −1.4% (−4.8% to +2.2%) |
| Development + validation | 85,664 / 8,180 | 1.009 (0.14) | 0.793 (0.13) | 0 of 29 | +1.1 pts (+0.2 to +1.9) | −0.6% (−1.7% to +0.6%) |

- **Calibration:** A2's no-loss is well calibrated (pooled slope 1.01). C6S2's is too sharp (0.79), as PR #325 found.
  A2's step was fitted on development, so development is in sample for A2. C6S2's frozen step read matches before
  16 Jan 2026, so validation is in sample for C6S2 and out of sample for A2.
- **Per-league warnings** (reported, never gating):
  - No league's slope is clearly outside 0.90–1.10.
  - Statistically clear bands: Süper Lig in development; LaLiga and Süper Lig pooled and in validation.
  - Lowest league slopes, pooled: Bundesliga 0.77 and Süper Lig 0.79.

## What it means

- A2's gain in PR #325 came from its calibration step. On AH all lines log loss, the gate's primary metric, the
  supremacy scale alone is about zero.
- Under v2.1 an improvement needs that gain, so A2 cannot be declared as an improvement on this evidence.
- A2's calibration does fix C6S2's overconfidence on the gate's events (slope 0.79 to 1.01, no band failing, picks
  not overconfident).
- What to do with that is Paul's decision. Any new claim needs a new declaration before any holdout match is read.
