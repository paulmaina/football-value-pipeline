# Football Research Data Collector — FotMob Provider

A standalone, provider-independent Python application that collects fixture-level football research data from FotMob for use in prediction model research.

> **This is a research and data feasibility project.** It is entirely separate from any existing football prediction pipeline.

---

## Feasibility Assessment

### What Works

| Capability | Status | Notes |
|---|---|---|
| Match detail retrieval | ✅ Working | Via public SSR match pages (`/matches/<slug>/<id>`) |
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

```powershell
# Navigate to the project directory
cd "k:\Betting Pipeline\fobmob scrapper"

# Verify Python version
python --version  # Should be 3.10+

# (Optional) Install pytest for running tests
python -m pip install pytest
```

---

## CLI Usage

All commands use `python fotmob_research.py <command> [options]`.

### Collect Fixtures by Match URL or ID

```powershell
# Collect by full URL
python fotmob_research.py collect-fixture --fixture "https://www.fotmob.com/matches/arsenal-vs-chelsea/4506398"

# Collect by fixture ID
python fotmob_research.py collect-fixture --fixture 4506398

# Collect multiple fixtures
python fotmob_research.py collect-fixture --fixture 4506398 4506399 4506400

# Force refresh (ignore cache)
python fotmob_research.py collect-fixture --fixture 4506398 --force
```

### Discover and Collect from Sitemap

```powershell
# Discover 5 matches from FotMob's public sitemap and collect them
python fotmob_research.py collect-sitemap --limit 5

# Use a specific sub-sitemap index
python fotmob_research.py collect-sitemap --limit 10 --sitemap-index 2
```

### Collect by Date (requires a local listing file)

```powershell
# Date-based SSR discovery is unavailable on FotMob; supply a local listing JSON
python fotmob_research.py collect-date --date 20261130 --listing-file matches_20261130.json
```

### Collect by League and Date

```powershell
python fotmob_research.py collect-league --league "Premier League" --date 20261130 --listing-file matches_20261130.json
```

### Ingest a Previously Saved Raw JSON File

```powershell
python fotmob_research.py ingest-raw --file data/raw/fotmob/4506398.json
```

### Update Previously Collected Fixtures

```powershell
# Update only stale/failed fixtures
python fotmob_research.py update-fixtures

# Force re-fetch all fixtures
python fotmob_research.py update-fixtures --all
```

### Generate Coverage Report

```powershell
python fotmob_research.py report
# Output: data/reports/coverage_report.json and coverage_report.md
```

### Coverage Requirements

`football_research/coverage_requirements.json` lists the fields every stored fixture must have, by phase:

- **Pre-match** (not finished): identity, league, season, kickoff, teams, status, form, recent results, goals, injuries, suspensions, team news, head-to-head and venue. xG, team and player statistics do not exist before a match is played, so they are *n/a* and leave the coverage denominators; lineups are reported but not required (they appear about an hour before kickoff).
- **Post-match** (finished): all 20 tracked fields.

The report's Key Feature Availability and Per-Field Coverage tables show each field's requirement status, and a **Coverage Requirements** section gives the verdict and lists every fixture that misses a required field. `report --check` exits with code 3 when the verdict is NOT MET (the manual workflow then fails after publishing). A team whose lineup block lists no absences counts as a known zero for injuries and suspensions; a page without a lineup block is missing them. FotMob's pages carry no season, so the season is derived from the kickoff date (July to June, or the calendar year for leagues such as MLS) and flagged as derived in `field_provenance`.

`update-fixtures` refreshes fixtures in the look-ahead first, then records that miss a required field (for example a match stored before kickoff that has finished since), then stale or failed ones. `renormalize` re-extracts every stored raw payload with the current rules without any request.

### Inspect Available Fields

```powershell
# Show provider field catalog
python fotmob_research.py inspect-fields

# Show fields from a specific collected fixture
python fotmob_research.py inspect-fields --fixture-id 6580843
```

### Export Collected Data

```powershell
# Export to JSON (default)
python fotmob_research.py export

# Export to CSV
python fotmob_research.py export --format csv

# Export to JSONL
python fotmob_research.py export --format jsonl --output my_export.jsonl
```

### Show Provider Capabilities

```powershell
python fotmob_research.py capabilities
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
│   └── fotmob/
│       ├── 6580843.json        # Raw __NEXT_DATA__ envelope
│       └── ...
├── normalized/                 # Canonical research records
│   └── fotmob/
│       ├── 6580843.json        # Normalized fixture record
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

```powershell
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
fotmob_research.py              # Entry point (legacy-compatible)
football_research/
├── __init__.py                 # Package
├── models.py                   # Provider-independent data models
├── config.py                   # Configuration (env vars, no hardcoded secrets)
├── logging_utils.py            # Structured logging with credential redaction
├── auth.py                     # Auth abstractions and session management
├── http_client.py              # Polite HTTP client (robots.txt, rate limiting, retries)
├── extraction.py               # Match research extraction orchestrator
├── normalization.py            # Data normalization, validation, field tracking
├── storage.py                  # JSON storage, indexing, deduplication, exports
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
