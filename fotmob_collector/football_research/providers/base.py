"""Provider-independent abstract base classes for football research providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..auth import AuthProvider
from ..models import ExtractedMatchPayload, FixtureCandidate


class DiscoveryUnavailableError(RuntimeError):
    """Raised when a provider's fixture discovery method is restricted or unavailable."""


class ResearchProvider(ABC):
    """Abstract interface for any football research data provider."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Canonical lowercase provider identifier."""

    @property
    @abstractmethod
    def auth_provider(self) -> AuthProvider:
        """Authentication provider associated with this data source."""

    @abstractmethod
    def capabilities(self) -> dict[str, Any]:
        """Describe supported, restricted, and unavailable capabilities."""

    @abstractmethod
    def discover_by_date(
        self, date_str: str, max_matches: int | None = None
    ) -> list[FixtureCandidate]:
        """Discover fixtures for a YYYYMMDD date."""

    @abstractmethod
    def discover_by_league_date(
        self, league: str, date_str: str, max_matches: int | None = None
    ) -> list[FixtureCandidate]:
        """Discover fixtures for a league (ID or name) and YYYYMMDD date."""

    @abstractmethod
    def resolve_fixture(self, fixture_ref: str) -> FixtureCandidate:
        """Resolve a fixture ID or URL into a FixtureCandidate."""

    @abstractmethod
    def fetch_match_detail(self, candidate: FixtureCandidate) -> ExtractedMatchPayload:
        """Fetch raw data for a fixture candidate and extract research fields."""

    @abstractmethod
    def extract_from_raw(
        self,
        raw_payload: dict[str, Any],
        fixture_id: str,
        source_url: str | None = None,
        access_method: str = "raw_replay",
        fetched_at_utc: str | None = None,
    ) -> ExtractedMatchPayload:
        """Extract research fields from an already-retrieved raw payload."""

    @abstractmethod
    def known_fields_catalog(self) -> list[dict[str, str]]:
        """Return documented field groups, expected paths, and availability notes."""
