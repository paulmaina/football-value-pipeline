# FotMob teams without a pipeline name

FotMob integration step 4 (part B). A FotMob team is added to `fotmob_collector/fotmob_team_aliases.json` only on an exact match of the pipeline's `canonical_team_key`; every other team is listed here, with a few candidate pipeline names (same competition and seasons, not yet taken) to choose from. Nothing is guessed: until a team is added by review (`"source": "reviewed"`), the compact export leaves its pipeline name null.

Built from 12396 stored records. Domestic names: football-data.co.uk (`.football_cache/<yyyy>_<div>.csv`); UCL/UEL: the names `european_results.py` reads. Seasons from 2023/2024 on.

| League | In the alias file | Unresolved |
|---|---:|---:|
| Bundesliga | 24 | 0 |
| Championship | 36 | 0 |
| EPL | 27 | 0 |
| Eredivisie | 24 | 0 |
| LaLiga | 29 | 0 |
| Ligue1 | 24 | 0 |
| PrimeiraLiga | 25 | 0 |
| SerieA | 25 | 0 |
| SuperLig | 28 | 0 |
| UCL | 71 | 0 |
| UEL | 97 | 0 |

Every FotMob team in the store has a pipeline name.
