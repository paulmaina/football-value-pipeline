"""What football_performance_report.xlsx shows, read from files the review has already written (display only).

Fresh start (Paul, 16 Dec 2026; docs/plan.md, Decisions, "Performance workbook: fresh start and redesign"): the
workbook shows the picks of forecast runs from the tracking start, the first archived run generated at or after
performance_workbook_config.json `tracking_from_utc`. Earlier picks stay in the repository, the weekly report and every
study. Two lists, Asian handicap picks only:

  master   performance/price_edge_v27/master_shortlist_picks.csv   (the live master's graded picks)
  lucky    performance/price_edge_v27/lucky_picks_picks.csv

Beside them, the picks the price-drift skip left out while it was on (19-22 Dec 2026), graded by the review the same way:

  skipped  performance/price_edge_v27/master_drift_skipped_picks.csv   (price_drift_review.py)

Since 22 Dec 2026 no pick is skipped for its price move; drift_line shows how the picks that drifted 0.5+ points against
the bet do beside the rest (price_drift_review.watch_group).

Lucky_Picks are bet as trebles since 19 Dec 2026 (lucky-picks-v9): the workbook shows each treble from the review's
Lucky section (lucky_multibet.bets); sets drawn before then stay readable as one multibet each.

Closing-line value is the CLV scoreboard's raw basis (price taken / Pinnacle's closing price - 1). Its per-pick file
leaves out picks inside a locked holdout, so those are counted in totals only, as everywhere else: the review tags the
picks this workbook shows (tag_closing_groups) and the scoreboard writes their totals beside its other groups.

A placed-bet ledger (bet_ledger.py) is private: its figures only ever go into the private copy of the workbook.
Nothing here grades, selects or switches anything. Standard library only, apart from the review's tagging.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import json
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from csv_utils import dict_reader
import excel_book as xb

CONFIG = Path(__file__).with_name('performance_workbook_config.json')
TRACKING = Path('price_edge_v27')
LISTS = ('master', 'lucky')
NAMES = {'master': 'Master', 'lucky': 'Lucky_Picks'}
# The live master's graded file by master_shortlist_config.json `live` (dormant masters keep their own files).
MASTER_FILES = {'previous': 'master_shortlist_picks.csv', 'new': 'master_shortlist_picks.csv',
                'strong': 'master_shortlist_strong_picks.csv', 'old': 'master_shortlist_old_picks.csv'}
LUCKY_FILE = 'lucky_picks_picks.csv'
SKIPPED = 'skipped'  # the price-drift skip's left-out picks (price_drift_review.GRADED_FILE); not one of LISTS
# The release switches; None reads the pipeline's own (master_shortlist.CONFIG, team_research.RESEARCH_CONFIG).
MASTER_CONFIG: Optional[Path] = None
RESEARCH_CONFIG: Optional[Path] = None

RESULTS = {'WON': 'Won', 'HALF_WON': 'Half won', 'REFUNDED': 'Refund', 'HALF_LOST': 'Half lost', 'LOST': 'Lost'}
WON, LOST = ('WON', 'HALF_WON'), ('LOST', 'HALF_LOST')
NOT_GRADED, UNVERIFIED = 'Not graded yet', 'Not graded yet (result not verified)'
PLUS, OTHER = 'plus', 'other'
TOTALS_ONLY, NO_CLOSE = 'in totals only', 'no closing price'
PERIODS = {'start': 'since start', 'week': 'last 7 days'}
PERIOD_DAYS = 7
Z95 = 1.959963984540054

# Each monitored release: its switch (config attribute, key path), the released and rolled-back values and texts;
# for research, the scope (European or domestic), its entry in research_v5_monitoring.json and its minimum sample.
RELEASES = {
    'master': {'config': 'MASTER_CONFIG', 'path': ('live',), 'released': 'new', 'rolled': 'old',
               'live': 'Live (new master)', 'back': 'Rolled back to the old master',
               # Since 23 Nov 2026: the strong-team master live, today's master its shadow baseline.
               'strong': 'strong', 'strong_live': "Live (strong-team master; today's master in shadow)",
               # Since 28 Nov 2026: the previous master live alone, no shadow and no comparison.
               'previous': 'previous', 'previous_live': 'Live (previous master on Asian handicap lines only, the only master list; no shadow)'},
    'v5': {'config': 'RESEARCH_CONFIG', 'path': ('live', 'domestic'), 'released': 'v5', 'rolled': 'v4',
           'live': 'Live (research v5: C6, C6S2 and A2 together)', 'back': 'Rolled back to research v4', 'european': False,
           'figures': 'rollback', 'matches': 'domestic', 'minimum': ('MIN_MATCHES', 'MIN_WEEKS')},
    'v6': {'config': 'RESEARCH_CONFIG', 'path': ('live', 'european'), 'released': 'v6', 'rolled': 'v4',
           'live': 'Live (research v6)', 'back': 'Rolled back to CE (research v4)', 'european': True,
           'figures': 'ce3n', 'matches': 'European (UCL/UEL)', 'minimum': ('CE3N_MIN_MATCHES', 'CE3N_MIN_WEEKS')},
}


# --- reading -----------------------------------------------------------------------------------------------------

def load_json(path: Path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def load(root: Path, relative: str | Path) -> dict:
    return load_json(Path(root) / 'performance' / relative)


def read_rows(path: Path) -> List[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(dict_reader(handle))


def config_path(key: str) -> Path:
    """The release's switch file: the same one the pipeline reads, unless overridden here."""
    name = RELEASES[key]['config']
    if globals()[name] is not None:
        return Path(globals()[name])
    if name == 'MASTER_CONFIG':
        import master_shortlist
        return Path(master_shortlist.CONFIG)
    import team_research
    return Path(team_research.RESEARCH_CONFIG)


def switch(key: str) -> Tuple[Optional[str], str]:
    """(the switch's value, '') or (None, why it can't be read)."""
    spec = RELEASES[key]
    path = config_path(key)
    where = f"{path.name} {'.'.join(spec['path'])}"
    try:
        value: Any = json.loads(path.read_text(encoding='utf-8'))
        for part in spec['path']:
            value = value[part]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, f'{where} could not be read ({type(exc).__name__})'
    if value not in (spec['released'], spec['rolled'], spec.get('strong'), spec.get('previous')):
        return None, f'{where} is {value!r}, expected "{spec["released"]}" or "{spec["rolled"]}"'
    return value, ''


def live_list(root: Path) -> str:
    """Which master is live now, from master_shortlist_config.json's switch; the review's record only when the switch
    can't be read."""
    value, _ = switch('master')
    if value is not None:
        return value
    recorded = load(root, TRACKING / 'summary.json').get('live_master_list')
    return recorded if recorded in MASTER_FILES else 'previous'


def graded_file(root: Path, which: str) -> Path:
    if which == SKIPPED:
        from price_drift_review import GRADED_FILE
        return Path(root) / 'performance' / TRACKING / GRADED_FILE
    name = LUCKY_FILE if which == 'lucky' else MASTER_FILES[live_list(root)]
    return Path(root) / 'performance' / TRACKING / name


# --- the tracking start --------------------------------------------------------------------------------------------

def settings(path: Optional[Path] = None) -> dict:
    """The workbook's settings, checked: a timezone-aware tracking_from_utc (or null) and two positive counts."""
    data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    raw = data['tracking_from_utc']
    if raw is not None and datetime.fromisoformat(str(raw).replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('performance_workbook_config.json tracking_from_utc needs a timezone')
    for key in ('judge_after_graded_picks', 'few_graded_picks'):
        if type(data[key]) is not int or data[key] < 1:
            raise ValueError(f'performance_workbook_config.json {key} must be a positive integer')
    return {'from': xb.parse_utc(raw), 'judge': data['judge_after_graded_picks'], 'few': data['few_graded_picks']}


def tracking_start(root: Path) -> Optional[datetime]:
    """Generation time of the first archived forecast run generated at or after tracking_from_utc, or None."""
    since = settings()['from']
    base = Path(root) / 'performance' / 'snapshots'
    if since is None or not base.exists():
        return None
    stamps = [xb.parse_utc(load_json(path).get('generated_at_utc')) for path in base.glob('*/selection_summary.json')
              if not path.parent.name.startswith('.capture-')]
    return min((s for s in stamps if s is not None and s >= since), default=None)


def shown(row: Mapping, start: Optional[datetime]) -> bool:
    """Whether the workbook shows this graded row: an Asian handicap pick of a run since the start."""
    from asian_handicap import parse_label
    generated = xb.parse_utc(row.get('snapshot_generated_utc'))
    return (start is not None and generated is not None and generated >= start
            and parse_label(row.get('market') or row.get('market_to_bet')) is not None)


def in_last_week(kickoff: Optional[datetime], clock: Optional[datetime]) -> bool:
    return kickoff is not None and clock is not None and clock - timedelta(days=PERIOD_DAYS) < kickoff <= clock


# --- closing-line totals (written by the review) -------------------------------------------------------------------

def closing_tag(which: str, period: str) -> str:
    return f'workbook {which}: {PERIODS[period]}'


def tag_closing_groups(root: Path, clock: datetime, lucky, master):
    """Copies of the review's tagged frames (lucky_review.tagged) whose rows this workbook shows also carry its closing
    tags, so the CLV scoreboard writes their totals with its other groups. Unchanged before tracking starts."""
    import pandas as pd
    start = tracking_start(root)
    if start is None:
        return lucky, master
    out = []
    for which, frame in (('lucky', lucky), ('master', master)):
        tags = []
        for row in frame.to_dict('records'):
            own = tuple(row.get('clv_group') or ()) if isinstance(row.get('clv_group'), tuple) else ()
            if shown(row, start):
                own += (closing_tag(which, 'start'),)
                if in_last_week(xb.parse_utc(row.get('kickoff_utc')), clock):
                    own += (closing_tag(which, 'week'),)
            tags.append(own or None)
        out.append(frame.assign(clv_group=pd.Series(tags, index=frame.index, dtype=object)))
    return out[0], out[1]


def closing_totals(root: Path, which: str, period: str) -> dict:
    """{'raw': mean raw CLV or None, 'n': picks with one, 'margin_free': ..., 'margin_free_n': ...} from the CLV
    scoreboard's totals."""
    groups = load(root, 'clv_scoreboard/summary.json').get('groups') or {}
    found = groups.get(closing_tag(which, period)) or {}
    raw, fair = found.get('raw_clv') or {}, found.get('clv') or {}
    return {'raw': xb.number(raw.get('mean')), 'n': int(raw.get('n') or 0),
            'margin_free': xb.number(fair.get('mean')), 'margin_free_n': int(fair.get('n') or 0)}


def pick_closes(root: Path) -> Dict[tuple, Any]:
    """Raw CLV per pick from the scoreboard's per-pick file (picks outside every locked holdout)."""
    lists = {'master': 'master', 'Lucky_Picks': 'lucky'}
    out = {}
    for row in read_rows(Path(root) / 'performance' / 'clv_scoreboard' / 'picks.csv'):
        if row.get('list') in lists:
            value = xb.number(row.get('raw_clv'))
            out[(lists[row['list']], *_offer(row, row.get('market'), row.get('price_taken')))] = \
                NO_CLOSE if value is None else value
    return out


# --- picks ---------------------------------------------------------------------------------------------------------

def fixture_identity(row: Mapping) -> Tuple[str, str, str, str]:
    kickoff = xb.parse_utc(row.get('kickoff_utc'))
    return (str(row.get('league') or ''), str(row.get('home_team') or ''), str(row.get('away_team') or ''),
            kickoff.isoformat() if kickoff else '')


def _offer(row: Mapping, market: Any, price: Any) -> tuple:
    value = xb.number(price)
    return (*fixture_identity(row), str(market or ''), None if value is None else round(value, 4))


def line_text(line: float) -> str:
    return '0' if line == 0 else f'{line:+.2f}'


def bet_text(home: str, away: str, side: str, line: float) -> str:
    """'Celta Vigo +1.00', or 'Celta Vigo AH 0' for the zero line."""
    team = home if side == 'home' else away
    return f'{team} AH 0' if line == 0 else f'{team} {line_text(line)}'


def week_of(kickoff: Optional[datetime]) -> str:
    if kickoff is None:
        return 'not recorded'
    iso = kickoff.isocalendar()
    return f'{iso.year}-W{iso.week:02d}'


def outcome(status: str) -> str:
    return RESULTS.get(status) or (UNVERIFIED if status == 'UNVERIFIED_FIXTURE_OR_RESULT' else NOT_GRADED)


def _text(value: Any, missing: str = 'not recorded') -> str:
    return str(value).strip() if xb.present(value) else missing


def _first(row: Mapping, columns: Iterable[str]) -> Optional[float]:
    return next((v for v in (xb.number(row.get(c)) for c in columns) if v is not None), None)


def picks(root: Path, which: str, start: Optional[datetime], closes: Optional[dict] = None) -> List[dict]:
    """One display record per graded-file row of a list that the workbook shows (or of the skipped picks, SKIPPED), in
    kickoff order."""
    from asian_handicap import parse_label
    from price_drift_review import move, watch_group, watch_settings
    closes = pick_closes(root) if closes is None else closes
    watch = watch_settings()
    columns = (('lucky_score', 'ranking_no_loss_probability') if which == 'lucky' else
               ('ranking_no_loss_probability', 'master_no_loss_probability'))
    out = []
    for row in read_rows(graded_file(root, which)):
        if not shown(row, start):
            continue
        market = row.get('market') or row.get('market_to_bet')
        side, line = parse_label(market)
        status = str(row.get('result_status') or '')
        profit = xb.number(row.get('unit_profit')) if status in RESULTS else None
        kickoff, home, away = xb.parse_utc(row.get('kickoff_utc')), _text(row.get('home_team')), _text(row.get('away_team'))
        offer = _offer(row, market, row.get('offered_decimal_odds'))
        out.append({
            'list': which, 'offer': offer, 'fixture': fixture_identity(row), 'kickoff': kickoff, 'week': week_of(kickoff),
            'league': _text(row.get('league')), 'home': home, 'away': away, 'match': f'{home} v {away}', 'side': side,
            'line': line, 'bet': bet_text(home, away, side, line), 'line_group': PLUS if line > 0 else OTHER,
            'price': xb.number(row.get('offered_decimal_odds')), 'p_no_loss': _first(row, columns),
            'tier': _text(row.get('new_master_tier')), 'draw_group': _text(row.get('lucky_draw_group')),
            'heads_up': _text(row.get('heads_up_direction')), 'score': _text(row.get('final_score'), '') or None,
            'status': status if profit is not None else 'NOT_GRADED' if status in RESULTS else status, 'profit': profit,
            'raw_clv': NOT_GRADED.lower() if profit is None else closes.get((which, *offer), TOTALS_ONLY),
            # The offer's price move in points (negative: against the bet), whether its run made the master under the
            # price-drift skip (19-22 Dec 2026), and its group in the review of drifted picks since then.
            'move': move(row), 'under_skip': xb.number(row.get('new_master_price_drift_limit')) is not None,
            'drift_group': watch_group(row, watch)})
    return sorted(out, key=lambda p: (p['fixture'][3] or '9999', p['match'], p['bet']))


def merged(by_list: Mapping[str, Sequence[dict]]) -> List[dict]:
    """The lists' picks with the same bet at the same price on one row ('lists' says which), newest kickoff first. A
    list whose latest run took another bet or price on the match keeps its own row."""
    rows: Dict[tuple, dict] = {}
    for which in LISTS:
        for p in by_list.get(which) or []:
            row = rows.setdefault(p['offer'], {**p, 'lists': [], 'tier': None, 'draw_group': None})
            row['lists'].append(which)
            row['tier' if which == 'master' else 'draw_group'] = p['tier' if which == 'master' else 'draw_group']
            if not isinstance(row['raw_clv'], float) and isinstance(p['raw_clv'], float):
                row['raw_clv'] = p['raw_clv']
    ordered = sorted(rows.values(), key=lambda p: (p['match'], p['bet']))
    return sorted(ordered, key=lambda p: p['fixture'][3], reverse=True)


# --- figures -------------------------------------------------------------------------------------------------------

def mean(values: Sequence[float]) -> Optional[float]:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def stats(rows: Sequence[dict]) -> dict:
    """Settled picks at 1-unit stakes: won and lost count half results; refunds are neither."""
    graded = [r for r in rows if r['profit'] is not None]
    n, won, lost = len(graded), sum(r['status'] in WON for r in graded), sum(r['status'] in LOST for r in graded)
    units = sum(r['profit'] for r in graded)
    return {'picks': len(rows), 'graded': n, 'waiting': len(rows) - n, 'won': won, 'lost': lost,
            'refunded': n - won - lost, 'no_loss': (n - lost) / n if n else None, 'lost_rate': lost / n if n else None,
            'predicted': mean([r['p_no_loss'] for r in graded]), 'units': units if n else None,
            'per_bet': units / n if n else None, 'lost_range': share_range(lost, n),
            'return_range': mean_range([r['profit'] for r in graded])}


def share_range(count: int, n: int) -> Optional[Tuple[float, float]]:
    """The 95% (Wilson) interval of a share, each pick counted as independent."""
    if not n:
        return None
    p, z = count / n, Z95
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - half) / (1 + z * z / n)), min(1.0, (centre + half) / (1 + z * z / n))


def mean_range(values: Sequence[float]) -> Optional[Tuple[float, float]]:
    """The 95% interval of a mean (normal), each pick counted as independent; None under two values."""
    if len(values) < 2:
        return None
    centre = sum(values) / len(values)
    half = Z95 * math.sqrt(sum((v - centre) ** 2 for v in values) / (len(values) - 1) / len(values))
    return centre - half, centre + half


def current_run(rows: Sequence[dict]) -> str:
    """'3 wins' or '2 losses': the latest settled picks in a row with the same result; refunds are passed over."""
    signs = ['win' if r['status'] in WON else 'loss' for r in rows
             if r['profit'] is not None and (r['status'] in WON or r['status'] in LOST)]
    if not signs:
        return 'none yet'
    length = 1
    while length < len(signs) and signs[-length - 1] == signs[-1]:
        length += 1
    return f"{length} {signs[-1]}" + ('' if length == 1 else 'es' if signs[-1] == 'loss' else 's')


def verdict(st: Mapping, judge: int) -> Tuple[str, str]:
    """(one plain line, its look) for a list: too early, ahead, behind or no clear result."""
    if not st['graded']:
        return f'Nothing to judge yet (no graded picks; needs about {judge})', 'info'
    if st['graded'] < judge:
        return f"Too early to judge ({st['graded']} graded; needs about {judge})", 'info'
    low, high = st['return_range']
    figures = f"{st['per_bet']:+.1%} per bet over {st['graded']} graded picks; likely between {low:+.1%} and {high:+.1%}"
    if low > 0:
        return f'Making money so far: {figures}', 'good'
    if high < 0:
        return f'Losing money so far: {figures}', 'bad'
    return f'No clear profit or loss yet: {figures}', 'warn'


def goal_margin(p: Mapping) -> Optional[int]:
    """The backed team's goals minus the opponent's, from the final score."""
    try:
        home, away = (int(x) for x in str(p['score']).split('-'))
    except (TypeError, ValueError):
        return None
    return home - away if p['side'] == 'home' else away - home


REASONS = ('blowout (opponent won by 2+)', 'narrow defeat (lost by 1)', 'draw on a minus line',
           'won by too little for the minus line', 'score not recorded')


def loss_reason(margin: Optional[int]) -> str:
    """Why a lost or half-lost pick lost, from the backed team's goal margin (a draw or a win only loses on a minus
    line)."""
    if margin is None:
        return REASONS[4]
    return REASONS[0] if margin <= -2 else REASONS[1] if margin == -1 else REASONS[2] if margin == 0 else REASONS[3]


# --- the Lucky multibet ---------------------------------------------------------------------------------------------

def multibet(root: Path, start: Optional[datetime]) -> dict:
    """The weekly review's Lucky multibet section (lucky_multibet.py) for the sets this workbook tracks that were drawn
    before the trebles (lucky-picks-v9 sets are bet as trebles: trebles()), with the running totals and totals counted
    over those sets only."""
    import lucky_multibet
    info = load(root, TRACKING / 'summary.json').get(lucky_multibet.KEY) or {}
    dealt = {e.get('set_start_utc') for e in info.get('bets') or []}
    entries, multi, singles = [], 0.0, 0.0
    for e in info.get('sets') or []:
        made = xb.parse_utc(e.get('run_generated_utc'))
        if start is None or made is None or made < start or e.get('set_start_utc') in dealt:
            continue
        multi, singles = multi + (e.get('multibet_return') or 0.0), singles + (e.get('singles_return') or 0.0)
        entries.append({**e, 'multibet_running': multi, 'singles_running': singles})
    found = {'sets': entries, 'totals': lucky_multibet.totals(entries)}
    return {**found, 'line': lucky_multibet.headline(found) if entries else 'Lucky multibet: no set yet.'}


def trebles(root: Path, start: Optional[datetime]) -> dict:
    """The weekly review's Lucky trebles (lucky_multibet.bets: each lucky-picks-v9 set dealt into trebles, a short
    set's last bet a double or a single) for the sets this workbook tracks, oldest first, with the running total and
    totals counted over those bets only."""
    import lucky_multibet
    info = load(root, TRACKING / 'summary.json').get(lucky_multibet.KEY) or {}
    runs = {e.get('set_start_utc'): e.get('run_generated_utc') for e in info.get('sets') or []}
    entries, running = [], 0.0
    for e in info.get('bets') or []:
        made = xb.parse_utc(e.get('run_generated_utc') or runs.get(e.get('set_start_utc')))
        if start is None or made is None or made < start:
            continue
        running += e.get('return') or 0.0
        entries.append({**e, 'running': running})
    found = {'bets': entries, 'bet_totals': lucky_multibet.bet_totals(entries)}
    return {**found, 'line': lucky_multibet.bet_headline(found) if entries else 'Lucky trebles: no treble yet.'}


def bet_name(legs: int) -> str:
    return {1: 'Single', 2: 'Double', 3: 'Treble'}.get(legs, f'{legs}-fold')


def bet_legs(entry: Mapping) -> str:
    """The picks of one Lucky bet, one per line: 'Celta Vigo +1.00 @ 1.45 (Celta Vigo v Getafe): Won'."""
    from asian_handicap import parse_label
    out = []
    for leg in entry.get('picks') or []:
        home, away = _text(leg.get('home_team')), _text(leg.get('away_team'))
        parsed = parse_label(leg.get('market'))
        bet = bet_text(home, away, *parsed) if parsed is not None else _text(leg.get('market'))
        price = xb.number(leg.get('offered_decimal_odds'))
        out.append(f"{bet}{'' if price is None else f' @ {price:.2f}'} ({home} v {away}): "
                   f"{outcome(str(leg.get('result_status') or ''))}")
    return '\n'.join(out) or 'not recorded'


# --- price moves ----------------------------------------------------------------------------------------------------

def drift_line(by_list: Mapping[str, Sequence[dict]]) -> str:
    """How the picks that drifted against the bet do beside the rest, per list (runs since the skip was switched off)."""
    from price_drift_review import DRIFTED, REST, watch_settings
    points = watch_settings()['min_points_against']
    text = 'Since 22 Dec 2026 a price move against a pick no longer keeps it off a list.'
    for which in LISTS:
        groups = {g: [p for p in by_list.get(which) or [] if p['drift_group'] == g] for g in (DRIFTED, REST)}
        if not any(groups.values()):
            text += f' {NAMES[which]}: no pick since then yet.'
            continue
        text += (f' {NAMES[which]}, moved {points:g}+ points against: {_summary(stats(groups[DRIFTED]), "pick")}. '
                 f'{NAMES[which]}, the rest: {_summary(stats(groups[REST]), "pick")}.')
    return text


# --- the price-drift skip (19-22 Dec 2026) ----------------------------------------------------------------------------

def skipped(root: Path, start: Optional[datetime]) -> List[dict]:
    """The picks the price-drift skip left out (price_drift_review.py) that the workbook's period covers, as display
    records like picks(), newest kickoff first."""
    rows = picks(root, SKIPPED, start, closes={})
    return sorted(rows, key=lambda p: p['fixture'][3], reverse=True)


def skipped_matches(found: Sequence[dict], master: Sequence[dict]) -> Tuple[List[dict], List[dict]]:
    """The match-level groups, one observation per fixture in both (price_drift_review.one_per_match): matches with a
    skipped offer and no master pick, each counted once by its skipped offer with the highest predicted no-loss; and the
    master's picks of runs made under the skip."""
    from price_drift_review import one_per_match
    key, chance = (lambda p: p['fixture']), (lambda p: p['p_no_loss'])
    picked = {p['fixture'] for p in master}
    return (one_per_match(found, key, chance, picked),
            one_per_match([p for p in master if p['under_skip']], key, chance))


def _summary(st: Mapping, noun: str) -> str:
    text = f"{st['picks']} {noun}{'' if st['picks'] == 1 else 'es' if noun.endswith('ch') else 's'}"
    if not st['graded']:
        return text + ', none graded yet'
    return (f"{text}, {st['graded']} graded: {st['won']} won, {st['refunded']} refunded, {st['lost']} lost "
            f"(no-loss rate {st['no_loss']:.1%}), {st['units']:+.2f} units at 1 unit each ({st['per_bet']:+.1%} per "
            'bet)')


def skipped_line(found: Sequence[dict], master: Sequence[dict]) -> str:
    """How the skipped picks did: first match by match beside the master's picks of the same runs (one observation per
    fixture in both, the comparison to judge the skip by), then offer by offer (every skipped line, for auditing)."""
    if not found:
        return 'No pick has been skipped for a price move yet.'
    skipped_, kept = skipped_matches(found, master)
    st, offers, own = stats(skipped_), stats(found), stats(kept)
    text = ('Match by match (one pick per match; a match the master still bet on another line is not counted): '
            + _summary(st, 'skipped match') + '.')
    if st['waiting']:
        text += f" {st['waiting']} waiting for a result."
    if own['graded']:
        text += (f" The master's own picks over the same runs: no-loss rate {own['no_loss']:.1%}, "
                 f"{own['per_bet']:+.1%} per bet over {own['graded']} graded match{'' if own['graded'] == 1 else 'es'}.")
    text += ' Offer by offer: ' + _summary(offers, 'skipped offer') + '.'
    if offers['waiting']:
        text += f" {offers['waiting']} waiting for a result."
    return text


# --- review flags --------------------------------------------------------------------------------------------------

def reviews(root: Path) -> List[dict]:
    """Progress towards each review flag, as the weekly price-edge review counts it (its own picks, earlier ones
    included): the flag, what it decides, the counts against their target and whether it is due."""
    summary = load(root, TRACKING / 'summary.json')
    lucky = summary.get('lucky_tier_review') or {}
    plus = lucky.get('plus_lines') or {}
    heads, championship = summary.get('master_heads_up_review') or {}, summary.get('championship_review') or {}
    lines, tiers = plus.get('master_line_groups') or {}, lucky.get('groups') or {}

    def counts(groups: Mapping, names: Sequence[Tuple[str, str]], need: Any) -> List[Tuple[str, int, int]]:
        return [(label, int(groups[key].get('graded') or 0), int(need)) for key, label in names
                if need and isinstance(groups.get(key), dict)]
    target = (heads.get('bar') or {}).get('review_graded_ah_picks')
    league = championship.get('review_after_master_picks')
    return [
        {'flag': 'LUCKY PLUS-LINE', 'question': 'Do plus lines really lose less often than other lines?',
         'counts': counts(lines, ((PLUS, 'master plus lines'), (OTHER, 'master other lines')),
                          plus.get('graded_master_picks_per_group')), 'due': bool(plus.get('due'))},
        {'flag': 'LUCKY TIER', 'question': 'Do picks both views back do better than the rest?',
         'counts': counts(tiers, (('both agree', 'both agree'), ('cagey-backed', 'cagey-backed')),
                          lucky.get('graded_picks_per_tier')), 'due': bool(lucky.get('due'))},
        {'flag': 'HEADS-UP', 'question': 'Do the Heads-up warnings say anything about losses?',
         'counts': [('master picks', int(heads.get('graded_ah_picks') or 0), int(target))] if target else [],
         'due': bool(heads.get('review_due'))},
        {'flag': 'CHAMPIONSHIP', 'question': 'Should the Championship stay in the lists?',
         'counts': [('master picks', int(championship.get('master_graded') or 0), int(league))] if league else [],
         'due': bool(championship.get('due'))}]


# --- placed bets (private) -----------------------------------------------------------------------------------------

def private_copy(root: Path, name: str) -> Path:
    """The git-ignored copy of the workbook that holds the placed bets."""
    from bet_ledger import DIRECTORY
    return Path(root) / DIRECTORY / name


def placed_bets(root: Path, recommended: Mapping[str, Sequence[dict]], start: Optional[datetime]) -> Optional[dict]:
    """The private ledger's bets, oldest kickoff first, with their grades (graded_bets.csv), running balance per
    currency and the recommendation on the same match; None without a ledger, {'problem': why} for an invalid one."""
    import bet_ledger
    from performance_tracking import fixture_key
    path = Path(root) / bet_ledger.INPUT
    if not path.exists():
        return None
    try:
        rows = bet_ledger.read(path)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        return {'problem': str(exc)}
    terms = lambda r: (r.get('bet_id'), r.get('market'), xb.number(r.get('stake')), xb.number(r.get('offered_decimal_odds')))
    grades = {terms(r): r for r in read_rows(path.parent / 'graded_bets.csv')}
    found: Dict[str, List[dict]] = {}
    for which in LISTS:
        for p in recommended.get(which) or []:
            league, home, away, kickoff = p['fixture']
            key = fixture_key({'league': league, 'home_team': home, 'away_team': away, 'kickoff_utc': kickoff})
            found.setdefault(key, []).append(p)
    out, balance = [], {}
    for row in sorted(rows, key=lambda r: (r['kickoff_utc'], r['placed_at_utc'], r['bet_id'])):
        grade, currency = grades.get(terms(row)) or {}, row['currency']
        profit = xb.number(grade.get('cash_profit'))
        if profit is not None:
            balance[currency] = balance.get(currency, 0.0) + profit
        options = found.get(fixture_key(row)) or []
        same = [p for p in options if p['offer'][4] == row['market']]
        picks_ = same or options
        placed = xb.parse_utc(row['placed_at_utc'])
        out.append({**row, 'profit': profit, 'balance': balance.get(currency, 0.0),
                    'score': _text(grade.get('final_score'), '') or None, 'status': str(grade.get('result_status') or ''),
                    'return': profit / row['stake'] if profit is not None else None, 'same_bet': bool(same),
                    'recommended': picks_, 'before_start': start is None or placed < start})
    return {'bets': out, 'currencies': sorted({r['currency'] for r in rows})}
