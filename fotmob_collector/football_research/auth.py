"""Authorized authentication and session persistence abstractions.

This module intentionally avoids any credential hardcoding, stealth session
spoofing, or automated CAPTCHA/MFA bypass. Providers that do not offer an
authorized programmatic authentication mechanism operate in public mode or
accept user-supplied authorized tokens via environment variables or a local
session file.
"""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


class AuthenticationError(RuntimeError):
    """Raised when authorized authentication fails or is unavailable."""


class SessionExpiredError(AuthenticationError):
    """Raised when an existing session is expired and cannot be refreshed."""


@dataclass
class SessionState:
    """Persisted authorized session metadata (never stores raw passwords)."""

    provider: str
    auth_mode: str = "public"  # "public" | "bearer_token" | "cookie_header" | "oauth"
    access_token: str | None = None
    cookie_header: str | None = None
    expires_at_utc: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_expired(self, now: datetime | None = None) -> bool:
        if not self.expires_at_utc:
            return False
        current = now or datetime.now(timezone.utc)
        try:
            exp = datetime.fromisoformat(self.expires_at_utc.replace("Z", "+00:00"))
        except ValueError:
            return False
        return current >= exp

    def has_credentials(self) -> bool:
        return bool(self.access_token or self.cookie_header)

    def redacted_summary(self) -> dict[str, Any]:
        """Return a safe summary suitable for logs and reports."""
        return {
            "provider": self.provider,
            "auth_mode": self.auth_mode,
            "has_access_token": bool(self.access_token),
            "has_cookie_header": bool(self.cookie_header),
            "expires_at_utc": self.expires_at_utc,
            "is_expired": self.is_expired(),
        }


class AuthProvider(ABC):
    """Abstract provider-independent authentication interface."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Name of the data provider."""

    @abstractmethod
    def supports_programmatic_login(self) -> bool:
        """Whether the provider offers an authorized programmatic login flow."""

    @abstractmethod
    def describe_auth_support(self) -> str:
        """Human-readable explanation of available/permitted authentication."""

    @abstractmethod
    def get_auth_headers(self, session: SessionState) -> dict[str, str]:
        """Return HTTP headers derived from a valid session."""

    def refresh_session(self, session: SessionState) -> SessionState | None:
        """Attempt legitimate reauthentication when supported; None otherwise."""
        return None


class FotMobAuthProvider(AuthProvider):
    """Auth provider for FotMob.

    Feasibility finding: FotMob does not publish an official public developer
    API or OAuth/API-key mechanism, and `/auth/*` is disallowed in robots.txt.
    Therefore programmatic login automation is not supported.
    """

    @property
    def provider_name(self) -> str:
        return "fotmob"

    def supports_programmatic_login(self) -> bool:
        return False

    def describe_auth_support(self) -> str:
        return (
            "FotMob does not offer an authorized public developer API or OAuth/API-key "
            "login mechanism, and robots.txt disallows /auth/*. Only public unauthenticated "
            "access (or explicitly user-supplied session headers via env/session file) is supported."
        )

    def get_auth_headers(self, session: SessionState) -> dict[str, str]:
        headers: dict[str, str] = {}
        if session.access_token:
            headers["Authorization"] = f"Bearer {session.access_token}"
        if session.cookie_header:
            headers["Cookie"] = session.cookie_header
        return headers


class SessionManager:
    """Loads, validates, persists, and refreshes authorized session state."""

    def __init__(
        self,
        auth_provider: AuthProvider,
        session_file: Path | None = None,
        token_env: str = "FOTMOB_AUTH_TOKEN",
        cookie_env: str = "FOTMOB_COOKIE_HEADER",
        refresh_callback: Callable[[SessionState], SessionState | None] | None = None,
    ) -> None:
        self.auth_provider = auth_provider
        self.session_file = session_file
        self.token_env = token_env
        self.cookie_env = cookie_env
        self.refresh_callback = refresh_callback
        self._state: SessionState | None = None

    def load_session(self) -> SessionState:
        """Load session from environment variables first, then optional session file."""
        env_token = os.environ.get(self.token_env)
        env_cookie = os.environ.get(self.cookie_env)
        if env_token or env_cookie:
            mode = "bearer_token" if env_token else "cookie_header"
            self._state = SessionState(
                provider=self.auth_provider.provider_name,
                auth_mode=mode,
                access_token=env_token,
                cookie_header=env_cookie,
                metadata={"source": "environment"},
            )
            return self._state

        if self.session_file and self.session_file.exists():
            raw = json.loads(self.session_file.read_text(encoding="utf-8"))
            self._state = SessionState(
                provider=raw.get("provider", self.auth_provider.provider_name),
                auth_mode=raw.get("auth_mode", "public"),
                access_token=raw.get("access_token"),
                cookie_header=raw.get("cookie_header"),
                expires_at_utc=raw.get("expires_at_utc"),
                metadata=raw.get("metadata", {}),
            )
            return self._state

        self._state = SessionState(
            provider=self.auth_provider.provider_name,
            auth_mode="public",
        )
        return self._state

    def save_session(self, state: SessionState) -> None:
        """Persist session state safely if a session file path is configured."""
        self._state = state
        if not self.session_file:
            return
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(state)
        self.session_file.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        try:
            os.chmod(self.session_file, 0o600)
        except OSError:
            pass

    def get_headers(self) -> dict[str, str]:
        """Return headers for an active, non-expired session."""
        state = self._state or self.load_session()
        if state.has_credentials() and state.is_expired():
            state = self.handle_expiration(state)
        return self.auth_provider.get_auth_headers(state)

    def handle_expiration(self, state: SessionState | None = None) -> SessionState:
        """Handle expired session through authorized refresh or raise SessionExpiredError."""
        current = state or self._state or self.load_session()
        refreshed = None
        if self.refresh_callback is not None:
            refreshed = self.refresh_callback(current)
        elif self.auth_provider.supports_programmatic_login():
            refreshed = self.auth_provider.refresh_session(current)

        if refreshed is not None and not refreshed.is_expired():
            self.save_session(refreshed)
            return refreshed

        raise SessionExpiredError(
            f"Session for provider '{self.auth_provider.provider_name}' is expired "
            f"and no authorized automatic refresh is available. "
            f"{self.auth_provider.describe_auth_support()}"
        )
