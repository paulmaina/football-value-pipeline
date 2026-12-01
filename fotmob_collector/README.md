# Football Research Data Collector — FotMob Provider

A standalone, provider-independent Python application that collects fixture-level football research data from FotMob for use in prediction model research.

> **This is a research and data feasibility project.** It is entirely separate from any existing football prediction pipeline.

---

## Feasibility Assessment

### What Works

| Capability | Status | Notes |
|---|---|---|
| Match detail retrieval | ✅ Working | Via public SSR match pages, always `/match/<id>` (see "Fetching a match by its ID") |
| Fixture discovery via sitemap | ✅ Working | Public XML sitemaps at `/sitemap/en/matches.xml` |
| xG and xGA | ✅ Available | From `content.stats.Periods` or derived from shotmap |
| Team form and recent results | ✅ Available | From `content.matchFacts.teamForm` |
| Team statistics | ✅ Available | Possession, shots, corners, passes, etc. |
| Injuries and player availability | ✅ Available | From `content.lineup.*.unavailable` |
| Lineups and formations | ✅ Available | Starters, subs, formation, coach |
| Player statistics | ✅ Available | Ratings, goals, assists, key passes, etc. |
| Head-to-head | ✅ Available | Summary and recent H2H matches |
| Team news and insights | ✅ Available | Pre/post-match reviews, tactical insights |
| Weather and venue | ✅ Available | Temperature, conditions, stadium |

### Access Limitations

| Limitation | Detail |
|---|---|
| **No official API** | FotMob does not provide a public developer API, API keys, or developer documentation |
| **No official auth** | No OAuth, API-key, or programmatic login mechanism available; `/auth/*` is disallowed in robots.txt |
| **Terms of Use restriction** | FotMob Terms state: *"The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted."* |
| **robots.txt disallows `/api/*`** | `User-agent: *` is `Disallow: /api/*` and `Disallow: /auth/*`; legacy API endpoints also return HTTP 404 |
| **No date-based fixture listing** | SSR homepage `/?date=YYYYMMDD` only contains `appFallback` without fixture listings |
| **Season field** | Not consistently available across all leagues; depends on `infoBox.Tournament.seasonName` |
| **Suspensions** | Only present when explicitly tagged in lineup `unavailable` entries; not always populated |

### Fetching a match by its ID

Every match is fetched from `https://www.fotmob.com/match/<id>`, built from the match ID whatever URL was given (FotMob integration step 2b, 1 Dec 2026). The listing and sitemap form `/matches/<slug>/<code>#<id>` does not work: the `#<id>` fragment never reaches the server, which serves the team pair's latest or next meeting instead (on the 1 Dec 2026 probe runs, 112 of 186 pages were another match). On 1 Dec 2026 `/match/<id>` served exactly the requested match for 4193490, 4216402 and 4257112 (Next.js route `/match/[matchId]`, HTTP 200, no redirect), while `/matches/<slug>/<code>?matchId=<id>` still served the pair's next meeting.

Every fetch is verified: the page's `general.matchId` must equal the ID requested. On a mismatch the collector records `served_other_match` (requested ID, served ID, served kickoff, action) in the index (`served_other_match`, keyed by the requested ID), the command's JSON summary and the coverage report; the requested match gets no record, no checkpoint completion and no coverage or probe count, and it is not retried in the same run. The served page is kept, under its own ID, only when it is a finished match in one of our competitions; an unfinished page or another competition's is discarded. A page without `general.matchId` is a failed fixture.

Competitions are identified by number, never by name: each record's `league_season.league_key` is the `league_registry.py` key whose `fotmob_id` equals the page's `parentLeagueId` (its `leagueId` when it has no parent), so "Super Lig" / "Süper Lig", "Champions League Grp. B" or "Europa League Final Stage" and a season's own league ID (Eredivisie 2026/2027 is 937276 under parent 57) all map correctly. A record whose number is not one of ours keeps `league_key` null and is listed under "Competitions" in the coverage report.

### How Data Is Accessed

Data is extracted from the `__NEXT_DATA__` JSON embedded in FotMob's public server-side-rendered match pages. These pages are under `Allow: /` in robots.txt. The collector:

1. Does **not** use any `/api/*` endpoints (disallowed by robots.txt and returning 404)
2. Does **not** bypass any authentication, CAPTCHA, or anti-bot mechanisms
3. Does **not** spoof browser fingerprints or user-agent strings
4. Respects rate limiting: an idle gap of 1 to 2 seconds between one response and the next request (1 s plus up to 1 s of uniform random jitter); a robots.txt `Crawl-delay`, if longer, wins
   - Backs off when the site looks strained: a response slower than 3 s, a 5xx or a network error doubles the gap for the rest of the run (up to 8 s); retries use exponential backoff with jitter and honour `Retry-After`
   - Stops early instead of pressing on: after 3 failed fixtures in a row, or at the run's request budget (150 by default, robots.txt included); only the local one-time backfill has no budget (see "Running the full backfill")
   - Never rotates user agents, uses proxies or otherwise disguises itself; the manual workflow also refuses a new collection within 10 minutes of the last one published
5. Respects robots.txt programmatically before each request
6. Fails closed if robots.txt cannot be verified
7. Stops immediately on HTTP 401, 403, 429, or any CAPTCHA/anti-bot challenge

---

## Installation

### Requirements

- Python 3.10 or later
- **No third-party packages required** — the collector uses only the Python standard library

### Setup

The collector lives in `fotmob_collector/` at the repository root. Every command below runs from that folder,
as the manual workflow (`.github/workflows/collect-fotmob.yml`) does, so `data/` means `fotmob_collector/data/`.

```bash
# From the repository root
cd fotmob_collector

# Verify Python version
python --version  # Should be 3.10+

# (Optional) Install pytest for running tests
python -m pip install pytest
```

---

## CLI Usage

All commands use `python -m football_research.fotmob_research <command> [options]`, run from `fotmob_collector/`.

### Collect Fixtures by Match URL or ID

```bash
# Collect by full URL (/match/<id>, or a listing URL that ends in #<id>; a slug URL without #<id> is refused)
python -m football_research.fotmob_research collect-fixture --fixture "https://www.fotmob.com/match/4506398"
python -m football_research.fotmob_research collect-fixture --fixture "https://www.fotmob.com/matches/arsenal-vs-chelsea/2tcn8e#4506398"

# Collect by fixture ID
python -m football_research.fotmob_research collect-fixture --fixture 4506398

# Collect multiple fixtures
python -m football_research.fotmob_research collect-fixture --fixture 4506398 4506399 4506400

# Force refresh (ignore cache)
python -m football_research.fotmob_research collect-fixture --fixture 4506398 --force
```

### Discover and Collect from Sitemap

```bash
# Discover 5 matches from FotMob's public sitemap and collect them
python -m football_research.fotmob_research collect-sitemap --limit 5

# Use a specific sub-sitemap index
python -m football_research.fotmob_research collect-sitemap --limit 10 --sitemap-index 2
```

### Collect by Date (requires a local listing file)

```bash
# Date-based SSR discovery is unavailable on FotMob; supply a local listing JSON
python -m football_research.fotmob_research collect-date --date 20261130 --listing-file matches_20261130.json
```

### Collect a League Season

```bash
# One league (a key from league_registry.py: EPL, LaLiga, Bundesliga, SerieA, Ligue1, UCL, UEL, Eredivisie,
# PrimeiraLiga, SuperLig) and one season, oldest match first; at most 20 matches this run, finished ones only
python -m football_research.fotmob_research collect-league --league EPL --season 2024/2025 --limit 20 --finished-only
```

The league's identity (`fotmob_id`, `fotmob_slug`, `fotmob_name`, season format) comes from `league_registry.py` at the repository root, confirmed on 1 Dec 2026 from each league's public FotMob page. The command reads the public fixtures page `/leagues/<id>/fixtures/<slug>?season=2024-2025` (then `?season=2024/2025` if FotMob serves another season; the page's own season label is always checked), lists every match with its kickoff and status (UEFA knockout matches come from the page's bracket), and keeps only matches of that league and season; each is fetched from `/match/<id>`, never the page's own match links. The list is stored in `data/checkpoints/league_<key>_<season>.json`, so the next run resumes where this one stopped: matches the checkpoint completed, and stored finished matches that already meet the coverage profile (`--profile`, default `backfill`), are skipped unless `--force`. A stored list is reused while every match on it is settled (finished, postponed or cancelled) or it is younger than `--stale-hours`. Matches are fetched through the usual collector (deduplication, freshness, request budget, politeness rules).

### Probe Field Coverage by League and Season

```bash
# For each league and season: up to 5 finished matches spread across the season
python -m football_research.fotmob_research probe --leagues EPL,LaLiga --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --per-season 5
```

Writes `data/reports/probe_report.json` and `probe_report.md`: for each league and season, how many of the sampled matches carry xG, xGOT, shots, shots on target, big chances, possession, team statistics, lineups, unavailable players and player statistics. Results merge across runs (a run replaces only the league-seasons it probed), so the probe can be split by league to stay within the 150-request budget: a league-season costs at most two page requests plus its sampled matches. Matches already stored are not fetched again, and the league-season fixture list is shared with `collect-league`. `--leagues all` probes every registry league; a run that reaches the request budget still writes what it probed and exits 2.

### Collect Upcoming Matches (pre-kickoff captures)

```bash
# Every match of the ten competitions kicking off within the next 24 hours (1 to 48)
python -m football_research.fotmob_research collect-upcoming --hours 24
```

Reads each competition's public fixtures page for its current season (one request each, no `?season=`), keeps the matches not yet started, finished, postponed or cancelled whose kickoff falls in the window, and fetches them from `/match/<id>`, soonest first. Each page captured before kickoff appends one line to `../.football_cache/fotmob/prematch/<yyyy-mm>.jsonl` with `captured_at_utc`, `minutes_before_kickoff`, the absences (`injured`, `suspended`, `doubtful`), the lineup status and the lineup lists (`lineups`: each side's formation and starters; prematch schema `fotmob-prematch-2`). xG and statistics do not exist before kickoff. It runs within the normal request budget: matches the budget cannot reach are listed as `deferred_for_budget`, and a failed capture is reported, never stored. The manual workflow offers it as `collect-upcoming` (the limit input is the number of hours, 1 to 48).

### Running the full backfill (local only)

The one-time backfill of 2023/24 to 2026/27 runs on Paul's PC in one continuous run with no daily cap (Paul's decision 3, 1 Dec 2026; `docs/plan.md` Phase 9 step 5). It never runs in the workflow, and the workflow cannot run while it does.

What it does: every competition in this order, Eredivisie, PrimeiraLiga, SuperLig, EPL, LaLiga, Bundesliga, SerieA, Ligue1, UCL, UEL; for each, every season given, finished matches only, through `collect-league`. There is no request budget; every other politeness rule stays (1 to 2 s between one response and the next request, a longer robots.txt Crawl-delay wins, the gap doubles on slow answers or 5xx up to 8 s, Retry-After honoured on retries, robots.txt checked, never `/api/*` or `/auth/*`, one honest user agent, every match fetched from `/match/<id>` and kept only when it is that match). It stops on HTTP 401/403/429 or after 3 failed matches in a row. After each competition-season it writes that season's compact export and updates `data/reports/backfill_progress.md`; with `--publish` it publishes to main at the start, after each competition, on a stop and at the end. At the end it checks coverage (`report --check --profile backfill`: history only; recent matches are reported under `current`, never a reason for it to fail), refreshes `data/reports/unresolved_teams.md` and prints a summary.

Raw pages are kept gzip-compressed under `data/raw/fotmob/<id>.json.gz` (`--raw gz`, the default; `--raw none` keeps none), so `renormalize` can rebuild every record later without asking FotMob again. `data/raw/` is git-ignored and never published; the progress file shows how much disk it uses.

At roughly 2 to 3 seconds a match, around 12,000 matches take most of a day. The progress file's "Est. left" column updates after every competition-season.

**1. Before you start** (PowerShell):

```powershell
cd "K:\Betting Pipeline\FVP_v2"
git checkout main
git pull
git status            # should say "nothing to commit, working tree clean"
python --version      # 3.10 or later
```

On GitHub, check the Actions tab: no "Collect FotMob research data (manual)" run should be in progress. The backfill refuses to start if a FotMob run published to main in the last 10 minutes, if this checkout is behind main's FotMob data (pull again), or if another backfill holds the lock.

Keep the PC on mains power and stop it sleeping for the run: Settings > System > Power & battery > Screen and sleep > "When plugged in, put my device to sleep after" > Never. Or in PowerShell, `powercfg /change standby-timeout-ac 0` now and `powercfg /change standby-timeout-ac 30` afterwards. Pause Windows Update for the day so it does not restart the PC.

**2. Start the backfill:**

```powershell
cd "K:\Betting Pipeline\FVP_v2\fotmob_collector"
python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --publish
```

Its first publication commits `fotmob_collector/data/backfill.lock` to main. While it is there, the manual workflow refuses every command and says a local backfill holds the lock, and only this backfill can publish FotMob data.

**3. If it stops**, it saves what it collected, publishes it (with `--publish`), prints the reason and the exact command to resume, and exits non-zero (`$LASTEXITCODE` is 2, or 130 after Ctrl+C). The lock stays on main. To resume, run the same command again from `fotmob_collector`:

```powershell
python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --publish
```

Matches already stored are skipped and each league-season continues from its checkpoint, so nothing is fetched twice. After HTTP 403 or 429, wait before resuming: at least the Retry-After it printed, and a few hours if it gave none. After 3 failed matches in a row, wait 30 minutes. A Ctrl+C can be resumed straight away. If the backfill is abandoned for good, release the lock so the workflow can run again (this also publishes what is stored):

```powershell
python -m football_research.fotmob_research backfill --release-lock
```

**4. What to check in `fotmob_collector/data/reports/backfill_progress.md`** (also on GitHub after each publication): one row per competition and season, with status (`done`, `in_progress`, `stopped`, `unavailable` when FotMob has no such season, `pending`), finished matches listed, stored, failed, served_other_match (the page served another match; retried on the next run), elapsed time and estimated time left. Above the table: the latest run's outcome and reason, total requests, average seconds a match, the resume command and raw disk use. Stored should reach Listed in every row. A few failed or served_other_match rows are retried on the next run; many in one row point to a problem worth a look before resuming.

**5. When it finishes**, it prints a summary (matches stored per competition and season, failures, requests, duration, the backfill coverage verdict) and its last publication removes the lock from main. Its publications were made from a separate worktree, so bring this checkout level with main (the same files are already there):

```powershell
cd "K:\Betting Pipeline\FVP_v2"
git stash push --include-untracked -- fotmob_collector .football_cache/fotmob
git pull
git stash drop
```

Exit code 3 means everything was collected and published but the backfill coverage requirements were not met; `data/reports/coverage_report.md` lists the matches and the fields they miss.

### Ingest a Previously Saved Raw JSON File

```bash
python -m football_research.fotmob_research ingest-raw --file data/raw/fotmob/4506398.json
```

### Update Previously Collected Fixtures

```bash
# Update only stale/failed fixtures
python -m football_research.fotmob_research update-fixtures

# Force re-fetch all fixtures
python -m football_research.fotmob_research update-fixtures --all
```

### Generate Coverage Report

```bash
python -m football_research.fotmob_research report
# Output: data/reports/coverage_report.json and coverage_report.md

# Both verdicts are always reported; --check exits 3 when the verdict of --profile (default current) is not met
python -m football_research.fotmob_research report --check --profile backfill
```

### Coverage Requirements

`football_research/coverage_requirements.json` lists the fields every stored fixture must have, by phase, as named profiles, and which stored matches each profile judges (its `scope` block; Paul, 1 Dec 2026):

- **current (upcoming and recent)**: matches kicking off within the next `current_upcoming_hours` (48) or kicked off within the last `current_recent_days` (7), both edges inside. FotMob's page has no full-time timestamp, so a finished match's kickoff stands in for when it finished; a record without a kickoff (a failed fetch) is placed by when it was fetched. Judged by the `current` profile.
- **backfill (history)**: every other stored match, judged by the `backfill` profile (the model's fields only).

Every report gives both verdicts, e.g. `current (upcoming and recent): MET, 3 matches` and `backfill (history): NOT MET, 12000 matches` (in the Markdown, on stderr and as `requirements_scopes` in the printed JSON). `report --profile <name>` (default `current`) only picks which verdict is the report's own, the one `--check` fails on: `current` for collect-fixture, collect-upcoming, update-fixtures and collect-sitemap; `backfill` for collect-league, backfill and probe (the manual workflow does this unless its coverage-profile input says otherwise; a probe never fails on coverage). So an old match missing player statistics cannot fail a collect-upcoming run, and a match finished three days ago missing xG does. A history match missing a field only `current` requires is listed under **Information** (counted by field, the most recent 25 listed), never as a failure. A scope with no stored match is **NO MATCHES**: nothing to check there.

**current** (today's rule, for upcoming and recent fixtures):

- **Pre-match** (not finished): identity, league, season, kickoff, teams, status, form, recent results, goals, injuries, suspensions, team news, head-to-head and venue. xG, team and player statistics do not exist before a match is played, so they are *n/a* and leave the coverage denominators; lineups are reported but not required (they appear about an hour before kickoff).
- **Post-match** (finished): all 20 tracked fields.

**backfill** (past seasons: only what the model can use from a finished match):

- **Post-match**: match ID, league, season, kickoff, home and away team, status, goals, xG, xGA and team statistics. Everything else is reported, not required.
- **Pre-match**: identity and status only.

The report's Key Feature Availability and Per-Field Coverage tables show each field's requirement status, and a **Coverage Requirements** section gives both verdicts and lists, per scope, every fixture that misses a required field (marked as failing this run or not). `report --check` exits with code 3 when the verdict of its own profile's scope is NOT MET (the manual workflow then fails after publishing). With no fixtures stored the verdict is **NO FIXTURES STORED**: nothing to check, so `report --check` exits 0 and says so. A team whose lineup block lists no absences counts as a known zero for injuries and suspensions; a page without a lineup block is missing them. FotMob's pages carry no season, so the season is derived from the kickoff date (July to June, or the calendar year for leagues such as MLS) and flagged as derived in `field_provenance`.

`update-fixtures` refreshes fixtures in the look-ahead first, then records that miss a required field (for example a match stored before kickoff that has finished since), then stale or failed ones. `renormalize` re-extracts every stored raw payload with the current rules without any request.

### Inspect Available Fields

```bash
# Show provider field catalog
python -m football_research.fotmob_research inspect-fields

# Show fields from a specific collected fixture
python -m football_research.fotmob_research inspect-fields --fixture-id 4506398
```

### Export Collected Data

```bash
# Export to JSON (default)
python -m football_research.fotmob_research export

# Export to CSV
python -m football_research.fotmob_research export --format csv

# Export to JSONL
python -m football_research.fotmob_research export --format jsonl --output my_export.jsonl
```

### Compact Feature Export, Team Aliases and Timing (FotMob step 4)

None of these makes a request; they read only the normalised store.

```bash
# Add exact-match team aliases from the store; list every other team in data/reports/unresolved_teams.md
python -m football_research.fotmob_research seed-team-aliases

# Write ../.football_cache/fotmob/<league_key>/<yyyy-yyyy>.jsonl (optionally --league EPL --season 2024/2025)
python -m football_research.fotmob_research export-features

# Rebuild every compact file from the store alone (no collector, no HTTP client); removes files the store no longer supports
python -m football_research.fotmob_research export-features --from-store

# Compress any plain .json record into its league-season .json.gz (adds field_timing if missing)
python -m football_research.fotmob_research migrate-store
```

**Compact export.** One line per finished match in one of our competitions, sorted by kickoff then match ID; the same store always gives byte-identical files (LF, UTF-8, keys in allowlist order). Fields come from an explicit allowlist only (`features.ALLOWED_KEYS`): `schema_version`, `match_id`, `league_key`, `fotmob_league_id`, `season`, `kickoff_utc`, `round`, home/away FotMob team IDs and names, home/away pipeline team names, a `post_match` block (goals, xG, xGOT, shots, shots on target, big chances, big chances missed, possession, corners, fouls, yellow and red cards, home and away each) and `source_collected_at_utc` (when the page was fetched). A value the record lacks stays null, never zero. Nothing odds-like is exported: a key matching odds, probability, prediction, momentum or bet is refused before a line is written. About 0.9 KB a match.

**Team aliases.** `fotmob_team_aliases.json` maps each FotMob team ID to the pipeline's name for it, separately per league key: domestic leagues use the football-data.co.uk names in `.football_cache`, UCL and UEL the names `european_results.py` reads. `seed-team-aliases` adds a team only on an exact match of the pipeline's `canonical_team_key` (read from `football_value_pipeline_v2_standalone.py` itself), never a fuzzy one, and never changes an existing entry. Every other team (no exact match, several pipeline names behind one key, or a pipeline name another FotMob team also matches) is listed in `data/reports/unresolved_teams.md` with candidate pipeline names; to resolve one, add it by hand with `"source": "reviewed"`. The export resolves names only through this file; an unresolved team's pipeline name is null. The look-ahead's fuzzy name matching only orders fetches.

**Per-field timing.** Each normalised record carries `field_timing`: the capture time, kickoff, minutes before kickoff, and each field's phase. Goals, xG, team and player statistics are `post_match`. Absences, suspensions, lineups, form, recent results, team news and head-to-head are `pre_match` only when the page was captured before kickoff; read from a page captured at or after kickoff they are `captured_after_kickoff` (`unknown` without a capture or kickoff time). A pre-kickoff capture also appends one line to `../.football_cache/fotmob/prematch/<yyyy-mm>.jsonl` (month of the capture; append-only): match ID, league, team IDs, capture time, minutes before kickoff, `injured` (every absence that is neither a suspension nor doubtful, with FotMob's reason), `suspended`, `doubtful` (expected return "Doubtful") and `lineup` (`confirmed`, `predicted` or null). Lists from a finished page stay in the record, marked, and never go to prematch.

The manual workflow runs `seed-team-aliases` and `export-features` after collecting and before publishing; `publish_fotmob_data.py` publishes the compressed records, index, reports, checkpoints, the compact export, the prematch captures and the alias file. The alias file is merged into main's rather than copied over it (an alias added on main during a run survives; a reviewed entry beats an exact one; two different reviewed entries stop the publication), and the compact export is rebuilt from the store when the merge changes any name.

### Show Provider Capabilities

```bash
python -m football_research.fotmob_research capabilities
```

### Common Options (all commands)

| Flag | Default | Description |
|---|---|---|
| `--data-dir` | `data` | Root directory for all stored data |
| `--delay` | `1.0` | Minimum idle seconds between one response and the next request |
| `--jitter` | `1.0` | Extra random gap, uniform 0 to this many seconds, added to `--delay` |
| `--max-requests` | `150` | Stop the run after this many HTTP requests (robots.txt included) |
| `--lookahead-file` | none | CSV of upcoming fixtures (`kickoff_utc`, `home_team`, `away_team`); fixtures in its look-ahead are fetched first and the report shows their readiness |
| `--lookahead-hours` | `24` | Look-ahead window for `--lookahead-file` |
| `--timeout` | `20.0` | HTTP request timeout in seconds |
| `--stale-hours` | `12.0` | Hours before a record is considered stale |
| `--log-level` | `INFO` | Logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| `--log-json` | off | Emit structured JSON log lines |
| `--features-dir` | `<repo>/.football_cache/fotmob` | Compact export and pre-kickoff captures |

`--max-requests` must be at least 1: only the local `backfill` runs without a budget, and it has no `--max-requests`, `--delay` or `--jitter` options (its gap is always at least 1 s plus up to 1 s of jitter).

---

## Data Storage Structure

```
data/
├── raw/                        # Raw provider responses (preserved separately)
│   └── fotmob/                 # git-ignored; the workflow uploads it as a run artifact
│       ├── <fixture_id>.json   # Raw __NEXT_DATA__ envelope
│       ├── <fixture_id>.json.gz  # the backfill's raw pages (--raw gz), never published
│       └── ...
├── normalized/                 # Canonical research records, committed: the backup of the collected dataset
│   └── fotmob/
│       └── <league_key>/<season>/<match_id>.json.gz   # one gzip-compressed record per match
├── reports/                    # Coverage, probe and unresolved-team reports
│   ├── coverage_report.json
│   ├── coverage_report.md
│   ├── probe_report.{json,md}
│   ├── backfill_progress.{json,md}  # the local backfill, per competition and season
│   └── unresolved_teams.md
├── checkpoints/                # Collection run checkpoints
├── exports/                    # Exported datasets
│   └── fixtures.csv
├── backfill.lock               # only while a local backfill runs (on main too); the workflow refuses to start
└── index.json                  # Deduplication and provenance index

../.football_cache/fotmob/       # Compact feature export (rebuilt from normalized/) and pre-kickoff captures
├── <league_key>/<yyyy-yyyy>.jsonl
└── prematch/<yyyy-mm>.jsonl
```

Normalised records are written deterministically (canonical JSON with sorted keys, a fixed gzip header with no file name and mtime 0), so the same record always gives the same file. A finished match whose re-fetched record differs only in its fetch times keeps its stored file (no commit), and a failed re-fetch never replaces a stored record. A record without a mapped competition or season is stored under `_unmapped/_unknown/`. Every reader also reads a plain `.json` record (in either layout); `migrate-store` compresses it. Python on Windows bundles zlib-ng while Linux uses zlib, so the two may compress the same record to different bytes; a file whose decompressed content is unchanged is never rewritten, so neither platform churns the other's files.

Each normalized record contains:

- Match identity and metadata
- League and season information
- Kickoff time and match status
- Home and away team details (scores, formation, coach)
- xG and xGA (from stats or derived from shotmap)
- Team form and recent results (W/D/L, goals scored/conceded)
- Full team statistics (possession, shots, corners, etc.)
- Injuries and player availability
- Suspensions
- Team news, pre-match reviews, and tactical insights
- Lineups (starters, substitutes, shirt numbers, positions, ratings)
- Per-player match statistics
- Head-to-head history
- Weather and venue data
- Missing field tracking
- Field provenance (source path, whether derived)
- Field timing (each field's phase relative to kickoff)
- Collection timestamps and freshness metadata
- Validation issues

---

## Running Tests

```bash
# Run with unittest
python -m unittest discover -s tests -v

# Or with pytest
python -m pytest tests/ -v
```

The test suite covers:
- Parsing and extraction from mocked FotMob `__NEXT_DATA__` payloads
- Normalization, validation, and missing-field detection
- xG fallback from shotmap when stats xG is absent
- Robots.txt enforcement (blocks requests without hitting the endpoint)
- HTTP 403/429/CAPTCHA detection (never retries access restrictions)
- Transient 5xx error retry and exhaustion
- Session expiration and authorized refresh flows
- Log credential redaction
- Storage deduplication, incremental updates, and checkpoint persistence
- Coverage report generation
- CSV, JSON, JSONL export
- All CLI subcommands end-to-end with mocked transport

---

## Architecture

```
football_research/
├── __init__.py                 # Package
├── fotmob_research.py          # Entry point (python -m football_research.fotmob_research)
├── models.py                   # Provider-independent data models
├── config.py                   # Configuration (env vars, no hardcoded secrets)
├── logging_utils.py            # Structured logging with credential redaction
├── auth.py                     # Auth abstractions and session management
├── http_client.py              # Polite HTTP client (robots.txt, rate limiting, retries)
├── extraction.py               # Match research extraction orchestrator
├── normalization.py            # Data normalization, validation, field tracking
├── storage.py                  # Compressed record storage (.json.gz, plain .json read), index, deduplication, exports
├── features.py                 # Compact per-match export (allowlist, no odds-like key)
├── team_aliases.py             # FotMob team ID -> pipeline name: exact-match seeding, unresolved report
├── timing.py                   # Per-field phase relative to kickoff; pre-kickoff captures
├── leagues.py                  # League identities (from league_registry.py) and league-season fixture lists
├── backfill.py                 # The local full backfill: order, resume, progress file, lock, publishing
├── probe.py                    # Probe report: fields per league and season, merged across runs
├── reporting.py                # Coverage and quality reporting
├── collector.py                # High-level collection pipeline
├── cli.py                      # Configurable CLI with all subcommands
└── providers/
    ├── __init__.py             # Provider registry
    ├── base.py                 # Abstract ResearchProvider interface
    └── fotmob.py               # FotMob SSR provider implementation
tests/
├── fixtures.py                 # Shared mock payloads
├── test_parsing_and_normalization.py
├── test_auth_and_http.py
├── test_protection_lookahead_requirements.py
├── test_league_collection.py   # collect-league, coverage profiles, probe
├── test_match_by_id.py         # /match/<id>, served_other_match, competitions by number (step 2b)
├── test_step4_store_export_aliases_timing.py  # compressed store, compact export, team aliases, timing (step 4)
├── test_step5_backfill_upcoming.py  # backfill order, resume, stops, budget, raw gz, lock; collect-upcoming (step 5)
├── payloads/                   # hand-made, trimmed league pages (normal, postponed, malformed)
└── test_storage_reporting_cli.py
```

The architecture is provider-independent. To add another football data provider (e.g. API-Football, Sportradar):

1. Create `providers/new_provider.py` implementing `ResearchProvider`
2. Create the corresponding `AuthProvider`
3. Register it in `providers/__init__.py`

---

## Environment Variables

| Variable | Purpose |
|---|---|
| `FOTMOB_AUTH_TOKEN` | Optional bearer token (if you obtain one through authorized means) |
| `FOTMOB_COOKIE_HEADER` | Optional cookie header value |
| `FOTMOB_SESSION_FILE` | Path to a session state JSON file |
| `RESEARCH_DATA_DIR` | Override default data directory |
| `RESEARCH_MIN_DELAY_SECONDS` | Override minimum request delay |
| `RESEARCH_REQUEST_JITTER_SECONDS` | Override random delay added between requests |
| `RESEARCH_MAX_REQUESTS` | Override the per-run request budget |
| `RESEARCH_TIMEOUT_SECONDS` | Override HTTP timeout |
| `RESEARCH_MAX_RETRIES` | Override max retries for transient errors |
| `RESEARCH_STALE_HOURS` | Override stale threshold |
| `RESEARCH_LOG_LEVEL` | Override log level |
| `RESEARCH_LOG_JSON` | Set to `1` for JSON log output |
| `RESEARCH_RESPECT_ROBOTS` | Set to `0` to disable robots.txt checking |
| `RESEARCH_ALLOW_UNOFFICIAL_API` | Set to `1` to probe unofficial API endpoints |

---

## Important Legal Notice

FotMob's Terms of Use explicitly state:

> *"The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted."*

This tool is built for **personal research and feasibility assessment only**. Use it responsibly and within applicable terms. For production data pipelines, consider licensed football data providers such as:

- [API-Football](https://www.api-football.com/)
- [Sportradar](https://sportradar.com/)
- [Football-Data.org](https://www.football-data.org/)
- [StatsBomb Open Data](https://github.com/statsbomb/open-data)
