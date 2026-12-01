"""Match research extraction orchestrator with partial-data recovery."""

from __future__ import annotations

import logging
from typing import Any

from .models import ExtractedMatchPayload, FixtureCandidate, utc_now_iso
from .providers.base import ResearchProvider

logger = logging.getLogger("football_research.extraction")


class MatchResearchExtractor:
    """Coordinates match retrieval and resilient section-level extraction."""

    def __init__(self, provider: ResearchProvider) -> None:
        self.provider = provider

    def collect_and_extract(self, candidate: FixtureCandidate) -> ExtractedMatchPayload:
        """Fetch raw match data from provider and extract research fields."""
        payload = self.provider.fetch_match_detail(candidate)
        return self._post_validate(payload)

    def extract_from_raw(
        self,
        raw_payload: dict[str, Any],
        fixture_id: str,
        source_url: str | None = None,
        access_method: str = "raw_replay",
        fetched_at_utc: str | None = None,
    ) -> ExtractedMatchPayload:
        """Extract research fields from an already-fetched raw payload."""
        payload = self.provider.extract_from_raw(
            raw_payload=raw_payload,
            fixture_id=fixture_id,
            source_url=source_url,
            access_method=access_method,
            fetched_at_utc=fetched_at_utc or utc_now_iso(),
        )
        return self._post_validate(payload)

    def _post_validate(self, payload: ExtractedMatchPayload) -> ExtractedMatchPayload:
        if not isinstance(payload.extracted_fields, dict):
            payload.warnings.append("extracted_fields was not a dict; coerced to empty dict.")
            payload.extracted_fields = {}
        return payload
