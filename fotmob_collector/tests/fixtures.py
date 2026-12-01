"""Shared test fixtures (mocked FotMob payloads and helpers)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

# The coverage report places a match by its kickoff relative to "now" (current window: next 48 hours or last 7 days).
# Tests that report on build_rich_next_data_payload's default match (finished, kickoff 30 Nov 2026 17:30 UTC) pin
# the collector's clock here, so that match stays "recent" whenever the suite runs.
REPORT_NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


def with_kickoff(payload: dict[str, Any], kickoff: datetime) -> dict[str, Any]:
    """Move a payload's kickoff (general and header status) to ``kickoff``; status flags are left as they are."""
    stamp = kickoff.strftime("%Y-%m-%dT%H:%M:%SZ")
    page = payload["props"]["pageProps"]
    page["general"]["matchTimeUTCDate"] = stamp
    page["general"]["matchTimeUTC"] = kickoff.strftime("%d %b %Y, %H:%M")
    page["header"]["status"]["utcTime"] = stamp
    return payload


def build_rich_next_data_payload(
    match_id: str = "4506398",
    home_name: str = "Arsenal",
    away_name: str = "Chelsea",
    include_stats_xg: bool = True,
    include_shotmap: bool = True,
    include_unavailable: bool = True,
    include_news: bool = True,
) -> dict[str, Any]:
    """Build a realistic FotMob __NEXT_DATA__ payload matching observed schema."""
    stats_block: dict[str, Any] = {}
    if include_stats_xg:
        stats_block = {
            "Periods": {
                "All": {
                    "stats": [
                        {
                            "title": "Top stats",
                            "key": "top_stats",
                            "stats": [
                                {"key": "BallPossesion", "title": "Ball possession", "stats": [58, 42], "type": "graph"},
                                {"key": "expected_goals", "title": "Expected goals (xG)", "stats": ["1.84", "0.92"], "type": "text"},
                                {"key": "total_shots", "title": "Total shots", "stats": [15, 9], "type": "text"},
                            ],
                        }
                    ]
                }
            }
        }

    shotmap_block: dict[str, Any] = {}
    if include_shotmap:
        shotmap_block = {
            "shots": [
                {"id": 1, "teamId": 9825, "expectedGoals": 0.45, "eventType": "Goal"},
                {"id": 2, "teamId": 9825, "expectedGoals": 0.65, "eventType": "Miss"},
                {"id": 3, "teamId": 8455, "expectedGoals": 0.35, "eventType": "AttemptSaved"},
            ],
            "Periods": {"All": []},
        }

    home_unavail: list[dict[str, Any]] = []
    away_unavail: list[dict[str, Any]] = []
    if include_unavailable:
        home_unavail = [
            {
                "id": 1001,
                "name": "Player A",
                "unavailability": {"type": "Hamstring injury", "expectedReturn": "Mid December"},
            }
        ]
        away_unavail = [
            {
                "id": 2002,
                "name": "Player B",
                "unavailability": {"type": "Suspended (red card)", "expectedReturn": "Next match"},
            }
        ]

    match_facts: dict[str, Any] = {
        "matchId": int(match_id) if match_id.isdigit() else match_id,
        "infoBox": {
            "Stadium": {"name": "Emirates Stadium", "city": "London"},
            "Referee": {"text": "Michael Oliver"},
            "Tournament": {"leagueName": "Premier League", "seasonName": "2026/2027"},
        },
        "teamForm": [
            [
                {
                    "resultString": "W",
                    "score": "2 - 0",
                    "home": {"name": home_name, "isOurTeam": True},
                    "away": {"name": "Everton", "isOurTeam": False},
                    "date": {"utcTime": "2026-11-23T15:00:00Z"},
                },
                {
                    "resultString": "D",
                    "score": "1 - 1",
                    "home": {"name": "Brighton", "isOurTeam": False},
                    "away": {"name": home_name, "isOurTeam": True},
                    "date": {"utcTime": "2026-11-16T15:00:00Z"},
                },
            ],
            [
                {
                    "resultString": "L",
                    "score": "0 - 2",
                    "home": {"name": away_name, "isOurTeam": True},
                    "away": {"name": "Liverpool", "isOurTeam": False},
                    "date": {"utcTime": "2026-11-24T16:30:00Z"},
                }
            ],
        ],
        "events": {"events": [{"type": "Goal", "time": 23}]},
        "playerOfTheMatch": {"id": 501, "name": "Star Midfielder"},
    }
    if include_news:
        match_facts["preReview"] = [
            {"title": "Team news update", "text": "Home side welcomes back first-choice winger.", "teamId": 9825}
        ]
        match_facts["insights"] = [
            {"text": "Home team unbeaten in 6 home league fixtures."}
        ]

    return {
        "props": {
            "pageProps": {
                "general": {
                    "matchId": match_id,
                    "matchName": f"{home_name} vs {away_name}",
                    "matchRound": "14",
                    "leagueId": 47,
                    "leagueName": "Premier League",
                    "leagueRoundName": "Round 14",
                    "parentLeagueId": 47,
                    "countryCode": "ENG",
                    "homeTeam": {"id": 9825, "name": home_name},
                    "awayTeam": {"id": 8455, "name": away_name},
                    "coverageLevel": "xG",
                    "matchTimeUTC": "30 Nov 2026, 17:30",
                    "matchTimeUTCDate": "2026-11-30T17:30:00Z",
                    "started": True,
                    "finished": True,
                    "gender": "male",
                },
                "header": {
                    "teams": [
                        {"id": 9825, "name": home_name, "shortName": "ARS", "score": 2, "redCards": 0},
                        {"id": 8455, "name": away_name, "shortName": "CHE", "score": 1, "redCards": 1},
                    ],
                    "status": {
                        "utcTime": "2026-11-30T17:30:00Z",
                        "started": True,
                        "finished": True,
                        "cancelled": False,
                        "scoreStr": "2 - 1",
                        "reason": {"short": "FT", "long": "Full-Time"},
                    },
                },
                "content": {
                    "matchFacts": match_facts,
                    "stats": stats_block,
                    "playerStats": {
                        "501": {
                            "id": 501,
                            "name": "Star Midfielder",
                            "teamId": 9825,
                            "isGoalkeeper": False,
                            "stats": [
                                {
                                    "title": "Top stats",
                                    "stats": {
                                        "FotMob rating": {"stat": {"value": 8.4}},
                                        "Goals": {"stat": {"value": 1}},
                                    },
                                }
                            ],
                        }
                    },
                    "shotmap": shotmap_block,
                    "weather": {"temperature": 9.5, "description": "Cloudy"},
                    "lineup": {
                        "matchId": match_id,
                        "lineupType": "confirmed",
                        "source": "opta",
                        "homeTeam": {
                            "formation": "4-3-3",
                            "coach": {"name": "Home Coach"},
                            "starters": [
                                {"id": 501, "name": "Star Midfielder", "shirtNumber": 8, "positionStringShort": "CM", "performance": {"rating": 8.4}, "isCaptain": True}
                            ],
                            "subs": [{"id": 502, "name": "Bench Forward", "shirtNumber": 19}],
                            "unavailable": home_unavail,
                        },
                        "awayTeam": {
                            "formation": "4-2-3-1",
                            "coach": {"name": "Away Coach"},
                            "starters": [
                                {"id": 601, "name": "Away Striker", "shirtNumber": 9, "positionStringShort": "ST", "performance": {"rating": 7.1}}
                            ],
                            "subs": [],
                            "unavailable": away_unavail,
                        },
                    },
                    "h2h": {
                        "summary": [3, 2, 1],
                        "matches": [
                            {
                                "matchUrl": "/matches/chelsea-vs-arsenal/abc123",
                                "time": {"utcTime": "2026-04-12T15:00:00Z"},
                                "league": {"name": "Premier League"},
                                "home": {"name": away_name},
                                "away": {"name": home_name},
                                "status": {"scoreStr": "1 - 2"},
                                "finished": True,
                            }
                        ],
                    },
                    "attackingZones": {"home": {}, "away": {}},
                    "momentum": {"main": {}},
                    "hasPlayoff": False,
                    "hasPassNetwork": True,
                },
                "seo": {"path": "/matches/arsenal-vs-chelsea/4506398"},
            }
        }
    }


def wrap_next_data_html(next_data: dict[str, Any]) -> str:
    """Wrap a Next.js data dictionary into a minimal HTML page."""
    return (
        "<!DOCTYPE html><html><head></head><body>"
        f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(next_data)}</script>'
        "</body></html>"
    )
