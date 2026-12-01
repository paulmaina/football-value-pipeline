# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T10:31:56Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 5 |
| Fixtures stored | 5 |
| Successfully collected (complete) | 5 |
| Partially collected | 0 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **MET** (every required field at 100.0% of the fixtures in its phase)
- Coverage profile: `backfill`
- Fixtures by phase: pre-match `1`, post-match `4`
- Finished matches need identity, status, goals, xG, xGA and team statistics; everything else is reported, not required. A match not yet played needs only identity and status.

## Look-ahead Readiness (next 24 hours)

- Forecast fixtures: `1`; ready `0`, missing fields `0`, not collected `1`

| Kickoff (UTC) | League | Match | FotMob ID | State | Missing required fields |
|---|---|---|---|---|---|
| 2026-12-01T20:00:00Z | Premier League | Coventry City vs Ipswich Town |  | not collected |  |

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 4 | 4 | 100.0% | met |
| Injury availability | 5 | 5 | 100.0% | reported |
| Suspension availability | 5 | 5 | 100.0% | reported |
| Team news availability | 5 | 5 | 100.0% | reported |
| Form availability | 5 | 5 | 100.0% | reported |
| Team statistics availability | 4 | 4 | 100.0% | met |
| Player statistics availability | 4 | 4 | 100.0% | reported |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 5 | 5 | 100.0% | met |
| `league_name` | 5 | 5 | 100.0% | met |
| `season` | 5 | 5 | 100.0% | met |
| `kickoff_utc` | 5 | 5 | 100.0% | met |
| `home_team` | 5 | 5 | 100.0% | met |
| `away_team` | 5 | 5 | 100.0% | met |
| `match_status` | 5 | 5 | 100.0% | met |
| `team_form` | 5 | 5 | 100.0% | reported |
| `recent_results` | 5 | 5 | 100.0% | reported |
| `goals_scored_conceded` | 5 | 5 | 100.0% | met |
| `xg_match` | 4 | 4 | 100.0% | met |
| `xga_match` | 4 | 4 | 100.0% | met |
| `team_statistics` | 4 | 4 | 100.0% | met |
| `injuries_availability` | 5 | 5 | 100.0% | reported |
| `suspensions` | 5 | 5 | 100.0% | reported |
| `team_news` | 5 | 5 | 100.0% | reported |
| `lineups_formations` | 4 | 5 | 80.0% | reported |
| `player_statistics` | 4 | 4 | 100.0% | reported |
| `head_to_head` | 5 | 5 | 100.0% | reported |
| `weather_or_venue` | 5 | 5 | 100.0% | reported |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `5`
- Stale records: `0`
- Oldest fetched timestamp: `2026-12-01T10:31:43Z`
- Newest fetched timestamp: `2026-12-01T10:31:53Z`

## Collection Limitations

- Provider: fotmob | Official API: False | Official Auth: False
- FotMob Terms of Use state: 'The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted.'
- robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.
- Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.

## Fixture Breakdown

| Fixture ID | Match | Status | xG | Injuries | Team News | Form | Stats | Missing Fields |
|---|---|---|---|---|---|---|---|---:|
| `4508636` | Ajax-vs-RKC Waalwijk_Sat, Jan 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815494` | NAC Breda-vs-Sparta Rotterdam_Sun, Apr 5, 2026, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781759` | Feyenoord-vs-AZ Alkmaar_Sat, Oct 10, 2026, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781773` | FC Twente-vs-FC Utrecht_Sun, Oct 18, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781838` | FC Twente-vs-Sparta Rotterdam_Sat, Dec 12, 2026, 19:00 UTC | complete | No | Yes | Yes | Yes | No | 5 |
