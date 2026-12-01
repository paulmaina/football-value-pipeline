"""Tests for parsing, normalization, validation, and missing-data recovery."""

from __future__ import annotations

import unittest

from football_research.config import CollectorConfig
from football_research.extraction import MatchResearchExtractor
from football_research.http_client import PoliteHttpClient
from football_research.normalization import DataNormalizer
from football_research.providers.fotmob import FotMobProvider, parse_next_data_from_html
from tests.fixtures import build_rich_next_data_payload, wrap_next_data_html


class ParsingAndNormalizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = CollectorConfig(min_request_interval_seconds=0.0)
        self.http = PoliteHttpClient(self.config, transport=lambda u, h, t: None)
        self.provider = FotMobProvider(self.http, self.config)
        self.extractor = MatchResearchExtractor(self.provider)
        self.normalizer = DataNormalizer(stale_after_hours=12.0)

    def test_parse_rich_next_data_and_normalize_complete(self) -> None:
        payload = build_rich_next_data_payload()
        html = wrap_next_data_html(payload)
        parsed = parse_next_data_from_html(html)
        extracted = self.extractor.extract_from_raw(
            parsed, fixture_id="4506398", source_url="https://www.fotmob.com/matches/a-vs-b/4506398"
        )
        record = self.normalizer.normalize(extracted, raw_path="data/raw/fotmob/4506398.json")

        self.assertEqual(record.collection_status, "complete")
        self.assertEqual(record.missing_fields, [])
        self.assertEqual(record.validation_issues, [])
        self.assertEqual(record.match_identity["match_id"], "4506398")
        self.assertEqual(record.league_season["season"], "2026/2027")
        self.assertEqual(record.teams["home"]["score"], 2)
        self.assertEqual(record.teams["away"]["score"], 1)
        self.assertEqual(record.xg["home_xg"], 1.84)
        self.assertEqual(record.xg["away_xg"], 0.92)
        self.assertEqual(record.xg["home_xga"], 0.92)
        self.assertEqual(len(record.injuries_and_availability), 2)
        self.assertEqual(len(record.suspensions), 1)
        self.assertEqual(record.suspensions[0]["name"], "Player B")
        self.assertEqual(len(record.team_news), 2)
        self.assertEqual(record.lineups_and_formations["home"]["formation"], "4-3-3")
        self.assertEqual(len(record.player_statistics), 1)
        self.assertEqual(record.player_statistics[0]["stats"]["FotMob rating"], 8.4)
        self.assertEqual(record.teams["home"]["form"], ["W", "D"])
        self.assertEqual(record.teams["home"]["goals_scored_recent"], 3)
        self.assertEqual(record.teams["home"]["goals_conceded_recent"], 1)
        self.assertEqual(len(record.head_to_head["matches"]), 1)

    def test_shotmap_xg_fallback_records_derived_provenance(self) -> None:
        payload = build_rich_next_data_payload(include_stats_xg=False, include_shotmap=True)
        extracted = self.extractor.extract_from_raw(payload, fixture_id="4506398")
        record = self.normalizer.normalize(extracted)

        self.assertAlmostEqual(record.xg["home_xg"], 1.1)
        self.assertAlmostEqual(record.xg["away_xg"], 0.35)
        self.assertEqual(record.xg["xg_source"], "derived_from_shotmap_sum")
        self.assertTrue(record.field_provenance["match_xg"]["derived"])

    def test_missing_optional_fields_produces_partial_record(self) -> None:
        payload = build_rich_next_data_payload(
            include_stats_xg=False,
            include_shotmap=False,
            include_unavailable=False,
            include_news=False,
        )
        # Also remove playerStats, lineups, and h2h
        content = payload["props"]["pageProps"]["content"]
        content.pop("playerStats", None)
        content.pop("lineup", None)
        content.pop("h2h", None)
        content["matchFacts"].pop("teamForm", None)

        extracted = self.extractor.extract_from_raw(payload, fixture_id="4506398")
        record = self.normalizer.normalize(extracted)

        self.assertEqual(record.collection_status, "partial")
        for expected_missing in (
            "team_form",
            "xg_match",
            "team_statistics",
            "injuries_availability",
            "suspensions",
            "team_news",
            "lineups_formations",
            "player_statistics",
            "head_to_head",
        ):
            self.assertIn(expected_missing, record.missing_fields)

    def test_invalid_html_without_next_data_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_next_data_from_html("<html><body>No script tag</body></html>")

    def test_validation_catches_bad_values_and_missing_core_marks_failed(self) -> None:
        invalid_payload = {
            "props": {
                "pageProps": {
                    "general": {
                        "matchId": "999",
                        "homeTeam": {"id": 10},
                        "awayTeam": {"id": 10},
                        "matchTimeUTCDate": "not-a-timestamp",
                    },
                    "header": {
                        "teams": [{"id": 10, "score": -1}, {"id": 10, "score": 0}],
                    },
                }
            }
        }
        extracted = self.extractor.extract_from_raw(invalid_payload, fixture_id="999")
        record = self.normalizer.normalize(extracted)
        self.assertEqual(record.collection_status, "failed")
        self.assertTrue(any("identical" in issue for issue in record.validation_issues))
        self.assertTrue(any("negative" in issue for issue in record.validation_issues))
        self.assertTrue(any("ISO-8601" in issue for issue in record.validation_issues))


if __name__ == "__main__":
    unittest.main()
