"""January check of Pinnacle's handicap ladder (Paul, 24 Dec 2026). Prices only: no result is read and nothing changes.

Rule fixed before any code or figure: evaluation/january_ladder_check/rule.md. Does our rating still agree with Pinnacle's own
margin-free price on each handicap line? Championship, Champions League and Europa League matches from 18 December 2026, by
the method of part A1 of the pipeline tightening audit (scripts/pipeline_tightening.py: captures, ladder_compare, match_mean).

    python scripts/january_ladder_check.py       the check, once, from 29 January 2027 on: writes results.json and report.md
    python scripts/january_ladder_check.py a1    the test: the same code on A1's own matches, against A1's saved figures

It refuses to run before that day, on an old copy of the archive, with fewer than 100 matches, or twice. The trigger table
(trigger_table.py) lists it from the count each daily review saves (`count`). Standard library only at the top, for that and
for a Python without the pipeline's packages (`other_python`).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any, Iterable, List, Mapping, Optional, Sequence

REPO = Path(__file__).resolve().parents[1]
FOLDER = Path('evaluation') / 'january_ladder_check'
COMMAND = 'python scripts/january_ladder_check.py'
KEY = 'january_ladder_check'  # the daily review's count, in price_edge_v27/summary.json
CHAMPIONSHIP, UCL, UEL = LEAGUES = ('Championship', 'UEFA Champions League', 'UEFA Europa League')
START = datetime(2026, 12, 18, tzinfo=timezone.utc)
RUN_FROM = datetime(2027, 1, 29, tzinfo=timezone.utc)
NEED = 100                          # matches with a price on a line the lists can take
LINE_MATCHES = 10                   # a line is shown from this many, as in A1
SIZE = 1.0                          # points: the size that matters, as in A1
FRESH = timedelta(hours=48)         # the archive's newest run may be no older than this
SAME_MATCH = timedelta(hours=36)    # no club kicks off twice within it
WORKERS = 8


def _utc(value: Any) -> Optional[datetime]:
    try:
        when = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


def _day(when: datetime) -> str:
    return f'{when:%d %B %Y}'.lstrip('0')


# --- for the trigger table ---------------------------------------------------------------------------------------------

def count(archive: Iterable, clock: datetime) -> dict:
    """{'matches': n} of the three competitions that kicked off since START with handicap prices in an earlier archived run.
    Only whether a price is there is read, never the price. The check itself can use a few fewer (no score grid)."""
    from performance_tracking import fixture_key
    found = set()
    for meta, rows, _ in archive:
        made = _utc(meta.get('generated_at_utc'))
        for row in rows:
            kickoff = _utc(row.get('kickoff_utc')) if row.get('league') in LEAGUES else None
            if (kickoff and made and START <= kickoff < clock and made < kickoff
                    and str(row.get('asian_handicap_offers') or '[]') not in ('[]', 'nan')):
                found.add(fixture_key(row).rpartition('|')[0])  # without the date: a moved match counts once
    return {'matches': len(found)}


def finished(root: Path) -> Optional[datetime]:
    """When the check was run, from its saved results beside the output root; None until then."""
    try:
        return _utc(json.loads((Path(root).resolve().parent / FOLDER / 'results.json').read_text(encoding='utf-8'))['run_at_utc'])
    except (OSError, ValueError, KeyError, TypeError):
        return None


# --- the figures: A1's functions on these matches ------------------------------------------------------------------------

def one_per_match(fixtures: Sequence[Mapping]) -> List[Mapping]:
    """Each match once, on its latest run: the same pairing under a new date, or a club twice within SAME_MATCH (a second
    spelling of the other club), is the same match."""
    kept: List[Mapping] = []
    clubs = lambda f: f['fixture_key'].split('|')[1:3]
    for f in sorted(fixtures, key=lambda f: _utc(f['generated']), reverse=True):
        same = (g for g in kept if g['league'] == f['league'] and (clubs(g) == clubs(f) or (
            set(clubs(g)) & set(clubs(f)) and abs(_utc(g['kickoff']) - _utc(f['kickoff'])) < SAME_MATCH)))
        if next(same, None) is None:
            kept.append(f)
    return sorted(kept, key=lambda f: (f['kickoff'], f['fixture_key']))


def figures(table, domestic: str) -> dict:
    """{competition: gaps on the lines the lists can take and on those they nominated}. `domestic` names the domestic matches:
    the Championship in the check, A1's eight leagues in the test."""
    import pipeline_tightening as study
    can = table.loc[study.can_take(table)]
    own = can.scope.eq('domestic')
    out = {}
    for name, rows in ((domestic, can.loc[own]), ('Champions League', can.loc[can.league.eq(UCL)]),
                       ('Europa League', can.loc[can.league.eq(UEL)]), ('Europe', can.loc[~own])):
        listed = rows.loc[rows.nominated]
        out[name] = {'can_take': study.match_mean(rows, 'corrected'), 'nominated': study.match_mean(listed, 'corrected')}
        if name in (domestic, 'Europe'):
            out[name]['safe_bar'] = study.safe_bar(rows) if len(rows) else {'lines': 0, 'of': 0}
            out[name]['by_line'] = {f'{line:+.2f}': study.match_mean(g, 'corrected') for line, g in rows.groupby('line')
                                    if g.match.nunique() >= LINE_MATCHES}
        if name == domestic:
            out[name]['simple_margin'] = {'can_take': study.match_mean(rows, 'corrected_proportional'),
                                          'nominated': study.match_mean(listed, 'corrected_proportional')}
    return out


def read(leagues: Sequence[str], start: datetime, end: datetime, workers: int) -> dict:
    """The captures stage on these matches alone. Raises on any match outside them."""
    import pandas as pd
    import pipeline_tightening as study
    with tempfile.TemporaryDirectory() as folder:
        cache = Path(folder) / 'captures.pkl'
        study.captures(cache, workers, championship=True, window=(tuple(leagues), pd.Timestamp(start), pd.Timestamp(end)))
        found = pd.read_pickle(cache)
    wrong = [f['fixture_key'] for f in found['fixtures'] if f['league'] not in leagues or not start <= _utc(f['kickoff']) < end
             or not study.capture_allowed(f['league'], pd.Timestamp(f['kickoff']), championship=True)]
    if wrong:
        raise ValueError(f'matches the check may not read: {wrong[:3]}')
    return found


# --- the test on A1's matches ----------------------------------------------------------------------------------------------

def a1(workers: int = WORKERS) -> dict:
    """The check's own code on the matches A1 used (none from 18 December on), against each figure A1 saved. A1 did not count a
    match once, so it is compared without that step; `counted_once` holds the main figures with it."""
    import league_registry
    import pipeline_tightening as study
    names = [league_registry.get(k).name for k in league_registry.keys()]
    found = read(names, datetime(2026, 10, 1, tzinfo=timezone.utc), START, workers)
    table = study.ladder_compare(found)
    ours = figures(table, 'Domestic')
    everything = json.loads((REPO / 'evaluation' / 'pipeline_tightening' / 'results_a.json').read_text(encoding='utf-8'))
    saved, simple = everything['a1'], 'corrected rating, own price proportional'
    domestic, europe = ours['Domestic'], ours['Europe']
    pairs = {'captures': ({k: found[k] for k in ('matches', 'from_last_run')}, everything['captures']),
             'domestic, can take': (domestic['can_take'], saved['eligible_today']['corrected']),
             'domestic, nominated': (domestic['nominated'], saved['nominated_today_window']['corrected']),
             'domestic, simple margin, can take': (domestic['simple_margin']['can_take'], saved['margin_removal']['eligible today'][simple]),
             'domestic, simple margin, nominated': (domestic['simple_margin']['nominated'], saved['margin_removal']['nominated, today'][simple]),
             'domestic, safe bar': (domestic['safe_bar'], saved['crossing_the_safe_bar']),
             **{f'domestic, line {k}': (domestic['by_line'].get(k, {}), v['corrected']) for k, v in saved['by_line'].items()},
             'Europe, can take': (europe['can_take'], saved['european_eligible_today']['corrected']),
             'Europe, nominated at any odds': (study.match_mean(table.loc[table.scope.ne('domestic') & table.nominated], 'corrected'),
                                               saved['european_nominated']['corrected'])}
    once = one_per_match(found['fixtures'])
    differences = {name: max((abs(mine.get(k, float('inf')) - v) for k, v in theirs.items()), default=float('inf'))
                   for name, (mine, theirs) in pairs.items()}
    return {'source': 'evaluation/pipeline_tightening/results_a.json, a1, worked out again by scripts/january_ladder_check.py a1',
            'last_kickoff_utc': max(f['kickoff'] for f in found['fixtures']), 'largest_difference': max(differences.values()),
            'compared': differences, 'figures': ours,
            'counted_once': {'seen_twice': len(found['fixtures']) - len(once),
                             **{name: {k: group[k] for k in ('can_take', 'nominated')} for name, group in
                                figures(study.ladder_compare({'fixtures': once}), 'Domestic').items()}}}


# --- the check -------------------------------------------------------------------------------------------------------------

def newest_run(root: Path) -> Optional[datetime]:
    made = (_utc(json.loads(p.read_text(encoding='utf-8')).get('generated_at_utc'))
            for p in (Path(root) / 'performance' / 'snapshots').glob('*/metadata.json'))
    return max((when for when in made if when), default=None)


def refusal(clock: datetime, folder: Path, newest: Optional[datetime]) -> str:
    """Why the check may not run now; '' when it may."""
    if (folder / 'results.json').exists():
        return f'The check was already run, and it is run once: see {FOLDER.as_posix()}/report.md.'
    if clock < RUN_FROM:
        return f'Too early: the rule says from {_day(RUN_FROM)}. Nothing was read.'
    if newest is None or clock - newest > FRESH:
        return (f"The newest archived run here is {'missing' if newest is None else 'of ' + _day(newest)}, so this copy may miss "
                'matches. Run git pull, then the same command again. Nothing was read.')
    return ''


def check(clock: datetime, workers: int = WORKERS, folder: Path = REPO / FOLDER) -> str:
    """What to print; writes results.json and report.md only when there are enough matches."""
    import pipeline_tightening as study
    newest = newest_run(study.DATA_ROOT)
    why = refusal(clock, folder, newest)
    if why:
        return why
    end = clock.replace(hour=0, minute=0, second=0, microsecond=0)
    found = read(LEAGUES, START, end, workers)
    fixtures = one_per_match(found['fixtures'])
    table = study.ladder_compare({'fixtures': fixtures})
    usable = table.loc[study.can_take(table)] if len(table) else table
    n = int(usable.match.nunique()) if len(table) else 0
    if n < NEED:
        return (f'{n} of the {NEED} matches needed have a price on a line the lists can take, so it waits. No gap was shown or '
                'saved. Run the same command again in a week.')
    kickoffs = [_utc(f['kickoff']) for f in fixtures]
    result = {'rule': (FOLDER / 'rule.md').as_posix(), 'run_at_utc': clock.isoformat(), 'newest_run_utc': newest.isoformat(),
              'matches': {'archived': found['matches'], 'with_a_grid': len(found['fixtures']),
                          'seen_twice': len(found['fixtures']) - len(fixtures), 'used': n, 'by_competition': usable.groupby('league').match.nunique().to_dict(),
                          'first_kickoff_utc': min(kickoffs).isoformat(), 'last_kickoff_utc': max(kickoffs).isoformat()},
              'figures': figures(table, CHAMPIONSHIP)}
    before = json.loads((REPO / FOLDER / 'a1.json').read_text(encoding='utf-8'))['figures']
    for name, text in (('report.md', report(result, before)), ('results.json', json.dumps(result, indent=1) + '\n')):
        (folder / name).write_text(text, encoding='utf-8', newline='\n')
    return '\n'.join([*answers(result['figures']), '', f'Report: {FOLDER.as_posix()}/report.md. Commit that folder, so the front page '
                      'stops listing the check.'])


# --- in words --------------------------------------------------------------------------------------------------------------

def points(value: float) -> str:
    return f'{value:+.1f}'.replace('-', '−').replace('+0.0', '0.0').replace('−0.0', '0.0')


def gap(found: Optional[Mapping]) -> str:
    return (f"{points(found['mean'])} ({points(found['low'])} to {points(found['high'])})" if found and found['matches'] else '—')


def answers(found: Mapping) -> List[str]:
    """The rule's two questions (section 5), on the lines the lists nominated."""
    out = []
    for name in (CHAMPIONSHIP, 'Europe'):
        g = found[name]['nominated']
        if not g['matches']:
            out.append(f'**{name}:** the lists nominated no line, so there is nothing to say.')
            continue
        shown = f"{gap(g)} points over {g['lines']} lines of {g['matches']} matches"
        if abs(g['mean']) < SIZE:
            text = f'our rating still agrees with Pinnacle. The gap is {shown}, below the 1 point that matters.'
        elif g['low'] > 0 or g['high'] < 0:
            text = (f"our rating no longer agrees with Pinnacle: it is {'above' if g['mean'] > 0 else 'below'} Pinnacle's own price by "
                    f'1 point or more. The gap is {shown}.')
        else:
            text = f'not shown either way. The gap is {shown}: 1 point or more, but the interval includes zero.'
        out.append(f'**{name}:** {text}')
    return out


def report(result: Mapping, before: Mapping) -> str:
    """report.md, for Paul. `before`: A1's figures (a1.json)."""
    m, found = result['matches'], result['figures']
    then = {CHAMPIONSHIP: 'Domestic'}
    cells = lambda *values: '| ' + ' | '.join(str(v) for v in values) + ' |'
    lines = [
        "# January check of Pinnacle's handicap ladder", '',
        f"{_day(_utc(result['run_at_utc']))}. Prices only: no result was read, and nothing was changed. The rule was committed on "
        '24 December 2026, before any code or figure: [rule.md](rule.md).', '',
        f"The gap is our rating minus Pinnacle's own margin-free price, in points. Intervals are 95% and resample whole matches. "
        f"{m['used']} matches, {_day(_utc(m['first_kickoff_utc']))} to {_day(_utc(m['last_kickoff_utc']))}: "
        + ', '.join(f"{n} {league.removeprefix('UEFA ')}" for league, n in m['by_competition'].items()) + '.', '',
        '## The answer', '', *(f'- {a}' for a in answers(found)), '',
        'Whatever it shows, nothing changes: a new rating would need its own rule and your approval.', '',
        '## By competition', '',
        cells('Competition', 'Lines', 'Matches', 'Number of lines', 'Gap', 'Audit, November and December'),
        '| --- | --- | ---: | ---: | ---: | ---: |']
    for name, group in found.items():
        for key, label in (('nominated', 'nominated'), ('can_take', 'the lists can take')):
            lines.append(cells(name, label, group[key]['matches'], group[key]['lines'], gap(group[key]),
                               gap(before[then.get(name, name)][key])))
    lines += ['', "The Championship stands beside the audit's eight domestic leagues, because the audit had no Championship match.", '',
              '## By line', '', f'Lines the lists can take, with at least {LINE_MATCHES} matches.', '',
              cells('Line', 'Championship: matches', 'Gap', 'Audit, domestic', 'Europe: matches', 'Gap', 'Audit, Europe'),
              '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    tables = [found[CHAMPIONSHIP]['by_line'], before['Domestic']['by_line'], found['Europe']['by_line'], before['Europe']['by_line']]
    for line in sorted(set(tables[0]) | set(tables[2]), key=float):
        new, old, euro, euro_old = (t.get(line) for t in tables)
        lines.append(cells(line.replace('-', '−').replace('+0.00', '0'), new['matches'] if new else '—', gap(new), gap(old),
                           euro['matches'] if euro else '—', gap(euro), gap(euro_old)))
    simple, bars = found[CHAMPIONSHIP]['simple_margin'], [(n, found[n]['safe_bar']) for n in (CHAMPIONSHIP, 'Europe')]
    lines += ['', '## Also', '',
              "- **Lines that would cross the 0.75 safe bar on Pinnacle's own price:** "
              + ', '.join(f"{b['lines']} of {b['of']} ({n})" for n, b in bars) + '.',
              f"- **The Championship with the simple way of removing Pinnacle's margin:** {gap(simple['nominated'])} on the nominated lines, "
              f"where the audit's domestic leagues had {gap(before['Domestic']['simple_margin']['nominated'])}. The size depends on that choice.",
              f"- **Matches left out:** {m['archived']} archived, {m['archived'] - m['with_a_grid']} without usable prices, "
              f"{m['seen_twice']} archived twice.", '']
    return '\n'.join(lines)


# --- command line ------------------------------------------------------------------------------------------------------------

def other_python() -> Optional[Path]:
    """Paul's default `python` has none of the pipeline's packages: the Python on the same computer that has them."""
    path = Path(os.environ.get('LOCALAPPDATA', '')) / 'Python' / 'bin' / 'python.exe'
    return path if path.is_file() and path.resolve() != Path(sys.executable).resolve() else None


def say(text: str) -> None:
    """Plain characters only: a Windows console cannot print the reports' minus sign and dash."""
    print(text.replace('−', '-').replace('—', '-').replace('**', '').encode('ascii', 'replace').decode())


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('stage', nargs='?', choices=('check', 'a1'), default='check')
    parser.add_argument('--workers', type=int, default=WORKERS)
    args = parser.parse_args(argv)
    if importlib.util.find_spec('pandas') is None:
        python = other_python()
        if python is None:
            print("This Python has none of the pipeline's packages. Run: python -m pip install -r football_value_requirements.txt")
            return 1
        return subprocess.run([str(python), str(Path(__file__).resolve()), args.stage, '--workers', str(args.workers)]).returncode
    for folder in (REPO / 'scripts', REPO):
        sys.path.insert(0, str(folder))
    if args.stage == 'a1':
        found = a1(args.workers)
        (REPO / FOLDER / 'a1.json').write_text(json.dumps(found, indent=1) + '\n', encoding='utf-8', newline='\n')
        for name, difference in found['compared'].items():
            print(f"{'same' if difference < 1e-9 else 'DIFFERENT'}  {name}")
        print(f"Largest difference {found['largest_difference']:.1e}. Last kickoff read: {found['last_kickoff_utc']}")
        for name in ('Domestic', 'Europe'):
            say(f"{name}, nominated lines: {gap(found['figures'][name]['nominated'])}")
        return 0 if found['largest_difference'] < 1e-9 else 1
    say(check(datetime.now(timezone.utc), args.workers))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
