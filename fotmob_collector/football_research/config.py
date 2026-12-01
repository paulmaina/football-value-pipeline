"""Configuration management for the football research collector."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_ALLOWED_LEAGUES: tuple[str, ...] = (
    "Bundesliga",
    "Eredivisie",
    "La Liga",
    "Ligue 1",
    "Premier League",
    "Primeira Liga",
    "Serie A",
    "Super Lig",
    "UEFA Champions League",
    "UEFA Europa League",
    # FotMob's own names for the same leagues (league_registry.py fotmob_name, confirmed 1 Dec 2026).
    "Champions League",
    "Europa League",
    "LaLiga",
    "Liga Portugal",
    "Süper Lig",
)
# FotMob league IDs of the same leagues (league_registry.py fotmob_id). A match page whose league or parent league
# is one of these is allowed whatever its league name says (UEFA knockout pages can carry a stage name).
DEFAULT_ALLOWED_LEAGUE_IDS: tuple[str, ...] = ("42", "47", "53", "54", "55", "57", "61", "71", "73", "87")
# The compact feature export and the pre-kickoff captures (FotMob step 4): <repo>/.football_cache/fotmob.
DEFAULT_FEATURES_DIR = Path(__file__).resolve().parents[2] / ".football_cache" / "fotmob"


@dataclass
class CollectorConfig:
    """Runtime configuration for authorized, rate-limited data collection."""

    provider: str = "fotmob"
    data_dir: Path = Path("data")
    timeout_seconds: float = 20.0
    # Idle gap between requests: min_request_interval_seconds plus a uniform random jitter, measured from the
    # end of one response to the start of the next request (default 1 to 2 seconds).
    min_request_interval_seconds: float = 1.0
    request_jitter_seconds: float = 1.0
    max_retries: int = 2
    retry_backoff_seconds: float = 1.5
    # Protection: back off (never evade) when the site looks strained or a run gets large.
    slow_response_seconds: float = 3.0  # a slower answer doubles the gap for the rest of the run
    max_interval_seconds: float = 8.0  # ceiling for that doubled gap
    max_requests_per_run: int = 150  # hard budget of HTTP requests a run (robots.txt included)
    # Only the local backfill (FotMob step 5, Paul's decision 3 of 1 Dec 2026) sets this: no request budget, every
    # other politeness rule unchanged. No other command, environment variable or the workflow can set it.
    unlimited_requests: bool = False
    max_consecutive_failures: int = 3  # stop the run after this many failed fixtures in a row
    respect_robots_txt: bool = True
    allow_unofficial_api_endpoints: bool = False
    user_agent: str = (
        "PersonalFootballResearchCollector/0.2 (+feasibility-research; respects-robots-txt)"
    )
    stale_after_hours: float = 12.0
    log_level: str = "INFO"
    log_json: bool = False
    # Restrict collection to the requested competitions by default.
    allowed_leagues: tuple[str, ...] = DEFAULT_ALLOWED_LEAGUES
    allowed_league_ids: tuple[str, ...] = DEFAULT_ALLOWED_LEAGUE_IDS
    # Optional authorized credentials/session settings read from env or file.
    auth_token_env: str = "FOTMOB_AUTH_TOKEN"
    cookie_header_env: str = "FOTMOB_COOKIE_HEADER"
    session_file: Path | None = None
    extra_headers: dict[str, str] = field(default_factory=dict)
    # Where pre-kickoff captures are appended (<features_dir>/prematch/<yyyy-mm>.jsonl). None: not written (the CLI
    # sets DEFAULT_FEATURES_DIR unless --features-dir says otherwise).
    features_dir: Path | None = None
    # How raw pages are kept under raw_dir: "json" (every command but the backfill), "gz" (gzip-compressed, the
    # backfill's default, so renormalize can rebuild records without refetching) or "none" (not kept).
    raw_mode: str = "json"

    def is_allowed_league(self, league_name: str | None, *league_ids: object) -> bool:
        """Return whether a league (by name, or by any of its FotMob league IDs) is in the collection allowlist."""
        if any(lid is not None and str(lid) in self.allowed_league_ids for lid in league_ids):
            return True
        if not league_name:
            return False
        normalized = " ".join(league_name.split()).casefold()
        return any(
            normalized == " ".join(allowed.split()).casefold()
            for allowed in self.allowed_leagues
        )

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def normalized_dir(self) -> Path:
        return self.data_dir / "normalized"

    @property
    def reports_dir(self) -> Path:
        return self.data_dir / "reports"

    @property
    def checkpoints_dir(self) -> Path:
        return self.data_dir / "checkpoints"

    @property
    def exports_dir(self) -> Path:
        return self.data_dir / "exports"

    @property
    def index_path(self) -> Path:
        return self.data_dir / "index.json"

    @classmethod
    def from_env(cls, data_dir: str | Path | None = None) -> "CollectorConfig":
        """Build configuration from environment variables without exposing secrets."""
        resolved_dir = Path(data_dir or os.environ.get("RESEARCH_DATA_DIR", "data"))
        session_file_env = os.environ.get("FOTMOB_SESSION_FILE")
        return cls(
            provider=os.environ.get("RESEARCH_PROVIDER", "fotmob"),
            data_dir=resolved_dir,
            timeout_seconds=float(os.environ.get("RESEARCH_TIMEOUT_SECONDS", "20.0")),
            min_request_interval_seconds=float(
                os.environ.get("RESEARCH_MIN_DELAY_SECONDS", "1.0")
            ),
            request_jitter_seconds=float(
                os.environ.get("RESEARCH_REQUEST_JITTER_SECONDS", "1.0")
            ),
            max_requests_per_run=int(os.environ.get("RESEARCH_MAX_REQUESTS", "150")),
            max_retries=int(os.environ.get("RESEARCH_MAX_RETRIES", "2")),
            respect_robots_txt=os.environ.get("RESEARCH_RESPECT_ROBOTS", "1") != "0",
            allow_unofficial_api_endpoints=(
                os.environ.get("RESEARCH_ALLOW_UNOFFICIAL_API", "0") == "1"
            ),
            stale_after_hours=float(os.environ.get("RESEARCH_STALE_HOURS", "12.0")),
            log_level=os.environ.get("RESEARCH_LOG_LEVEL", "INFO"),
            log_json=os.environ.get("RESEARCH_LOG_JSON", "0") == "1",
            session_file=Path(session_file_env) if session_file_env else None,
        )
