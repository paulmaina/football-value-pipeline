# FotMob backfill progress

Phase 9 step 5 (Paul's decision 3, 1 Dec 2026): the whole backfill in one continuous local run, finished matches only. Counts come from each league-season's checkpoint and the index, so they stay right across stops and resumes. Elapsed time adds up every run; the time left is the matches not stored yet times the average time per fetched match so far (~: the season's list is not read yet, so a typical season's size is assumed).

- Seasons: `2023/2024, 2024/2025, 2025/2026, 2026/2027`
- Updated: `2026-12-02T07:20:04Z`
- Latest run: started `2026-12-01T16:50:46Z`, outcome `running`
- Finished matches listed `10278`, stored `4639`, failed `0`, served_other_match `0`
- Requests, all runs: `4376`; elapsed `14:24:07`; average `11.86` s a match; estimated time left `18:34:33`
- Raw pages (`data/raw/`, git-ignored, never published; mode `gz`): `4372` files, `271.5 MB`
- Resume: `python -m football_research.fotmob_research backfill --seasons 2023/2024,2024/2025,2025/2026,2026/2027 --publish` (from `fotmob_collector`)

| Competition | Season | Status | Listed (finished) | Stored | Failed | served_other_match | Elapsed | Est. left | Note |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Eredivisie | 2023/2024 | done | 309 | 309 | 0 | 0 | 1:00:23 | 0:00:00 |  |
| Eredivisie | 2024/2025 | done | 309 | 309 | 0 | 0 | 0:59:59 | 0:00:00 |  |
| Eredivisie | 2025/2026 | done | 309 | 309 | 0 | 0 | 1:00:00 | 0:00:00 |  |
| Eredivisie | 2026/2027 | done | 126 | 126 | 0 | 0 | 0:22:49 | 0:00:00 |  |
| PrimeiraLiga | 2023/2024 | done | 306 | 306 | 0 | 0 | 0:59:50 | 0:00:00 |  |
| PrimeiraLiga | 2024/2025 | done | 306 | 306 | 0 | 0 | 0:58:52 | 0:00:00 |  |
| PrimeiraLiga | 2025/2026 | done | 306 | 306 | 0 | 0 | 0:58:51 | 0:00:00 |  |
| PrimeiraLiga | 2026/2027 | done | 107 | 107 | 0 | 0 | 0:18:48 | 0:00:00 |  |
| SuperLig | 2023/2024 | done | 380 | 380 | 0 | 0 | 1:13:43 | 0:00:00 |  |
| SuperLig | 2024/2025 | done | 342 | 342 | 0 | 0 | 1:05:54 | 0:00:00 |  |
| SuperLig | 2025/2026 | done | 306 | 306 | 0 | 0 | 0:59:06 | 0:00:00 |  |
| SuperLig | 2026/2027 | done | 117 | 117 | 0 | 0 | 0:21:29 | 0:00:00 |  |
| EPL | 2023/2024 | done | 380 | 380 | 0 | 0 | 1:13:39 | 0:00:00 |  |
| EPL | 2024/2025 | done | 380 | 380 | 0 | 0 | 1:14:42 | 0:00:00 |  |
| EPL | 2025/2026 | done | 380 | 380 | 0 | 0 | 1:14:22 | 0:00:00 |  |
| EPL | 2026/2027 | done | 121 | 121 | 0 | 0 | 0:21:40 | 0:00:00 |  |
| LaLiga | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:13:55 |  |
| LaLiga | 2024/2025 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:07 |  |
| LaLiga | 2025/2026 | pending | 380 | 5 | 0 | 0 | 0:00:00 | 1:14:07 |  |
| LaLiga | 2026/2027 | pending | 139 | 10 | 0 | 0 | 0:00:00 | 0:25:30 |  |
| Bundesliga | 2023/2024 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:30 |  |
| Bundesliga | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:30 |  |
| Bundesliga | 2025/2026 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:59:18 |  |
| Bundesliga | 2026/2027 | pending | 99 | 8 | 0 | 0 | 0:00:00 | 0:17:59 |  |
| SerieA | 2023/2024 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:13:55 |  |
| SerieA | 2024/2025 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:13:55 |  |
| SerieA | 2025/2026 | pending | 380 | 6 | 0 | 0 | 0:00:00 | 1:13:55 |  |
| SerieA | 2026/2027 | pending | 130 | 10 | 0 | 0 | 0:00:00 | 0:23:43 |  |
| Ligue1 | 2023/2024 | pending | 306 | 6 | 0 | 0 | 0:00:00 | 0:59:18 |  |
| Ligue1 | 2024/2025 | pending | 306 | 5 | 0 | 0 | 0:00:00 | 0:59:30 |  |
| Ligue1 | 2025/2026 | pending | 306 | 7 | 0 | 0 | 0:00:00 | 0:59:06 |  |
| Ligue1 | 2026/2027 | pending | 108 | 10 | 0 | 0 | 0:00:00 | 0:19:22 |  |
| UCL | 2023/2024 | pending | 125 | 6 | 0 | 0 | 0:00:00 | 0:23:31 |  |
| UCL | 2024/2025 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:10 |  |
| UCL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:10 |  |
| UCL | 2026/2027 | pending | 90 | 7 | 0 | 0 | 0:00:00 | 0:16:24 |  |
| UEL | 2023/2024 | pending | 141 | 8 | 0 | 0 | 0:00:00 | 0:26:17 |  |
| UEL | 2024/2025 | pending | 189 | 5 | 0 | 0 | 0:00:00 | 0:36:22 |  |
| UEL | 2025/2026 | pending | 189 | 6 | 0 | 0 | 0:00:00 | 0:36:10 |  |
| UEL | 2026/2027 | pending | 90 | 5 | 0 | 0 | 0:00:00 | 0:16:48 |  |
