#!/usr/bin/env python3
"""
football_value_pipeline.py

Keyless football value/probability pipeline for Europe's major leagues.

Data sources:
  - Historical results/odds: Football-Data.co.uk season CSVs
      https://www.football-data.co.uk/mmz4281/{season}/{division}.csv
  - Preferred current fixtures + live market odds: The Odds API v4
      https://api.the-odds-api.com/v4
  - Optional reliable schedule fallback: football-data.org v4
      https://api.football-data.org/v4
  - Last-resort current fixture/odds snapshot: Football-Data.co.uk fixtures.csv

API keys (local CLI reads project .env exclusively; explicit CI mode uses environment):
  - THE_ODDS_API_KEY             primary current fixtures + bookmaker odds
  - THE_ODDS_API_KEY_FALLBACK_1  optional authorized secondary credential
  - THE_ODDS_API_KEY_FALLBACK_2  optional authorized tertiary credential
  - FOOTBALL_DATA_API_KEY        optional schedule fallback for football-data.org

Outputs per fixture:
  - Expected home/away goals
  - 1X2 probabilities and fair decimal odds
  - Full scoreline probability distribution (0..max_goals each side)
  - Over/Under probabilities for 0.5, 1.5, 2.5, 3.5, 4.5 goals
  - If current market odds are available from The Odds API or Football-Data:
      * same-bookmaker de-vigged 1X2 market probabilities
      * best-price model-vs-market probability edge
      * expected value (EV)
      * O/U 2.5 market EV where available

Model:
  - Recency-weighted Dixon-Coles Poisson
  - L2 regularisation
  - Time decay controlled by half_life_days

Install:
    pip install -r football_value_requirements.txt

Examples:
    python football_value_pipeline_v2_standalone.py --leagues EPL
    python football_value_pipeline_v2_standalone.py --leagues EPL LaLiga Bundesliga SerieA Ligue1
    python football_value_pipeline_v2_standalone.py --leagues EPL --seasons-back 4 --lookahead-days 3
    python football_value_pipeline_v2_standalone.py --self-test

Designed as a module too:
    from football_value_pipeline_v2_standalone import FootballValuePipelineV2
    pipeline = FootballValuePipelineV2()
    frames = pipeline.run(["EPL"])
"""

from __future__ import annotations

import argparse
from collections import Counter
import io
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import requests
from rapidfuzz import fuzz, process
from requests.adapters import HTTPAdapter
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import poisson
from urllib3.util.retry import Retry


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# League identities, sources and history windows live in league_registry.
from league_registry import League as LeagueConfig, LEAGUES as _REGISTERED_LEAGUES

LEAGUES: Dict[str, LeagueConfig] = dict(_REGISTERED_LEAGUES)

HISTORICAL_URL = "https://www.football-data.co.uk/mmz4281/{season}/{division}.csv"
FIXTURES_URL = "https://www.football-data.co.uk/fixtures.csv"
THE_ODDS_API_BASE = "https://api.the-odds-api.com/v4"
# Per-event extra request; the main odds request stays h2h,totals,spreads.
EXTRA_EVENT_MARKETS = ("alternate_totals", "alternate_spreads", "draw_no_bet", "double_chance")
FOOTBALL_DATA_ORG_BASE = "https://api.football-data.org/v4"

DEFAULT_TOTAL_LINES = (0.5, 1.5, 2.5, 3.5, 4.5)
PIPELINE_VERSION = "2.9.1"

# Forecast model profiles. Rows without model_version were produced under the
# legacy profile; it stays importable so archived forecasts replay unchanged.
LEGACY_MODEL_VERSION = "dc-blend50-tuned-half-life-v1"
NO_SHOTS_MODEL_VERSION = "dc-blend70-hl480-pinnacle-ou25-anchor-v2"
MODEL_VERSION = "dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2"
# Preserve the experimental identity; archived experimental rows are never production.
SHOT_EXPERIMENT_MODEL_VERSION = "dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-v2"
CUSTOM_MODEL_VERSION = MODEL_VERSION + "+custom"
MODEL_PROFILES = {
    LEGACY_MODEL_VERSION: {"market_weight": 0.50, "half_life_days": None,
                           "half_life_tuning": True, "totals_anchor": False,
                           "shot_features": False},
    NO_SHOTS_MODEL_VERSION: {"market_weight": 0.70, "half_life_days": 480.0,
                    "half_life_tuning": False, "totals_anchor": True,
                    "shot_features": False},
    MODEL_VERSION: {"market_weight": 0.70, "half_life_days": 480.0,
                                    "half_life_tuning": False, "totals_anchor": True,
                                    "shot_features": True},
}
# Keep an independent historical profile after production so identical settings
# resolve to the production identity for new forecasts.
MODEL_PROFILES[SHOT_EXPERIMENT_MODEL_VERSION] = dict(MODEL_PROFILES[MODEL_VERSION])
DEFAULT_MARKET_WEIGHT = MODEL_PROFILES[MODEL_VERSION]["market_weight"]
DEFAULT_HALF_LIFE_DAYS = MODEL_PROFILES[MODEL_VERSION]["half_life_days"]


def model_version_for(*, market_weight, half_life_days, half_life_tuning,
                      totals_anchor, shot_features) -> str:
    """Tag forecasts with the profile they actually ran; never relabel a custom run."""
    settings = {"market_weight": float(market_weight),
                "half_life_days": None if half_life_tuning else float(half_life_days),
                "half_life_tuning": bool(half_life_tuning),
                "totals_anchor": bool(totals_anchor), "shot_features": bool(shot_features)}
    for name, profile in MODEL_PROFILES.items():
        if settings == profile:
            return name
    # Each distinct custom configuration gets its own stable identity.
    digest = hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()[:12]
    return f"{CUSTOM_MODEL_VERSION}-{digest}"


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def current_season_start_year(now: Optional[datetime] = None) -> int:
    """European season start year: Jul-Dec => current year, Jan-Jun => prior year."""
    now = now or datetime.now(timezone.utc)
    return now.year if now.month >= 7 else now.year - 1


def football_data_season_code(start_year: int) -> str:
    """2026 -> '2627'."""
    return f"{start_year % 100:02d}{(start_year + 1) % 100:02d}"


def safe_float(value) -> Optional[float]:
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def validated_completed_scores(frame: pd.DataFrame) -> pd.DataFrame:
    """Never silently round malformed training scores into match outcomes."""
    result = frame.copy()
    for field in ('FTHG', 'FTAG'):
        values = pd.to_numeric(result[field], errors='coerce')
        invalid = (values.isna() | ~np.isfinite(values) | ~values.between(0, 30)
                   | values.mod(1).ne(0)
                   | result[field].map(lambda value: isinstance(value, (bool, np.bool_))))
        if invalid.any():
            raise ValueError('Invalid completed goals: require finite integer scores from 0 to 30')
        result[field] = values.astype(int)
    return result


def fair_odds(probability: float) -> float:
    return math.inf if probability <= 0 else 1.0 / probability


def ev_decimal(probability: float, decimal_odds: Optional[float]) -> Optional[float]:
    """Expected return per 1 unit staked. 0.05 == +5% EV."""
    if decimal_odds is None or decimal_odds <= 1.0:
        return None
    return probability * decimal_odds - 1.0


# Letters NFKD does not decompose: transliterated, not dropped, so "Bodø/Glimt" keys as "bodo glimt" like
# "Bodo/Glimt" (23 Nov 2026; tests/test_team_name_transliteration.py checks that nothing else moves).
TRANSLITERATE = str.maketrans({
    "ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ð": "d", "Ð": "D", "ı": "i", "ħ": "h", "Ħ": "H",
    "ŧ": "t", "Ŧ": "T", "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ß": "ss", "þ": "th", "Þ": "TH",
})


def normalize_team_name(name: str) -> str:
    s = unicodedata.normalize("NFKD", str(name).translate(TRANSLITERATE))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = s.replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    tokens = [
        t for t in re.split(r"\s+", s.strip())
        if t and t not in {
            "fc", "cf", "afc", "ac", "sc", "sv", "club", "de", "football",
            "calcio", "1904", "1899", "04", "05"
        }
    ]
    return " ".join(tokens)


# A small explicit alias layer handles common cross-provider mismatches before fuzzy matching.
TEAM_ALIASES = {
    "manchester united": "Man United",
    "man utd": "Man United",
    "manchester city": "Man City",
    "tottenham hotspur": "Tottenham",
    "spurs": "Tottenham",
    "west ham united": "West Ham",
    "wolverhampton wanderers": "Wolves",
    "newcastle united": "Newcastle",
    "nottingham forest": "Nott'm Forest",
    "brighton and hove albion": "Brighton",
    "leeds united": "Leeds",
    "paris saint germain": "Paris SG",
    "paris saint-germain": "Paris SG",
    "internazionale": "Inter",
    "inter milan": "Inter",
    "ac milan": "Milan",
    "bayern munich": "Bayern Munich",
    "borussia monchengladbach": "M'gladbach",
    "borussia mönchengladbach": "M'gladbach",
    "athletic club": "Ath Bilbao",
    "athletic bilbao": "Ath Bilbao",
    "atletico madrid": "Ath Madrid",
    "atlético madrid": "Ath Madrid",
    "internazionale milano": "Inter",
    "fc internazionale milano": "Inter",
    "bayern munchen": "Bayern Munich",
    "fc bayern munchen": "Bayern Munich",
    "sporting clube portugal": "Sporting CP",
    "sporting lisbon": "Sporting CP",
    "psv eindhoven": "PSV",
    "feyenoord rotterdam": "Feyenoord",
    "slavia praha": "Slavia Prague",
    "sk slavia praha": "Slavia Prague",
    "shakhtar donetsk": "Shakhtar",
    "fc shakhtar donetsk": "Shakhtar",
    "bodo glimt": "Bodo/Glimt",
    "bodoe glimt": "Bodo/Glimt",
    "red bull salzburg": "Salzburg",
    "fc salzburg": "Salzburg",
}


def _active_router(client):
    """The odds client's provider router when the switch is on (odds_provider.py), else None."""
    from odds_provider import active_router
    return active_router(client)


def canonical_team_key(name: str) -> str:
    """Stable cross-provider key used only for strict fixture/odds matching."""
    normalized = normalize_team_name(name)
    alias = TEAM_ALIASES.get(normalized)
    return normalize_team_name(alias if alias else name)


def validated_match_history(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate completed rows before they can acquire model training weight."""
    result = validated_completed_scores(frame)
    dates = pd.to_datetime(result['Date'], errors='coerce', utc=True)
    if dates.isna().any():
        raise ValueError('Invalid completed match date')
    result['Date'] = dates.dt.tz_localize(None)
    for side in ('HomeTeam', 'AwayTeam'):
        if result[side].map(lambda x: not isinstance(x, str) or not canonical_team_key(x)).any():
            raise ValueError('Invalid completed team identity')
        result[side] = result[side].str.strip()
    keys = pd.DataFrame({'Date': result['Date'],
        'home': result['HomeTeam'].map(canonical_team_key),
        'away': result['AwayTeam'].map(canonical_team_key)})
    if keys['home'].eq(keys['away']).any():
        raise ValueError('Same team on both sides of completed fixture')
    if keys.duplicated().any():
        raise ValueError('duplicate completed training fixture')
    return result


# ---------------------------------------------------------------------------
# HTTP + cache
# ---------------------------------------------------------------------------

class CachedHttpClient:
    def __init__(self, cache_dir: str | Path = ".football_cache", timeout: int = 20):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout

        retry = Retry(
            total=4,
            connect=4,
            read=4,
            status=4,
            backoff_factor=0.6,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            raise_on_status=False,
        )
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "football-value-pipeline/2.0 (+research; public-data-client)"
        })
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))

    def get_bytes(
        self,
        url: str,
        cache_name: str,
        ttl: timedelta,
        force_refresh: bool = False,
        params: Optional[Mapping[str, object]] = None,
        headers: Optional[Mapping[str, str]] = None,
        allow_stale: bool = True,
        validator=None,
        stamped: bool = False,
        request_key: Optional[Mapping[str, object]] = None,
    ) -> bytes:
        """GET bytes with TTL caching. Secrets in params are never written to cache names/logs.

        stamped=True (JSON only) stores the fetch time and request_key inside the
        cached file and judges freshness from them alone. File mtimes are reset
        by git checkout, so they cannot prove when a response was fetched.
        """
        path = self.cache_dir / cache_name

        if path.exists() and not force_refresh:
            if stamped:
                content = self._fresh_stamped_payload(path, ttl, request_key)
            else:
                age = datetime.now(timezone.utc).timestamp() - path.stat().st_mtime
                content = path.read_bytes() if age <= ttl.total_seconds() else None
            if content is not None:
                if validator is not None:
                    validator(content)
                return content

        # Odds clients can stop live calls after confirmed terminal quota
        # exhaustion while still accepting an otherwise valid fresh cache hit.
        guard = getattr(self, '_request_guard', None)
        if guard is not None:
            guard()
        try:
            r = self.session.get(
                url,
                params=dict(params or {}),
                headers=dict(headers or {}),
                timeout=self.timeout,
            )
            # Odds clients read numeric usage headers here, on success and error.
            hook = getattr(self, '_response_hook', None)
            if hook is not None:
                try:
                    hook(url, r)
                except Exception:
                    pass  # Usage recording never affects a download.
            r.raise_for_status()
            content = r.content
            if len(content) < 2:
                raise RuntimeError(f"Suspiciously small response from {url}")
            if validator is not None:
                validator(content)
            stored = content
            if stamped:
                stored = json.dumps({
                    "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
                    "request": None if request_key is None else dict(request_key),
                    "payload": json.loads(content.decode("utf-8-sig")),
                }).encode("utf-8")
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(stored)
            try:
                os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
            return content
        except Exception:
            if allow_stale and path.exists():
                warnings.warn(
                    f"Live download failed for {url}; using stale cache {path}",
                    RuntimeWarning,
                )
                content = path.read_bytes()
                if stamped:
                    content = self._stamped_payload(content) or content
                if validator is not None:
                    validator(content)
                return content
            raise

    @staticmethod
    def _stamped_payload(content: bytes) -> Optional[bytes]:
        try:
            stored = json.loads(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(stored, dict) or "payload" not in stored:
            return None
        return json.dumps(stored["payload"]).encode("utf-8")

    @staticmethod
    def _fresh_stamped_payload(
        path: Path, ttl: timedelta, request_key: Optional[Mapping[str, object]]
    ) -> Optional[bytes]:
        """Cached payload only if its recorded fetch time and request match; else None."""
        try:
            stored = json.loads(path.read_bytes().decode("utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(stored, dict) or "payload" not in stored:
            return None
        fetched = pd.to_datetime(stored.get("fetched_at_utc"), utc=True, errors="coerce")
        if not isinstance(fetched, pd.Timestamp) or pd.isna(fetched):
            return None
        age = (pd.Timestamp.now(tz="UTC") - fetched).total_seconds()
        # A fetch time in the future is not evidence of freshness.
        if not -300 <= age <= ttl.total_seconds():
            return None
        expected = None if request_key is None else dict(request_key)
        if stored.get("request") != expected:
            return None
        return json.dumps(stored["payload"]).encode("utf-8")

    def get_json(
        self,
        url: str,
        cache_name: str,
        ttl: timedelta,
        force_refresh: bool = False,
        params: Optional[Mapping[str, object]] = None,
        headers: Optional[Mapping[str, str]] = None,
        allow_stale: bool = True,
        stamped: bool = False,
        request_key: Optional[Mapping[str, object]] = None,
    ):
        content = self.get_bytes(
            url=url,
            cache_name=cache_name,
            ttl=ttl,
            force_refresh=force_refresh,
            params=params,
            headers=headers,
            allow_stale=allow_stale,
            stamped=stamped,
            request_key=request_key,
        )
        try:
            return json.loads(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Invalid JSON response from {url}") from exc


def read_csv_bytes(content: bytes) -> pd.DataFrame:
    """Football-Data files occasionally vary in encoding."""
    last_error = None
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(
                io.BytesIO(content),
                encoding=encoding,
                on_bad_lines="error",
                low_memory=False,
            )
        except Exception as exc:
            last_error = exc
    raise last_error  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Football-Data.co.uk ingestion
# ---------------------------------------------------------------------------

class FootballDataUK:
    def __init__(
        self,
        cache_dir: str | Path = ".football_cache",
        force_refresh: bool = False,
        allow_training_download: bool = True,
    ):
        self.http = CachedHttpClient(cache_dir=cache_dir)
        self.force_refresh = force_refresh
        self.allow_training_download = allow_training_download
        self._current_refresh_attempts = set()
        # The fixture snapshot is committed with the cache and git checkout resets its mtime, so the first read in
        # a process always downloads it; after that the mtime was set by this process and the TTL is honest.
        self._fixtures_refreshed = False

    def season(
        self,
        league: LeagueConfig,
        start_year: int,
        current_start_year: int,
    ) -> pd.DataFrame:
        season_code = football_data_season_code(start_year)
        url = HISTORICAL_URL.format(
            season=season_code,
            division=league.football_data_div,
        )
        # Current season changes frequently; older seasons effectively do not.
        ttl = timedelta(hours=4) if start_year == current_start_year else timedelta(days=30)
        cache_name = f"{season_code}_{league.football_data_div}.csv"
        def validate(content):
            from refresh_training_data import inspect_csv
            clock = datetime.now(timezone.utc)
            new = inspect_csv(content, league.football_data_div, start_year, clock)
            path = self.http.cache_dir / cache_name
            if path.exists() and path.read_bytes() != content:
                old = inspect_csv(path.read_bytes(), league.football_data_div, start_year, clock)
                if not set(old).issubset(new):
                    raise ValueError('Refusing removed completed training fixtures')
        current = start_year == current_start_year
        # A git checkout resets mtimes. Attempt a live refresh once per current
        # season/provider instance rather than treating git pull as a download.
        refresh_current = current and cache_name not in self._current_refresh_attempts
        if current:
            self._current_refresh_attempts.add(cache_name)
        cache_path = self.http.cache_dir / cache_name
        if self.allow_training_download:
            content = self.http.get_bytes(
                url,
                cache_name,
                ttl=ttl,
                force_refresh=self.force_refresh or refresh_current,
                validator=validate,
            )
        else:
            if not cache_path.exists():
                raise FileNotFoundError(
                    f"Training CSV is missing locally: {cache_path}. "
                    "Run refresh_training_data.py/GitHub Actions first."
                )
            content = cache_path.read_bytes()
            validate(content)
        df = read_csv_bytes(content).copy()
        df["Season"] = season_code
        return df

    def history(
        self,
        league: LeagueConfig,
        seasons_back: int = 3,
        now: Optional[datetime] = None,
    ) -> pd.DataFrame:
        now = now or datetime.now(timezone.utc)
        current_start = current_season_start_year(now)
        frames = []

        for start_year in range(current_start - seasons_back + 1, current_start + 1):
            try:
                frames.append(self.season(league, start_year, current_start))
            except Exception as exc:
                warnings.warn(
                    f"Skipping {league.name} {start_year}/{start_year + 1}: {exc}",
                    RuntimeWarning,
                )

        if not frames:
            raise RuntimeError(f"No history downloaded for {league.name}")

        df = pd.concat(frames, ignore_index=True, sort=False)

        required = {"Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"}
        missing = required.difference(df.columns)
        if missing:
            raise ValueError(f"{league.name}: historical data missing columns {sorted(missing)}")

        df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        # Only rows with neither score are schedules. A malformed or one-sided
        # completed score must not disappear through numeric coercion/dropna.
        df = df.loc[~(df['FTHG'].isna() & df['FTAG'].isna())].copy()
        df = validated_match_history(df)
        # Football-Data rows carry a reliable date but no result-availability time, so a result dated
        # on the as-of day may not have existed yet at that clock: keep only days strictly before it.
        cutoff_day = pd.Timestamp(pd.Timestamp(now).tz_convert("UTC").date() if pd.Timestamp(now).tzinfo
                                  else pd.Timestamp(now).date())
        df = df[df["Date"] < cutoff_day]
        df = df.sort_values("Date").reset_index(drop=True)
        return df

    def fixtures(
        self,
        league: LeagueConfig,
        lookahead_days: int = 3,
        now: Optional[datetime] = None,
    ) -> pd.DataFrame:
        """
        Read the current Football-Data.co.uk fixture snapshot.

        This is a last-resort current source. Unlike older versions, this method
        deliberately does NOT fall back to FixtureDownload because a stale or
        incorrect schedule is worse than returning no fixtures.

        The file gives kickoffs in UK time for every league (24 Dec 2026: read
        so, 1,432 of this season's 1,437 results have a FotMob kickoff at that
        minute). A match without a time is left out: a forecast without a
        kickoff would stop the run for every league.
        """
        now = now or datetime.now(timezone.utc)

        try:
            refresh = self.force_refresh or not self._fixtures_refreshed
            self._fixtures_refreshed = True  # one attempt per process, whatever its outcome
            content = self.http.get_bytes(
                FIXTURES_URL,
                "fixtures.csv",
                ttl=timedelta(minutes=30),
                force_refresh=refresh,
                allow_stale=False,
            )

            head = content[:256].lstrip().lower()
            if head.startswith(b"<html") or head.startswith(b"<!doctype html"):
                raise RuntimeError("Football-Data fixtures endpoint returned HTML, not CSV")

            df = read_csv_bytes(content)
            required = {"Div", "Date", "HomeTeam", "AwayTeam"}
            missing = required.difference(df.columns)
            if missing:
                raise ValueError(
                    f"Football-Data fixtures.csv missing columns {sorted(missing)}"
                )

            df = df[df["Div"].astype(str) == league.football_data_div].copy()
            if df.empty:
                return pd.DataFrame()

            df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
            df = df.dropna(subset=["Date", "HomeTeam", "AwayTeam"])

            today = pd.Timestamp(now.date())
            last = today + pd.Timedelta(days=lookahead_days)
            df = df[(df["Date"] >= today) & (df["Date"] <= last)].copy()
            if df.empty:
                return pd.DataFrame()

            clock = df["Time"].astype(str).str.strip() if "Time" in df else pd.Series("", index=df.index)
            local = pd.to_datetime(df["Date"].dt.strftime("%Y-%m-%d") + " " + clock, format="%Y-%m-%d %H:%M", errors="coerce")
            kickoff = local.dt.tz_localize("Europe/London", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
            if kickoff.isna().any():
                left_out = df.loc[kickoff.isna()]
                warnings.warn(
                    f"[{league.key}] Football-Data.co.uk gives no kickoff time for "
                    + "; ".join(f"{h} v {a}" for h, a in zip(left_out["HomeTeam"], left_out["AwayTeam"]))
                    + ": left out", RuntimeWarning)
                df, kickoff = df.loc[kickoff.notna()].copy(), kickoff.dropna()
                if df.empty:
                    return pd.DataFrame()

            df["fixture_source"] = "Football-Data.co.uk"
            df["fixture_id"] = [
                f"fdco:{league.key}:{d.date()}:{canonical_team_key(h)}:{canonical_team_key(a)}"
                for d, h, a in zip(df["Date"], df["HomeTeam"], df["AwayTeam"])
            ]
            df["kickoff_utc"] = [when.isoformat() for when in kickoff]
            return df.sort_values(["Date", "HomeTeam"]).reset_index(drop=True)

        except Exception as exc:
            warnings.warn(
                f"Football-Data.co.uk current fixture lookup failed for "
                f"{league.name}: {exc}",
                RuntimeWarning,
            )
            return pd.DataFrame()


# ---------------------------------------------------------------------------
# Reliable current fixtures + dedicated live odds
# ---------------------------------------------------------------------------

class TheOddsAPI:
    """Current event schedule and market-odds client for The Odds API v4.

    Optional credential redundancy is for provider-authorized usage only.
    It does not imply permission to pool multiple accounts' free quotas.
    """

    KEY_ENV_NAMES = (
        "THE_ODDS_API_KEY",
        "THE_ODDS_API_KEY_FALLBACK_1",
        "THE_ODDS_API_KEY_FALLBACK_2",
    )

    def __init__(
        self,
        api_key: str,
        cache_dir: str | Path = ".football_cache",
        force_refresh: bool = False,
        regions: str = "eu",
    ):
        if not api_key:
            raise ValueError("The Odds API key is required")
        self.api_key = api_key
        self.http = CachedHttpClient(cache_dir=cache_dir)
        self.force_refresh = force_refresh
        self.regions = regions
        self.credit_exhaustion = None
        # Per-call credit headers by key slot (never key values or URLs).
        from odds_api_usage import UsageLedger
        self.usage = UsageLedger()
        self._active_slot = None
        self.http._response_hook = self._record_usage
        # Odds providers (odds_provider_config.json): None while the switch is off, so every request below
        # goes to The Odds API exactly as before.
        from odds_provider import router_for
        self.router = None
        router_for(self, repo=Path(__file__).resolve().parent)

        # The generic historical-data client retries 429 automatically.
        # Do not do that for this Odds API instance: quota/rate-limit
        # failures must be passed promptly to the credential failover.
        retry = Retry(
            total=4,
            connect=4,
            read=4,
            status=4,
            backoff_factor=0.6,
            status_forcelist=(500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            raise_on_status=False,
        )
        self.http.session.mount(
            THE_ODDS_API_BASE + "/",
            HTTPAdapter(max_retries=retry),
        )

    def _record_usage(self, url: str, response) -> None:
        if self._active_slot is not None:
            self.usage.record(self._active_slot, url, response.status_code, response.headers)

    def _configured_keys(self) -> List[Tuple[str, str]]:
        """Read secrets at REQUEST time; don't freeze fallback env at startup."""
        result: List[Tuple[str, str]] = []
        seen = set()
        explicit_in_fallback = {
            os.getenv(name, "").strip()
            for name in self.KEY_ENV_NAMES[1:]
        }
        for name in self.KEY_ENV_NAMES:
            value = os.getenv(name, "").strip()
            # Preserve an explicitly passed legacy key, but if the
            # constructor got its default from FALLBACK_1/2, keep the
            # *correct* fallback label instead of calling it primary.
            if (
                name == "THE_ODDS_API_KEY" and not value
                and self.api_key not in explicit_in_fallback
            ):
                value = self.api_key
            if value and value not in seen:
                seen.add(value)
                result.append((name, value))
        return result

    @staticmethod
    def _is_quota_http_error(exc: requests.HTTPError) -> bool:
        response = exc.response
        if response is None:
            return False
        if response.status_code == 429:
            return True
        if response.status_code not in (401, 403):
            return False
        # 401/403 often means INVALID_KEY or DEACTIVATED_KEY; do not
        # silently disguise a bad credential as monthly credit depletion.
        try:
            payload = response.json()
            if isinstance(payload, dict):
                code = str(payload.get("error_code") or "").upper()
                if code == "OUT_OF_USAGE_CREDITS":
                    return True
                # Tolerate providers that expose a text error instead of
                # the canonical error_code, but only for this exact token.
                if "OUT_OF_USAGE_CREDITS" in str(payload.get("message") or "").upper():
                    return True
        except ValueError:
            pass
        return "OUT_OF_USAGE_CREDITS" in response.text.upper()

    def _provider_request(self, kind: str, league: LeagueConfig, **fields) -> Dict[str, object]:
        """The provider_request argument for _get_json when the provider switch is on; nothing when it is off."""
        from odds_provider import ProviderRequest, active_router
        if active_router(self) is None:
            return {}
        return {'provider_request': ProviderRequest(kind, league.key, league.odds_api_sport_key, **fields)}

    def _get_json(self, url: str, cache_name: str, provider_request=None, **kwargs):
        """One cached request; on confirmed quota/rate limits, try next key.

        With the provider switch on (self.router) and a provider_request, the request goes through the providers
        in order (odds_provider.py); The Odds API, below, answers only when every other provider failed.

        Do not log secrets or error URLs (which include apiKey). A cache
        hit makes no live request. Non-quota HTTP or network errors fail
        immediately without consuming other credentials.
        """
        from odds_provider import active_router
        router = active_router(self)
        if router is not None and provider_request is not None:
            return self._via_router(router, provider_request, url, cache_name, kwargs)
        keys = self._configured_keys()
        if not keys:
            raise RuntimeError(
                "The Odds API is not configured: set THE_ODDS_API_KEY "
                "or an authorized fallback key."
            )
        original = dict(kwargs.pop("params", {}) or {})
        original.pop("apiKey", None)
        # Odds caches are committed by hand and their mtimes reset on checkout;
        # freshness comes only from the fetch time stored in the payload.
        kwargs["stamped"] = True
        # Normal pipeline uses allow_stale=False for current odds;
        # never turn a quota error into a fabricated or stale live price.
        from odds_provider_health import OddsProviderError, http_details
        failures = []
        for name, key in keys:
            self._active_slot = name
            try:
                return self.http.get_json(
                    url,
                    cache_name,
                    params={**original, "apiKey": key},
                    **kwargs,
                )
            except requests.HTTPError as exc:
                details = http_details(exc, name) if exc.response is not None else {"credential": name}
                if self._is_quota_http_error(exc):
                    failures.append(details)
                    code = exc.response.status_code if exc.response is not None else "?"
                    warnings.warn(
                        f"The Odds API {name} returned HTTP {code} "
                        "(quota/rate-limit); trying the next configured key.",
                        RuntimeWarning,
                    )
                    continue
                status = (
                    exc.response.status_code
                    if exc.response is not None else "unknown"
                )
                raise OddsProviderError(
                    f"The Odds API returned HTTP {status} using {name}; "
                    "not a confirmed quota/rate-limit error.",
                    "HTTP_ERROR", failures + [details]
                ) from None
            except requests.RequestException:
                raise RuntimeError(
                    f"The Odds API network request failed using {name}; "
                    "other keys were not attempted."
                ) from None
        error = OddsProviderError(
            "The Odds API: all configured keys returned quota/rate-limit "
            "errors. No bookmaker odds were retrieved.",
            "CREDITS_EXHAUSTED" if failures and all(
                item.get("error_code") == "OUT_OF_USAGE_CREDITS" for item in failures
            ) else "RATE_LIMITED", failures
        )
        if error.category == "CREDITS_EXHAUSTED":
            self.usage.exhausted = True
            blocked_day = datetime.now(timezone.utc).date()
            self.credit_exhaustion = {'state': error.category,
                'attempts': failures, 'blocked_utc_day': blocked_day.isoformat()}
            def stop_exhausted_requests():
                if (self._configured_keys() == keys and
                        datetime.now(timezone.utc).date() == blocked_day):
                    raise error from None
                # A changed credential set or UTC quota-reset boundary allows
                # a new attempt. No persistent lockout across prediction runs.
                self.http._request_guard = None
                self.credit_exhaustion = None
            self.http._request_guard = stop_exhausted_requests
        raise error from None

    def _via_router(self, router, request, url: str, cache_name: str, kwargs: Mapping[str, object]):
        """Ask the providers; the Odds API call keeps its own URL, cache and key failover."""
        def odds_api(event_id=None):
            if event_id is None:
                return self._get_json(url, cache_name, **kwargs)
            old = f"/events/{request.event_id}/"
            return self._get_json(url.replace(old, f"/events/{event_id}/"),
                                  cache_name.replace(str(request.event_id), str(event_id)), **kwargs)

        def odds_api_events():
            # The Odds API's own id for an event another provider scheduled: its events list costs no credits.
            start = end = None
            if request.identity and request.identity.get('kickoff_utc'):
                kick = pd.Timestamp(request.identity['kickoff_utc'])
                kick = kick.tz_localize('UTC') if kick.tzinfo is None else kick.tz_convert('UTC')
                start = (kick - pd.Timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
                end = (kick + pd.Timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
            params = {"dateFormat": "iso", **({"commenceTimeFrom": start, "commenceTimeTo": end} if start else {})}
            return self._get_json(f"{THE_ODDS_API_BASE}/sports/{request.sport_key}/events",
                                  f"oddsapi_events_lookup_{request.league_key}.json", ttl=timedelta(minutes=10),
                                  force_refresh=True, params=params, allow_stale=False,
                                  request_key={"commenceTimeFrom": start, "commenceTimeTo": end})
        return router.fetch(request, odds_api, odds_api_events)

    def served_by(self) -> Optional[str]:
        """The provider that answered the latest routed request (None while the switch is off)."""
        from odds_provider import active_router
        router = active_router(self)
        return None if router is None else router.current

    @staticmethod
    def _window(now: datetime, lookahead_days: int) -> Tuple[str, str]:
        start = now.astimezone(timezone.utc)
        end = start + timedelta(days=lookahead_days)
        return (
            start.isoformat(timespec="seconds").replace("+00:00", "Z"),
            end.isoformat(timespec="seconds").replace("+00:00", "Z"),
        )

    def events(
        self,
        league: LeagueConfig,
        lookahead_days: int,
        now: datetime,
    ) -> pd.DataFrame:
        start, end = self._window(now, lookahead_days)
        url = f"{THE_ODDS_API_BASE}/sports/{league.odds_api_sport_key}/events"
        payload = self._get_json(
            url,
            f"oddsapi_events_{league.key}.json",
            ttl=timedelta(minutes=10),
            force_refresh=self.force_refresh,
            params={
                "apiKey": self.api_key,
                "dateFormat": "iso",
                "commenceTimeFrom": start,
                "commenceTimeTo": end,
            },
            allow_stale=False,
            # A schedule fetched for another window is a different response.
            request_key={"commenceTimeFrom": start, "commenceTimeTo": end},
            **self._provider_request("events", league, window=(start, end)),
        )
        provider = self.served_by()
        if not isinstance(payload, list):
            raise RuntimeError("The Odds API events response was not a list")

        rows: List[Dict[str, object]] = []
        for event in payload:
            if not isinstance(event, dict):
                continue
            event_id = event.get("id")
            home = event.get("home_team")
            away = event.get("away_team")
            raw_dt = event.get("commence_time")
            if not event_id or not home or not away or not raw_dt:
                continue
            dt = pd.to_datetime(raw_dt, utc=True, errors="coerce")
            if pd.isna(dt):
                continue
            rows.append({
                "Div": league.football_data_div,
                "Date": dt.tz_convert(None),
                "HomeTeam": str(home),
                "AwayTeam": str(away),
                "fixture_source": "The Odds API",
                "fixture_id": str(event_id),
                "kickoff_utc": dt.isoformat(),
                # Which odds provider supplied the schedule (switch on only).
                **({"odds_schedule_provider": provider} if provider else {}),
            })

        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        return (
            df.drop_duplicates(subset=["fixture_id"])
            .sort_values(["Date", "HomeTeam"])
            .reset_index(drop=True)
        )

    @staticmethod
    def _market(bookmaker: Mapping[str, object], key: str) -> Optional[Mapping[str, object]]:
        markets = bookmaker.get("markets")
        if not isinstance(markets, list):
            return None
        for market in markets:
            if isinstance(market, dict) and market.get("key") == key:
                return market
        return None

    @staticmethod
    def _last_update(bookmaker: Mapping[str, object], market: Mapping[str, object]) -> str:
        value = market.get("last_update") or bookmaker.get("last_update") or ""
        return str(value)

    @staticmethod
    def _coherent_overround(prices: Sequence[float], low: float = 0.98,
                            high: float = 1.20) -> bool:
        """Reject crossed, placeholder, incomplete or pathological bookmaker books.

        Margin bounds are data-quality guardrails, not confidence calibration.
        Do not blend against extreme outlier quotes merely because their
        last_update is the newest.
        """
        if not prices or any(
            not math.isfinite(float(price)) or float(price) <= 1.0
            for price in prices
        ):
            return False
        margin = sum(1.0 / float(price) for price in prices)
        return low <= margin <= high

    @staticmethod
    def _goal_quote_fields(
        market: str, available: Sequence[Tuple[str, str, float, float]], *, as_of=None
    ) -> Dict[str, object]:
        """Keep each bookmaker's newest complete pair, with atomic provenance."""
        from quote_freshness import quote_is_fresh, quote_utc
        from quote_policy import usable_bookmaker, bookmaker_priority
        newest = {}
        for updated, name, price, opposite in available:
            if (quote_utc(updated) is None
                    or (as_of is not None and not quote_is_fresh(updated, as_of))
                    or not TheOddsAPI._coherent_overround([price, opposite])):
                continue
            identity = name.strip().casefold()
            previous = newest.get(identity)
            if previous is None or quote_utc(updated) > quote_utc(previous[0]):
                newest[identity] = (updated, name, price, opposite)
        if not newest:
            return {}
        available = list(newest.values())
        ref = max(available, key=lambda x: quote_utc(x[0]))
        usable = [x for x in available if usable_bookmaker(x[1])]
        best = max(usable, key=lambda x: (bookmaker_priority(x[1]), x[2])) if usable else (None, None, None, None)
        fair = devig([ref[2], ref[3]], method="power")
        return {
            f"market_p_{market}": fair[0],
            f"market_{market}_odds": best[2],
            f"best_{market}_bookmaker": best[1],
            f"market_best_{market}_last_update_utc": best[0],
            f"market_reference_{market}_odds": ref[2],
            f"market_reference_{market}_opposite_odds": ref[3],
            f"market_reference_{market}_last_update_utc": ref[0],
            f"market_{market}_bookmakers": len(usable),
        }

    @staticmethod
    def _reference_quote(quotes, pinnacle_titles, clock):
        """De-vig reference among complete (and, live, already fresh) books:
        Pinnacle when it quotes, otherwise the lowest overround. Ties go to the
        newest update, then the name, so the choice is deterministic. Recency
        alone never selects the reference."""
        from quote_freshness import quote_utc
        if not quotes:
            return None
        candidates = [q for q in quotes if q[1] in pinnacle_titles] or list(quotes)
        overround = lambda q: round(sum(1.0 / float(p) for p in q[2:]), 12)
        lowest = min(overround(q) for q in candidates)
        tied = [q for q in candidates if overround(q) == lowest]
        newest = (lambda q: quote_utc(q[0])) if clock is not None else (lambda q: str(q[0]))
        return max(tied, key=lambda q: (newest(q), q[1]))

    @staticmethod
    def flatten_odds_event(event: Mapping[str, object], *, as_of=None) -> Dict[str, object]:
        """Flatten complete books; live callers filter timing before ranking.

        Omitting as_of retains structural parsing for historical fixtures/tests.
        """
        from quote_freshness import quote_clock, quote_is_fresh, quote_utc
        from asian_handicap import parse_quotes as parse_handicap_quotes
        from price_edge_shortlist import capture_quotes as capture_price_edge
        clock = quote_clock(as_of) if as_of is not None else None
        event_id = str(event.get("id") or "")
        home = str(event.get("home_team") or "")
        away = str(event.get("away_team") or "")
        commence = str(event.get("commence_time") or "")

        best_h = best_d = best_a = best_o = best_u = (None, None, None)
        complete_h2h: List[Tuple[str, str, float, float, float]] = []
        complete_ou: List[Tuple[str, str, float, float]] = []
        main_over15 = []
        all_updates: List[str] = []
        pinnacle_totals = None
        pinnacle_lines = None
        pinnacle_titles = set()

        def update_best(
            current,
            price: Optional[float],
            bookmaker_name: str,
            updated: str,
        ):
            from quote_policy import usable_bookmaker, bookmaker_priority
            if price is None or price <= 1.0 or not usable_bookmaker(bookmaker_name):
                return current
            if current[0] is None or (bookmaker_priority(bookmaker_name), price) > (bookmaker_priority(current[1]), float(current[0])):
                return (price, bookmaker_name, updated)
            return current

        bookmakers = event.get("bookmakers")
        if not isinstance(bookmakers, list):
            bookmakers = []

        home_key = canonical_team_key(home)
        away_key = canonical_team_key(away)

        for bookmaker in bookmakers:
            if not isinstance(bookmaker, dict):
                continue
            book_name = str(bookmaker.get("title") or bookmaker.get("key") or "unknown")
            if str(bookmaker.get("key", "")).lower() == "pinnacle":
                pinnacle_titles.add(book_name)

            h2h = TheOddsAPI._market(bookmaker, "h2h")
            if h2h and clock is not None and not quote_is_fresh(TheOddsAPI._last_update(bookmaker, h2h), clock):
                h2h = None
            if h2h:
                # Timestamp each bookmaker's selected 1X2 quote, not the
                # unrelated latest totals/other-bookmaker update.
                prices: Dict[str, float] = {}
                duplicate = False
                outcomes = h2h.get("outcomes")
                if isinstance(outcomes, list):
                    for outcome in outcomes:
                        if not isinstance(outcome, dict):
                            continue
                        name = str(outcome.get("name") or "")
                        price = safe_float(outcome.get("price"))
                        if price is None or price <= 1.0:
                            continue
                        key = canonical_team_key(name)
                        if key == home_key:
                            duplicate |= 'home' in prices
                            prices["home"] = price
                        elif key == away_key:
                            duplicate |= 'away' in prices
                            prices["away"] = price
                        elif name.strip().lower() == "draw":
                            duplicate |= 'draw' in prices
                            prices["draw"] = price
                if (
                    not duplicate and all(k in prices for k in ("home", "draw", "away"))
                    and TheOddsAPI._coherent_overround(
                        [prices["home"], prices["draw"], prices["away"]]
                    )
                ):
                    updated = TheOddsAPI._last_update(bookmaker, h2h)
                    best_h = update_best(best_h, prices["home"], book_name, updated)
                    best_d = update_best(best_d, prices["draw"], book_name, updated)
                    best_a = update_best(best_a, prices["away"], book_name, updated)
                    complete_h2h.append((
                        updated, book_name, prices["home"], prices["draw"], prices["away"]
                    ))
                    if updated:
                        all_updates.append(updated)

            totals = TheOddsAPI._market(bookmaker, "totals")
            if totals and str(bookmaker.get("key", "")).lower() == "pinnacle":
                # Which main line Pinnacle quoted (fresh or not) explains a missing anchor.
                outcomes = totals.get("outcomes")
                pinnacle_lines = {
                    "lines": sorted({p for o in (outcomes if isinstance(outcomes, list) else [])
                                     if isinstance(o, dict) and (p := safe_float(o.get("point"))) is not None}),
                    "updated_at_utc": TheOddsAPI._last_update(bookmaker, totals)}
            if totals and clock is not None and not quote_is_fresh(TheOddsAPI._last_update(bookmaker, totals), clock):
                totals = None
            if totals:
                # A bookmaker may publish 1.5 as its main line, omitting it
                # from alternate_totals. Keep only an exact, complete pair.
                pair = {}
                duplicate = False
                outcomes = totals.get("outcomes")
                for outcome in outcomes if isinstance(outcomes, list) else []:
                    if not isinstance(outcome, dict) or safe_float(outcome.get("point")) != 1.5:
                        continue
                    side = str(outcome.get("name") or "").strip().lower()
                    if side not in ("over", "under"):
                        continue
                    duplicate |= side in pair
                    pair[side] = _valid_price(outcome.get("price"))
                if (not duplicate and set(pair) == {"over", "under"}
                        and all(v is not None for v in pair.values())
                        and TheOddsAPI._coherent_overround(list(pair.values()))):
                    main_over15.append((
                        TheOddsAPI._last_update(bookmaker, totals), book_name,
                        pair["over"], pair["under"]))
                prices: Dict[str, float] = {}
                duplicate = False
                outcomes = totals.get("outcomes")
                if isinstance(outcomes, list):
                    for outcome in outcomes:
                        if not isinstance(outcome, dict):
                            continue
                        point = safe_float(outcome.get("point"))
                        if point is None or abs(point - 2.5) > 1e-9:
                            continue
                        name = str(outcome.get("name") or "").strip().lower()
                        price = safe_float(outcome.get("price"))
                        if price is None or price <= 1.0:
                            continue
                        if name == "over":
                            duplicate |= 'over' in prices
                            prices["over"] = price
                        elif name == "under":
                            duplicate |= 'under' in prices
                            prices["under"] = price
                if (
                    not duplicate and all(k in prices for k in ("over", "under"))
                    and TheOddsAPI._coherent_overround(
                        [prices["over"], prices["under"]]
                    )
                ):
                    updated = TheOddsAPI._last_update(bookmaker, totals)
                    best_o = update_best(best_o, prices["over"], book_name, updated)
                    best_u = update_best(best_u, prices["under"], book_name, updated)
                    complete_ou.append((updated, book_name, prices["over"], prices["under"]))
                    if str(bookmaker.get("key", "")).lower() == "pinnacle":
                        pinnacle_totals = {"updated_at_utc": updated, "over": prices["over"], "under": prices["under"], "bookmaker": "pinnacle", "event_id": event_id, "kickoff_utc": commence, "home_team": home, "away_team": away}
                    if updated:
                        all_updates.append(updated)

        from quote_policy import usable_bookmaker, bookmaker_priority
        ref_h2h = TheOddsAPI._reference_quote(complete_h2h, pinnacle_titles, clock)
        ref_ou = TheOddsAPI._reference_quote(complete_ou, pinnacle_titles, clock)

        return {
            "fixture_id": event_id,
            "_odds_home_team": home,
            "_odds_away_team": away,
            "_odds_commence_time": commence,
            "odds_source": "The Odds API",
            "odds_last_update_utc": max(all_updates, key=quote_utc if clock is not None else str) if all_updates else None,
            "odds_h2h_last_update_utc": None if ref_h2h is None else ref_h2h[0],
            "odds_ou25_last_update_utc": None if ref_ou is None else ref_ou[0],
            "odds_bookmakers_1x2": len({x[1] for x in complete_h2h if usable_bookmaker(x[1])}),
            "odds_bookmakers_ou25": len(complete_ou),
            "live_best_home_odds": best_h[0],
            "live_best_home_bookmaker": best_h[1],
            "live_best_home_last_update_utc": best_h[2],
            "live_best_draw_odds": best_d[0],
            "live_best_draw_bookmaker": best_d[1],
            "live_best_draw_last_update_utc": best_d[2],
            "live_best_away_odds": best_a[0],
            "live_best_away_bookmaker": best_a[1],
            "live_best_away_last_update_utc": best_a[2],
            "live_ref_home_odds": None if ref_h2h is None else ref_h2h[2],
            "live_ref_draw_odds": None if ref_h2h is None else ref_h2h[3],
            "live_ref_away_odds": None if ref_h2h is None else ref_h2h[4],
            "live_ref_1x2_bookmaker": None if ref_h2h is None else ref_h2h[1],
            "live_best_over_2_5_odds": best_o[0],
            "live_best_over_2_5_bookmaker": best_o[1],
            "live_best_over_2_5_last_update_utc": best_o[2],
            "live_best_under_2_5_odds": best_u[0],
            "live_best_under_2_5_bookmaker": best_u[1],
            "live_best_under_2_5_last_update_utc": best_u[2],
            "live_ref_over_2_5_odds": None if ref_ou is None else ref_ou[2],
            "live_ref_under_2_5_odds": None if ref_ou is None else ref_ou[3],
            "live_ref_ou25_bookmaker": None if ref_ou is None else ref_ou[1],
            "shadow_pinnacle_totals": pinnacle_totals,
            "pinnacle_totals_lines": pinnacle_lines,
            "_main_over_1_5_offers": main_over15,
            "asian_handicap_offers": json.dumps(parse_handicap_quotes(event, clock), sort_keys=True),
            # Per-book 1X2 and O/U 2.5 for the v27 price-edge policy (Pinnacle reference, 1xBet offers).
            "price_edge_quotes": json.dumps(capture_price_edge(event, clock, ("h2h", "totals")), sort_keys=True),
            # The bet365 vs Pinnacle comparison is no longer computed: requests are Pinnacle-only
            # (shortlist_quote_policy.json), so it was always empty. Archived runs keep their own lists.
            "bet365_pinnacle_quotes": "[]",
        }

    def odds(
        self,
        league: LeagueConfig,
        lookahead_days: int,
        now: datetime,
    ) -> pd.DataFrame:
        start, end = self._window(now, lookahead_days)
        url = f"{THE_ODDS_API_BASE}/sports/{league.odds_api_sport_key}/odds"
        region_tag = re.sub(r"[^a-z0-9]+", "_", self.regions.lower()).strip("_")
        from quote_policy import odds_api_bookmaker_scope
        book_params, book_scope = odds_api_bookmaker_scope()
        payload = self._get_json(
            url,
            f"oddsapi_odds_ah_v2_{league.key}_{region_tag}_{book_scope}.json",
            ttl=timedelta(minutes=5),
            force_refresh=self.force_refresh,
            params={
                "apiKey": self.api_key,
                **book_params,
                "regions": self.regions,
                "markets": "h2h,totals,spreads",
                "oddsFormat": "decimal",
                "dateFormat": "iso",
                "commenceTimeFrom": start,
                "commenceTimeTo": end,
            },
            allow_stale=False,
            **self._provider_request("odds", league, markets=("h2h", "totals", "spreads"), window=(start, end)),
        )
        if not isinstance(payload, list):
            raise RuntimeError("The Odds API odds response was not a list")
        clock = datetime.now(timezone.utc)
        provider = self.served_by()
        rows = [
            # Which odds provider supplied these quotes (switch on only).
            {**self.flatten_odds_event(event, as_of=clock), **({"odds_provider": provider} if provider else {})}
            for event in payload
            if isinstance(event, dict) and event.get("id")
        ]
        return pd.DataFrame(rows)

    @staticmethod
    def _pinnacle_alternate_ou25(payload: Mapping[str, object]) -> Optional[Dict[str, object]]:
        """Pinnacle's exact, complete 2.5 pair from alternate_totals, in the
        same shape as the main-line shadow quote. Freshness is judged by the
        anchor, so a stale quote is kept here and reported as stale there."""
        books = payload.get("bookmakers")
        for book in books if isinstance(books, list) else []:
            if not isinstance(book, dict) or str(book.get("key", "")).lower() != "pinnacle":
                continue
            market = TheOddsAPI._market(book, "alternate_totals")
            outcomes = market.get("outcomes") if market else None
            pair: Dict[str, Optional[float]] = {}
            duplicate = False
            for outcome in outcomes if isinstance(outcomes, list) else []:
                if not isinstance(outcome, dict) or safe_float(outcome.get("point")) != 2.5:
                    continue
                side = str(outcome.get("name") or "").strip().lower()
                if side in ("over", "under"):
                    duplicate |= side in pair
                    pair[side] = _valid_price(outcome.get("price"))
            if duplicate or set(pair) != {"over", "under"} or None in pair.values():
                return None
            return {"updated_at_utc": TheOddsAPI._last_update(book, market),
                    "over": pair["over"], "under": pair["under"], "bookmaker": "pinnacle",
                    "event_id": str(payload.get("id")), "kickoff_utc": payload.get("commence_time"),
                    "home_team": payload.get("home_team"), "away_team": payload.get("away_team")}
        return None

    def extra_markets_for_event(
        self, league: LeagueConfig, event_id: str, *, main_over_1_5_offers=None, identity=None
    ) -> Dict[str, object]:
        """Per-event real-price request: alternate totals and spreads, double chance, draw no bet.

        Additional markets are bookmaker/competition dependent. All
        returned prices must be verified complementary outcome pairs
        from the same bookmaker; never estimate unlisted odds. Validated
        main-line O1.5 pairs join this response without an additional request.
        """
        safe_id = str(event_id)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", safe_id):
            raise ValueError("Invalid The Odds API event ID")
        url = (
            f"{THE_ODDS_API_BASE}/sports/{league.odds_api_sport_key}"
            f"/events/{safe_id}/odds"
        )
        region_tag = re.sub(r"[^a-z0-9]+", "_", self.regions.lower()).strip("_")
        from quote_policy import odds_api_bookmaker_scope
        book_params, book_scope = odds_api_bookmaker_scope()
        # BTTS, corner and card totals are not requested (the shadow corner list that
        # requested domestic corner totals was retired on 24 Nov 2026).
        markets = EXTRA_EVENT_MARKETS
        payload = self._get_json(
            url,
            f"oddsapi_additional_ah_dc_v4_{league.key}_{region_tag}_{book_scope}_{safe_id}.json",
            ttl=timedelta(minutes=5),
            force_refresh=self.force_refresh,
            params={
                "apiKey": self.api_key,
                **book_params,
                "regions": self.regions,
                "markets": ",".join(markets),
                "oddsFormat": "decimal",
                "dateFormat": "iso",
            },
            allow_stale=False,
            **self._provider_request("event_odds", league, markets=tuple(markets), event_id=safe_id,
                                     identity=identity),
        )
        if not isinstance(payload, dict) or str(payload.get("id")) != safe_id:
            raise RuntimeError("Event odds response missing/mismatched ID")

        from quote_freshness import quote_is_fresh
        clock = datetime.now(timezone.utc)

        offers: Dict[str, List[Tuple[str, str, float, float]]] = {
            "over_1_5": list(main_over_1_5_offers or []), "under_3_5": [],
        }
        books = payload.get("bookmakers")
        if not isinstance(books, list):
            books = []

        for book in books:
            if not isinstance(book, dict):
                continue
            name = str(book.get("title") or book.get("key") or "").strip()
            if not name:
                continue
            for market_key in ("alternate_totals",):
                market = self._market(book, market_key)
                if market is None:
                    continue
                outcomes = market.get("outcomes")
                if not isinstance(outcomes, list):
                    continue
                updated = self._last_update(book, market)
                if not quote_is_fresh(updated, clock):
                    continue
                for point in (1.5, 3.5):
                    pair: Dict[str, float] = {}
                    duplicate = False
                    for outcome in outcomes:
                        if not isinstance(outcome, dict):
                            continue
                        if safe_float(outcome.get("point")) != point:
                            continue
                        side = str(outcome.get("name") or "").lower().strip()
                        price = _valid_price(outcome.get("price"))
                        if price is not None:
                            duplicate |= side in pair
                            pair[side] = price
                    left, right = "over", "under"
                    if (
                        duplicate or left not in pair or right not in pair
                        or not self._coherent_overround([pair[left], pair[right]])
                    ):
                        continue
                    if point == 1.5:
                        offers["over_1_5"].append(
                            (updated, name, pair["over"], pair["under"])
                        )
                    else:
                        offers["under_3_5"].append(
                            (updated, name, pair["under"], pair["over"])
                        )

        from double_chance import parse_quotes
        result: Dict[str, object] = parse_quotes(payload, as_of=clock)
        pinnacle_alternate = self._pinnacle_alternate_ou25(payload)
        if pinnacle_alternate is not None:
            result['pinnacle_alternate_ou25'] = pinnacle_alternate
        from asian_handicap import parse_quotes as parse_handicaps
        asian_offers = parse_handicaps(payload, clock)
        if asian_offers:
            result['asian_handicap_offers'] = json.dumps(asian_offers, sort_keys=True, allow_nan=False)
        from price_edge_shortlist import capture_quotes as capture_price_edge
        edge_quotes = capture_price_edge(payload, clock, ("double_chance", "alternate_totals"))
        if edge_quotes:
            result['price_edge_quotes'] = json.dumps(edge_quotes, sort_keys=True, allow_nan=False)
        if asian_offers or edge_quotes:
            result['_asian_handicap_identity'] = {k:payload.get(k) for k in ('home_team','away_team','commence_time')}
        for market, available in offers.items():
            result.update(self._goal_quote_fields(market, available, as_of=clock))
        provider = self.served_by()
        if provider:
            result['odds_extra_markets_provider'] = provider  # switch on only
        return result


class FootballDataOrg:
    """Optional v4 fixture fallback backed by football-data.org."""

    def __init__(
        self,
        api_key: str,
        cache_dir: str | Path = ".football_cache",
        force_refresh: bool = False,
        cache_only: bool = False,
    ):
        if not api_key and not cache_only:
            raise ValueError("football-data.org API key is required")
        self.api_key = api_key
        self.cache_only = cache_only
        self.http = CachedHttpClient(cache_dir=cache_dir)
        self.force_refresh = force_refresh

    def fixtures(
        self,
        league: LeagueConfig,
        lookahead_days: int,
        now: datetime,
    ) -> pd.DataFrame:
        if self.cache_only:
            raise RuntimeError("Live fixtures unavailable without a football-data.org key")
        start_date = now.astimezone(timezone.utc).date()
        end_date = start_date + timedelta(days=lookahead_days)
        url = (
            f"{FOOTBALL_DATA_ORG_BASE}/competitions/"
            f"{league.football_data_org_code}/matches"
        )
        window = {"dateFrom": start_date.isoformat(), "dateTo": end_date.isoformat()}
        payload = self.http.get_json(
            url,
            f"fdorg_fixtures_{league.key}.json",
            ttl=timedelta(minutes=15),
            force_refresh=self.force_refresh,
            params=window,
            headers={"X-Auth-Token": self.api_key},
            allow_stale=False,
            # The cache is committed and git checkout resets mtimes: freshness comes only from the fetch time and
            # window stored in the file (24 Nov 2026: a 22 Nov copy listing no UCL matches passed as fresh).
            stamped=True,
            request_key=window,
        )
        matches = payload.get("matches") if isinstance(payload, dict) else None
        if not isinstance(matches, list):
            raise RuntimeError("football-data.org matches response missing 'matches'")

        rows: List[Dict[str, object]] = []
        excluded = {"FINISHED", "CANCELLED", "POSTPONED", "SUSPENDED"}
        for match in matches:
            if not isinstance(match, dict):
                continue
            if str(match.get("status") or "").upper() in excluded:
                continue
            home_obj = match.get("homeTeam")
            away_obj = match.get("awayTeam")
            if not isinstance(home_obj, dict) or not isinstance(away_obj, dict):
                continue
            home = home_obj.get("name")
            away = away_obj.get("name")
            raw_dt = match.get("utcDate")
            match_id = match.get("id")
            if not home or not away or not raw_dt or match_id is None:
                continue
            dt = pd.to_datetime(raw_dt, utc=True, errors="coerce")
            if pd.isna(dt):
                continue
            rows.append({
                "Div": league.football_data_div,
                "Date": dt.tz_convert(None),
                "HomeTeam": str(home),
                "AwayTeam": str(away),
                "fixture_source": "football-data.org",
                "fixture_id": f"fdorg:{match_id}",
                "kickoff_utc": dt.isoformat(),
            })

        if not rows:
            return pd.DataFrame()
        return (
            pd.DataFrame(rows)
            .drop_duplicates(subset=["fixture_id"])
            .sort_values(["Date", "HomeTeam"])
            .reset_index(drop=True)
        )


    def history(
        self,
        league: LeagueConfig,
        seasons_back: int,
        now: datetime,
    ) -> pd.DataFrame:
        """
        Load completed competition matches for model training.

        For UCL this provides genuine cross-league observations, avoiding the
        invalid assumption that domestic-league ratings are directly comparable.
        Older-season availability depends on the football-data.org subscription;
        inaccessible seasons are skipped and the model uses all accessible data.
        """
        current_start = current_season_start_year(now)
        frames: List[pd.DataFrame] = []
        failures: List[str] = []

        # One validated current-season refresh per provider instance. Filesystem
        # mtimes after git pull do not establish a successful provider download.
        if self.cache_only:
            self.ucl_refresh_error = "API_KEY_UNAVAILABLE"
            self.ucl_refresh_error_reason = "Using validated local history without live refresh"
        if not self.cache_only and league.key == "UCL" and getattr(self, "_ucl_refresh_year", None) != current_start:
            from ucl_training import fetch_payload, apply_payload
            self._ucl_refresh_year = current_start
            self.ucl_refresh_error = None
            self.ucl_refresh_error_reason = None
            try:
                payload = fetch_payload(self.api_key, current_start, session=self.http.session)
                apply_payload(self.http.cache_dir.resolve().parent, payload, current_start, now,
                              cache_dir=self.http.cache_dir)
            except Exception as exc:
                self.ucl_refresh_error = type(exc).__name__
                # Domain validation/decoding errors contain useful reasons;
                # network exception URLs/headers are not copied into diagnostics.
                self.ucl_refresh_error_reason = str(exc).splitlines()[0][:200] if isinstance(exc, ValueError) and str(exc) else None
                warnings.warn("UCL live training refresh failed validation/download; retained previous cache ("
                              + self.ucl_refresh_error + (": " + self.ucl_refresh_error_reason if self.ucl_refresh_error_reason else "")
                              + ")", RuntimeWarning)

        for start_year in range(
            current_start - int(seasons_back) + 1,
            current_start + 1,
        ):
            url = (
                f"{FOOTBALL_DATA_ORG_BASE}/competitions/"
                f"{league.football_data_org_code}/matches"
            )
            try:
                current_path = self.http.cache_dir / f"fdorg_history_{league.key}_{start_year}.json"
                if league.key == "UCL" and (start_year == current_start or current_path.exists()):
                    if not current_path.exists():
                        raise RuntimeError("No validated current-season UCL cache available")
                    payload = json.loads(current_path.read_text(encoding="utf-8-sig"))
                    from ucl_training import inspect_payload
                    inspect_payload(payload, start_year, now)
                elif self.cache_only:
                    raise RuntimeError("Verified local training season unavailable")
                else:
                    payload = self.http.get_json(
                        url,
                        f"fdorg_history_{league.key}_{start_year}.json",
                        ttl=(
                            timedelta(hours=4)
                            if start_year == current_start
                            else timedelta(days=30)
                        ),
                        force_refresh=self.force_refresh if start_year != current_start else False,
                        params={
                            "season": start_year,
                            "status": "FINISHED",
                        },
                        headers={"X-Auth-Token": self.api_key},
                        allow_stale=True,
                    )
            except Exception as exc:
                failures.append(f"{start_year}: {exc}")
                continue

            matches = payload.get("matches") if isinstance(payload, dict) else None
            if not isinstance(matches, list):
                failures.append(f"{start_year}: response missing matches")
                continue

            rows: List[Dict[str, object]] = []
            for match in matches:
                if not isinstance(match, dict):
                    continue
                if str(match.get("status") or "").upper() != "FINISHED":
                    continue

                home_obj = match.get("homeTeam")
                away_obj = match.get("awayTeam")
                score_obj = match.get("score")
                if (
                    not isinstance(home_obj, dict)
                    or not isinstance(away_obj, dict)
                    or not isinstance(score_obj, dict)
                ):
                    continue

                from match_scores import regulation_goals
                goals = regulation_goals(score_obj)
                if goals is None:
                    continue

                home = home_obj.get("name")
                away = away_obj.get("name")
                hg, ag = goals
                raw_dt = match.get("utcDate")
                if (
                    not home
                    or not away
                    or hg is None
                    or ag is None
                    or not raw_dt
                ):
                    continue

                dt = pd.to_datetime(raw_dt, utc=True, errors="coerce")
                if pd.isna(dt) or dt >= pd.Timestamp(now):
                    continue

                rows.append({
                    "Date": dt.tz_convert(None),
                    "HomeTeam": str(home),
                    "AwayTeam": str(away),
                    "FTHG": int(hg),
                    "FTAG": int(ag),
                    "Season": str(start_year),
                    "competition": league.key,
                    "history_source": "football-data.org",
                })

            if rows:
                frames.append(pd.DataFrame(rows))

        if not frames:
            detail = " | ".join(failures[-3:]) if failures else "no matches returned"
            raise RuntimeError(
                f"No completed {league.name} history available from "
                f"football-data.org ({detail})"
            )

        df = pd.concat(frames, ignore_index=True, sort=False)
        df = (
            df.drop_duplicates(
                subset=["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"]
            )
            .sort_values("Date")
            .reset_index(drop=True)
        )

        if len(df) < 30:
            raise RuntimeError(
                f"Only {len(df)} completed {league.name} matches are accessible. "
                "At least 30 are required for Dixon-Coles training. Increase "
                "--seasons-back or use a football-data.org plan with more history."
            )
        return df


# ---------------------------------------------------------------------------
# Analytic Dixon-Coles negative log-likelihood gradient
# ---------------------------------------------------------------------------

def dixon_coles_loss_and_gradient(
    params: np.ndarray,
    home_idx: np.ndarray,
    away_idx: np.ndarray,
    home_goals: np.ndarray,
    away_goals: np.ndarray,
    weights: np.ndarray,
    n_teams: int,
    l2: float,
) -> Tuple[float, np.ndarray]:
    """
    Return the weighted Dixon-Coles negative log-likelihood and exact gradient.

    An analytic Jacobian avoids the (2 * number_of_teams) finite-difference
    evaluations per L-BFGS-B step that caused MAXFUN warnings in UCL.
    The final team's attack/defence are minus the other teams' sum, so
    gradients use the chain rule for these identifiability constraints.
    """
    free = n_teams - 1
    attack = np.r_[params[:free], -np.sum(params[:free])]
    weakness = np.r_[params[free:2 * free], -np.sum(params[free:2 * free])]
    base, home_adv, rho = (float(x) for x in params[-3:])

    log_lam = base + home_adv + attack[home_idx] + weakness[away_idx]
    log_mu = base + attack[away_idx] + weakness[home_idx]
    lam = np.exp(log_lam)
    mu = np.exp(log_mu)

    tau = np.ones_like(lam)
    dloglam_tau = np.zeros_like(lam)
    dlogmu_tau = np.zeros_like(lam)
    drho_tau = np.zeros_like(lam)

    m00 = (home_goals == 0) & (away_goals == 0)
    m01 = (home_goals == 0) & (away_goals == 1)
    m10 = (home_goals == 1) & (away_goals == 0)
    m11 = (home_goals == 1) & (away_goals == 1)

    lm = lam[m00] * mu[m00]
    tau[m00] = 1.0 - lm * rho
    dloglam_tau[m00] = -lm * rho
    dlogmu_tau[m00] = -lm * rho
    drho_tau[m00] = -lm

    tau[m01] = 1.0 + lam[m01] * rho
    dloglam_tau[m01] = lam[m01] * rho
    drho_tau[m01] = lam[m01]

    tau[m10] = 1.0 + mu[m10] * rho
    dlogmu_tau[m10] = mu[m10] * rho
    drho_tau[m10] = mu[m10]

    tau[m11] = 1.0 - rho
    drho_tau[m11] = -1.0

    # Invalid Dixon-Coles factors are outside the likelihood domain.
    if (
        np.any(tau <= 0)
        or not np.all(np.isfinite(tau))
        or not np.all(np.isfinite(lam))
        or not np.all(np.isfinite(mu))
    ):
        return 1e12, np.zeros_like(params)

    ll = (
        home_goals * log_lam - lam - gammaln(home_goals + 1.0)
        + away_goals * log_mu - mu - gammaln(away_goals + 1.0)
        + np.log(tau)
    )
    penalty = l2 * (float(attack @ attack) + float(weakness @ weakness))
    loss = -float(weights @ ll) + penalty

    # Per-match derivatives of the weighted log likelihood.
    qlam = weights * (home_goals - lam + dloglam_tau / tau)
    qmu = weights * (away_goals - mu + dlogmu_tau / tau)

    # Attack participates in lambda as home team and mu as away team.
    attack_grad = -(
        np.bincount(home_idx, weights=qlam, minlength=n_teams)
        + np.bincount(away_idx, weights=qmu, minlength=n_teams)
    ) + 2.0 * l2 * attack

    # Defence weakness participates in lambda as away, mu as home.
    weakness_grad = -(
        np.bincount(away_idx, weights=qlam, minlength=n_teams)
        + np.bincount(home_idx, weights=qmu, minlength=n_teams)
    ) + 2.0 * l2 * weakness

    gradient = np.empty_like(params)
    gradient[:free] = attack_grad[:free] - attack_grad[-1]
    gradient[free:2 * free] = weakness_grad[:free] - weakness_grad[-1]
    gradient[-3] = -float(np.sum(qlam + qmu))
    gradient[-2] = -float(np.sum(qlam))
    gradient[-1] = -float(weights @ (drho_tau / tau))
    return loss, gradient


# ---------------------------------------------------------------------------
# Dixon-Coles model
# ---------------------------------------------------------------------------

SEASON_GAP_DAYS = 45  # a summer break; the same length elo_ratings regresses its ratings after


def season_carry_over_multipliers(dates, reference, carry_over: float,
                                  gap_days: int = SEASON_GAP_DAYS) -> np.ndarray:
    """Weight multiplier per training match: carry_over ** (summer gaps between the match and `reference`).

    A summer gap is at least `gap_days` days with no training match that contains a 1 July, counted
    between consecutive match days and between the last match day and `reference` (the fit's as-of date),
    so the new season's first forecasts already treat last season as carried over. A winter or
    tournament break, however long, is not a summer gap. Offline research only: DixonColesModel applies
    this only when its season_carry_over is below 1, and every live fit leaves it at 1.
    """
    days = pd.DatetimeIndex(pd.to_datetime(dates)).normalize().values.astype('datetime64[D]')
    end = np.datetime64(pd.Timestamp(reference).normalize(), 'D')
    points = np.unique(np.r_[days, end])
    before, after = points[:-1], points[1:]
    long_enough = (after - before).astype(int) >= gap_days
    first_july = (after.astype('datetime64[Y]') + np.timedelta64(6, 'M')).astype('datetime64[D]')
    earlier_july = ((after.astype('datetime64[Y]') - np.timedelta64(1, 'Y')) + np.timedelta64(6, 'M')).astype('datetime64[D]')
    # The latest 1 July on or before the gap's end lies after the gap's start.
    latest_july = np.where(first_july <= after, first_july, earlier_july)
    season_starts = after[long_enough & (latest_july > before)]
    gaps = (days[:, None] < season_starts[None, :]).sum(axis=1)
    return float(carry_over) ** gaps


class DixonColesModel:
    """
    Recency-weighted Dixon-Coles model.

    log(lambda_home) = base + home_adv + attack_home + weakness_away
    log(lambda_away) = base            + attack_away + weakness_home

    attack and defensive-weakness parameters each sum to zero for identifiability.
    """

    def __init__(
        self,
        half_life_days: float = 240.0,
        l2: float = 0.08,
        max_goals: int = 10,
        shot_features: bool = False,
        *,
        season_carry_over: float = 1.0,
    ):
        if not math.isfinite(half_life_days) or half_life_days <= 0:
            raise ValueError("half_life_days must be > 0")
        if not math.isfinite(l2) or l2 < 0:
            raise ValueError('l2 must be finite and nonnegative')
        if isinstance(max_goals, bool) or not isinstance(max_goals, (int, np.integer)) or not 5 <= max_goals <= 100:
            raise ValueError("max_goals should be an integer from 5 to 100")
        if not math.isfinite(season_carry_over) or not 0 < season_carry_over <= 1:
            raise ValueError('season_carry_over must be in (0, 1]')

        self.half_life_days = float(half_life_days)
        self.l2 = float(l2)
        # 1.0 (the default, and what every live and benchmark fit uses) leaves the recency weights untouched.
        # Below 1 is an offline research setting only (evaluation_harness.RATE_VARIANTS; docs/plan.md, Phase 2g).
        self.season_carry_over = float(season_carry_over)
        self.max_goals = int(max_goals)
        self.shot_features_enabled = bool(shot_features)
        self.shot_model = None
        self.shot_features_report = {'status': 'DISABLED' if not shot_features else 'NOT_FITTED'}

        self.teams: List[str] = []
        self.team_to_idx: Dict[str, int] = {}
        self.attack: Optional[np.ndarray] = None
        self.weakness: Optional[np.ndarray] = None
        self.base: Optional[float] = None
        self.home_adv: Optional[float] = None
        self.rho: Optional[float] = None
        self.fit_result = None
        self.training_matches = 0
        self.training_end: Optional[pd.Timestamp] = None
        self.training_as_of: Optional[pd.Timestamp] = None
        self.league_key: Optional[str] = None

    def _unpack(self, params: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float, float, float]:
        n = len(self.teams)
        a_free = params[: n - 1]
        d_free = params[n - 1 : 2 * n - 2]
        attack = np.r_[a_free, -a_free.sum()]
        weakness = np.r_[d_free, -d_free.sum()]
        base, home_adv, rho = params[-3:]
        return attack, weakness, float(base), float(home_adv), float(rho)

    @staticmethod
    def _tau_vector(
        hg: np.ndarray,
        ag: np.ndarray,
        lam: np.ndarray,
        mu: np.ndarray,
        rho: float,
    ) -> np.ndarray:
        tau = np.ones_like(lam, dtype=float)
        m00 = (hg == 0) & (ag == 0)
        m01 = (hg == 0) & (ag == 1)
        m10 = (hg == 1) & (ag == 0)
        m11 = (hg == 1) & (ag == 1)

        tau[m00] = 1.0 - lam[m00] * mu[m00] * rho
        tau[m01] = 1.0 + lam[m01] * rho
        tau[m10] = 1.0 + mu[m10] * rho
        tau[m11] = 1.0 - rho
        return tau

    @staticmethod
    def _tau_scalar(hg: int, ag: int, lam: float, mu: float, rho: float) -> float:
        if hg == 0 and ag == 0:
            return 1.0 - lam * mu * rho
        if hg == 0 and ag == 1:
            return 1.0 + lam * rho
        if hg == 1 and ag == 0:
            return 1.0 + mu * rho
        if hg == 1 and ag == 1:
            return 1.0 - rho
        return 1.0

    def fit(
        self,
        matches: pd.DataFrame,
        as_of: Optional[pd.Timestamp] = None,
    ) -> "DixonColesModel":
        required = {"Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"}
        missing = required.difference(matches.columns)
        if missing:
            raise ValueError(f"Training data missing {sorted(missing)}")

        df = validated_match_history(matches)
        if len(df) < 30:
            raise ValueError(f"Need at least 30 completed matches; got {len(df)}")

        self.teams = sorted(set(df["HomeTeam"]) | set(df["AwayTeam"]))
        self.team_to_idx = {team: i for i, team in enumerate(self.teams)}
        n = len(self.teams)
        if n < 2:
            raise ValueError("Need at least two teams")

        hi = df["HomeTeam"].map(self.team_to_idx).to_numpy(dtype=int)
        ai = df["AwayTeam"].map(self.team_to_idx).to_numpy(dtype=int)
        hg = df["FTHG"].to_numpy(dtype=float)
        ag = df["FTAG"].to_numpy(dtype=float)

        dates = pd.to_datetime(df["Date"])
        latest = dates.max()
        # During rolling-origin validation, anchor recency at prediction time.
        # With as_of=None, retain the original training behavior.
        reference = latest if as_of is None else pd.Timestamp(as_of)
        if pd.isna(reference):
            raise ValueError('Invalid as_of timestamp')
        if reference.tzinfo is not None:
            reference = reference.tz_convert("UTC").tz_localize(None)
        if reference < latest:
            raise ValueError("as_of must not precede the last training match")
        age_days = (reference - dates).dt.total_seconds().to_numpy() / 86400.0
        weights = np.exp(-math.log(2.0) * age_days / self.half_life_days)
        if self.season_carry_over != 1.0:
            weights = weights * season_carry_over_multipliers(dates, reference, self.season_carry_over)

        home_mean = max(float(hg.mean()), 0.2)
        away_mean = max(float(ag.mean()), 0.2)
        base0 = math.log(away_mean)
        home_adv0 = math.log(home_mean / away_mean)

        # 2*(n-1) team params + base + home_adv + rho
        x0 = np.zeros(2 * (n - 1) + 3, dtype=float)
        x0[-3] = np.clip(base0, -1.0, 1.0)
        x0[-2] = np.clip(home_adv0, -0.5, 0.5)
        x0[-1] = -0.05

        def objective(params: np.ndarray) -> Tuple[float, np.ndarray]:
            return dixon_coles_loss_and_gradient(
                params,
                hi,
                ai,
                hg,
                ag,
                weights,
                n,
                self.l2,
            )

        team_bounds = [(-1.75, 1.75)] * (2 * (n - 1))
        bounds = team_bounds + [
            (-1.5, 1.5),   # base
            (-0.8, 0.8),   # home advantage
            (-0.20, 0.05), # rho; conservative upper bound keeps tau stable
        ]

        result = minimize(
            objective,
            x0,
            method="L-BFGS-B",
            jac=True,
            bounds=bounds,
            options={
                "maxiter": 3000,
                "maxfun": 30000,
                "ftol": 1e-9,
                "gtol": 1e-6,
                "maxls": 50,
            },
        )

        if not result.success:
            # Retry at the best point so an exhausted line search or a rare
            # evaluation limit does not silently feed unconverged models into
            # hyperparameter selection and match predictions.
            retry = minimize(
                objective,
                result.x,
                method="L-BFGS-B",
                jac=True,
                bounds=bounds,
                options={
                    "maxiter": 3000,
                    "maxfun": 30000,
                    "ftol": 1e-8,
                    "gtol": 1e-5,
                    "maxls": 50,
                },
            )
            if retry.success or (
                np.isfinite(retry.fun)
                and np.isfinite(result.fun)
                and retry.fun < result.fun
            ):
                result = retry

        if not result.success or not np.isfinite(result.fun) or result.fun >= 1e11:
            raise RuntimeError(
                "Dixon-Coles optimizer did not converge: "
                f"{result.message} (evaluations={result.nfev}). "
                "No prediction or tuning result will be accepted from this fit."
            )

        attack, weakness, base, home_adv, rho = self._unpack(result.x)
        self.attack = attack
        self.weakness = weakness
        self.base = base
        self.home_adv = home_adv
        self.rho = rho
        self.fit_result = result
        self.team_training_counts = pd.concat([df["HomeTeam"], df["AwayTeam"]]).value_counts().to_dict()
        self.training_matches = len(df)
        self.training_end = latest
        self.training_as_of = reference
        self.shot_model = None
        if self.shot_features_enabled:
            if as_of is None:
                self.shot_features_report = {'status': 'NO_PREDICTION_CUTOFF'}
            else:
                from shot_features import fit_shot_model
                def shot_baseline(past, origin):
                    return DixonColesModel(half_life_days=self.half_life_days, l2=self.l2,
                        max_goals=self.max_goals,
                        season_carry_over=self.season_carry_over).fit(past, as_of=origin)
                try:
                    self.shot_model = fit_shot_model(df, reference, shot_baseline, self.half_life_days)
                    self.shot_features_report = self.shot_model.report
                except (ValueError, RuntimeError, KeyError, TypeError) as exc:
                    self.shot_features_report = {'status': 'BASELINE_RETAINED_FEATURE_ERROR',
                                                 'error_type': type(exc).__name__}
                    warnings.warn('Shot feature fit unavailable; retained Dixon-Coles ('+type(exc).__name__+')')
        return self

    def _check_fitted(self) -> None:
        if (
            self.attack is None
            or self.weakness is None
            or self.base is None
            or self.home_adv is None
            or self.rho is None
        ):
            raise RuntimeError("Model is not fitted")

    def resolve_team(self, raw_name: str, min_score: float = 90.0) -> Tuple[Optional[str], float]:
        """Resolve source name to training name. Returns (team, confidence_score)."""
        self._check_fitted()

        if raw_name in self.team_to_idx:
            return raw_name, 100.0

        if self.league_key == "UEL":
            from europa_training import resolver
            target = resolver()(raw_name)
            return (target, 100.0) if target in self.team_to_idx else (None, 0.0)

        normalized_raw = canonical_team_key(raw_name)

        # A reviewed alias decides the identity: the league-scoped one (the
        # existing competition-specific provider identities) first, then the
        # global one. If its target is not uniquely in training the team is
        # unresolved; never fall through to fuzzy matching, which can pick a
        # similarly named club (Espanyol -> Barcelona at 90).
        league_aliases = {}
        if self.league_key is not None:
            league_aliases = json.loads(Path(__file__).with_name(
                'bbs_team_aliases.json').read_text(encoding='utf-8')).get(self.league_key, {})
        target = league_aliases.get(raw_name) or TEAM_ALIASES.get(normalize_team_name(raw_name))
        if target:
            candidates = {team for team in self.teams
                          if team == target or canonical_team_key(team) == canonical_team_key(target)}
            return (candidates.pop(), 100.0) if len(candidates) == 1 else (None, 0.0)

        # Use the same canonical cross-provider key used by fixture/odds matching.
        # This is especially important for UCL names such as PSG, Inter and Bayern.
        normalized_to_original = {
            canonical_team_key(team): team
            for team in self.teams
        }

        if normalized_raw in normalized_to_original:
            return normalized_to_original[normalized_raw], 100.0

        match = process.extractOne(
            normalized_raw,
            list(normalized_to_original.keys()),
            scorer=fuzz.WRatio,
        )
        if not match:
            return None, 0.0

        candidate_norm, score, _ = match
        if score < min_score:
            return None, float(score)
        return normalized_to_original[candidate_norm], float(score)

    def expected_goals(self, home_raw: str, away_raw: str) -> Dict[str, object]:
        self._check_fitted()
        assert self.attack is not None
        assert self.weakness is not None
        assert self.base is not None
        assert self.home_adv is not None

        home, home_match_score = self.resolve_team(home_raw)
        away, away_match_score = self.resolve_team(away_raw)

        # Unknown teams fall back to league-average strength (0 attack/weakness).
        # Only historical evaluation reaches this (a promoted team's first
        # test-fold match); run_league excludes such fixtures before predicting.
        if home is None:
            h_attack = 0.0
            h_weak = 0.0
            home_model_name = "__LEAGUE_AVERAGE__"
        else:
            idx = self.team_to_idx[home]
            h_attack = float(self.attack[idx])
            h_weak = float(self.weakness[idx])
            home_model_name = home

        if away is None:
            a_attack = 0.0
            a_weak = 0.0
            away_model_name = "__LEAGUE_AVERAGE__"
        else:
            idx = self.team_to_idx[away]
            a_attack = float(self.attack[idx])
            a_weak = float(self.weakness[idx])
            away_model_name = away

        lam = math.exp(self.base + self.home_adv + h_attack + a_weak)
        mu = math.exp(self.base + a_attack + h_weak)

        meta = {
            "lambda_home": lam,
            "lambda_away": mu,
            "model_home_team": home_model_name,
            "model_away_team": away_model_name,
            "home_name_match_score": home_match_score,
            "away_name_match_score": away_match_score,
        }
        meta.update(dc_lambda_home=lam, dc_lambda_away=mu)
        if self.shot_features_enabled:
            meta.update(shot_features_applied=False,
                        shot_features_status=self.shot_features_report.get('status'))
        if self.shot_model is not None:
            if home is None or away is None:
                meta['shot_features_status'] = 'UNKNOWN_TEAM_BASELINE_RETAINED'
            else:
                rates, info = self.shot_model.apply(home, away, [lam, mu])
                meta.update(info)
                meta.update(lambda_home=float(rates[0]), lambda_away=float(rates[1]))
        meta['goal_rate_features_used'] = 'shot_features' if meta.get('shot_features_applied') else 'none'
        return meta

    def score_matrix(self, home: str, away: str) -> Tuple[np.ndarray, Dict[str, object]]:
        self._check_fitted()
        assert self.rho is not None

        meta = self.expected_goals(home, away)
        lam = float(meta["lambda_home"])
        mu = float(meta["lambda_away"])

        from score_probability import score_grid
        try:
            matrix, grid_info = score_grid(lam, mu, self.rho, self.max_goals)
        except ValueError as exc:
            if not meta.get('shot_features_applied'):
                raise RuntimeError(str(exc)) from exc
            # A rate adjustment must never invalidate the existing DC grid.
            matrix, grid_info = score_grid(meta['dc_lambda_home'], meta['dc_lambda_away'], self.rho, self.max_goals)
            meta.update(lambda_home=meta['dc_lambda_home'], lambda_away=meta['dc_lambda_away'])
            if meta.get('shot_features_applied'):
                meta.update(shot_features_applied=False, shot_features_weight=0.,
                    shot_features_status='UNSAFE_ADJUSTMENT_BASELINE_RETAINED')
            meta['goal_rate_features_used'] = 'none'
        meta.update(grid_info)
        return matrix, meta

    @staticmethod
    def one_x_two(matrix: np.ndarray) -> Dict[str, float]:
        home = float(np.tril(matrix, k=-1).sum())  # row(home goals) > col(away goals)
        draw = float(np.trace(matrix))
        away = float(np.triu(matrix, k=1).sum())
        return {"home": home, "draw": draw, "away": away}

    @staticmethod
    def over_under(matrix: np.ndarray, line: float) -> Dict[str, float]:
        """
        Full-time total goals.
        Half-lines have no push.
        Integer lines return explicit push probability.
        Quarter-lines are intentionally rejected because settlement is split
        across adjacent half/integer lines and should be represented separately.
        """
        q = round(line * 4)
        if not math.isclose(line * 4, q, abs_tol=1e-9):
            raise ValueError("Goal line must be in 0.25 increments")
        if q % 2 == 1:
            raise ValueError(
                "Quarter goal lines should be split into their component lines "
                "(e.g. 2.25 = half 2.0 + half 2.5)."
            )

        totals = np.add.outer(np.arange(matrix.shape[0]), np.arange(matrix.shape[1]))

        if math.isclose(line, round(line)):
            target = int(round(line))
            p_under = float(matrix[totals < target].sum())
            p_push = float(matrix[totals == target].sum())
            p_over = float(matrix[totals > target].sum())
        else:
            cutoff = math.floor(line)
            p_under = float(matrix[totals <= cutoff].sum())
            p_push = 0.0
            p_over = float(matrix[totals > cutoff].sum())

        return {"over": p_over, "push": p_push, "under": p_under}

    @staticmethod
    def scoreline_dict(matrix: np.ndarray) -> Dict[str, float]:
        return {
            f"{h}-{a}": float(matrix[h, a])
            for h in range(matrix.shape[0])
            for a in range(matrix.shape[1])
        }

    @staticmethod
    def top_scorelines(matrix: np.ndarray, n: int = 8) -> List[Tuple[str, float]]:
        flat = np.argsort(matrix.ravel())[::-1][:n]
        out = []
        for idx in flat:
            h, a = np.unravel_index(idx, matrix.shape)
            out.append((f"{h}-{a}", float(matrix[h, a])))
        return out

    def predict(
        self,
        home: str,
        away: str,
        total_lines: Sequence[float] = DEFAULT_TOTAL_LINES,
        top_n_scorelines: int = 8,
    ) -> Dict[str, object]:
        matrix, meta = self.score_matrix(home, away)
        x12 = self.one_x_two(matrix)

        result: Dict[str, object] = dict(meta)
        result.update({
            "p_home": x12["home"],
            "p_draw": x12["draw"],
            "p_away": x12["away"],
            "fair_home": fair_odds(x12["home"]),
            "fair_draw": fair_odds(x12["draw"]),
            "fair_away": fair_odds(x12["away"]),
            "predicted_1x2": max(x12, key=x12.get),
            "top_scorelines": self.top_scorelines(matrix, n=top_n_scorelines),
            "scoreline_distribution": self.scoreline_dict(matrix),
        })

        for line in total_lines:
            ou = self.over_under(matrix, float(line))
            label = str(line).replace(".", "_")
            result[f"p_over_{label}"] = ou["over"]
            result[f"p_under_{label}"] = ou["under"]
            if ou["push"] > 0:
                result[f"p_push_{label}"] = ou["push"]
            result[f"fair_over_{label}"] = fair_odds(ou["over"])
            result[f"fair_under_{label}"] = fair_odds(ou["under"])

        return result


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class FootballValuePipeline:
    """Shared configuration and training-health base; see FootballValuePipelineV2."""

    def __init__(
        self,
        cache_dir: str | Path = ".football_cache",
        seasons_back: int = 3,
        half_life_days: float = 240.0,
        l2: float = 0.08,
        max_goals: int = 10,
        lookahead_days: int = 3,
        force_refresh: bool = False,
    ):
        self.source = FootballDataUK(cache_dir=cache_dir, force_refresh=False, allow_training_download=False)
        self.seasons_back = int(seasons_back)
        self.half_life_days = float(half_life_days)
        self.l2 = float(l2)
        self.max_goals = int(max_goals)
        self.lookahead_days = int(lookahead_days)

    def _training_health(self, league, model, now):
        end = None if model.training_end is None else str(model.training_end.date())
        if league.key == "UEL":
            import europa_training
            payload = json.loads((self.source.http.cache_dir/"europa/training.json").read_text())
            return {"training_end": end, "verified_at_utc": payload["verified_at_utc"],
                    "official_source_health": payload.get("official_source_health", {}),
                    "status": getattr(self, '_validation_history', pd.DataFrame()).attrs.get('training_cache_status',
                        "VERIFIED_WITHIN_24_HOURS" if europa_training.fresh(payload, now) else "STALE"),
                    "refresh_warning": getattr(self, '_validation_history', pd.DataFrame()).attrs.get('training_refresh_warning')}
        if league.key == "UCL":
            from ucl_training import health
            data = health(self.source.http.cache_dir.resolve().parent, end, now, cache_dir=self.source.http.cache_dir)
            data["last_refresh_error"] = getattr(self.football_data_org, "ucl_refresh_error", None)
            data["last_refresh_error_reason"] = getattr(self.football_data_org, "ucl_refresh_error_reason", None)
            if data["last_refresh_error"]:
                data["status"] = "LIVE_REFRESH_FAILED_USING_CACHE"
            return data
        return {"training_end": end, "days_since_latest_result":
                (now.date()-model.training_end.date()).days if model.training_end is not None else None,
                "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}

    def run(
        self,
        league_keys: Sequence[str],
        now: Optional[datetime] = None,
    ) -> Dict[str, Tuple[pd.DataFrame, Dict[str, object], Dict[str, Dict[str, float]]]]:
        return {key: self.run_league(key, now=now) for key in league_keys}


# ---------------------------------------------------------------------------
# Odds selection and margin removal
# ---------------------------------------------------------------------------

# Probability benchmark: all three prices come from one source.
OPEN_1X2_TRIPLES = (
    ("PSH", "PSD", "PSA"),
    ("B365H", "B365D", "B365A"),
    ("AvgH", "AvgD", "AvgA"),
    ("WHH", "WHD", "WHA"),
    ("BWH", "BWD", "BWA"),
    ("IWH", "IWD", "IWA"),
)

CLOSE_1X2_TRIPLES = (
    ("PSCH", "PSCD", "PSCA"),
    ("B365CH", "B365CD", "B365CA"),
    ("AvgCH", "AvgCD", "AvgCA"),
)

OU25_PAIRS = (
    ("P>2.5", "P<2.5"),
    ("B365>2.5", "B365<2.5"),
    ("Avg>2.5", "Avg<2.5"),
)

BEST_1X2_COLUMNS = {
    "home": ("MaxH", "PSH", "B365H", "AvgH", "WHH", "BWH", "IWH"),
    "draw": ("MaxD", "PSD", "B365D", "AvgD", "WHD", "BWD", "IWD"),
    "away": ("MaxA", "PSA", "B365A", "AvgA", "WHA", "BWA", "IWA"),
}

BEST_OU25_COLUMNS = {
    "over": ("Max>2.5", "P>2.5", "B365>2.5", "Avg>2.5"),
    "under": ("Max<2.5", "P<2.5", "B365<2.5", "Avg<2.5"),
}


def _valid_price(x) -> Optional[float]:
    x = safe_float(x)
    return x if x is not None and x > 1.0 else None


def pick_consistent_market(
    row: pd.Series,
    candidates: Sequence[Sequence[str]],
) -> Tuple[List[Optional[float]], Optional[str]]:
    """Return the first complete odds set, never mixing books within a probability market."""
    for cols in candidates:
        if all(c in row.index for c in cols):
            vals = [_valid_price(row[c]) for c in cols]
            if all(v is not None for v in vals):
                source = str(cols[0]).rstrip("HDA")
                return vals, source
    return [None] * len(candidates[0]), None


def pick_best_price(row: pd.Series, columns: Sequence[str]) -> Optional[float]:
    prices = [_valid_price(row[col]) for col in columns if col in row.index]
    return max((price for price in prices if price is not None), default=None)


def devig(odds: Sequence[Optional[float]], method: str = "power") -> List[Optional[float]]:
    """
    Convert decimal odds to fair probabilities.

    power:
      Solve sum(q_i ** k) = 1 where q_i = 1/odds_i.
      This is generally preferable to proportional normalization for 1X2 because
      it can partially accommodate favourite/longshot bias.

    proportional:
      q_i / sum(q)
    """
    if not odds or any(o is None or o <= 1.0 for o in odds):
        return [None for _ in odds]

    q = np.array([1.0 / float(o) for o in odds], dtype=float)

    if method == "proportional":
        return [float(x) for x in q / q.sum()]

    if method != "power":
        raise ValueError("devig method must be 'power' or 'proportional'")

    # sum(q**k) is monotonically decreasing for 0<q<1.
    lo, hi = 0.01, 10.0
    s_lo = float(np.power(q, lo).sum())
    s_hi = float(np.power(q, hi).sum())

    # Defensive fallback for malformed/very unusual markets.
    if not (s_lo >= 1.0 >= s_hi):
        return [float(x) for x in q / q.sum()]

    for _ in range(80):
        k = (lo + hi) / 2.0
        s = float(np.power(q, k).sum())
        if s > 1.0:
            lo = k
        else:
            hi = k

    fair = np.power(q, (lo + hi) / 2.0)
    fair /= fair.sum()
    return [float(x) for x in fair]


# ---------------------------------------------------------------------------
# Score-matrix consistency
# ---------------------------------------------------------------------------

def reweight_matrix_to_1x2(
    matrix: np.ndarray,
    target: Sequence[float],
) -> np.ndarray:
    """
    Reweight H/D/A regions to target probabilities while preserving the relative
    shape of scorelines inside each region.

    This is the key improvement over simply blending 1X2 after score modelling:
    every downstream market (O/U, scorelines, AH added later) remains derived
    from one internally consistent score matrix.
    """
    target_arr = np.asarray(target, dtype=float)
    from score_probability import valid_matrix
    matrix = valid_matrix(matrix)
    if target_arr.shape != (3,) or not np.isfinite(target_arr).all() or np.any(target_arr < 0) or target_arr.sum() <= 0:
        raise ValueError("target must be [home, draw, away]")
    if not math.isclose(float(target_arr.sum()), 1.0, rel_tol=0, abs_tol=1e-8):
        target_arr = target_arr / target_arr.sum()

    n_h, n_a = matrix.shape
    h_idx = np.arange(n_h)[:, None]
    a_idx = np.arange(n_a)[None, :]
    masks = (h_idx > a_idx, h_idx == a_idx, h_idx < a_idx)

    out = matrix.copy().astype(float)
    current = np.array([float(matrix[m].sum()) for m in masks])

    if np.any(current <= 0):
        return matrix.copy()

    for mask, cur, tgt in zip(masks, current, target_arr):
        out[mask] *= float(tgt / cur)

    out /= out.sum()
    return out


def pinnacle_ou25_reference(row, as_of) -> Tuple[Optional[Dict[str, object]], str]:
    """Pinnacle O/U 2.5 pair for the totals anchor, or the reason none applies.

    Live rows need a fresh, same-event Pinnacle quote; there is no fallback to
    another bookmaker. Pinnacle's main totals line is used when it is exactly
    2.5, otherwise its exact 2.5 pair from the per-event alternate_totals.
    Historical rows (no live odds) use Pinnacle's nominal opening CSV columns,
    as the historical benchmark does.
    """
    from quote_freshness import quote_is_fresh
    if row.get("odds_source") == "The Odds API":
        failures = []
        for field, status, source in (
                ("shadow_pinnacle_totals", "ANCHORED_MAIN", "live_pinnacle"),
                ("pinnacle_alternate_ou25", "ANCHORED_ALTERNATE", "live_pinnacle_alternate")):
            ref = row.get(field)
            if not isinstance(ref, dict) or ref.get("bookmaker") != "pinnacle":
                continue
            if row.get("odds_event_id") and str(ref.get("event_id")) != str(row.get("odds_event_id")):
                failures.append("NOT_ANCHORED_PINNACLE_EVENT_MISMATCH")
                continue
            if not quote_is_fresh(ref.get("updated_at_utc"), as_of):
                failures.append("NOT_ANCHORED_STALE")
                continue
            over, under = _valid_price(ref.get("over")), _valid_price(ref.get("under"))
            if over is None or under is None or not TheOddsAPI._coherent_overround([over, under]):
                failures.append("NOT_ANCHORED_INCOHERENT_PINNACLE_OU25")
                continue
            return {"over": over, "under": under, "updated_at_utc": ref.get("updated_at_utc"),
                    "source": source}, status
        if failures:
            # Report why the main line failed before the alternate's reason.
            return None, failures[0]
        main = row.get("pinnacle_totals_lines")
        if isinstance(main, dict):
            if not quote_is_fresh(main.get("updated_at_utc"), as_of):
                return None, "NOT_ANCHORED_STALE"
            if 2.5 in (main.get("lines") or []):
                return None, "NOT_ANCHORED_INCOHERENT_PINNACLE_OU25"
            return None, "NOT_ANCHORED_PINNACLE_NO_2_5_LINE"
        return None, "NOT_ANCHORED_NO_PINNACLE"
    over, under = _valid_price(row.get("P>2.5")), _valid_price(row.get("P<2.5"))
    if over is None or under is None:
        return None, "NOT_ANCHORED_NO_PINNACLE"
    if not TheOddsAPI._coherent_overround([over, under]):
        return None, "NOT_ANCHORED_INCOHERENT_PINNACLE_OU25"
    return {"over": over, "under": under, "updated_at_utc": None,
            "source": "historical_pinnacle_nominal_opening"}, "ANCHORED_MAIN"


def prediction_from_matrix(
    model: DixonColesModel,
    matrix: np.ndarray,
    meta: Dict[str, object],
    total_lines: Sequence[float] = DEFAULT_TOTAL_LINES,
    top_n_scorelines: int = 20,
) -> Dict[str, object]:
    x12 = model.one_x_two(matrix)
    result: Dict[str, object] = dict(meta)
    result.update({
        "p_home": x12["home"],
        "p_draw": x12["draw"],
        "p_away": x12["away"],
        "fair_home": fair_odds(x12["home"]),
        "fair_draw": fair_odds(x12["draw"]),
        "fair_away": fair_odds(x12["away"]),
        "predicted_1x2": max(x12, key=x12.get),
        "p_btts_yes": float(matrix[1:, 1:].sum()),
        "p_btts_no": float(1.0 - matrix[1:, 1:].sum()),
        "top_scorelines": model.top_scorelines(matrix, n=top_n_scorelines),
        # Persist only the highest-probability exact scores. The complete matrix
        # is still used above for 1X2 and totals calculations, but the low-
        # probability tail is intentionally discarded from serialized outputs.
        "scoreline_distribution": dict(
            model.top_scorelines(matrix, n=top_n_scorelines)
        ),
    })

    for line in total_lines:
        ou = model.over_under(matrix, float(line))
        label = str(line).replace(".", "_")
        result[f"p_over_{label}"] = ou["over"]
        result[f"p_under_{label}"] = ou["under"]
        if ou["push"] > 0:
            result[f"p_push_{label}"] = ou["push"]
        result[f"fair_over_{label}"] = fair_odds(ou["over"])
        result[f"fair_under_{label}"] = fair_odds(ou["under"])
    return result


def market_snapshot(row: pd.Series, devig_method: str = "power") -> Dict[str, object]:
    """Build a market snapshot, preferring dedicated live odds when present."""
    live_ref = [
        _valid_price(row.get("live_ref_home_odds")),
        _valid_price(row.get("live_ref_draw_odds")),
        _valid_price(row.get("live_ref_away_odds")),
    ]
    if all(v is not None for v in live_ref):
        coherent = live_ref
        bookmaker = row.get("live_ref_1x2_bookmaker")
        source = f"The Odds API / {bookmaker}" if bookmaker else "The Odds API"
        best_h = _valid_price(row.get("live_best_home_odds"))
        best_d = _valid_price(row.get("live_best_draw_odds"))
        best_a = _valid_price(row.get("live_best_away_odds"))
    elif row.get("odds_source") == "The Odds API":
        # An unavailable live reference must not silently revive unrelated
        # stored/opening prices from the fixture row.
        coherent, source = [None, None, None], "The Odds API / unavailable reference"
        best_h = best_d = best_a = None
    else:
        coherent, source = pick_consistent_market(row, OPEN_1X2_TRIPLES)
        best_h = pick_best_price(row, BEST_1X2_COLUMNS["home"])
        best_d = pick_best_price(row, BEST_1X2_COLUMNS["draw"])
        best_a = pick_best_price(row, BEST_1X2_COLUMNS["away"])

    fair = devig(coherent, method=devig_method)

    live_ou = [
        _valid_price(row.get("live_ref_over_2_5_odds")),
        _valid_price(row.get("live_ref_under_2_5_odds")),
    ]
    if all(v is not None for v in live_ou):
        ou_odds = live_ou
        bookmaker = row.get("live_ref_ou25_bookmaker")
        ou_source = f"The Odds API / {bookmaker}" if bookmaker else "The Odds API"
        best_over = _valid_price(row.get("live_best_over_2_5_odds"))
        best_under = _valid_price(row.get("live_best_under_2_5_odds"))
    elif row.get("odds_source") == "The Odds API":
        ou_odds, ou_source = [None, None], "The Odds API / unavailable reference"
        best_over = best_under = None
    else:
        ou_odds, ou_source = pick_consistent_market(row, OU25_PAIRS)
        best_over = pick_best_price(row, BEST_OU25_COLUMNS["over"])
        best_under = pick_best_price(row, BEST_OU25_COLUMNS["under"])

    ou_fair = devig(ou_odds, method=devig_method)
    h2h_time = row.get("odds_h2h_last_update_utc") if all(v is not None for v in live_ref) else None
    ou_time = row.get("odds_ou25_last_update_utc") if all(v is not None for v in live_ou) else None

    return {
        "market_source_1x2": source,
        "market_home_odds": best_h,
        "market_draw_odds": best_d,
        "market_away_odds": best_a,
        "market_reference_home_odds": coherent[0],
        "market_reference_draw_odds": coherent[1],
        "market_reference_away_odds": coherent[2],
        "market_reference_1x2_last_update_utc": h2h_time,
        "market_reference_home_last_update_utc": h2h_time,
        "market_reference_draw_last_update_utc": h2h_time,
        "market_reference_away_last_update_utc": h2h_time,
        "market_p_home": fair[0],
        "market_p_draw": fair[1],
        "market_p_away": fair[2],
        "market_source_ou25": ou_source,
        "market_over_2_5_odds": best_over,
        "market_under_2_5_odds": best_under,
        "market_reference_over_2_5_odds": ou_odds[0],
        "market_reference_under_2_5_odds": ou_odds[1],
        "market_reference_over_2_5_last_update_utc": ou_time,
        "market_reference_under_2_5_last_update_utc": ou_time,
        "market_best_over_2_5_last_update_utc": row.get("live_best_over_2_5_last_update_utc"),
        "market_best_under_2_5_last_update_utc": row.get("live_best_under_2_5_last_update_utc"),
        "market_p_over_2_5": ou_fair[0],
        "market_p_under_2_5": ou_fair[1],
    }


def add_value_metrics(pred: Dict[str, object], snapshot: Dict[str, object]) -> None:
    pred.update(snapshot)

    for side in ("home", "draw", "away"):
        model_p = float(pred[f"p_{side}"])
        market_p = snapshot.get(f"market_p_{side}")
        odds = snapshot.get(f"market_{side}_odds")
        pred[f"edge_prob_{side}"] = (
            None if market_p is None else model_p - float(market_p)
        )
        pred[f"ev_{side}"] = ev_decimal(model_p, odds)  # type: ignore[arg-type]

    for side in ("over_2_5", "under_2_5"):
        model_p = float(pred[f"p_{side}"])
        market_p = snapshot.get(f"market_p_{side}")
        odds = snapshot.get(f"market_{side}_odds")
        pred[f"edge_prob_{side}"] = (
            None if market_p is None else model_p - float(market_p)
        )
        pred[f"ev_{side}"] = ev_decimal(model_p, odds)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Evaluation / staking utilities borrowed from the PL research workflow
# ---------------------------------------------------------------------------

def multiclass_log_loss(P: np.ndarray, y: np.ndarray) -> float:
    return float(-np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-12, 1.0))))


def multiclass_brier(P: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean(np.sum((P - np.eye(3)[y]) ** 2, axis=1)))


def accuracy(P: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean(P.argmax(axis=1) == y))


def binary_brier(p: np.ndarray, y: np.ndarray) -> float:
    return float(np.mean((p - y) ** 2))


def reliability_table(P: np.ndarray, y: np.ndarray, bins: int = 10) -> pd.DataFrame:
    p = P.ravel()
    o = np.eye(3)[y].ravel()
    edges = np.linspace(0.0, 1.0, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    rows = []
    for b in range(bins):
        mask = idx == b
        if mask.any():
            rows.append({
                "bin_lo": edges[b],
                "bin_hi": edges[b + 1],
                "n": int(mask.sum()),
                "mean_pred": float(p[mask].mean()),
                "observed": float(o[mask].mean()),
            })
    return pd.DataFrame(rows)


def bootstrap_roi_ci(bets: pd.DataFrame, n: int = 5000, seed: int = 0) -> Tuple[float, float]:
    if bets.empty:
        return (math.nan, math.nan)
    unit_returns = np.where(bets["won"], bets["odds_taken"] - 1.0, -1.0)
    rng = np.random.default_rng(seed)
    means = rng.choice(unit_returns, size=(n, len(unit_returns)), replace=True).mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def simulate_staking(
    bets: pd.DataFrame,
    bankroll0: float,
    mode: str,
    kelly_frac: float,
    max_stake_pct: float,
    flat_pct: float,
) -> pd.DataFrame:
    bets = bets.copy()
    bets["stake"] = 0.0
    bets["pnl"] = 0.0
    bankroll = float(bankroll0)

    if bets.empty:
        return bets

    from staking import kelly_fraction
    for _, group in bets.groupby("date", sort=True):
        start = bankroll
        for i in group.index:
            p = float(bets.at[i, "model_prob"])
            o = float(bets.at[i, "odds_taken"])
            if mode == "kelly":
                full_kelly = max(0.0, kelly_fraction(p, o))
                stake = start * min(kelly_frac * full_kelly, max_stake_pct)
            else:
                stake = bankroll0 * flat_pct
            stake = min(stake, bankroll)
            bets.at[i, "stake"] = stake
            bets.at[i, "pnl"] = stake * (o - 1.0) if bool(bets.at[i, "won"]) else -stake
        bankroll += float(bets.loc[group.index, "pnl"].sum())

    daily = bets.groupby("date")["pnl"].sum().cumsum() + bankroll0
    bets["bankroll_after"] = bets["date"].map(daily)
    return bets


def summarize_bets(bets: pd.DataFrame, bankroll0: float) -> Dict[str, object]:
    if bets.empty:
        return {"n_bets": 0}

    staked = float(bets["stake"].sum())
    equity = pd.concat([
        pd.Series([bankroll0]),
        bets.drop_duplicates("date")["bankroll_after"],
    ]).to_numpy(dtype=float)

    drawdown = float(np.max(1.0 - equity / np.maximum.accumulate(equity)))
    lo, hi = bootstrap_roi_ci(bets)

    return {
        "n_bets": int(len(bets)),
        "hit_rate": float(bets["won"].mean()),
        "avg_odds": float(bets["odds_taken"].mean()),
        "avg_ev_at_bet": float(bets["edge_ev"].mean()),
        "avg_clv": float(bets["clv"].dropna().mean()) if bets["clv"].notna().any() else None,
        "pct_positive_clv": (
            float((bets.loc[bets["clv"].notna(), "clv"] > 0).mean())
            if bets["clv"].notna().any()
            else None
        ),
        "roi_on_stake": float(bets["pnl"].sum() / staked) if staked else None,
        "flat_unit_roi": float(
            np.where(bets["won"], bets["odds_taken"] - 1.0, -1.0).mean()
        ),
        "flat_unit_roi_95ci": [lo, hi],
        "final_bankroll": float(equity[-1]),
        "max_drawdown": drawdown,
    }


def plot_reliability(curves: Dict[str, pd.DataFrame], path: Path) -> None:
    """Optional; pipeline still works without matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.plot([0, 1], [0, 1], "k--", lw=1, label="perfect")
    for name, table in curves.items():
        if not table.empty:
            ax.plot(table["mean_pred"], table["observed"], marker="o", label=name)
    ax.set_xlabel("Predicted probability")
    ax.set_ylabel("Observed frequency")
    ax.set_title("1X2 reliability")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------------
# V2 pipeline
# ---------------------------------------------------------------------------

class FootballValuePipelineV2(FootballValuePipeline):
    def __init__(
        self,
        *args,
        devig_method: str = "power",
        market_weight: float = DEFAULT_MARKET_WEIGHT,
        totals_anchor: bool = True,
        shot_features: bool = True,
        odds_api_key: Optional[str] = None,
        football_data_api_key: Optional[str] = None,
        odds_regions: str = "eu",
        fixture_provider: str = "auto",
        live_odds: bool = True,
        additional_odds_coverage: str = "all",
        domestic_seasons_back: Optional[int] = None,
        **kwargs,
    ):
        cache_dir = kwargs.get("cache_dir", ".football_cache")
        force_refresh = bool(kwargs.get("force_refresh", False))
        if len(args) < 3:  # half_life_days is the base class's third positional
            kwargs.setdefault("half_life_days", DEFAULT_HALF_LIFE_DAYS)
        super().__init__(*args, **kwargs)
        self.totals_anchor = bool(totals_anchor)
        self.shot_features = bool(shot_features)
        self.half_life_tuning = False
        if devig_method not in {"power", "proportional"}:
            raise ValueError("devig_method must be power or proportional")
        if not 0.0 <= market_weight <= 1.0:
            raise ValueError("market_weight must be between 0 and 1")
        if fixture_provider not in {
            "auto", "the-odds-api", "football-data-org", "football-data-uk"
        }:
            raise ValueError("Unsupported fixture_provider")

        self.devig_method = devig_method
        self.market_weight = float(market_weight)
        self.odds_regions = str(odds_regions)
        self.fixture_provider = fixture_provider
        self.live_odds = bool(live_odds)
        if additional_odds_coverage not in {"all", "ranked"}:
            raise ValueError("additional_odds_coverage must be all or ranked")
        if domestic_seasons_back is not None and (isinstance(domestic_seasons_back, bool) or
                not isinstance(domestic_seasons_back, int) or not 1 <= domestic_seasons_back <= 10):
            raise ValueError("domestic_seasons_back must be between 1 and 10")
        self.domestic_seasons_back = domestic_seasons_back
        self.additional_odds_coverage = additional_odds_coverage
        # Per-event BTTS and alternate totals requests consume additional API credits.
        self.extra_event_odds_requests = 0
        self.max_extra_event_odds_requests = 24
        from goal_market_validation import distribute_event_odds_budget
        self.extra_event_odds_quota = distribute_event_odds_budget(list(LEAGUES), 24)
        self.extra_event_odds_by_league = {
            key: 0 for key in self.extra_event_odds_quota
        }

        odds_api_key = odds_api_key or next(
            (value for name in TheOddsAPI.KEY_ENV_NAMES
             if (value := os.getenv(name, "").strip())),
            None,
        )
        football_data_api_key = (
            football_data_api_key or os.getenv("FOOTBALL_DATA_API_KEY")
        )
        self.odds_api = (
            TheOddsAPI(
                odds_api_key,
                cache_dir=cache_dir,
                force_refresh=force_refresh,
                regions=self.odds_regions,
            )
            if odds_api_key
            else None
        )
        self.football_data_org = (
            FootballDataOrg(
                football_data_api_key,
                cache_dir=cache_dir,
                force_refresh=force_refresh,
            )
            if football_data_api_key
            else None
        )

    def _history_for_league(
        self,
        league: LeagueConfig,
        now: datetime,
    ) -> pd.DataFrame:
        """
        Select a competition-appropriate training source.

        Domestic leagues use Football-Data.co.uk's long historical CSVs.
        UCL uses football-data.org Champions League results because a domestic
        league model cannot validly estimate cross-country matchups on its own.
        """
        if league.key == "UEL":
            from europa_training import load
            cached = getattr(self, '_europa_preflight_history', None)
            if cached is not None:
                return cached.copy(deep=True)
            return load(self.source.http.cache_dir, now, force_refresh=self.source.force_refresh)
        seasons_back = (self.seasons_back if league.key == "UCL" else
                        self.domestic_seasons_back or self.seasons_back)
        if league.key == "UCL":
            if self.football_data_org is None:
                self.football_data_org = FootballDataOrg(
                    "", cache_dir=self.source.http.cache_dir, cache_only=True)
            history = self.football_data_org.history(
                league,
                seasons_back=seasons_back,
                now=now,
            )

        else:
            history = self.source.history(
                league, seasons_back=seasons_back, now=now,
            )
        from bbs_integration import combined_training_history
        result = combined_training_history(history, self.source.http.cache_dir,
                                         league.key, now, seasons_back)
        from api_football_integration import augment_history
        result = augment_history(result, self.source.http.cache_dir, league.key, now, seasons_back)
        result.attrs['training_seasons_requested'] = seasons_back
        return result

    def _current_fixtures(
        self,
        league: LeagueConfig,
        now: datetime,
    ) -> pd.DataFrame:
        """Use trusted league-specific endpoints; never silently invent a fallback schedule."""
        providers: List[str]
        if self.fixture_provider == "auto":
            providers = ["the-odds-api", "football-data-org", "football-data-uk"]
        else:
            providers = [self.fixture_provider]

        failures: List[str] = []
        for provider in providers:
            try:
                if provider == "the-odds-api":
                    if self.odds_api is None:
                        failures.append("The Odds API: THE_ODDS_API_KEY not set")
                        continue
                    df = self.odds_api.events(league, self.lookahead_days, now)
                elif provider == "football-data-org":
                    if not league.football_data_org_code:
                        failures.append(f"football-data.org: {league.name} not offered")
                        continue
                    if self.football_data_org is None:
                        failures.append(
                            "football-data.org: FOOTBALL_DATA_API_KEY not set"
                        )
                        continue
                    df = self.football_data_org.fixtures(
                        league, self.lookahead_days, now
                    )
                elif league.key == "UEL":
                    from europa_training import fixtures
                    df = fixtures(self.source.http.cache_dir, now, self.lookahead_days)
                else:
                    df = self.source.fixtures(league, self.lookahead_days, now)

                if not df.empty:
                    from api_football_integration import supplement_fixtures
                    df = supplement_fixtures(df, getattr(self, '_validation_history', pd.DataFrame()),
                        self.source.http.cache_dir, league.key, now, self.lookahead_days)
                    print(
                        f"[{league.key}] fixtures: {df.iloc[0]['fixture_source']} "
                        f"({len(df)} matches)",
                        file=sys.stderr,
                    )
                    return df
                failures.append(f"{provider}: no upcoming fixtures in window")
            except Exception as exc:
                failures.append(f"{provider}: {exc}")

        from api_football_integration import supplement_fixtures
        supplemental = supplement_fixtures(pd.DataFrame(), getattr(self, '_validation_history', pd.DataFrame()),
            self.source.http.cache_dir, league.key, now, self.lookahead_days)
        if not supplemental.empty:
            return supplemental
        warnings.warn(
            f"No upcoming {league.name} fixtures in the {self.lookahead_days}-day window; skipping league. "
            + " | ".join(failures),
            RuntimeWarning,
        )
        return pd.DataFrame()

    def _attach_live_odds(
        self,
        fixtures: pd.DataFrame,
        league: LeagueConfig,
        now: datetime,
    ) -> pd.DataFrame:
        if fixtures.empty or not self.live_odds or self.odds_api is None:
            return fixtures

        try:
            odds_df = self.odds_api.odds(league, self.lookahead_days, now)
        except Exception as exc:
            warnings.warn(
                f"Live odds lookup failed for {league.name}: {exc}",
                RuntimeWarning,
            )
            return fixtures

        if odds_df.empty:
            return fixtures

        result = fixtures.copy()
        odds_rows = odds_df.to_dict("records")
        by_id = {}
        for r in odds_rows:
            if r.get('fixture_id'):
                by_id.setdefault(str(r['fixture_id']), []).append(r)

        by_match: Dict[Tuple[str, str, str], Dict[str, object]] = {}
        for r in odds_rows:
            dt = pd.to_datetime(r.get("_odds_commence_time"), utc=True, errors="coerce")
            if pd.isna(dt):
                continue
            key = (
                dt.date().isoformat(),
                canonical_team_key(str(r.get("_odds_home_team") or "")),
                canonical_team_key(str(r.get("_odds_away_team") or "")),
            )
            by_match.setdefault(key, []).append(r)

        copied_fields = [
            c for c in odds_df.columns
            if not c.startswith("_odds_") and c != "fixture_id"
        ]
        for field in [*copied_fields, "odds_match_method", "odds_event_id"]:
            if field not in result.columns:
                result[field] = None

        for idx, row in result.iterrows():
            match = None
            method = None
            fixture_id = str(row.get("fixture_id") or "")
            if fixture_id in by_id:
                candidates = by_id[fixture_id]
                match = candidates[0] if len(candidates) == 1 else None
                method = "event_id"
            else:
                date = pd.Timestamp(row["Date"]).date().isoformat()
                key = (
                    date,
                    canonical_team_key(str(row["HomeTeam"])),
                    canonical_team_key(str(row["AwayTeam"])),
                )
                candidates = by_match.get(key, [])
                match = candidates[0] if len(candidates) == 1 else None
                if match is not None:
                    method = "date+teams"

            if match is None:
                continue
            # IDs and dates alone cannot establish a safe cross-provider join.
            if any(canonical_team_key(str(row[side])) != canonical_team_key(str(match.get(provider, '')))
                   for side, provider in [('HomeTeam', '_odds_home_team'), ('AwayTeam', '_odds_away_team')]):
                continue
            quote_kickoff = pd.to_datetime(match.get('_odds_commence_time'), utc=True, errors='coerce')
            fixture_kickoff = pd.to_datetime(row.get('kickoff_utc'), utc=True, errors='coerce')
            if pd.isna(quote_kickoff) or (not pd.isna(fixture_kickoff)
                    and abs((quote_kickoff - fixture_kickoff).total_seconds()) > 300):
                continue
            if pd.isna(fixture_kickoff):
                if pd.Timestamp(row['Date']).date() != quote_kickoff.date():
                    continue
                result.at[idx, 'kickoff_utc'] = quote_kickoff.isoformat()
            result.at[idx, 'asian_handicap_offers'] = match.get('asian_handicap_offers', '[]')
            for field in copied_fields:
                result.at[idx, field] = match.get(field)
            result.at[idx, "odds_match_method"] = method
            result.at[idx, "odds_event_id"] = match.get("fixture_id")

        matched = int(result.get("odds_source", pd.Series(dtype=object)).notna().sum())
        print(
            f"[{league.key}] live odds matched: {matched}/{len(result)} fixtures "
            f"(regions={self.odds_regions})",
            file=sys.stderr,
        )
        return result

    @staticmethod
    def _drop_started_fixtures(
        fixtures: pd.DataFrame,
        league: LeagueConfig,
        now: datetime,
    ) -> Tuple[pd.DataFrame, List[Dict[str, object]]]:
        """Remove fixtures whose kickoff is not strictly after now.

        A fixture without a parseable kickoff is kept only when its date is
        after today, because a same-day match may already have been played.
        """
        if fixtures.empty:
            return fixtures, []
        clock = pd.Timestamp(now).tz_convert("UTC") if pd.Timestamp(now).tzinfo else pd.Timestamp(now, tz="UTC")
        keep: List[bool] = []
        started: List[Dict[str, object]] = []
        for _, row in fixtures.iterrows():
            kickoff = pd.to_datetime(row.get("kickoff_utc"), utc=True, errors="coerce")
            if pd.isna(kickoff):
                upcoming = pd.Timestamp(row["Date"]).date() > clock.date()
            else:
                upcoming = kickoff > clock
            keep.append(bool(upcoming))
            if not upcoming:
                started.append({"home_team": str(row["HomeTeam"]), "away_team": str(row["AwayTeam"]),
                                "kickoff_utc": None if pd.isna(kickoff) else kickoff.isoformat(),
                                "fixture_source": row.get("fixture_source")})
        if started:
            warnings.warn(
                f"[{league.key}] excluded {len(started)} fixture(s) with kickoff at or before "
                f"{clock.isoformat()}: "
                + "; ".join(f"{x['home_team']} v {x['away_team']} ({x['kickoff_utc']})" for x in started),
                RuntimeWarning,
            )
        return fixtures.loc[keep].reset_index(drop=True), started

    @staticmethod
    def _drop_unresolved_fixtures(
        model: DixonColesModel,
        fixtures: pd.DataFrame,
        league: LeagueConfig,
    ) -> Tuple[pd.DataFrame, List[Dict[str, object]]]:
        """Fail closed on team identity: a fixture with a team that does not
        resolve to a training name (score >= 90) is excluded, never priced
        with league-average ratings."""
        if fixtures.empty:
            return fixtures, []
        keep: List[bool] = []
        unresolved: List[Dict[str, object]] = []
        for _, row in fixtures.iterrows():
            names = {side: model.resolve_team(str(row[field]))
                     for side, field in (("home", "HomeTeam"), ("away", "AwayTeam"))}
            missing = [side for side, (team, _) in names.items() if team is None]
            keep.append(not missing)
            if missing:
                unresolved.append({"home_team": str(row["HomeTeam"]), "away_team": str(row["AwayTeam"]),
                                   "kickoff_utc": row.get("kickoff_utc"), "unresolved": missing,
                                   **{f"{side}_best_score": score for side, (_, score) in names.items()}})
        if unresolved:
            warnings.warn(
                f"[{league.key}] excluded {len(unresolved)} fixture(s) with a team that has no "
                "training match at score >= 90 (no league-average fallback): "
                + "; ".join(f"{x['home_team']} v {x['away_team']} (unresolved: {', '.join(x['unresolved'])})"
                            for x in unresolved),
                RuntimeWarning,
            )
        return fixtures.loc[keep].reset_index(drop=True), unresolved

    LEGACY_COLUMNS = ('p_home', 'p_draw', 'p_away', 'p_over_1_5', 'p_under_3_5', 'p_btts_yes',
                      'p_over_2_5', 'goal_margin_distribution', 'market_blend_applied',
                      'raw_p_home', 'raw_p_draw', 'raw_p_away', 'market_weight',
                      'lambda_home', 'lambda_away', 'model_home_team', 'model_away_team',
                      'home_name_match_score', 'away_name_match_score')

    def _fit_legacy_model(self, history, now, league):
        """dc-blend50-tuned-half-life-v1 refit for side-by-side grading only."""
        if not getattr(self, 'legacy_comparison', False):
            return None, None
        half_life = getattr(self, '_legacy_half_life', None)
        if half_life is None:
            return None, getattr(self, '_legacy_status', None) or 'UNAVAILABLE_HALF_LIFE_TUNING'
        try:
            legacy = DixonColesModel(half_life_days=half_life, l2=self.l2,
                                     max_goals=self.max_goals).fit(history, as_of=pd.Timestamp(now))
        except (ValueError, RuntimeError) as exc:
            return None, 'UNAVAILABLE_FIT_' + type(exc).__name__
        legacy.league_key = league.key
        return legacy, 'AVAILABLE'

    def _legacy_columns(self, legacy_model, row, status) -> Dict[str, object]:
        """Legacy probabilities beside production; never read by selection or staking."""
        import copy
        out = {'legacy_model_version': LEGACY_MODEL_VERSION, 'legacy_status': status,
               'legacy_half_life_days': getattr(self, '_legacy_half_life', None),
               'legacy_trial_matrix': None, 'legacy_trial_inputs': None,
               **{'legacy_' + k: None for k in self.LEGACY_COLUMNS}}
        if legacy_model is None:
            return out
        legacy = copy.copy(self)
        legacy.market_weight = MODEL_PROFILES[LEGACY_MODEL_VERSION]['market_weight']
        legacy.totals_anchor = legacy.shot_features = False
        legacy._benchmark_trial_enabled = True
        legacy._benchmark_score_matrices = {}
        legacy._totals_shadow_inputs = {}
        legacy.model_version = LEGACY_MODEL_VERSION
        try:
            pred, _ = legacy._predict_row(legacy_model, row)
            key = (str(row['HomeTeam']), str(row['AwayTeam']), str(row.get('kickoff_utc')))
            matrix = legacy._benchmark_score_matrices[key]
            inputs = dict(legacy._totals_shadow_inputs[key])
            if not isinstance(inputs.get('reference'), dict):
                inputs['reference'] = None
            encoded_matrix = json.dumps(matrix.tolist(), allow_nan=False)
            encoded_inputs = json.dumps(inputs, allow_nan=False)
        except (ValueError, RuntimeError, TypeError, KeyError) as exc:
            out['legacy_status'] = 'UNAVAILABLE_PREDICTION_' + type(exc).__name__
            return out
        out.update({'legacy_' + k: pred.get(k) for k in self.LEGACY_COLUMNS})
        out['legacy_trial_matrix'] = encoded_matrix
        out['legacy_trial_inputs'] = encoded_inputs
        return out

    def _model_version(self) -> str:
        if getattr(self, "model_version", None):
            return self.model_version
        if getattr(self, "half_life_days", None) is None or getattr(self, "market_weight", None) is None:
            return CUSTOM_MODEL_VERSION + "-unspecified"
        return model_version_for(
            market_weight=self.market_weight, half_life_days=self.half_life_days,
            half_life_tuning=getattr(self, "half_life_tuning", False),
            totals_anchor=getattr(self, "totals_anchor", False),
            shot_features=getattr(self, "shot_features", False))

    def _predict_row(
        self,
        model: DixonColesModel,
        row: pd.Series,
    ) -> Tuple[Dict[str, object], Dict[str, float]]:
        home, away = str(row["HomeTeam"]), str(row["AwayTeam"])
        matrix, meta = model.score_matrix(home, away)

        from asian_handicap import margins
        raw_margins = margins(matrix)
        raw_x12 = model.one_x_two(matrix)
        raw_over_1_5 = model.over_under(matrix, 1.5)["over"]
        raw_under_3_5 = model.over_under(matrix, 3.5)["under"]
        raw_btts_yes = float(matrix[1:, 1:].sum())
        control = {}
        snapshot = market_snapshot(row, devig_method=self.devig_method)
        market_probs = [
            snapshot["market_p_home"],
            snapshot["market_p_draw"],
            snapshot["market_p_away"],
        ]

        blend_applied = False
        if self.market_weight > 0 and all(p is not None for p in market_probs):
            target = (
                (1.0 - self.market_weight)
                * np.array([raw_x12["home"], raw_x12["draw"], raw_x12["away"]])
                + self.market_weight * np.array(market_probs, dtype=float)
            )
            matrix = reweight_matrix_to_1x2(matrix, target)
            blend_applied = True

        anchor = {"totals_anchor_applied": False, "totals_anchor_status": "DISABLED",
                  "totals_anchor_scale": None, "totals_anchor_target_over_2_5": None,
                  "totals_anchor_reference_over_odds": None, "totals_anchor_reference_under_odds": None,
                  "totals_anchor_reference_last_update_utc": None, "totals_anchor_reference_source": None,
                  "unanchored_p_over_2_5": model.over_under(matrix, 2.5)["over"]}
        if getattr(self, "totals_anchor", False):
            reference, anchor["totals_anchor_status"] = pinnacle_ou25_reference(
                row, datetime.now(timezone.utc))
            if reference is not None:
                # Same constrained scaling as the benchmark's totals_opening_anchor:
                # fitted rho kept, production H/D/A re-imposed exactly.
                from historical_benchmark import anchor_totals
                hda = model.one_x_two(matrix)
                target_over = float(devig([reference["over"], reference["under"]], self.devig_method)[0])
                anchor.update(totals_anchor_target_over_2_5=target_over,
                    totals_anchor_reference_over_odds=reference["over"],
                    totals_anchor_reference_under_odds=reference["under"],
                    totals_anchor_reference_last_update_utc=reference["updated_at_utc"],
                    totals_anchor_reference_source=reference["source"])
                try:
                    matrix, scale = anchor_totals(
                        float(meta["lambda_home"]), float(meta["lambda_away"]), float(model.rho),
                        [hda["home"], hda["draw"], hda["away"]], target_over, model.max_goals,
                        tail_bounded=bool(meta.get("score_engine_version")))
                    anchor.update(totals_anchor_applied=True, totals_anchor_scale=scale)
                except ValueError:
                    anchor["totals_anchor_status"] = "NOT_ANCHORED_SOLVER_FAILED"

        if getattr(self, '_benchmark_trial_enabled', False):
            self._benchmark_score_matrices[(home, away, str(row.get('kickoff_utc')))] = matrix.copy()
            if hasattr(self, '_totals_shadow_inputs'):
                self._totals_shadow_inputs[(home, away, str(row.get('kickoff_utc')))] = {'lambda_home': meta['lambda_home'], 'lambda_away': meta['lambda_away'], 'rho': float(model.rho), 'max_goals': matrix.shape[0]-1, 'score_engine_version': meta.get('score_engine_version'), 'reference': row.get('shadow_pinnacle_totals')}
        pred = prediction_from_matrix(model, matrix, meta)
        # Archive the complete final grid, after blending and totals anchoring.
        # Diagnostic consumers must never reconstruct it from raw lambdas/top scores.
        pred['score_matrix_json'] = json.dumps(matrix.tolist(), separators=(',', ':'), allow_nan=False)
        pred['score_matrix_version'] = 'published-score-matrix-v1'
        pred['goal_margin_distribution'] = margins(matrix)
        pred['raw_goal_margin_distribution'] = raw_margins
        from team_research import form_history, history_team
        # Each side's own history under its training name ("Hull" for "Hull City"),
        # from reviewed aliases only; the model's fuzzy fallback is not used here.
        history_names = {side: history_team(name, model.teams, model.league_key)
                         for side, name in (('home', home), ('away', away))}
        if history_names['home'] is not None and history_names['home'] == history_names['away']:
            history_names = {'home': None, 'away': None}
        pred['research_history_json'] = json.dumps(form_history(
            getattr(self, '_validation_history', None), home, away,
            model.training_as_of or pd.Timestamp.now(tz='UTC'), names=history_names), sort_keys=True)
        pred["raw_p_home"] = raw_x12["home"]
        pred["raw_p_draw"] = raw_x12["draw"]
        pred["raw_p_away"] = raw_x12["away"]
        pred["raw_p_over_1_5"] = raw_over_1_5
        pred["raw_p_under_3_5"] = raw_under_3_5
        pred["raw_p_btts_yes"] = raw_btts_yes
        if model.league_key == "UEL":
            for side, name in (("home", home), ("away", away)):
                resolved, _ = model.resolve_team(name)
                pred[side+"_training_matches"] = model.team_training_counts.get(resolved, 0)
        pred.update(control)
        from double_chance import probabilities as double_chance_probabilities
        pred.update(double_chance_probabilities(pred))
        pred["market_weight"] = self.market_weight if blend_applied else 0.0
        pred["market_blend_applied"] = blend_applied
        pred.update(anchor)
        pred["model_version"] = self._model_version()
        quotes = row.get("bet365_pinnacle_quotes")
        pred["bet365_pinnacle_quotes"] = quotes if isinstance(quotes, str) else "[]"
        pred['asian_handicap_offers'] = row.get('asian_handicap_offers', '[]')
        edge_quotes = row.get('price_edge_quotes')
        pred['price_edge_quotes'] = edge_quotes if isinstance(edge_quotes, str) else '[]'
        add_value_metrics(pred, snapshot)
        primary = row.get("_main_over_1_5_offers")
        if isinstance(primary, (list, tuple)):
            pred.update(TheOddsAPI._goal_quote_fields(
                "over_1_5", primary, as_of=datetime.now(timezone.utc)))

        # Preserve the independent Dixon-Coles signal for bet-value auditing.
        # Blended EV uses market-informed probabilities and can look less
        # advantageous mechanically even when forecast calibration improves.
        for side in ("home", "draw", "away"):
            raw_p = float(raw_x12[side])
            market_p = snapshot.get(f"market_p_{side}")
            price = snapshot.get(f"market_{side}_odds")
            pred[f"raw_edge_prob_{side}"] = (
                None if market_p is None else raw_p - float(market_p)
            )
            pred[f"raw_ev_{side}"] = ev_decimal(raw_p, price)

        score_dist = pred.pop("scoreline_distribution")
        return pred, score_dist  # type: ignore[return-value]

    def run_league(
        self,
        league_key: str,
        now: Optional[datetime] = None,
    ):
        if league_key not in LEAGUES:
            raise KeyError(f"Unknown league {league_key!r}. Choose from {list(LEAGUES)}")

        league = LEAGUES[league_key]
        now = now or datetime.now(timezone.utc)

        history = self._history_for_league(
            league,
            now=now,
        )
        # The master heads-up's league table (display only) reads this same training history.
        if league.key not in ('UCL', 'UEL'):
            self._heads_up_histories = {**getattr(self, '_heads_up_histories', {}), league.name: history}

        # Bind validation to the same immutable input frame used for this fit.
        self._validation_history = history.copy(deep=True)
        model = DixonColesModel(
            half_life_days=self.half_life_days,
            l2=self.l2,
            max_goals=self.max_goals,
            shot_features=getattr(self, 'shot_features', False),
        ).fit(history, as_of=pd.Timestamp(now))
        model.league_key = league.key
        legacy_model, legacy_status = self._fit_legacy_model(history, now, league)
        from elo_ratings import diagnostics as elo_diagnostics, fit_history, fixture_features
        elo = fit_history(history)

        if getattr(self, '_benchmark_trial_enabled', False):
            self._benchmark_score_matrices = {}
        fixtures = self._current_fixtures(league, now)
        fixtures = self._attach_live_odds(fixtures, league, now)
        fixtures, started = self._drop_started_fixtures(fixtures, league, now)
        fixtures, unresolved = self._drop_unresolved_fixtures(model, fixtures, league)

        from goal_market_validation import training_fingerprint
        from bbs_integration import training_provenance
        diagnostics = {
            "league": league.name,
            "training_matches": model.training_matches,
            "training_seasons_requested": history.attrs.get("training_seasons_requested"),
            "training_seasons_loaded": sorted(history["Season"].astype(str).unique().tolist()) if "Season" in history else [],
            "training_sha256": training_fingerprint(history),
            "training_as_of_utc": now.astimezone(timezone.utc).isoformat(),
            "training_data_provenance": training_provenance(history),
            "model_version": self._model_version(),
            "totals_anchor_enabled": getattr(self, "totals_anchor", False),
            "shot_features_model": getattr(model, 'shot_features_report', {}),
            "training_end": None if model.training_end is None else str(model.training_end.date()),
            "fit_success": bool(model.fit_result.success) if model.fit_result is not None else False,
            "objective": float(model.fit_result.fun) if model.fit_result is not None else None,
            "base": model.base,
            "home_adv": model.home_adv,
            "rho": model.rho,
            "half_life_days": model.half_life_days,
            "xi_per_day": math.log(2.0) / model.half_life_days,
            "max_goals": model.max_goals,
            "devig_method": self.devig_method,
            "market_weight": self.market_weight,
            "elo_ratings": elo_diagnostics(elo),
            "training_data_health": self._training_health(league, model, now),
            "training_source": (
                "football-data.org"
                if league.key == "UCL"
                else "verified .football_cache/europa/training.json" if league.key == "UEL"
                else "Football-Data.co.uk"
            ),
            "fixture_provider_mode": self.fixture_provider,
            "fixture_sources": sorted(
                str(x) for x in fixtures.get("fixture_source", pd.Series(dtype=object)).dropna().unique()
            ),
            "the_odds_api_enabled": self.odds_api is not None,
            "odds_regions": self.odds_regions if self.odds_api is not None else None,
            "live_odds_matched": int(
                fixtures.get("odds_source", pd.Series(dtype=object)).notna().sum()
            ),
            "excluded_started_fixtures": started,
            "excluded_unresolved_team_fixtures": unresolved,
            "additional_event_odds_calls_used_before_this_league": self.extra_event_odds_requests,
            "additional_event_odds_calls_budget": (self.max_extra_event_odds_requests
                if self.additional_odds_coverage == "ranked" else None),
            "additional_event_odds_league_quota": (self.extra_event_odds_quota.get(league.key, 0)
                if self.additional_odds_coverage == "ranked" else None),
        }

        if fixtures.empty:
            return pd.DataFrame(), diagnostics, {}

        records: List[Dict[str, object]] = []
        scorelines: Dict[str, Dict[str, float]] = {}

        # Predict all fixtures first. Ranked mode prioritizes limited requests;
        # full coverage requests every linked fixture within the shortlist window.
        prepared = [
            (row.to_dict(), *self._predict_row(model, row))
            for _, row in fixtures.iterrows()
        ]
        if getattr(self, 'legacy_comparison', False):
            # Same fixtures, same odds snapshot, same run; comparison columns only.
            for (_, row), (_, pred, _) in zip(fixtures.iterrows(), prepared):
                pred.update(self._legacy_columns(legacy_model, row, legacy_status))
        from goal_market_validation import prioritized_additional_events

        quota = max(
            0, self.extra_event_odds_quota.get(league.key, 0)
            - self.extra_event_odds_by_league.get(league.key, 0)
        )
        full_coverage = self.additional_odds_coverage == "all"
        # UCL/UEL, once a day within the pinnapi budget: per-event markets 48 hours ahead (european_alternates).
        window, extended = None, set()
        import european_alternates
        if league.key in european_alternates.LEAGUES:
            pairs = [(row, pred) for row, pred, _ in prepared]
            extended = (set(prioritized_additional_events(pairs, len(prepared), as_of=now, coverage="all",
                                                          hours=european_alternates.HOURS))
                        - set(prioritized_additional_events(pairs, len(prepared), as_of=now, coverage="all")))
            if extended and self._european_alternates(now).allow(league.key, len(extended)):
                window = european_alternates.HOURS
            else:
                extended = set()
        eligible = prioritized_additional_events(
            [(row, pred) for row, pred, _ in prepared], len(prepared),
            as_of=now, coverage="all", hours=window
        )
        positions = prioritized_additional_events(
            [(row, pred) for row, pred, _ in prepared], quota,
            as_of=now, coverage=self.additional_odds_coverage, hours=window
        )
        coverage_rows = []
        selected = set(positions)
        for idx, (row, pred, _) in enumerate(prepared):
            coverage_row = {
                "fixture_id": row.get("fixture_id"), "event_id": row.get("odds_event_id"),
                "home_team": row.get("HomeTeam"), "away_team": row.get("AwayTeam"),
                "kickoff_utc": str(row.get("kickoff_utc")),
                "status": "NOT_REQUESTED_OUTSIDE_WINDOW_OR_UNLINKED",
                "home_draw_quote": False, "draw_away_quote": False, "home_away_quote": False,
            }
            coverage_rows.append(coverage_row)
            if idx not in eligible:
                continue
            if self.odds_api is None:
                coverage_row["status"] = "NOT_REQUESTED_API_UNAVAILABLE"
                continue
            if idx not in selected or (not full_coverage and
                    self.extra_event_odds_requests >= self.max_extra_event_odds_requests):
                coverage_row["status"] = "NOT_REQUESTED_RANKING_OR_BUDGET"
                continue
            # Zero-credit guard: extra coverage is optional and runs while any Odds API
            # credits remain. With the provider switch on, the providers decide instead.
            from odds_api_usage import UsageLedger
            usage = getattr(self.odds_api, 'usage', None)
            if (isinstance(usage, UsageLedger) and _active_router(self.odds_api) is None
                    and not usage.allows_optional()):
                coverage_row["status"] = "NOT_REQUESTED_LOW_CREDITS"
                continue
            event_id = row["odds_event_id"]
            if idx in extended:  # the 48-hour step's own request, counted against its budget
                coverage_row["window_hours"] = european_alternates.HOURS
                self._european_alternates(now).count(league.key)
            self.extra_event_odds_requests += 1
            self.extra_event_odds_by_league[league.key] = (
                self.extra_event_odds_by_league.get(league.key, 0) + 1
            )
            try:
                primary = row.get("_main_over_1_5_offers")
                extra = self.odds_api.extra_markets_for_event(league, event_id,
                    main_over_1_5_offers=primary if isinstance(primary, (list, tuple)) else None)
                identity = extra.pop('_asian_handicap_identity', None)
                valid_identity = isinstance(identity,dict) and all(canonical_team_key(str(identity.get(k,''))) == canonical_team_key(str(row[field])) for k,field in [('home_team','HomeTeam'),('away_team','AwayTeam')])
                event_kick = pd.to_datetime((identity or {}).get('commence_time'),utc=True,errors='coerce')
                row_kick = pd.to_datetime(row.get('kickoff_utc'),utc=True,errors='coerce')
                identity_rejected = (not valid_identity or pd.isna(event_kick) or pd.isna(row_kick)
                                     or abs((event_kick-row_kick).total_seconds()) > 300)
                alternate = extra.pop('pinnacle_alternate_ou25', None)
                if (alternate is not None and not identity_rejected and getattr(self, 'totals_anchor', False)
                        and pred.get('totals_anchor_status') != 'ANCHORED_MAIN'):
                    # Anchoring needs the per-event alternate line: re-predict
                    # this fixture with it, keeping the legacy comparison columns.
                    anchored, score_dist = self._predict_row(
                        model, pd.Series({**row, 'pinnacle_alternate_ou25': alternate}))
                    anchored.update({k: v for k, v in pred.items() if k.startswith('legacy_')})
                    pred.clear()
                    pred.update(anchored)
                    prepared[idx] = (row, pred, score_dist)
                if 'asian_handicap_offers' in extra:
                    if identity_rejected:
                        extra['asian_handicap_offers'] = '[]'
                        coverage_row['asian_handicap_status'] = 'EVENT_IDENTITY_REJECTED'
                    import asian_handicap
                    merged = json.loads(pred.get('asian_handicap_offers') or '[]')+json.loads(extra['asian_handicap_offers'])
                    unique = {(x['side'], x['line'], x['bookmaker'], x.get('market_key') == 'draw_no_bet'):x for x in sorted(merged,key=lambda x:(x['last_update_utc'],x['price']))}
                    extra['asian_handicap_offers'] = json.dumps(list(unique.values()),sort_keys=True)
                if 'price_edge_quotes' in extra:
                    from price_edge_shortlist import merge_quotes as merge_price_edge
                    extra['price_edge_quotes'] = merge_price_edge(
                        pred.get('price_edge_quotes'), [] if identity_rejected else extra['price_edge_quotes'])
                pred.update(extra)
                ah = json.loads(pred.get('asian_handicap_offers') or '[]')
                coverage_row['asian_handicap_quotes'] = len(ah)
                coverage_row['asian_handicap_bookmakers'] = sorted({x['bookmaker'] for x in ah})
                coverage_row['asian_handicap_status'] = 'QUOTES_AVAILABLE' if ah else 'NO_SUPPORTED_HANDICAP_QUOTES'
                coverage_row["home_draw_quote"] = bool(extra.get("market_home_draw_odds"))
                coverage_row["draw_away_quote"] = bool(extra.get("market_draw_away_odds"))
                coverage_row["home_away_quote"] = bool(extra.get("market_home_away_odds"))
                coverage_row["status"] = (
                    "RECEIVED_VALID_DC_QUOTES" if coverage_row["home_draw_quote"] and
                    coverage_row["draw_away_quote"] else "RESPONSE_WITHOUT_VALID_DC_QUOTES"
                )
                coverage_row["dc_bookmakers"] = extra.get("market_home_draw_bookmakers", 0)
            except Exception as exc:
                coverage_row["status"] = "REQUEST_FAILED"
                # Do not persist exception URLs, which may contain credentials.
                coverage_row["error_type"] = type(exc).__name__
                from odds_provider_health import OddsProviderError
                if isinstance(exc, OddsProviderError):
                    coverage_row['provider_category'] = exc.category
                    coverage_row['provider_attempts'] = exc.attempts
                warnings.warn(f"Additional odds missing for {event_id}: {exc}", RuntimeWarning)
        for coverage_row, (_, pred, _) in zip(coverage_rows, prepared):
            coverage_row["over_1_5_quote"] = _valid_price(pred.get("market_over_1_5_odds")) is not None
            coverage_row["over_1_5_bookmakers"] = pred.get("market_over_1_5_bookmakers", 0)
        diagnostics["over_1_5_in_window_quote_fixtures"] = sum(
            bool(coverage_rows[i]["over_1_5_quote"]) for i in eligible)
        credit_health = getattr(self.odds_api, 'credit_exhaustion', None)
        if isinstance(credit_health, dict):
            diagnostics['odds_provider_health'] = credit_health
        diagnostics["additional_odds_coverage_mode"] = self.additional_odds_coverage
        diagnostics["additional_odds_coverage"] = coverage_rows
        diagnostics["additional_odds_in_window_linked_fixtures"] = len(eligible)
        diagnostics["additional_odds_unrequested_linked_fixtures"] = sum(
            coverage_rows[i]["status"].startswith("NOT_REQUESTED") for i in eligible
        )
        diagnostics["additional_event_odds_hard_cap_applies"] = not full_coverage
        diagnostics["additional_event_odds_calls_this_league"] = (
            self.extra_event_odds_by_league.get(league.key, 0)
        )

        import count_markets
        if any(league.key in keys for keys in count_markets.LEAGUES.values()):
            # Corner/card totals from the committed six seasons, as validated.
            count_history = count_markets.load_history(self.source.http.cache_dir, league.football_data_div)
            pairs = [(pred.get("model_home_team"), pred.get("model_away_team")) for _, pred, _ in prepared]
            for (_, pred, _), forecast in zip(prepared, count_markets.forecast_fixtures(count_history, league.key, pairs)):
                pred["count_model"] = json.dumps(forecast, sort_keys=True) if forecast else None

        for row, pred, score_dist in prepared:
            home, away = str(row["HomeTeam"]), str(row["AwayTeam"])
            match_id = f"{row['Date'].date()}__{home}__{away}"
            scorelines[match_id] = score_dist

            top_scores = pred.get("top_scorelines", [])
            pred["top_scorelines"] = json.dumps(
                [{"score": s, "p": round(float(p), 8)} for s, p in top_scores],
                separators=(",", ":"),
            )

            records.append({
                "league": league.name,
                "date": row["Date"].date().isoformat(),
                "kickoff_utc": row.get("kickoff_utc"),
                "home_team": home,
                "away_team": away,
                "fixture_source": row.get("fixture_source", "unknown"),
                "fixture_id": row.get("fixture_id"),
                "odds_source": row.get("odds_source"),
                # Which odds provider supplied the schedule and the main odds (switch on only; the per-event
                # markets' provider, odds_extra_markets_provider, comes with them below). Reporting only.
                **{k: row[k] for k in ("odds_schedule_provider", "odds_provider") if isinstance(row.get(k), str)},
                "odds_match_method": row.get("odds_match_method"),
                "odds_event_id": row.get("odds_event_id"),
                "odds_last_update_utc": row.get("odds_last_update_utc"),
                "odds_h2h_last_update_utc": row.get("odds_h2h_last_update_utc"),
                "market_best_home_last_update_utc": row.get("live_best_home_last_update_utc"),
                "market_best_draw_last_update_utc": row.get("live_best_draw_last_update_utc"),
                "market_best_away_last_update_utc": row.get("live_best_away_last_update_utc"),
                "odds_bookmakers_1x2": row.get("odds_bookmakers_1x2"),
                "odds_bookmakers_ou25": row.get("odds_bookmakers_ou25"),
                "best_home_bookmaker": row.get("live_best_home_bookmaker"),
                "best_draw_bookmaker": row.get("live_best_draw_bookmaker"),
                "best_away_bookmaker": row.get("live_best_away_bookmaker"),
                "best_over_2_5_bookmaker": row.get("live_best_over_2_5_bookmaker"),
                "best_under_2_5_bookmaker": row.get("live_best_under_2_5_bookmaker"),
                **pred,
                "training_data_status": diagnostics['training_data_health']['status'],
                "training_cutoff": diagnostics['training_end'],
                "training_refresh_warning": diagnostics['training_data_health'].get('refresh_warning')
                    or diagnostics['training_data_health'].get('last_refresh_error_reason')
                    or diagnostics['training_data_health'].get('last_refresh_error'),
                # Informational ratings on the resolved training names.
                **fixture_features(elo, pred.get("model_home_team"), pred.get("model_away_team")),
            })

        diagnostics['totals_anchor_fixtures'] = dict(Counter(
            str(r.get('totals_anchor_status')) for r in records))
        diagnostics['shot_features_applied_fixtures'] = sum(r.get('shot_features_applied') is True for r in records)
        diagnostics['goal_rate_features_used'] = dict(Counter(str(r.get('goal_rate_features_used', 'none')) for r in records))
        diagnostics['legacy_comparison_status'] = dict(Counter(str(r.get('legacy_status')) for r in records))
        return pd.DataFrame(records), diagnostics, scorelines

    def _european_alternates(self, now):
        """This run's UCL/UEL 48-hour step (one per run), seeded from the committed usage log."""
        step = getattr(self, '_european_step', None)
        if step is None:
            import european_alternates
            from odds_api_usage import read_log
            step = european_alternates.Step(read_log(Path(__file__).resolve().parent), now,
                                            routed=_active_router(self.odds_api) is not None)
            self._european_step = step
        return step

    def backtest_league(
        self,
        league_key: str,
        test_start: Optional[str] = None,
        step_days: int = 28,
        min_train: int = 500,
        min_edge: float = 0.05,
        max_edge: float = 0.25,
        min_prob: float = 0.10,
        max_odds: float = 8.0,
        bankroll: float = 1000.0,
        staking: str = "kelly",
        kelly_frac: float = 0.25,
        max_stake_pct: float = 0.02,
        flat_pct: float = 0.01,
        now: Optional[datetime] = None,
        history_override: Optional[pd.DataFrame] = None,
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, object], pd.DataFrame]:
        """
        Walk-forward historical evaluation.

        Opening prices are allowed as bet-time information.
        Closing prices are NEVER fed into predictions; they are evaluation-only.
        """
        if league_key not in LEAGUES:
            raise KeyError(league_key)
        league = LEAGUES[league_key]
        now = now or datetime.now(timezone.utc)

        hist = (history_override.copy(deep=True) if history_override is not None else
                self._history_for_league(league, now=now)).sort_values("Date").reset_index(drop=True)

        if test_start:
            start = pd.Timestamp(test_start)
        elif league.key == "UEL" and len(hist) > min_train:
            # Use every eligible later fixture after the declared warm-up.
            # Starting at the final third wastes scarce cross-country history.
            start = pd.Timestamp(hist.iloc[min_train]["Date"]).normalize()
        else:
            # Default: evaluate roughly the last third while retaining substantial training history.
            start = pd.Timestamp(hist["Date"].quantile(0.67)).normalize()

        if start <= hist["Date"].min():
            raise ValueError("test_start must leave historical matches for training")

        end = hist["Date"].max() + pd.Timedelta(days=1)
        edges = list(pd.date_range(start, end, freq=f"{int(step_days)}D"))
        if not edges or edges[0] != start:
            edges = [start] + edges
        if edges[-1] < end:
            edges.append(end)

        rows: List[Dict[str, object]] = []
        from goal_market_validation import enrich_historical_goal_markets

        for s, e in zip(edges[:-1], edges[1:]):
            train = hist[hist["Date"] < s]
            test = hist[(hist["Date"] >= s) & (hist["Date"] < e)]

            if test.empty or len(train) < min_train:
                continue

            model = DixonColesModel(
                half_life_days=self.half_life_days,
                l2=self.l2,
                max_goals=self.max_goals,
                shot_features=getattr(self, 'shot_features', False),
            ).fit(train, as_of=s)
            model.league_key = league.key

            for _, row in test.iterrows():
                if league.key == "UEL" and any(model.team_training_counts.get(model.resolve_team(str(row[s]))[0], 0) < 6 for s in ("HomeTeam", "AwayTeam")):
                    continue
                pred, _ = self._predict_row(model, row)

                if row["FTHG"] > row["FTAG"]:
                    y = 0
                elif row["FTHG"] == row["FTAG"]:
                    y = 1
                else:
                    y = 2

                open_ref, open_src = pick_consistent_market(row, OPEN_1X2_TRIPLES)
                close_ref, close_src = pick_consistent_market(row, CLOSE_1X2_TRIPLES)
                p_open = devig(open_ref, self.devig_method)
                p_close = devig(close_ref, self.devig_method)

                best = [
                    pick_best_price(row, BEST_1X2_COLUMNS["home"]),
                    pick_best_price(row, BEST_1X2_COLUMNS["draw"]),
                    pick_best_price(row, BEST_1X2_COLUMNS["away"]),
                ]

                rows.append({
                    "date": pd.Timestamp(row["Date"]).date().isoformat(),
                    "home_team": row["HomeTeam"],
                    "away_team": row["AwayTeam"],
                    "actual_class": y,
                    "goal_margin_distribution": pred['goal_margin_distribution'],
                    "raw_goal_margin_distribution": pred['raw_goal_margin_distribution'],
                    "home_goals": int(row["FTHG"]),
                    "away_goals": int(row["FTAG"]),
                    "p_home": pred["p_home"],
                    "p_draw": pred["p_draw"],
                    "p_away": pred["p_away"],
                    "raw_p_home": pred["raw_p_home"],
                    "raw_p_draw": pred["raw_p_draw"],
                    "raw_p_away": pred["raw_p_away"],
                    "p_over_0_5": pred["p_over_0_5"],
                    "p_under_0_5": pred["p_under_0_5"],
                    "p_over_2_5": pred["p_over_2_5"],
                    "p_under_2_5": pred["p_under_2_5"],
                    "p_over_4_5": pred["p_over_4_5"],
                    "p_under_4_5": pred["p_under_4_5"],
                    "actual_over_2_5": int(int(row["FTHG"]) + int(row["FTAG"]) >= 3),
                    **enrich_historical_goal_markets(row, pred),
                    "open_source": open_src,
                    "close_source": close_src,
                    "open_home": open_ref[0],
                    "open_draw": open_ref[1],
                    "open_away": open_ref[2],
                    "close_home": close_ref[0],
                    "close_draw": close_ref[1],
                    "close_away": close_ref[2],
                    "open_p_home": p_open[0],
                    "open_p_draw": p_open[1],
                    "open_p_away": p_open[2],
                    "close_p_home": p_close[0],
                    "close_p_draw": p_close[1],
                    "close_p_away": p_close[2],
                    "best_home": best[0],
                    "best_draw": best[1],
                    "best_away": best[2],
                })

        bt = pd.DataFrame(rows)
        if bt.empty:
            return bt, pd.DataFrame(), {"n_predictions": 0}, pd.DataFrame()

        y = bt["actual_class"].to_numpy(dtype=int)
        P = bt[["p_home", "p_draw", "p_away"]].to_numpy(dtype=float)

        metrics: Dict[str, object] = {
            "league": league.name,
            "test_start": str(start.date()),
            "n_predictions": int(len(bt)),
            "model_log_loss": multiclass_log_loss(P, y),
            "model_brier": multiclass_brier(P, y),
            "model_accuracy": accuracy(P, y),
            "over_2_5_brier": binary_brier(
                bt["p_over_2_5"].to_numpy(dtype=float),
                bt["actual_over_2_5"].to_numpy(dtype=int),
            ),
            "devig_method": self.devig_method,
            "market_weight": self.market_weight,
        }

        close_cols = ["close_p_home", "close_p_draw", "close_p_away"]
        close_mask = bt[close_cols].notna().all(axis=1).to_numpy()
        open_cols = ["open_p_home", "open_p_draw", "open_p_away"]
        open_mask = bt[open_cols].notna().all(axis=1).to_numpy()

        if open_mask.any():
            P_open = bt.loc[open_mask, open_cols].to_numpy(dtype=float)
            y_open = y[open_mask]
            metrics.update({
                "opening_market_n": int(open_mask.sum()),
                "opening_market_log_loss": multiclass_log_loss(P_open, y_open),
                "opening_market_brier": multiclass_brier(P_open, y_open),
            })

        if close_mask.any():
            P_close = bt.loc[close_mask, close_cols].to_numpy(dtype=float)
            y_close = y[close_mask]
            metrics.update({
                "closing_market_n": int(close_mask.sum()),
                "closing_market_log_loss": multiclass_log_loss(P_close, y_close),
                "closing_market_brier": multiclass_brier(P_close, y_close),
                "model_minus_closing_log_loss": (
                    multiclass_log_loss(P[close_mask], y_close)
                    - multiclass_log_loss(P_close, y_close)
                ),
            })

        # Reliability table for model probabilities.
        rel = reliability_table(P, y)

        # At most one 1X2 bet per match: highest positive EV after filters.
        bets: List[Dict[str, object]] = []
        labels = ("H", "D", "A")
        prob_cols = ("p_home", "p_draw", "p_away")
        price_cols = ("best_home", "best_draw", "best_away")
        close_prob_cols = ("close_p_home", "close_p_draw", "close_p_away")

        for _, r in bt.iterrows():
            candidates = []
            for j, (label, pc, oc, cc) in enumerate(
                zip(labels, prob_cols, price_cols, close_prob_cols)
            ):
                p = _valid_price(r[oc])
                if p is None:
                    continue
                model_prob = float(r[pc])
                edge_ev = model_prob * p - 1.0
                if (
                    model_prob >= min_prob
                    and p <= max_odds
                    and min_edge <= edge_ev <= max_edge
                ):
                    candidates.append((edge_ev, j, label, model_prob, p, cc))

            if not candidates:
                continue

            edge_ev, j, label, model_prob, odds_taken, close_prob_col = max(candidates)
            cp = r[close_prob_col]
            close_prob = None if pd.isna(cp) else float(cp)
            clv = None if close_prob is None else odds_taken * close_prob - 1.0

            bets.append({
                "date": r["date"],
                "home_team": r["home_team"],
                "away_team": r["away_team"],
                "selection": label,
                "model_prob": model_prob,
                "odds_taken": odds_taken,
                "edge_ev": edge_ev,
                "closing_fair_prob": close_prob,
                "clv": clv,
                "won": int(r["actual_class"]) == j,
            })

        bets_df = pd.DataFrame(bets)
        if not bets_df.empty:
            bets_df = simulate_staking(
                bets_df,
                bankroll0=bankroll,
                mode=staking,
                kelly_frac=kelly_frac,
                max_stake_pct=max_stake_pct,
                flat_pct=flat_pct,
            )
        metrics["bet_summary"] = summarize_bets(bets_df, bankroll)

        return bt, bets_df, metrics, rel


# ---------------------------------------------------------------------------
# Self test
# ---------------------------------------------------------------------------

def self_test() -> None:
    # Verify time splitting cannot leak validation matches into training.
    from dc_decay_validation import make_walkforward_folds
    sample = pd.DataFrame({
        "Date": pd.date_range("2024-01-01", periods=100, freq="7D"),
        "HomeTeam": ["A"] * 100,
        "AwayTeam": ["B"] * 100,
        "FTHG": [1] * 100,
        "FTAG": [0] * 100,
    })
    folds = make_walkforward_folds(
        sample, validation_days=250, step_days=60, min_train=30
    )
    assert folds
    for train, test, origin in folds:
        assert train["Date"].max() < origin
        assert test["Date"].min() >= origin
        assert train["Date"].max() < test["Date"].min()

    # Margin removal
    p = devig([2.0, 3.5, 4.0], "power")
    assert all(x is not None for x in p)
    assert abs(sum(float(x) for x in p) - 1.0) < 1e-10

    pp = devig([2.0, 3.5, 4.0], "proportional")
    assert abs(sum(float(x) for x in pp) - 1.0) < 1e-10

    # Matrix reweighting preserves a valid distribution and hits target 1X2.
    model = DixonColesModel(max_goals=10)
    model.teams = ["A", "B"]
    model.team_to_idx = {"A": 0, "B": 1}
    model.attack = np.array([0.15, -0.15])
    model.weakness = np.array([-0.05, 0.05])
    model.base = math.log(1.20)
    model.home_adv = math.log(1.18)
    model.rho = -0.08

    m, meta = model.score_matrix("A", "B")
    target = np.array([0.55, 0.25, 0.20])
    m2 = reweight_matrix_to_1x2(m, target)
    assert abs(float(m2.sum()) - 1.0) < 1e-12
    x12 = model.one_x_two(m2)
    got = np.array([x12["home"], x12["draw"], x12["away"]])
    assert np.max(np.abs(got - target)) < 1e-10

    pred = prediction_from_matrix(model, m2, meta)
    assert abs(
        float(pred["p_over_0_5"]) + float(pred["p_under_0_5"]) - 1.0
    ) < 1e-12
    assert abs(
        float(pred["p_over_4_5"]) + float(pred["p_under_4_5"]) - 1.0
    ) < 1e-12
    assert len(pred["top_scorelines"]) == 20
    assert len(pred["scoreline_distribution"]) == 20

    assert "UCL" in LEAGUES
    assert LEAGUES["UCL"].odds_api_sport_key == "soccer_uefa_champs_league"
    assert LEAGUES["UCL"].football_data_org_code == "CL"

    # Dedicated odds parser: best prices may come from different books, while
    # the de-vig reference remains a complete same-bookmaker market.
    sample_event = {
        "id": "evt-1",
        "home_team": "Arsenal",
        "away_team": "Chelsea",
        "commence_time": "2026-10-10T14:00:00Z",
        "bookmakers": [
            {
                "key": "book_a",
                "title": "Book A",
                "last_update": "2026-10-08T10:00:00Z",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Arsenal", "price": 2.20},
                            {"name": "Draw", "price": 3.40},
                            {"name": "Chelsea", "price": 3.50},
                        ],
                    },
                    {
                        "key": "totals",
                        "outcomes": [
                            {"name": "Over", "price": 1.95, "point": 2.5},
                            {"name": "Under", "price": 1.90, "point": 2.5},
                        ],
                    },
                ],
            },
            {
                "key": "book_b",
                "title": "Book B",
                "last_update": "2026-10-08T10:05:00Z",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Arsenal", "price": 2.10},
                            {"name": "Draw", "price": 3.60},
                            {"name": "Chelsea", "price": 3.40},
                        ],
                    },
                    {
                        "key": "totals",
                        "outcomes": [
                            {"name": "Over", "price": 2.00, "point": 2.5},
                            {"name": "Under", "price": 1.85, "point": 2.5},
                        ],
                    },
                ],
            },
        ],
    }
    flat = TheOddsAPI.flatten_odds_event(sample_event)
    assert flat["live_best_home_odds"] == 2.20
    assert flat["live_best_draw_odds"] == 3.60
    # No Pinnacle quote: the lowest-overround book is the reference, not the
    # newest (Book A 1X2 1.0344 vs 1.0481; O/U 1.0391 vs 1.0405).
    assert flat["live_ref_1x2_bookmaker"] == "Book A"
    assert flat["live_ref_home_odds"] == 2.20
    assert flat["live_best_over_2_5_odds"] == 2.00
    assert flat["live_ref_ou25_bookmaker"] == "Book A"

    print("V2 self-test passed.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def history_windows(args):
    """Six domestic seasons by default; preserve explicit shared overrides."""
    shared = args.seasons_back
    domestic = args.domestic_seasons_back
    from league_registry import FOOTBALL_DATA_ORG, FOOTBALL_DATA_UK, history_seasons
    return {'seasons_back': shared if shared is not None else history_seasons(FOOTBALL_DATA_ORG),
            'domestic_seasons_back': (domestic if domestic is not None else
                                      shared if shared is not None else history_seasons(FOOTBALL_DATA_UK))}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Multi-league scoreline/value pipeline with walk-forward evaluation."
    )
    p.add_argument("--api-key-source", choices=["dotenv", "environment"], default="dotenv",
                   help="Default: project .env only, ignoring inherited API keys; environment is for explicit CI use.")
    p.add_argument("--leagues", nargs="+", choices=list(LEAGUES), default=["EPL"])
    p.add_argument("--max-extra-event-odds-requests", type=int, default=24,
                   help="Maximum additional event calls in ranked coverage mode (default: 24).")
    p.add_argument("--additional-odds-coverage", choices=["all", "ranked"], default="all",
                   help="all: request every linked fixture in the shortlist window (more API credits); ranked: capped legacy mode")
    p.add_argument("--run-outcome-out", type=Path, default=None,
                   help=("Write this run's outcome (forecasts produced, no fixtures, or Odds API credits "
                         "exhausted) and its Odds API credit usage to this JSON file."))
    p.add_argument("--seasons-back", type=int, choices=range(1, 11), default=None,
                   help="Explicit shared history override; otherwise domestic uses six seasons and UCL four; UEL always uses all verified cached history.")
    p.add_argument("--domestic-seasons-back", type=int, choices=range(1, 11), default=None,
                   help="Domestic CSV seasons including current season (default: 6); independent of UCL.")
    p.add_argument("--half-life-days", type=float, default=DEFAULT_HALF_LIFE_DAYS,
                   help=f"Fixed production half-life (default: {DEFAULT_HALF_LIFE_DAYS:g} days).")
    p.add_argument(
        "--tune-half-life",
        action="store_true",
        help=("Benchmark/legacy only: choose a per-competition half-life by walk-forward "
              "log loss. Production uses the fixed --half-life-days; forecasts are tagged custom."),
    )
    p.add_argument("--no-totals-anchor", action="store_true",
                   help="Do not anchor goal totals to fresh Pinnacle O/U 2.5 (tags forecasts custom).")
    p.add_argument("--goal-market-validation", action="store_true",
                   help=("Run goal-market walk-forward and count-market validation even when the "
                         "selection policy does not use it (the production policy declares whether it does)."))
    p.add_argument('--research-free-sources', action='store_true', default=True,
                   help='Fetch missing pre-match context from cached, timestamped free public sources (default)')
    p.add_argument('--no-research-free-sources', dest='research_free_sources', action='store_false',
                   help='Use cached research only; never fetch new context for this generation')
    p.add_argument("--legacy-comparison", action="store_true",
                   help=(f"Also fit the side-by-side {LEGACY_MODEL_VERSION} columns (legacy_*) and their "
                         "half-life tuning, for offline replay. Off by default: the columns were read only by "
                         "the archived forward trials and are never used for selection or staking."))
    p.add_argument("--no-legacy-comparison", action="store_true",
                   help="Accepted for older commands; no effect (the legacy comparison is off unless "
                        "--legacy-comparison is given).")
    p.add_argument("--no-shot-features", action="store_true",
                   help="Disable gated shot features; the no-shots profile remains replayable.")
    p.add_argument(
        "--half-life-candidates",
        nargs="+",
        type=float,
        default=[120.0, 240.0, 365.0, 730.0, 1e9],
        help="Half-life candidates in days; 1e9 approximates no time decay.",
    )
    p.add_argument("--tune-validation-days", type=int, default=365)
    p.add_argument("--tune-step-days", type=int, default=56)
    p.add_argument("--tune-min-train", type=int, default=250)
    p.add_argument("--tune-min-validation-matches", type=int, default=25)
    p.add_argument("--l2", type=float, default=0.08)
    p.add_argument("--asian-handicap-quotes", type=Path, help="Optional fresh Pinnacle/bet365/1xBet event-odds JSON; exact event/team/kickoff binding required")
    p.add_argument("--max-goals", type=int, default=10,
                   help="Minimum score-grid limit; expands automatically to bound omitted probability.")
    p.add_argument("--lookahead-days", type=int, default=3,
                   help="Forecast upcoming fixtures within this many days (default: 3).")
    p.add_argument("--cache-dir", default=".football_cache")
    p.add_argument(
        "--out-dir",
        default="football_output_v2/raw",
        help=(
            "Directory for machine-readable pipeline outputs "
            "(default: football_output_v2/raw)."
        ),
    )
    p.add_argument("--force-refresh", action="store_true")
    p.add_argument(
        "--fixture-provider",
        choices=["auto", "the-odds-api", "football-data-org", "football-data-uk"],
        default="auto",
        help=(
            "Current fixture source. auto prefers The Odds API, then "
            "football-data.org, then Football-Data.co.uk."
        ),
    )
    p.add_argument(
        "--odds-regions",
        default="eu",
        help=(
            "The Odds API bookmaker region(s), comma-separated (default: eu). "
            "Each extra region increases API-credit usage."
        ),
    )
    p.add_argument(
        "--no-live-odds",
        action="store_true",
        help="Use fixtures without requesting The Odds API h2h/totals markets.",
    )

    p.add_argument("--devig", choices=["power", "proportional"], default="power")
    p.add_argument(
        "--market-weight",
        type=float,
        default=DEFAULT_MARKET_WEIGHT,
        help=(
            f"Fixed bookmaker 1X2 blend (default: {DEFAULT_MARKET_WEIGHT:.2f}); also feeds "
            "double chance. Normally leave unchanged."
        ),
    )
    p.add_argument(
        "--auto-market-weight",
        action="store_true",
        help=(
            "Select a market blend weight from prior walk-forward predictions "
            "using historical opening odds. Never uses current or closing odds "
            "for selection."
        ),
    )
    p.add_argument(
        "--market-weight-candidates",
        nargs="+",
        type=float,
        default=[0.0, 0.15, 0.30, 0.50, 0.70, 1.0],
        help="Candidate bookmaker probabilities blend weights, including 0.",
    )
    p.add_argument(
        "--auto-market-min-matches",
        type=int,
        default=80,
        help="Minimum valid historical matches with opening odds for selection.",
    )

    p.add_argument("--backtest", action="store_true")
    p.add_argument("--test-start", default=None)
    p.add_argument("--step-days", type=int, default=28)
    p.add_argument("--min-train", type=int, default=500)
    p.add_argument("--uel-validation-min-train", type=int, default=250,
                   help="Europa walk-forward calibration warm-up; audit gates remain unchanged.")
    p.add_argument("--ucl-validation-min-train", type=int, default=250,
                   help="UCL walk-forward calibration warm-up; audit gates remain unchanged.")

    p.add_argument("--min-edge", type=float, default=0.05)
    p.add_argument("--max-edge", type=float, default=0.25)
    p.add_argument("--min-prob", type=float, default=0.10)
    p.add_argument("--max-odds", type=float, default=8.0)
    p.add_argument("--staking", choices=["kelly", "flat"], default="kelly")
    p.add_argument("--kelly", type=float, default=0.25)
    p.add_argument("--max-stake-pct", type=float, default=0.02)
    p.add_argument("--flat-pct", type=float, default=0.01)
    p.add_argument("--bankroll", type=float, default=1000.0)

    # Advisory live staking (stake_recommendations.csv); never changes selection.
    p.add_argument("--stake-bankroll", type=float, default=100.0,
                   help="Bankroll units for advisory shortlist stakes (default: 100).")
    p.add_argument("--stake-kelly-fraction", type=float, default=0.25,
                   help="Fraction of full Kelly for advisory stakes (default: quarter-Kelly).")
    p.add_argument("--stake-cap", type=float, default=0.025,
                   help="Maximum advisory stake per selection as a bankroll fraction (default: 0.025).")
    p.add_argument("--stake-max-exposure", type=float, default=0.10,
                   help="Maximum combined advisory stake across the shortlist (default: 0.10).")

    p.add_argument("--self-test", action="store_true")
    return p


def _generate_main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    if args.self_test:
        import quote_policy
        from unittest.mock import patch
        with patch.object(quote_policy, 'CONFIG', Path(__file__).resolve().parent / 'tests' / 'offline_quote_policy.json'):
            self_test()
        return 0

    from api_key_config import load_api_keys
    load_api_keys(args.api_key_source)

    if args.tune_half_life and args.backtest:
        raise SystemExit(
            "--tune-half-life and --backtest cannot be combined because "
            "tuning on the same historical results would bias the backtest."
        )
    if args.auto_market_weight and args.backtest:
        raise SystemExit(
            "--auto-market-weight and --backtest cannot be combined: "
            "market weight selection uses historical match outcomes."
        )
    if args.auto_market_weight:
        from market_blend_validation import select_market_weight
    legacy_comparison = not args.backtest and args.legacy_comparison
    run_validation = goal_market_validation_enabled(args)
    from asian_handicap import PRODUCTION_POLICY as CURRENT_SELECTION_POLICY
    if args.tune_half_life or legacy_comparison:
        # Lazy import preserves standalone operation without tuning enabled.
        from dc_decay_validation import tune_half_life

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Raw outputs will be written to: {out_dir.resolve()}", file=sys.stderr)

    if os.getenv("THE_ODDS_API_KEY"):
        print(
            f"The Odds API enabled for fixtures/markets (regions={args.odds_regions}).",
            file=sys.stderr,
        )
    else:
        print(
            "THE_ODDS_API_KEY is not set; live market odds may be unavailable.",
            file=sys.stderr,
        )

    pipe = FootballValuePipelineV2(
        cache_dir=args.cache_dir,
        **history_windows(args),
        half_life_days=args.half_life_days,
        l2=args.l2,
        max_goals=args.max_goals,
        lookahead_days=args.lookahead_days,
        force_refresh=args.force_refresh,
        devig_method=args.devig,
        market_weight=args.market_weight,
        odds_regions=args.odds_regions,
        fixture_provider=args.fixture_provider,
        live_odds=not args.no_live_odds,
        additional_odds_coverage=args.additional_odds_coverage,
        totals_anchor=not args.no_totals_anchor,
        shot_features=not args.no_shot_features,
    )
    pipe.half_life_tuning = bool(args.tune_half_life)
    pipe.legacy_comparison = legacy_comparison
    if pipe.odds_api is not None and args.run_outcome_out is not None:
        # Recorded runs start from the committed balances, so the zero-credit guard
        # knows the credits left on every key before the first call.
        from odds_api_usage import seeded_ledger
        pipe.odds_api.usage = seeded_ledger(Path(__file__).resolve().parent)
    _RUN_STATE['odds_api'] = pipe.odds_api
    if args.auto_market_weight:
        pipe.model_version = CUSTOM_MODEL_VERSION + "-auto-market-weight"

    # Verify Europa before tuning/modeling or consuming odds credits. Exclude
    # unavailable Europa only; retain validated cached history with a refresh warning.
    from europa_training import forecast_availability
    if not args.backtest:
        preflight_histories = {}
        args.leagues, availability = forecast_availability(args.leagues, args.cache_dir, histories=preflight_histories)
        pipe._europa_preflight_history = preflight_histories.get('UEL')
        (out_dir / 'league_availability.json').write_text(
            json.dumps(availability, indent=2), encoding='utf-8')
        if availability['excluded_leagues']:
            warnings.warn('UEL excluded: verified training unavailable; see league_availability.json')

    # Fair reservations across requested competitions; never allow the
    # first processed league to exhaust the 24 event-market API calls.
    from goal_market_validation import (
        distribute_event_odds_budget, evaluate_market_history,
    )
    if args.max_extra_event_odds_requests < 0:
        raise ValueError("Extra event odds request budget cannot be negative")
    pipe.max_extra_event_odds_requests = args.max_extra_event_odds_requests
    pipe.extra_event_odds_quota = distribute_event_odds_budget(
        args.leagues, pipe.max_extra_event_odds_requests
    )
    pipe.extra_event_odds_by_league = {
        key: 0 for key in pipe.extra_event_odds_quota
    }
    market_reliability = {}
    combined = []
    unresolved_fixtures: List[Dict[str, object]] = []  # every league's fixtures dropped for an unknown team name

    for league_key in args.leagues:
        # Reset both per-competition settings before tuning; never carry a
        # chosen value into a different competition.
        pipe.half_life_days = args.half_life_days
        pipe.market_weight = args.market_weight
        tuning = None
        market_selection = None
        pipe._legacy_half_life, pipe._legacy_status = None, None
        if args.tune_half_life or legacy_comparison:
            purpose = ("production" if args.tune_half_life else
                       "legacy comparison only; production stays fixed")
            print(f"[{league_key}] tuning Dixon-Coles half-life ({purpose})...", file=sys.stderr)
            try:
                training = pipe._history_for_league(
                    LEAGUES[league_key],
                    now=datetime.now(timezone.utc),
                )
                tuning = tune_half_life(
                    history=training,
                    model_class=DixonColesModel,
                    candidates=args.half_life_candidates,
                    l2=args.l2,
                    max_goals=args.max_goals,
                    validation_days=args.tune_validation_days,
                    step_days=args.tune_step_days,
                    min_train=args.tune_min_train,
                    min_validation_matches=args.tune_min_validation_matches,
                )
            except (ValueError, RuntimeError) as exc:
                if args.tune_half_life:
                    raise
                # Legacy comparison only: production continues on its fixed half-life.
                pipe._legacy_status = 'UNAVAILABLE_HALF_LIFE_TUNING_' + type(exc).__name__
        if tuning is not None:
            pipe._legacy_half_life = float(tuning["selected_half_life_days"])
            tuning["applied_to_production"] = bool(args.tune_half_life)
            if args.tune_half_life:
                pipe.half_life_days = float(tuning["selected_half_life_days"])
            (out_dir / f"{league_key}_decay_tuning.json").write_text(
                json.dumps(tuning, indent=2),
                encoding="utf-8",
            )
            print(
                f"[{league_key}] tuned half-life: {tuning['selected_half_life_days']:g} days; "
                f"production uses {pipe.half_life_days:g} days",
                file=sys.stderr,
            )

        if args.auto_market_weight:
            print(
                f"[{league_key}] selecting market blend from historical opening prices...",
                file=sys.stderr,
            )
            # Exactly one pure Dixon-Coles walk-forward backtest provides
            # historical predictions and pre-match bookmaker probabilities.
            # The helper selects a blend on the earlier development matches
            # and reports the later audit period without using it for tuning.
            pipe.market_weight = 0.0
            historical_predictions, _, _, _ = pipe.backtest_league(
                league_key,
                min_train=args.min_train,
                step_days=args.step_days,
            )
            market_selection = select_market_weight(
                historical_predictions,
                candidates=args.market_weight_candidates,
                min_matches=args.auto_market_min_matches,
            )
            selected = market_selection["selected_market_weight"]
            pipe.market_weight = (
                float(selected) if selected is not None else args.market_weight
            )
            (out_dir / f"{league_key}_market_weight_validation.json").write_text(
                json.dumps(market_selection, indent=2),
                encoding="utf-8",
            )
            if selected is None:
                print(
                    f"[{league_key}] insufficient valid historical opening odds; "
                    f"using --market-weight={pipe.market_weight:g}.",
                    file=sys.stderr,
                )
            else:
                print(
                    f"[{league_key}] selected market weight: "
                    f"{pipe.market_weight:g} "
                    f"(audit gain={market_selection['audit_log_loss_gain']:+.4f} "
                    f"log-loss points; NOT used for selection).",
                    file=sys.stderr,
                )

        print(f"[{league_key}] current-fixture model...", file=sys.stderr)
        predictions, diagnostics, scorelines = pipe.run_league(league_key)
        shots = diagnostics.get('shot_features_model', {})
        print(f"[{league_key}] shots: {shots.get('status', 'NOT_RECORDED')}; "
              f"failed gates={shots.get('failed_gates', [])}; "
              f"applied fixtures={diagnostics.get('shot_features_applied_fixtures', 0)}; "
              f"features used={diagnostics.get('goal_rate_features_used', {})}", file=sys.stderr)
        if market_selection is not None:
            diagnostics["market_weight_selection"] = {
                "status": market_selection["status"],
                "selected_market_weight": pipe.market_weight,
                "audit_log_loss_gain": market_selection.get("audit_log_loss_gain"),
                "n_usable_matches": market_selection["n_usable_matches"],
            }
        if tuning is not None:
            diagnostics["decay_tuning"] = {
                "selected_half_life_days": tuning["selected_half_life_days"],
                "selected_xi_per_day": tuning["selected_xi_per_day"],
                "selection_metric": tuning["selection_metric"],
                "validation_days": tuning["validation_days"],
                "applied_to_production": tuning["applied_to_production"],
            }

        if not args.backtest and not run_validation:
            diagnostics["goal_market_validation"] = f"SKIPPED: not required by {CURRENT_SELECTION_POLICY}"
        if run_validation:
            # Reuse validated snapshots only when the historical model,
            # training cutoff and validation code version match.
            validation_path = out_dir / f"{league_key}_goal_market_validation.json"
            validation_min_train = (args.uel_validation_min_train if league_key == "UEL" else
                                    args.ucl_validation_min_train if league_key == "UCL" else args.min_train)
            if validation_min_train < 30:
                raise ValueError("Validation warm-up must contain at least 30 matches")
            from goal_market_validation import VALIDATOR_VERSION, validation_cache_matches, validation_code_fingerprint
            config = {
                "validator_version": VALIDATOR_VERSION,
                "model_version": diagnostics.get("model_version"),
                "totals_anchor": bool(getattr(pipe, "totals_anchor", False)),
                "shot_features": bool(getattr(pipe, "shot_features", False)),
                "min_train": validation_min_train,
                "step_days": 56,
                "devig": pipe.devig_method,
                "score_basis": "regulation_time",
                "half_life_days": pipe.half_life_days,
                "market_weight": pipe.market_weight,
                "l2": pipe.l2,
                "max_goals": pipe.max_goals,
                "training_end": diagnostics["training_end"],
                "training_matches": diagnostics["training_matches"],
                "training_sha256": diagnostics.get("training_sha256"),
                "validation_code_sha256": validation_code_fingerprint(),
            }
            cached = None
            if validation_path.exists() and not args.force_refresh:
                try:
                    cached = json.loads(validation_path.read_text(encoding="utf-8"))
                except (ValueError, OSError):
                    cached = None
            if validation_cache_matches(cached, config):
                market_validation = cached
            else:
                print(f"[{league_key}] validating goal markets walk-forward...", file=sys.stderr)
                try:
                    historical, _, _, _ = pipe.backtest_league(
                        league_key, min_train=validation_min_train, step_days=56,
                        history_override=getattr(pipe, '_validation_history', None),
                    )
                    market_validation = evaluate_market_history(
                        historical, LEAGUES[league_key].name
                    )
                except (ValueError, RuntimeError) as exc:
                    warnings.warn(
                        f"{league_key}: validation unavailable: {exc}",
                        RuntimeWarning,
                    )
                    market_validation = evaluate_market_history(
                        pd.DataFrame(), LEAGUES[league_key].name
                    )
                market_validation["config"] = config
                validation_path.write_text(
                    json.dumps(market_validation, indent=2), encoding="utf-8"
                )
            import count_markets
            count_reports = count_markets.validate_league(
                count_markets.load_history(args.cache_dir, LEAGUES[league_key].football_data_div), league_key
            ) if LEAGUES[league_key].football_data_div else {}
            if count_reports:
                # Probability-only evidence; rebuilt every run from the committed CSVs.
                market_validation["count_markets"] = count_reports
                validation_path.write_text(json.dumps(market_validation, indent=2, default=str), encoding="utf-8")
            market_reliability[LEAGUES[league_key].name] = market_validation
            diagnostics["goal_market_reliability"] = {
                key: value["status"]
                for key, value in market_validation["markets"].items()
            }

        if args.asian_handicap_quotes and not predictions.empty:
            from asian_handicap import apply_quote_file
            predictions = apply_quote_file(predictions,args.asian_handicap_quotes,datetime.now(timezone.utc))
        predictions.to_csv(out_dir / f"{league_key}_predictions.csv", index=False)
        (out_dir / f"{league_key}_diagnostics.json").write_text(
            json.dumps(diagnostics, indent=2), encoding="utf-8"
        )
        unresolved_fixtures += [{"league": LEAGUES[league_key].name, **x}
                                for x in diagnostics.get("excluded_unresolved_team_fixtures") or []]
        (out_dir / f"{league_key}_scorelines.json").write_text(
            json.dumps(scorelines, indent=2), encoding="utf-8"
        )
        if not predictions.empty:
            combined.append(predictions)

        if args.backtest:
            print(f"[{league_key}] walk-forward backtest...", file=sys.stderr)
            bt, bets, metrics, rel = pipe.backtest_league(
                league_key,
                test_start=args.test_start,
                step_days=args.step_days,
                min_train=args.min_train,
                min_edge=args.min_edge,
                max_edge=args.max_edge,
                min_prob=args.min_prob,
                max_odds=args.max_odds,
                bankroll=args.bankroll,
                staking=args.staking,
                kelly_frac=args.kelly,
                max_stake_pct=args.max_stake_pct,
                flat_pct=args.flat_pct,
            )
            bt.to_csv(out_dir / f"{league_key}_backtest_predictions.csv", index=False)
            bets.to_csv(out_dir / f"{league_key}_backtest_bets.csv", index=False)
            rel.to_csv(out_dir / f"{league_key}_reliability.csv", index=False)
            (out_dir / f"{league_key}_backtest_metrics.json").write_text(
                json.dumps(metrics, indent=2), encoding="utf-8"
            )
            plot_reliability(
                {"model": rel},
                out_dir / f"{league_key}_reliability.png",
            )

    # One conservative shortlist across all requested leagues, not an
    # independent quota of two picks per league. Do not alter predictions.
    from conservative_bet_filter import build_conservative_shortlist

    all_predictions = (
        pd.concat(combined, ignore_index=True, sort=False)
        if combined else pd.DataFrame()
    )
    if combined:
        all_predictions.to_csv(
            out_dir / "all_leagues_predictions.csv", index=False
        )

    from team_research import enrich
    all_predictions = enrich(all_predictions, args.cache_dir,
                             fetch=getattr(args, 'research_free_sources', False))
    # Keep every league's raw/readable prediction view on the same frozen research.
    for key in args.leagues:
        if not all_predictions.empty:
            all_predictions.loc[all_predictions.league.eq(LEAGUES[key].name)].to_csv(
                out_dir / f'{key}_predictions.csv', index=False)
    if combined:
        all_predictions.to_csv(out_dir / 'all_leagues_predictions.csv', index=False)

    monitoring = []
    shortlist, decisions, selection_summary = build_conservative_shortlist(
        all_predictions, market_reliability=market_reliability if run_validation or args.backtest else None,
        selection_policy_version=CURRENT_SELECTION_POLICY, monitor=monitoring,
    )
    shortlist.to_csv(out_dir / "conservative_bet_shortlist.csv", index=False)
    strictly_qualified = shortlist.loc[
        shortlist["selection_tier"] == "STRICT"
    ].copy()
    strictly_qualified.to_csv(
        out_dir / "conservative_strict_qualifiers.csv", index=False
    )
    decisions.to_csv(out_dir / "conservative_bet_rejections.csv", index=False)
    # v28 cagey tier: a separate list, never merged into the shortlist above (empty for other policies).
    from price_edge_cagey_shortlist import cagey_tier_list, TIER_FILE, record_monitoring
    cagey_picks = cagey_tier_list(decisions)
    cagey_picks.to_csv(out_dir / TIER_FILE, index=False)
    # Master shortlist: the run's 10 best bets, one per match (v28 only; information for a manual decision).
    # Other policies: no master list, and any copy seeded from an earlier run is removed.
    from master_shortlist import refresh as refresh_master
    from price_edge_cagey_shortlist import POLICY as MASTER_POLICY
    if selection_summary.get('selection_policy_version') == MASTER_POLICY:
        # Heads-up (display and reporting only): freeze its pre-kickoff inputs in the run summary for the master and
        # every replay of it. A failure leaves this run without a heads-up, never without a master.
        try:
            from master_heads_up import record as record_heads_up
            record_heads_up(decisions, all_predictions, selection_summary, getattr(pipe, '_heads_up_histories', {}),
                            online=getattr(args, 'research_free_sources', False))
        except Exception as exc:
            warnings.warn(f'Master heads-up unavailable ({type(exc).__name__}: {exc}); master unchanged')
            selection_summary.pop('master_heads_up', None)
            selection_summary['master_heads_up_error'] = f'{type(exc).__name__}: {exc}'
    refresh_master(decisions, out_dir, selection_summary, all_predictions)
    # Research v6 (CE3n) check on runs with UCL or UEL fixtures (research_live_check): reporting only.
    try:
        from research_live_check import run_checks as european_live_checks
        selection_summary.update(european_live_checks(all_predictions, out_dir))
    except Exception as exc:  # a reporting check must never break or alter the run
        warnings.warn(f'CE3n live check unavailable ({type(exc).__name__}: {exc}); run complete')
        selection_summary['ce3n_ucl_live_check'] = {'status': 'error', 'error': f'{type(exc).__name__}: {exc}'}
    # Correction monitoring: one record per fixture from the correction just computed (evidence only).
    record_monitoring(selection_summary, monitoring, out_dir)
    try:
        from staking import write_shortlist_stakes
        staking_settings = dict(bankroll=args.stake_bankroll,
            multiplier=args.stake_kelly_fraction, max_fraction=args.stake_cap,
            max_total_exposure=args.stake_max_exposure)
        write_shortlist_stakes(shortlist, cagey_picks, out_dir, **staking_settings)
        selection_summary['staking_settings'] = staking_settings
    except Exception as exc:
        # Advisory sizing must not invalidate a completed forecast run.
        warnings.warn(f"Stake recommendations unavailable ({type(exc).__name__}: {exc}); shortlist complete")
    from asian_handicap import best_per_match
    best_per_match(decisions).to_csv(out_dir/'asian_handicap_best_per_match.csv',index=False)
    if not args.backtest:
        selection_summary['league_availability'] = availability
    router = _active_router(pipe.odds_api)
    if router is not None:  # provider switch on: requests, failures and every switch this run
        selection_summary['odds_provider'] = router.summary()
    european_step = getattr(pipe, '_european_step', None)
    if european_step is not None and european_step.summary():  # UCL/UEL 48-hour step: what it did this run
        selection_summary['european_alternates_48h'] = european_step.summary()
    if not all_predictions.empty:  # any forecast on a stale research fit: flagged at the top of every output
        from model_activity import stale_warning
        stale = stale_warning(all_predictions.astype(object).where(all_predictions.notna(), None).to_dict('records'))
        if stale:
            selection_summary['stale_fit_warning'] = stale
    if unresolved_fixtures:  # listed, but dropped: a team name the league's model does not know (run_outcome)
        selection_summary['matches_without_forecast'] = unresolved_fixtures
    (out_dir / "conservative_bet_summary.json").write_text(
        json.dumps(selection_summary, indent=2), encoding="utf-8"
    )
    if combined:
        from pipeline_health import write_generation_metadata
        write_generation_metadata(out_dir, selection_summary)
    if not args.backtest:
        # v27 narrow-margin hypothesis: every tagged candidate, picked or rejected.
        from price_edge_tracking import write_list as write_tagged_list
        write_tagged_list(decisions, out_dir, selection_summary['generated_at_utc'])

    # Retain a timestamped historical audit even though the current raw
    # shortlist is overwritten each run. No picks are ever added by force.
    # Written once as deterministic .csv.gz (cache clean-up, 3 Dec 2026; decision_history).
    import decision_history
    snapshot_stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    decision_history.write(decisions, out_dir / decision_history.FOLDER, snapshot_stamp)
    print(
        f"Conservative candidate filter: {selection_summary['status']} "
        f"({selection_summary['n_strict_qualified']} STRICT, "
        f"{selection_summary['n_provisional_watchlist']} PROVISIONAL WATCHLIST; "
        f"see {out_dir / 'conservative_bet_shortlist.csv'})",
        file=sys.stderr,
    )

    return 0


def goal_market_validation_enabled(args) -> bool:
    """Historical validation runs only when the production policy uses it, or on explicit request."""
    from asian_handicap import PRODUCTION_POLICY, requires_goal_market_validation
    return not args.backtest and (args.goal_market_validation
                                  or requires_goal_market_validation(PRODUCTION_POLICY))


# The Odds API client of the latest generation, for its run outcome and usage.
_RUN_STATE: Dict[str, object] = {}
EXIT_CREDITS_EXHAUSTED = 3


def run_outcome(staging: Path, lookahead_days: int, client=None) -> Dict[str, object]:
    """Forecasts produced, no fixtures in the window, or Odds API credits exhausted.

    No fixtures is not an error, even when the keys are also out of credits: no
    forecast needed odds. Credits are exhausted, as a failure, when every key
    returned OUT_OF_USAGE_CREDITS and no forecast row received Odds API prices.
    """
    import odds_api_usage as usage_module
    from performance_tracking import read_csv
    path = Path(staging) / 'all_leagues_predictions.csv'
    rows = read_csv(path) if path.exists() else []
    priced = sum(row.get('odds_source') == 'The Odds API' for row in rows)
    usage = getattr(client, 'usage', None)
    usage = usage if isinstance(usage, usage_module.UsageLedger) else None
    exhausted = usage is not None and usage.exhausted
    notes = []
    if not rows:
        status, message = usage_module.NO_FIXTURES, usage_module.no_fixtures_message(lookahead_days)
        if exhausted:
            notes.append('Odds API credits are also exhausted on all keys; add credits before the next fixtures.')
    elif exhausted and not priced:
        status, message = usage_module.CREDITS_EXHAUSTED, usage_module.EXHAUSTED_MESSAGE
    else:
        status, message = usage_module.FORECASTS_PRODUCED, f'{len(rows)} forecasts produced; {priced} with Odds API prices'
        if exhausted:
            notes.append('Odds API credits ran out on all keys during this run; some fixtures have no Odds API prices.')
    outcome = {'status': status, 'message': message, 'notes': notes, 'forecast_rows': len(rows),
               'odds_api_priced_rows': priced, 'lookahead_days': lookahead_days,
               'odds_api': usage.summary() if usage is not None else None}
    router = _active_router(client)
    if router is not None:  # provider switch on only
        outcome['odds_provider'] = router.summary()
    try:  # the UCL/UEL 48-hour step, for the usage log (european_alternates.ran_today reads it next run)
        step = json.loads((Path(staging) / 'conservative_bet_summary.json').read_text(encoding='utf-8'))
        step = step.get('european_alternates_48h') if isinstance(step, dict) else None
    except (OSError, ValueError):
        step = None
    if isinstance(step, dict):
        outcome['european_alternates_48h'] = step
    try:  # totals-line fallback fits that hit the residual limit and failed closed: one note each (GitHub summary)
        recorded = json.loads((Path(staging) / 'conservative_bet_summary.json').read_text(encoding='utf-8'))
        failures = recorded.get('totals_line_fallback_residual_failures') if isinstance(recorded, dict) else None
    except (OSError, ValueError):
        failures = None
    for item in failures if isinstance(failures, list) else []:
        if isinstance(item, dict) and item.get('message'):
            notes.append(str(item['message']))
    from model_activity import stale_warning
    stale = stale_warning(rows)
    if stale:  # opens the GitHub run summary (publish_scheduled_forecasts.report)
        outcome['stale_fit_warning'] = stale['text']
    try:  # whatever the status: a run whose only match was dropped reports no fixtures
        recorded = json.loads((Path(staging) / 'conservative_bet_summary.json').read_text(encoding='utf-8'))
        recorded = recorded if isinstance(recorded, dict) else {}
    except (OSError, ValueError):
        recorded = {}
    if recorded.get('matches_without_forecast'):
        outcome.update(missing_matches(recorded['matches_without_forecast']))
    import finals
    left_out = finals.note(recorded)
    if left_out:  # the finals no list takes: a line on the run page, no more
        outcome['finals_note'] = left_out
    from research_live_check import failure_warning
    european = failure_warning(recorded)
    if european:  # a UCL or UEL match with a missing team or model: a warning on the run page, never a failed run
        outcome['european_check_warning'] = european
    outcome.update(run_faults(rows, status, router))
    return outcome


OLDER_MODEL_NAMED = 5  # matches named in the warning; the rest are counted
RUN_AGAIN = 'then start "Scheduled forecast collection" again by hand before kickoff'


def run_faults(rows: Sequence[Mapping], status: str, router=None) -> Dict[str, str]:
    """What a published run must say out loud (Paul, 24 Dec 2026; the season rehearsal's faults 4, 7 and 8), one line per
    fault: no match has a price, the older research model priced a match, a kit provider's key is missing. Each opens the
    run summary and ends the run red once everything is published (publish_scheduled_forecasts.py). A match the older model
    rates only because a club is new to its league is not a fault: `new_club_note` is a line in the summary, no more."""
    from odds_api_usage import FORECASTS_PRODUCED
    from research_no_loss_live import MODEL_A2_FALLBACK, MODEL_FALLBACK, new_clubs, view_block
    out = {}
    if status == FORECASTS_PRODUCED and not any(row.get('odds_source') for row in rows):
        feeds = (router.summary().get('providers') or {}) if router is not None else {}
        said = '; '.join(f"{name}: {', '.join(f'{why} {n}' for why, n in item['failures'].items())}"
                         for name, item in feeds.items() if item.get('failures'))
        out['no_price_warning'] = (f'NO PRICES: none of the {len(rows)} forecast matches has a price, so no list can have a '
                                   f'pick.{f" The odds feeds failed ({said})." if said else ""} Wait until the odds feeds '
                                   f'answer, {RUN_AGAIN}.')
    older, new = [], []
    for row in rows:
        if row.get('research_model') in (MODEL_FALLBACK, MODEL_A2_FALLBACK):
            try:
                clubs = new_clubs(json.loads(row['team_research_json']))
            except (KeyError, TypeError, ValueError, AttributeError):
                clubs = []
            if clubs:
                new.append((row, clubs))
            else:
                older.append(row)
    if new:
        names = list(dict.fromkeys(f"{club} ({row.get('league')})" for row, clubs in new for club in clubs))
        matches = '; '.join(f"{row.get('home_team')} v {row.get('away_team')}" for row, _ in new)
        out['new_club_note'] = (f"New to {'its' if len(names) == 1 else 'their'} league this season: {', '.join(names)}. The older "
                                f'research model is used until a new club has enough matches in the league; nothing to do. '
                                f'In this run: {matches}.')
    if older:
        def named(row):
            try:
                reason = (view_block(json.loads(row['team_research_json'])) or {}).get('reason')
            except (KeyError, TypeError, ValueError, AttributeError):
                reason = None
            return (f"{row.get('home_team')} v {row.get('away_team')} ({row.get('league')}, kickoff "
                    f"{row.get('kickoff_utc')}{f'; {reason}' if reason else ''})")
        of = sum(bool(row.get('research_model')) for row in rows)
        more = len(older) - OLDER_MODEL_NAMED
        out['older_model_warning'] = (
            f"OLDER RESEARCH MODEL: {len(older)} of {of} league matches were rated by the older research model, because the "
            f"live one could not use FotMob's figures: {'; '.join(map(named, older[:OLDER_MODEL_NAMED]))}"
            f"{f'; and {more} more' if more > 0 else ''}. The forecasts are published. Check the FotMob refresh, {RUN_AGAIN}.")
    missing = router.missing_keys() if router is not None else []
    if missing:
        out['missing_key_warning'] = (f"KEY MISSING: {' and '.join(missing)} not set in the repository's Actions secrets. The "
                                      'run went on without that odds feed.')
    return out


def awaits_first_result(match: Mapping, side: str, root: Path, now: datetime) -> Optional[pd.Timestamp]:
    """The kickoff of its first league match when the club on this side is new to its league and has no result there yet, so
    that no spelling of its name could be known; otherwise None. Only when the stored files show it: FotMob's list of this
    season has the match (one of its clubs, within 36 hours), no list of an earlier season (2023/24 on) has the club, and
    the league's results file ends before the club's first match. Anything else is an unknown name: a club that comes back
    has results under its own spelling."""
    from refresh_training_data import CACHE, DIVISIONS, FOTMOB_LISTS, inspect_csv, season_code, season_start
    key = next((k for k, league in LEAGUES.items() if match.get('league') in (k, league.name)), None)
    kickoff = pd.to_datetime(match.get('kickoff_utc'), utc=True, errors='coerce')
    if key not in DIVISIONS or pd.isna(kickoff):
        return None
    year = season_start(kickoff)

    def listed(season):
        path = Path(root) / FOTMOB_LISTS / f'league_{key}_{season}-{season + 1}.json'
        return [m for m in json.loads(path.read_text(encoding='utf-8'))['fixture_list']
                if not m.get('postponed') and not m.get('cancelled')]

    def same(one, other):
        a, b = (set(canonical_team_key(str(name or '')).split()) for name in (one, other))
        return bool(a and b) and (a <= b or b <= a)
    try:
        season, before = listed(year), listed(year - 1)
        for path in (Path(root) / FOTMOB_LISTS).glob(f'league_{key}_*.json'):
            earlier = int(path.stem.rsplit('_', 1)[1][:4])
            before += listed(earlier) if earlier < year - 1 else []
        found = [m for m in season if abs(pd.Timestamp(m['kickoff_utc']) - kickoff) <= timedelta(hours=36)
                 and any(same(m[f'{s}_team'], match.get(f'{s}_team')) for s in ('home', 'away'))]
        if len(found) != 1 or not before:
            return None
        club = found[0][f'{side}_team']
        if any(club in (m['home_team'], m['away_team']) for m in before):
            return None
        first = min(pd.Timestamp(m['kickoff_utc']) for m in season if club in (m['home_team'], m['away_team']))
        if first > now:
            return first
        results = Path(root) / CACHE / f'{season_code(year)}_{DIVISIONS[key]}.csv'
        return first if not results.exists() or first.date().isoformat() > max(
            day for day, _, _ in inspect_csv(results.read_bytes(), DIVISIONS[key], year, now)) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def missing_matches(dropped: Sequence[Mapping], root: Optional[Path] = None, now: Optional[datetime] = None) -> Dict[str, object]:
    """What a run says about the listed matches it dropped because a club has no training match (22 Dec 2026: every Sporting
    league match had been dropped since 23 Nov, seen only in the league's diagnostics file).

    `missing_match_warning` ends the run red and is emailed: a name that is not recognised, or a first result that is overdue
    (three days after the club's first match, the allowance a new season's file has).
    `no_result_note` is a line on the run page, no more (Paul, 24 Dec 2026): the only reason is a club new to its league with
    no result there yet, so there is nothing to do.
    `matches_without_forecast` goes into the usage log: the daily review judges by it (pipeline_health.missed_matches)."""
    from refresh_training_data import FILE_DUE
    root, now = root or Path(__file__).resolve().parent, now or datetime.now(timezone.utc)
    record, red, line, unknown, clubs = [], [], [], False, {"waiting": [], "overdue": []}
    for x in dropped:
        waiting, overdue, names = {}, [], []
        for side in x.get('unresolved') or []:
            club, first = str(x.get(f'{side}_team')), awaits_first_result(x, side, root, now)
            if first is None:
                names.append(club)
            elif now >= first + FILE_DUE:
                overdue.append(club)
            else:
                waiting[club] = first.isoformat()
        only_new = bool(waiting) and not names and not overdue
        unknown |= bool(names) or not (waiting or overdue)
        match = f"{x.get('home_team')} v {x.get('away_team')} ({x.get('league')}, kickoff {x.get('kickoff_utc')}"
        reasons = [f"{words}: {' and '.join(found)}" for words, found in (
            ('name not recognised', names), ('first result in the league overdue', overdue),
            ('no result in the league yet', list(waiting))) if found]
        (line if only_new else red).append(f"{match})" if only_new else f"{'; '.join([match, *reasons])})")
        clubs['overdue'] += [f"{club} ({x.get('league')})" for club in overdue]
        clubs['waiting'] += [f"{club} ({x.get('league')})" for club in waiting] if only_new else []
        record.append({**{k: x.get(k) for k in ('league', 'home_team', 'away_team', 'kickoff_utc')},
                       'new_clubs': waiting, 'only_new_clubs': only_new})
    out: Dict[str, object] = {'matches_without_forecast': record}
    if red:
        text = f"MATCH WITHOUT A FORECAST: {'; '.join(red)}. The other forecasts are published."
        if unknown:
            text += (' The name needs a reviewed entry under its league in odds_provider_team_aliases.json, then a new forecast '
                     'run before kickoff.')
        if clubs['overdue']:
            text += (f" The results file should have the first result of {', '.join(dict.fromkeys(clubs['overdue']))} by now: "
                     'check "Refresh league training data", then start a new forecast run before kickoff.')
        out['missing_match_warning'] = text
    if line:
        names = list(dict.fromkeys(clubs['waiting']))
        out['no_result_note'] = (f"No forecast yet: {'; '.join(line)}. New to {'its' if len(names) == 1 else 'their'} league, with "
                                 f"no result there yet: {', '.join(names)}. Forecast once the first result there is in; nothing "
                                 'to do.')
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    args = build_parser().parse_args(arguments)
    if args.self_test or args.backtest:
        return _generate_main(arguments)
    from prediction_runs import stage_run, publish_run
    from workflow_checks import raw_check
    import odds_api_usage as usage_module
    raw = Path(args.out_dir)
    _RUN_STATE.clear()
    outcome = None
    try:
        # Unused validation caches are not carried into new bundles.
        with stage_run(raw, validation_cache=goal_market_validation_enabled(args)) as staging:
            # Last argparse occurrence wins, including --out-dir=... syntax.
            result = _generate_main([*arguments, '--out-dir', str(staging)])
            if result:
                return result
            outcome = run_outcome(staging, args.lookahead_days, _RUN_STATE.get('odds_api'))
            if outcome['status'] != usage_module.FORECASTS_PRODUCED:
                # Nothing to publish: the current run bundle stays as it was.
                print(outcome['message'], file=sys.stderr)
                return EXIT_CREDITS_EXHAUSTED if outcome['status'] == usage_module.CREDITS_EXHAUSTED else 0
            raw_check(staging.parent)
            bundle = publish_run(staging, raw)
    finally:
        if args.run_outcome_out is not None:
            if outcome is None:
                usage = getattr(_RUN_STATE.get('odds_api'), 'usage', None)
                usage = usage if isinstance(usage, usage_module.UsageLedger) else None
                outcome = {'status': 'FAILED', 'message': 'Forecast generation failed; see the log',
                           'notes': [], 'odds_api': usage.summary() if usage is not None else None}
            usage_module.write_json(args.run_outcome_out, outcome)
    print(f"Complete prediction run saved: {bundle}; publish raw/ before kickoff for forward capture.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



