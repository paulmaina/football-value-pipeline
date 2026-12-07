# Phase 10 step 5: Heads-up FotMob facts

Display only (docs/plan.md, Phase 10 step 5). No pick, rank, tier, label or grade reads these facts. They turn the
Heads-up cell red, green or amber like the other facts, and the weekly "Heads-up vs losses" section reviews them.
A fact gets a say in selection only if it passes step 6's reliability test and Paul approves a role for it.

## Facts

Each fact has a direction relative to the backed side. A side fact that points opposite ways on the two teams is
shown as context, never as a direction. A stale side (v1's staleness rule) gives no side fact.

| Fact | Feature (FotmobFeaturesV2) | Against the backed side | For the backed side |
| --- | --- | --- | --- |
| xi_value | expected XI value / usual XI value | its XI weakened (≤ 0.8895), the opponent's not | the opponent's XI weakened, its own not |
| squad_gap | log XI value ratio | opponent's XI worth ≥ 8.9x its own (\|log\| ≥ 2.1854) | its XI worth ≥ 8.9x the opponent's |
| travel | km since the last match; UCL/UEL away match ending within 4 days | it travelled ≥ 785.5 km or made the trip, the opponent did neither | mirror |
| xg_form | expected points from the shot map minus points won (shrunk over 4) | it has "results above xG" (≤ −0.3385), or the opponent "results below xG" (≥ 0.3469) | mirror |
| second_half | second-half minus first-half goal difference per match | it "fades after the break" (≤ −0.75), or the opponent is "strong after the break" (≥ 0.75) | mirror |
| dominance | F-dominance (a): performance rating minus result rating | its "results flatter performance" (≤ −0.1353), or the opponent is "out-playing results" (≥ 0.1725) | mirror |
| referee | the referee's shrunk home-win share minus the competition's | away-leaning (≤ −0.0834) when backing home, home-leaning (≥ 0.0887) when backing away | the other way round |
| weather | temperature, wind speed, precipitation, snow | context only: ≤ 0 °C or ≥ 28 °C, wind ≥ 8, rain ≥ 1.1 mm, any snow | |

The facts read no result of the match itself. The referee and the weather are read only from the fixture's stored
record when it was captured before kickoff and before the run's clock. That is the match named by the absences
capture, so until a capture exists they stay missing. The backtest's weather is the conditions at the match (plan
step 2), so step 6 cannot test weather and it stays context.

## Thresholds

`scripts/heads_up_fotmob_thresholds.py` sets every threshold as a percentile of the feature's own distribution, with
these inputs:

- the development period's domestic matches (eight leagues, 1 Aug 2023 to 30 Jun 2025: 5,456 matches, 4,743 with
  both sides fresh), each taken at the start of its match day;
- the 10th and 90th percentiles for two-tailed facts, the 10th for a weakened XI, and the 90th of |log ratio| for
  the squad gap;
- for weather, the 2.5th and 97.5th percentiles of every stored block before 16 Jan 2026. The development period
  has no weather block.

No result, price or graded pick was read (`thresholds.json`, `reads_outcomes: false`). The thresholds were fixed on
7 Dec 2026, before step 6 read any outcome. Share of development sides at or beyond each threshold:

| Fact | Low | High |
| --- | --- | --- |
| xi_value | 0.100 | |
| squad_gap | | 0.100 |
| travel | | 0.100 |
| xg_form | 0.100 | 0.100 |
| second_half | 0.131 | 0.125 |
| dominance | 0.100 | 0.100 |
| referee | 0.100 | 0.100 |

The second-half feature is a mean of whole-goal differences, so its values are discrete. The inclusive thresholds
therefore cover slightly more than a tenth of sides.

## Live check (no output written)

The facts were recorded for the 29 fixtures of the 6 Dec 2026 forecast, at that run's clock, with the real export,
alias file and training histories:

- 26 fixtures were computed (the eight leagues and UCL).
- 3 were stale: Tottenham v Arsenal, Ath Bilbao v Real Madrid and Ath Madrid v Betis, whose latest league matches
  were not yet in the store.
- None was unmapped once the forecast's model names were used, as record() uses them.
- With the home side backed, 26 of the 29 fixtures carried at least one fact: second half 18, dominance 12,
  xg_form 9, travel 8, xi_value 4, squad_gap 2.
- No referee or weather was known, because no fixture had a pre-kickoff capture before that run.
- Opposite-pointing pairs were shown as context.

Most cells will flag something. That follows from the design: seven facts, each at about a tenth of sides on each
team. In this one run, the second-half swing was also more spread than in development (|swing| ≥ 0.75 on 25 of 58
sides, against about a quarter), partly because UCL fixtures use UCL windows. The stored half-time goals add up to
full-time goals in every season: 22 mismatches in 20,550 side-matches, none in 2026/27. The thresholds stay as
declared. Step 6 tests each fact on its own, and only a fact that passes can get a say.
