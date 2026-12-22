"""league_predictions.xlsx: the run's lists and league views in one workbook (display only; standard library).

Since 28 Nov 2026 (live "previous": the previous master is the only master list, no shadow): tabs, in order, Master
shortlist (the readable master's columns, master_readable.COLUMNS, times in UTC), Lucky_Picks (since 7 Dec 2026:
the run's frozen raw/lucky_picks.csv: draw order, Lucky tier and score (since 15 Dec 2026), line group and draw group
(since 16 Dec 2026), flag and what changed since the set's previous run (since 17 Dec 2026), then the master's columns;
only runs that wrote it), Value shortlist, Cagey tier, then one tab per league with fixtures. Runs before that keep
their layout: Master shortlist, the shadow master with the same columns, Value shortlist, Cagey tier, then one tab per
league with fixtures. Only the columns used to choose or review a bet are shown; every tab's title line
names the CSV that keeps the full columns. Kickoff and quote times are in Nairobi time (EAT, UTC+3). Blank inputs
are shown with a short reason, never as a silent blank.

The shadow tab follows the run: with the strong-team master live (runs since 23 Nov 2026) it is "Previous master
(shadow)", today's master (master-new-fill-rule-v4) from master_shortlist_new.csv, the rollback baseline; earlier
runs keep "Old master (shadow)" from master_shortlist_old.csv (or master_shortlist.csv when the old master was live).
A strong-master run never reads master_shortlist_old.csv, which that release stopped writing.

Sources: the master tabs read the run bundle's raw master files (master_shortlist.csv, and
master_shortlist_old.csv or master_shortlist_new.csv), so both lists, their overlap and the inspection details are
shown as the pipeline wrote them; the value and cagey tabs read their readable CSVs; league tabs read the readable
league CSVs (since 14 Dec 2026 Asian handicap only: the lists, the master's verdict on the best offer, the research and
cagey no-loss figures and the cagey tier's safest AH line; readable_views.py) plus the raw forecasts for kickoff times
when a CSV lacks them.
Nothing here selects, ranks or recomputes a pick, and no CSV is written.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

import pandas as pd

import excel_book as xb

WORKBOOK_NAME = 'league_predictions.xlsx'
MASTER_TAB, OLD_TAB, VALUE_TAB, CAGEY_TAB = 'Master shortlist', 'Old master (shadow)', 'Value shortlist', 'Cagey tier'
# With the strong-team master live (released 23 Nov 2026) the shadow tab shows the previous master, the rollback
# baseline (master_shortlist_new.csv); earlier runs keep OLD_TAB.
PREVIOUS_TAB, PREVIOUS_FILE = 'Previous master (shadow)', 'master_shortlist_new.csv'
# Lucky_Picks (Paul, 7 Dec 2026; display only): six picks drawn from the run's master, right after the master tab.
LUCKY_TAB = 'Lucky_Picks'
LIST_TABS = (MASTER_TAB, LUCKY_TAB, OLD_TAB, PREVIOUS_TAB, VALUE_TAB, CAGEY_TAB)
RELEASED = '14 Nov 2026'
MASTER_COLUMNS = ['Rank', 'Kickoff (EAT)', 'League', 'Match', 'Bet', 'Price', 'Tier', 'Cagey no-loss chance',
                  'Chance of profit', 'Research no-loss chance', 'Research gap (points)', 'Labels and flags',
                  'Inspection note']
MASTER_TAIL = ['On value shortlist', 'On cagey tier', None, 'Quote time (EAT)', 'Re-check price before betting']
# Weak-link flags on the live strong master's picks (since 24 Nov 2026, master-strong-team-v5; flag only): weak-link
# rows are red across the whole row.
WEAK_LINK, WEAK_LINK_REASONS = 'Weak link', 'Weak-link reasons'
MASTER_WEAK = [WEAK_LINK, WEAK_LINK_REASONS]
MASTER_KINDS = ['int', 'datetime', 'text', 'text', 'text', 'odds', 'text', 'pct', 'pct', 'pct', 'points', 'wrap', 'wrap',
                'text', 'text', 'text', 'datetime', 'wrap', 'text', 'wrap']
IN_OLD, IN_NEW = 'In old master (shadow)', 'In new master (live)'
IN_PREVIOUS, IN_STRONG = 'In previous master (shadow)', 'In strong master (live)'
LIST_COLUMNS = ['Kickoff (EAT)', 'League', 'Match', 'Bet', 'Price', 'Chance of no loss', 'Chance of profit',
                'Expected return', 'Probability basis', 'Price check status']
LIST_KINDS = ['datetime', 'text', 'text', 'text', 'odds', 'pct', 'pct', 'signed_pct', 'text', 'wrap']
# League tabs: Asian handicap only (Paul, 14 Dec 2026; docs/plan.md Decisions, "Asian-handicap-only pipeline"): the
# lists and the master's verdict, then the safest quoted AH line with both views' no-loss. The 1X2, goals, Over 2.5,
# BTTS and benchmark columns were removed. The readable CSVs (readable/*_predictions_readable.csv) of an
# Asian-handicap-only run carry these columns too (format_football_output.ah_only_column); earlier runs' keep every view.
# (column, readable CSV column, kind); kind 'reason' columns are text with the reason when blank.
LEAGUE_FIELDS = [
    ('Kickoff (EAT)', None, 'datetime'), ('Match', None, 'text'),
    ('On value shortlist', 'On value shortlist', 'wrap'), ('On cagey tier', 'On cagey tier', 'wrap'),
    ('On master', 'On master', 'wrap'),
    ('Best offer', 'Best offer', 'wrap'), ('Research no-loss', 'Best offer research no-loss', 'pct'),
    ('Cagey no-loss', 'Best offer cagey no-loss', 'pct'), ('Gap (points)', 'Best offer gap (points)', 'points'),
    ('Gap label', 'Best offer gap label', 'wrap'), ('Cagey tier', 'Best offer cagey tier', 'wrap'),
    ('Master check', 'Best offer master check', 'wrap'),
    ('Safest AH line (cagey)', 'Safest AH line', 'wrap'), ('Safest AH odds (Pinnacle)', 'Safest AH Pinnacle odds', 'odds'),
    ('Safest AH cagey no-loss', 'Safest AH cagey no-loss probability', 'pct'),
    ('Safest AH research no-loss', 'Safest AH research no-loss probability', 'pct'),
]
LEAGUE_COLUMNS = [name for name, _, _ in LEAGUE_FIELDS]
LEAGUE_KINDS = [kind for _, _, kind in LEAGUE_FIELDS]
RECHECK = 'yes: re-check at Pinnacle before betting'


# --- inputs ------------------------------------------------------------------------------------------------------

def _csv(path: Optional[Path]) -> Optional[pd.DataFrame]:
    if path is None or not Path(path).exists():
        return None
    try:
        return pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def _json(path: Optional[Path]) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding='utf-8')) if path and Path(path).exists() else {}
    except ValueError:
        return {}


def _yes(value: Any) -> bool:
    return str(value).strip().lower() in ('true', 'yes', '1')


def _offer_key(row: Mapping) -> Tuple[str, ...]:
    kickoff = xb.parse_utc(row.get('kickoff_utc'))
    return (str(row.get('league', '')), str(row.get('home_team', '')), str(row.get('away_team', '')),
            kickoff.isoformat() if kickoff else '', str(row.get('market_to_bet', '')))


def _fixture_key(row: Mapping) -> Tuple[str, ...]:
    return _offer_key(row)[:4]


def _ranked(frame: Optional[pd.DataFrame]) -> Optional[pd.DataFrame]:
    """A new-schema master file's ranked picks (SHORTLISTED), best first; None without such a file."""
    if frame is None or 'new_master_decision' not in frame.columns:
        return None
    ranked = frame.loc[frame.new_master_decision.eq('SHORTLISTED')].copy()
    ranked['_rank'] = pd.to_numeric(ranked.new_master_rank, errors='coerce')
    return ranked.sort_values('_rank', kind='stable')


class MasterFiles:
    """The run's master lists: the live list and its shadow. Strong-master runs (since 23 Nov 2026): the strong
    master live and the previous master (master-new-fill-rule-v4, master_shortlist_new.csv) in shadow. Earlier runs:
    the new rule (released 14 Nov 2026) and the old rule, whichever was live."""

    def __init__(self, input_dir: Optional[Path]):
        import master_shortlist as ms
        self.available = input_dir is not None and Path(input_dir).exists()
        base = Path(input_dir) if self.available else None
        summary = _json(base / 'conservative_bet_summary.json') if base else {}
        live = _csv(base / ms.FILE) if base else None
        new_schema = live is not None and 'new_master_decision' in live.columns
        self.new_is_live = new_schema
        self.generated = summary.get('generated_at_utc')
        self.stale_warning = (summary.get('stale_fit_warning') or {}).get('text')  # shown above the master list
        # A strong-master run: the run recorded a strong live version, or the strong master failed and today's
        # master was published in its place (no shadow that run).
        self.strong_failed = (summary.get(ms.RELEASE_STATUS_KEY) or {}).get('status') == ms.STRONG_FAILED
        self.strong_era = (ms.strong_rule((summary.get('master_shortlist') or {}).get('version')) is not None
                           or self.strong_failed)
        # Live "previous" (28 Nov 2026): one master list, no shadow tab. A run without a recorded master section
        # follows the current switch.
        info = summary.get('master_shortlist')
        self.previous_era = ms.is_previous_live(info) or (not info and ms.configured_live() == ms.LIVE_PREVIOUS)
        self.fill_floor = ms.recorded_fill_floor(info)  # the fill floor (22 Dec 2026); None: the run filled below it
        self.new_all = live if new_schema else _csv(base / PREVIOUS_FILE) if base else None
        import lucky_picks
        self.lucky = _csv(base / lucky_picks.FILE) if base else None  # frozen with the run; never redrawn here
        # picks this run dropped without a replacement have no row: the tab lists them with their reason
        changes = ((_json(base / lucky_picks.SUMMARY_FILE) if base else {}).get('lucky_set') or {}).get('changes')
        self.lucky_dropped = [c['text'] for c in changes or [] if c.get('out') and not c.get('in')]
        if self.strong_era:
            # The old master (v9) is no longer written; a leftover master_shortlist_old.csv is never read.
            self.old = None
            self.previous_all = None if self.strong_failed or base is None else _csv(base / PREVIOUS_FILE)
        else:
            self.old = _csv(base / ms.OLD_FILE) if base and new_schema else (live if live is not None
                                                                                 and not new_schema else None)
            self.previous_all = None
        self.new = _ranked(self.new_all)
        self.previous = _ranked(self.previous_all)
        self.previous_picks = {_fixture_key(r): r for r in (self.previous.to_dict('records')
                                                            if self.previous is not None else [])}
        if self.old is not None and 'master_rank' in self.old.columns:
            self.old = self.old.assign(_rank=pd.to_numeric(self.old.master_rank, errors='coerce')).sort_values(
                '_rank', kind='stable')
        # The new rule's view of every nominated offer (cagey and research no-loss, labels): shown for the old
        # master's picks too, so the two tabs carry the same columns.
        self.views = {_offer_key(r): r for r in (self.new_all.to_dict('records') if self.new_all is not None
                                                 and 'new_master_decision' in self.new_all.columns else [])}
        self.new_picks = {_fixture_key(r): r for r in (self.new.to_dict('records') if self.new is not None else [])}
        self.old_picks = {_fixture_key(r): r for r in (self.old.to_dict('records') if self.old is not None else [])}


def raw_forecasts(input_dir: Optional[Path]) -> Dict[Tuple[str, str, str], dict]:
    """(home, away, date) -> kickoff from the raw forecast files (display only), for CSVs without a kickoff."""
    out: Dict[Tuple[str, str, str], dict] = {}
    if input_dir is None or not Path(input_dir).exists():
        return out
    wanted = {'home_team', 'away_team', 'date', 'kickoff_utc'}
    for path in sorted(Path(input_dir).glob('*_predictions.csv')):
        try:
            frame = pd.read_csv(path, dtype=str, keep_default_na=False, usecols=lambda c: c in wanted)
        except (pd.errors.EmptyDataError, ValueError):
            continue
        for row in frame.to_dict('records'):
            out.setdefault((row.get('home_team', ''), row.get('away_team', ''), row.get('date', '')), row)
    return out


# --- master tabs -------------------------------------------------------------------------------------------------

def _number_or(value: Any, reason: str) -> Any:
    x = xb.number(value)
    return x if x is not None else reason


def _quote_age(row: Mapping, age_column: Optional[str] = None) -> Optional[float]:
    if age_column and xb.number(row.get(age_column)) is not None:
        return xb.number(row.get(age_column))
    quote, run = xb.parse_utc(row.get('offered_last_update_utc')), xb.parse_utc(row.get('evaluated_at_utc'))
    if quote is None or run is None:
        return None
    return max(0.0, (run - quote).total_seconds() / 60)


def _recheck(row: Mapping, age_column: Optional[str] = None) -> str:
    age = _quote_age(row, age_column)
    return RECHECK + (f' (quote {age:.0f} min old at the run)' if age is not None else '')


def _inspection(view: Optional[Mapping]) -> str:
    if view is None:
        return 'no new-master view of this offer'
    if not _yes(view.get('inspection_flag')):
        return 'not flagged'
    parts = [str(view.get(c)).strip() for c in ('inspection_summary', 'inspection_driver')
             if xb.present(view.get(c))]
    return 'research strongly disagrees: ' + ('; '.join(parts) if parts else 'details not recorded')


def _labels(*parts: Any) -> str:
    seen: List[str] = []
    for part in parts:
        for label in str(part or '').split(';'):
            label = label.strip()
            if label and label.lower() != 'nan' and label not in seen:
                seen.append(label)
    return '; '.join(seen) or 'none'


def _cagey(view: Optional[Mapping], missing: str) -> Any:
    if view is None:
        return missing
    x = xb.number(view.get('cagey_no_loss_probability'))
    if x is not None:
        return x
    pinnacle = xb.number(view.get('pinnacle_no_loss_probability'))
    return 'no cagey score' + (f' (Pinnacle no-loss {pinnacle:.1%})' if pinnacle is not None else '')


def _research(view: Optional[Mapping], missing: str) -> Tuple[Any, Any]:
    if view is None:
        return missing, missing
    no_loss, gap = xb.number(view.get('research_no_loss_probability')), xb.number(view.get('gap_points'))
    reason = str(view.get('missing_evidence_reason') or '').strip() or 'no research view'
    return (no_loss if no_loss is not None else reason), (gap if gap is not None else reason)


def _overlap(row: Mapping, picks: Dict, rank_column: str) -> str:
    other = picks.get(_fixture_key(row))
    if other is None:
        return 'no'
    same = str(other.get('market_to_bet')) == str(row.get('market_to_bet'))
    rank = xb.number(other.get(rank_column))
    return f"yes (rank {rank:.0f}, {'same bet' if same else 'other bet: ' + str(other.get('market_to_bet'))})" \
        if rank is not None else 'yes'


def _new_schema_rows(picks: Optional[pd.DataFrame], overlap, weak) -> List[List[Any]]:
    """Rows of a new-schema master file's ranked picks (the live master, or the previous master in shadow)."""
    rows = []
    for r in picks.to_dict('records') if picks is not None else []:
        research, gap = _research(r, 'no research view')
        rows.append([xb.number(r.get('new_master_rank')), xb.excel_time(r.get('kickoff_utc')) or 'not recorded',
                     r.get('league') or 'not recorded', f"{r.get('home_team', '')} v {r.get('away_team', '')}",
                     r.get('market_to_bet') or 'not recorded', _number_or(r.get('offered_decimal_odds'), 'no Pinnacle quote'),
                     r.get('new_master_tier') or 'not recorded', _cagey(r, 'not recorded'),
                     _number_or(r.get('ranking_profit_probability'), 'not recorded'), research, gap,
                     _labels(r.get('new_master_labels')), _inspection(r),
                     'yes' if _yes(r.get('in_value_shortlist')) else 'no',
                     'yes' if _yes(r.get('in_cagey_tier')) else 'no',
                     overlap(r),
                     xb.excel_time(r.get('offered_last_update_utc')) or 'not recorded', _recheck(r),
                     *weak(r)])
    return rows


def new_master_rows(files: MasterFiles) -> List[List[Any]]:
    if getattr(files, 'strong_era', False):  # the shadow is the previous master
        overlap = ((lambda r: _overlap(r, files.previous_picks, 'new_master_rank')) if files.previous is not None
                   else (lambda r: 'no previous master this run'))
    else:
        overlap = ((lambda r: _overlap(r, files.old_picks, 'master_rank')) if files.old is not None
                   else (lambda r: 'no old master this run'))
    return _new_schema_rows(files.new, overlap, _weak)


def previous_master_rows(files: MasterFiles) -> List[List[Any]]:
    """The previous master (today's master, master-new-fill-rule-v4) in shadow beside the strong master: its own
    ranked picks with its own cagey and research views; weak links are flagged on the live strong master only."""
    overlap = ((lambda r: _overlap(r, files.new_picks, 'new_master_rank')) if files.new is not None
               else (lambda r: 'no strong master this run'))
    return _new_schema_rows(files.previous, overlap, lambda r: ['previous master: not flagged'] * 2)


def _weak(row: Mapping) -> List[str]:
    """The pick's weak-link flag and reasons; rules before master-strong-team-v5 recorded none."""
    if 'weak_link' not in row:
        return ['not flagged (before 24 Nov 2026)', 'not flagged (before 24 Nov 2026)']
    flag = str(row.get('weak_link') or '').strip()
    reasons = row.get('weak_link_reasons')
    reasons = '' if reasons is None or (isinstance(reasons, float) and pd.isna(reasons)) else str(reasons).strip()
    return [flag if flag in ('yes', 'no') else 'not recorded', reasons or 'none']


def old_master_rows(files: MasterFiles) -> List[List[Any]]:
    rows = []
    missing = 'not nominated to the new master' if files.new_all is not None else 'no new-master view in this run'
    for r in files.old.to_dict('records') if files.old is not None else []:
        view = files.views.get(_offer_key(r))
        research, gap = _research(view, missing)
        rows.append([xb.number(r.get('master_rank')), xb.excel_time(r.get('kickoff_utc')) or 'not recorded',
                     r.get('league') or 'not recorded', f"{r.get('home_team', '')} v {r.get('away_team', '')}",
                     r.get('market_to_bet') or 'not recorded', _number_or(r.get('offered_decimal_odds'), 'no Pinnacle quote'),
                     'old rule: no tiers', _cagey(view, missing),
                     _number_or(r.get('master_profit_probability'), 'not recorded'), research, gap,
                     _labels(r.get('master_price_flag'), (view or {}).get('new_master_labels')),
                     _inspection(view) if files.new_all is not None else 'no new-master view in this run',
                     'yes' if _yes(r.get('in_value_shortlist')) else 'no',
                     'yes' if _yes(r.get('in_cagey_tier')) else 'no',
                     _overlap(r, files.new_picks, 'new_master_rank') if files.new is not None
                     else 'no new master this run',
                     xb.excel_time(r.get('offered_last_update_utc')) or 'not recorded',
                     _recheck(r, 'master_offer_age_minutes'), 'old master: not flagged', 'old master: not flagged'])
    return rows


def master_rules(sheet: xb.Sheet, table: xb.Table, overlap: str) -> None:
    sheet.highlight_rows(table, WEAK_LINK, 'bad', 'yes')  # first, so the red row wins over the column colours
    tier = table.column_range('Tier')
    sheet.highlight(tier, 'good', 'equals', 'safe')
    sheet.highlight(tier, 'info', 'equals', 'fill')
    sheet.highlight(tier, 'warn', 'equals', 'risky fill')
    labels = table.column_range('Labels and flags')
    sheet.highlight(labels, 'bad', 'contains', 'research strongly disagrees')
    sheet.highlight(labels, 'warn', 'contains', 'unvalidated view')
    sheet.highlight(labels, 'warn', 'contains', 'risky fill')
    sheet.highlight(labels, 'warn', 'contains', 'negative market EV')
    sheet.highlight(table.column_range('Inspection note'), 'bad', 'begins', 'research strongly disagrees')
    sheet.highlight(table.column_range(overlap), 'info', 'begins', 'yes')
    sheet.highlight(table.column_range('Research gap (points)'), 'bad', 'below', -4)
    sheet.highlight(table.column_range('Research gap (points)'), 'good', 'above', 4)


def previous_tab(book: xb.Book, files: MasterFiles, run: str) -> None:
    """Strong-master runs: the previous master (today's master, master_shortlist_new.csv), the rollback baseline."""
    s = book.sheet(PREVIOUS_TAB, xb.MUTED)
    columns = MASTER_COLUMNS + [c if c else IN_STRONG for c in MASTER_TAIL] + MASTER_WEAK
    s.title('Previous master (shadow): the rule live before the strong-team master, the rollback baseline',
            f'Run {run}. Today\'s master rule (master-new-fill-rule-v4): safe (market no-loss ≥75%), fill, then risky '
            'fill; it runs in shadow beside the strong-team master as its comparison and rollback baseline, with its '
            f'own cagey and research views. Not bet. Full columns: raw/{PREVIOUS_FILE}.', span=12)
    empty = ('Run bundle not available to the workbook.' if not files.available else
             'No previous-master list in this run: the strong master failed, so the master shortlist tab is '
             'today\'s master.' if files.strong_failed else
             f'No previous-master file in this run ({PREVIOUS_FILE} missing: comparison baseline missing).'
             if files.previous_all is None else
             'No nominated offer passed the previous master\'s execution and timing checks.')
    start = 4
    if getattr(files, 'stale_warning', None):
        s.note(4, f'⚠️ {files.stale_warning}', 12, style='bad')
        start = 6
    table = s.table(start, columns, previous_master_rows(files), MASTER_KINDS, freeze_columns=4, empty=empty,
                    widths={'Labels and flags': 30, 'Inspection note': 40, 'Match': 30,
                            'Re-check price before betting': 30, IN_STRONG: 22, WEAK_LINK_REASONS: 50})
    master_rules(s, table, IN_STRONG)


def _utc_time(value: Any) -> Optional[float]:
    """Excel serial number of the UTC wall-clock time (the master tab shows UTC, as the readable master)."""
    from datetime import datetime
    stamp = xb.parse_utc(value)
    if stamp is None:
        return None
    return round((stamp.replace(tzinfo=None) - datetime(1899, 12, 30)).total_seconds() / 86400, 10)


# The Heads-up cell's fill by verdict (master_heads_up.VERDICTS): red, green, amber; "No flags" has none.
HEADS_UP_FILLS = (('bad', 'RED FLAG'), ('good', 'GREEN'), ('warn', 'MIXED'))
PREVIOUS_KINDS = {'int': 'int', 'text': 'text', 'time': 'datetime', 'odds': 'odds', 'pct': 'pct',
                  'points': 'points', 'yes': 'text'}


def readable_master_rows(files: MasterFiles) -> List[List[Any]]:
    """The live master's ranked picks in master_readable.COLUMNS, typed for Excel; a blank number says why."""
    import master_readable as mrd
    return readable_rows(mrd.ranked(files.new_all).to_dict('records'))


def readable_rows(records: Sequence[Mapping]) -> List[List[Any]]:
    """Master rows in master_readable.COLUMNS, typed for Excel (the master tab and the Lucky_Picks tab)."""
    import master_readable as mrd
    missing_research = lambda r: str(r.get('missing_evidence_reason') or '').strip() or 'no research view'
    reasons = {'Cagey no-loss': lambda r: 'no cagey score', 'Research no-loss': missing_research,
               'Research gap (points)': missing_research}
    rows = []
    for r in records:
        row = []
        for (name, column, kind) in mrd.FIELDS:
            value = mrd.research_disagreement(r) if column is None else r.get(column)
            if kind == 'time':
                row.append(_utc_time(value) or 'not recorded')
            elif kind in ('int', 'odds', 'pct', 'points'):
                row.append(_number_or(value, reasons.get(name, lambda _: 'not recorded')(r)))
            elif kind == 'yes':
                row.append('yes' if _yes(value) else 'no')
            else:  # Heads-up: blank for runs recorded before it (30 Nov 2026)
                row.append(str(value).strip() if xb.present(value) else ('' if column is None or name == 'Heads-up'
                                                                          else 'none' if name == 'Labels'
                                                                          else 'not recorded'))
        rows.append(row)
    return rows


def readable_master_tab(book: xb.Book, files: MasterFiles, run: str) -> None:
    """Live "previous" (since 28 Nov 2026): the only master list, with the readable master's columns."""
    import master_readable as mrd
    s = book.sheet(MASTER_TAB, xb.NAVY)
    s.title('Master shortlist: the live list (previous master), best first',
            f'Run {run}. Master rule master-new-fill-rule-v4: '
            + ('safe (market no-loss ≥75%), fill, then risky fill; ' if files.fill_floor is None else
               f'every pick has a market no-loss of at least {files.fill_floor:.0%}, and a short list stays short; ')
            + 'Pinnacle prices only; the research view only labels and flags. The only master list since 28 Nov 2026 '
            '(no shadow list). Times in UTC. Re-check every price at Pinnacle before betting. Full columns: '
            'raw/master_shortlist.csv; full detail of the disputed picks: the report\'s "For inspection" section.',
            span=12)
    empty = ('Run bundle not available to the workbook.' if not files.available else
             'No master file in this run.' if files.new_all is None else
             'No nominated offer passed the master\'s execution and timing checks.')
    start = 4
    if getattr(files, 'stale_warning', None):  # a stale research fit: one red line above the list
        s.note(4, f'⚠️ {files.stale_warning}', 12, style='bad')
        start = 6
    kinds = [PREVIOUS_KINDS[kind] for _, _, kind in mrd.FIELDS]
    kinds[mrd.COLUMNS.index('Labels')] = kinds[mrd.COLUMNS.index('Heads-up')] = kinds[-1] = 'wrap'
    table = s.table(start, mrd.COLUMNS, readable_master_rows(files), kinds, freeze_columns=6, empty=empty,
                    widths={'Labels': 30, 'Research disagreement': 50, 'Market to bet': 26,
                            'Tier (safe / fill / risky fill)': 14, 'Heads-up': 60})
    tier = table.column_range('Tier (safe / fill / risky fill)')
    s.highlight(tier, 'good', 'equals', 'safe')
    s.highlight(tier, 'info', 'equals', 'fill')
    s.highlight(tier, 'warn', 'equals', 'risky fill')
    labels = table.column_range('Labels')
    s.highlight(labels, 'bad', 'contains', 'research strongly disagrees')
    s.highlight(labels, 'warn', 'contains', 'unvalidated view')
    s.highlight(labels, 'warn', 'contains', 'risky fill')
    s.highlight(table.column_range('Research disagreement'), 'bad', 'begins', 'research')
    s.highlight(table.column_range('Research gap (points)'), 'bad', 'below', -4)
    s.highlight(table.column_range('Research gap (points)'), 'good', 'above', 4)
    # Heads-up: the cell alone (never the row) by its verdict; "No flags" and blank cells stay unfilled.
    heads_up = table.column_range('Heads-up')
    for look, word in HEADS_UP_FILLS:
        s.highlight(heads_up, look, 'begins', word)


LUCKY_TIER_FILLS = (('good', 'both agree'), ('info', 'cagey-backed'), ('warn', 'research fill'))


def lucky_tiered(files: MasterFiles) -> bool:
    """The run drew under lucky-picks-v4 or later: its file carries each pick's tier and score."""
    return files.lucky is not None and 'lucky_tier' in files.lucky.columns


def lucky_lined(files: MasterFiles) -> bool:
    """The run drew under lucky-picks-v6 or later: its file carries each pick's line group and draw group too."""
    return lucky_tiered(files) and 'lucky_draw_group' in files.lucky.columns


def lucky_bets(files: MasterFiles) -> bool:
    """The run drew under lucky-picks-v9 or later: its file says which treble each pick is in."""
    return lucky_lined(files) and 'lucky_bet' in files.lucky.columns


BET_NAMES = {1: 'Single', 2: 'Double', 3: 'Treble'}


def bet_name(row: Mapping) -> str:
    """"Treble 2": the bet's kind by its legs and its number (lucky-picks-v9)."""
    number, legs = _int_or_none(row.get('lucky_bet')), _int_or_none(row.get('lucky_bet_legs'))
    if number is None:
        return ''
    return f"{BET_NAMES.get(legs, f'{legs}-fold')} {number}"


def _int_or_none(value) -> Optional[int]:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return int(number) if number == number else None


def lucky_set(files: MasterFiles) -> Optional[dict]:
    """The run's Lucky set (lucky-picks-v7): {'status', 'start', 'locks', 'ends', 'since'} from its file, times as UTC
    stamps or None; None for an earlier rule, an empty dict for a run without a pick."""
    if files.lucky is None or 'lucky_set_status' not in files.lucky.columns:
        return None
    if files.lucky.empty:
        return {}
    first = files.lucky.iloc[0]

    def stamp(name: str) -> Optional[pd.Timestamp]:  # a blank cell may be read as '' or NaN
        found = pd.to_datetime(first[name], utc=True)
        return None if pd.isna(found) else found

    return {'status': first['lucky_set_status'], 'start': stamp('lucky_set_start_utc'),
            'locks': stamp('lucky_set_locks_utc'), 'ends': stamp('lucky_set_ends_utc'),
            'since': stamp('lucky_changed_since_utc')}


def lucky_changed_header(found: Mapping, files: Optional[MasterFiles] = None) -> str:
    """The change column's name. "Why in this set" (Paul, 21 Dec 2026) once the picks carry each reason for the whole
    set (lucky_sets.why_in_set, every cell filled); before that, "Changed since <time>": the set's previous run, or
    why there is none to compare with."""
    lucky = None if files is None else files.lucky
    if (lucky is not None and len(lucky) and 'lucky_change' in lucky
            and lucky.lucky_change.map(lambda v: isinstance(v, str) and bool(v.strip())).all()):
        return 'Why in this set'
    if found.get('since') is not None:
        return f"Changed since {found['since']:%d %b %H:%M} UTC"
    return 'Changed since the lock' if found.get('status') == 'locked' else 'Changed since (first run of this set)'


def lucky_set_text(found: Mapping) -> str:
    """The set's state in a sentence or two."""
    import lucky_sets
    if not found:
        return 'One set per betting round; no set is running'
    at = lambda stamp: f'{stamp:%d %b %H:%M} UTC ({stamp.tz_convert(lucky_sets.EAT):%H:%M} EAT)'
    if found['status'] == 'locked':
        return (f"LOCKED since {at(found['locks'])}, unchanged until its last match has finished (about "
                f"{at(found['ends'])}). A postponed match is flagged, not replaced")
    return (f"One set per betting round, started {at(found['start'])}. It locks at {at(found['locks'])}, 20 minutes "
            'before its first kickoff; until then only a real change (price, line, Heads-up, a new match or a '
            'postponement) moves a pick')


def lucky_rows(files: MasterFiles) -> List[List[Any]]:
    """The run's frozen Lucky_Picks (raw/lucky_picks.csv) in draw order: the draw order (then, since v4, the
    Lucky tier and score, with the line group and draw group between them since v6), then the master's columns. A pick
    from outside the master says so in its rank and tier."""
    lucky = files.lucky
    if lucky is None or lucky.empty or 'lucky_draw_order' not in lucky.columns:
        return []
    lucky = lucky.assign(_order=pd.to_numeric(lucky.lucky_draw_order, errors='coerce')).sort_values('_order')
    records = lucky.drop(columns='_order').astype(object).where(lucky.notna(), None).to_dict('records')
    if not lucky_tiered(files):
        return [[xb.number(r.get('lucky_draw_order')), *row] for r, row in zip(records, readable_rows(records))]
    import lucky_picks
    found = lucky_set(files)
    compared = bool(found) and (found['since'] is not None or found['status'] == 'locked')
    rows = []
    for r, row in zip(records, readable_rows(records)):
        if r.get('lucky_from') == lucky_picks.OUTSIDE:
            row[0] = row[1] = lucky_picks.OUTSIDE  # Rank and master tier
        groups = [r.get('lucky_line_group'), r.get('lucky_draw_group')] if lucky_lined(files) else []
        state = [] if found is None else [r.get('lucky_flag') or '', r.get('lucky_change') or ('no' if compared else '')]
        rows.append([xb.number(r.get('lucky_draw_order')), r.get('lucky_tier'), *groups,
                     _number_or(r.get('lucky_score'), 'not recorded'), *state, *row])
    return rows


# lucky-picks-v9 (Paul, 19 Dec 2026: "remove unnecessary columns"): only what placing and following the bets needs;
# everything else stays in raw/lucky_picks.csv, which grading, the weekly report and the replay checks read.
LUCKY_BET_FIELDS = (('Kickoff (UTC)', 'kickoff_utc', 'datetime'), ('League', 'league', 'text'),
                    ('Home', 'home_team', 'text'), ('Away', 'away_team', 'text'),
                    ('Market to bet', 'market_to_bet', 'text'), ('Price', 'offered_decimal_odds', 'odds'))


def lucky_bet_rows(files: MasterFiles) -> List[List[Any]]:
    """A lucky-picks-v9 set's picks bet by bet (then by kickoff): the bet, the match and the bet to place, its price,
    the score and draw group, the Heads-up, and the set's flag and change columns."""
    lucky = files.lucky
    if lucky is None or lucky.empty:
        return []
    records = lucky.astype(object).where(lucky.notna(), None).to_dict('records')
    order = lambda r: (_int_or_none(r.get('lucky_bet')) or 0, str(r.get('kickoff_utc') or ''),
                       _int_or_none(r.get('lucky_draw_order')) or 0)
    found = lucky_set(files)
    compared = bool(found) and (found['since'] is not None or found['status'] == 'locked')
    rows = []
    for r in sorted(records, key=order):
        state = [] if found is None else [r.get('lucky_flag') or '', r.get('lucky_change') or ('no' if compared else '')]
        rows.append([bet_name(r), _utc_time(r.get('kickoff_utc')) or 'not recorded',
                     *(r.get(column) for _, column, _ in LUCKY_BET_FIELDS[1:5]),
                     _number_or(r.get('offered_decimal_odds'), 'not recorded'),
                     _number_or(r.get('lucky_score'), 'not recorded'), r.get('lucky_draw_group'),
                     r.get('heads_up') or '', *state])
    return rows


def lucky_tiers_text(files: MasterFiles, config: Mapping) -> Tuple[str, str]:
    """(title, description) of a lucky-picks-v4 to v7 tab, with the count when fewer than six picks qualified."""
    import lucky_picks
    drawn_under = next(iter(files.lucky.lucky_version.dropna()), None) if 'lucky_version' in files.lucky else None
    rule = (lucky_picks.tiered_config(config, drawn_under or config.get('live')) or config)['tiers']
    floor, order = rule.get(lucky_picks.FLOOR), rule.get(lucky_picks.ORDER)
    drawn, wanted = len(files.lucky), int(rule['picks'])
    safety = rule.get(lucky_picks.SAFETY)
    title = (f"Lucky_Picks: the best picks, {'plus lines first, then ' if order else ''}research agreement"
             f"{'' if order else ' first'}, with some randomness")
    if safety:  # lucky-picks-v9 (safety changes, 19 Dec 2026)
        title = (f"Lucky_Picks: up to {wanted} picks in {-(-wanted // int(safety['bet_legs']))} random trebles, "
                 'research-backed first' + ('' if safety[lucky_picks.DRIFT] is None else ', no drifting prices'))
    if drawn < wanted:
        title += f' (only {drawn} qualifying pick{"" if drawn == 1 else "s"} in this run)'
    name = (lambda tier: f'Tier {lucky_picks.TIERS.index(tier) + 1} "{tier}"') if order else (lambda tier: f'"{tier}"')
    text = (f'{name(lucky_picks.BOTH_AGREE)}: from the cagey tier, research no-loss at least '
            f"{float(rule['min_research_no_loss']):.0%} and at most {rule['max_points_below_cagey']} points below the "
            f'cagey no-loss, and the research list not on the other team; {name(lucky_picks.CAGEY_BACKED)}: the other '
            f'cagey-tier picks; {name(lucky_picks.RESEARCH_FILL)}: the rest. Score is the cagey no-loss (Pinnacle\'s '
            'margin-free without one). '
            + ('Tiers are used in that order' if not order else
               'A plus line is +0.25 or above for the backed team, "other" AH 0 and minus lines. Draw groups in order: '
               f"{', '.join(order)}")
            + ', each drawn from its best picks by score, weighted by score and two Heads-up facts '
            f"(no pick more than {rule['max_weight_ratio']} times another); "
            + (f"only the master's picks, never topped up from the cagey tier or research list"
               if (safety or {}).get('master_only') else
               f'a master under {wanted} picks is topped up from the cagey tier and research list'
               + ('' if floor is None else f', a research-list pick only with a market no-loss of at least {floor:.0%}')))
    if safety:
        limit = safety[lucky_picks.DRIFT]  # None under lucky-picks-v13: no price-drift check
        text += ('. Since 19 Dec 2026: ' + ('' if limit is None else
                 f'a pick whose Pinnacle price drifted against it by {float(limit):g} point or more since it opened is '
                 'left out; ') +
                 f"\"{lucky_picks.FILL}\" (score below {float(safety['min_safe_score']):.0%}, whatever research says) is "
                 f"drawn last and, of the rest, \"{lucky_picks.RESEARCH_BACKED}\" (research and the cagey tier agree) "
                 "first; the picks are dealt at random into bets of "
                 f"{int(safety['bet_legs'])} (Bet column), a short set's last bet a double or a single")
    band = rule.get(lucky_picks.CONFIRMED)
    if band is not None and rule.get(lucky_picks.TIERED):  # lucky-picks-v12 (both agree, then confirmed, 20 Dec 2026)
        text += (f'. Since 20 Dec 2026: "{lucky_picks.RESEARCH_CONFIRMED}" comes after "{lucky_picks.RESEARCH_BACKED}" '
                 f"and holds the other picks whose research no-loss is more than {float(band[0]):g} and less than "
                 f"{float(band[1]):g} points above the cagey no-loss")
    elif band is not None:  # lucky-picks-v11 (research-confirmed picks first, 20 Dec 2026)
        text += (f'. Since 20 Dec 2026: "{lucky_picks.RESEARCH_BACKED}" holds the picks whose research no-loss is more '
                 f"than {float(band[0]):g} and less than {float(band[1]):g} points above the cagey no-loss")
    if drawn < wanted:
        text += (f". Only {drawn} of {wanted}: no other master pick qualified" if (safety or {}).get('master_only')
                 else f'. Only {drawn} of {wanted}: no other pick on any list qualified')
    return title, text


def lucky_dropped_note(s: xb.Sheet, files: MasterFiles, table: xb.Table) -> None:
    """Under the table: each pick this run dropped without a replacement, with the reason (it has no row)."""
    dropped = getattr(files, 'lucky_dropped', None)
    for i, text in enumerate(dropped if isinstance(dropped, list) else []):
        s.note(table.bottom + 2 + i, f'Out of the set this run: {text}', span=12, style='warn')


def lucky_tab(book: xb.Book, files: MasterFiles, run: str) -> None:
    """Lucky_Picks (Paul, 7 Dec 2026; display only), right after the master tab: the master tab's columns plus draw
    order, the Lucky tier and score (since 15 Dec 2026) and the line group and draw group (since 16 Dec 2026), read from
    the run's frozen raw/lucky_picks.csv."""
    import master_readable as mrd
    import lucky_picks
    s = book.sheet(LUCKY_TAB, xb.NAVY)
    config = lucky_picks.load_config()
    wanted = config['picks']
    lucky = files.lucky
    versions = set() if lucky is None or 'lucky_version' not in lucky.columns else set(lucky.lucky_version.dropna())
    how = ('drawn at random with equal weights' if lucky_picks.VERSION in versions or not versions else
           "drawn at random, each weighted 1 plus 1 for each of two Heads-up facts for it (the opponent's XI "
           "weakened against its usual value; the referee's results leaning to the backed side), 2 for one, 3 for "
           'both')
    only = config.get('asian_handicap_only') or {}
    if only.get('version') in versions:  # lucky-picks-v3 (Asian handicap only, 14 Dec 2026)
        which = (f"{only['picks']} of the master's Asian handicap picks, {how}; a master with fewer than "
                 f"{only['picks']} picks gives them all")
    else:
        which = (f"{wanted['asian_handicap']} of the master's Asian handicap picks and {wanted['other']} of its home "
                 f'win, away win, 1X and X2 picks, {how}; a short group is filled from the other group, and a master '
                 'with fewer than six picks gives them all')
    title = "Lucky_Picks: six picks drawn at random from this run's master shortlist"
    empty = 'No master picks in this run, so no Lucky_Picks.'
    tiered = lucky_tiered(files)
    found = lucky_set(files)
    if tiered:  # lucky-picks-v4 to v7 (research agreement tiers, 15 Dec 2026; line groups, 16 Dec; sets, 17 Dec)
        title, which = lucky_tiers_text(files, config)
        empty = 'No qualifying pick on any list in this run, so no Lucky_Picks.'
    if found:  # whether the set can still change comes first
        title = title.replace('Lucky_Picks:', f"Lucky_Picks ({str(found['status']).upper()}):").replace(
            'in this run)', 'in this set)')
    s.title(title,
            f'Run {run}. ' + ('' if found is None else f'{lucky_set_text(found)}. ') + f'Display only: {which}. '
            + (f"The draw is seeded from the run, so this run always shows the same {'picks' if tiered else 'six'}. "
               if found is None else '')
            + 'The master is unchanged. Times in UTC. Re-check every price at Pinnacle before betting. Full columns: '
              'raw/lucky_picks.csv.', span=12)
    groups = ['Line group', 'Draw group'] if lucky_lined(files) else []
    if groups:
        s.heights[2] = 108 if found is None else 124  # the whole rule: title() stops at four lines
    sets = [] if found is None else ['Flag', lucky_changed_header(found, files)]
    if lucky_bets(files):  # lucky-picks-v9: the bets only, grouped by treble (Paul, 19 Dec 2026)
        columns = ['Bet', *(name for name, _, _ in LUCKY_BET_FIELDS), 'Score (market no-loss)', 'Draw group',
                   'Heads-up', *sets]
        kinds = ['text', *(kind for _, _, kind in LUCKY_BET_FIELDS), 'pct', 'text', 'wrap', *['wrap' for _ in sets]]
        # the bet and the whole match stay in view: frozen through Away (Paul, 20 Dec 2026; was through Home)
        table = s.table(4, columns, lucky_bet_rows(files), kinds, freeze_columns=columns.index('Away') + 1, empty=empty,
                        widths={'Bet': 10, 'Market to bet': 26, 'Score (market no-loss)': 12, 'Draw group': 15,
                                'Heads-up': 60, **dict(zip(sets, (24, 44)))})
        if sets and not files.lucky.empty:
            s.highlight(table.column_range('Flag'), 'bad', 'contains', 'Not replaced')
            s.highlight(table.column_range('Flag'), 'warn', 'begins', 'Kickoff moved')
            for word in ('Replaces', 'Fills'):
                s.highlight(table.column_range(sets[1]), 'warn', 'begins', word)
        heads_up = table.column_range('Heads-up')
        for look, word in HEADS_UP_FILLS:
            s.highlight(heads_up, look, 'begins', word)
        lucky_dropped_note(s, files, table)
        return
    added = ['Lucky tier', *groups, 'Score (market no-loss)', *sets] if tiered else []
    kinds = ['int', *(['text', *['text' for _ in groups], 'pct', *['wrap' for _ in sets]] if tiered else []),
             *[PREVIOUS_KINDS[kind] for _, _, kind in mrd.FIELDS]]
    columns = ['Draw order', *added, *mrd.COLUMNS]
    for name in ('Labels', 'Heads-up'):
        kinds[columns.index(name)] = 'wrap'
    kinds[-1] = 'wrap'
    table = s.table(4, columns, lucky_rows(files), kinds, freeze_columns=7 + len(added), empty=empty,
                    widths={**({'Lucky tier': 15, 'Score (market no-loss)': 12} if tiered else {}),
                            **({'Draw order': 7, 'Line group': 8, 'Draw group': 12} if groups else {}),
                            **dict(zip(sets, (24, 44))),
                            'Labels': 30, 'Research disagreement': 50, 'Market to bet': 26,
                            'Tier (safe / fill / risky fill)': 14, 'Heads-up': 60})
    if sets and not (files.lucky is None or files.lucky.empty):
        s.highlight(table.column_range('Flag'), 'bad', 'contains', 'Not replaced')
        s.highlight(table.column_range('Flag'), 'warn', 'begins', 'Kickoff moved')
        for word in ('Replaces', 'Fills'):
            s.highlight(table.column_range(sets[1]), 'warn', 'begins', word)
    lucky_dropped_note(s, files, table)
    if tiered:
        for look, name in LUCKY_TIER_FILLS:
            s.highlight(table.column_range('Lucky tier'), look, 'equals', name)
    tier = table.column_range('Tier (safe / fill / risky fill)')
    s.highlight(tier, 'good', 'equals', 'safe')
    s.highlight(tier, 'info', 'equals', 'fill')
    s.highlight(tier, 'warn', 'equals', 'risky fill')
    heads_up = table.column_range('Heads-up')
    for look, word in HEADS_UP_FILLS:
        s.highlight(heads_up, look, 'begins', word)


def master_tab(book: xb.Book, files: MasterFiles, run: str, which: str) -> None:
    if getattr(files, 'previous_era', False):  # one master list, no shadow tab
        return readable_master_tab(book, files, run) if which == 'new' else None
    if which == 'old' and getattr(files, 'strong_era', False):
        return previous_tab(book, files, run)
    new = which == 'new'
    s = book.sheet(MASTER_TAB if new else OLD_TAB, xb.NAVY if new else xb.MUTED)
    in_shadow = IN_PREVIOUS if getattr(files, 'strong_era', False) else IN_OLD
    columns = MASTER_COLUMNS + [c if c else (in_shadow if new else IN_NEW) for c in MASTER_TAIL] + MASTER_WEAK
    era = ('' if files.new_is_live or not files.available else
           f' In this run (before the {RELEASED} release, or with live set to "old") the old master was the live list.')
    if new and getattr(files, 'strong_era', False) and not files.strong_failed:
        # The strong-team master is live (since 23 Nov 2026); a run where it failed shows today's master instead.
        s.title('Master shortlist: the live list (strong-team master), best first',
                f'Run {run}. Strong-team master rule: at most 6 picks per market group, 15 matches, one bet per match. '
                'Proven picks first (cagey safe, backed team stronger by Elo, proven record on this exact bet, '
                'research margin agrees), ranked by Elo expected score; then not proven: safe (market no-loss ≥75%), '
                'fill, then risky fill. Research gate: every pick needs research no-loss ≥70% on the exact bet. '
                'Weak-link flags are shown in red and never remove or reorder a pick. Pinnacle prices only. Re-check '
                'every price at Pinnacle before betting. Full columns: readable/master_shortlist_readable.csv and '
                'raw/master_shortlist.csv.', span=12)
        rows, empty = new_master_rows(files), ('No nominated offer passed the strong master\'s execution, timing '
                                               'and research-gate checks.')
    elif new:
        s.title('Master shortlist: the live list, best first',
                f'Run {run}. New master rule: safe (market no-loss ≥75%), fill, then risky fill; Pinnacle prices '
                f'only; the research view only labels and flags. Re-check every price at Pinnacle before betting.{era} '
                'Full columns: readable/master_shortlist_readable.csv and raw/master_shortlist.csv.', span=12)
        rows, empty = new_master_rows(files), ('Run bundle not available to the workbook.' if not files.available
                                               else 'No new-master file in this run (made before the release).'
                                               if files.new_all is None else
                                               'No nominated offer passed the master\'s execution and timing checks.')
    else:
        s.title('Old master (shadow): the old rule\'s picks, for comparison',
                f'Run {run}. Same columns as the master shortlist: cagey and research no-loss, gap, labels and '
                f'inspection come from the new rule\'s view of the same offer.{era} Full columns: '
                f'raw/{"master_shortlist_old.csv" if files.new_is_live else "master_shortlist.csv"}.', span=12)
        rows, empty = old_master_rows(files), ('Run bundle not available to the workbook.' if not files.available
                                               else 'No old-master list in this run.')
    start = 4
    if getattr(files, 'stale_warning', None):  # a stale research fit: one red line above the list
        s.note(4, f'⚠️ {files.stale_warning}', 12, style='bad')
        start = 6
    table = s.table(start, columns, rows, MASTER_KINDS, freeze_columns=4, empty=empty,
                    widths={'Labels and flags': 30, 'Inspection note': 40, 'Match': 30,
                            'Re-check price before betting': 30, in_shadow: 22, IN_NEW: 22, WEAK_LINK_REASONS: 50})
    master_rules(s, table, in_shadow if new else IN_NEW)


# --- value and cagey tabs ----------------------------------------------------------------------------------------

def _col(row: Mapping, *names: str) -> Any:
    for name in names:
        if name in row and xb.present(row[name]):
            return row[name]
    return None


def list_rows(frame: pd.DataFrame) -> List[List[Any]]:
    rows = []
    for r in frame.to_dict('records'):
        status, warning = _col(r, 'Price check status'), _col(r, 'Price check warning')
        if status is None:
            check = 'not checked in this run' if 'Price check status' in frame.columns else 'not recorded in this run'
        else:
            check = str(status) + (f': {warning}' if warning else '')
        kickoff = _col(r, 'Kickoff (UTC)')
        number = lambda *names: _number_or(_col(r, *names), 'not recorded in this run')
        rows.append([xb.excel_time(kickoff) or 'not recorded', _col(r, 'League') or 'not recorded',
                     f"{_col(r, 'Home') or ''} v {_col(r, 'Away') or ''}", _col(r, 'Market to bet') or 'not recorded',
                     number('Price'), number('Chance of no loss', 'No-loss probability'),
                     number('Chance of positive return'), number('Expected return after cost'),
                     _col(r, 'Probability basis') or 'not recorded in this run', check])
    return rows


def list_tab(book: xb.Book, name: str, frame: Optional[pd.DataFrame], message: str, run: str, csv: str,
             heading: str) -> None:
    s = book.sheet(name, '2E7D32' if name == VALUE_TAB else 'D97706')
    s.title(heading, f'Run {run}. Columns needed to judge each bet; re-check prices at Pinnacle before betting. '
                     f'Full columns (corrected-grid and diagnostic fields included): readable/{csv}.', span=10)
    rows = list_rows(frame) if frame is not None and len(frame) else []
    table = s.table(4, LIST_COLUMNS, rows, LIST_KINDS, freeze_columns=3, empty=message,
                    widths={'Price check status': 34, 'Match': 30, 'Probability basis': 26})
    check = table.column_range('Price check status')
    s.highlight(check, 'good', 'begins', 'PASSED')
    s.highlight(check, 'bad', 'begins', 'FAILED')
    s.highlight(check, 'bad', 'begins', 'BLOCKED')
    s.highlight(check, 'warn', 'begins', 'not checked')
    s.highlight(table.column_range('Expected return'), 'good_font', 'positive')
    s.highlight(table.column_range('Expected return'), 'bad_font', 'negative')


# --- league tabs -------------------------------------------------------------------------------------------------

def _view_reason(row: Mapping, view: str) -> str:
    """Why a view's cells are blank: its model column says (readable_views), else 'not in this run'."""
    text = str(row.get(f'{view} model') or '').strip()
    return f'no {view.lower()} view' if text.startswith('unavailable') else 'not in this run'


def league_rows(frame: pd.DataFrame, raw: Dict[Tuple[str, str, str], dict]) -> List[List[Any]]:
    rows = []
    for r in frame.to_dict('records'):
        home, away, day = str(r.get('Home team', '')), str(r.get('Away team', '')), str(r.get('Match date', ''))
        kickoff = xb.excel_time(r.get('Kickoff (UTC)')) or xb.excel_time(raw.get((home, away, day), {}).get('kickoff_utc'))
        if kickoff is None:
            kickoff = f'{day} (time not recorded)' if day else 'not recorded'
        reasons = {'Research': _view_reason(r, 'Research'), 'Cagey': _view_reason(r, 'Cagey')}
        best_note = str(r.get('Best offer note') or '').strip() or 'no best offer'
        safest = str(r.get('Safest AH reason') or '').strip() or 'none quoted'
        out = []
        for name, column, kind in LEAGUE_FIELDS:
            if name == 'Kickoff (EAT)':
                out.append(kickoff)
                continue
            if name == 'Match':
                out.append(f'{home} v {away}')
                continue
            value = r.get(column)
            view = name.split(' ')[0]
            if name.startswith('Safest AH'):
                reason = f'none: {safest}' if name == 'Safest AH line (cagey)' else 'no line'
            elif name in ('Research no-loss', 'Cagey no-loss', 'Gap (points)') and xb.present(r.get('Best offer')):
                reason = f'no {view.lower()} view' if view in reasons else 'one view missing'
            elif column and column.startswith('Best offer'):
                reason = best_note if name == 'Best offer' else 'no best offer'
            elif view in reasons:
                reason = reasons[view]
            else:
                reason = 'not in this run'
            if kind in ('pct', 'odds', 'points'):
                out.append(_number_or(value, reason))
            else:
                out.append(str(value) if xb.present(value) else reason)
        rows.append(out)
    return rows


def league_tab(book: xb.Book, key: str, frame: pd.DataFrame, raw: Dict, run: str) -> None:
    s = book.sheet(key, '5B6B7B')
    league = next((str(v) for v in frame.get('League', []) if xb.present(v)), key)
    # A run before the Asian-handicap-only one still has every view in its readable CSV.
    full = " (both views' 1X2, goals and the benchmark too)" if 'Research home win' in frame.columns else ''
    s.title(f'{league}: Asian handicap views of each match, and the master\'s verdict',
            f'Run {run}. Asian handicap lines only. Research is the value shortlist\'s model (v5 domestic, v6 UCL/UEL); '
            f'cagey is the cagey tier\'s Pinnacle market view (D_pow2 domestic, D UCL/UEL; blank without Pinnacle 1X2 '
            f'and O/U 2.5). Best offer: the master pick, else the master\'s own rule over every Pinnacle Asian handicap '
            f'offer; gap = research minus cagey no-loss. Safest AH: the quoted Pinnacle line with the highest cagey '
            f'no-loss. Full columns{full}: readable/{key}_predictions_readable.csv.', span=12)
    table = s.table(4, LEAGUE_COLUMNS, league_rows(frame, raw), LEAGUE_KINDS, freeze_columns=2,
                    empty='No fixtures for this league in this run.',
                    widths={'Match': 32, 'On value shortlist': 24,
                            'On cagey tier': 28, 'On master': 28, 'Best offer': 26, 'Gap label': 26,
                            'Cagey tier': 24, 'Master check': 24, 'Safest AH line (cagey)': 30})
    s.highlight(table.column_range('Safest AH line (cagey)'), 'muted', 'begins', 'none')
    s.highlight(table.column_range('On master'), 'info', 'begins', 'yes')
    s.highlight(table.column_range('Gap label'), 'bad', 'contains', 'flagged for inspection')
    s.highlight(table.column_range('Gap (points)'), 'bad', 'below', -4)
    s.highlight(table.column_range('Gap (points)'), 'good', 'above', 4)
    s.highlight(table.column_range('Cagey tier'), 'good', 'begins', 'safe')
    s.highlight(table.column_range('Cagey tier'), 'warn', 'begins', 'risky')


# --- workbook ----------------------------------------------------------------------------------------------------

def run_time(input_dir: Optional[Path], files: MasterFiles) -> str:
    stamp = files.generated
    if stamp is None and files.new is not None and len(files.new):
        stamp = files.new.iloc[0].get('evaluated_at_utc')
    return xb.eat_text(stamp) if stamp else 'time not recorded'


def build(frames: Sequence[Tuple[str, pd.DataFrame]], shortlists: Optional[Sequence[Tuple[str, Optional[pd.DataFrame], str]]],
          input_dir: Optional[Path]) -> xb.Book:
    files = MasterFiles(input_dir)
    run = run_time(input_dir, files)
    book = xb.Book()
    master_tab(book, files, run, 'new')
    if getattr(files, 'lucky', None) is not None:  # Lucky_Picks: only runs that wrote them (since 7 Dec 2026)
        lucky_tab(book, files, run)
    master_tab(book, files, run, 'old')
    lists = {name: (frame, message) for name, frame, message in (shortlists or ())}
    for name, csv, heading in ((VALUE_TAB, 'conservative_bet_shortlist_readable.csv',
                                'Value shortlist: research-model value bets'),
                               (CAGEY_TAB, 'cagey_tier_shortlist_readable.csv',
                                'Cagey tier: market-view no-loss bets')):
        frame, message = lists.get(name, (None, f'No {name.lower()} in this run.'))
        list_tab(book, name, frame, message, run, csv, heading)
    raw = raw_forecasts(input_dir)
    used = {n.lower() for n in LIST_TABS}
    for key, frame in frames:
        if frame is None or frame.empty:
            continue
        name = xb.sheet_name(key, used)
        used.add(name.lower())
        league_tab(book, name, frame, raw, run)
    return book


def write(frames, destination: Path, shortlists=None, input_dir: Optional[Path] = None) -> Path:
    return build(frames, shortlists, input_dir).save(destination, 'the formatter')


def league_tabs(destination: Path) -> List[str]:
    """League tab names of an existing workbook (the four list tabs excluded)."""
    try:
        with ZipFile(destination) as archive:
            root = ET.fromstring(archive.read('xl/workbook.xml'))
    except (OSError, KeyError, ET.ParseError, BadZipFile):
        return []
    ns = {'m': xb.MAIN}
    return [s.get('name') for s in root.findall('m:sheets/m:sheet', ns)
            if s.get('name') not in set(LIST_TABS) | {'No fixtures', 'Note'}]
