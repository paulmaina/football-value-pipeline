# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T06:51:23Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 3 |
| Fixtures stored | 3 |
| Successfully collected (complete) | 3 |
| Partially collected | 0 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **MET** (every required field at 100.0% of the fixtures in its phase)
- Fixtures by phase: pre-match `0`, post-match `3`
- Before kickoff xG, team and player statistics do not apply (n/a); lineups are reported, not required, until the match is played.

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 3 | 3 | 100.0% | met |
| Injury availability | 3 | 3 | 100.0% | met |
| Suspension availability | 3 | 3 | 100.0% | met |
| Team news availability | 3 | 3 | 100.0% | met |
| Form availability | 3 | 3 | 100.0% | met |
| Team statistics availability | 3 | 3 | 100.0% | met |
| Player statistics availability | 3 | 3 | 100.0% | met |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 3 | 3 | 100.0% | met |
| `league_name` | 3 | 3 | 100.0% | met |
| `season` | 3 | 3 | 100.0% | met |
| `kickoff_utc` | 3 | 3 | 100.0% | met |
| `home_team` | 3 | 3 | 100.0% | met |
| `away_team` | 3 | 3 | 100.0% | met |
| `match_status` | 3 | 3 | 100.0% | met |
| `team_form` | 3 | 3 | 100.0% | met |
| `recent_results` | 3 | 3 | 100.0% | met |
| `goals_scored_conceded` | 3 | 3 | 100.0% | met |
| `xg_match` | 3 | 3 | 100.0% | met |
| `xga_match` | 3 | 3 | 100.0% | met |
| `team_statistics` | 3 | 3 | 100.0% | met |
| `injuries_availability` | 3 | 3 | 100.0% | met |
| `suspensions` | 3 | 3 | 100.0% | met |
| `team_news` | 3 | 3 | 100.0% | met |
| `lineups_formations` | 3 | 3 | 100.0% | met |
| `player_statistics` | 3 | 3 | 100.0% | met |
| `head_to_head` | 3 | 3 | 100.0% | met |
| `weather_or_venue` | 3 | 3 | 100.0% | met |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `0`
- Stale records: `3`
- Oldest fetched timestamp: `2026-11-30T16:22:27Z`
- Newest fetched timestamp: `2026-11-30T16:22:30Z`

## Collection Limitations

- Provider: fotmob | Official API: False | Official Auth: False
- FotMob Terms of Use state: 'The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted.'
- robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.
- Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.

## Fixture Breakdown

| Fixture ID | Match | Status | xG | Injuries | Team News | Form | Stats | Missing Fields |
|---|---|---|---|---|---|---|---|---:|
| `6580843` | Houston Dynamo FC-vs-San Jose Earthquakes_Sat, Nov 28, 2026, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6580844` | Los Angeles FC-vs-St. Louis City_Sun, Nov 29, 2026, 01:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6580845` | Philadelphia Union-vs-New England Revolution_Sat, Nov 28, 2026, 21:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
