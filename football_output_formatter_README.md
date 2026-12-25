# Football Output Formatter

Keep `format_football_output.py` next to your V2 model script.

The formatter reads the existing `football_output_v2` directory and creates a
separate `football_output_v2/readable` directory. It never rewrites the model's
raw CSV/JSON files.

## Run

```powershell
python format_football_output.py
```

Or specify folders:

```powershell
python format_football_output.py `
  --input-dir football_output_v2 `
  --output-dir football_output_v2\readable
```

Show more scorelines in each match report:

```powershell
python format_football_output.py --top-scorelines 8
```

Hide technical appendices:

```powershell
python format_football_output.py --no-technical
```

## Main outputs

- `EPL_report.md` — per match: the research and cagey views side by side, each view's no-loss on the
  quoted Pinnacle AH lines, the lists, the master's verdict on every Pinnacle offer; the production model
  last, as a labelled benchmark (display only).
- `EPL_predictions_readable.csv` — one row per fixture: both views, the lists, the best offer's verdict, the
  cagey tier's safest AH line, then the benchmark columns.
- `EPL_scorelines_readable.csv` — ranked scorelines per fixture with a Model column (research, cagey, benchmark).
- `EPL_backtest_bets_readable.csv` — generated when a V2 backtest bet file exists.
- `README.md` — definitions for common model terms.

The raw `football_output_v2` files remain the source of truth.

# The two workbooks

Both workbooks share one theme (`excel_book.py`): a title line on every sheet with
the run time in Nairobi time (EAT, UTC+3) and the CSV that keeps the full columns,
native Excel tables with their own filters, banded rows, frozen header rows and
lead columns, number formats (odds 2 dp, probabilities as %, returns with a sign)
and colour cues (tiers safe / fill / risky fill; flags such as "research strongly
disagrees" and "unvalidated view"; wins green, losses red). Blank inputs show a
short reason ("no Pinnacle quote", "not graded yet"), never a silent blank.

`league_predictions.xlsx` (`predictions_workbook.py`): Master shortlist, Old master
(shadow) with the same columns, Value shortlist, Cagey tier, then one tab per
league. The master tabs read the run bundle's raw master files: tier, cagey and
research no-loss chances, the research gap, labels, a short inspection note for
flagged picks, list overlap, quote time and a re-check reminder.

`football_performance_report.xlsx` (`performance_report_layout.py`) answers "how are
the picks doing?" for the live master and Lucky_Picks, side by side, on Asian
handicap picks only:

| Sheet | What it shows |
| --- | --- |
| Dashboard | Per list: a one-line verdict ("Too early to judge (34 graded; needs about 150)"), graded picks, won / refunded / lost, no-loss rate against predicted, units and return per bet (1-unit stakes at the Pinnacle price), raw CLV and the current run of wins or losses, since tracking started and for the last 7 days; each Lucky set as one multibet beside the same picks as singles; then how close each review (LUCKY PLUS-LINE, HEADS-UP, CHAMPIONSHIP) is to being due |
| Schedule | What you have to do and what to look out for (`schedule.py`): what is firing now, then, soonest first, the fixed dates of `schedule.json` and the next checks and reviews of the trigger table, with a status (Now, Overdue, Today, This week, Coming) as of the review; how many things to do this week above it, the routine below it |
| Picks & Results | Every pick, newest kickoff first; the same bet at the same price on both lists is one row |
| Losses | Every lost and half-lost pick with its goal margin and a plain reason, and the losses by reason and line group |
| Weekly | Per week and list: graded, won / refunded / lost, units, return per bet, and a running-total chart; then each Lucky set as one multibet beside its picks as singles |
| Breakdowns | By line group, exact line, price, league, Lucky draw group, master tier and Heads-up, with 95% ranges; a group under 30 graded picks is grey and marked "too few to judge" |
| My Bets | How to record the bets you place; your own private copy shows them (below) |
| Reviews | Every trigger and review (`trigger_table.py`): what it watches, how far it is, when to expect it and what you would change if it fired |
| Technical | Calibration, closing prices, model monitoring, data health and model activity |
| Guide | What the words mean |

**Tracking start.** The workbook shows the picks of forecast runs from the first
one generated at or after `tracking_from_utc` in `performance_workbook_config.json`
(16 Dec 2026); until that run exists every sheet says tracking has not started.
Earlier picks stay in the graded files, the weekly report and the studies. The same
file holds the two thresholds (150 graded picks for a verdict, 30 for a group).

**Raw CLV.** The review writes the totals of the picks shown here with the CLV
scoreboard's other groups. A pick in a locked test period has no CLV of its own
("in totals only"), as in every other report.

**My Bets is private.** This workbook is committed to a public repository, so it
never holds a placed bet (`workflow_checks.py reports` refuses one that does). Record
a Lucky treble you placed with `python bet_ledger.py lucky --stake 100 --odds 1.90`,
and other bets as in `docs/recommendation-and-bet-tracking.md`. Then
`python performance_excel.py --my-bets` saves the same workbook with My Bets filled
in to the git-ignored `football_output_v2/.football_bets/`.

On the Technical sheet each release's status comes from its live switch when the
workbook is built (`master_shortlist_config.json` live, `research_config.json`
live.domestic and live.european): "Live (...)", or "Rolled back to ..." with the date
of the first forecast run after the switch. While two masters run, the compared
master's status adds the state of its rollback check.

The layout refreshes with the existing formatter and forward-review workflow.
No new command, API request or dependency is required. Close the workbook in
Excel before regenerating it.

