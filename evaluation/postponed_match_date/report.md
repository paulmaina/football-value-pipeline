# Rayo Vallecano v Athletic Club: a postponed match with the wrong date, not a phantom fixture

15 Dec 2026. Data check plus one proposed guard. No archived snapshot, model, list rule or grade was changed. The
date comparisons read dates and team names only; no holdout forecast or score was computed.

## Answer

**The match was played on 9 December 2026, as forecast. The wrong record is the date in
`.football_cache/2627_SP1.csv`.** It is a round 8 match postponed from 10 October. football-data.co.uk added the
result after it was played but under the original date.

| Evidence | What it shows |
| --- | --- |
| `2627_SP1.csv` in git | The 0-5 row first appears in commit 538cb528c, 10 Dec 2026 08:52 UTC. It is the last line of the file, after the 7 Dec matches. Earlier versions have no result for the pair |
| BBS observations | 26 Nov: `scheduled`, round 8, kickoff 9 Dec 19:00 UTC, no score. 9 Dec 21:43 UTC: `finished`, 0-5 |
| FotMob (match 5868088) | Round 8, kickoff 9 Dec 19:00 UTC |
| football-data.org (564698) | Kickoff 9 Dec 19:00 UTC, `FINISHED`, 0-5 |
| Archived runs | The snapshots of 11 Oct (2fd31d33722311d8, bdc690a8c70643c9) hold the fixture at its original kickoff, 10 Oct 12:00 UTC; it was never graded for that date |

The missing Pinnacle price is not evidence against the match. In all three runs of 8 Dec no La Liga fixture was
priced (0 of 2; Elche v Sevilla had no price either).

So the three forecasts and the grade are correct and should stay.

## Other fixtures affected: none

Same league, season, home side and away side, with a date in the CSV that differs from another source:

| Compared with the CSVs | Matches compared | Wrong date |
| --- | ---: | ---: |
| FotMob store, 9 domestic leagues, 2026/27 | 1,273 | **1** (this match) |
| FotMob store, 9 domestic leagues, 2023/24 to 2025/26 | 9,776 | 0 (one is a day apart: NAC Breda v Heerenveen, May 2026) |
| football-data.org verified results, 7 leagues, 2026/27 | 504 | **1** (this match) |
| BBS, five big leagues, 2026/27 (its own report) | all mapped | **1** (this match) |

- 2021/22 and 2022/23 are not in the FotMob store and were not compared.
- No pair appears twice in one season inside any CSV (17,751 rows).
- FotMob also has 22 later matches of a pair that had already met that season. All are Championship and Eredivisie
  **play-offs**: 8 in 2023/24, 8 in 2024/25, 6 in 2025/26. They are separate, genuine matches.
- Six fixtures in `prediction_grades.csv` have a second row with a superseded kickoff, 1 or 2 days from the real one
  (Toulouse v Troyes, Paris SG v Lyon, Nice v Rennes, Lorient v Brest, Lyon v Angers, Nacional v Académico de Viseu).
  Each is graded once, at the right kickoff; the superseded row is `UNVERIFIED_FIXTURE_OR_RESULT` or
  `DUPLICATE_RESULT_IDENTITY`. The existing grading check already handles ordinary reschedules.

## Does the result enter training or the form twice?

**Training: no.** `combined_training_history` and the API-Football merge both refuse a second result for the same pair
and season. From 9 Dec 21:43 UTC the only copy was BBS's, dated correctly. Once the CSV row arrived it replaced that
copy, with the wrong date. 2,062 La Liga training rows, one of them this match.

**Research form: yes, for Rayo Vallecano.** The last-ten form merges the training history with ESPN's results and
recognises a match by day, venue and score. The two copies had different days, so both stayed. Counted from the frozen
inputs of the 13 runs from 10 Dec 13:49 to 14 Dec UTC, whose goal rates replay exactly:

| Fixture | Runs | What the form held | Effect on the research goal rates |
| --- | ---: | --- | --- |
| Villarreal v Rayo Vallecano (12 Dec) | 8 | The 0-5 twice (9 Dec from ESPN, 10 Oct from training) | None: the rate uses Rayo's away matches, and this was a home match |
| Deportivo La Coruña v Athletic (13 Dec) | 10 | Once, as a 10 Oct match instead of Athletic's latest | 1.235 to 1.222 home, 1.485 to 1.481 away when dated correctly |

The wrong date does more harm than the double count:

- **FotMob features.** The feature builder found no FotMob match near 10 Oct, called Rayo stale, and Villarreal v Rayo
  Vallecano fell back from C6S2 to C6 in all 8 runs. Without the wrong row it had fresh features (run of 10 Dec 07:54).
  Since Rayo's 12 Dec match the row has dropped out of Rayo's last eight, so Rayo is "fresh" again but without its 9 Dec match;
  Athletic has been in that state throughout.
- **Dixon-Coles fit.** The match is weighted as two months older than it is. Today that moves a La Liga goal rate by at
  most 0.010 (median 0.0005, all 380 pairs).
- **Picks downstream.** Both fixtures were on the lists and the master (4 runs for Villarreal, 3 for Deportivo). The
  lists were not replayed, so whether any pick would differ is not known.

## Reported figures that include the grade

The grade is right, so these figures are right. They are listed because the question was asked.

| Figure | With | Without |
| --- | ---: | ---: |
| `metrics.json` and `pipeline_health.json` `prediction_fixtures_graded`; README "(n=748)" | 748 | 747 |
| `metrics.json` `prediction_1x2_multiclass_brier`; README "0.5725" | 0.572531 | 0.572454 |
| `prediction_grades.csv` (and the performance workbook, which reads it): La Liga graded | 89 | 88 |
| `prediction_grades.csv`: week 2026-W50 graded | 109 | 108 |

`verified_results.json` holds its result, and `price_edge_v27/correction_monitoring.csv` holds one row for it as
`EXCLUDED` (no usable price), so it is in no cagey calibration figure. It had no price, so it was on no list: it is in
no shortlist, master, cagey, research, Lucky_Picks, return or CLV figure.

## Why not "don't forecast or grade a pairing that already has a result this season"

- It would not have stopped these forecasts: on 8 Dec no source had a result for the pair.
- It would have removed a correct grade.
- It would block genuine play-offs: 22 in the last three seasons.
- It would leave the wrong date in training, which is what affected later forecasts.

## Proposed guard

In `bbs_integration.py`, the loader that the live forecast and the FotMob feature builder share. A football-data.co.uk
row is moved to the day BBS saw the match played when **all** of these hold: same domestic league, season, home and
away side; exactly one such row and one finished BBS match; the same verified final score; BBS's date is later; and BBS
lists no match on the CSV's own date. Score, prices and row count stay as they are, `primary_date` keeps the original
date, and the run's diagnostics count it (`bbs_dates_corrected`). Every other disagreement is held and reported as
before. If football-data.co.uk corrects its file, the guard does nothing.

On the current cache it changes 1 of 10,224 rows: this one. It takes effect at the first BBS collection after merging.

**It changes forecasts slightly**, because training inputs change: La Liga goal rates as above, and the form and FotMob
features of Rayo Vallecano and Athletic. It is a data correction on the same footing as the research v2 to v4
correctness fixes, not a model or rule change, and it has not been through the release gate.

## Not covered

The first two points were closed on 16 Dec 2026: see `fotmob_check.md`.

- **BBS covers five big leagues.** Championship, Eredivisie, Primeira Liga and Süper Lig have no such guard. They have
  no affected match today.
- **Readers of the raw CSV keep the wrong date**: the evaluation harness and the C6 live fits. For the harness this
  matters once: dated 10 Oct the match counts as `retrospective`, while its real date puts it in the locked forward
  holdout 2, so a plain run can read it. Those files are in the harness fingerprint, so this needs its own decision.
- **Replays at a clock between 10 Oct and 9 Dec** read the result before it was played, because the CSV is not
  point-in-time. Archived runs keep their own frozen inputs and are unaffected.
