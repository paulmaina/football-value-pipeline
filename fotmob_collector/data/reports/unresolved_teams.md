# FotMob teams without a pipeline name

FotMob integration step 4 (part B). A FotMob team is added to `fotmob_collector/fotmob_team_aliases.json` only on an exact match of the pipeline's `canonical_team_key`; every other team is listed here, with a few candidate pipeline names (same competition and seasons, not yet taken) to choose from. Nothing is guessed: until a team is added by review (`"source": "reviewed"`), the compact export leaves its pipeline name null.

Built from 10278 stored records. Domestic names: football-data.co.uk (`.football_cache/<yyyy>_<div>.csv`); UCL/UEL: the names `european_results.py` reads. Seasons from 2023/2024 on.

| League | In the alias file | Unresolved |
|---|---:|---:|
| Bundesliga | 18 | 6 |
| EPL | 22 | 5 |
| Eredivisie | 19 | 5 |
| LaLiga | 18 | 11 |
| Ligue1 | 22 | 2 |
| PrimeiraLiga | 20 | 5 |
| SerieA | 24 | 1 |
| SuperLig | 19 | 9 |
| UCL | 37 | 34 |
| UEL | 78 | 19 |

| League | FotMob ID | FotMob name | Seasons | Why | Candidate pipeline names |
|---|---|---|---|---|---|
| Bundesliga | 8722 | 1. FC Köln | 2023/2024, 2025/2026, 2026/2027 | no exact match | FC Koln |
| Bundesliga | 8178 | Bayer Leverkusen | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Leverkusen |
| Bundesliga | 9789 | Borussia Dortmund | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Dortmund |
| Bundesliga | 9810 | Eintracht Frankfurt | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Ein Frankfurt |
| Bundesliga | 9790 | Hamburger SV | 2025/2026, 2026/2027 | no exact match | Hamburg |
| Bundesliga | 10269 | VfB Stuttgart | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Stuttgart |
| EPL | 8669 | Coventry City | 2026/2027 | no exact match | Coventry |
| EPL | 8667 | Hull City | 2026/2027 | no exact match | Hull |
| EPL | 9902 | Ipswich Town | 2024/2025, 2026/2027 | no exact match | Ipswich |
| EPL | 8197 | Leicester City | 2024/2025 | no exact match | Leicester |
| EPL | 8346 | Luton Town | 2023/2024 | no exact match | Luton |
| Eredivisie | 10217 | ADO Den Haag | 2026/2027 | no exact match | Den Haag |
| Eredivisie | 6422 | Fortuna Sittard | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | For Sittard |
| Eredivisie | 8464 | NEC Nijmegen | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Nijmegen |
| Eredivisie | 6413 | PEC Zwolle | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Zwolle |
| Eredivisie | 10219 | RKC Waalwijk | 2023/2024, 2024/2025 | no exact match | Waalwijk |
| LaLiga | 8315 | Athletic Club | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Ath Bilbao |
| LaLiga | 9910 | Celta Vigo | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Celta |
| LaLiga | 9783 | Deportivo A Coruña | 2026/2027 | no exact match | La Coruna |
| LaLiga | 9866 | Deportivo Alavés (also Deportivo Alaves) | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Alaves |
| LaLiga | 8558 | Espanyol | 2024/2025, 2025/2026, 2026/2027 | no exact match | Espanol |
| LaLiga | 8696 | Racing Santander | 2026/2027 | no exact match | Santander |
| LaLiga | 8370 | Rayo Vallecano | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Vallecano |
| LaLiga | 8603 | Real Betis | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Betis |
| LaLiga | 8670 | Real Oviedo | 2025/2026 | no exact match | Oviedo |
| LaLiga | 8560 | Real Sociedad | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Sociedad |
| LaLiga | 10281 | Real Valladolid | 2024/2025 | no exact match | Valladolid |
| Ligue1 | 8311 | Clermont Foot | 2023/2024 | no exact match | Clermont |
| Ligue1 | 9853 | Saint-Etienne | 2024/2025 | no exact match | St Etienne |
| PrimeiraLiga | 1889 | AVS Futebol SAD | 2024/2025, 2025/2026 | no exact match | AVS |
| PrimeiraLiga | 10264 | Braga | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Sp Braga |
| PrimeiraLiga | 1074320 | Estrela da Amadora | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Estrela |
| PrimeiraLiga | 9768 | Sporting CP | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | AVS, Estrela, Guimaraes, Sp Braga, Sp Lisbon |
| PrimeiraLiga | 7844 | Vitória de Guimarães (also Vitoria de Guimaraes) | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Guimaraes |
| SerieA | 9876 | Hellas Verona | 2023/2024, 2024/2025, 2025/2026 | no exact match | Verona |
| SuperLig | 1926 | Adana Demirspor | 2023/2024, 2024/2025 | no exact match | Ad. Demirspor |
| SuperLig | 96498 | Amed Sportif | 2026/2027 | no exact match | Amedspor |
| SuperLig | 1933 | Başakşehir | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Ad. Demirspor, Amedspor, Bodrumspor, Buyuksehyr, Corum, Erzurumspor, Gaziantep, Goztep, Karagumruk |
| SuperLig | 658811 | Bodrum FK | 2024/2025 | no exact match | Bodrumspor |
| SuperLig | 281467 | Erzurumspor FK | 2026/2027 | no exact match | Erzurumspor |
| SuperLig | 2088 | Fatih Karagümrük (also Fatih Karagumruk) | 2023/2024, 2025/2026 | no exact match | Karagumruk |
| SuperLig | 4081 | Gaziantep FK (also Gaziantep) | 2023/2024, 2024/2025, 2025/2026, 2026/2027 | no exact match | Gaziantep |
| SuperLig | 1925 | Göztepe | 2024/2025, 2025/2026, 2026/2027 | no exact match | Goztep |
| SuperLig | 357274 | Çorum FK | 2026/2027 | no exact match | Corum |
| UCL | 8563 | AEK Athens | 2026/2027 | no exact match | PAE AEK |
| UCL | 8524 | Atalanta | 2024/2025, 2025/2026 | no exact match | Atalanta BC |
| UCL | 9772 | Benfica | 2023/2024, 2024/2025, 2025/2026 | no exact match | Sport Lisboa e Benfica |
| UCL | 8402 | Bodø/Glimt | 2025/2026, 2026/2027 | no exact match | FK Bodø/Glimt |
| UCL | 9857 | Bologna | 2024/2025 | no exact match | Bologna FC 1909 |
| UCL | 10264 | Braga | 2023/2024 | no exact match | Sporting Clube de Braga |
| UCL | 8521 | Brest | 2024/2025 | no exact match | Stade Brestois 29 |
| UCL | 8342 | Club Brugge | 2024/2025, 2025/2026, 2026/2027 | no exact match | Club Brugge KV |
| UCL | 10171 | Como | 2026/2027 | no exact match | Como 1907 |
| UCL | 10156 | Dinamo Zagreb | 2024/2025 | no exact match | GNK Dinamo Zagreb |
| UCL | 8695 | Fenerbahçe | 2026/2027 | no exact match | Fenerbahçe SK |
| UCL | 8637 | Galatasaray | 2023/2024, 2025/2026, 2026/2027 | no exact match | Galatasaray SK |
| UCL | 8037 | Kairat Almaty | 2025/2026 | no exact match | FK Kairat |
| UCL | 9977 | LASK | 2026/2027 | no exact match | LASK Linz |
| UCL | 8543 | Lazio | 2023/2024 | no exact match | SS Lazio |
| UCL | 8588 | Lens | 2023/2024, 2026/2027 | no exact match | Racing Club de Lens |
| UCL | 8639 | Lille | 2024/2025, 2026/2027 | no exact match | Lille OSC |
| UCL | 8592 | Marseille | 2025/2026 | no exact match | Olympique de Marseille |
| UCL | 9829 | Monaco | 2024/2025, 2025/2026 | no exact match | AS Monaco FC |
| UCL | 9875 | Napoli | 2023/2024, 2025/2026, 2026/2027 | no exact match | SSC Napoli |
| UCL | 8638 | Olympiacos | 2025/2026 | no exact match | Olympique de Marseille, PAE Olympiakos SFP |
| UCL | 2137 | Pafos FC | 2025/2026 | no exact match | AS Monaco FC, Atalanta BC, Club Brugge KV, FK Bodø/Glimt, FK Kairat, Galatasaray SK, Olympique de Marseille, PAE Olympiakos SFP, Paphos FC, Qarabağ Ağdam FK, Royale Union Saint-Gilloise, SSC Napoli, Sport Lisboa e Benfica |
| UCL | 7981 | Qarabağ FK | 2025/2026 | no exact match | FK Bodø/Glimt, FK Kairat, Qarabağ Ağdam FK |
| UCL | 8603 | Real Betis | 2026/2027 | no exact match | Real Betis Balompié |
| UCL | 8560 | Real Sociedad | 2023/2024 | no exact match | Real Sociedad de Fútbol |
| UCL | 8686 | Roma | 2026/2027 | no exact match | AS Roma |
| UCL | 9728 | Shakhtar Donetsk | 2023/2024, 2024/2025, 2026/2027 | no exact match | FK Shakhtar Donetsk |
| UCL | 6019 | Slovan Bratislava | 2024/2025, 2026/2027 | no exact match | ŠK Slovan Bratislava |
| UCL | 10247 | Sparta Prague | 2024/2025 | no exact match | AC Sparta Praha |
| UCL | 10014 | Sturm Graz | 2024/2025 | no exact match | SK Sturm Graz |
| UCL | 8149 | Union Berlin | 2023/2024 | no exact match | 1. FC Union Berlin |
| UCL | 7978 | Union St.Gilloise | 2025/2026 | no exact match | Royale Union Saint-Gilloise |
| UCL | 8478 | Viking | 2026/2027 | no exact match | Viking FK |
| UCL | 10192 | Young Boys | 2023/2024, 2024/2025 | no exact match | BSC Young Boys |
| UEL | 8178 | Bayer Leverkusen | 2023/2024, 2026/2027 | no exact match | leverkusen |
| UEL | 9910 | Celta Vigo | 2025/2026, 2026/2027 | no exact match | celta |
| UEL | 10156 | Dinamo Zagreb | 2025/2026, 2026/2027 | no exact match | gnk dinamo |
| UEL | 9810 | Eintracht Frankfurt | 2024/2025 | no exact match | frankfurt |
| UEL | 8687 | FK Crvena Zvezda | 2025/2026 | no exact match | crvena zvezda |
| UEL | 9754 | Hapoel Beer Sheva | 2026/2027 | no exact match | h. beer-sheva |
| UEL | 1957 | Jagiellonia Białystok | 2026/2027 | no exact match | jagiellonia |
| UEL | 210173 | Ludogorets Razgrad | 2024/2025, 2025/2026 | no exact match | ludogorets |
| UEL | 10237 | Malmö FF | 2024/2025, 2025/2026 | no exact match | malmo |
| UEL | 8464 | NEC Nijmegen | 2026/2027 | no exact match | celje, celta, gnk dinamo, h. beer-sheva, jagiellonia, leverkusen, n.e.c., omonia, sparta praha, union sg |
| UEL | 4622 | NK Celje | 2026/2027 | no exact match | celje |
| UEL | 8044 | Omonia Nicosia | 2026/2027 | no exact match | omonia |
| UEL | 8619 | PAOK Thessaloniki (also PAOK Thessaloniki FC) | 2024/2025, 2025/2026 | no exact match | paok |
| UEL | 7981 | Qarabag FK | 2023/2024, 2024/2025 | no exact match | qarabag |
| UEL | 4024 | Raków Częstochowa (also Rakow Czestochowa) | 2023/2024 | no exact match | rakow |
| UEL | 10247 | Sparta Prague | 2023/2024, 2026/2027 | no exact match | sparta praha |
| UEL | 676140 | TSC Backa Topola | 2023/2024 | no exact match | tsc |
| UEL | 7978 | Union St.Gilloise | 2023/2024, 2024/2025, 2026/2027 | no exact match | union sg |
| UEL | 10269 | VfB Stuttgart | 2025/2026 | no exact match | stuttgart |
