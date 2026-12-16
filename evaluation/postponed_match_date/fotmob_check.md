# Result dates checked against FotMob: the leagues BBS doesn't cover, and the harness

16 Dec 2026. Follow-up to `report.md` (PR #342). Data integrity only: no model, list or grading rule changed. The
comparison reads dates, team names and final scores; no holdout forecast or score was computed and no ledger changed.

## Answer

- **The four leagues BBS doesn't cover: no row moves.** 5,174 results of the Championship, Eredivisie, Primeira Liga
  and Süper Lig (2023/24 to 2026/27) were compared. One is a day apart and is held (below).
- **The harness: one row moves**, Rayo Vallecano v Athletic Club, 10 Oct to 9 Dec 2026. It is also the only match whose
  holdout status changes.
- 11,135 rows of all nine domestic leagues were compared. The 6,702 rows of 2021/22 and 2022/23 can't be checked: the
  FotMob store starts in 2023/24.

`python result_dates.py` prints this list.

## Rows that differ from FotMob

| Match | football-data.co.uk | FotMob | Result |
| --- | --- | --- | --- |
| LaLiga 2026/27, Rayo Vallecano v Athletic Club (5868088) | 10 Oct 2026 | 9 Dec 2026 | **Moved.** In live training BBS already moves it (PR #342) |
| Eredivisie 2025/26, NAC Breda v Heerenveen (4815529) | 10 May 2026 | 11 May 2026 | **Held**: one day apart |

NAC Breda v Heerenveen was not postponed. It was abandoned about eight minutes from the end on 10 May and finished on
11 May ([SC Heerenveen](https://www.sc-heerenveen.nl/nieuws/uitwedstrijd-tegen-nac-breda-definitief-gestaakt-duel-maandag-uitgespeeld-in-heerenveen),
[NOS](https://nos.nl/artikel/2613846-nac-degradeert-uit-eredivisie-duel-met-heerenveen-gestaakt-vanwege-vuurwerk)).
FotMob's time is the restart, so 10 May is the right match day. It lies inside the 16 Jan - 10 Oct holdout on either
date.

## The rule

`result_dates.played_dates` moves a row to FotMob's kickoff day (UTC) only when all of these hold:

- same league, season, home side and away side, and the same final score;
- FotMob has no match of that pairing within one day of the published date, and exactly one with that score
  (play-offs repeat a pairing);
- the results file holds the pairing once that season;
- in live training, FotMob's kickoff is before the run's clock.

The score, prices and number of rows never change, and `primary_date` keeps the published date. The one-day limit is
the only addition to the requested rule. Its cost: a match postponed by a single day keeps its published date.

## Where it applies

| Reader | Leagues | If the FotMob export is unreadable |
| --- | --- | --- |
| Live training history (`bbs_integration.combined_training_history`) | Championship, Eredivisie, Primeira Liga, Süper Lig; BBS verifies the rest | The published dates stay, with a warning |
| `historical_benchmark.load_history`: the harness, the offline studies and the live C6 and CE3n fit builders | All nine domestic leagues | The run stops |

Live forecasts are unchanged today: the training histories of the four leagues are identical with and without the
check. A run's diagnostics count a moved row as `fotmob_dates_corrected`, and a harness run's coverage as
`<league>:postponed_date_corrected`.

## Holdout status

| Match | Run | Before | After |
| --- | --- | --- | --- |
| Rayo Vallecano v Athletic Club | Plain (ends 9 Nov 2026) | `retrospective`: trained on and scored | Outside the run; locked once the run end passes 9 Dec |
| | First forward holdout (11 Oct - 1 Dec 2026) | `retrospective`: training only | Outside the run |
| | Forward holdout 2 (from 2 Dec 2026) | `retrospective`: training only | `holdout` |

- No earlier score is affected: the row reached the file on 10 Dec 2026, after the last holdout run (8 Dec 2026).
- Development and validation end on 15 Jan 2026, before either date, so their results don't change.
- The setup fingerprints change because scoring code changed. They are recorded in
  `evaluation/holdout_ledger_notes.md`. Locks are per candidate, so every scored candidate stays locked.

## Live C6 fit

The live fit builders use the same loader, so their next window (28 Dec 2026) takes the right date. Published windows
are final and stay as they are. Size of the effect, from a local build of the window of 14 Dec 2026 on the same
10,699 matches with each date:

| Parameter | Published date | Corrected date |
| --- | ---: | ---: |
| rho | -0.01238 | -0.01241 |
| delta | 0.06470 | 0.06453 |
| slope | 1.13274 | 1.13329 |

CE3n's effect was not measured; it reads the same results through the same loader.
