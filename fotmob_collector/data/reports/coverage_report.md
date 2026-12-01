# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T11:06:36Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 185 |
| Fixtures stored | 185 |
| Successfully collected (complete) | 150 |
| Partially collected | 35 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **MET** (every required field at 100.0% of the fixtures in its phase)
- Coverage profile: `backfill`
- Fixtures by phase: pre-match `41`, post-match `144`
- Finished matches need identity, status, goals, xG, xGA and team statistics; everything else is reported, not required. A match not yet played needs only identity and status.

## Look-ahead Readiness (next 24 hours)

- Forecast fixtures: `1`; ready `0`, missing fields `0`, not collected `1`

| Kickoff (UTC) | League | Match | FotMob ID | State | Missing required fields |
|---|---|---|---|---|---|
| 2026-12-01T20:00:00Z | Premier League | Coventry City vs Ipswich Town |  | not collected |  |

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 144 | 144 | 100.0% | met |
| Injury availability | 185 | 185 | 100.0% | reported |
| Suspension availability | 185 | 185 | 100.0% | reported |
| Team news availability | 149 | 185 | 80.54% | reported |
| Form availability | 150 | 185 | 81.08% | reported |
| Team statistics availability | 144 | 144 | 100.0% | met |
| Player statistics availability | 144 | 144 | 100.0% | reported |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 185 | 185 | 100.0% | met |
| `league_name` | 185 | 185 | 100.0% | met |
| `season` | 185 | 185 | 100.0% | met |
| `kickoff_utc` | 185 | 185 | 100.0% | met |
| `home_team` | 185 | 185 | 100.0% | met |
| `away_team` | 185 | 185 | 100.0% | met |
| `match_status` | 185 | 185 | 100.0% | met |
| `team_form` | 150 | 185 | 81.08% | reported |
| `recent_results` | 150 | 185 | 81.08% | reported |
| `goals_scored_conceded` | 185 | 185 | 100.0% | met |
| `xg_match` | 144 | 144 | 100.0% | met |
| `xga_match` | 144 | 144 | 100.0% | met |
| `team_statistics` | 144 | 144 | 100.0% | met |
| `injuries_availability` | 185 | 185 | 100.0% | reported |
| `suspensions` | 185 | 185 | 100.0% | reported |
| `team_news` | 149 | 185 | 80.54% | reported |
| `lineups_formations` | 144 | 185 | 77.84% | reported |
| `player_statistics` | 144 | 144 | 100.0% | reported |
| `head_to_head` | 170 | 185 | 91.89% | reported |
| `weather_or_venue` | 185 | 185 | 100.0% | reported |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `185`
- Stale records: `0`
- Oldest fetched timestamp: `2026-12-01T10:31:46Z`
- Newest fetched timestamp: `2026-12-01T11:06:33Z`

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
| `4219433` | Clermont Foot-vs-Toulouse_Sun, Mar 31, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230763` | Torino-vs-Salernitana_Sun, Feb 4, 2024, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233519` | Portimonense-vs-Moreirense_Sun, Apr 28, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257246` | Ankaragücü-vs-Kasımpaşa_Sat, Jan 13, 2024, 10:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315026` | Arsenal-vs-Sevilla_Wed, Nov 8, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315027` | PSV Eindhoven-vs-Lens_Wed, Nov 8, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315067` | Salzburg-vs-Benfica_Tue, Dec 12, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315089` | Toulouse-vs-Union St.Gilloise_Thu, Nov 30, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315099` | Ajax-vs-Brighton & Hove Albion_Thu, Nov 9, 2023, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315140` | Aris Limassol-vs-Sparta Prague_Thu, Dec 14, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4384264` | Sparta Prague-vs-Galatasaray_Thu, Feb 22, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4430809` | Atalanta-vs-Sporting CP_Thu, Mar 14, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506947` | Espanyol-vs-Real Valladolid_Fri, Jan 17, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508636` | Ajax-vs-RKC Waalwijk_Sat, Jan 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4513835` | Montpellier-vs-Monaco_Fri, Jan 17, 2025, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534753` | Union Berlin-vs-Holstein Kiel_Sun, Mar 2, 2025, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534818` | Holstein Kiel-vs-Borussia Mönchengladbach_Sat, Apr 26, 2025, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535504` | Empoli-vs-Cagliari_Sun, Apr 6, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539174` | Boavista-vs-Famalicao_Fri, Jan 31, 2025, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549790` | Hatayspor-vs-Galatasaray_Fri, Jan 17, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549896` | Adana Demirspor-vs-Trabzonspor_Sat, Apr 19, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549920` | Eyüpspor-vs-Adana Demirspor_Mon, Apr 14, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4621522` | RB Leipzig-vs-Aston Villa_Tue, Dec 10, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4621549` | Brest-vs-Real Madrid_Wed, Jan 29, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4621640` | Salzburg-vs-Brest_Tue, Oct 1, 2024, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622031` | Slavia Prague-vs-Ajax_Thu, Oct 3, 2024, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622061` | Ferencvaros-vs-AZ Alkmaar_Thu, Jan 30, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622076` | Olympiacos-vs-Rangers_Thu, Nov 7, 2024, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4622091` | Union St.Gilloise-vs-Nice_Thu, Dec 12, 2024, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4737560` | Arsenal-vs-PSV Eindhoven_Wed, Mar 12, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4737595` | Eintracht Frankfurt-vs-Ajax_Thu, Mar 13, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803284` | Parma-vs-Hellas Verona_Sun, Feb 15, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813589` | Liverpool-vs-Burnley_Sat, Jan 17, 2026, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813638` | Crystal Palace-vs-Wolverhampton Wanderers_Sun, Feb 22, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813724` | Wolverhampton Wanderers-vs-Sunderland_Sat, May 2, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815457` | Telstar-vs-NAC Breda_Fri, Feb 27, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815474` | Go Ahead Eagles-vs-NAC Breda_Sun, Mar 15, 2026, 15:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815494` | NAC Breda-vs-Sparta Rotterdam_Sun, Apr 5, 2026, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829553` | FC Heidenheim-vs-Bayer Leverkusen_Sat, Mar 21, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829593` | Wolfsburg-vs-Borussia Mönchengladbach_Sat, Apr 25, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830625` | Metz-vs-Lyon_Sun, Jan 25, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830669` | Metz-vs-Brest_Sun, Mar 1, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830735` | Rennes-vs-Nantes_Sun, Apr 26, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830760` | Nantes-vs-Toulouse_Sun, May 17, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842522` | Antalyaspor-vs-Fenerbahçe_Sun, Mar 1, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844346` | Estoril-vs-Tondela_Sat, Feb 7, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844357` | AVS Futebol SAD-vs-Estoril_Sun, Feb 15, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844359` | Benfica-vs-AVS Futebol SAD_Sat, Feb 21, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947123` | Kairat Almaty-vs-Real Madrid_Tue, Sep 30, 2025, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4947146` | Barcelona-vs-Eintracht Frankfurt_Tue, Dec 9, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947158` | Paris Saint-Germain-vs-Newcastle United_Wed, Jan 28, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947839` | Celtic-vs-FC Utrecht_Thu, Jan 29, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947861` | Ludogorets Razgrad-vs-PAOK Thessaloniki_Thu, Dec 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `5161895` | FK Crvena Zvezda-vs-Lille_Thu, Feb 26, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5205732` | Manchester City-vs-Real Madrid_Tue, Mar 17, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5205812` | Bayern München-vs-Paris Saint-Germain_Wed, May 6, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5206103` | Lyon-vs-Celta Vigo_Thu, Mar 19, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749662` | Cagliari-vs-Lecce_Mon, Sep 7, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749671` | Como-vs-Parma_Mon, Sep 14, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749673` | Inter-vs-Udinese_Mon, Sep 14, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749703` | Fiorentina-vs-Como_Sun, Oct 18, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749718` | Torino-vs-Monza_Fri, Oct 23, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749726` | Parma-vs-Udinese_Wed, Oct 28, 2026, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749739` | Udinese-vs-Roma_Sat, Oct 31, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749750` | Milan-vs-Frosinone_Sun, Nov 22, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749767` | Torino-vs-Lazio_Sat, Nov 28, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749774` | Genoa-vs-Torino_Sun, Dec 6, 2026, 11:30 UTC | complete | No | Yes | Yes | Yes | No | 5 |
| `5749805` | Inter-vs-Sassuolo_Sun, Jan 3, 2027, 11:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5749809` | Udinese-vs-Atalanta_Sun, Jan 3, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5749816` | Lecce-vs-Parma_Wed, Jan 6, 2027, 14:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5749842` | Como-vs-Napoli_Sun, Jan 24, 2027, 17:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5749845` | Genoa-vs-Parma_Sun, Jan 24, 2027, 17:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5749878` | Torino-vs-Sassuolo_Sun, Feb 14, 2027, 17:30 UTC | partial | No | Yes | No | No | No | 9 |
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
| `5802917` | Strasbourg-vs-Lens_Sat, Aug 29, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802926` | Toulouse-vs-Lille_Thu, Sep 3, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802929` | Brest-vs-Paris Saint-Germain_Sun, Sep 13, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802934` | Paris FC-vs-Lyon_Sat, Sep 12, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802936` | Strasbourg-vs-Monaco_Sat, Sep 12, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802957` | Le Mans-vs-Toulouse_Fri, Oct 16, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802959` | Lorient-vs-Monaco_Sun, Oct 18, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802979` | Paris FC-vs-Monaco_Sun, Nov 1, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802981` | Troyes-vs-Le Mans_Sat, Oct 31, 2026, 19:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5802993` | Lorient-vs-Rennes_Sun, Nov 22, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5803033` | Toulouse-vs-Angers_Sat, Jan 2, 2027, 20:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5803089` | Strasbourg-vs-Marseille_Sat, Feb 20, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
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
| `5881173` | Eintracht Frankfurt-vs-Freiburg_Sat, Sep 19, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881195` | Union Berlin-vs-Borussia Dortmund_Sat, Oct 17, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881207` | Bayer Leverkusen-vs-VfB Stuttgart_Sat, Oct 31, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881208` | Bayern München-vs-Borussia Dortmund_Sat, Oct 31, 2026, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881216` | 1. FC Köln-vs-Bayer Leverkusen_Sun, Nov 8, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881218` | Hamburger SV-vs-Borussia Mönchengladbach_Fri, Nov 6, 2026, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881232` | Werder Bremen-vs-Hamburger SV_Sun, Nov 22, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881255` | Hoffenheim-vs-Bayern München_Sun, Dec 13, 2026, 16:30 UTC | complete | No | Yes | No | Yes | No | 6 |
| `5881268` | Union Berlin-vs-Hoffenheim_Sun, Dec 20, 2026, 16:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5881281` | 1. FC Köln-vs-Borussia Dortmund_Tue, Jan 12, 2027, 19:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5881291` | Hamburger SV-vs-Augsburg_Sat, Jan 16, 2027, 14:30 UTC | partial | No | Yes | No | No | No | 8 |
| `5881309` | 1. FC Köln-vs-VfB Stuttgart_Sat, Jan 30, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
| `5881318` | Hamburger SV-vs-RB Leipzig_Sat, Feb 6, 2027, 00:00 UTC | partial | No | Yes | No | No | No | 8 |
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
| `6106238` | Bayern München-vs-Arsenal_Wed, Oct 21, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6106246` | Liverpool-vs-Atlético Madrid_Wed, Sep 9, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6106255` | Manchester City-vs-Sporting CP_Wed, Jan 27, 2027, 20:00 UTC | partial | No | Yes | Yes | No | No | 7 |
| `6106276` | Roma-vs-Lille_Wed, Jan 27, 2027, 20:00 UTC | partial | No | Yes | No | No | No | 8 |
| `6106306` | Feyenoord-vs-Inter_Tue, Nov 3, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6106309` | Feyenoord-vs-Como_Wed, Oct 14, 2026, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `6106312` | Lille-vs-Galatasaray_Wed, Oct 21, 2026, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `6106330` | Fenerbahçe-vs-Liverpool_Wed, Nov 4, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `6106391` | Slavia Prague-vs-Villarreal_Wed, Nov 25, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6112242` | Bayer Leverkusen-vs-Marseille_Thu, Nov 5, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6112261` | Lyon-vs-Lillestrøm_Thu, Nov 26, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `6112274` | Marseille-vs-Olympiacos_Thu, Oct 15, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6112285` | Viktoria Plzeň-vs-Levski Sofia_Thu, Oct 22, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6112373` | OFI Crete-vs-Hoffenheim_Thu, Sep 17, 2026, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
