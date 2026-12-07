"""FotMob Phase 10 step 2: coverage and live-parity audit (docs/plan.md, Phase 10). Report only.

Reads the committed compact export (schema ``fotmob-features-3`` or ``-4``), the archived forecast snapshots
(``football_output_v2/performance/snapshots/*/{metadata.json,predictions.csv}``) and the pre-kickoff captures
(``.football_cache/fotmob/prematch/*.jsonl``). No request to any site, no raw page, nothing live reads the output.

Writes ``evaluation/fotmob_phase10/audit/audit.json`` and ``report.md``:

* coverage, per league and season, of every field the Phase 10 feature builder (step 3) uses;
* live parity: when the forecast runs relative to kickoff, how often a pre-kickoff capture with a predicted or
  confirmed lineup existed before a run's clock since 3 Dec 2026, and what the weather block on the stored pages is
  (forecast before kickoff, or an observation at the match).

    python scripts/fotmob_phase10_audit.py [--export DIR] [--snapshots DIR] [--output DIR]
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / '.football_cache' / 'fotmob'
SNAPSHOTS = ROOT / 'football_output_v2' / 'performance' / 'snapshots'
OUTPUT = ROOT / 'evaluation' / 'fotmob_phase10' / 'audit'
SCHEMAS = ('fotmob-features-3', 'fotmob-features-4')  # 4 appends shotmap_xpts, which the audit does not read
CAPTURES_FROM = datetime(2026, 12, 3, tzinfo=timezone.utc)
LEAGUE_NAMES = {'EPL': 'EPL', 'Premier League': 'EPL', 'La Liga': 'LaLiga', 'LaLiga': 'LaLiga',
                'Bundesliga': 'Bundesliga', 'Serie A': 'SerieA', 'SerieA': 'SerieA', 'Ligue 1': 'Ligue1',
                'Ligue1': 'Ligue1', 'Eredivisie': 'Eredivisie', 'Primeira Liga': 'PrimeiraLiga',
                'PrimeiraLiga': 'PrimeiraLiga', 'Super Lig': 'SuperLig', 'SuperLig': 'SuperLig',
                'UCL': 'UCL', 'Champions League': 'UCL', 'UEL': 'UEL', 'Europa League': 'UEL'}
LINEUP_INDEX = {'player_id': 0, 'starter': 1, 'position_id': 2, 'age': 3, 'market_value': 4, 'minutes': 5}


def utc(text: str) -> datetime:
    stamp = datetime.fromisoformat(str(text).strip().replace('Z', '+00:00'))
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def read_export(folder: Path) -> list[dict]:
    lines = []
    for path in sorted(p for p in folder.glob('*/*.jsonl') if p.parent.name != 'prematch'):
        for text in path.read_text(encoding='utf-8').splitlines():
            if text.strip():
                line = json.loads(text)
                if line.get('schema_version') not in SCHEMAS:
                    raise SystemExit(f'{path}: schema {line.get("schema_version")!r}, expected one of {SCHEMAS}')
                lines.append(line)
    return lines


def both(post: dict, name: str) -> bool:
    return post.get(f'home_{name}') is not None and post.get(f'away_{name}') is not None


def match_fields(line: dict) -> dict[str, bool]:
    """Whether a match carries each field step 3 uses (both sides where the field is per side)."""
    post, lineups, venue, weather = line['post_match'], line['lineups'], line['venue'], line['weather']
    sides = [lineups.get(s) or {} for s in ('home', 'away')]
    starters = [[r for r in (t.get('players') or []) if r[1]] for t in sides]
    players = [r for t in sides for r in (t.get('players') or [])]

    def every_starter(column: str) -> bool:
        return all(len(xi) >= 11 and all(r[LINEUP_INDEX[column]] is not None for r in xi) for xi in starters)

    played = [r for r in players if r[1] or r[6] is not None]
    return {
        'xg': both(post, 'xg'),
        'npxg': both(post, 'npxg'),
        'xgot': both(post, 'xgot'),
        'big_chances': both(post, 'big_chances'),
        'shot_map': both(post, 'shotmap_shots'),
        'shot_map_box_flag': both(post, 'shotmap_box_flagged') and (post['home_shotmap_box_flagged'] or 0) +
        (post['away_shotmap_box_flagged'] or 0) > 0,
        'half_goals': both(post, 'goals_first_half'),
        'half_xg': both(post, 'xg_first_half') and both(post, 'xg_second_half'),
        'possession': both(post, 'possession'),
        'pass_accuracy': both(post, 'pass_accuracy_pct'),
        'final_third_passes': both(post, 'passes_final_third'),
        'duels': both(post, 'duels_won'),
        'tackles_interceptions_clearances': all(both(post, n) for n in ('tackles', 'interceptions', 'clearances')),
        'lineup_xi_both': all(len(xi) >= 11 for xi in starters),
        'team_value_total': all(t.get('total_starter_market_value') is not None for t in sides),
        'team_average_age': all(t.get('average_starter_age') is not None for t in sides),
        'player_values_every_starter': every_starter('market_value'),
        # A share, not a yes/no: the feature builder fills unknown players at the mean of the known ones.
        'starter_value_share': (sum(r[4] is not None for xi in starters for r in xi)
                                / max(1, sum(len(xi) for xi in starters))),
        'player_ages_every_starter': every_starter('age'),
        'player_minutes_every_player_used': bool(played) and all(r[5] is not None for r in played),
        'referee_name': bool(venue.get('referee_name')),
        'referee_id': bool(venue.get('referee_id')),
        'attendance': post.get('attendance') is not None,
        'stadium_coordinates': venue.get('stadium_lat') is not None and venue.get('stadium_long') is not None,
        'stadium_capacity': venue.get('stadium_capacity') is not None,
        'stadium_surface': bool(venue.get('stadium_surface')),
        'weather': weather is not None,
    }


def coverage(lines: list[dict]) -> dict:
    groups: dict[tuple[str, str], list[dict[str, bool]]] = defaultdict(list)
    for line in lines:
        groups[(line['league_key'], line['season'])].append(match_fields(line))
    fields = list(match_fields(lines[0])) if lines else []
    out = {}
    for (league, season), rows in sorted(groups.items()):
        out[f'{league} {season}'] = {'matches': len(rows),
                                     **{f: round(sum(r[f] for r in rows) / len(rows), 3) for f in fields}}
    total = [match_fields(line) for line in lines]
    out['all'] = {'matches': len(total), **{f: round(sum(r[f] for r in total) / len(total), 3) for f in fields}}
    return {'fields': fields, 'by_league_season': out}


def weather_timing(lines: list[dict]) -> dict:
    """FotMob's weather block on the stored pages: which source it names and when it was last updated."""
    kinds: Counter[str] = Counter()
    timing: Counter[str] = Counter()
    for line in lines:
        weather = line['weather']
        if weather is None:
            kinds['none'] += 1
            continue
        kinds[str(weather.get('api_used'))] += 1
        updated = weather.get('last_updated_utc')
        if not updated:
            timing['no update time'] += 1
            continue
        hours = (utc(updated) - utc(line['kickoff_utc'])).total_seconds() / 3600
        timing[('before kickoff' if hours < 0 else 'within 6 h after kickoff' if hours < 6 else
                'later')] += 1
    return {'api_used': dict(kinds.most_common()), 'last_updated_vs_kickoff': dict(timing.most_common())}


def quantiles(values: list[float]) -> dict:
    if not values:
        return {'n': 0}
    values = sorted(values)
    pick = lambda q: round(values[min(len(values) - 1, int(q * (len(values) - 1) + 0.5))], 1)
    return {'n': len(values), 'min': round(values[0], 1), 'p10': pick(.1), 'median': pick(.5), 'p90': pick(.9),
            'max': round(values[-1], 1)}


def runs(folder: Path) -> list[dict]:
    """Each archived forecast run: its clock and its fixtures (league key, teams, kickoff)."""
    csv.field_size_limit(1 << 30)  # predictions.csv carries large JSON cells (research evidence)
    out = []
    for directory in sorted(p for p in folder.iterdir() if p.is_dir()) if folder.exists() else []:
        meta_path, pred_path = directory / 'metadata.json', directory / 'predictions.csv'
        if not (meta_path.is_file() and pred_path.is_file()):
            continue
        meta = json.loads(meta_path.read_text(encoding='utf-8'))
        clock = meta.get('generated_at_utc')
        if not clock:
            continue
        fixtures = []
        with pred_path.open(encoding='utf-8', newline='') as handle:
            for row in csv.DictReader(handle):
                if not row.get('kickoff_utc'):
                    continue
                fixtures.append({'league': LEAGUE_NAMES.get(row.get('league') or '', row.get('league')),
                                 'home': row.get('model_home_team') or row.get('home_team'),
                                 'away': row.get('model_away_team') or row.get('away_team'),
                                 'kickoff': utc(row['kickoff_utc'])})
        out.append({'archive': directory.name, 'clock': utc(clock), 'fixtures': fixtures})
    return sorted(out, key=lambda r: r['clock'])


def captures(folder: Path) -> list[dict]:
    out = []
    prematch = folder / 'prematch'
    for path in sorted(prematch.glob('*.jsonl')) if prematch.exists() else []:
        for text in path.read_text(encoding='utf-8').splitlines():
            if text.strip():
                entry = json.loads(text)
                out.append({'match_id': str(entry.get('match_id')), 'league': entry.get('league_key'),
                            'home_id': str(entry.get('home_fotmob_team_id')),
                            'away_id': str(entry.get('away_fotmob_team_id')),
                            'captured': utc(entry['captured_at_utc']), 'kickoff': utc(entry['kickoff_utc']),
                            'lineup': entry.get('lineup')})
    return out


def aliases() -> dict[tuple[str, str], set[str]]:
    data = json.loads((ROOT / 'fotmob_collector' / 'fotmob_team_aliases.json').read_text(encoding='utf-8'))
    out: dict[tuple[str, str], set[str]] = defaultdict(set)
    for league, teams in (data.get('leagues') or {}).items():
        for team_id, entry in (teams or {}).items():
            if isinstance(entry, dict) and entry.get('pipeline_name'):
                out[(league, entry['pipeline_name'])].add(str(team_id))
    return out


def live_parity(run_list: list[dict], capture_list: list[dict]) -> dict:
    lead = [(f['kickoff'] - r['clock']).total_seconds() / 3600 for r in run_list for f in r['fixtures']
            if f['kickoff'] > r['clock']]
    clocks = Counter(r['clock'].strftime('%H') for r in run_list)
    names = aliases()
    since = [r for r in run_list if r['clock'] >= CAPTURES_FROM]
    checked = Counter()
    for run in since:
        for fixture in run['fixtures']:
            if fixture['kickoff'] <= run['clock']:
                continue
            checked['fixtures'] += 1
            home_ids = names.get((fixture['league'], fixture['home']), set())
            found = [c for c in capture_list if c['captured'] < run['clock'] <= c['kickoff']
                     and c['home_id'] in home_ids and abs((c['kickoff'] - fixture['kickoff']).total_seconds()) <= 6 * 3600]
            if not found:
                checked['no capture before the clock'] += 1
                continue
            status = max(found, key=lambda c: c['captured'])['lineup']
            checked[f'capture before the clock, lineup {status or "none"}'] += 1
    return {
        'runs': len(run_list),
        'first_run_utc': run_list[0]['clock'].strftime('%Y-%m-%dT%H:%M:%SZ') if run_list else None,
        'last_run_utc': run_list[-1]['clock'].strftime('%Y-%m-%dT%H:%M:%SZ') if run_list else None,
        'run_hour_utc': dict(sorted(clocks.items())),
        'hours_from_run_to_kickoff': quantiles(lead),
        'fixtures_kicking_off_within_2h_of_the_run': sum(h <= 2 for h in lead),
        'captures_on_disk': len(capture_list),
        'captures_by_lineup_status': dict(Counter(str(c['lineup']) for c in capture_list)),
        'since_2026_12_03': {'runs': len(since), **dict(checked)},
    }


def write_report(summary: dict, folder: Path) -> None:
    cov = summary['coverage']
    fields = cov['fields']
    lines = ['# FotMob Phase 10 step 2: coverage and live parity (report only)', '',
             'Written by `scripts/fotmob_phase10_audit.py` from the committed compact export (schema '
             f'`{summary["export_schema"]}`, {cov["by_league_season"]["all"]["matches"]} finished matches), the archived forecast '
             'snapshots and the pre-kickoff captures. No request, no raw page; nothing live reads it.', '',
             '## Coverage by league and season', '',
             'Share of stored finished matches carrying each field (both sides where the field is per side; a '
             'lineup field needs all eleven starters of both sides; starter_value_share is the average share of starters '
             'with a market value).', '']
    groups = [('Shots and xG', ['xg', 'npxg', 'xgot', 'big_chances', 'shot_map', 'shot_map_box_flag']),
              ('Team statistics and halves', ['half_goals', 'half_xg', 'possession', 'pass_accuracy',
                                              'final_third_passes', 'duels', 'tackles_interceptions_clearances']),
              ('Squad', ['lineup_xi_both', 'team_value_total', 'team_average_age', 'player_values_every_starter',
                         'starter_value_share', 'player_ages_every_starter', 'player_minutes_every_player_used']),
              ('Context', ['referee_name', 'referee_id', 'attendance', 'stadium_coordinates', 'stadium_capacity',
                           'stadium_surface', 'weather'])]
    for title, names in groups:
        names = [n for n in names if n in fields]
        lines += [f'### {title}', '', '| league season | matches | ' + ' | '.join(names) + ' |',
                  '|---|---:|' + '---:|' * len(names)]
        for key, row in cov['by_league_season'].items():
            lines.append(f'| {key} | {row["matches"]} | ' + ' | '.join(f'{row[n]:.0%}' for n in names) + ' |')
        lines.append('')
    parity, weather = summary['live_parity'], summary['weather']
    lead = parity['hours_from_run_to_kickoff']
    since = parity['since_2026_12_03']
    lines += ['## Live parity', '',
              f'- Forecast runs archived: {parity["runs"]} ({parity["first_run_utc"]} to {parity["last_run_utc"]}); '
              f'run hour (UTC) counts: {parity["run_hour_utc"]}. The scheduled run is 05:45 UTC daily '
              '(`scheduled-forecasts.yml`).',
              f'- Hours from a run to the kickoffs it forecasts: median {lead.get("median")}, 10th percentile '
              f'{lead.get("p10")}, minimum {lead.get("min")} (n = {lead.get("n")}); '
              f'{parity["fixtures_kicking_off_within_2h_of_the_run"]} forecasts were made within 2 hours of kickoff.',
              f'- Pre-kickoff captures on disk: {parity["captures_on_disk"]} '
              f'(by lineup status: {parity["captures_by_lineup_status"] or "none"}).',
              f'- Since 3 Dec 2026: {since.get("runs", 0)} runs, {since.get("fixtures", 0)} fixtures forecast; '
              + '; '.join(f'{k}: {v}' for k, v in since.items() if k not in ('runs', 'fixtures')) + '.',
              f'- Weather on the stored pages: source {weather["api_used"]}; last update against kickoff '
              f'{weather["last_updated_vs_kickoff"]}.', '']
    lines += ['## Decisions this audit supports', ''] + [f'- {d}' for d in summary['decisions']] + ['']
    (folder / 'report.md').write_text('\n'.join(lines), encoding='utf-8', newline='\n')


def decisions(summary: dict) -> list[str]:
    parity = summary['live_parity']
    since = parity['since_2026_12_03']
    confirmed = sum(v for k, v in since.items() if k.startswith('capture before the clock, lineup confirmed'))
    predicted = sum(v for k, v in since.items() if k.startswith('capture before the clock, lineup predicted'))
    weather = summary['weather']['last_updated_vs_kickoff']
    before = weather.get('before kickoff', 0)
    total = sum(weather.values())
    return [
        f'Lineup input: (a), an expected XI built from earlier matches only. Confirmed XIs appear about an hour '
        f'before kickoff, while a forecast is made a median {parity["hours_from_run_to_kickoff"].get("median")} '
        f'hours ahead; since 3 Dec 2026 a capture before the run\'s clock had a confirmed lineup for {confirmed} '
        f'fixtures and a predicted one for {predicted} of {since.get("fixtures", 0)}. Variant (b) cannot be '
        'reproduced live, so the backtest never reads the match\'s own XI, minutes or FotMob starter totals: the '
        'expected XI comes from the team\'s earlier lineups and each player\'s value from their most recent earlier '
        'match.',
        f'Weather: the stored pages carry the conditions at the match ({total - before} of {total} weather blocks '
        f'last updated at or after kickoff; {before} before it), not a forecast made before the forecast clock, '
        'and the pre-kickoff captures do not record weather. A backtest cannot reproduce what the live run would '
        'know, so weather stays out of the research model and is a Heads-up fact only (step 5).',
        'Referee: the stored pages name the referee of the finished match. The look-ahead refresh stores a '
        'pre-kickoff record of every match within 48 hours before the forecast run, so the referee is known live '
        'whenever FotMob names the referee on that page; F-context uses the match\'s referee in the backtest and, live, '
        'only a referee named on a record captured before the run\'s clock (otherwise missing, counted). Its live '
        'availability is measured from the look-ahead records once they exist.',
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--export', type=Path, default=EXPORT)
    parser.add_argument('--snapshots', type=Path, default=SNAPSHOTS)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    lines = read_export(args.export)
    summary = {
        'version': 'fotmob-phase10-audit-v1',
        'export_schema': ', '.join(sorted({line['schema_version'] for line in lines})),
        'coverage': coverage(lines),
        'weather': weather_timing(lines),
        'live_parity': live_parity(runs(args.snapshots), captures(args.export)),
    }
    summary['decisions'] = decisions(summary)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'audit.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + '\n',
                                            encoding='utf-8', newline='\n')
    write_report(summary, args.output)
    print((args.output / 'report.md').as_posix())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
