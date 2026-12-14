# Master fill policy (b): replay and before/after

Report only. Written by `scripts/research_fill_release_check.py` with the research-fill floor live (`master_shortlist_config.json` `research_fill.min_market_no_loss` 0.75). Run on Windows (Python 3.14.8).

## Earlier runs replay under their own rule

Every archived run of the previous master live alone (versions v18, v19 and v20), replayed with today's code and config (the floor live) from its own recorded decision rows and settings. None recorded a floor, so none is applied.

**Before vs after the release**: the same runs replayed on the same machine with the code before this release (commit 737fece12, no floor anywhere) and with this release's code, master file (as the forecast runner writes it) and summary compared byte for byte: 34 of 34 byte-identical.

**Against the archive**: the replayed master compared with the archived file, byte for byte and within the workflow check's tolerances (**values**). The archived files were written on the forecast runner; a replay on another machine, Linux CI included, can differ in the last digit of some floats (the same noise with the code before the release), so the archive is matched on values. Summary likewise.

34 of 34 runs replayed (0 without recorded decision rows); floor applied in 0; master byte-identical with the archive in 0, same values in 34; summary identical in 0, same values in 34.

| run (UTC) | snapshot | version | before vs after (bytes) | master vs archive | summary vs archive |
|---|---|---|---|---|---|
| 2026-11-29 14:34 | e4ba4c240bb7905a | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-11-30 15:42 | 6532fbc930e92ea6 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-11-30 15:56 | 5d3b66ab099ae982 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-11-30 17:26 | 1c00cd55d67576b6 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-11-30 18:49 | c33267781bdf162b | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-02 00:30 | 41f70328f7eca62e | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-03 05:36 | 9e73eccb01e322cd | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-04 06:22 | fdfc2e17ef38103f | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-04 16:47 | 7a723fd7166c311b | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-05 10:37 | 3e54872cbb5fee65 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-05 14:48 | b983dc41bc1d4758 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-06 10:43 | 19200cd050050eda | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-06 14:42 | 4e930c48e895b7d0 | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-07 17:32 | 739f798e138ed73e | master-new-fill-rule-v4-live-v18 | byte-identical | same values | same values |
| 2026-12-08 01:20 | 74f1f40ec5bdaee1 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-08 16:37 | fa5ce6910437721e | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-08 17:12 | c3e4b1370dd55ea9 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-09 08:49 | f0cd67614c025a14 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-09 17:06 | a18fc1dd99a78e41 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-09 19:29 | e68e6f0e2ea742c1 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-10 07:54 | d6da8063a4979303 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-10 13:49 | 3ba1ef271b1a61ae | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-10 17:13 | c3fb2df8fa072ff0 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-10 21:25 | d38d91313f6b04d9 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-11 08:14 | 30f8a06c30d243c3 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-11 18:30 | 6972636724ba768b | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-11 22:29 | 0d89880978186fc3 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-12 06:16 | c16f29e67dfd84c5 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-12 13:33 | 8900eb500c537fd3 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-12 21:06 | 37c3deecbc91a74d | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-13 06:40 | d7a1372e37336aee | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-13 12:25 | de9b00cde11abb38 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-13 20:34 | a4f83a638b2d3f77 | master-market-ratio-v1-live-v19 | byte-identical | same values | same values |
| 2026-12-14 16:00 | 1cae94bc4999b384 | master-asian-handicap-only-v1-live-v20 | byte-identical | same values | same values |

## Before and after on the archived runs

83 archived v28 runs (2026-11-03 to 2026-12-14), each rebuilt from its own forecasts at its own clock under today's list rules, then the live Asian-handicap-only master without and with the floor 0.75 (this release's code). No result is read.

| | picks | picks per run | runs short of 15 | research-filled slots | per run | research offers refused |
|---|---|---|---|---|---|---|
| before (no floor) | 816 | 9.83 | 49 | 76 | 0.92 | 0 |
| after (floor 0.75) | 780 | 9.40 | 49 | 21 | 0.25 | 511 |

Runs whose picks change: 24 of 83.

PR #328 (`evaluation/research_fill_policy/`), which applied the same rule by wrapping the selection: policy (a) 816 picks, 76 research fills; policy (b) 780 picks, 21 research fills: the same as this release's code.

