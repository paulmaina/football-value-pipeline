"""FotMob research provider implementation.

Follows FotMob's observed robots.txt and Terms of Use findings:
- FotMob has no official public developer API or authorized OAuth/API-key flow.
- robots.txt disallows `/api/*` and `/auth/*` for `User-agent: *`.
- Legacy `/api/matches`, `/api/match`, and `/api/matchDetails` returned HTTP 404
  in direct unauthenticated probing.
- Public SSR match pages (`/matches/<slug>/<id>`) and sitemaps (`/sitemap/en/*.xml`)
  are `Allow: /` in robots.txt and embed Next.js `__NEXT_DATA__` `pageProps` JSON,
  subject to FotMob's Terms of Use restricting systematic/automated services.
"""

from __future__ import annotations

import json
import logging
import re
import xml.etree.ElementTree as ET
from typing import Any

from ..auth import AuthProvider, FotMobAuthProvider
from ..config import CollectorConfig
from ..http_client import AccessBlockedError, EndpointNotAvailableError, PoliteHttpClient
from ..leagues import league_key_for, match_url
from ..models import ExtractedMatchPayload, FixtureCandidate, utc_now_iso
from .base import DiscoveryUnavailableError, ResearchProvider

logger = logging.getLogger("football_research.providers.fotmob")

_NEXT_DATA_RE = re.compile(
    r'<script[^>]+id=["\']__NEXT_DATA__["\'][^>]*>(.*?)</script>',
    re.DOTALL | re.IGNORECASE,
)


_SUSPENSION_WORDS = ("suspen", "ban", "red card", "yellow card", "red_card", "yellow_card")
# Countries whose leagues play a calendar-year season; everywhere else a season runs from July to June.
_CALENDAR_YEAR_COUNTRIES = frozenset(
    {"USA", "CAN", "MEX", "BRA", "ARG", "CHL", "COL", "URY", "PER", "ECU", "PRY", "BOL", "JPN", "KOR", "CHN",
     "NOR", "SWE", "FIN", "ISL", "IRL", "FRO", "LVA", "LTU", "EST", "BLR", "KAZ"}
)


def derive_season(kickoff: Any, country_code: Any) -> str | None:
    """Season label from a kickoff date: "2026" for calendar-year leagues, else "2026/2027" from July."""
    text = str(kickoff or "").strip()
    match = re.match(r"(\d{4})-(\d{2})-\d{2}", text)
    if match:
        year, month = int(match.group(1)), int(match.group(2))
    else:
        found = re.search(r"\b(\w{3}) (\d{1,2}), (\d{4})", text)
        months = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
                                               "Oct", "Nov", "Dec"), start=1)}
        if not found or found.group(1) not in months:
            return None
        year, month = int(found.group(3)), months[found.group(1)]
    if str(country_code or "").upper() in _CALENDAR_YEAR_COUNTRIES:
        return str(year)
    start = year if month >= 7 else year - 1
    return f"{start}/{start + 1}"


def parse_next_data_from_html(html: str) -> dict[str, Any]:
    """Extract and parse Next.js `__NEXT_DATA__` JSON from a public HTML page."""
    match = _NEXT_DATA_RE.search(html)
    if not match:
        raise ValueError("HTML page does not contain a __NEXT_DATA__ script block.")
    data = json.loads(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("Parsed __NEXT_DATA__ is not a JSON object.")
    return data


def _safe_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        cleaned = val.strip().rstrip("%")
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _safe_int(val: Any) -> int | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    if isinstance(val, str):
        try:
            return int(val.strip())
        except ValueError:
            return None
    return None


def _first_dict(obj: Any) -> dict[str, Any]:
    return obj if isinstance(obj, dict) else {}


def _first_list(obj: Any) -> list[Any]:
    return obj if isinstance(obj, list) else []


class FotMobProvider(ResearchProvider):
    """Provider implementation for FotMob public match pages and sitemaps."""

    BASE_URL = "https://www.fotmob.com"
    API_BASE = "https://www.fotmob.com/api"

    def __init__(self, http_client: PoliteHttpClient, config: CollectorConfig) -> None:
        self.http_client = http_client
        self.config = config
        self._auth_provider = FotMobAuthProvider()

    @property
    def provider_name(self) -> str:
        return "fotmob"

    @property
    def auth_provider(self) -> AuthProvider:
        return self._auth_provider

    def capabilities(self) -> dict[str, Any]:
        return {
            "provider": "fotmob",
            "official_api": False,
            "official_auth": False,
            "robots_txt_api_allowed": False,
            "robots_txt_web_allowed": True,
            "terms_of_use_restriction": (
                "FotMob Terms of Use state: 'The use of automatic services "
                "(robots, crawler, indexing etc.) as well as other methods for "
                "systematic or regular use is not permitted.'"
            ),
            "date_listing_via_ssr": False,
            "match_detail_via_ssr_url": True,
            "sitemap_discovery": True,
            "unofficial_api_enabled_in_config": (
                self.config.allow_unofficial_api_endpoints
                and not self.config.respect_robots_txt
            ),
        }

    def discover_by_date(
        self, date_str: str, max_matches: int | None = None
    ) -> list[FixtureCandidate]:
        """Attempt permitted fixture discovery for a YYYYMMDD date.

        FotMob's homepage SSR (`/?date=YYYYMMDD`) only embeds `appFallback` without
        the fixture list, while `/api/*` is disallowed by `robots.txt` (and
        `/api/matches` returned HTTP 404). Unless the user explicitly opts out of
        both `respect_robots_txt` and unofficial API blocks for testing, this
        raises DiscoveryUnavailableError with clear remediation options.
        """
        if not re.fullmatch(r"\d{8}", date_str):
            raise ValueError(f"date_str must be YYYYMMDD, got {date_str!r}")

        # 1. Check permitted SSR homepage first (Allow: /)
        homepage_url = f"{self.BASE_URL}/?date={date_str}"
        resp = self.http_client.get(homepage_url)
        try:
            next_data = parse_next_data_from_html(resp.text)
            page_props = _first_dict(_first_dict(next_data.get("props")).get("pageProps"))
            candidates = self._extract_candidates_from_listing_payload(
                page_props, source_endpoint=homepage_url
            )
            if candidates:
                return candidates[:max_matches] if max_matches is not None else candidates
        except ValueError:
            pass

        # 2. If user explicitly disabled robots check and enabled unofficial API probing:
        if self.config.allow_unofficial_api_endpoints and not self.config.respect_robots_txt:
            api_url = f"{self.API_BASE}/matches"
            api_resp = self.http_client.get(api_url, params={"date": date_str})
            payload = json.loads(api_resp.text)
            candidates = self._extract_candidates_from_listing_payload(
                payload, source_endpoint=f"{api_url}?date={date_str}"
            )
            return candidates[:max_matches] if max_matches is not None else candidates

        raise DiscoveryUnavailableError(
            f"Automated date-based fixture discovery for {date_str} is unavailable on FotMob "
            "via permitted public paths: SSR homepage '/?date=...' contains only 'appFallback' "
            "without fixture listings, and '/api/*' is disallowed in robots.txt (with "
            "'/api/matches' also returning HTTP 404 in direct probing). "
            "Use explicit fixture URLs/IDs (--fixture), sitemap discovery (--from-sitemap), "
            "or a local listing JSON file (--listing-file)."
        )

    def discover_by_league_date(
        self, league: str, date_str: str, max_matches: int | None = None
    ) -> list[FixtureCandidate]:
        """Discover fixtures filtered by league ID or name for a YYYYMMDD date."""
        all_candidates = self.discover_by_date(date_str, max_matches=None)
        needle = league.strip().lower()
        filtered = [
            c
            for c in all_candidates
            if (c.league_id and str(c.league_id).lower() == needle)
            or (c.league_name and needle in c.league_name.lower())
        ]
        return filtered[:max_matches] if max_matches is not None else filtered

    def discover_from_sitemap(
        self, limit: int = 10, sitemap_index: int = 1
    ) -> list[FixtureCandidate]:
        """Discover public match URLs from FotMob's public XML sitemaps (Allow: /)."""
        index_url = f"{self.BASE_URL}/sitemap/en/matches.xml"
        resp = self.http_client.get(index_url)
        root = ET.fromstring(resp.text)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        sub_urls = [
            el.text.strip()
            for el in root.findall(".//sm:loc", ns)
            if el.text and el.text.strip()
        ]
        if not sub_urls:
            sub_urls = [
                el.text.strip()
                for el in root.findall(".//loc")
                if el.text and el.text.strip()
            ]
        if not sub_urls:
            return []

        target_idx = min(max(0, sitemap_index - 1), len(sub_urls) - 1)
        sub_url = sub_urls[target_idx]
        sub_resp = self.http_client.get(sub_url)
        sub_root = ET.fromstring(sub_resp.text)
        match_urls = [
            el.text.strip()
            for el in sub_root.findall(".//sm:loc", ns)
            if el.text and el.text.strip()
        ]
        if not match_urls:
            match_urls = [
                el.text.strip()
                for el in sub_root.findall(".//loc")
                if el.text and el.text.strip()
            ]

        candidates: list[FixtureCandidate] = []
        for url in match_urls[: max(0, limit)]:
            candidates.append(self.resolve_fixture(url, source_endpoint=sub_url))
        return candidates

    def fetch_league_season(self, league: Any, season: str) -> dict[str, Any]:
        """The league's matches in one season, from its public fixtures page (``/leagues/<id>/fixtures/<slug>``).

        One request per attempt: the ``?season=`` value is tried as ``2024-2025`` and then ``2024/2025``, and a
        page is used only when its own season label (``details.selectedSeason``) is the season requested.
        """
        from ..leagues import LeagueSeasonError, SeasonMismatchError, parse_league_season, season_url_values

        base = league.fixtures_url()
        mismatch: Exception | None = None
        for value in season_url_values(season):
            try:
                resp = self.http_client.get(base, params={"season": value})
            except EndpointNotAvailableError as exc:
                raise LeagueSeasonError(str(exc)) from exc
            try:
                listing = parse_league_season(
                    parse_next_data_from_html(resp.text), league, season, source_url=resp.url
                )
            except SeasonMismatchError as exc:
                mismatch = exc
                continue
            listing["season_param"] = value
            return listing
        raise LeagueSeasonError(f"{mismatch}; tried ?season= {' and '.join(season_url_values(season))}")

    def fetch_league_current(self, league: Any) -> dict[str, Any]:
        """The league's matches in the season its fixtures page shows by default (one request, no ``?season=``).

        Used by collect-upcoming: the page's own season label (``details.selectedSeason``) names the season, and
        the matches are read exactly as for a requested season.
        """
        from ..leagues import LeagueSeasonError, parse_league_season

        try:
            resp = self.http_client.get(league.fixtures_url())
        except EndpointNotAvailableError as exc:
            raise LeagueSeasonError(str(exc)) from exc
        next_data = parse_next_data_from_html(resp.text)
        details = (((next_data.get("props") or {}).get("pageProps") or {}).get("details") or {})
        season = details.get("selectedSeason") if isinstance(details, dict) else None
        if not isinstance(season, str) or not season.strip():
            raise LeagueSeasonError(f"League page for {league.key} names no current season (details.selectedSeason)")
        listing = parse_league_season(next_data, league, season.strip(), source_url=resp.url)
        listing["season_param"] = None
        return listing

    def discover_from_local_listing(
        self, listing_payload: dict[str, Any] | list[Any], source_label: str = "local_file"
    ) -> list[FixtureCandidate]:
        """Extract FixtureCandidates from a locally supplied match listing JSON."""
        return self._extract_candidates_from_listing_payload(
            listing_payload, source_endpoint=source_label
        )

    def _extract_candidates_from_listing_payload(
        self, payload: Any, source_endpoint: str
    ) -> list[FixtureCandidate]:
        candidates: list[FixtureCandidate] = []
        raw_matches: list[tuple[dict[str, Any], dict[str, Any]]] = []

        if isinstance(payload, list):
            for item in payload:
                if isinstance(item, dict):
                    raw_matches.append((item, {}))
        elif isinstance(payload, dict):
            for key in ("matches", "fixtures", "data"):
                val = payload.get(key)
                if isinstance(val, list):
                    for item in val:
                        if isinstance(item, dict):
                            raw_matches.append((item, {}))
            leagues = payload.get("leagues")
            if isinstance(leagues, list):
                for league_group in leagues:
                    if not isinstance(league_group, dict):
                        continue
                    for item in _first_list(league_group.get("matches")):
                        if isinstance(item, dict):
                            raw_matches.append((item, league_group))

        for m, league_group in raw_matches:
            fid = m.get("id") or m.get("matchId") or m.get("match_id")
            if not fid:
                continue
            home = _first_dict(m.get("home") or m.get("homeTeam"))
            away = _first_dict(m.get("away") or m.get("awayTeam"))
            page_url = m.get("pageUrl")
            full_url = (
                f"{self.BASE_URL}{page_url}"
                if isinstance(page_url, str) and page_url.startswith("/")
                else (page_url if isinstance(page_url, str) else None)
            )
            status_obj = _first_dict(m.get("status"))
            candidates.append(
                FixtureCandidate(
                    provider=self.provider_name,
                    fixture_id=str(fid),
                    url=full_url,
                    match_name=m.get("name")
                    or f"{home.get('name') or 'Home'} vs {away.get('name') or 'Away'}",
                    league_id=(
                        str(league_group.get("id") or m.get("leagueId"))
                        if (league_group.get("id") or m.get("leagueId")) is not None
                        else None
                    ),
                    league_name=league_group.get("name") or m.get("leagueName"),
                    kickoff_utc=status_obj.get("utcTime") or m.get("time"),
                    home_team=home.get("name"),
                    away_team=away.get("name"),
                    status=status_obj.get("reason", {}).get("short")
                    if isinstance(status_obj.get("reason"), dict)
                    else None,
                    source_endpoint=source_endpoint,
                )
            )
        return candidates

    def resolve_fixture(
        self, fixture_ref: str, source_endpoint: str = "cli_input"
    ) -> FixtureCandidate:
        """Resolve a FotMob match ID, ``/match/<id>`` URL, or ``/matches/<slug>/<code>#<id>`` URL to its match ID.

        Every candidate is fetched from ``/match/<id>`` (:func:`leagues.match_url`), the only public form the server
        resolves to that exact match. A ``/matches/<slug>/<code>`` URL without a numeric ``#<id>`` names a team pair,
        not a match, and is refused. The slug, when there is one, is kept for look-ahead matching.
        """
        ref = fixture_ref.strip()
        path, _, fragment = ref.partition("#")
        path = re.sub(r"^https?://[^/]+", "", path).split("?")[0].strip("/")
        parts = [p for p in path.split("/") if p]
        if parts and re.fullmatch(r"[a-z]{2}(?:-[A-Za-z]{2})?", parts[0]) and len(parts) > 1:
            parts = parts[1:]  # locale prefix (/en-GB/match/<id>)
        slug = None
        fid: str | None = None
        if fragment.strip().isdigit():
            fid = fragment.strip()
        if len(parts) >= 2 and parts[0] == "match" and parts[1].isdigit():
            fid = fid or parts[1]
            slug = parts[2] if len(parts) > 2 else None
        elif len(parts) >= 3 and parts[0] == "matches":
            slug = parts[1]
            if fid is None and parts[2].isdigit():
                fid = parts[2]
        elif len(parts) == 1 and parts[0].isdigit():
            fid = parts[0]
        if not fid:
            raise ValueError(
                f"{fixture_ref!r} names no FotMob match ID; give the ID, a /match/<id> URL, or a "
                "/matches/<slug>/<code>#<id> URL (a URL without #<id> names a team pair, not a match)."
            )
        return FixtureCandidate(
            provider=self.provider_name,
            fixture_id=fid,
            url=match_url(fid),
            slug=slug,
            source_endpoint=source_endpoint,
        )

    def fetch_match_detail(self, candidate: FixtureCandidate) -> ExtractedMatchPayload:
        """Fetch one match from its ``/match/<id>`` page (built from the ID, whatever URL the candidate carries).

        The caller checks ``served_match_id`` against the ID requested before accepting the page.
        """
        fetched_at = utc_now_iso()
        target_url = match_url(candidate.fixture_id)

        try:
            resp = self.http_client.get(target_url)
            content_type = resp.headers.get("Content-Type", "text/html")
            if "json" in content_type.lower() or resp.text.lstrip().startswith("{"):
                raw_payload = json.loads(resp.text)
                access_method = "json_endpoint"
            else:
                raw_payload = parse_next_data_from_html(resp.text)
                access_method = "ssr_next_data"

            return self.extract_from_raw(
                raw_payload=raw_payload,
                fixture_id=candidate.fixture_id,
                source_url=resp.url,
                access_method=access_method,
                fetched_at_utc=fetched_at,
                http_status=resp.status,
                raw_content_type=content_type,
            )
        except (AccessBlockedError, EndpointNotAvailableError):
            raise

    def extract_from_raw(
        self,
        raw_payload: dict[str, Any],
        fixture_id: str,
        source_url: str | None = None,
        access_method: str = "raw_replay",
        fetched_at_utc: str | None = None,
        http_status: int | None = None,
        raw_content_type: str = "application/json",
    ) -> ExtractedMatchPayload:
        """Extract structured football research data from FotMob `__NEXT_DATA__` or match JSON."""
        timestamp = fetched_at_utc or utc_now_iso()
        warnings: list[str] = []
        provenance: dict[str, dict[str, Any]] = {}

        # Support both __NEXT_DATA__ wrapper and direct pageProps/API match JSON
        if "props" in raw_payload and isinstance(raw_payload.get("props"), dict):
            page_props = _first_dict(raw_payload["props"].get("pageProps"))
            root_prefix = "__NEXT_DATA__.props.pageProps"
        else:
            page_props = raw_payload
            root_prefix = "root"

        general = _first_dict(page_props.get("general"))
        header = _first_dict(page_props.get("header"))
        content = _first_dict(page_props.get("content"))
        seo = _first_dict(page_props.get("seo"))

        if not general and not header and not content:
            warnings.append("Payload does not contain expected general/header/content sections.")

        def mark(field_name: str, path: str | None, derived: bool = False, note: str | None = None) -> None:
            provenance[field_name] = {
                "source_path": f"{root_prefix}.{path}" if path else None,
                "derived": derived,
                "note": note,
            }

        resolved_id = str(general.get("matchId") or fixture_id)

        # 1. Identity & metadata
        match_identity = {
            "match_id": resolved_id,
            "match_name": general.get("matchName"),
            "match_round": general.get("matchRound"),
            "coverage_level": general.get("coverageLevel"),
            "gender": general.get("gender"),
            "seo_path": seo.get("path"),
        }
        if general.get("matchId") is not None:
            mark("match_identity", "general")

        # 2. League & season
        season_val = general.get("season") or general.get("seasonName")
        if not season_val:
            info_box = _first_dict(_first_dict(content.get("matchFacts")).get("infoBox"))
            tournament = _first_dict(info_box.get("Tournament"))
            season_val = tournament.get("seasonName") or tournament.get("season")
        league_season = {
            "league_id": str(general["leagueId"]) if general.get("leagueId") is not None else None,
            "league_name": general.get("leagueName"),
            "league_round_name": general.get("leagueRoundName"),
            "parent_league_id": (
                str(general["parentLeagueId"])
                if general.get("parentLeagueId") is not None
                else None
            ),
            "country_code": general.get("countryCode"),
            "season": season_val,
        }
        # Our league_registry key, by number (parentLeagueId, else leagueId); None when it is not one of ours.
        league_season["league_key"] = league_key_for(league_season["league_id"], league_season["parent_league_id"])
        if league_season["league_id"] or league_season["league_name"]:
            mark("league_season", "general")
        if not season_val:
            derived_season = derive_season(
                general.get("matchTimeUTCDate") or general.get("matchTimeUTC"), general.get("countryCode")
            )
            if derived_season:
                league_season["season"] = derived_season
                league_season["season_derived"] = True
                mark(
                    "season",
                    "general.matchTimeUTCDate",
                    derived=True,
                    note="FotMob's match page carries no season; derived from the kickoff date and country calendar.",
                )

        # 3. Kickoff & status
        header_status = _first_dict(header.get("status"))
        reason_obj = header_status.get("reason")
        status_label = (
            reason_obj.get("long") or reason_obj.get("short")
            if isinstance(reason_obj, dict)
            else (reason_obj if isinstance(reason_obj, str) else None)
        )
        kickoff_utc = (
            general.get("matchTimeUTCDate")
            or header_status.get("utcTime")
            or general.get("matchTimeUTC")
        )
        kickoff_and_status = {
            "kickoff_utc": kickoff_utc,
            "match_time_utc_display": general.get("matchTimeUTC"),
            "started": (
                general.get("started")
                if general.get("started") is not None
                else header_status.get("started")
            ),
            "finished": (
                general.get("finished")
                if general.get("finished") is not None
                else header_status.get("finished")
            ),
            "cancelled": header_status.get("cancelled"),
            "score_str": header_status.get("scoreStr"),
            "status_text": status_label,
            "live_time": _first_dict(header_status.get("liveTime")).get("short")
            if isinstance(header_status.get("liveTime"), dict)
            else header_status.get("liveTime"),
        }
        if kickoff_utc is not None or header_status:
            mark("kickoff_and_status", "general / header.status")

        # 4. Teams & scores
        header_teams = _first_list(header.get("teams"))
        home_hdr = _first_dict(header_teams[0]) if len(header_teams) > 0 else {}
        away_hdr = _first_dict(header_teams[1]) if len(header_teams) > 1 else {}
        home_gen = _first_dict(general.get("homeTeam"))
        away_gen = _first_dict(general.get("awayTeam"))

        home_id = home_gen.get("id") if home_gen.get("id") is not None else home_hdr.get("id")
        away_id = away_gen.get("id") if away_gen.get("id") is not None else away_hdr.get("id")

        # 5. Match facts (form, infoBox, news/reviews, events)
        match_facts = _first_dict(content.get("matchFacts"))
        home_form, away_form = self._extract_team_form(
            match_facts.get("teamForm"), home_id=home_id, away_id=away_id
        )
        if home_form["form"] or away_form["form"] or home_form["recent_results"] or away_form["recent_results"]:
            mark("team_form", "content.matchFacts.teamForm")
            mark("recent_results", "content.matchFacts.teamForm")

        # 6. Team statistics & xG
        team_stats, extracted_xg = self._extract_stats_and_xg(content.get("stats"))
        if team_stats:
            mark("team_statistics", "content.stats.Periods")

        # Shotmap xG fallback/cross-check
        shotmap = _first_dict(content.get("shotmap"))
        shots = _first_list(shotmap.get("shots"))
        shotmap_xg = self._compute_shotmap_xg(shots, home_id=home_id, away_id=away_id)
        if extracted_xg["home_xg"] is not None or extracted_xg["away_xg"] is not None:
            mark("match_xg", "content.stats.Periods")
        elif shotmap_xg["home_xg"] is not None or shotmap_xg["away_xg"] is not None:
            extracted_xg = {
                "home_xg": shotmap_xg["home_xg"],
                "away_xg": shotmap_xg["away_xg"],
                "home_xga": shotmap_xg["away_xg"],
                "away_xga": shotmap_xg["home_xg"],
                "xg_source": "derived_from_shotmap_sum",
            }
            mark(
                "match_xg",
                "content.shotmap.shots",
                derived=True,
                note="Summed expectedGoals per team from shotmap because team stats xG was absent.",
            )
        else:
            extracted_xg.setdefault("xg_source", None)

        # 7. Lineups, formations, injuries, suspensions
        lineup_raw = _first_dict(content.get("lineup"))
        lineups_data, unavailable_all, suspensions = self._extract_lineups_and_availability(
            lineup_raw, match_facts=match_facts, home_name=home_gen.get("name") or home_hdr.get("name"),
            away_name=away_gen.get("name") or away_hdr.get("name")
        )
        if lineups_data["home"]["starters"] or lineups_data["away"]["starters"] or lineups_data["home"]["formation"] or lineups_data["away"]["formation"]:
            mark("lineups_and_formations", "content.lineup")
        availability_checked = {
            side: bool(_first_dict(lineup_raw.get(key)))
            for side, key in (("home", "homeTeam"), ("away", "awayTeam"))
        }
        if unavailable_all or all(availability_checked.values()):
            mark("injuries_and_availability", "content.lineup.*.unavailable")
        if suspensions or all(availability_checked.values()):
            mark("suspensions", "content.lineup.*.unavailable")

        # 8. Team news / previews / insights
        team_news = self._extract_team_news(match_facts)
        if team_news:
            mark("team_news", "content.matchFacts")

        # 9. Player statistics
        player_stats = self._extract_player_stats(
            content.get("playerStats"), home_id=home_id, away_id=away_id
        )
        if player_stats:
            mark("player_statistics", "content.playerStats")

        # 10. Head-to-head
        h2h = self._extract_h2h(content.get("h2h"))
        if h2h.get("summary") or h2h.get("matches"):
            mark("head_to_head", "content.h2h")

        # 11. Additional match data
        additional = {
            "weather": content.get("weather"),
            "info_box": match_facts.get("infoBox"),
            "events": match_facts.get("events") or header.get("events"),
            "player_of_the_match": match_facts.get("playerOfTheMatch"),
            "attacking_zones": content.get("attackingZones"),
            "momentum_present": bool(content.get("momentum")),
            "shot_count": len(shots) if shots else None,
            "shots": shots if shots else None,
            "has_playoff": content.get("hasPlayoff"),
            "has_pass_network": content.get("hasPassNetwork"),
        }
        if any(v is not None and v is not False for v in additional.values()):
            mark("additional_match_data", "content")

        teams = {
            "home": {
                "team_id": str(home_id) if home_id is not None else None,
                "name": home_gen.get("name") or home_hdr.get("name"),
                "short_name": home_hdr.get("shortName"),
                "score": _safe_int(home_hdr.get("score")),
                "red_cards": _safe_int(home_hdr.get("redCards")),
                "formation": lineups_data["home"].get("formation"),
                "coach": lineups_data["home"].get("coach"),
                "xg": extracted_xg.get("home_xg"),
                "xga": extracted_xg.get("home_xga"),
                "form": home_form["form"],
                "recent_results": home_form["recent_results"],
                "goals_scored_recent": home_form["goals_scored_recent"],
                "goals_conceded_recent": home_form["goals_conceded_recent"],
            },
            "away": {
                "team_id": str(away_id) if away_id is not None else None,
                "name": away_gen.get("name") or away_hdr.get("name"),
                "short_name": away_hdr.get("shortName"),
                "score": _safe_int(away_hdr.get("score")),
                "red_cards": _safe_int(away_hdr.get("redCards")),
                "formation": lineups_data["away"].get("formation"),
                "coach": lineups_data["away"].get("coach"),
                "xg": extracted_xg.get("away_xg"),
                "xga": extracted_xg.get("away_xga"),
                "form": away_form["form"],
                "recent_results": away_form["recent_results"],
                "goals_scored_recent": away_form["goals_scored_recent"],
                "goals_conceded_recent": away_form["goals_conceded_recent"],
            },
        }
        if teams["home"]["name"] or teams["away"]["name"]:
            mark("teams", "general / header.teams")

        additional["availability_checked"] = availability_checked

        extracted_fields = {
            "match_identity": match_identity,
            "league_season": league_season,
            "kickoff_and_status": kickoff_and_status,
            "teams": teams,
            "xg": extracted_xg,
            "team_statistics": team_stats,
            "injuries_and_availability": unavailable_all,
            "suspensions": suspensions,
            "team_news": team_news,
            "lineups_and_formations": lineups_data,
            "player_statistics": player_stats,
            "head_to_head": h2h,
            "additional_match_data": additional,
        }

        return ExtractedMatchPayload(
            provider=self.provider_name,
            fixture_id=resolved_id,
            source_url=source_url,
            access_method=access_method,
            fetched_at_utc=timestamp,
            raw_content_type=raw_content_type,
            raw_payload=raw_payload,
            extracted_fields=extracted_fields,
            field_provenance=provenance,
            warnings=warnings,
            http_status=http_status,
            served_match_id=str(general["matchId"]).strip() if general.get("matchId") not in (None, "") else None,
        )

    def _extract_team_form(
        self, raw_form: Any, home_id: Any, away_id: Any
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        empty = lambda: {
            "form": [],
            "recent_results": [],
            "goals_scored_recent": None,
            "goals_conceded_recent": None,
        }
        home_out = empty()
        away_out = empty()

        if not raw_form:
            return home_out, away_out

        def parse_team_entries(entries: Any) -> dict[str, Any]:
            out = empty()
            if not isinstance(entries, list):
                return out
            scored = 0
            conceded = 0
            has_goals = False
            for item in entries:
                if not isinstance(item, dict):
                    continue
                res = item.get("resultString") or item.get("result")
                if isinstance(res, str) and res.strip():
                    out["form"].append(res.strip())
                score_obj = item.get("score")
                hg = ag = None
                if isinstance(score_obj, str) and "-" in score_obj:
                    parts = [p.strip() for p in score_obj.split("-", 1)]
                    hg, ag = _safe_int(parts[0]), _safe_int(parts[1])
                home_side = _first_dict(item.get("home"))
                away_side = _first_dict(item.get("away"))
                is_home = home_side.get("isOurTeam")
                if is_home is True and hg is not None and ag is not None:
                    scored += hg
                    conceded += ag
                    has_goals = True
                elif is_home is False and hg is not None and ag is not None:
                    scored += ag
                    conceded += hg
                    has_goals = True

                out["recent_results"].append(
                    {
                        "result": res,
                        "score": score_obj,
                        "home": home_side.get("name") or item.get("homeTeamName"),
                        "away": away_side.get("name") or item.get("awayTeamName"),
                        "date": _first_dict(item.get("date")).get("utcTime")
                        if isinstance(item.get("date"), dict)
                        else item.get("date"),
                        "match_link": item.get("linkToMatch"),
                        "tooltip": item.get("tooltipText"),
                    }
                )
            if has_goals:
                out["goals_scored_recent"] = scored
                out["goals_conceded_recent"] = conceded
            return out

        if isinstance(raw_form, list):
            if len(raw_form) >= 1:
                home_out = parse_team_entries(raw_form[0])
            if len(raw_form) >= 2:
                away_out = parse_team_entries(raw_form[1])
        elif isinstance(raw_form, dict):
            if "home" in raw_form or "away" in raw_form:
                home_out = parse_team_entries(raw_form.get("home"))
                away_out = parse_team_entries(raw_form.get("away"))
            else:
                if home_id is not None and str(home_id) in raw_form:
                    home_out = parse_team_entries(raw_form.get(str(home_id)))
                if away_id is not None and str(away_id) in raw_form:
                    away_out = parse_team_entries(raw_form.get(str(away_id)))
        return home_out, away_out

    def _extract_stats_and_xg(
        self, raw_stats: Any
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        team_stats: dict[str, Any] = {}
        xg_info: dict[str, Any] = {
            "home_xg": None,
            "away_xg": None,
            "home_xga": None,
            "away_xga": None,
            "xg_source": None,
        }
        if not isinstance(raw_stats, dict):
            return team_stats, xg_info

        periods = _first_dict(raw_stats.get("Periods"))
        if not periods:
            return team_stats, xg_info

        for period_name, period_obj in periods.items():
            if not isinstance(period_obj, dict):
                continue
            categories_out: dict[str, list[dict[str, Any]]] = {}
            for group in _first_list(period_obj.get("stats")):
                if not isinstance(group, dict):
                    continue
                group_title = str(group.get("title") or group.get("key") or "general")
                items_out: list[dict[str, Any]] = []
                for stat_row in _first_list(group.get("stats")):
                    if not isinstance(stat_row, dict):
                        continue
                    key = stat_row.get("key") or stat_row.get("title")
                    title = stat_row.get("title") or stat_row.get("key")
                    vals = stat_row.get("stats")
                    home_val = vals[0] if isinstance(vals, list) and len(vals) > 0 else None
                    away_val = vals[1] if isinstance(vals, list) and len(vals) > 1 else None
                    items_out.append(
                        {
                            "key": key,
                            "title": title,
                            "home": home_val,
                            "away": away_val,
                            "type": stat_row.get("type"),
                        }
                    )
                    key_lower = str(key or "").lower()
                    title_lower = str(title or "").lower()
                    if period_name.lower() in ("all", "fulltime") and (
                        key_lower in ("expected_goals", "xg")
                        or title_lower in ("expected goals (xg)", "expected goals", "xg")
                    ):
                        hx = _safe_float(home_val)
                        ax = _safe_float(away_val)
                        if hx is not None or ax is not None:
                            xg_info = {
                                "home_xg": hx,
                                "away_xg": ax,
                                "home_xga": ax,
                                "away_xga": hx,
                                "xg_source": f"content.stats.Periods.{period_name}",
                            }
                if items_out:
                    categories_out[group_title] = items_out
            if categories_out:
                team_stats[period_name] = categories_out
        return team_stats, xg_info

    def _compute_shotmap_xg(
        self, shots: list[Any], home_id: Any, away_id: Any
    ) -> dict[str, float | None]:
        if not shots or home_id is None or away_id is None:
            return {"home_xg": None, "away_xg": None}
        home_sum = 0.0
        away_sum = 0.0
        found_any = False
        for shot in shots:
            if not isinstance(shot, dict):
                continue
            xg = _safe_float(shot.get("expectedGoals"))
            if xg is None:
                continue
            tid = shot.get("teamId")
            if tid is not None and str(tid) == str(home_id):
                home_sum += xg
                found_any = True
            elif tid is not None and str(tid) == str(away_id):
                away_sum += xg
                found_any = True
        if not found_any:
            return {"home_xg": None, "away_xg": None}
        return {"home_xg": round(home_sum, 4), "away_xg": round(away_sum, 4)}

    def _extract_lineups_and_availability(
        self,
        lineup_raw: dict[str, Any],
        match_facts: dict[str, Any],
        home_name: str | None,
        away_name: str | None,
    ) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
        result = {
            "lineup_type": lineup_raw.get("lineupType"),
            "source": lineup_raw.get("source"),
            "home": {"formation": None, "coach": None, "starters": [], "substitutes": []},
            "away": {"formation": None, "coach": None, "starters": [], "substitutes": []},
        }
        unavailable_all: list[dict[str, Any]] = []
        suspensions: list[dict[str, Any]] = []

        def parse_player(p: dict[str, Any], side: str, role: str) -> dict[str, Any]:
            perf = _first_dict(p.get("performance"))
            return {
                "player_id": str(p["id"]) if p.get("id") is not None else None,
                "name": p.get("name"),
                "team_side": side,
                "role": role,
                "position": p.get("positionStringShort") or p.get("usualPlayingPositionId"),
                "shirt_number": p.get("shirtNumber"),
                "rating": _safe_float(perf.get("rating") or p.get("rating")),
                "captain": p.get("isCaptain"),
            }

        def parse_unavailable_list(items: Any, side: str, tname: str | None) -> None:
            for item in _first_list(items):
                if not isinstance(item, dict):
                    continue
                unavail_info = _first_dict(item.get("unavailability"))
                reason = (
                    unavail_info.get("type")
                    or unavail_info.get("reason")
                    or item.get("reason")
                    or item.get("injury")
                    or item.get("type")
                )
                expected_ret = unavail_info.get("expectedReturn") or item.get("expectedReturn")
                reason_lower = str(reason or "").lower()
                is_suspension = any(kw in reason_lower for kw in _SUSPENSION_WORDS)
                category = "suspension" if is_suspension else "injury_or_unavailable"
                entry = {
                    "player_id": str(item["id"]) if item.get("id") is not None else None,
                    "name": item.get("name"),
                    "team_side": side,
                    "team_name": tname,
                    "category": category,
                    "reason": reason,
                    "expected_return": expected_ret,
                }
                unavailable_all.append(entry)
                if is_suspension:
                    suspensions.append(entry)

        for side, key, tname in (
            ("home", "homeTeam", home_name),
            ("away", "awayTeam", away_name),
        ):
            team_obj = _first_dict(lineup_raw.get(key))
            coach_obj = team_obj.get("coach")
            coach_name = (
                coach_obj.get("name")
                if isinstance(coach_obj, dict)
                else (coach_obj if isinstance(coach_obj, str) else None)
            )
            result[side]["formation"] = team_obj.get("formation")
            result[side]["coach"] = coach_name

            starters_raw = _first_list(team_obj.get("starters"))
            # FotMob sometimes groups starters as nested lists by formation line or flat list
            flat_starters: list[dict[str, Any]] = []
            for entry in starters_raw:
                if isinstance(entry, list):
                    flat_starters.extend([x for x in entry if isinstance(x, dict)])
                elif isinstance(entry, dict):
                    flat_starters.append(entry)
            result[side]["starters"] = [
                parse_player(p, side, "starter") for p in flat_starters
            ]
            subs_raw = _first_list(team_obj.get("subs"))
            result[side]["substitutes"] = [
                parse_player(p, side, "substitute")
                for p in subs_raw
                if isinstance(p, dict)
            ]
            parse_unavailable_list(team_obj.get("unavailable"), side, tname)
            parse_unavailable_list(team_obj.get("injuries"), side, tname)

        # Also check matchFacts injury/suspension fields if present
        for mf_key in ("injuries", "unavailable", "absences"):
            mf_val = match_facts.get(mf_key)
            if isinstance(mf_val, dict):
                parse_unavailable_list(mf_val.get("home"), "home", home_name)
                parse_unavailable_list(mf_val.get("away"), "away", away_name)
            elif isinstance(mf_val, list):
                parse_unavailable_list(mf_val, "unknown", None)

        return result, unavailable_all, suspensions

    def _extract_team_news(self, match_facts: dict[str, Any]) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for section in ("preReview", "postReview", "insights", "QAData", "news"):
            val = match_facts.get(section)
            if not val:
                continue
            if isinstance(val, list):
                for entry in val:
                    if isinstance(entry, dict):
                        text = (
                            entry.get("text")
                            or entry.get("answer")
                            or entry.get("title")
                            or entry.get("headline")
                            or entry.get("summary")
                        )
                        if text:
                            items.append(
                                {
                                    "section": section,
                                    "title": entry.get("title") or entry.get("question"),
                                    "text": text,
                                    "team_id": entry.get("teamId"),
                                }
                            )
                    elif isinstance(entry, str) and entry.strip():
                        items.append({"section": section, "title": None, "text": entry.strip()})
            elif isinstance(val, dict):
                text = val.get("text") or val.get("summary") or val.get("title")
                if text:
                    items.append({"section": section, "title": val.get("title"), "text": text})
                for sub_key in ("items", "insights", "articles"):
                    for sub in _first_list(val.get(sub_key)):
                        if isinstance(sub, dict):
                            stext = sub.get("text") or sub.get("title") or sub.get("summary")
                            if stext:
                                items.append(
                                    {
                                        "section": f"{section}.{sub_key}",
                                        "title": sub.get("title"),
                                        "text": stext,
                                        "team_id": sub.get("teamId"),
                                    }
                                )
        return items

    def _extract_player_stats(
        self, raw_player_stats: Any, home_id: Any, away_id: Any
    ) -> list[dict[str, Any]]:
        if not isinstance(raw_player_stats, dict):
            return []
        records: list[dict[str, Any]] = []
        for pid, pdata in raw_player_stats.items():
            if not isinstance(pdata, dict):
                continue
            tid = pdata.get("teamId")
            side = None
            if tid is not None and home_id is not None and str(tid) == str(home_id):
                side = "home"
            elif tid is not None and away_id is not None and str(tid) == str(away_id):
                side = "away"
            flat_stats: dict[str, Any] = {}
            for section in _first_list(pdata.get("stats")):
                if not isinstance(section, dict):
                    continue
                inner = _first_dict(section.get("stats"))
                for stat_name, stat_obj in inner.items():
                    if isinstance(stat_obj, dict):
                        stat_inner = _first_dict(stat_obj.get("stat"))
                        flat_stats[stat_name] = stat_inner.get("value", stat_obj.get("value"))
                    else:
                        flat_stats[stat_name] = stat_obj
            records.append(
                {
                    "player_id": str(pdata.get("id") or pid),
                    "name": pdata.get("name"),
                    "team_id": str(tid) if tid is not None else None,
                    "team_side": side,
                    "is_goalkeeper": pdata.get("isGoalkeeper"),
                    "stats": flat_stats,
                }
            )
        return records

    def _extract_h2h(self, raw_h2h: Any) -> dict[str, Any]:
        if not isinstance(raw_h2h, dict):
            return {"summary": None, "matches": []}
        matches_out: list[dict[str, Any]] = []
        for m in _first_list(raw_h2h.get("matches")):
            if not isinstance(m, dict):
                continue
            home = _first_dict(m.get("home"))
            away = _first_dict(m.get("away"))
            league = _first_dict(m.get("league"))
            status = _first_dict(m.get("status"))
            matches_out.append(
                {
                    "match_url": m.get("matchUrl"),
                    "time_utc": _first_dict(m.get("time")).get("utcTime")
                    if isinstance(m.get("time"), dict)
                    else m.get("time"),
                    "league": league.get("name"),
                    "home_team": home.get("name"),
                    "away_team": away.get("name"),
                    "score_str": status.get("scoreStr"),
                    "finished": m.get("finished"),
                }
            )
        return {
            "summary": raw_h2h.get("summary"),
            "matches": matches_out,
        }

    def known_fields_catalog(self) -> list[dict[str, str]]:
        return [
            {
                "field_group": "match_identity",
                "raw_path": "pageProps.general.{matchId,matchName,matchRound,coverageLevel,gender}",
                "availability": "High on public match pages",
            },
            {
                "field_group": "league_season",
                "raw_path": "pageProps.general.{leagueId,leagueName,parentLeagueId,countryCode,leagueRoundName}",
                "availability": "High on public match pages; season may require infoBox fallback",
            },
            {
                "field_group": "kickoff_and_status",
                "raw_path": "pageProps.general.matchTimeUTCDate + pageProps.header.status",
                "availability": "High",
            },
            {
                "field_group": "teams_and_scores",
                "raw_path": "pageProps.general.{homeTeam,awayTeam} + pageProps.header.teams",
                "availability": "High",
            },
            {
                "field_group": "team_form_and_recent_results",
                "raw_path": "pageProps.content.matchFacts.teamForm",
                "availability": "Medium-High (depends on league coverage and fixture timing)",
            },
            {
                "field_group": "xg_and_xga",
                "raw_path": "pageProps.content.stats.Periods.All (or derived from content.shotmap.shots)",
                "availability": "Medium (available for leagues with xG coverage after/during match)",
            },
            {
                "field_group": "team_statistics",
                "raw_path": "pageProps.content.stats.Periods",
                "availability": "Medium-High for finished/live covered matches; absent pre-match",
            },
            {
                "field_group": "injuries_and_suspensions",
                "raw_path": "pageProps.content.lineup.{homeTeam,awayTeam}.unavailable",
                "availability": "Low-Medium (depends on league coverage & pre-match availability data)",
            },
            {
                "field_group": "team_news_and_insights",
                "raw_path": "pageProps.content.matchFacts.{preReview,postReview,insights,QAData}",
                "availability": "Low-Medium (primarily major leagues)",
            },
            {
                "field_group": "lineups_and_formations",
                "raw_path": "pageProps.content.lineup.{homeTeam,awayTeam}.{formation,coach,starters,subs}",
                "availability": "Medium-High close to kickoff and post-match",
            },
            {
                "field_group": "player_statistics",
                "raw_path": "pageProps.content.playerStats",
                "availability": "Medium (post-match for covered competitions)",
            },
            {
                "field_group": "head_to_head",
                "raw_path": "pageProps.content.h2h.{summary,matches}",
                "availability": "Medium-High",
            },
            {
                "field_group": "additional_match_data",
                "raw_path": "pageProps.content.{weather,shotmap,attackingZones,momentum} + matchFacts.infoBox",
                "availability": "Variable by competition coverageLevel",
            },
        ]
