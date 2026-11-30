# Football Research Data Coverage Report

- Generated at (UTC): `2026-11-30T16:22:45Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 3 |
| Fixtures stored | 3 |
| Successfully collected (complete) | 3 |
| Partially collected | 0 |
| Collection failures | 0 |

## Key Feature Availability

| Feature | Available | Coverage |
|---|---:|---:|
| xG availability | 3 | 100.0% |
| Injury availability | 3 | 100.0% |
| Suspension availability | 0 | 0.0% |
| Team news availability | 3 | 100.0% |
| Form availability | 3 | 100.0% |
| Team statistics availability | 3 | 100.0% |
| Player statistics availability | 3 | 100.0% |

## Per-Field Coverage

| Field | Present | Total | Coverage |
|---|---:|---:|---:|
| `match_id` | 3 | 3 | 100.0% |
| `league_name` | 3 | 3 | 100.0% |
| `season` | 0 | 3 | 0.0% |
| `kickoff_utc` | 3 | 3 | 100.0% |
| `home_team` | 3 | 3 | 100.0% |
| `away_team` | 3 | 3 | 100.0% |
| `match_status` | 3 | 3 | 100.0% |
| `team_form` | 3 | 3 | 100.0% |
| `recent_results` | 3 | 3 | 100.0% |
| `goals_scored_conceded` | 3 | 3 | 100.0% |
| `xg_match` | 3 | 3 | 100.0% |
| `xga_match` | 3 | 3 | 100.0% |
| `team_statistics` | 3 | 3 | 100.0% |
| `injuries_availability` | 3 | 3 | 100.0% |
| `suspensions` | 0 | 3 | 0.0% |
| `team_news` | 3 | 3 | 100.0% |
| `lineups_formations` | 3 | 3 | 100.0% |
| `player_statistics` | 3 | 3 | 100.0% |
| `head_to_head` | 3 | 3 | 100.0% |
| `weather_or_venue` | 3 | 3 | 100.0% |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `3`
- Stale records: `0`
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
| `6580843` | Houston Dynamo FC-vs-San Jose Earthquakes_Sat, Nov 28, 2026, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 2 |
| `6580844` | Los Angeles FC-vs-St. Louis City_Sun, Nov 29, 2026, 01:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 2 |
| `6580845` | Philadelphia Union-vs-New England Revolution_Sat, Nov 28, 2026, 21:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 2 |
