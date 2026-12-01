# FotMob teams without a pipeline name

FotMob integration step 4 (part B). A FotMob team is added to `fotmob_collector/fotmob_team_aliases.json` only on an exact match of the pipeline's `canonical_team_key`; every other team is listed here, with a few candidate pipeline names (same competition and seasons, not yet taken) to choose from. Nothing is guessed: until a team is added by review (`"source": "reviewed"`), the compact export leaves its pipeline name null.

Built from 267 stored records. Domestic names: football-data.co.uk (`.football_cache/<yyyy>_<div>.csv`); UCL/UEL: the names `european_results.py` reads. Seasons from 2023/2024 on.

| League | In the alias file | Unresolved |
|---|---:|---:|
| Bundesliga | 11 | 6 |
| EPL | 16 | 2 |
| Eredivisie | 17 | 3 |
| LaLiga | 13 | 8 |
| Ligue1 | 19 | 1 |
| PrimeiraLiga | 15 | 5 |
| SerieA | 19 | 1 |
| SuperLig | 16 | 6 |
| UCL | 20 | 8 |
| UEL | 24 | 8 |

| League | FotMob ID | FotMob name | Seasons | Why | Candidate pipeline names |
|---|---|---|---|---|---|
| Bundesliga | 8722 | 1. FC Köln | 2023/2024, 2026/2027 | no exact match | FC Koln |
| Bundesliga | 8178 | Bayer Leverkusen | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Leverkusen |
| Bundesliga | 9789 | Borussia Dortmund | 2023/2024, 2024/2025, 2026/2027 | no exact match | Dortmund |
| Bundesliga | 9810 | Eintracht Frankfurt | 2024/2025, 2026/2027 | no exact match | Ein Frankfurt |
| Bundesliga | 9790 | Hamburger SV | 2025/2026, 2026/2027 | no exact match | Hamburg |
| Bundesliga | 10269 | VfB Stuttgart | 2023/2024, 2026/2027 | no exact match | Stuttgart |
| EPL | 8667 | Hull City | 2026/2027 | no exact match | Hull |
| EPL | 9902 | Ipswich Town | 2024/2025, 2026/2027 | no exact match | Ipswich |
| Eredivisie | 6422 | Fortuna Sittard | 2023/2024, 2025/2026, 2026/2027 | no exact match | For Sittard |
| Eredivisie | 8464 | NEC Nijmegen | 2023/2024, 2025/2026, 2026/2027 | no exact match | Nijmegen |
| Eredivisie | 10219 | RKC Waalwijk | 2024/2025 | no exact match | Waalwijk |
| LaLiga | 9910 | Celta Vigo | 2024/2025 | no exact match | Celta |
| LaLiga | 9866 | Deportivo Alavés (also Deportivo Alaves) | 2023/2024, 2026/2027 | no exact match | Alaves |
| LaLiga | 8558 | Espanyol | 2024/2025, 2025/2026, 2026/2027 | no exact match | Espanol |
| LaLiga | 8696 | Racing Santander | 2026/2027 | no exact match | Santander |
| LaLiga | 8370 | Rayo Vallecano | 2025/2026, 2026/2027 | no exact match | Vallecano |
| LaLiga | 8603 | Real Betis | 2024/2025, 2025/2026, 2026/2027 | no exact match | Betis |
| LaLiga | 8560 | Real Sociedad | 2024/2025, 2026/2027 | no exact match | Sociedad |
| LaLiga | 10281 | Real Valladolid | 2024/2025 | no exact match | Valladolid |
| Ligue1 | 8311 | Clermont Foot | 2023/2024 | no exact match | Clermont |
| PrimeiraLiga | 1889 | AVS Futebol SAD | 2024/2025, 2025/2026 | no exact match | AVS |
| PrimeiraLiga | 10264 | Braga | 2023/2024, 2026/2027 | no exact match | Sp Braga |
| PrimeiraLiga | 1074320 | Estrela da Amadora | 2024/2025, 2025/2026, 2026/2027 | no exact match | Estrela |
| PrimeiraLiga | 9768 | Sporting CP | 2024/2025, 2025/2026, 2026/2027 | no exact match | AVS, Academico Viseu, Estrela, Farense, Guimaraes, Nacional, Santa Clara, Sp Braga, Sp Lisbon |
| PrimeiraLiga | 7844 | Vitória de Guimarães (also Vitoria de Guimaraes) | 2023/2024, 2026/2027 | no exact match | Guimaraes |
| SerieA | 9876 | Hellas Verona | 2025/2026 | no exact match | Verona |
| SuperLig | 1926 | Adana Demirspor | 2023/2024, 2024/2025 | no exact match | Ad. Demirspor |
| SuperLig | 1933 | Başakşehir | 2025/2026 | no exact match | Buyuksehyr, Gaziantep, Goztep, Karagumruk, Kayserispor, Kocaelispor |
| SuperLig | 2088 | Fatih Karagümrük | 2023/2024, 2025/2026 | no exact match | Karagumruk |
| SuperLig | 4081 | Gaziantep FK | 2024/2025, 2026/2027 | no exact match | Gaziantep |
| SuperLig | 1925 | Göztepe | 2025/2026, 2026/2027 | no exact match | Goztep |
| SuperLig | 357274 | Çorum FK | 2026/2027 | no exact match | Corum |
| UCL | 9772 | Benfica | 2023/2024 | no exact match | Sport Lisboa e Benfica |
| UCL | 8521 | Brest | 2024/2025 | no exact match | Stade Brestois 29 |
| UCL | 10171 | Como | 2026/2027 | no exact match | Como 1907 |
| UCL | 8695 | Fenerbahçe | 2026/2027 | no exact match | Fenerbahçe SK |
| UCL | 8637 | Galatasaray | 2026/2027 | no exact match | Galatasaray SK |
| UCL | 8037 | Kairat Almaty | 2025/2026 | no exact match | FK Kairat |
| UCL | 8588 | Lens | 2023/2024 | no exact match | Racing Club de Lens |
| UCL | 8639 | Lille | 2026/2027 | no exact match | Lille OSC |
| UEL | 8178 | Bayer Leverkusen | 2026/2027 | no exact match | leverkusen |
| UEL | 9910 | Celta Vigo | 2025/2026 | no exact match | celta |
| UEL | 9810 | Eintracht Frankfurt | 2024/2025 | no exact match | frankfurt |
| UEL | 8687 | FK Crvena Zvezda | 2025/2026 | no exact match | crvena zvezda |
| UEL | 210173 | Ludogorets Razgrad | 2025/2026 | no exact match | ludogorets |
| UEL | 8619 | PAOK Thessaloniki | 2025/2026 | no exact match | paok |
| UEL | 10247 | Sparta Prague | 2023/2024 | no exact match | sparta praha |
| UEL | 7978 | Union St.Gilloise | 2023/2024, 2024/2025 | no exact match | union sg |
