"""Tests for HTTP error handling, robots.txt enforcement, auth, and session expiration."""

from __future__ import annotations

import logging
import tempfile
import unittest
from pathlib import Path

from football_research.auth import FotMobAuthProvider, SessionExpiredError, SessionManager, SessionState
from football_research.config import CollectorConfig
from football_research.http_client import (
    AccessBlockedError,
    EndpointNotAvailableError,
    HttpResponse,
    PoliteHttpClient,
    TransientRequestError,
)
from football_research.logging_utils import SecretRedactingFilter, redact_text


class AuthAndHttpTests(unittest.TestCase):
    def test_robots_txt_disallows_api_without_hitting_endpoint(self) -> None:
        called_urls: list[str] = []

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            called_urls.append(url)
            if url.endswith("/robots.txt"):
                return HttpResponse(
                    url=url,
                    status=200,
                    headers={"Content-Type": "text/plain"},
                    text="User-agent: *\nAllow: /\nDisallow: /api/*\nDisallow: /auth/*\nDisallow: /private/*\n",
                )
            return HttpResponse(url=url, status=200, headers={}, text="{}")

        cfg = CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=True)
        client = PoliteHttpClient(cfg, transport=transport)

        with self.assertRaises(AccessBlockedError):
            client.get("https://www.fotmob.com/private/matches?date=20261130")

        self.assertEqual(called_urls, ["https://www.fotmob.com/robots.txt"])

    def test_api_and_auth_paths_are_refused_before_any_request_even_without_robots(self) -> None:
        """FotMob step 5: /api/* and /auth/* are never requested, whatever robots.txt or the settings say."""
        called_urls: list[str] = []

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            called_urls.append(url)
            return HttpResponse(url=url, status=200, headers={}, text="{}")

        for robots in (True, False):
            cfg = CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=robots,
                                  allow_unofficial_api_endpoints=True, unlimited_requests=True)
            client = PoliteHttpClient(cfg, transport=transport)
            for url in ("https://www.fotmob.com/api/matches?date=20261130", "https://www.fotmob.com/api",
                        "https://fotmob.com/auth/login", "https://www.fotmob.com/auth/"):
                with self.subTest(url=url, robots=robots), self.assertRaisesRegex(AccessBlockedError, "never requested"):
                    client.get(url)
        self.assertEqual(called_urls, [])

    def test_every_command_but_the_backfill_has_a_request_budget(self) -> None:
        """FotMob step 5: a budget of 0 (or less) never means "no limit"; only unlimited_requests (the backfill) does."""
        calls: list[str] = []

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            calls.append(url)
            return HttpResponse(url=url, status=200, headers={}, text="ok")

        for budget in (0, -1):
            client = PoliteHttpClient(CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=False,
                                                      max_requests_per_run=budget), transport=transport)
            with self.subTest(budget=budget), self.assertRaisesRegex(AccessBlockedError, "No valid request budget"):
                client.get("https://www.fotmob.com/match/4506398")
        self.assertEqual(calls, [])
        client = PoliteHttpClient(CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=False,
                                                  max_requests_per_run=1), transport=transport)
        client.get("https://www.fotmob.com/match/4506398")
        with self.assertRaisesRegex(AccessBlockedError, "budget of 1"):
            client.get("https://www.fotmob.com/match/4506399")
        unlimited = PoliteHttpClient(CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=False,
                                                     max_requests_per_run=1, unlimited_requests=True),
                                     transport=transport)
        for n in range(5):
            unlimited.get(f"https://www.fotmob.com/match/450640{n}")
        self.assertEqual(unlimited.requests_made, 5)  # still counted

    def test_access_blocked_403_and_captcha_never_retry(self) -> None:
        for status, body in (
            (403, "Forbidden"),
            (429, "Too Many Requests"),
            (200, "<html>Please complete cf-turnstile to verify you are human</html>"),
        ):
            calls = 0

            def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
                nonlocal calls
                if url.endswith("/robots.txt"):
                    return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
                calls += 1
                return HttpResponse(url=url, status=status, headers={}, text=body)

            cfg = CollectorConfig(min_request_interval_seconds=0.0, max_retries=3)
            client = PoliteHttpClient(cfg, transport=transport)
            with self.assertRaises(AccessBlockedError):
                client.get("https://www.fotmob.com/matches/a-vs-b/123")
            self.assertEqual(calls, 1, f"Expected 1 attempt without retry for status={status}")

    def test_transient_503_retries_then_succeeds(self) -> None:
        attempts = 0

        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            nonlocal attempts
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
            attempts += 1
            if attempts < 2:
                return HttpResponse(url=url, status=503, headers={}, text="Service Unavailable")
            return HttpResponse(url=url, status=200, headers={}, text="OK")

        cfg = CollectorConfig(
            min_request_interval_seconds=0.0, max_retries=2, retry_backoff_seconds=0.0
        )
        client = PoliteHttpClient(cfg, transport=transport)
        resp = client.get("https://www.fotmob.com/matches/a-vs-b/123")
        self.assertEqual(resp.status, 200)
        self.assertEqual(attempts, 2)

    def test_transient_500_exhausts_retries(self) -> None:
        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            if url.endswith("/robots.txt"):
                return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
            return HttpResponse(url=url, status=500, headers={}, text="Internal Error")

        cfg = CollectorConfig(
            min_request_interval_seconds=0.0, max_retries=1, retry_backoff_seconds=0.0
        )
        client = PoliteHttpClient(cfg, transport=transport)
        with self.assertRaises(TransientRequestError):
            client.get("https://www.fotmob.com/matches/a-vs-b/123")

    def test_404_raises_endpoint_not_available(self) -> None:
        def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
            return HttpResponse(url=url, status=404, headers={}, text="")

        cfg = CollectorConfig(min_request_interval_seconds=0.0, respect_robots_txt=False)
        client = PoliteHttpClient(cfg, transport=transport)
        with self.assertRaises(EndpointNotAvailableError):
            client.get("https://www.fotmob.com/match/1234567")

    def test_session_expiration_and_authorized_refresh(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session_file = Path(tmp) / "session.json"
            auth = FotMobAuthProvider()
            expired_state = SessionState(
                provider="fotmob",
                auth_mode="bearer_token",
                access_token="old_secret_token",
                expires_at_utc="2020-01-01T00:00:00Z",
            )

            # Without refresh callback -> SessionExpiredError
            mgr_no_refresh = SessionManager(auth, session_file=session_file)
            mgr_no_refresh.save_session(expired_state)
            with self.assertRaises(SessionExpiredError):
                mgr_no_refresh.get_headers()

            # With legitimate refresh callback -> rotates token cleanly
            def refresh(old: SessionState) -> SessionState:
                return SessionState(
                    provider=old.provider,
                    auth_mode="bearer_token",
                    access_token="new_valid_token",
                    expires_at_utc="2099-01-01T00:00:00Z",
                )

            mgr_refresh = SessionManager(
                auth, session_file=session_file, refresh_callback=refresh
            )
            headers = mgr_refresh.get_headers()
            self.assertEqual(headers["Authorization"], "Bearer new_valid_token")

    def test_401_triggers_single_refresh_then_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session_file = Path(tmp) / "session.json"
            auth = FotMobAuthProvider()
            mgr = SessionManager(
                auth,
                session_file=session_file,
                refresh_callback=lambda old: SessionState(
                    provider="fotmob",
                    auth_mode="bearer_token",
                    access_token="refreshed_token",
                    expires_at_utc="2099-01-01T00:00:00Z",
                ),
            )
            mgr.save_session(
                SessionState(
                    provider="fotmob",
                    auth_mode="bearer_token",
                    access_token="stale_token",
                    expires_at_utc="2099-01-01T00:00:00Z",
                )
            )

            seen_auth: list[str] = []

            def transport(url: str, headers: dict[str, str], timeout: float) -> HttpResponse:
                if url.endswith("/robots.txt"):
                    return HttpResponse(url=url, status=200, headers={}, text="User-agent: *\nAllow: /\n")
                seen_auth.append(headers.get("Authorization", ""))
                if headers.get("Authorization") == "Bearer stale_token":
                    return HttpResponse(url=url, status=401, headers={}, text="Unauthorized")
                return HttpResponse(url=url, status=200, headers={}, text="ok")

            cfg = CollectorConfig(min_request_interval_seconds=0.0)
            client = PoliteHttpClient(cfg, session_manager=mgr, transport=transport)
            resp = client.get("https://www.fotmob.com/matches/a-vs-b/123")
            self.assertEqual(resp.status, 200)
            self.assertEqual(seen_auth, ["Bearer stale_token", "Bearer refreshed_token"])

    def test_log_redaction_strips_secrets(self) -> None:
        msg = "Authorization: Bearer super_secret_123 Cookie: sid=abc password=my_pw"
        redacted = redact_text(msg)
        self.assertNotIn("super_secret_123", redacted)
        self.assertNotIn("sid=abc", redacted)
        self.assertNotIn("my_pw", redacted)

        flt = SecretRedactingFilter()
        rec = logging.LogRecord("test", logging.INFO, "", 0, "token=%s", ("secret_xyz",), None)
        flt.filter(rec)
        self.assertIn("[REDACTED]", rec.getMessage())
        self.assertNotIn("secret_xyz", rec.getMessage())


if __name__ == "__main__":
    unittest.main()
