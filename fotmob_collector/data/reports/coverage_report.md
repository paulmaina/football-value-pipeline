# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T10:48:59Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 91 |
| Fixtures stored | 91 |
| Successfully collected (complete) | 71 |
| Partially collected | 20 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **MET** (every required field at 100.0% of the fixtures in its phase)
- Coverage profile: `backfill`
- Fixtures by phase: pre-match `24`, post-match `67`
- Finished matches need identity, status, goals, xG, xGA and team statistics; everything else is reported, not required. A match not yet played needs only identity and status.

## Look-ahead Readiness (next 24 hours)

- Forecast fixtures: `1`; ready `0`, missing fields `0`, not collected `1`

| Kickoff (UTC) | League | Match | FotMob ID | State | Missing required fields |
|---|---|---|---|---|---|
| 2026-12-01T20:00:00Z | Premier League | Coventry City vs Ipswich Town |  | not collected |  |

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 67 | 67 | 100.0% | met |
| Injury availability | 91 | 91 | 100.0% | reported |
| Suspension availability | 91 | 91 | 100.0% | reported |
| Team news availability | 70 | 91 | 76.92% | reported |
| Form availability | 71 | 91 | 78.02% | reported |
| Team statistics availability | 67 | 67 | 100.0% | met |
| Player statistics availability | 67 | 67 | 100.0% | reported |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 91 | 91 | 100.0% | met |
| `league_name` | 91 | 91 | 100.0% | met |
| `season` | 91 | 91 | 100.0% | met |
| `kickoff_utc` | 91 | 91 | 100.0% | met |
| `home_team` | 91 | 91 | 100.0% | met |
| `away_team` | 91 | 91 | 100.0% | met |
| `match_status` | 91 | 91 | 100.0% | met |
| `team_form` | 71 | 91 | 78.02% | reported |
| `recent_results` | 71 | 91 | 78.02% | reported |
| `goals_scored_conceded` | 91 | 91 | 100.0% | met |
| `xg_match` | 67 | 67 | 100.0% | met |
| `xga_match` | 67 | 67 | 100.0% | met |
| `team_statistics` | 67 | 67 | 100.0% | met |
| `injuries_availability` | 91 | 91 | 100.0% | reported |
| `suspensions` | 91 | 91 | 100.0% | reported |
| `team_news` | 70 | 91 | 76.92% | reported |
| `lineups_formations` | 67 | 91 | 73.63% | reported |
| `player_statistics` | 67 | 67 | 100.0% | reported |
| `head_to_head` | 89 | 91 | 97.8% | reported |
| `weather_or_venue` | 91 | 91 | 100.0% | reported |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `91`
- Stale records: `0`
- Oldest fetched timestamp: `2026-12-01T10:31:46Z`
- Newest fetched timestamp: `2026-12-01T10:48:56Z`

## Collection Limitations

- Provider: fotmob | Official API: False | Official Auth: False
- FotMob Terms of Use state: 'The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted.'
- robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.
- Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.

## Fixture Breakdown

| Fixture ID | Match | Status | xG | Injuries | Team News | Form | Stats | Missing Fields |
|---|---|---|---|---|---|---|---|---:|
| `1000023212` | Alanyaspor-vs-Gaziantep FK_Sun, Jan 24, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
| `1000023225` | Gençlerbirliği-vs-Göztepe_Sun, Jan 31, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
| `1000023226` | Kasımpaşa-vs-Çorum FK_Sun, Jan 31, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
| `1000023243` | Gaziantep FK-vs-Göztepe_Sun, Feb 14, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
| `4205562` | Almeria-vs-Deportivo Alaves_Fri, Jan 26, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216641` | Vitesse-vs-Fortuna Sittard_Sun, Apr 28, 2024, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233519` | Portimonense-vs-Moreirense_Sun, Apr 28, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257246` | Ankaragücü-vs-Kasımpaşa_Sat, Jan 13, 2024, 10:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506947` | Espanyol-vs-Real Valladolid_Fri, Jan 17, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508636` | Ajax-vs-RKC Waalwijk_Sat, Jan 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539174` | Boavista-vs-Famalicao_Fri, Jan 31, 2025, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549790` | Hatayspor-vs-Galatasaray_Fri, Jan 17, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549896` | Adana Demirspor-vs-Trabzonspor_Sat, Apr 19, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549920` | Eyüpspor-vs-Adana Demirspor_Mon, Apr 14, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813589` | Liverpool-vs-Burnley_Sat, Jan 17, 2026, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813638` | Crystal Palace-vs-Wolverhampton Wanderers_Sun, Feb 22, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813724` | Wolverhampton Wanderers-vs-Sunderland_Sat, May 2, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815457` | Telstar-vs-NAC Breda_Fri, Feb 27, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815474` | Go Ahead Eagles-vs-NAC Breda_Sun, Mar 15, 2026, 15:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815494` | NAC Breda-vs-Sparta Rotterdam_Sun, Apr 5, 2026, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842522` | Antalyaspor-vs-Fenerbahçe_Sun, Mar 1, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844346` | Estoril-vs-Tondela_Sat, Feb 7, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844357` | AVS Futebol SAD-vs-Estoril_Sun, Feb 15, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844359` | Benfica-vs-AVS Futebol SAD_Sat, Feb 21, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781711` | Excelsior-vs-PSV Eindhoven_Sat, Aug 15, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781732` | FC Groningen-vs-FC Twente_Sun, Sep 6, 2026, 10:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781747` | Fortuna Sittard-vs-Ajax_Sat, Sep 12, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781759` | Feyenoord-vs-AZ Alkmaar_Sat, Oct 10, 2026, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781762` | PSV Eindhoven-vs-SC Heerenveen_Fri, Oct 9, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781770` | NEC Nijmegen-vs-Fortuna Sittard_Sun, Oct 18, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781773` | FC Twente-vs-FC Utrecht_Sun, Oct 18, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781778` | Sparta Rotterdam-vs-Ajax_Sun, Oct 25, 2026, 15:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781812` | FC Twente-vs-Willem II_Sun, Nov 22, 2026, 11:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781818` | NEC Nijmegen-vs-FC Twente_Sun, Nov 29, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781820` | PSV Eindhoven-vs-Go Ahead Eagles_Sat, Nov 28, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5781838` | FC Twente-vs-Sparta Rotterdam_Sat, Dec 12, 2026, 19:00 UTC | complete | No | Yes | Yes | Yes | No | 5 |
| `5795425` | AFC Bournemouth-vs-Everton_Sat, Aug 29, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795431` | Liverpool-vs-Nottingham Forest_Sat, Aug 29, 2026, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795443` | Newcastle United-vs-AFC Bournemouth_Sat, Sep 5, 2026, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795446` | Aston Villa-vs-Nottingham Forest_Sat, Sep 12, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795452` | Manchester United-vs-Manchester City_Sun, Sep 13, 2026, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795453` | Sunderland-vs-Arsenal_Sat, Sep 12, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795458` | Everton-vs-Ipswich Town_Sat, Sep 19, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795478` | Everton-vs-Chelsea_Sat, Oct 17, 2026, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795483` | Nottingham Forest-vs-Arsenal_Sun, Oct 18, 2026, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795500` | Hull City-vs-Ipswich Town_Sat, Oct 31, 2026, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795517` | Brentford-vs-Everton_Mon, Nov 23, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795521` | Liverpool-vs-Manchester United_Sun, Nov 22, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5795554` | Tottenham Hotspur-vs-Arsenal_Sun, Dec 6, 2026, 16:30 UTC | complete | No | Yes | Yes | Yes | No | 5 |
| `5795566` | Arsenal-vs-Manchester United_Sun, Dec 20, 2026, 16:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5795569` | Chelsea-vs-Aston Villa_Mon, Dec 21, 2026, 20:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5795597` | Brentford-vs-Crystal Palace_Sat, Jan 2, 2027, 15:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868063` | Real Betis-vs-Getafe_Thu, Sep 17, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868077` | Osasuna-vs-Rayo Vallecano_Sat, Sep 19, 2026, 12:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868086` | Málaga-vs-Espanyol_Fri, Oct 9, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868105` | Barcelona-vs-Real Madrid_Sun, Oct 25, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868120` | Villarreal-vs-Espanyol_Fri, Oct 30, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868128` | Sevilla-vs-Deportivo Alavés_Fri, Nov 6, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868137` | Racing Santander-vs-Real Sociedad_Sun, Nov 22, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868149` | Real Sociedad-vs-Sevilla_Sun, Nov 29, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868183` | Espanyol-vs-Barcelona_Sun, Jan 3, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868190` | Villarreal-vs-Sevilla_Sun, Jan 3, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868197` | Osasuna-vs-Barcelona_Sun, Jan 10, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868198` | Real Madrid-vs-Levante_Sun, Jan 10, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868199` | Sevilla-vs-Celta Vigo_Sun, Jan 10, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868204` | Barcelona-vs-Elche_Sun, Jan 17, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868218` | Real Madrid-vs-Real Betis_Sun, Jan 24, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868220` | Valencia-vs-Sevilla_Sun, Jan 24, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5868248` | Sevilla-vs-Espanyol_Sun, Feb 14, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 9 |
| `5887636` | Alverca-vs-Rio Ave_Sat, Sep 19, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887639` | Gil Vicente-vs-Marítimo_Sat, Sep 19, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887653` | Benfica-vs-Vitória de Guimarães_Sun, Oct 11, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887654` | Alverca-vs-Arouca_Sat, Oct 24, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887655` | Estrela da Amadora-vs-Casa Pia AC_Sat, Oct 24, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887659` | Rio Ave-vs-Famalicão_Sun, Oct 25, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887665` | Braga-vs-Famalicão_Sun, Nov 1, 2026, 20:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887666` | Casa Pia AC-vs-Sporting CP_Fri, Oct 30, 2026, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887673` | Estrela da Amadora-vs-Benfica_Sun, Nov 8, 2026, 20:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887688` | Benfica-vs-Famalicão_Mon, Nov 30, 2026, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887705` | FC Porto-vs-Estrela da Amadora_Sun, Dec 13, 2026, 20:30 UTC | complete | No | Yes | Yes | Yes | No | 5 |
| `5887716` | Sporting CP-vs-Estoril_Tue, Dec 22, 2026, 20:45 UTC | partial | No | Yes | No | No | No | 8 |
| `5887745` | Estrela da Amadora-vs-Alverca_Sun, Jan 24, 2027, 17:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5887770` | Estoril-vs-Benfica_Sun, Feb 7, 2027, 17:00 UTC | partial | No | Yes | No | No | No | 9 |
| `5904761` | Rizespor-vs-Fenerbahçe_Sat, Oct 10, 2026, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904782` | Galatasaray-vs-Fenerbahçe_Mon, Oct 26, 2026, 18:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904790` | Konyaspor-vs-Galatasaray_Fri, Oct 30, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904802` | Samsunspor-vs-Konyaspor_Sat, Nov 7, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904808` | Konyaspor-vs-Beşiktaş_Sun, Nov 22, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904809` | Galatasaray-vs-Samsunspor_Sat, Nov 21, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904831` | Eyüpspor-vs-Galatasaray_Sat, Dec 12, 2026, 16:00 UTC | complete | No | Yes | No | Yes | No | 6 |
| `5904844` | Konyaspor-vs-Eyüpspor_Sat, Dec 19, 2026, 10:30 UTC | partial | No | Yes | No | No | No | 8 |
