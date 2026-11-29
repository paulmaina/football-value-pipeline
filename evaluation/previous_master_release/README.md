# Previous master back live alone: replay proof (28 Nov 2026)

Paul, 28 Nov 2026: the previous master (`master-new-fill-rule-v4`) is the only master list (`master_shortlist_config.json`
`live` "previous", live version `master-new-fill-rule-v4-live-v18`), with no shadow list.

`scripts/previous_master_replay.py` replays every stored run since the strong release (23 Nov 2026) through the new
live path (`master_shortlist.refresh` under live "previous"), on Linux (GitHub runner, Python 3.14, as the forecast
runs), and compares the written `master_shortlist.csv` with the run's stored `master_shortlist_new.csv` (the previous
master, in shadow then).

- `replay_check.json` (`--decisions recorded`): each run's own decision rows, as the pipeline wrote them right after
  its lists and master (`raw/shortlist_history/conservative_decisions_<stamp>.csv`), so nothing upstream of the master
  is recomputed. **17 of 17 runs identical**: every pick (fixture, kickoff, market, side, line, price, rank, tier,
  labels and every label flag; 180 picks) and every nominated offer and decision (612 rows); no shadow file or shadow
  summary key written (seeded copies removed); rows and summary carry `master-new-fill-rule-v4-live-v18`. On the same
  decisions, the live file equals the shadow writer's output (`master_reconciliation.write_shadow`, unchanged) on every
  row and all 62 columns. The 23 Nov 06:15 run predates the strong release (the previous master was live, no shadow
  file) and is listed without a comparison.
- `rebuild_check.json` (`--decisions rebuild`): the decision rows rebuilt from each run's frozen forecasts with its
  recorded switches. 14 of 17 identical; the other 3 (25 Nov 14:22, 27 Nov 16:30, 28 Nov 14:32) are exactly the runs
  whose cagey tier itself does not rebuild to the stored one (`upstream.cagey_tier_matches` false), on main's code as
  on this branch. The master is identical to the shadow rule on those rebuilt decisions too. The rebuild drift is
  upstream of the master and not caused by this change; the recorded-decision replay above is the proof.

Graded history: on the same clock and results cache, the branch's weekly review writes a `master_shortlist_picks.csv`
byte-identical to main's, and leaves `master_shortlist_old_picks.csv` and `master_shortlist_strong_picks.csv` exactly
as committed.
