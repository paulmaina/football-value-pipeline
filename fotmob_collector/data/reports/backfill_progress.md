# FotMob backfill progress

Phase 9 step 5 (Paul's decision 3, 1 Dec 2026): the whole backfill in one continuous local run, finished matches only. Counts come from each league-season's checkpoint and the index, so they stay right across stops and resumes. Elapsed time adds up every run; the time left is the matches not stored yet times the average time per fetched match so far (~: the season's list is not read yet, so a typical season's size is assumed).

- Seasons: `2023/2024, 2024/2025, 2025/2026, 2026/2027`
- Updated: `2026-12-01T16:50:46Z`
- Latest run: started `2026-12-01T16:50:46Z`, outcome `running`
- Finished matches listed `10277`, stored `267`, failed `0`, served_other_match `0`
- Requests, all runs: `0`; elapsed `0:00:00`; average `3.00` s a match; estimated time left `8:20:30`
- Raw pages (`data/raw/`, git-ignored, never published; mode `gz`): `0` files, `0.0 MB`
- Resume: `python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --publish` (from `fotmob_collector`)

| Competition | Season | Status | Listed (finished) | Stored | Failed | served_other_match | Elapsed | Est. left | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Eredivisie | 2023/2024 | pending | 309 | 5 | 0 | 0 | 0:00:00 | 0:15:12 |  |
| Eredivisie | 2024/2025 | pending | 309 | 5 | 0 | 0 | 0:00:00 | 0:15:12 |  |
| Eredivisie | 2025/2026 | pending | 309 | 7 | 0 | 0 | 0:00:00 | 0:15:06 |  |
| Eredivisie | 2026/2027 | pending | 126 | 11 | 0 | 0 | 0:00:00 | 0:05:45 |  |
| PrimeiraLiga | 2023/2024 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:15:03 |  |
| PrimeiraLiga | 2024/2025 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:15:00 |  |
| PrimeiraLiga | 2025/2026 | pending | 306 | 8 | 0 | 0 | 0:00:00 | 0:14:54 |  |
| PrimeiraLiga | 2026/2027 | pending | 107 | 12 | 0 | 0 | 0:00:00 | 0:04:45 |  |
| SuperLig | 2023/2024 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 0:18:45 |  |
| SuperLig | 2024/2025 | pending | 342 | 7 | 0 | 0 | 0:00:00 | 0:16:45 |  |
| SuperLig | 2025/2026 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:15:03 |  |
| SuperLig | 2026/2027 | pending | 117 | 8 | 0 | 0 | 0:00:00 | 0:05:27 |  |
| EPL | 2023/2024 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 0:18:45 |  |
| EPL | 2024/2025 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 0:18:45 |  |
| EPL | 2025/2026 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 0:18:42 |  |
| EPL | 2026/2027 | pending | 120 | 12 | 0 | 0 | 0:00:00 | 0:05:24 |  |
| LaLiga | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 0:18:42 |  |
| LaLiga | 2024/2025 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 0:18:45 |  |
| LaLiga | 2025/2026 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 0:18:45 |  |
| LaLiga | 2026/2027 | pending | 139 | 10 | 0 | 0 | 0:00:00 | 0:06:27 |  |
| Bundesliga | 2023/2024 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:15:03 |  |
| Bundesliga | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:15:03 |  |
| Bundesliga | 2025/2026 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:15:00 |  |
| Bundesliga | 2026/2027 | pending | 99 | 8 | 0 | 0 | 0:00:00 | 0:04:33 |  |
| SerieA | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 0:18:42 |  |
| SerieA | 2024/2025 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 0:18:42 |  |
| SerieA | 2025/2026 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 0:18:42 |  |
| SerieA | 2026/2027 | pending | 130 | 10 | 0 | 0 | 0:00:00 | 0:06:00 |  |
| Ligue1 | 2023/2024 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:15:00 |  |
| Ligue1 | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:15:03 |  |
| Ligue1 | 2025/2026 | pending | 306 | 7 | 0 | 0 | 0:00:00 | 0:14:57 |  |
| Ligue1 | 2026/2027 | pending | 108 | 10 | 0 | 0 | 0:00:00 | 0:04:54 |  |
| UCL | 2023/2024 | pending | 125 | 6 | 0 | 0 | 0:00:00 | 0:05:57 |  |
| UCL | 2024/2025 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:09:09 |  |
| UCL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:09:09 |  |
| UCL | 2026/2027 | pending | 90 | 7 | 0 | 0 | 0:00:00 | 0:04:09 |  |
| UEL | 2023/2024 | pending | 141 | 8 | 0 | 0 | 0:00:00 | 0:06:39 |  |
| UEL | 2024/2025 | pending | 189 | 5 | 0 | 0 | 0:00:00 | 0:09:12 |  |
| UEL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:09:09 |  |
| UEL | 2026/2027 | pending | 90 | 5 | 0 | 0 | 0:00:00 | 0:04:15 |  |
