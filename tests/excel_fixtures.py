"""A synthetic output root for the performance workbook: one archived run before the tracking start and two after it,
the master's and Lucky_Picks' graded picks across the start (one pick of another market among them), the CLV scoreboard,
the review flags' counts, and the monitoring and health files. Every result fits its score and line.

Used by tests/test_performance_report_layout.py and tests/test_model_activity.py."""
from __future__ import annotations

import csv
import json
from pathlib import Path

PRE_RELEASE = '2026-11-08T12:20:11+00:00'
SINCE = '2026-11-15T00:00:00Z'  # performance_workbook_config.json tracking_from_utc in these tests
START = '2026-11-16T09:00:00+00:00'  # the first archived run generated after it
LATER = '2026-11-21T09:00:00+00:00'
CLOCK = '2026-11-26T07:30:00+00:00'

MASTER_COLUMNS = ['new_master_rank', 'new_master_tier', 'heads_up_direction', 'kickoff_utc', 'league', 'home_team',
                  'away_team', 'market_to_bet', 'bookmaker', 'offered_decimal_odds', 'ranking_no_loss_probability',
                  'snapshot_generated_utc', 'final_score', 'result_status', 'unit_profit', 'new_master_version']
LUCKY_COLUMNS = ['lucky_draw_order', 'lucky_draw_group', 'heads_up_direction', 'kickoff_utc', 'league', 'home_team',
                 'away_team', 'market_to_bet', 'bookmaker', 'offered_decimal_odds', 'lucky_score',
                 'snapshot_generated_utc', 'final_score', 'result_status', 'unit_profit', 'lucky_version']
OLD_COLUMNS = ['master_rank', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market_to_bet', 'bookmaker',
               'offered_decimal_odds', 'master_no_loss_probability', 'snapshot_generated_utc', 'final_score',
               'result_status', 'unit_profit']

ARSENAL = ('2026-11-17T19:00:00+00:00', 'Premier League', 'Arsenal', 'Chelsea', 'Asian Handicap Home +0.00')
GENOA = ('2026-11-18T18:00:00+00:00', 'Serie A', 'Genoa', 'AC Milan', 'Asian Handicap Away +1.00')
SEVILLA = ('2026-11-24T20:00:00+00:00', 'La Liga', 'Sevilla', 'Betis', 'Asian Handicap Home +0.50')
OLD_FC = ('2026-11-08T17:00:00+00:00', 'Premier League', 'Old FC', 'Before United', 'Asian Handicap Home +0.50')
# (generated, tier or draw group, heads-up, fixture and bet, odds, no-loss, score, status, profit)
MASTER_PICKS = [
    (PRE_RELEASE, 'safe', 'for', OLD_FC, 1.25, 0.80, '1-0', 'WON', 0.25),  # before the start: never shown
    (START, 'safe', 'for', ARSENAL, 1.20, 0.84, '2-1', 'WON', 0.20),
    (START, 'safe', 'against', ('2026-11-17T19:30:00+00:00', 'La Liga', 'Villarreal', 'Getafe',
                                'Asian Handicap Home -0.25'), 1.24, 0.81, '0-0', 'HALF_LOST', -0.5),
    (START, 'fill', 'mixed', GENOA, 1.30, 0.66, '2-0', 'LOST', -1.0),
    (START, 'safe', 'none', ('2026-11-18T19:00:00+00:00', 'Serie A', 'Lazio', 'Roma', 'Double Chance X2'), 1.30, 0.75,
     '2-0', 'LOST', -1.0),  # another market: never shown
    (START, 'risky fill', 'none', ('2026-11-18T20:45:00+00:00', 'Bundesliga', 'Freiburg', 'Union Berlin',
                                   'Asian Handicap Away +1.00'), 1.45, 0.58, '1-0', 'REFUNDED', 0.0),
    (LATER, 'safe', '', ('2026-11-24T19:00:00+00:00', 'Ligue 1', 'Rennes', 'Lille', 'Asian Handicap Away +1.25'), 1.26,
     0.79, '2-1', 'HALF_WON', 0.13),
    (LATER, 'safe', 'for', ('2026-11-25T19:00:00+00:00', 'Eredivisie', 'Utrecht', 'NEC', 'Asian Handicap Home +1.00'),
     1.26, 0.81, '', 'PENDING_KICKOFF_OR_FINAL_SCORE', ''),
]
LUCKY_PICKS = [
    (PRE_RELEASE, 'Tier 1 plus', 'for', OLD_FC, 1.25, 0.80, '1-0', 'WON', 0.25),  # before the start: never shown
    (START, 'Tier 1 other', 'for', ARSENAL, 1.20, 0.84, '2-1', 'WON', 0.20),  # the master's bet and price: one row
    (START, 'Tier 2 plus', 'mixed', GENOA, 1.32, 0.67, '2-0', 'LOST', -1.0),  # the same bet at another price: its own
    (LATER, 'Tier 1 plus', 'for', SEVILLA, 1.40, 0.71, '3-1', 'WON', 0.40),
]
OLD_PICKS = [(START, '', '', ARSENAL, 1.15, 0.87, '2-1', 'WON', 0.15)]  # the dormant old master's own file
REVIEWS = {  # the weekly review's counts (lucky_review, master_heads_up, championship_review)
    'lucky_tier_review': {
        'graded_picks_per_tier': 150, 'due': False,
        'groups': {'both agree': {'graded': 12}, 'cagey-backed': {'graded': 40}, 'research fill': {'graded': 3}},
        'plus_lines': {'graded_master_picks_per_group': 150, 'due': False,
                       'master_line_groups': {'plus': {'graded': 30}, 'other': {'graded': 15}}}},
    'master_heads_up_review': {'graded_ah_picks': 125, 'review_due': False, 'bar': {'review_graded_ah_picks': 685}},
    'championship_review': {'master_graded': 51, 'due': True, 'review_after_master_picks': 50}}


def _write_csv(path: Path, columns, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)


def _json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding='utf-8')


def snapshot(root: Path, name: str, generated: str, version: str) -> None:
    _json(root / 'performance' / 'snapshots' / name / 'selection_summary.json',
          {'generated_at_utc': generated, 'master_shortlist': {'version': version}})


def archive_research_run(root: Path, name: str, generated: str, european: str | None, domestic: str | None) -> None:
    """An archived run whose forecasts carry these research versions (None: no forecast in that scope)."""
    folder = Path(root) / 'performance' / 'snapshots' / name
    _json(folder / 'metadata.json', {'generated_at_utc': generated, 'git_commit_sha': name})
    rows = [[league, json.dumps({'version': version})] for league, version in
            (('UEFA Champions League', european), ('Premier League', domestic)) if version]
    _write_csv(folder / 'predictions.csv', ['league', 'team_research_json'], rows)


def graded_rows(picks, names, version: str) -> list:
    """The rows of a graded file: its own first columns (`names`), then the columns every list has."""
    return [[i, *own[:names], *fixture, 'Pinnacle', odds, p, generated, score, status, profit, *([version] if version else [])]
            for i, (generated, *own, fixture, odds, p, score, status, profit) in enumerate(picks, start=1)]


def write_picks(root: Path, name: str, picks) -> None:
    """Replace a list's graded file ('master' or 'lucky')."""
    import lucky_picks
    import master_shortlist as ms
    file, columns, version = (('master_shortlist_picks.csv', MASTER_COLUMNS, ms.VERSION_NEW_LIVE) if name == 'master' else
                              ('lucky_picks_picks.csv', LUCKY_COLUMNS, lucky_picks.VERSION))
    _write_csv(Path(root) / 'performance' / 'price_edge_v27' / file, columns, graded_rows(picks, 2, version))


def closing_files(root: Path) -> None:
    """The CLV scoreboard: totals per list and period, and its per-pick file. Genoa v AC Milan is left out of that file
    (as a match in a locked test period is) and Sevilla v Betis has no closing price."""
    def total(raw, n):
        return {'raw_clv': {'mean': raw, 'n': n}, 'clv': {'mean': raw - 0.02, 'n': n}}
    _json(root / 'performance' / 'clv_scoreboard' / 'summary.json', {'groups': {
        'workbook master: since start': total(0.012, 4), 'workbook master: last 7 days': total(-0.004, 1),
        'workbook lucky: since start': total(0.005, 2)}})
    _write_csv(root / 'performance' / 'clv_scoreboard' / 'picks.csv',
               ['list', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'price_taken', 'raw_clv'],
               [['master', *ARSENAL, 1.2, 0.02], ['Lucky_Picks', *ARSENAL, 1.2, 0.02], ['Lucky_Picks', *SEVILLA, 1.4, '']])


def workbook_config(path: Path, since=SINCE, judge: int = 150, few: int = 30) -> Path:
    _json(path, {'version': 'test', 'tracking_from_utc': since, 'judge_after_graded_picks': judge, 'few_graded_picks': few})
    return path


def post_release_root(root: Path, ce3n: dict | None = None, released: bool = True) -> Path:
    """A synthetic output root after the tracking start (released=False: no run since it yet)."""
    import master_shortlist as ms
    root = Path(root)
    snapshot(root, 'aaaaaaaaaaaaaaaa', PRE_RELEASE, 'master-profit-15-context-v8')
    if released:
        snapshot(root, 'bbbbbbbbbbbbbbbb', START, ms.VERSION_NEW_LIVE)
        snapshot(root, 'cccccccccccccccc', LATER, ms.VERSION_NEW_LIVE)
    tracking = root / 'performance' / 'price_edge_v27'
    write_picks(root, 'master', MASTER_PICKS)
    write_picks(root, 'lucky', LUCKY_PICKS)
    _write_csv(tracking / 'master_shortlist_old_picks.csv', OLD_COLUMNS, graded_rows(OLD_PICKS, 0, ''))
    closing_files(root)
    _json(tracking / 'summary.json', {
        'live_master_list': 'new', 'reviewed_at_utc': CLOCK, **REVIEWS,
        'master_rollback': {'status': 'WAITING', 'triggered': False, 'min_graded_matches': 150, 'min_weeks': 3,
                            'difference': None, 'interval_95': None, 'live_master_list': 'new',
                            'new_master': {'graded_matches': 6, 'weeks': 2},
                            'old_master': {'graded_matches': 64, 'weeks': 3},
                            'message': 'Not triggered: waiting for at least 150 graded matches over at least 3 weeks '
                                       'on each list.', 'rule': 'After at least 150 graded matches ...'},
        'master_release_incidents': {'new_master_failed': {'runs': 0}, 'baseline_missing': {'runs': 0},
                                     'messages': []}})
    _json(root / 'performance' / 'research_v5_monitoring.json', {
        'version': 'research-v5-monitoring-v1',
        'rollback': {'eligible': False, 'triggered': False, 'matches': 12, 'weeks': 2, 'interval_95': None,
                     'v5_minus_v4_log_loss': -0.0021, 'coverage': {'offers': 40}, 'rule': 'After at least 150 ...'},
        'home_favourites': {'all': {'fixtures': 4, 'picks': 3, 'graded': 2, 'v5_predicted_home_win': 0.61,
                                    'v4_predicted_home_win': 0.58, 'actual_home_win': 0.5},
                            'by_league': {'Eredivisie': {'fixtures': 4, 'picks': 3, 'graded': 2,
                                                         'v5_predicted_home_win': 0.61, 'v4_predicted_home_win': 0.58,
                                                         'actual_home_win': 0.5}}},
        **({'ce3n': ce3n} if ce3n is not None else {})})
    _json(root / 'performance' / 'metrics.json', {'reviewed_at_utc': '2026-11-26T07:30:00+00:00',
                                                  'provider_errors': {}})
    _json(root / 'performance' / 'pipeline_health.json', {
        'reviewed_at_utc': '2026-11-26T07:30:00+00:00',
        'forecast_freshness': {'generated_at_utc': LATER, 'age_hours': 118.5, 'status': 'OLDER_THAN_24_HOURS',
                               'upcoming_fixture_count': 3},
        'training': {'EPL': {'training_end': '2026-11-22', 'days_since_latest_result': 4, 'training_matches': 2000,
                             'current_source_health': {'status': 'CURRENT_WITHIN_PROVIDER_SCHEDULE'}}}})
    _json(root / 'performance' / 'workflow_health.json', {'status': 'VERIFIED_WITH_WARNINGS',
                                                          'reviewed_at_utc': '2026-11-26T07:30:00Z',
                                                          'warnings': ['UEL: example warning']})
    log = root / 'odds_api_usage' / 'usage_log.jsonl'
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text('\n'.join(json.dumps(r) for r in [
        {'recorded_at_utc': START, 'workflow': 'scheduled-forecasts', 'outcome': 'FORECASTS_WRITTEN',
         'forecast_rows': 36, 'all_keys_exhausted': False,
         'slots': {'THE_ODDS_API_KEY': {'remaining': 18000, 'used': 2000, 'observed_at_utc': START}}},
        {'recorded_at_utc': LATER, 'workflow': 'scheduled-forecasts', 'outcome': 'NO_FIXTURES', 'forecast_rows': 0,
         'message': 'No fixtures in the next 3 days; nothing to forecast', 'all_keys_exhausted': False,
         'slots': {'THE_ODDS_API_KEY': {'remaining': 17712, 'used': 2288, 'observed_at_utc': LATER}}},
    ]) + '\n', encoding='utf-8')
    return root
