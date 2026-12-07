"""C6F-xG (docs/plan.md, Phase 9 step 7): FotMob team features in three variants, the stale rule, the development-only
fit, C6 exactly where stale, and the harness registration. Synthetic exports in temporary folders, plus checks on the
committed cache."""
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import evaluation_harness as eh
import fotmob_features as ff
import research_xg as rx

ROOT = Path(__file__).resolve().parents[1]
CFG = ff.load_config()
IDS = {'Ajax': '1', 'PSV': '2', 'Twente': '3', 'Utrecht': '4'}


def _line(match_id, kickoff, home, away, hg, ag, hxg, axg, hpen=0, apen=0, touches=(25, 18)):
    post = {f'{side}_{name}': None for side in ('home', 'away')
            for name in ('shots', 'shots_on_target', 'big_chances_missed', 'possession', 'corners', 'fouls',
                         'yellow_cards', 'red_cards')}
    post.update(home_goals=hg, away_goals=ag, home_xg=hxg, away_xg=axg, home_npxg=hxg - .76 * hpen,
                away_npxg=axg - .76 * apen, home_xgot=hxg + .1, away_xgot=axg - .1, home_xg_open_play=hxg * .8,
                away_xg_open_play=axg * .8, home_xg_set_play=hxg * .2, away_xg_set_play=axg * .2,
                home_big_chances=2, away_big_chances=1, home_touches_opp_box=touches[0],
                away_touches_opp_box=touches[1], home_penalty_goals=hpen, away_penalty_goals=apen)
    return {'schema_version': 'fotmob-features-2', 'match_id': str(match_id), 'league_key': 'Eredivisie',
            'fotmob_league_id': '57', 'season': '2026/2027', 'kickoff_utc': kickoff, 'round': '1',
            'home_fotmob_team_id': IDS[home], 'away_fotmob_team_id': IDS[away], 'home_fotmob_name': home,
            'away_fotmob_name': away, 'home_team': home, 'away_team': away, 'post_match': post,
            'source_collected_at_utc': '2026-12-01T12:00:00Z'}


ROWS = [  # (id, kickoff, home, away, hg, ag, hxg, axg, home penalty goals, away penalty goals)
    (101, '2026-08-09T14:30:00Z', 'Ajax', 'PSV', 2, 1, 1.8, 0.9, 1, 0),
    (102, '2026-08-16T12:15:00Z', 'Twente', 'Ajax', 0, 0, 0.7, 1.1, 0, 0),
    (103, '2026-08-23T18:00:00Z', 'PSV', 'Twente', 1, 1, 1.5, 1.2, 0, 0),
    (104, '2026-08-30T14:30:00Z', 'Ajax', 'Twente', 3, 2, 2.4, 1.6, 0, 1),
    (105, '2026-09-13T14:30:00Z', 'PSV', 'Ajax', 1, 4, 0.8, 2.9, 0, 0),
]


def _builder(folder, rows=ROWS, history=None, **cfg):
    path = Path(folder) / 'Eredivisie' / '2026-2027.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(_line(*r)) + '\n' for r in rows), encoding='utf-8')
    history = history if history is not None else [{'Date': k[:10], 'HomeTeam': h, 'AwayTeam': a}
                                                   for _, k, h, a, *_ in ROWS]
    return rx.builder_for(ff.load_export(Path(folder)), {'Eredivisie': history}, {**CFG, **cfg})


# --- features -------------------------------------------------------------------------------------------------------

def test_residual_features_use_non_penalty_xg_and_goals_of_the_same_matches():
    with tempfile.TemporaryDirectory() as tmp:
        values = rx.side_values(_builder(tmp).as_of('Ajax', 'Eredivisie', rx.cutoff('2026-09-20')))
    # Ajax's four matches. For: npxG 1.04, 1.1, 2.4, 2.9; non-penalty goals 1, 0, 3, 4.
    # Against: npxG 0.9, 0.7, 1.6 - .76 = 0.84, 0.8; non-penalty goals 1, 0, 1, 1.
    mean, n = values['npxg_for']
    assert n == 4 and mean == pytest.approx(np.mean([0.04, 1.1, -0.6, -1.1]))
    assert values['npxg_against'][0] == pytest.approx(np.mean([-0.1, 0.7, -0.16, -0.2]))
    # xGOT - xG on the same shots: +0.1 at home, -0.1 away in the fixture (two of each)
    assert values['finishing_for'][0] == pytest.approx(0.)
    # goals against - xGOT faced: PSV 1 - 0.8, Twente 0 - 0.8, Twente 2 - 1.5, PSV 1 - 0.9
    assert values['keeping_against'][0] == pytest.approx(np.mean([0.2, -0.8, 0.5, 0.1]))
    assert values['touches_opp_box_for'] == (pytest.approx(np.mean([25, 18, 25, 18])), 4)
    w = 4 / (4 + rx.SHRINK)
    assert rx.side_vector({'npxg_for': (mean, n), 'npxg_against': (0.3, 4)}, 'F1', {})[0] == pytest.approx(w * mean)


def test_level_features_are_centred_scaled_and_shrunk():
    side = {name: (2.0, 2) for name in rx.VARIANTS['F3']}
    scales = {name: (1.0, 0.5) for name in rx.LEVEL}
    vector = rx.side_vector(side, 'F3', scales)
    w = 2 / (2 + rx.SHRINK)
    assert vector[0] == pytest.approx(w * 2.0)  # residual: no centring
    assert vector[2] == pytest.approx(w * (2.0 - 1.0) / 0.5)


def test_a_match_on_the_day_itself_is_never_read():
    with tempfile.TemporaryDirectory() as tmp:
        b = _builder(tmp)
        before = b.as_of('Ajax', 'Eredivisie', rx.cutoff('2026-09-13'))
        after = b.as_of('Ajax', 'Eredivisie', rx.cutoff('2026-09-14'))
    assert '105' not in before['features']['match_ids']
    assert '105' in after['features']['match_ids']
    assert rx.cutoff('2026-09-13').isoformat() == '2026-09-13T00:00:00+00:00'


def test_both_sides_must_be_fresh_else_no_features():
    with tempfile.TemporaryDirectory() as tmp:
        history = [{'Date': k[:10], 'HomeTeam': h, 'AwayTeam': a} for _, k, h, a, *_ in ROWS]
        history.append({'Date': '2026-09-01', 'HomeTeam': 'Utrecht', 'AwayTeam': 'Ajax'})  # not stored: stale
        b = _builder(tmp, history=history)
        assert rx.match_values_both(b, 'Eredivisie', 'PSV', 'Utrecht', '2026-09-20') is None
        assert rx.match_values_both(b, 'Eredivisie', 'PSV', 'Ajax', '2026-09-20') is None
        fresh = rx.match_values_both(b, 'Eredivisie', 'PSV', 'Twente', '2026-09-20')
    assert fresh is not None and fresh[0]['npxg_for'][1] == 3


def test_a_variant_needs_every_feature_on_both_sides():
    with tempfile.TemporaryDirectory() as tmp:
        rows = [(*r[:8], r[8], r[9]) for r in ROWS]
        path = Path(tmp) / 'Eredivisie' / '2026-2027.jsonl'
        path.parent.mkdir(parents=True)
        path.write_text(''.join(json.dumps(_line(*r, touches=(None, None))) + '\n' for r in rows), encoding='utf-8')
        history = [{'Date': k[:10], 'HomeTeam': h, 'AwayTeam': a} for _, k, h, a, *_ in ROWS]
        b = rx.builder_for(ff.load_export(Path(tmp)), {'Eredivisie': history}, CFG)
        values = [rx.match_values_both(b, 'Eredivisie', 'PSV', 'Twente', '2026-09-20')]
    assert rx.variant_features(values, 'F1')[0] is not None
    assert rx.variant_features(values, 'F2')[0] is not None
    assert rx.variant_features(values, 'F3')[0] is None  # no touches stored: C6 for this match


def test_only_the_eight_domestic_leagues():
    with tempfile.TemporaryDirectory() as tmp:
        assert rx.match_values_both(_builder(tmp), 'UCL', 'Ajax', 'PSV', '2026-09-20') is None
    assert set(rx.LEAGUES) == set(json.loads(eh.CONFIG.read_text(encoding='utf-8'))['leagues'])


def test_feature_values_are_deterministic():
    with tempfile.TemporaryDirectory() as tmp:
        first = rx.match_values_both(_builder(tmp), 'Eredivisie', 'PSV', 'Twente', '2026-09-20')
    with tempfile.TemporaryDirectory() as tmp:
        assert rx.match_values_both(_builder(tmp), 'Eredivisie', 'PSV', 'Twente', '2026-09-20') == first


# --- fit --------------------------------------------------------------------------------------------------------------

def test_neutral_parameters_or_zero_features_return_c_rates():
    assert rx.adjusted_rates([1.4, 1.1], rx.neutral('F1'), [0.3, -0.2], [0.1, 0.], 'F1') == [1.4, 1.1]
    params = {**rx.neutral('F1'), 'alpha_npxg_for': 0.2}
    assert rx.adjusted_rates([1.4, 1.1], params, [0., 0.], [0., 0.], 'F1') == [1.4, 1.1]
    home, away = rx.adjusted_rates([1.4, 1.1], params, [0.5, 0.], [0., 0.], 'F1')
    assert home == pytest.approx(1.4 * np.exp(0.1)) and away == 1.1


def test_fit_is_neutral_in_warm_up_and_recovers_a_planted_effect():
    rng = np.random.default_rng(1)
    n = 4000
    rates = np.column_stack([rng.uniform(1.0, 1.8, n), rng.uniform(0.8, 1.4, n)])
    fh, fa = rng.normal(0, 0.3, (n, 2)), rng.normal(0, 0.3, (n, 2))
    lh = np.log(rates[:, 0]) + 0.3 * fh[:, 0] + 0.2 * fa[:, 1]
    la = np.log(rates[:, 1]) + 0.3 * fa[:, 0] + 0.2 * fh[:, 1]
    hg, ag = rng.poisson(np.exp(lh)), rng.poisson(np.exp(la))
    warm = rx.fit(rates[:100], hg[:100], ag[:100], fh[:100], fa[:100], 'F1')
    assert warm['status'] == 'warm_up' and all(warm[p] == 0 for p in rx.parameters('F1'))
    out = rx.fit(rates, hg, ag, fh, fa, 'F1')
    assert out['status'] == 'fitted'
    assert out['alpha_npxg_for'] == pytest.approx(0.3, abs=0.08)
    assert out['gamma_npxg_against'] == pytest.approx(0.2, abs=0.08)
    assert abs(out['alpha_npxg_against']) < 0.08 and abs(out['gamma_npxg_for']) < 0.08


def _research(n=1400, start='2024-01-01', seed=2):
    rng = np.random.default_rng(seed)
    days = pd.date_range(start, periods=n, freq='6h')
    return days, [{'date': d, 'goal_rates': [1.3, 1.1], 'home_goals': int(rng.poisson(1.3)),
                   'away_goals': int(rng.poisson(1.1))} for d in days]


def _f1(value=0.1, n=5):
    side = {'npxg_for': (value, n), 'npxg_against': (0., n)}
    return (side, dict(side))


def test_walk_forward_reads_rows_before_the_origin_and_never_after_the_fit_end():
    days, research = _research()
    feats = [_f1() for _ in research]
    windows = [(days[0], days[700]), (days[700], days[1000]), (days[1000], days[1399])]
    fit_end = days[800]
    adjusted, fits = rx.walk_forward(research, feats, 'F1', windows, fit_end)
    assert fits[0]['status'] == 'warm_up' and fits[0]['matches'] == 0
    assert fits[1]['matches'] == 700 and fits[1]['status'] == 'fitted'
    assert fits[2]['matches'] == 800 and fits[2]['fit_rows_before'] == fit_end.date().isoformat()
    assert adjusted[0].tolist() == [1.3, 1.1]
    research[900]['home_goals'] += 7  # after the fit end: moves no fit
    research[1200]['away_goals'] += 7
    _, again = rx.walk_forward(research, feats, 'F1', windows, fit_end)
    assert again == fits


def test_level_scaling_reads_fit_rows_only():
    days, research = _research()
    rng = np.random.default_rng(4)

    def side():
        return {name: (float(rng.normal(5, 2)), 6) for name in rx.VARIANTS['F3']}
    feats = [(side(), side()) for _ in research]
    windows = [(days[0], days[900]), (days[900], days[1399])]
    _, fits = rx.walk_forward(research, feats, 'F3', windows, days[900])
    feats[1000] = ({k: (1e6, 6) for k in rx.VARIANTS['F3']}, feats[1000][1])  # after the cut
    _, again = rx.walk_forward(research, feats, 'F3', windows, days[900])
    assert again[1]['scales'] == fits[1]['scales']


def test_stale_rows_keep_c_rates_and_are_not_fitted():
    days, research = _research()
    feats = [None if i % 3 == 0 else _f1(0.1 if i % 2 else -0.1, 8) for i in range(len(research))]
    windows = [(days[0], days[900]), (days[900], days[1399])]
    adjusted, fits = rx.walk_forward(research, feats, 'F1', windows, days[-1])
    assert all(adjusted[i].tolist() == [1.3, 1.1] for i in range(0, len(research), 3))
    assert fits[1]['matches'] == sum(f is not None for f in feats[:900])


def test_rows_must_be_sorted():
    _, research = _research(n=10)
    with pytest.raises(ValueError):
        rx.walk_forward(research[::-1], [None] * 10, 'F1', [], research[0]['date'])


# --- harness candidates -----------------------------------------------------------------------------------------------

def _harness_research(end, n=2600, seed=7):
    rng = np.random.default_rng(seed)
    dates = pd.date_range('2022-08-01', end - pd.Timedelta(days=1), periods=n)
    out = []
    for i, d in enumerate(dates):
        key = f'EPL|{d.date()}|H{i}|A{i}'
        out.append({'identity': {'league': 'EPL', 'date': d.date().isoformat(), 'phase': 'development',
                                 'week': f'{d.isocalendar().year}-W{d.isocalendar().week:02d}',
                                 'fixture_key': key, 'market_book': ''},
                    'date': d, 'fixture_key': key, 'goal_rates': list(rng.uniform(.9, 1.9, 2)),
                    'home_goals': int(rng.poisson(1.5)), 'away_goals': int(rng.poisson(1.1)), 'scored': True})
    return out


def _strip(rows):
    return [{k: v for k, v in row.items() if k != 'candidate'} for row in rows]


@pytest.mark.parametrize('variant', sorted(rx.VARIANTS))
def test_without_fresh_features_each_variant_is_c6_exactly(variant):
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    end = pd.Timestamp('2023-03-01')
    cfg = {**cfg, 'end_exclusive': end.date().isoformat()}
    research = _harness_research(end)
    c6_records, c6_calib, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, {'C6'})
    r, k, coverage, fits = eh.fotmob_xg_candidate(research, cfg, end, None, False, variant,
                                                  values=[None] * len(research))
    assert _strip(r) == _strip(c6_records) and _strip(k) == _strip(c6_calib)
    assert all(f['status'] == 'warm_up' for f in fits)
    assert coverage[f'EPL:C6F-xG-{variant}:stale_equals_C6'] == len(c6_calib)


def test_fresh_rows_move_only_themselves():
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    end = pd.Timestamp('2023-03-01')
    cfg = {**cfg, 'end_exclusive': end.date().isoformat(), 'development_end': '2023-03-01'}
    research = sorted(_harness_research(end), key=lambda r: r['date'])
    rng = np.random.default_rng(3)

    def side():
        return {name: (float(rng.normal(0, .3)), 8) for name in (*rx.RESIDUAL, *rx.LEVEL)}
    values = [None if i % 2 else (side(), side()) for i in range(len(research))]
    _, c6_calib, _, _ = eh.low_score_sharpen_candidate(research, cfg, end, {'C6'})
    _, k, _, fits = eh.fotmob_xg_candidate(research, cfg, end, None, False, 'F2', values=values)
    assert any(f['status'] == 'fitted' for f in fits)
    c6 = {r['fixture_key']: r['probs'] for r in c6_calib}
    stale = {r['fixture_key'] for r, v in zip(research, values) if v is None}
    moved = {row['fixture_key'] for row in k if row['probs'] != c6[row['fixture_key']]}
    assert moved and not moved & stale


def test_registered_apart_from_candidates_and_in_the_setup():
    assert sorted(eh.FEATURE_CANDIDATES) == [rx.candidate_name(v) for v in sorted(rx.VARIANTS)]
    assert not set(eh.FEATURE_CANDIDATES) & set(eh.CANDIDATES)
    assert set(eh.FEATURE_CANDIDATES) <= eh.WALK_FORWARD_CANDIDATES
    for name in ('research_xg.py', 'fotmob_features.py', 'fotmob_features_config.json'):
        assert name in eh.SETUP_FILES
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    parts = eh.setup_fingerprint(cfg, ROOT / '.football_cache')['parts']
    assert any(k.startswith('data/fotmob/EPL/') for k in parts)
    assert not any(k.startswith(('data/fotmob/UCL/', 'data/fotmob/UEL/', 'data/fotmob/prematch')) for k in parts)


def test_a_plain_run_never_computes_the_candidates(monkeypatch):
    calls = []
    monkeypatch.setattr(eh, 'fotmob_xg_candidate', lambda *a, **k: calls.append(a[5]) or ([], [], {}, []))
    monkeypatch.setattr(eh, 'fotmob_feature_builder', lambda *a, **k: None)

    class Pool:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def submit(self, fn, *a):
            class Done:
                def result(self):
                    return [], [], {}, [], [], [], []
            return Done()
    monkeypatch.setattr(eh, 'ProcessPoolExecutor', Pool)
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    _, folds, *_ = eh.historical('.football_cache', cfg)
    assert not calls and not any(str(f.get('candidate', '')).startswith('C6F-xG') for f in folds)
    _, folds, *_ = eh.historical('.football_cache', cfg, features=('C6F-xG-F2',))
    assert calls == ['F2'] and any(f.get('candidate') == 'C6F-xG-F2' for f in folds)


def test_locked_feature_source_drops_holdout_and_later_matches():
    cfg = json.loads(eh.CONFIG.read_text(encoding='utf-8'))
    end = pd.Timestamp(cfg['end_exclusive'])
    locked = eh.fotmob_feature_builder(cfg, ROOT / '.football_cache', end, False)
    assert locked.store.matches, 'the committed FotMob export is read'
    assert not any(eh.phase(m.kickoff.date(), m.league_key, cfg) == 'holdout' for m in locked.store.matches)
    assert all(m.kickoff < rx.cutoff(end) for m in locked.store.matches)
    opened = eh.fotmob_feature_builder(cfg, ROOT / '.football_cache', end, True)
    assert len(opened.store.matches) > len(locked.store.matches)


def test_no_odds_or_market_input():
    text = (ROOT / 'research_xg.py').read_text(encoding='utf-8')
    for token in ('market_implied', 'narrow_margin', 'book_prices', 'market_matrix', 'cagey', 'PSH', 'PSA',
                  'B365', 'AHh', 'P>2.5', 'score_matrix_json', 'published_proxy', 'odds_api', 'pinnacle',
                  'api_football'):
        assert token not in text, token
    source = eh.fotmob_xg_candidate.__code__.co_names + eh.fotmob_feature_builder.__code__.co_names
    for name in ('book_prices', 'market_matrix', 'devig', 'cagey_inputs'):
        assert name not in source


def test_c6x_api_football_input_is_retired():
    # Phase 9 step 7 (7 Dec 2026): C6X's API-Football xG input and the collector's statistics are gone.
    for path in ('scripts/extract_api_football_xg.py', 'scripts/c6_xg_report.py', 'evaluation/c6_xg',
                 'api_football_config.json', '.football_cache/api_football/state/observations/statistics'):
        assert not (ROOT / path).exists(), path
    assert not hasattr(rx, 'load_xg') and not hasattr(rx, 'XG_TABLE')
    responses = ROOT / '.football_cache/api_football/state/responses'
    for path in responses.glob('*.json'):
        assert not json.loads(path.read_text(encoding='utf-8'))['query'].startswith('/fixtures/statistics'), path.name
    import api_football_data as afd
    assert not [name for name in ('normal_statistics', 'statistics_enabled', 'STAT_NAMES', 'STAT_FIELDS')
                if hasattr(afd, name)]
