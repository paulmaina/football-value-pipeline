# FotMob backfill progress

Phase 9 step 5 (Paul's decision 3, 1 Dec 2026): the whole backfill in one continuous local run, finished matches only. Counts come from each league-season's checkpoint and the index, so they stay right across stops and resumes. Elapsed time adds up every run; the time left is the matches not stored yet times the average time per fetched match so far (~: the season's list is not read yet, so a typical season's size is assumed).

- Seasons: `2023/2024, 2024/2025, 2025/2026, 2026/2027`
- Updated: `2026-12-01T20:14:59Z`
- Latest run: started `2026-12-01T16:50:46Z`, outcome `running`
- Finished matches listed `10277`, stored `1292`, failed `0`, served_other_match `0`
- Requests, all runs: `1026`; elapsed `3:23:11`; average `11.89` s a match; estimated time left `29:41:06`
- Raw pages (`data/raw/`, git-ignored, never published; mode `gz`): `1025` files, `63.5 MB`
- Resume: `python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --publish` (from `fotmob_collector`)

| Competition | Season | Status | Listed (finished) | Stored | Failed | served_other_match | Elapsed | Est. left | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Eredivisie | 2023/2024 | done | 309 | 309 | 0 | 0 | 1:00:23 | 0:00:00 |  |
| Eredivisie | 2024/2025 | done | 309 | 309 | 0 | 0 | 0:59:59 | 0:00:00 |  |
| Eredivisie | 2025/2026 | done | 309 | 309 | 0 | 0 | 1:00:00 | 0:00:00 |  |
| Eredivisie | 2026/2027 | done | 126 | 126 | 0 | 0 | 0:22:49 | 0:00:00 |  |
| PrimeiraLiga | 2023/2024 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:40 |  |
| PrimeiraLiga | 2024/2025 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:59:28 |  |
| PrimeiraLiga | 2025/2026 | pending | 306 | 8 | 0 | 0 | 0:00:00 | 0:59:04 |  |
| PrimeiraLiga | 2026/2027 | pending | 107 | 12 | 0 | 0 | 0:00:00 | 0:18:50 |  |
| SuperLig | 2023/2024 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:20 |  |
| SuperLig | 2024/2025 | pending | 342 | 7 | 0 | 0 | 0:00:00 | 1:06:24 |  |
| SuperLig | 2025/2026 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:40 |  |
| SuperLig | 2026/2027 | pending | 117 | 8 | 0 | 0 | 0:00:00 | 0:21:36 |  |
| EPL | 2023/2024 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:20 |  |
| EPL | 2024/2025 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:20 |  |
| EPL | 2025/2026 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:14:08 |  |
| EPL | 2026/2027 | pending | 120 | 12 | 0 | 0 | 0:00:00 | 0:21:25 |  |
| LaLiga | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:14:08 |  |
| LaLiga | 2024/2025 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:20 |  |
| LaLiga | 2025/2026 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:20 |  |
| LaLiga | 2026/2027 | pending | 139 | 10 | 0 | 0 | 0:00:00 | 0:25:34 |  |
| Bundesliga | 2023/2024 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:40 |  |
| Bundesliga | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:40 |  |
| Bundesliga | 2025/2026 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:59:28 |  |
| Bundesliga | 2026/2027 | pending | 99 | 8 | 0 | 0 | 0:00:00 | 0:18:02 |  |
| SerieA | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:14:08 |  |
| SerieA | 2024/2025 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:14:08 |  |
| SerieA | 2025/2026 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:14:08 |  |
| SerieA | 2026/2027 | pending | 130 | 10 | 0 | 0 | 0:00:00 | 0:23:47 |  |
| Ligue1 | 2023/2024 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:59:28 |  |
| Ligue1 | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:40 |  |
| Ligue1 | 2025/2026 | pending | 306 | 7 | 0 | 0 | 0:00:00 | 0:59:16 |  |
| Ligue1 | 2026/2027 | pending | 108 | 10 | 0 | 0 | 0:00:00 | 0:19:26 |  |
| UCL | 2023/2024 | pending | 125 | 6 | 0 | 0 | 0:00:00 | 0:23:35 |  |
| UCL | 2024/2025 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:17 |  |
| UCL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:17 |  |
| UCL | 2026/2027 | pending | 90 | 7 | 0 | 0 | 0:00:00 | 0:16:27 |  |
| UEL | 2023/2024 | pending | 141 | 8 | 0 | 0 | 0:00:00 | 0:26:22 |  |
| UEL | 2024/2025 | pending | 189 | 5 | 0 | 0 | 0:00:00 | 0:36:28 |  |
| UEL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:17 |  |
| UEL | 2026/2027 | pending | 90 | 5 | 0 | 0 | 0:00:00 | 0:16:51 |  |
