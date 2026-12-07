"""Plan Phase 10 step 1 (7 Dec 2026): lineup values, ages and minutes kept, and export schema 3.

The fixture copies the structure of a stored raw page: the collector's envelope with the page under
``payload.props.pageProps`` (``data/raw/fotmob/<id>.json.gz``), including the odds-like and post-match parts that must
never reach the export (poll/oddspoll, momentum, top players, fantasy fields, the referee's own statistics, injury lists
and team news).
"""

from __future__ import annotations

import copy
import json
import unittest

from football_research import features as ft
from football_research.config import CollectorConfig
from football_research.normalization import SCHEMA_VERSION, DataNormalizer
from football_research.providers.fotmob import FotMobProvider

HOME, AWAY = 8197, 9825


def player(pid, name, age, value, position, rating=7.0, subs=None, extra=None):
    out = {
        "age": age, "countryCode": "DEN", "countryName": "Denmark", "firstName": name.split()[0],
        "horizontalLayout": {"height": 0.25, "width": 0.192, "x": 0.1, "y": 0.5}, "id": pid,
        "lastName": name.split()[-1], "marketValue": value, "name": name, "nationalTeamId": 8238,
        "performance": {"fantasyScore": "3", "rating": rating}, "positionId": position, "rankings": None,
        "shirtNumber": "30", "usualPlayingPositionId": 0,
        "verticalLayout": {"height": 0.192, "width": 1, "x": 0.5, "y": 0.1},
    }
    if subs:
        out["performance"]["substitutionEvents"] = subs
    out.update(extra or {})
    return out


def team_lineup(team_id, name, offset):
    return {
        "averageStarterAge": 26.9, "coach": {"id": 1, "name": "Coach"}, "formation": "4-2-3-1", "id": team_id,
        "name": name, "rating": 7.1, "totalStarterMarketValue": 185524532 + offset,
        "starters": [
            player(offset + 1, "Mads Hermansen", 24, 11288240, 11),
            player(offset + 2, "Jamie Vardy", 37, 2000000, 115,
                   subs=[{"reason": "tactical", "time": 70, "type": "subOut"}]),
        ],
        "subs": [
            player(offset + 3, "Facundo Buonanotte", 19, 29662227, None,
                   subs=[{"reason": "tactical", "time": 70, "type": "subIn"}], extra={"primaryTeamId": 10204}),
            player(offset + 4, "Unused Sub", 30, None, None),
        ],
        "unavailable": [{"id": offset + 9, "name": "Injured Player",
                         "unavailability": {"type": "injury", "expectedReturn": "Early October 2025"}}],
    }


def stat_rows(**values):
    return [{"key": k, "title": k, "stats": list(v), "type": "text"} for k, v in values.items()]


def raw_envelope(match_id="4506307"):
    """A stored raw page: envelope, then payload.props.pageProps, as the backfill wrote it."""
    all_stats = stat_rows(
        BallPossesion=(34, 66), expected_goals=("0.33", "2.08"), expected_goals_non_penalty=("0.33", "2.08"),
        expected_goals_on_target=("0.02", "2.73"), expected_goals_open_play=("0.30", "1.08"),
        expected_goals_set_play=("0.02", "1.00"), total_shots=(6, 17), ShotsOnTarget=(1, 8), big_chance=(0, 3),
        big_chance_missed_title=(0, 1), corners=(6, 5), fouls=(11, 8), yellow_cards=(0, 0), red_cards=(1, 0),
        touches_opp_box=(38, 6), shots_inside_box=(5, 14), shots_outside_box=(1, 3),
        accurate_passes=("290 (79%)", "634 (90%)"), opposition_half_passes=(95, 255), own_half_passes=(195, 379),
        duel_won=(36, 44), ground_duels_won=("23 (43%)", "31 (57%)"), aerials_won=("13 (50%)", "13 (50%)"),
        interceptions=(7, 4), clearances=(16, 6), keeper_saves=(5, 1), blocked_shots=(2, 5), Offsides=(0, 1),
        **{"matchstats.headers.tackles": (12, 17)})
    all_stats.append({"key": "defense", "title": "Defense", "stats": [None, None], "type": "title"})
    page = {
        "general": {"matchId": match_id, "matchName": "Leicester-vs-Everton", "leagueId": 47, "parentLeagueId": 47,
                    "leagueName": "Premier League", "countryCode": "ENG", "matchTimeUTCDate": "2024-09-21T14:00:00Z",
                    "started": True, "finished": True,
                    "homeTeam": {"id": HOME, "name": "Leicester City"}, "awayTeam": {"id": AWAY, "name": "Everton"}},
        "header": {"teams": [{"id": HOME, "name": "Leicester City", "score": 1},
                             {"id": AWAY, "name": "Everton", "score": 2}],
                   "status": {"utcTime": "2024-09-21T14:00:00Z", "started": True, "finished": True,
                              "scoreStr": "1 - 2"}},
        "content": {
            "matchFacts": {
                "infoBox": {
                    "Attendance": 31765,
                    "Referee": {"country": "England", "text": "Darren England", "id": 12345,
                                "stats": {"yellowCards": 4.1, "redCards": 0.2}},
                    "Stadium": {"capacity": 34310, "city": "Leicester, Leicestershire", "country": "England",
                                "lat": 52.620377, "long": -1.14231, "name": "King Power Stadium",
                                "surface": "grass"},
                    "Tournament": {"id": 47, "leagueName": "Premier League", "parentLeagueId": 47, "round": "5"},
                },
                "events": {"events": [
                    {"type": "Goal", "time": 22, "isHome": False, "newScore": [0, 1],
                     "isPenaltyShootoutEvent": False},
                    {"type": "Half", "time": 45, "halfStrShort": "HT"},
                    {"type": "Goal", "time": 60, "isHome": True, "ownGoal": True, "newScore": [1, 1],
                     "isPenaltyShootoutEvent": False},
                    {"type": "Goal", "time": 90, "overloadTime": 4, "isHome": False, "newScore": [1, 2],
                     "isPenaltyShootoutEvent": False},
                    {"type": "Half", "time": 90, "halfStrShort": "FT"},
                ]},
                "poll": {"oddspoll": {"odds": [1.5, 4.0, 6.0]}, "renderToTop": False},
                "momentum": {"main": {"data": [1, 2, 3]}},
                "topPlayers": {"homeTopPlayers": [{"id": 1}], "awayTopPlayers": []},
                "postReview": [{"text": "Everton won late."}],
            },
            "stats": {"Periods": {
                "All": {"stats": [{"title": "Top stats", "key": "top_stats", "stats": all_stats}]},
                "FirstHalf": {"stats": [{"title": "Top stats", "key": "top_stats",
                                         "stats": stat_rows(expected_goals=("0.10", "0.90"))}]},
                "SecondHalf": {"stats": [{"title": "Top stats", "key": "top_stats",
                                          "stats": stat_rows(expected_goals=("0.23", "1.18"))}]},
            }},
            "shotmap": {"shots": [
                {"id": 1, "teamId": AWAY, "expectedGoals": 0.40, "eventType": "Goal", "period": "FirstHalf",
                 "situation": "FastBreak", "shotType": "RightFoot", "isFromInsideBox": True, "isOwnGoal": False},
                {"id": 2, "teamId": AWAY, "expectedGoals": 0.20, "eventType": "Miss", "period": "SecondHalf",
                 "situation": "FromCorner", "shotType": "Header", "isFromInsideBox": True, "isOwnGoal": False},
                {"id": 3, "teamId": AWAY, "expectedGoals": 0.05, "eventType": "AttemptSaved", "period": "SecondHalf",
                 "situation": "RegularPlay", "shotType": "LeftFoot", "isFromInsideBox": False, "isOwnGoal": False},
                {"id": 4, "teamId": HOME, "expectedGoals": 0.33, "eventType": "Miss", "period": "SecondHalf",
                 "situation": "RegularPlay", "shotType": "LeftFoot", "isOwnGoal": False},
                {"id": 5, "teamId": AWAY, "expectedGoals": None, "eventType": "Goal", "period": "SecondHalf",
                 "situation": "RegularPlay", "shotType": "RightFoot", "isFromInsideBox": True, "isOwnGoal": True},
            ]},
            "lineup": {"lineupType": "standard", "source": "opta", "matchId": int(match_id),
                       "homeTeam": team_lineup(HOME, "Leicester City", 100),
                       "awayTeam": team_lineup(AWAY, "Everton", 200)},
            "playerStats": {
                str(pid): {"id": pid, "name": f"P{pid}", "teamId": team, "isGoalkeeper": False, "stats": [
                    {"key": "top_stats", "stats": {
                        "Minutes played": {"key": "minutes_played", "stat": {"type": "integer", "value": minutes}},
                        "Fantasy points": {"key": "fantasy_points", "stat": {"type": "integer", "value": 9}},
                        "Passes into final third": {"key": "passes_into_final_third",
                                                    "stat": {"type": "integer", "value": passes}},
                    }}]}
                for pid, team, minutes, passes in ((101, HOME, 90, 4), (102, HOME, 70, 2), (103, HOME, 20, 1),
                                                   (201, AWAY, 90, 7))
            },
            "weather": {"apiUsed": "historical", "cloudCover": 28, "description": "Partly Cloudy", "iconCode": 29,
                        "lastUpdated": "2024-09-21T21:04:08Z", "precipitation": 0, "relativeHumidity": 71, "snow": 0,
                        "temperature": 23, "validTimeUtc": 1726927200, "windDirectionCardinal": "SE",
                        "windSpeed": 3},
        },
    }
    return {"provider": "fotmob", "fixture_id": match_id, "source_url": f"https://www.fotmob.com/match/{match_id}",
            "fetched_at_utc": "2026-12-01T10:00:00Z", "raw_sha256": "0" * 64, "payload": {"props": {"pageProps": page}}}


def normalised(envelope=None) -> dict:
    envelope = envelope or raw_envelope()
    provider = FotMobProvider(http_client=None, config=CollectorConfig())
    extracted = provider.extract_from_raw(raw_payload=envelope["payload"], fixture_id=envelope["fixture_id"],
                                          access_method="stored_raw_payload",
                                          fetched_at_utc=envelope["fetched_at_utc"])
    return DataNormalizer().normalize(extracted).to_dict()


ALIASES = {"EPL": {str(HOME): "Leicester", str(AWAY): "Everton"}}


class ExtractorKeepsLineupFieldsTest(unittest.TestCase):
    def test_player_and_team_fields_kept(self):
        rec = normalised()
        self.assertEqual(rec["schema_version"], SCHEMA_VERSION)
        self.assertEqual(SCHEMA_VERSION, "1.2.0")
        home = rec["lineups_and_formations"]["home"]
        self.assertEqual((home["team_id"], home["average_starter_age"], home["total_starter_market_value"]),
                         (str(HOME), 26.9, 185524632))
        keeper, striker = home["starters"]
        self.assertEqual((keeper["market_value"], keeper["age"], keeper["position_id"], keeper["primary_team_id"],
                          keeper["substitution_events"]), (11288240, 24, 11, None, []))
        self.assertEqual(striker["substitution_events"], [{"type": "subOut", "time": 70, "reason": "tactical"}])
        sub, unused = home["substitutes"]
        self.assertEqual((sub["primary_team_id"], sub["position_id"], sub["substitution_events"][0]["type"]),
                         ("10204", None, "subIn"))
        self.assertIsNone(unused["market_value"])  # missing stays missing

    def test_existing_parts_still_kept(self):
        rec = normalised()
        self.assertEqual(sorted(rec["team_statistics"]), ["All", "FirstHalf", "SecondHalf"])
        extra = rec["additional_match_data"]
        self.assertEqual(len(extra["shots"]), 5)
        box = extra["info_box"]
        self.assertEqual((box["Referee"]["text"], box["Referee"]["id"], box["Attendance"]),
                         ("Darren England", 12345, 31765))
        self.assertEqual({k: box["Stadium"][k] for k in ("lat", "long", "capacity", "surface")},
                         {"lat": 52.620377, "long": -1.14231, "capacity": 34310, "surface": "grass"})
        self.assertEqual(extra["weather"]["apiUsed"], "historical")
        minutes = {p["player_id"]: p["stats"]["Minutes played"] for p in rec["player_statistics"]}
        self.assertEqual(minutes, {"101": 90, "102": 70, "103": 20, "201": 90})

    def test_page_without_new_fields_gives_nulls(self):
        envelope = raw_envelope()
        lineup = envelope["payload"]["props"]["pageProps"]["content"]["lineup"]["homeTeam"]
        for key in ("averageStarterAge", "totalStarterMarketValue", "id"):
            lineup.pop(key)
        for p in lineup["starters"]:
            for key in ("age", "marketValue", "positionId"):
                p.pop(key)
        home = normalised(envelope)["lineups_and_formations"]["home"]
        self.assertEqual((home["team_id"], home["average_starter_age"], home["total_starter_market_value"]),
                         (None, None, None))
        self.assertEqual({(p["age"], p["market_value"], p["position_id"]) for p in home["starters"]},
                         {(None, None, None)})


class ExportSchema3And4Test(unittest.TestCase):
    def line(self, envelope=None) -> dict:
        return ft.build_line(normalised(envelope), ALIASES)

    def test_schema_2_fields_unchanged_and_in_place(self):
        line = self.line()
        self.assertEqual(line["schema_version"], "fotmob-features-4")
        schema2 = ("goals", "xg", "xgot", "shots", "shots_on_target", "big_chances", "big_chances_missed",
                   "possession", "corners", "fouls", "yellow_cards", "red_cards", "npxg", "xg_open_play",
                   "xg_set_play", "touches_opp_box", "penalty_goals")
        keys = [f"{side}_{name}" for name in schema2 for side in ("home", "away")]
        self.assertEqual(list(line["post_match"])[:len(keys)], keys)
        post = line["post_match"]
        self.assertEqual((post["home_goals"], post["away_goals"], post["home_xg"], post["away_xg"]), (1, 2, 0.33, 2.08))
        self.assertEqual(list(line)[:13], list(ft.IDENTITY_KEYS))
        self.assertEqual(list(line)[13:], ["post_match", "lineups", "venue", "weather", "source_collected_at_utc"])

    def test_team_statistics_halves_and_shot_map(self):
        post = self.line()["post_match"]
        pairs = {name: (post[f"home_{name}"], post[f"away_{name}"]) for name, _ in ft.STATISTICS}
        self.assertEqual(pairs["passes_accurate"], (290, 634))
        self.assertEqual(pairs["pass_accuracy_pct"], (79, 90))
        self.assertEqual(pairs["ground_duels_won"], (23, 31))
        self.assertEqual(pairs["tackles"], (12, 17))
        self.assertEqual(pairs["goals_first_half"], (0, 1))
        self.assertEqual(pairs["goals_second_half"], (1, 1))  # the own goal counts for the side credited
        self.assertEqual(pairs["xg_first_half"], (0.1, 0.9))
        self.assertEqual(pairs["xg_second_half"], (0.23, 1.18))
        self.assertEqual(pairs["shotmap_shots"], (1, 3))  # own goal left out
        self.assertEqual(pairs["shotmap_xg"], (0.33, 0.65))
        self.assertEqual(pairs["shotmap_box_flagged"], (0, 3))
        self.assertEqual(pairs["shotmap_inside_box"], (0, 2))
        self.assertEqual(pairs["shotmap_headers"], (0, 1))
        self.assertEqual(pairs["shotmap_fast_breaks_xg"], (0.0, 0.4))
        self.assertEqual(pairs["shotmap_penalties"], (0, 0))
        self.assertEqual(pairs["passes_final_third"], (7, 7))
        self.assertEqual(post["attendance"], 31765)

    def test_shot_xpts(self):
        """Schema 4: each regulation shot an independent chance at its xG (the own goal left out). Home 0.33;
        away 0.40, 0.20, 0.05 -> P(home win) 0.15048, P(draw) 0.45138, P(away win) 0.39814."""
        post = self.line()["post_match"]
        self.assertEqual((post["home_shotmap_xpts"], post["away_shotmap_xpts"]), (0.9028, 1.6458))
        self.assertEqual(list(post)[-3:], ["home_shotmap_xpts", "away_shotmap_xpts", "attendance"])

    def test_shot_xpts_needs_every_xg(self):
        envelope = raw_envelope()
        shots = envelope["payload"]["props"]["pageProps"]["content"]["shotmap"]["shots"]
        shots[1]["expectedGoals"] = None
        post = self.line(envelope)["post_match"]
        self.assertEqual((post["home_shotmap_xpts"], post["away_shotmap_xpts"]), (None, None))
        self.assertIsNotNone(post["away_shotmap_xg"])  # the aggregate keeps its own rule

    def test_shot_xpts_regulation_only(self):
        envelope = raw_envelope()
        shots = envelope["payload"]["props"]["pageProps"]["content"]["shotmap"]["shots"]
        shots.append({"id": 6, "teamId": HOME, "expectedGoals": 0.9, "eventType": "Goal",
                      "period": "PenaltyShootout", "situation": "Penalty", "isOwnGoal": False})
        shots.append({"id": 7, "teamId": HOME, "expectedGoals": None, "eventType": "Miss",
                      "period": "ExtraTimeFirstHalf", "situation": "RegularPlay", "isOwnGoal": False})
        post = self.line(envelope)["post_match"]
        self.assertEqual((post["home_shotmap_xpts"], post["away_shotmap_xpts"]), (0.9028, 1.6458))

    def test_goal_distribution(self):
        self.assertEqual(ft._goal_distribution([]), [1.0])
        dist = ft._goal_distribution([0.4, 0.2, 0.05])
        self.assertEqual([round(v, 6) for v in dist], [0.456, 0.442, 0.098, 0.004])

    def test_lineups_venue_weather(self):
        line = self.line()
        home = line["lineups"]["home"]
        self.assertEqual(line["lineups"]["lineup_type"], "standard")
        self.assertEqual(list(home), list(ft.LINEUP_TEAM_KEYS))
        self.assertEqual(home["players"], [
            ["101", True, 11, 24, 11288240, 90, None, None],
            ["102", True, 115, 37, 2000000, 70, None, 70],
            ["103", False, None, 19, 29662227, 20, 70, None],
            ["104", False, None, 30, None, None, None, None],
        ])
        self.assertEqual(line["venue"], {
            "referee_name": "Darren England", "referee_id": "12345", "stadium_name": "King Power Stadium",
            "stadium_city": "Leicester, Leicestershire", "stadium_country": "England", "stadium_lat": 52.620377,
            "stadium_long": -1.14231, "stadium_capacity": 34310, "stadium_surface": "grass"})
        self.assertEqual(line["weather"]["api_used"], "historical")
        self.assertEqual(line["weather"]["valid_time_utc"], 1726927200)

    def test_missing_parts_stay_null(self):
        envelope = raw_envelope()
        content = envelope["payload"]["props"]["pageProps"]["content"]
        for key in ("shotmap", "weather", "playerStats"):
            content.pop(key)
        content["matchFacts"]["events"]["events"] = [e for e in content["matchFacts"]["events"]["events"]
                                                     if e.get("halfStrShort") != "HT"]
        content["matchFacts"]["infoBox"].pop("Attendance")
        line = self.line(envelope)
        post = line["post_match"]
        for name in ("shotmap_shots", "shotmap_xg", "goals_first_half", "goals_second_half", "passes_final_third",
                     "shotmap_xpts"):
            self.assertEqual((post[f"home_{name}"], post[f"away_{name}"]), (None, None), name)
        self.assertIsNone(post["attendance"])
        self.assertIsNone(line["weather"])
        self.assertEqual({row[5] for row in line["lineups"]["home"]["players"]}, {None})

    def test_nothing_odds_like_or_leaking_is_exported(self):
        text = json.dumps(self.line())
        for word in ("odds", "momentum", "topPlayers", "fantasy", "Fantasy", "yellowCards", "Injured Player",
                     "Early October", "Everton won late", "1.5, 4.0"):
            self.assertNotIn(word, text)
        for key in ft._keys(self.line()):
            self.assertIsNone(ft.FORBIDDEN_KEY.search(key), key)
        for key in (*ft.LINEUP_COLUMNS, *ft.VENUE_KEYS, *ft.WEATHER_KEYS, *ft.LINEUP_TEAM_KEYS):
            self.assertIsNone(ft.FORBIDDEN_KEY.search(key), key)

    def test_guard_refuses_a_nested_odds_key(self):
        line = self.line()
        bad = copy.deepcopy(line)
        bad["weather"] = None
        bad["lineups"]["home"]["odds"] = 1
        with self.assertRaises(ValueError):
            ft.check_line(bad)
        bad = copy.deepcopy(line)
        bad["lineups"]["home"]["players"][0].append(1)
        with self.assertRaises(ValueError):
            ft.check_line(bad)

    def test_deterministic(self):
        self.assertEqual(ft.canonical_line(self.line()), ft.canonical_line(self.line()))


if __name__ == "__main__":
    unittest.main()
