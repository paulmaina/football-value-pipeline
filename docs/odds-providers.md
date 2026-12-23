# Odds providers: pinnapi, pinnodds, then The Odds API

Built 23 Nov 2026 for Paul and **switched on the same day** (`odds_provider_config.json` `"enabled": true`), after
the live check below. Rolling back is setting `enabled` to `false`: no code change, and saved runs replay as
before. With the switch off, nothing below runs, and every output is byte-identical to before. Offline tests
always hold the switch off (`tests/offline_test_case.py` points `odds_provider.CONFIG` at a missing file); the
adapter's own tests attach their routers explicitly.

## What it does

`odds_provider.py` is one adapter that returns the same normalised Pinnacle data whatever the source:

- 1X2;
- every Asian handicap line, as the home handicap;
- every goal line, including 2.5;
- team totals;
- corners when the provider offers them;
- kickoff (UTC);
- team names mapped to our canonical names;
- the fetch time.

Each request the pipeline already makes to The Odds API goes through `OddsProviderRouter.fetch` instead. These
are the schedule, the per-league odds, the per-event extra markets and the closing collector (and, until it was
retired on 24 Nov 2026, the shadow corner list's closes).

The router asks the providers in the configured order:

| Order | Provider | Key | API |
|---|---|---|---|
| 1 | pinnapi | `PINNAPI_API_KEY` | Pinnacle kit API (`/kit/v1/prematch/fixtures`, header `x-portal-apikey`) |
| 2 | pinnodds | `PINNODDS_API_KEY` | the same kit API on another host |
| 3 | The Odds API | the existing three keys | final fallback only |

The Odds API is called for a request only when both pinnapi and pinnodds have failed for it. A failure is an
error, a timeout, a 429, the daily allowance being used up, a Retry-After still running, a key that isn't
set, or an empty answer (`empty`, since 24 Nov 2026). An answer is empty when it succeeds (HTTP 200) but holds
no fixture in the requested league and window (schedule and league odds requests), or doesn't hold the requested
event at all (per-event requests). On 24 Nov 2026 pinnapi's board held no UCL or UEL events; no other provider
was asked, so the run had no UCL fixtures and no prices. A provider that holds the event but not a requested
market has not failed: the kit API never offers some markets (double chance, draw no bet), and those requests
must not spend Odds API credits. Only The Odds API's own answer, the last in the chain, is returned empty; the
run summary counts events that no provider found.

The answer is normalised from whichever provider gave it (`normalise_kit_event`, `normalise_odds_api_event`).
It is then handed back in The Odds API's v4 event shape (`to_odds_api_event`), with Pinnacle as the only book.
The existing parsers therefore run unchanged, and identical prices give byte-identical lists through any
provider. The Odds API parser itself is untouched, so old saved runs, grading and replay read it exactly as
before.

One kit request (the whole soccer board, every line) answers every league and event for `board_ttl_seconds`
(60 s; closing requests at most 30 s). A forecast run is therefore about one kit request rather than one per
league plus one per fixture.

## Failover, daily counts and returning to pinnapi

- **Daily count.** Each kit key's daily count is tracked per UTC day against `daily_allowance` (100 on the free
  plans; `null` means no cap). Every attempt counts.
- **Retry-After.** A 429 blocks that provider until its `Retry-After` header (or `retry_after_ms`) has passed. A
  `"window": "day"` 429 blocks it until UTC midnight.
- **Across runs.** Counts and blocks are written to the usage log (`odds_api_usage.LOG`, an `odds_provider` block
  per record) and seeded from it. A closing session therefore knows what the forecast run spent today, and the
  closing collector now writes a usage line when only kit providers answered.
- **Daily projection** (reporting only, 23 Nov 2026). Each routed forecast and closing record in the usage log
  carries `odds_provider_projection`, also shown in the run summary. It projects kit requests per UTC day as
  requests per run x runs per day, for a normal day and a busy day, against pinnapi's `daily_allowance`
  (`odds_provider.daily_projection`).
  - Requests per run count both kit keys, which is what pinnapi would carry alone. A normal day uses the median
    routed run and a busy day the largest. Until a workflow has a routed run, its Odds API calls per run stand in
    as an upper bound: a routed request needs at most one board request.
  - Runs per day: forecast runs are the scheduled ones from the cron (1 a day; each manual run adds its requests).
    Closing sessions are the ones that called, taking the median day and the busiest day in the log. The busiest
    day of any weekday is used, so a busy day is at least a busy Saturday.
  - The only reader is the once-a-day UCL/UEL 48-hour step (`european_alternates.py`, plan open item 15). It runs
    only while the busy-day projection plus its own requests stays within 80 of the 100 a day. Its requests are
    inside the forecast runs' own and are also shown on their own line.
- **Back to pinnapi.** Every request starts from the first provider. The router goes back to pinnapi as soon as
  its allowance resets at UTC midnight or its Retry-After has passed.
- **Switches.** A switch is any change of serving provider, including to "none" when all three failed. It is
  recorded with its time, the providers skipped and why, and the request.
- **All three failed.** The Odds API's own error is raised as before (for example `CREDITS_EXHAUSTED`), so the
  run outcome and the failure line behave as they do today.

## Identity: one schedule per run

The run's fixture ids and team names come from whoever supplied the schedule. A later answer from another
provider is aligned to it: same league, kickoff within 5 minutes, same teams by `canonical_team_key`. The answer
then takes the schedule's id and names, so a mid-run switch never splits a fixture.

pinnapi and pinnodds share Pinnacle's event ids. When The Odds API has to price an event another provider
scheduled, it finds its own id first: from an earlier answer in the same run, or from its free events list.

Closing requests carry the saved row's kickoff and teams, so a fixture forecast under one provider closes
under another.

Team names come from reviewed aliases (`odds_provider_team_aliases.json`, per league), otherwise the provider's
own spelling. The adapter never fuzzy-matches. League mapping is by Pinnacle league name or id
(`odds_provider_config.json` `leagues`). The names there are unverified until the price check below runs with
real keys (`leagues_verified: false`).

## Provenance

Every quote records which provider supplied it (switch on only):

- **Forecast rows:** `odds_provider` (1X2, main lines), `odds_extra_markets_provider` (per-event markets) and
  `odds_schedule_provider` (fixtures), in the prediction files, `all_leagues_predictions.csv` included (the first
  two were dropped there until 23 Nov 2026). List files are unchanged: decisions carry fixed columns, so provenance
  cannot change a list (tested).
- **Saved payloads:** each payload the adapter returns carries `odds_provider`, which the parsers ignore. Closing
  observations therefore keep it with the evidence.
- **Forecast summary:** `conservative_bet_summary.json` `odds_provider` holds requests, served requests and
  failures per provider, every switch, and `first_served` (the provider that served the run's first request, and
  why any earlier one in the order did not). The run outcome and the GitHub run summary show the same (an "Odds
  providers" table).
- **Usage log:** one `odds_provider` block per forecast and closing record.
- **Model activity log:** one "Odds provider switch" line per change of serving provider, within a run and at
  run start. Each workflow (forecast runs, closing collector) is one chain: a run that starts on another provider
  than its previous run ended on gets a run-start line (`request` "run start", with the reasons), including the
  first routed run (from The Odds API) and a run with the switch off (back to The Odds API). A switch made by a
  run's first request is that run-start line, not a second one. The run being published comes from its summary;
  earlier forecast runs and the closing collector come from the usage log (source "closing odds") at the next
  forecast run. The whole usage log is read every run and ids are fixed, so nothing is logged twice. The first
  routed forecast run (23 Nov 2026, 06:15 UTC) is logged from the usage log at its own time.
- **Weekly report:** the week's file gains an "Odds providers" section: requests, served requests, failures and
  switches per provider, and Odds API credits spent that week across every workflow. Weeks with the switch off
  get no section.

`odds_source` stays "The Odds API" on priced rows: about a dozen readers use that value to mean "live
bookmaker odds were attached", so it is a marker, not a provider name. The provider is in `odds_provider`.

## What changes when it is on

| | The Odds API today | Kit providers |
|---|---|---|
| Bookmakers | Pinnacle (forecast); Pinnacle, 1xBet, bet365 (closing) | Pinnacle only, whatever the source |
| Double chance, draw no bet | yes | not offered: absent (never derived) |
| Alternate lines | Pinnacle's alternates as The Odds API lists them | every line on Pinnacle's board |
| Main line | The Odds API's `spreads`/`totals` (Pinnacle's own main line) | the most balanced pair: the live board carries no main-line flag (`is_alternate` is absent even with `line_meta=1`). It agreed with Pinnacle's main line in 94 of 106 fixtures for Asian handicap and 94 of 106 for goal lines (23 Nov 2026); otherwise it is the adjacent line |
| Quote time | Pinnacle's `last_update` per market | fetch time on a fresh board; a board flagged `stale` dates from its `last_change` (so freshness rules drop old quotes) |
| Corners | `alternate_totals_corners` (no longer requested since the shadow corner list was retired, 24 Nov 2026) | Pinnacle corner child events (`parent_id`, "(Corners)", leagues such as "Italy - Serie A Corners"); 117 on the board on 23 Nov 2026 |
| Other child events | not applicable | skipped: the board lists two specials per near-term fixture under the match's own teams and league (`parent_id` set, no draw, no lines, 750 limit); they are never a fixture |
| Odds API credit guard | applies | does not apply: the providers decide |

The odds client is still built only when an Odds API key is set (as today), so keep at least one; the
forecast and closing workflows don't start without one.

Through the adapter, The Odds API's answers are also cut to Pinnacle, so 1xBet and bet365 closing quotes stop
while the switch is on (bets are placed at Pinnacle only). Closing requests without a handicap pick still expect
1xBet quotes, so each such fixture gets its one retry (one more board request) before it is capped.

## Checks run (23 Nov 2026)

- **Switch off is byte-identical to `main`.** I ran the same mocked Odds API replies (real cached UCL payloads,
  re-stamped) through `main`'s and this branch's client, for UCL and EPL. The request URLs and parameters were
  identical, and so were the events, odds rows, per-event markets and the closing observation. Unit tests also
  check that the client has no router, no provenance columns, nothing in the summaries and nothing in the
  weekly report.
- **Identical prices give byte-identical lists through any provider.** One fixture is priced identically by
  pinnapi, pinnodds and The Odds API. The forecast quotes (odds row plus per-event markets: Asian handicap,
  price-edge, corner offers) serialise to the same bytes whichever provider serves them. The schedule's id is
  kept even when The Odds API prices a kit-scheduled fixture. The shortlist and decision files are also the
  same bytes with or without the provenance columns.
- **Failover paths:** error (HTTP 503), timeout, 429 with Retry-After (blocked, then back to pinnapi), daily cap
  (local count, and a 429 day window until UTC midnight), a mid-run switch to The Odds API keeping the schedule
  identity, reset at UTC midnight back to pinnapi, and all three exhausted (`CREDITS_EXHAUSTED`, a switch to
  none). Also a key that isn't set, a block seeded from the usage log, and closing under another provider's
  event id. Every test is in `tests/test_odds_provider.py`.
- **Cross-provider prices:** run against live data on 23 Nov 2026 in GitHub Actions (see "Live check"). The check is `scripts/odds_provider_compare.py` (tolerance 2% of the lower price, `price_tolerance` in the
  config); it reports every difference and every fixture not matched at every provider.

## Live check (23 Nov 2026, GitHub Actions)

The keys exist only as repository secrets, so the check ran in `odds-provider-compare.yml` (manual, commits
nothing) on #212's branch, three times:

| Run | Actions run | pinnapi | pinnodds | The Odds API | What it found |
|---|---|---|---|---|---|
| 1 | 45112906138 | 1 request | 1 request | 10 free events calls, 0 credits | Nine of ten league names right; Süper Lig is "Turkey - Super League" (id 2592). 38 fixtures with other team spellings. Each near-term fixture listed three times. |
| 2 | 45113356611 | 1 request | 1 request | 10 events calls; 12 odds calls, 15 credits | All ten found; every fixture outside Süper Lig matched with the new aliases. The repeats are child specials (`parent_id` set, no draw, no lines). |
| 3 | 45113640328 | 1 request | 1 request | 10 events calls; 10 odds calls, 30 credits | All ten found; all 159 board fixtures matched; repeats skipped. |

Every kit request returned HTTP 200 in under 2 s (about 2.8 MB) with no rate-limit headers, so usage is counted
from our own request log: 3 requests on each key against a daily allowance of 100.

Final results (run 3):

- **League names:** every competition is found under its configured name: EPL 21, LaLiga 21, Bundesliga 18,
  SerieA 21, Ligue1 18, Eredivisie 9, PrimeiraLiga 9, SuperLig 6, UCL 18, UEL 18 board fixtures
  (`leagues_verified: true`).
- **Team names:** all 159 board fixtures in our competitions match The Odds API's schedule (aliases in
  `odds_provider_team_aliases.json`; each target is The Odds API's own spelling for the same fixture). Two
  Süper Lig schedule fixtures (29 Nov) were not on Pinnacle's board yet.
- **Prices:** pinnapi against pinnodds, 7,751 shared prices, none outside 2%. The board against The Odds API's
  Pinnacle prices, 106 fixtures and 742 shared prices: 4 outside 2% (0.54%), all in two fixtures (largest 3.3%,
  a 14.04 against 13.59 away price), consistent with a price moving between the two fetches.
- **Main lines:** see "Main line" above: 12 of 106 fixtures differ in each market. The cagey grid's fit B uses
  the main AH line, so for those fixtures it is fitted on the adjacent Pinnacle line.

## Before turning it on

1. **Terms check.** On 23 Nov 2026 the published terms said:
   - **pinnodds:** the free key is "so you can evaluate the service before paying" ($0 to test, $99–$229 a month
     in production), and its terms forbid "use multiple trial accounts to evade limits".
   - **pinnapi:** "One account per person or company", and "Don't ... exceed your plan's rate limits".
   - **The two services:** they look like one backend (same `/kit/v1` endpoints, header, rate table and an
     identical 429 example).

   Switching from a free pinnapi key to a free pinnodds key when the daily cap runs out would breach those
   terms. The config records each key's `plan`. Use a paid plan on at least one of them (pinnapi REST or pinnodds
   Pro is $99 a month, 10 requests a second, no daily cap: set `daily_allowance` to `null`), or confirm with the
   provider.
2. Add the keys as repository secrets and pass them to the forecast and closing workflows. Done 23 Nov 2026:
   Paul added both secrets; `scheduled-forecasts.yml` and `closing-odds.yml` pass `PINNAPI_API_KEY` and
   `PINNODDS_API_KEY` as optional secrets (an absent secret is an empty key, and that provider is skipped).
3. Run the check (`odds-provider-compare.yml`, or `python scripts/odds_provider_compare.py --output <dir>
   --odds-api` with local keys). Fix the league names (`leagues_verified`) and add reviewed aliases for every
   fixture not matched at every provider. Check that the differences are within tolerance. The report lists
   them all. Done 23 Nov 2026 (see "Live check").
4. Confirm that the main-line flag (`is_alternate`) arrives on the board, or accept the most-balanced-pair rule.
   Confirm whether corner child events appear. Done 23 Nov 2026: no flag (most balanced pair, 89% agreement);
   corner children appear.
5. Set `"enabled": true` in a reviewed PR. Rolling back is setting it to `false`: no code change is needed, and
   saved runs replay as before. Done 23 Nov 2026. Item 1 was Paul's call: he added both keys and asked for the
   switch on; the config still records both keys' plans as `free` (100 requests a day each), so failing over from
   pinnapi to pinnodds on the daily cap is the case the terms check describes.

## Closing collector: starts, failures and coverage (9 Dec 2026)

The closing collector (`closing-odds.yml`, `github_closing_odds.py`, `closing_odds.py`) uses the same providers in
the same order: pinnapi, then pinnodds, with The Odds API last. Only 27 of the 67 master picks kicking off from
30 Nov to 6 Dec 2026 had a closing quote. Run history from 28 Nov to 9 Dec found three causes:

| Day | Expected scheduled runs | Started | Succeeded | Requests | Master picks with a close |
| --- | ---: | ---: | ---: | ---: | ---: |
| 28 Nov | 65 | 5 | 5 | 25 | 15/20 |
| 29 Nov | 65 | 4 | 4 | 15 | 14/21 |
| 30 Nov | 65 | 2 | 2 | 6 | 6/6 |
| 1 Dec | 65 | 2 | 2 | 0 | 0/0 |
| 2 Dec | 65 | 2 | 2 | 0 | 0/10 |
| 3 Dec | 65 | 2 | 2 | 0 | 0/1 |
| 4 Dec | 65 | 6 | 6 | 6 | 6/6 |
| 5 Dec | 65 | 4 | 4 | 43 | 12/21 |
| 6 Dec | 65 | 4 | 2 | 6 | 3/23 |
| 7 Dec | 65 | 2 | 2 | 3 | 3/3 |
| 8 Dec | 65 | 4 | 4 | 10 | 9/9 |

1. **GitHub started almost none of the scheduled runs.** It started 2 to 6 of the 65 a day, some of them hours late
   (00:05, 02:55 and 04:04 UTC, outside the cron's hours). Other scheduled workflows in the repository lost runs
   too (training refresh 22 of 72, API-Football 18 of 36). There were no cancellations or concurrency skips: the
   runs were never created. A run only stood by when a kickoff was within 5 hours of its start. So on 2 and 3 Dec
   the only runs, at 06:00 to 09:00, ended at once, and every weekend kickoff before the first afternoon run was
   missed. Nearly every missing close is a kickoff with no session running; within sessions almost every pick was
   captured.
2. **A 404 for one fixture ended the session.** On 6 Dec The Odds API (the last fallback) answered 404 for one
   archived event it no longer listed. The collector treated that as a provider outage, exited with an error and
   ended the 14:43 session at 15:40. The next run died on the same event at 15:43, and no run started again until
   22:05.
3. **Failed requests did not count towards the per-fixture cap.** On 5 Dec one fixture's responses failed the
   identity check (kickoff or teams different from the frozen forecast) on every 45-second poll. It spent 8 of its
   group's 12 reserved requests.

The daily cap of 100 never bound: the busiest day used 43, and no reservation was refused. `DAILY_CAP` stays 100.

The fixes:

- **Stand by, then relay.** The plan step and the standby now look 24 hours ahead (`LOOKAHEAD_HOURS`). A run stands
  by for its 5 hours while any fixture kicks off within 24 hours. When the session reaches its end with a fixture
  still due within 24 hours, the workflow starts the next run itself (`gh workflow run`, input `relay_of`; a
  `GITHUB_TOKEN` dispatch does start a run, hence `actions: write`). The cron stays as a backup starter. The
  concurrency group still serialises sessions.
- **Retry once.** A failed run, including a push conflict lost three times, starts one retry (input `retry_of`).
  The retry reserves under new IDs, so no request is replayed. A failed retry is not retried again.
- **Fixture-level failures.** A 404 on the last attempt is `EVENT_NOT_FOUND`: logged against the fixture, no outage
  recorded, and the session goes on (`closing_odds.event_not_found`). Credits exhausted, rate limited and any other
  HTTP error still stop the session and raise the alert. Failed requests for a fixture (not found, a mismatched
  response, a network error) now count towards its two-request cap, in `closing_odds/failed_requests.json`, which
  keeps 3 days and is published with the evidence.
- **Budget day.** A budget file from an earlier day already resets to a full day, which is why
  `request_budget.json` still said 30 Nov on 2 Dec: nothing reserved that day. A test now holds that. A collector
  still running past UTC midnight stops cleanly (`RESERVATION_DAY_ENDED`, no request) instead of failing, and the
  standby reserves again on the new day.
- **Coverage per run.** Every session logs the picks due in it (kickoff inside the session) against those with a
  Pinnacle quote before kickoff and those with every required quote. The record lists the missing fixtures and
  goes to the job summary, the recovery artifact and, when a pick was due or a group collected,
  `closing_odds/coverage_log.jsonl` on main.
- **Weekly alarm.** The price-edge report (top line) and `pipeline_health.json` (`closing_coverage`) show **CLOSING
  COVERAGE LOW** when under 80% of the graded master and cagey picks that kicked off in the last 7 days have a
  Pinnacle close (`closing_odds.close_coverage`). Reporting only.

Missing past closes stay missing; none were backfilled or estimated.

## Line history (9 Dec 2026)

A Pinnacle price recorder (`line_history.py`, `.github/workflows/line-history.yml`, `line_history_config.json`).
Recording and reporting only: its readers are the weekly report's "Price history" section and the master Heads-up's
price movement, which the run freezes for every nominated offer before the master is chosen. Each pick's price move is
recorded, and the weekly report grades the picks that drifted 0.5+ points against the bet beside the rest. From 19 to
22 Dec 2026 the master and Lucky_Picks also skipped such picks; both skips are off (`master_shortlist_config.json`
`price_drift`, `lucky-picks-v13`; docs/plan.md Decisions, "No price-drift skip, no fill below 0.75"). Nothing that
decides a forecast, list, rank, label or grade reads it.

**One run.** One kit board request through the router (`OddsProviderRouter.kit_board`: pinnapi, then pinnodds; never
The Odds API), with the same daily counts, Retry-After blocks, empty-answer rule and switches as every other routed
request. A board with no event in a configured league counts as empty and passes to pinnodds. Fixtures in the
configured leagues (`line_history_config.json` `leagues`: the nine domestic leagues, UCL and UEL) kicking off within 7 days are kept. Then one request to pinnodds
`/api/drops` (`mode=prematch`, `sport_id=1`, `min_drop_pct=2`, `max_age_sec=10800`, header `x-api-key`), counted
against pinnodds like a kit request. A failed drops request is logged and never fails the run.

**Rows.** One row per line: 1X2, every Asian handicap line (the home handicap) and every goal line, with the fixture
key (`performance_tracking.fixture_key`'s formula, so rows join forecasts, picks and grades), kickoff, prices, max
limit, version stamp, main flag (the adapter's rule: provider flag, else the most balanced pair), fetch time, provider
and the board's `X-Data-Status` header (`fresh`, `stale`: board withheld, `unknown`: cold start).

- **Unchanged rows are skipped:** the same prices, limit and main flag as the line's last recorded row. The version
  stamp is recorded but not compared. The full board ignores `line_meta`, so lines carry no version of their own,
  only the event's change stamp `last`, which moves whenever any of the event's lines moves; comparing it would
  re-record every line of the event. A line's own `version` is used whenever the board gives one.
- **Withdrawn:** a line that leaves the board while its fixture is still on it is recorded once, with no prices.
- **Opening price:** the first snapshot that sees a fixture is its recorded opening price; a line first offered
  later opens at its own first snapshot. pinnodds has no opener field, and drops' `from` is the previous price in
  the drop window, not the open.
- **Storage** (`football_output_v2/line_history/`, deterministic gzip, LF, `-text` under the existing
  `football_output_v2/**` rule): `<YYYY-MM>/lines_<stamp>.csv.gz` per snapshot that changed something,
  `drops/<YYYY-MM>/drops_<stamp>.csv.gz` with new drops only (de-duplicated against the last two days), and
  `tracked.json` (the fixtures within the look-ahead, with kickoffs; no clock, so an unchanged board leaves it
  byte-identical). De-duplication rebuilds the last recorded row per line from the last 8 days' files, so no state
  file is rewritten every run.

**Schedule** (Paul, 9 Dec 2026; window to the last kickoff, 14 Dec 2026). One snapshot an hour inside each UTC day's
window: from 8 hours before the day's first kickoff (`hours_before_first_kickoff`) until its last kickoff
(`line_history.day_windows`). A window's hour slots are the UTC hours that overlap it: a window opening at 02:30 has
the 02:00 slot, one whose last kickoff is 20:30 has the 20:00 slot, one ending at 20:00 ends with the 19:00 slot; a
start after the last kickoff records nothing. Windows come from the fixtures the recorder tracks (`tracked.json`) and
the latest forecast run's kickoffs (so a fixture not yet seen still opens a window); a day without fixtures records
nothing. The plan step (`line_history.py plan`, standard library only, before Python or any dependency is set up)
decides; a plain manual start always records. A fixture's recorded opening price is its price in the first window
after it reached Pinnacle's board within the 7-day look-ahead, not Pinnacle's true open.

**Relay, retry and one snapshot an hour** (14 Dec 2026). GitHub drops most scheduled starts: from 9 to 13 Dec 2026
three line-history runs recorded, against about 60 expected hours. So the workflow carries the closing collector's
relay (#314): every run that ends with the next hour inside a window (`line_history.py relay`, `next_relay`) starts
that hour's run itself (`workflow_dispatch` with `relay_of` and `relay_at`), and the new run waits for its hour (at
most 70 minutes) before it checks out main, so it plans and budgets from main as it stands then. The hourly cron stays
as a backup. A failed run (no board from either kit
provider, a publication failure) is retried once (`retry_of`); a failed run that is retried does not relay (its retry
does), and a retry is never retried. No hour is recorded twice: the concurrency group `line-history` runs one at a time
(a newer pending start replaces an older one, so the relay never doubles), and a start whose hour slot already holds a
recorded snapshot (a `RECORDED` line-history line in the usage log) is skipped before any request, as a scheduled
backup after a relay run, or a retry of a run that failed after recording, is. A missed snapshot is never filled in.

**Starting a window** (15 Dec 2026). That relay could only continue a window, so a window still needed a scheduled start
inside it or in the hour before: 3 of 52 expected snapshots were recorded in the four windows of 11 to 14 Dec, none on
14 Dec. Now any run (schedule, dispatch or relay) that ends with the next window opening within 24 hours starts a
**waiting hop**: a relay run that waits until the window's first hour slot, at most 70 minutes, then checks out main and,
while the window is still closed, records nothing (no dependency installed, no provider request) and starts the next hop.
At the first hour slot it records and the hourly relay carries on to the last kickoff; after it, the chain hops on to the
next day's window when that opens within 24 hours, else it ends. The forecast run (after publishing) and the closing-odds
run (before its standby) also call `line_history.py start`: it dispatches one line-history run when a window is open or
opens within 24 hours and no line-history run is queued, waiting or running. It is sent as a relay, so outside a window it
only hands off, and a GitHub fault there is a warning, never a failed forecast or closing run. A plain manual start, which
always records, waits for the running hop to end.

**Actions minutes.** A waiting run holds a runner, so a chain costs wall-clock time: at most 1,440 runner minutes on a
match day (60 an hour, waiting or recording) plus up to 1,440 for the 24 hours before the first window. Standard runners
are free for this public repository; on a private one this would be the cost to look at first. Dry run on the kickoffs
tracked on 15 Dec 2026: the 18 Dec window (opens 09:30 UTC, first slot 09:00) is started by any run from 17 Dec 09:30 on,
and all 11 slots of 18 Dec and 16 of 19 Dec record: 870 minutes on 17 Dec, 1,440 on 18 Dec, 1,141 on 19 Dec.

**Coverage.** Each recording run adds the windows closed by then to `line_history/coverage_log.jsonl` (one line per
UTC day: window, expected hourly snapshots from the recorder's first run on, recorded, missing slots; a logged day is
final; lines older than 90 days are dropped). LINE HISTORY COVERAGE LOW is raised in `performance/pipeline_health.json`
(`line_history_coverage`, with a line in `performance/full_report.md`) and in the weekly report's "Price history" section
when under 80% of the snapshots expected in the windows closed in the last 7 days were recorded
(`line_history.coverage`, from the recorded files, `tracked.json` and the usage log, so a window no run reached counts
as missed); no alarm when nothing was expected. Report only.

**Budget.** The daily counter is the usage log, shared with the forecast and closing runs: every line-history run
that makes a request appends a record (workflow `line-history`) with its `odds_provider` block, as they do, so the
routers of all three seed each other's kit requests. Before any request, a run adds the kit requests already made
today by every workflow, its own two, and the forecast runs still scheduled today at their median routed requests;
when that would pass `daily_request_cap` (150) it is skipped with no request. Closing sessions are not reserved for:
they are counted once they have run. A snapshot is two requests (the board from pinnapi, the drops from pinnodds),
three when pinnapi fails and pinnodds serves the board; relay runs add none (they replace scheduled starts, and a
duplicate hour is skipped before any request); a retry adds at most one snapshot's requests. Expected per match day
(14 Dec 2026, from `tracked.json`, the recorded files and recent forecasts): a typical Saturday or Sunday (first
kickoff 10:30, last 20:30 UTC) 19 snapshots, 38 requests (19 pinnapi, 19 pinnodds; at most 57 if pinnapi failed every
hour, plus 3 per retry); a midweek UCL or UEL day (17:45 and 20:00) 11 snapshots, 22 requests; a Friday (19:30 to
20:15) 9 snapshots, 18 requests. With the forecast and closing runs (Saturday 12 and Sunday 13 Dec 2026: 21 to 30
pinnapi and 5 to 11 pinnodds requests), a weekend day stays near 50 of pinnapi's 100 a day and 30 of pinnodds' 100, and
under the shared cap of 150.

**Derived table** (`line_history.derive`, report only): per fixture and selection, the opening price, the price at
the forecast freeze (the latest archived forecast run, `performance/snapshots`, generated and captured before
kickoff), the latest price, the move since opening and in the last 6 hours in margin-free probability points (power
method), main-line step shifts (Asian handicap and goal line) and the count of period-0 drops on that selection. Only
rows fetched before the clock are read. The weekly review writes it to `performance/price_history.csv` (last five
weeks), its summary to `performance/price_history.json`, and the latest week's file gains a "Price history" section
(fixtures recorded, main-line shifts, drops, the largest moves since opening).

**Heads-up.** The master Heads-up's price movement (`master_heads_up.record`) now reads the opening price the line
history recorded before the run's clock (`line_history.openings`, through the same `fair_share` as before) and falls
back to the earliest archived forecast snapshot when the history holds no quote for the bet. An offer that used the
history carries `earliest_source` "line history" in the frozen inputs; earlier runs keep their inputs and replay byte
for byte. Display only, as before.

**Record-only leagues** (Paul, 23 Dec 2026; `line_history_config.json` `record_only`). Segunda ("Spain - Segunda
Division") and Serie B ("Italy - Serie B"): their prices are recorded and nothing else. No forecast, list, pick, rating or
grade, and neither is in the league registry, the provider mapping, the team aliases or any fit. The prices are for one later
check, whose rule was committed before any was recorded: [rule](../evaluation/segunda_serie_b_prices/rule.md). Until that
check nobody reads them.

- **Their own folder.** `football_output_v2/line_history/record_only/`: the same files as above (`<YYYY-MM>/lines_<stamp>.csv.gz`
  with 1X2, every handicap line and every goal line; `tracked.json`). Every reader of the line history globs one level up, so
  the weekly report, the Heads-up, the CLV scoreboard, the coverage alarm and the missing-match alarm never see them.
  `tests/test_line_history_record_only.py` fails if another module reads the folder. No drops are recorded for them.
- **Requests.** One board request already returns every league, so an hour today's leagues record costs nothing more. An hour
  only the two leagues need (their own window by the same 8-hour rule; the plan step answers `RECORD_ONLY_WINDOW`) makes one
  board request and no drops request, and writes nothing to today's files. On 2024/25's kickoffs that is 5.8 more requests a
  week and at most 15 on one day; the busiest day so far (19 Dec 2026) used 72 of the 150.
- **Today's leagues come first.** Such an hour is skipped, before any request, unless the cap of 150 still leaves room for
  everything today's leagues may ask for that day: their own hours not recorded yet, and the forecast and closing runs up to their
  busiest day in the usage log (`line_history.record_only_budget`). Each provider's 100 a day is kept by the router, as before.
- **Reserve sides.** "Real Sociedad II" and "Celta Vigo II" play in Segunda. Names stay as Pinnacle spells them: no alias of
  any league is applied. A match is refused, and named in the run's summary, when one of its teams has the same key as a team
  of the top league on that board, or when the key has lost the reserve mark.
- **Progress, without a price.** `python line_history.py record-only` prints counts: the first snapshot, matches seen and
  kicked off, and hours expected and recorded. Each run's summary on GitHub shows the same kind of counts.
- **Switching off** is `record_only.enabled` false.

## Sporting in the Primeira Liga (22 Dec 2026)

Pinnacle's board writes "Sporting CP"; The Odds API writes "Sporting Lisbon". `canonical_team_key` treats the two as one
club, so the 23 Nov comparison listed no mismatch, but the Primeira Liga model knows only the second (as "Sp Lisbon").
From 23 Nov to 22 Dec 2026 each Sporting league fixture was therefore dropped as unresolved
(`excluded_unresolved_team_fixtures`): Porto v Sporting (29 Nov), Sporting v Marítimo (4 Dec) and Gil Vicente v Sporting
(12 Dec) had no forecast. `odds_provider_team_aliases.json` now maps the name under `PrimeiraLiga`. The Champions League
keeps "Sporting CP", which its own aliases already cover.

## Championship (14 Dec 2026)

The Championship (England, second tier; registry key `Championship`) was added to the provider mapping and the line
history on 14 Dec 2026 (`docs/championship-onboarding.md`).

- **Names, checked that day.** Pinnacle's board names the league "England - Championship" (`odds_provider_config.json`;
  12 fixtures on the prematch board, one pinnodds request). The Odds API lists `soccer_efl_champ` (active) in
  `GET /v4/sports` (free). Of the 24 clubs on the board only Pinnacle's "Wolverhampton" differs from The Odds API's
  spelling under `canonical_team_key` ("Wolverhampton Wanderers"; "Wrexham" against "Wrexham AFC" already matches):
  `odds_provider_team_aliases.json` maps it under `Championship` and, for the day the club returns, under `EPL`.
- **Line history.** `line_history_config.json` `leagues` adds `Championship`; nothing else changes.
- **Budget, checked before collection was switched on.** One kit board request answers every league, so the
  forecast run, the closing collector and each line-history snapshot cost what they cost before; what the
  Championship can add is hour slots, where its kickoffs widen a UTC day's recording window. Rebuilt from 2025/26's
  real kickoffs of all ten competitions with and without the Championship (`line_history.day_windows`): 34 more
  slots over the season (+1.1%); a Saturday at most 3 (mean 0.2), a Sunday 0, a UCL night at most 1 (mean 0.0), a
  Friday or midweek day without UCL at most 8 (Boxing Day, and 5 Jan 2026, the season's one Championship-only day).
  Each slot is one pinnapi board request and one pinnodds drops request. Against about 50 pinnapi and 30 pinnodds
  requests on a weekend day, that is at most 53 and 33 (53% and 33% of 100 a day); a Championship-only midweek day
  is under 20 of each; the shared cap of 150 is never near. The closing collector's sessions follow the master's 15
  picks, which the Championship can only replace, not add to. The Odds API is the final fallback only: if both kit
  providers fail, the league adds one league odds request (3 credits) and per-event requests in `all` coverage.

## Files

- `odds_provider.py`: adapter, router (`kit_board` for the line history), summaries, weekly section and price check.
- `line_history.py`, `line_history_config.json`, `.github/workflows/line-history.yml`: the line history.
- `odds_provider_config.json`: the switch, the order, the keys, allowances, league mapping and tolerance.
- `odds_provider_team_aliases.json`: reviewed team-name aliases.
- `scripts/odds_provider_compare.py`: the cross-provider price check.
- `tests/test_odds_provider.py`.
