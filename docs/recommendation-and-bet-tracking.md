# Recommendation history, latest picks and actual placed bets

The existing immutable pre-kickoff snapshots already store generation/capture
times and prices. The latest-view selectors do not include every older pick.
Keep three separate views rather than infer execution from a prediction.

## All captured recommendations

`football_output_v2/performance/price_edge_v27/all_recommendation_generations.csv`
contains both lists' captured recommendations, each graded from its own actual
quoted price after verified regulation results are available. An earlier pick
remains here when its line changes, its group disappears, or a later run drops it.
Each row has its generation, capture, snapshot, list and stable recommendation ID.
Identical re-uploads of a generation deduplicate. Preserve all eligible captures;
post-cutoff uploads are not made into forward observations after the event.
The five research text columns (`recommendation_history.SNAPSHOT_ONLY`) are left out
of this file since 22 Dec 2026: each generation's snapshot already holds the same
text, and with it the file was near GitHub's size limit.

The summary/report adds `recommendation_history` counts and hypothetical flat-unit
returns. Repeated generations of a fixture and overlapping lists are correlated,
not independent samples or proof multiple bets were placed. Do not pool them
as actual account ROI or use their raw row count as distinct-match evidence.

## Latest model-evaluation view

Existing `picks.csv`, `cagey_tier_picks.csv`, latest-view summary figures and review
flags retain their existing semantics. The all-generation report is additional;
it does not silently replace latest evaluation with repeated exposure.

## Private user-recorded placed bets

### A Lucky treble

```sh
python bet_ledger.py lucky --stake 100 --odds 1.90
```

Add `--bet 2` or `--bet 3` for the set's other trebles, `--currency` for a stake that
isn't in KES, and `--bookmaker` for a bet you didn't place at Pinnacle. The command needs Python alone, none of the pipeline's packages.

1. It fetches `main` and reads the newest forecast run's Lucky set from there, never
   from the files on your computer. If `main` can't be reached, it says so and stops.
2. It shows the treble, its legs, their kickoffs in Nairobi time, your stake, and your
   odds beside the listed ones. It warns when you already recorded that treble.
3. It saves only when you answer yes, and not once the first leg has kicked off.

The legs are copied into `<output-root>/.football_bets/placed_trebles.json` as they are
at that moment (`treble_ledger.py`). A set that changes later doesn't change your record.

It is settled with the Lucky multibet's rules (`lucky_multibet.py`): a refunded leg
counts as 1, and half wins and half losses count in part. The listed prices are scaled
so that they multiply to your odds: each is raised to the same power, so a short price
moves less than a longer one and none falls to 1 or below. A lost leg loses the treble at
once, whatever the others do. A postponed leg without a result a day after its kickoff
counts as refunded, found as the weekly report finds it.

At Pinnacle a leg is also refunded when its match starts more than 12 hours after the
listed time, whatever the result: its rule 3. A single bet with `bookmaker` "Pinnacle"
gets its stake back in the same way. A bet anywhere else is settled on the match when it
is played.

At Pinnacle an abandoned match is refunded too, unless it is completed within 12 hours of
its kickoff. If the referee ended it after at least 85 minutes, the result stands: its
soccer rule 2. No source gives the minute, so add such a match to `abandoned_matches.json`
in the project's main folder, and the next review grades it on that score:

```json
{"league": "Premier League", "home_team": "Northtown", "away_team": "Southport",
 "kickoff_utc": "2027-01-16T15:00:00Z", "ended_minute": 88, "score": "2-1",
 "source": "https://..."}
```

The entries go between the brackets of `"matches": []`. An `ended_minute` below 85 refunds
the bet, for an abandoned match no source names.

### Single bets

Initialize a local ledger (the default root is `football_output_v2`):

```sh
python bet_ledger.py init
python bet_ledger.py add --file football_output_v2/.football_bets/placed-bet.json
```

An example `placed-bet.json` structure (replace every example value with your own
actual entry; this file does not place a bet):

```json
{
  "bet_id": "your-ticket-id",
  "placed_at_utc": "2026-11-06T12:00:00+00:00",
  "league": "Premier League",
  "home_team": "Home team",
  "away_team": "Away team",
  "kickoff_utc": "2026-11-07T15:00:00+00:00",
  "market": "Over 1.5",
  "bookmaker": "your bookmaker",
  "offered_decimal_odds": 1.5,
  "stake": 100,
  "currency": "KES",
  "per_stake_cost": 0
}
```

`--root <output-root>` supports other output locations. Put any JSON import file
inside the ignored `.football_bets/` directory too, not in a public repository
folder. The ledger is `<output-root>/.football_bets/placed_bets.csv`. Nothing is
automatically marked executed. Add one unique ticket ID per actual bet. Market
labels determine AH side/line; prices/stakes must be finite and positive,
placement must precede kickoff and report time, and timestamps require timezones.
The CLI records entry time separately from your stated placement time.

The normal performance review reads an existing ledger and writes
`.football_bets/graded_bets.csv` and `.football_bets/summary.json` privately.
Profit uses your entered stake, entry price and execution cost; currencies are
never combined. Pending/unverified results do not enter ROI. Invalid input
produces a visible invalid status and clears stale generated ROI, without
changing the source ledger. These are user-reported executions, not broker-verified
statements, and must not serve as proof of pre-registered model evaluation.

To see your bets in Excel, run:

```sh
python performance_excel.py --my-bets
```

It grades single bets and Lucky trebles with the results already in your copy of the
project (`git pull` brings the newest; the command makes no request) and saves your own
copy of the performance workbook as `.football_bets/football_performance_report.xlsx`.
Its My Bets sheet shows each treble with its stake, return, profit, and your odds beside
the listed odds. Single bets show their stake, result, running balance per currency,
return, and the pick each came from. The published workbook in `readable/` never holds a
placed bet.

The entire `.football_bets/` directory is ignored by Git. Published reports say only
"Placed bets are private: see your own copy of the workbook", whatever the folder holds:
not whether a ledger exists, and never a stake, ticket ID or return. On GitHub Actions there is no actual-bet
ROI without a separately supplied ledger. Recommendation snapshots alone cannot
establish which offers you saw or which bets you placed.
