# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T07:57:56Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 0 |
| Fixtures stored | 0 |
| Successfully collected (complete) | 0 |
| Partially collected | 0 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **NO FIXTURES STORED** (the store holds no fixtures, so there is nothing to check)
- Fixtures by phase: pre-match `0`, post-match `0`
- Before kickoff xG, team and player statistics do not apply (n/a); lineups are reported, not required, until the match is played.

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 0 | 0 | 0.0% | n/a |
| Injury availability | 0 | 0 | 0.0% | n/a |
| Suspension availability | 0 | 0 | 0.0% | n/a |
| Team news availability | 0 | 0 | 0.0% | n/a |
| Form availability | 0 | 0 | 0.0% | n/a |
| Team statistics availability | 0 | 0 | 0.0% | n/a |
| Player statistics availability | 0 | 0 | 0.0% | n/a |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 0 | 0 | 0.0% | n/a |
| `league_name` | 0 | 0 | 0.0% | n/a |
| `season` | 0 | 0 | 0.0% | n/a |
| `kickoff_utc` | 0 | 0 | 0.0% | n/a |
| `home_team` | 0 | 0 | 0.0% | n/a |
| `away_team` | 0 | 0 | 0.0% | n/a |
| `match_status` | 0 | 0 | 0.0% | n/a |
| `team_form` | 0 | 0 | 0.0% | n/a |
| `recent_results` | 0 | 0 | 0.0% | n/a |
| `goals_scored_conceded` | 0 | 0 | 0.0% | n/a |
| `xg_match` | 0 | 0 | 0.0% | n/a |
| `xga_match` | 0 | 0 | 0.0% | n/a |
| `team_statistics` | 0 | 0 | 0.0% | n/a |
| `injuries_availability` | 0 | 0 | 0.0% | n/a |
| `suspensions` | 0 | 0 | 0.0% | n/a |
| `team_news` | 0 | 0 | 0.0% | n/a |
| `lineups_formations` | 0 | 0 | 0.0% | n/a |
| `player_statistics` | 0 | 0 | 0.0% | n/a |
| `head_to_head` | 0 | 0 | 0.0% | n/a |
| `weather_or_venue` | 0 | 0 | 0.0% | n/a |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `0`
- Stale records: `0`
- Oldest fetched timestamp: `None`
- Newest fetched timestamp: `None`

## Collection Limitations

- Provider: fotmob | Official API: False | Official Auth: False
- FotMob Terms of Use state: 'The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted.'
- robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.
- Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.
