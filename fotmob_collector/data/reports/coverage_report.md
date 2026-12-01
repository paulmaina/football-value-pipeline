# Football Research Data Coverage Report

- Generated at (UTC): `2026-12-01T12:57:15Z`

## Collection Summary

| Metric | Count |
|---|---:|
| Fixtures attempted | 267 |
| Fixtures stored | 267 |
| Successfully collected (complete) | 267 |
| Partially collected | 0 |
| Collection failures | 0 |

## Coverage Requirements

- Verdict: **MET** (every required field at 100.0% of the fixtures in its phase)
- Coverage profile: `backfill`
- Fixtures by phase: pre-match `0`, post-match `267`
- Finished matches need identity, status, goals, xG, xGA and team statistics; everything else is reported, not required. A match not yet played needs only identity and status.

## Competitions

- Mapped by FotMob number (parentLeagueId, else leagueId) to a league_registry key, never by name.
- Stored records by league: Bundesliga `24`, EPL `28`, Eredivisie `28`, LaLiga `26`, Ligue1 `28`, PrimeiraLiga `31`, SerieA `28`, SuperLig `25`, UCL `25`, UEL `24`
- Unmapped records: `0`

## Look-ahead Readiness (next 24 hours)

- Forecast fixtures: `1`; ready `0`, missing fields `0`, not collected `1`

| Kickoff (UTC) | League | Match | FotMob ID | State | Missing required fields |
|---|---|---|---|---|---|
| 2026-12-01T20:00:00Z | Premier League | Coventry City vs Ipswich Town |  | not collected |  |

## Key Feature Availability

| Feature | Available | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| xG availability | 267 | 267 | 100.0% | met |
| Injury availability | 267 | 267 | 100.0% | reported |
| Suspension availability | 267 | 267 | 100.0% | reported |
| Team news availability | 267 | 267 | 100.0% | reported |
| Form availability | 267 | 267 | 100.0% | reported |
| Team statistics availability | 267 | 267 | 100.0% | met |
| Player statistics availability | 266 | 267 | 99.63% | reported |

## Per-Field Coverage

| Field | Present | Applicable | Coverage | Requirement |
|---|---:|---:|---:|---|
| `match_id` | 267 | 267 | 100.0% | met |
| `league_name` | 267 | 267 | 100.0% | met |
| `season` | 267 | 267 | 100.0% | met |
| `kickoff_utc` | 267 | 267 | 100.0% | met |
| `home_team` | 267 | 267 | 100.0% | met |
| `away_team` | 267 | 267 | 100.0% | met |
| `match_status` | 267 | 267 | 100.0% | met |
| `team_form` | 267 | 267 | 100.0% | reported |
| `recent_results` | 267 | 267 | 100.0% | reported |
| `goals_scored_conceded` | 267 | 267 | 100.0% | met |
| `xg_match` | 267 | 267 | 100.0% | met |
| `xga_match` | 267 | 267 | 100.0% | met |
| `team_statistics` | 267 | 267 | 100.0% | met |
| `injuries_availability` | 267 | 267 | 100.0% | reported |
| `suspensions` | 267 | 267 | 100.0% | reported |
| `team_news` | 267 | 267 | 100.0% | reported |
| `lineups_formations` | 267 | 267 | 100.0% | reported |
| `player_statistics` | 266 | 267 | 99.63% | reported |
| `head_to_head` | 250 | 267 | 93.63% | reported |
| `weather_or_venue` | 267 | 267 | 100.0% | reported |

## Data Freshness

- Stale threshold: `12.0 hours`
- Fresh records: `267`
- Stale records: `0`
- Oldest fetched timestamp: `2026-12-01T10:31:46Z`
- Newest fetched timestamp: `2026-12-01T12:57:12Z`

## Collection Limitations

- Provider: fotmob | Official API: False | Official Auth: False
- FotMob Terms of Use state: 'The use of automatic services (robots, crawler, indexing etc.) as well as other methods for systematic or regular use is not permitted.'
- robots.txt disallows /api/* and /auth/* for User-agent: *; legacy /api/matches, /api/match, /api/matchDetails returned HTTP 404.
- Date-based SSR homepage (/?date=YYYYMMDD) only contains appFallback without fixture listings.

## Fixture Breakdown

| Fixture ID | Match | Status | xG | Injuries | Team News | Form | Stats | Missing Fields |
|---|---|---|---|---|---|---|---|---:|
| `4193490` | Arsenal-vs-Manchester United_Sun, Sep 3, 2023, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4193570` | AFC Bournemouth-vs-Newcastle United_Sat, Nov 11, 2023, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4193722` | Crystal Palace-vs-Brentford_Sat, Dec 30, 2023, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4193796` | Manchester City-vs-Manchester United_Sun, Mar 3, 2024, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4193872` | Aston Villa-vs-Chelsea_Sat, Apr 27, 2024, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4205380` | Osasuna-vs-Barcelona_Sun, Sep 3, 2023, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4205455` | Deportivo Alaves-vs-Almeria_Sun, Nov 5, 2023, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4205542` | Sevilla-vs-Deportivo Alaves_Fri, Jan 12, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4205562` | Almeria-vs-Deportivo Alaves_Fri, Jan 26, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4205608` | Mallorca-vs-Girona_Sun, Mar 3, 2024, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4205691` | Villarreal-vs-Sevilla_Sat, May 11, 2024, 14:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216402` | Fortuna Sittard-vs-Ajax_Sun, Sep 3, 2023, 12:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216464` | FC Utrecht-vs-FC Twente_Sun, Nov 5, 2023, 11:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216529` | NEC Nijmegen-vs-FC Twente_Sat, Jan 20, 2024, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216590` | Go Ahead Eagles-vs-PSV Eindhoven_Fri, Mar 8, 2024, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4216641` | Vitesse-vs-Fortuna Sittard_Sun, Apr 28, 2024, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219192` | Marseille-vs-Strasbourg_Fri, Jan 12, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219246` | Rennes-vs-Lorient_Sun, Mar 3, 2024, 16:05 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219283` | Toulouse-vs-Clermont Foot_Sun, Sep 3, 2023, 11:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219352` | Lyon-vs-Metz_Sun, Nov 5, 2023, 12:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219433` | Clermont Foot-vs-Toulouse_Sun, Mar 31, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4219519` | Clermont Foot-vs-Reims_Sun, Apr 28, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4221751` | Wolfsburg-vs-Union Berlin_Sat, Sep 16, 2023, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4221898` | 1. FC Köln-vs-Borussia Dortmund_Sat, Jan 20, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4221950` | Bayern München-vs-FC Heidenheim_Sat, Nov 11, 2023, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4222124` | 1. FC Köln-vs-Bayer Leverkusen_Sun, Mar 3, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4222356` | Bayer Leverkusen-vs-VfB Stuttgart_Sat, Apr 27, 2024, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230566` | Salernitana-vs-Torino_Mon, Sep 18, 2023, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230647` | Monza-vs-Torino_Sat, Nov 11, 2023, 19:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230726` | Genoa-vs-Torino_Sat, Jan 13, 2024, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230763` | Torino-vs-Salernitana_Sun, Feb 4, 2024, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230799` | Empoli-vs-Cagliari_Sun, Mar 3, 2024, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4230874` | Cagliari-vs-Lecce_Sun, May 5, 2024, 10:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233268` | Benfica-vs-Vitoria de Guimaraes_Sat, Sep 2, 2023, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233371` | Portimonense-vs-Chaves_Sat, Nov 11, 2023, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233403` | Famalicao-vs-Braga_Thu, Jan 18, 2024, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233489` | Famalicao-vs-Boavista_Mon, Mar 4, 2024, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4233519` | Portimonense-vs-Moreirense_Sun, Apr 28, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257112` | Galatasaray-vs-Samsunspor_Sat, Sep 16, 2023, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257229` | Fatih Karagümrük-vs-Sivasspor_Sat, Nov 11, 2023, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257246` | Ankaragücü-vs-Kasımpaşa_Sat, Jan 13, 2024, 10:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257330` | Trabzonspor-vs-Adana Demirspor_Sun, Feb 25, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4257438` | Istanbulspor-vs-Adana Demirspor_Sat, May 4, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315020` | Arsenal-vs-PSV Eindhoven_Wed, Sep 20, 2023, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315024` | Sevilla-vs-Arsenal_Tue, Oct 24, 2023, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315026` | Arsenal-vs-Sevilla_Wed, Nov 8, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315027` | PSV Eindhoven-vs-Lens_Wed, Nov 8, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315067` | Salzburg-vs-Benfica_Tue, Dec 12, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315089` | Toulouse-vs-Union St.Gilloise_Thu, Nov 30, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315098` | Brighton & Hove Albion-vs-Ajax_Thu, Oct 26, 2023, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4315099` | Ajax-vs-Brighton & Hove Albion_Thu, Nov 9, 2023, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4315129` | Sparta Prague-vs-Aris Limassol_Thu, Sep 21, 2023, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4315140` | Aris Limassol-vs-Sparta Prague_Thu, Dec 14, 2023, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4384263` | Galatasaray-vs-Sparta Prague_Thu, Feb 15, 2024, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4384264` | Sparta Prague-vs-Galatasaray_Thu, Feb 22, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4430809` | Atalanta-vs-Sporting CP_Thu, Mar 14, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4446279` | Arsenal-vs-Bayern München_Tue, Apr 9, 2024, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506301` | Tottenham Hotspur-vs-Arsenal_Sun, Sep 15, 2024, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506335` | Nottingham Forest-vs-Arsenal_Wed, Feb 26, 2025, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506503` | AFC Bournemouth-vs-Everton_Sat, Jan 4, 2025, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506536` | Everton-vs-Brentford_Sat, Nov 23, 2024, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506568` | Everton-vs-Ipswich Town_Sat, May 3, 2025, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506783` | Real Madrid-vs-Real Betis_Sun, Sep 1, 2024, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506874` | Barcelona-vs-Espanyol_Sun, Nov 3, 2024, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4506947` | Espanyol-vs-Real Valladolid_Fri, Jan 17, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4507019` | Real Sociedad-vs-Sevilla_Sun, Mar 9, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4507099` | Celta Vigo-vs-Sevilla_Sat, May 10, 2025, 14:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508041` | Feyenoord-vs-AZ Alkmaar_Sat, Nov 2, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508636` | Ajax-vs-RKC Waalwijk_Sat, Jan 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508834` | FC Utrecht-vs-FC Twente_Sun, Sep 1, 2024, 10:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508933` | NAC Breda-vs-Sparta Rotterdam_Fri, Mar 7, 2025, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4508990` | Sparta Rotterdam-vs-FC Twente_Sun, May 4, 2025, 12:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4513835` | Montpellier-vs-Monaco_Fri, Jan 17, 2025, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4513892` | Paris Saint-Germain-vs-Brest_Sat, Sep 14, 2024, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4513939` | Angers-vs-Toulouse_Sun, Mar 2, 2025, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4513989` | Strasbourg-vs-Monaco_Sat, Nov 9, 2024, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4514130` | Nantes-vs-Toulouse_Sun, Apr 27, 2025, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534573` | Union Berlin-vs-Hoffenheim_Sat, Sep 21, 2024, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534630` | Bayer Leverkusen-vs-FC Heidenheim_Sat, Nov 23, 2024, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534696` | Eintracht Frankfurt-vs-Borussia Dortmund_Fri, Jan 17, 2025, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534753` | Union Berlin-vs-Holstein Kiel_Sun, Mar 2, 2025, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4534818` | Holstein Kiel-vs-Borussia Mönchengladbach_Sat, Apr 26, 2025, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535288` | Parma-vs-Udinese_Mon, Sep 16, 2024, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535312` | Genoa-vs-Parma_Sun, Jan 12, 2025, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535380` | Atalanta-vs-Udinese_Sun, Nov 10, 2024, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535463` | Genoa-vs-Empoli_Sun, Mar 2, 2025, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535504` | Empoli-vs-Cagliari_Sun, Apr 6, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4535619` | Parma-vs-Como_Sat, May 3, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539153` | Benfica-vs-Famalicao_Fri, Jan 17, 2025, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539174` | Boavista-vs-Famalicao_Fri, Jan 31, 2025, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539225` | Estrela da Amadora-vs-Casa Pia AC_Sat, Aug 31, 2024, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539241` | Sporting CP-vs-Estoril_Mon, Mar 3, 2025, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539340` | Benfica-vs-AVS Futebol SAD_Sun, Apr 27, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4539382` | Estoril-vs-AVS Futebol SAD_Sat, Nov 9, 2024, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549693` | Samsunspor-vs-Konyaspor_Sat, Sep 14, 2024, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549714` | Adana Demirspor-vs-Eyüpspor_Sat, Nov 9, 2024, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4549790` | Hatayspor-vs-Galatasaray_Fri, Jan 17, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549880` | Eyüpspor-vs-Konyaspor_Sun, Mar 9, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549896` | Adana Demirspor-vs-Trabzonspor_Sat, Apr 19, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549920` | Eyüpspor-vs-Adana Demirspor_Mon, Apr 14, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4549963` | Gaziantep FK-vs-Alanyaspor_Fri, May 9, 2025, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4621497` | Sporting CP-vs-Manchester City_Tue, Nov 5, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4621522` | RB Leipzig-vs-Aston Villa_Tue, Dec 10, 2024, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4621549` | Brest-vs-Real Madrid_Wed, Jan 29, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4621640` | Salzburg-vs-Brest_Tue, Oct 1, 2024, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622031` | Slavia Prague-vs-Ajax_Thu, Oct 3, 2024, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622061` | Ferencvaros-vs-AZ Alkmaar_Thu, Jan 30, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4622076` | Olympiacos-vs-Rangers_Thu, Nov 7, 2024, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4622091` | Union St.Gilloise-vs-Nice_Thu, Dec 12, 2024, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4737560` | Arsenal-vs-PSV Eindhoven_Wed, Mar 12, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4737561` | Inter-vs-Feyenoord_Tue, Mar 11, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4737595` | Eintracht Frankfurt-vs-Ajax_Thu, Mar 13, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803074` | Inter-vs-Sassuolo_Sun, Sep 21, 2025, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803148` | Hellas Verona-vs-Parma_Sun, Nov 23, 2025, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803234` | Lecce-vs-Parma_Sun, Jan 11, 2026, 11:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803284` | Parma-vs-Hellas Verona_Sun, Feb 15, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803305` | Torino-vs-Lazio_Sun, Mar 1, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4803380` | Como-vs-Napoli_Sat, May 2, 2026, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813408` | Burnley-vs-Liverpool_Sun, Sep 14, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813491` | Liverpool-vs-Nottingham Forest_Sat, Nov 22, 2025, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813566` | Aston Villa-vs-Nottingham Forest_Sat, Jan 3, 2026, 12:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813589` | Liverpool-vs-Burnley_Sat, Jan 17, 2026, 15:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813638` | Crystal Palace-vs-Wolverhampton Wanderers_Sun, Feb 22, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4813724` | Wolverhampton Wanderers-vs-Sunderland_Sat, May 2, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815235` | Fortuna Sittard-vs-NEC Nijmegen_Sun, Aug 31, 2025, 10:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815305` | NAC Breda-vs-Go Ahead Eagles_Sat, Nov 1, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815385` | PSV Eindhoven-vs-Excelsior_Sat, Jan 10, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815457` | Telstar-vs-NAC Breda_Fri, Feb 27, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815474` | Go Ahead Eagles-vs-NAC Breda_Sun, Mar 15, 2026, 15:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815494` | NAC Breda-vs-Sparta Rotterdam_Sun, Apr 5, 2026, 14:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4815510` | Heracles-vs-FC Volendam_Sun, Apr 26, 2026, 12:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829347` | Hoffenheim-vs-Bayern München_Sat, Sep 20, 2025, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829405` | Augsburg-vs-Hamburger SV_Sat, Nov 22, 2025, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829471` | Hamburger SV-vs-Borussia Mönchengladbach_Sat, Jan 17, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829527` | Hamburger SV-vs-RB Leipzig_Sun, Mar 1, 2026, 18:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829553` | FC Heidenheim-vs-Bayer Leverkusen_Sat, Mar 21, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4829593` | Wolfsburg-vs-Borussia Mönchengladbach_Sat, Apr 25, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830487` | Lille-vs-Toulouse_Sun, Sep 14, 2025, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830552` | Monaco-vs-Paris FC_Sat, Nov 1, 2025, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830614` | Monaco-vs-Lorient_Fri, Jan 16, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830625` | Metz-vs-Lyon_Sun, Jan 25, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830669` | Metz-vs-Brest_Sun, Mar 1, 2026, 16:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830735` | Rennes-vs-Nantes_Sun, Apr 26, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4830760` | Nantes-vs-Toulouse_Sun, May 17, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4837144` | Osasuna-vs-Rayo Vallecano_Sun, Sep 14, 2025, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4837223` | Espanyol-vs-Villarreal_Sat, Nov 8, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4837309` | Real Madrid-vs-Levante_Sat, Jan 17, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4837375` | Getafe-vs-Real Betis_Sun, Mar 8, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4837457` | Sevilla-vs-Espanyol_Sat, May 9, 2026, 14:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842352` | Eyüpspor-vs-Galatasaray_Sat, Sep 13, 2025, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842410` | Göztepe-vs-Gençlerbirliği_Sat, Nov 1, 2025, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842469` | Başakşehir-vs-Fatih Karagümrük_Sat, Jan 17, 2026, 14:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842522` | Antalyaspor-vs-Fenerbahçe_Sun, Mar 1, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4842589` | Galatasaray-vs-Fenerbahçe_Sun, Apr 26, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844193` | Tondela-vs-Estoril_Sun, Aug 31, 2025, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844253` | Alverca-vs-Rio Ave_Sat, Nov 8, 2025, 15:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844314` | Sporting CP-vs-Casa Pia AC_Fri, Jan 16, 2026, 20:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844346` | Estoril-vs-Tondela_Sat, Feb 7, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844357` | AVS Futebol SAD-vs-Estoril_Sun, Feb 15, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844359` | Benfica-vs-AVS Futebol SAD_Sat, Feb 21, 2026, 18:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844371` | Rio Ave-vs-Famalicao_Sun, Mar 1, 2026, 20:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4844436` | Estrela da Amadora-vs-FC Porto_Sun, Apr 26, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947102` | Paris Saint-Germain-vs-Bayern München_Tue, Nov 4, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947123` | Kairat Almaty-vs-Real Madrid_Tue, Sep 30, 2025, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4947146` | Barcelona-vs-Eintracht Frankfurt_Tue, Dec 9, 2025, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947158` | Paris Saint-Germain-vs-Newcastle United_Wed, Jan 28, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947772` | Roma-vs-Lille_Thu, Oct 2, 2025, 16:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947816` | FK Crvena Zvezda-vs-Lille_Thu, Nov 6, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `4947839` | Celtic-vs-FC Utrecht_Thu, Jan 29, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `4947861` | Ludogorets Razgrad-vs-PAOK Thessaloniki_Thu, Dec 11, 2025, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 1 |
| `5161895` | FK Crvena Zvezda-vs-Lille_Thu, Feb 26, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5205732` | Manchester City-vs-Real Madrid_Tue, Mar 17, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5205812` | Bayern München-vs-Paris Saint-Germain_Wed, May 6, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5206103` | Lyon-vs-Celta Vigo_Thu, Mar 19, 2026, 17:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749659` | Sassuolo-vs-Torino_Sat, Aug 29, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749662` | Cagliari-vs-Lecce_Mon, Sep 7, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749671` | Como-vs-Parma_Mon, Sep 14, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749673` | Inter-vs-Udinese_Mon, Sep 14, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749703` | Fiorentina-vs-Como_Sun, Oct 18, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749718` | Torino-vs-Monza_Fri, Oct 23, 2026, 18:45 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749726` | Parma-vs-Udinese_Wed, Oct 28, 2026, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749739` | Udinese-vs-Roma_Sat, Oct 31, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749750` | Milan-vs-Frosinone_Sun, Nov 22, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5749767` | Torino-vs-Lazio_Sat, Nov 28, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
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
| `5868024` | Elche-vs-Barcelona_Sun, Aug 23, 2026, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868059` | Sevilla-vs-Valencia_Fri, Sep 11, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868063` | Real Betis-vs-Getafe_Thu, Sep 17, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868077` | Osasuna-vs-Rayo Vallecano_Sat, Sep 19, 2026, 12:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868086` | Málaga-vs-Espanyol_Fri, Oct 9, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868105` | Barcelona-vs-Real Madrid_Sun, Oct 25, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868120` | Villarreal-vs-Espanyol_Fri, Oct 30, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868128` | Sevilla-vs-Deportivo Alavés_Fri, Nov 6, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868137` | Racing Santander-vs-Real Sociedad_Sun, Nov 22, 2026, 15:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5868149` | Real Sociedad-vs-Sevilla_Sun, Nov 29, 2026, 20:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881159` | VfB Stuttgart-vs-1. FC Köln_Fri, Sep 4, 2026, 18:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881173` | Eintracht Frankfurt-vs-Freiburg_Sat, Sep 19, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881195` | Union Berlin-vs-Borussia Dortmund_Sat, Oct 17, 2026, 13:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881207` | Bayer Leverkusen-vs-VfB Stuttgart_Sat, Oct 31, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881208` | Bayern München-vs-Borussia Dortmund_Sat, Oct 31, 2026, 17:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881216` | 1. FC Köln-vs-Bayer Leverkusen_Sun, Nov 8, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881218` | Hamburger SV-vs-Borussia Mönchengladbach_Fri, Nov 6, 2026, 19:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5881232` | Werder Bremen-vs-Hamburger SV_Sun, Nov 22, 2026, 16:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887592` | Alverca-vs-Estrela da Amadora_Sat, Aug 15, 2026, 14:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5887617` | Benfica-vs-Estoril_Mon, Aug 31, 2026, 19:15 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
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
| `5904718` | Çorum FK-vs-Kasımpaşa_Sat, Aug 22, 2026, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904735` | Göztepe-vs-Gaziantep FK_Mon, Sep 7, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904761` | Rizespor-vs-Fenerbahçe_Sat, Oct 10, 2026, 16:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904782` | Galatasaray-vs-Fenerbahçe_Mon, Oct 26, 2026, 18:30 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904790` | Konyaspor-vs-Galatasaray_Fri, Oct 30, 2026, 17:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904802` | Samsunspor-vs-Konyaspor_Sat, Nov 7, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904808` | Konyaspor-vs-Beşiktaş_Sun, Nov 22, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `5904809` | Galatasaray-vs-Samsunspor_Sat, Nov 21, 2026, 13:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6106238` | Bayern München-vs-Arsenal_Wed, Oct 21, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
| `6106246` | Liverpool-vs-Atlético Madrid_Wed, Sep 9, 2026, 19:00 UTC | complete | Yes | Yes | Yes | Yes | Yes | 0 |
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
