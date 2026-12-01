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


class RequestBudgetExceeded(AccessBlockedError):
    """Raised when a run reaches its HTTP request budget; the run stops like a block (no more requests)."""


class RateLimiter:
    """Keeps an idle gap of min_interval plus uniform jitter between one response and the next request.

    The gap starts when a response finishes (``mark_done``), so a slow answer never shortens the pause before
    the next request. ``slow_down`` doubles the base gap (up to ``max_interval``) for the rest of the run.
    """

    def __init__(
        self,
        min_interval_seconds: float,
        jitter_seconds: float = 0.0,
        max_interval_seconds: float | None = None,
    ) -> None:
        self.min_interval_seconds = max(0.0, min_interval_seconds)
        self.jitter_seconds = max(0.0, jitter_seconds)
        self.max_interval_seconds = max(
            self.min_interval_seconds,
            max_interval_seconds if max_interval_seconds is not None else self.min_interval_seconds,
        )
        self._last_request_monotonic: float | None = None

    def next_gap(self) -> float:
        return self.min_interval_seconds + random.uniform(0.0, self.jitter_seconds)

    def wait_if_needed(self) -> None:
        if self.min_interval_seconds <= 0 or self._last_request_monotonic is None:
            self._last_request_monotonic = time.monotonic()
            return
        elapsed = time.monotonic() - self._last_request_monotonic
        remaining = self.next_gap() - elapsed
        if remaining > 0:
            time.sleep(remaining)
        self._last_request_monotonic = time.monotonic()

    def mark_done(self) -> None:
        """Start the idle gap from the end of the response just received."""
        self._last_request_monotonic = time.monotonic()

    def respect_at_least(self, seconds: float | None) -> None:
        """Raise the base gap to a robots.txt Crawl-delay when that is longer."""
        if seconds and seconds > self.min_interval_seconds:
            self.min_interval_seconds = float(seconds)
            self.max_interval_seconds = max(self.max_interval_seconds, self.min_interval_seconds)

    def slow_down(self) -> None:
        if self.min_interval_seconds <= 0:
            return
        self.min_interval_seconds = min(self.max_interval_seconds, self.min_interval_seconds * 2)


def _header(headers: dict[str, str], name: str) -> str | None:
    for key, value in (headers or {}).items():
        if key.lower() == name.lower():
            return value
    return None


def detect_anti_bot_challenge(body: str, status: int) -> str | None:
    """Detect CAPTCHA or anti-bot challenge responses without attempting bypass."""
    lower = body[:12000].lower()
    for marker in _ANTI_BOT_MARKERS:
        if marker in lower:
            return f"Anti-bot or CAPTCHA marker detected ({marker!r}, HTTP {status})"
    return None


# Never requested, whatever robots.txt says on the day (FotMob disallows both for every user agent).
PRIVATE_PATH_PREFIXES: tuple[str, ...] = ("/api/", "/auth/")


def refuse_private_paths(url: str) -> None:
    """Raise AccessBlockedError for a FotMob ``/api/*`` or ``/auth/*`` URL before any request is made."""
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    path = parsed.path or "/"
    if (host == "fotmob.com" or host.endswith(".fotmob.com")) and (
        path.rstrip("/") in ("/api", "/auth") or path.startswith(PRIVATE_PATH_PREFIXES)
    ):
        raise AccessBlockedError(f"Refusing {parsed.path}: FotMob's /api/* and /auth/* are never requested.")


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
            config.min_request_interval_seconds,
            config.request_jitter_seconds,
            max_interval_seconds=max(config.max_interval_seconds, config.min_request_interval_seconds),
        )
        self._robots_cache: dict[str, urllib.robotparser.RobotFileParser | None] = {}
        self.requests_made = 0

    def _count_request(self, url: str) -> None:
        """Enforce the per-run request budget before any outbound request.

        Every command has a budget of at least one request; only the local backfill (FotMob step 5, Paul's
        decision 3) runs without one (``config.unlimited_requests``), and its requests are still counted.
        """
        if not self.config.unlimited_requests:
            budget = self.config.max_requests_per_run
            if not isinstance(budget, int) or budget < 1:
                raise RequestBudgetExceeded(
                    f"No valid request budget ({budget!r}) before {url}; only the local backfill runs without one."
                )
            if self.requests_made >= budget:
                raise RequestBudgetExceeded(
                    f"Request budget of {budget} for this run reached before {url}; stopping."
                )
        self.requests_made += 1

    def _backoff_seconds(self, attempt: int) -> float:
        """Exponential backoff with full jitter for transient errors."""
        ceiling = self.config.retry_backoff_seconds * (2 ** (attempt - 1))
        return random.uniform(ceiling / 2, ceiling) if ceiling > 0 else 0.0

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
                try:
                    self._rate_limiter.respect_at_least(parser.crawl_delay(self.config.user_agent))
                except Exception:  # pragma: no cover - malformed Crawl-delay is ignored
                    pass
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
        self._count_request(url)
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

        refuse_private_paths(full_url)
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
            started = time.monotonic()
            try:
                resp = self._raw_request(full_url, headers=headers)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                self._rate_limiter.mark_done()
                self._rate_limiter.slow_down()
                if attempt < attempts:
                    sleep_s = self._backoff_seconds(attempt)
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

            self._rate_limiter.mark_done()
            if time.monotonic() - started > self.config.slow_response_seconds:
                logger.warning("Slow response for %s; widening the gap between requests", full_url)
                self._rate_limiter.slow_down()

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
                retry_after = _header(resp.headers, "Retry-After")
                hint = f" Retry-After: {retry_after}." if retry_after else ""
                raise AccessBlockedError(
                    f"Access blocked or rate-limited (HTTP {resp.status}) for {full_url}; "
                    f"stopping without retry/evasion.{hint}"
                )

            if resp.status in (404, 410):
                raise EndpointNotAvailableError(
                    f"Endpoint unavailable (HTTP {resp.status}) for {full_url}."
                )

            if resp.status in (500, 502, 503, 504):
                self._rate_limiter.slow_down()
                if attempt < attempts:
                    sleep_s = self._backoff_seconds(attempt)
                    retry_after = _header(resp.headers, "Retry-After")
                    if retry_after and retry_after.strip().isdigit():
                        sleep_s = max(sleep_s, min(float(retry_after), 60.0))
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
