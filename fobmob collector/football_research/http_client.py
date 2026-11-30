"""Polite, robots-aware HTTP client with non-evasive error handling."""

from __future__ import annotations

import logging
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from typing import Any

from .auth import SessionExpiredError, SessionManager
from .config import CollectorConfig

logger = logging.getLogger("football_research.http")

_ANTI_BOT_MARKERS = (
    "captcha",
    "cf-turnstile",
    "g-recaptcha",
    "hcaptcha",
    "verify you are human",
    "attention required! | cloudflare",
    "access denied",
    "bot protection",
)


class AccessBlockedError(RuntimeError):
    """Raised on 401/403/429, robots.txt disallow, or anti-bot/CAPTCHA gates."""


class EndpointNotAvailableError(RuntimeError):
    """Raised when an endpoint returns 404/410 (e.g. retired or internal route)."""


class TransientRequestError(RuntimeError):
    """Raised when transient network/5xx errors exhaust retries."""


@dataclass
class HttpResponse:
    url: str
    status: int
    headers: dict[str, str]
    text: str


class RateLimiter:
    """Enforces a minimum interval between outbound HTTP requests."""

    def __init__(self, min_interval_seconds: float, jitter_seconds: float = 0.0) -> None:
        self.min_interval_seconds = max(0.0, min_interval_seconds)
        self.jitter_seconds = max(0.0, jitter_seconds)
        self._last_request_monotonic: float | None = None

    def wait_if_needed(self) -> None:
        if self.min_interval_seconds <= 0 or self._last_request_monotonic is None:
            self._last_request_monotonic = time.monotonic()
            return
        elapsed = time.monotonic() - self._last_request_monotonic
        remaining = self.min_interval_seconds + random.uniform(0.0, self.jitter_seconds) - elapsed
        if remaining > 0:
            time.sleep(remaining)
        self._last_request_monotonic = time.monotonic()


def detect_anti_bot_challenge(body: str, status: int) -> str | None:
    """Detect CAPTCHA or anti-bot challenge responses without attempting bypass."""
    lower = body[:12000].lower()
    for marker in _ANTI_BOT_MARKERS:
        if marker in lower:
            return f"Anti-bot or CAPTCHA marker detected ({marker!r}, HTTP {status})"
    return None


class PoliteHttpClient:
    """HTTP client enforcing timeouts, rate limiting, robots.txt, and safe retries."""

    def __init__(
        self,
        config: CollectorConfig,
        session_manager: SessionManager | None = None,
        transport: Any | None = None,
    ) -> None:
        self.config = config
        self.session_manager = session_manager
        self._transport = transport  # Optional callable for unit testing
        self._rate_limiter = RateLimiter(
            config.min_request_interval_seconds, config.request_jitter_seconds
        )
        self._robots_cache: dict[str, urllib.robotparser.RobotFileParser | None] = {}

    def _get_robots_parser(self, base_url: str) -> urllib.robotparser.RobotFileParser | None:
        if base_url in self._robots_cache:
            return self._robots_cache[base_url]
        robots_url = f"{base_url}/robots.txt"
        parser = urllib.robotparser.RobotFileParser()
        parser.set_url(robots_url)
        try:
            resp = self._raw_request(robots_url, headers={"User-Agent": self.config.user_agent})
            if resp.status == 200:
                parser.parse(resp.text.splitlines())
                self._robots_cache[base_url] = parser
                return parser
            raise AccessBlockedError(
                f"Could not verify robots.txt policy for {base_url} (HTTP {resp.status}); "
                "stopping without requesting the target."
            )
        except AccessBlockedError:
            raise
        except Exception as exc:
            raise AccessBlockedError(
                f"Could not verify robots.txt policy for {base_url}; "
                "stopping without requesting the target."
            ) from exc

    def check_robots(self, url: str) -> None:
        """Verify URL is permitted by robots.txt when respect_robots_txt is enabled."""
        if not self.config.respect_robots_txt:
            return
        parsed = urllib.parse.urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return
        if parsed.path == "/robots.txt":
            return
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        parser = self._get_robots_parser(base_url)
        if parser is not None and not parser.can_fetch(self.config.user_agent, url):
            raise AccessBlockedError(
                f"Blocked by robots.txt policy for {parsed.path} "
                f"(user-agent={self.config.user_agent!r}). Stopping without bypass."
            )

    def _raw_request(self, url: str, headers: dict[str, str]) -> HttpResponse:
        if self._transport is not None:
            return self._transport(url, headers, self.config.timeout_seconds)

        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout_seconds) as resp:
                raw_bytes = resp.read()
                text = raw_bytes.decode("utf-8", errors="replace")
                return HttpResponse(
                    url=url,
                    status=getattr(resp, "status", 200),
                    headers={k: v for k, v in resp.headers.items()},
                    text=text,
                )
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
            return HttpResponse(
                url=url,
                status=exc.code,
                headers={k: v for k, v in exc.headers.items()} if exc.headers else {},
                text=body,
            )

    def get(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        extra_headers: dict[str, str] | None = None,
        skip_robots: bool = False,
    ) -> HttpResponse:
        """Fetch URL via GET with robots check, rate limit, and transient-only retries."""
        full_url = url
        if params:
            query = urllib.parse.urlencode(params)
            sep = "&" if "?" in url else "?"
            full_url = f"{url}{sep}{query}"

        if not skip_robots:
            self.check_robots(full_url)

        auth_refreshed = False
        attempts = max(1, self.config.max_retries + 1)

        for attempt in range(1, attempts + 1):
            headers = {
                "User-Agent": self.config.user_agent,
                "Accept": "text/html,application/json,application/xml;q=0.9,*/*;q=0.8",
                **self.config.extra_headers,
                **(extra_headers or {}),
            }
            if self.session_manager is not None:
                headers.update(self.session_manager.get_headers())

            self._rate_limiter.wait_if_needed()
            try:
                resp = self._raw_request(full_url, headers=headers)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                if attempt < attempts:
                    sleep_s = self.config.retry_backoff_seconds * attempt
                    logger.warning(
                        "Transient transport error for %s (%s); retrying in %.1fs (%d/%d)",
                        full_url,
                        exc,
                        sleep_s,
                        attempt,
                        attempts,
                    )
                    time.sleep(sleep_s)
                    continue
                raise TransientRequestError(
                    f"Request failed after {attempts} attempt(s) for {full_url}: {exc}"
                ) from exc

            anti_bot_msg = detect_anti_bot_challenge(resp.text, resp.status)
            if anti_bot_msg:
                raise AccessBlockedError(f"{anti_bot_msg} at {full_url}; stopping without retry.")

            if resp.status == 401:
                if (
                    not auth_refreshed
                    and self.session_manager is not None
                    and self.session_manager.load_session().has_credentials()
                ):
                    auth_refreshed = True
                    try:
                        self.session_manager.handle_expiration()
                        continue
                    except SessionExpiredError:
                        raise
                raise AccessBlockedError(
                    f"Unauthorized (HTTP 401) for {full_url}; stopping without retry."
                )

            if resp.status in (403, 429):
                raise AccessBlockedError(
                    f"Access blocked or rate-limited (HTTP {resp.status}) for {full_url}; "
                    "stopping without retry/evasion."
                )

            if resp.status in (404, 410):
                raise EndpointNotAvailableError(
                    f"Endpoint unavailable (HTTP {resp.status}) for {full_url}."
                )

            if resp.status in (500, 502, 503, 504):
                if attempt < attempts:
                    sleep_s = self.config.retry_backoff_seconds * attempt
                    logger.warning(
                        "Server error HTTP %d for %s; retrying in %.1fs (%d/%d)",
                        resp.status,
                        full_url,
                        sleep_s,
                        attempt,
                        attempts,
                    )
                    time.sleep(sleep_s)
                    continue
                raise TransientRequestError(
                    f"Server returned HTTP {resp.status} after {attempts} attempt(s) for {full_url}"
                )

            if resp.status >= 400:
                raise TransientRequestError(
                    f"Unexpected HTTP {resp.status} for {full_url}"
                )

            return resp

        raise TransientRequestError(f"Failed to fetch {full_url}")
