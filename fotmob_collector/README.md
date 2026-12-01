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
   - Stops early instead of pressing on: after 3 failed fixtures in a row, or at the run's request budget (150 by default, robots.txt included)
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

# Judge the stored fixtures by the backfill profile instead of current; exit 3 if it is not met
python -m football_research.fotmob_research report --check --profile backfill
```

### Coverage Requirements

`football_research/coverage_requirements.json` lists the fields every stored fixture must have, by phase, as named profiles. `report --profile <name>` picks one (default `current`); the manual workflow uses `backfill` for collect-league and probe runs and `current` for every other command, unless its coverage-profile input says otherwise.

**current** (today's rule, for upcoming and recent fixtures):

- **Pre-match** (not finished): identity, league, season, kickoff, teams, status, form, recent results, goals, injuries, suspensions, team news, head-to-head and venue. xG, team and player statistics do not exist before a match is played, so they are *n/a* and leave the coverage denominators; lineups are reported but not required (they appear about an hour before kickoff).
- **Post-match** (finished): all 20 tracked fields.

**backfill** (past seasons: only what the model can use from a finished match):

- **Post-match**: match ID, league, season, kickoff, home and away team, status, goals, xG, xGA and team statistics. Everything else is reported, not required.
- **Pre-match**: identity and status only.

The report's Key Feature Availability and Per-Field Coverage tables show each field's requirement status, and a **Coverage Requirements** section gives the verdict and lists every fixture that misses a required field. `report --check` exits with code 3 when the verdict is NOT MET (the manual workflow then fails after publishing). With no fixtures stored the verdict is **NO FIXTURES STORED**: nothing to check, so `report --check` exits 0 and says so. A team whose lineup block lists no absences counts as a known zero for injuries and suspensions; a page without a lineup block is missing them. FotMob's pages carry no season, so the season is derived from the kickoff date (July to June, or the calendar year for leagues such as MLS) and flagged as derived in `field_provenance`.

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

---

## Data Storage Structure

```
data/
├── raw/                        # Raw provider responses (preserved separately)
│   └── fotmob/                 # git-ignored; the workflow uploads it as a run artifact
│       ├── <fixture_id>.json   # Raw __NEXT_DATA__ envelope
│       └── ...
├── normalized/                 # Canonical research records
│   └── fotmob/
│       ├── <fixture_id>.json   # Normalized fixture record
│       └── ...
├── reports/                    # Coverage reports
│   ├── coverage_report.json
│   └── coverage_report.md
├── checkpoints/                # Collection run checkpoints
├── exports/                    # Exported datasets
│   └── fixtures.csv
└── index.json                  # Deduplication and provenance index
```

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
├── storage.py                  # JSON storage, indexing, deduplication, exports
├── leagues.py                  # League identities (from league_registry.py) and league-season fixture lists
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
