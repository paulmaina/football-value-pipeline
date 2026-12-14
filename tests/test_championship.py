"""The Championship as a full league (14 Dec 2026; docs/championship-onboarding.md).

Registry and provider identities, one canonical identity per club across the Premier League and the Championship,
the release gate's switch (league_shortlists.py, championship_config.json), live C6S2's league list and the pooled
fits that must stay eight-league so no existing league's forecast moves. Fixtures and temp paths only; nothing here
reads a live run.
"""
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import league_registry

REPO = Path(__file__).resolve().parents[1]
EIGHT = ('EPL', 'LaLiga', 'Bundesliga', 'SerieA', 'Ligue1', 'Eredivisie', 'PrimeiraLiga', 'SuperLig')

# Every club that moved between the Premier League and the Championship from 2023/24 to 2026/27 (football-data.co.uk
# E0/E1, checked 14 Dec 2026): (season of the move, football-data.co.uk name, The Odds API name, FotMob team ID or
# None when the club is in neither league's FotMob section yet).
MOVED = (
    ('2023/24', 'Leeds', 'Leeds United', '8463'), ('2023/24', 'Leicester', 'Leicester City', '8197'),
    ('2023/24', 'Southampton', 'Southampton', '8466'), ('2023/24', 'Burnley', 'Burnley', '8191'),
    ('2023/24', 'Luton', 'Luton Town', '8346'), ('2023/24', 'Sheffield United', 'Sheffield United', '8657'),
    ('2024/25', 'Ipswich', 'Ipswich Town', '9902'), ('2025/26', 'Sunderland', 'Sunderland', '8472'),
    ('2026/27', 'West Ham', 'West Ham United', '8654'), ('2026/27', 'Wolves', 'Wolverhampton Wanderers', '8602'),
    ('2026/27', 'Coventry', 'Coventry City', '8669'), ('2026/27', 'Hull', 'Hull City', '8667'),
)


def load(name):
    return json.loads((REPO / name).read_text(encoding='utf-8'))


def model_for(league_key, teams):
    """A Dixon-Coles model carrying only the training names resolve_team reads (no fit)."""
    import football_value_pipeline_v2_standalone as fv
    model = fv.DixonColesModel.__new__(fv.DixonColesModel)
    model.teams = sorted(teams)
    model.team_to_idx = {t: i for i, t in enumerate(model.teams)}
    model.league_key = league_key
    model._check_fitted = lambda: None
    return model


class RegistryTest(unittest.TestCase):
    def test_entry_and_provider_identities(self):
        league = league_registry.get('Championship')
        self.assertEqual((league.name, league.country, league.football_data_div, league.odds_api_sport_key,
                          league.football_data_org_code, league.history_seasons),
                         ('Championship', 'England', 'E1', 'soccer_efl_champ', 'ELC', 6))
        self.assertTrue(league.domestic)
        self.assertEqual((league.fotmob_id, league.fotmob_slug, league.fotmob_name), (48, 'championship', 'Championship'))
        self.assertIsNone(league.bbs_slug)
        self.assertIsNone(league.api_football_id)
        self.assertEqual(load('odds_provider_config.json')['leagues']['Championship']['pinnacle_league_names'],
                         ['England - Championship'])
        self.assertIn('Championship', load('line_history_config.json')['leagues'])

    def test_results_grade_through_football_data_org(self):
        import performance_tracking
        self.assertEqual(performance_tracking.LEAGUE_CODES['Championship'], 'ELC')

    def test_research_reads_espn_second_tier(self):
        import team_research
        self.assertEqual(team_research.LEAGUES['Championship'], 'eng.2')

    def test_fotmob_collector_allows_the_league(self):
        import sys
        sys.path.insert(0, str(REPO / 'fotmob_collector'))
        try:
            from football_research.config import DEFAULT_ALLOWED_LEAGUE_IDS, DEFAULT_ALLOWED_LEAGUES
        finally:
            sys.path.remove(str(REPO / 'fotmob_collector'))
        self.assertIn('48', DEFAULT_ALLOWED_LEAGUE_IDS)
        self.assertIn('Championship', DEFAULT_ALLOWED_LEAGUES)


class IdentityTest(unittest.TestCase):
    """One identity per club across the two English divisions."""

    def test_moved_clubs_resolve_to_one_training_name_in_both_leagues(self):
        import football_value_pipeline_v2_standalone as fv
        names = {name for _, name, _, _ in MOVED}
        # Each league's model knows the club under its football-data.co.uk name, plus a few others to resolve against.
        others = {'Sheffield Weds', 'West Brom', 'Leicester', 'Luton', 'Hull', 'Coventry', 'Stoke'}
        epl, champ = model_for('EPL', names | others), model_for('Championship', names | others)
        for season, name, odds_name, _ in MOVED:
            with self.subTest(club=name, season=season):
                in_epl, in_champ = epl.resolve_team(odds_name), champ.resolve_team(odds_name)
                self.assertEqual(in_champ, (name, 100.0))  # a reviewed alias: exact, never fuzzy
                self.assertEqual(in_epl[0], name)  # the Premier League resolves the same club to the same name
        self.assertEqual(len({fv.canonical_team_key(name) for _, name, _, _ in MOVED}), len(MOVED))

    def test_no_club_is_two_identities_in_the_alias_files(self):
        """A provider name maps to the same training name, and a training name to the same club key, in both English
        leagues; a FotMob team ID maps to one pipeline name across every domestic league (UCL and UEL use
        european_results.py's names by design), and no pipeline name of one league is claimed by two FotMob IDs."""
        import football_value_pipeline_v2_standalone as fv
        bbs = load('bbs_team_aliases.json')
        for source in set(bbs['EPL']) & set(bbs['Championship']):
            with self.subTest(source=source):
                self.assertEqual(fv.canonical_team_key(bbs['EPL'][source]),
                                 fv.canonical_team_key(bbs['Championship'][source]))
        pinnacle = load('odds_provider_team_aliases.json')['aliases']
        for source in set(pinnacle.get('EPL', {})) & set(pinnacle.get('Championship', {})):
            self.assertEqual(pinnacle['EPL'][source], pinnacle['Championship'][source])
        fotmob = load('fotmob_collector/fotmob_team_aliases.json')['leagues']
        by_id = {}
        for league, teams in fotmob.items():
            claimed = {}
            for team_id, entry in teams.items():
                if league_registry.get(league).domestic:
                    by_id.setdefault(team_id, set()).add(fv.canonical_team_key(entry['pipeline_name']))
                claimed.setdefault(entry['pipeline_name'], set()).add(team_id)
            for name, ids in claimed.items():
                self.assertEqual(len(ids), 1, f'{league}: {name} is claimed by FotMob IDs {sorted(ids)}')
        for team_id, keys in by_id.items():
            self.assertEqual(len(keys), 1, f'FotMob team {team_id} maps to {sorted(keys)} in different leagues')
        for _, name, _, team_id in MOVED:
            for league in ('EPL', 'Championship'):
                entry = fotmob[league].get(team_id)
                if entry is not None:
                    self.assertEqual(entry['pipeline_name'], name)

    def test_the_check_catches_a_club_under_two_ids(self):
        """The identity rule itself: a planted second ID for one club fails it."""
        fotmob = {'EPL': {'8654': {'pipeline_name': 'West Ham'}},
                  'Championship': {'8654': {'pipeline_name': 'West Ham'}, '9999': {'pipeline_name': 'West Ham'}}}
        claimed = {}
        for team_id, entry in fotmob['Championship'].items():
            claimed.setdefault(entry['pipeline_name'], set()).add(team_id)
        self.assertEqual(claimed['West Ham'], {'8654', '9999'})

    def test_every_current_odds_api_name_resolves_exactly(self):
        teams = ['Birmingham', 'Blackburn', 'Bolton', 'Bristol City', 'Burnley', 'Cardiff', 'Charlton', 'Derby',
                 'Lincoln', 'Middlesbrough', 'Millwall', 'Norwich', 'Portsmouth', 'Preston', 'QPR',
                 'Sheffield United', 'Sheffield Weds', 'Southampton', 'Stoke', 'Swansea', 'Watford', 'West Brom',
                 'West Ham', 'Wolves', 'Wrexham']
        odds_names = ['Birmingham City', 'Blackburn Rovers', 'Bolton Wanderers', 'Bristol City', 'Burnley',
                      'Cardiff City', 'Charlton Athletic', 'Derby County', 'Lincoln City', 'Middlesbrough', 'Millwall',
                      'Norwich City', 'Portsmouth', 'Preston North End', 'Queens Park Rangers', 'Sheffield United',
                      'Southampton', 'Stoke City', 'Swansea City', 'Watford', 'West Bromwich Albion',
                      'West Ham United', 'Wolverhampton Wanderers', 'Wrexham AFC', 'Sheffield Wednesday']
        model = model_for('Championship', teams)
        for name in odds_names:
            with self.subTest(name=name):
                resolved, score = model.resolve_team(name)
                self.assertEqual(score, 100.0)
                self.assertIn(resolved, teams)
        self.assertEqual(model.resolve_team('Sheffield Wednesday')[0], 'Sheffield Weds')
        self.assertEqual(model.resolve_team('Queens Park Rangers')[0], 'QPR')


class ShortlistSwitchTest(unittest.TestCase):
    def write(self, folder, choice):
        path = Path(folder) / 'championship_config.json'
        path.write_text(json.dumps({'league': 'Championship', 'shortlists': choice}), encoding='utf-8')
        return path

    def test_configured_reads_the_switch(self):
        import league_shortlists as ls
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(ls.configured(self.write(folder, 'excluded')), ['Championship'])
            self.assertEqual(ls.configured(self.write(folder, 'included')), [])
            with self.assertRaises(ValueError):
                ls.configured(self.write(folder, 'maybe'))

    def test_apply_removes_only_excluded_leagues_and_missing_means_none(self):
        import league_shortlists as ls
        frame = pd.DataFrame({'league': ['Premier League', 'Championship', 'La Liga'], 'x': [1, 2, 3]})
        self.assertEqual(ls.apply(frame, {'excluded_leagues': ['Championship']}).league.tolist(),
                         ['Premier League', 'La Liga'])
        self.assertIs(ls.apply(frame, {}), frame)  # a summary without the setting: nothing excluded
        with self.assertRaises(ValueError):
            ls.recorded({'excluded_leagues': 'Championship'})

    def test_v28_entry_removes_the_rows_and_records_the_setting(self):
        import price_edge_cagey_shortlist as v28
        self.assertIn('excluded_leagues', v28.REPLAY_SETTINGS)
        seen = {}

        def capture(predictions, *args):
            seen['leagues'] = predictions.league.tolist()
            return None, None, {'n_fixtures': len(predictions)}
        frame = pd.DataFrame({'league': ['Premier League', 'Championship']})
        original = v28._build_shortlist
        v28._build_shortlist = capture
        try:
            settings = {**v28.DEFAULT_SETTINGS, 'excluded_leagues': ['Championship']}
            _, _, summary = v28.build_shortlist(frame, pd.Timestamp('2026-12-14T08:00:00Z'), settings=settings)
            self.assertEqual(seen['leagues'], ['Premier League'])
            # n_fixtures still counts every forecast fixture, as the forecast CSV does (workflow_checks raw check).
            self.assertEqual(summary, {'n_fixtures': 2, 'excluded_league_fixtures': 1})
            _, _, summary = v28.build_shortlist(frame, pd.Timestamp('2026-12-14T08:00:00Z'),
                                                settings=dict(v28.DEFAULT_SETTINGS))
            self.assertEqual(seen['leagues'], ['Premier League', 'Championship'])  # replay of an older run
            self.assertEqual(summary, {'n_fixtures': 2})
        finally:
            v28._build_shortlist = original

    def test_live_settings_carry_the_configured_switch(self):
        import league_shortlists as ls
        import price_edge_cagey_shortlist as v28
        self.assertEqual(v28.load_settings()['excluded_leagues'], ls.configured())

    def test_the_switch_follows_the_release_over_the_recorded_gate(self):
        # Paul's direct release (14 Dec 2026) overrides the failed gate; the gate's result stays as scored once.
        config = load('championship_config.json')
        self.assertIn(config['shortlists'], ('included', 'excluded'))
        decided = config.get('release') or config.get('result')
        if decided is not None:
            self.assertEqual(config['shortlists'], decided['shortlists'])
        self.assertEqual(config['release']['shortlists'], 'included')
        self.assertEqual(config['result'], {**config['result'], 'passes': False, 'shortlists': 'excluded'})

    def test_included_runs_record_no_excluded_leagues(self):
        import league_shortlists as ls
        import price_edge_cagey_shortlist as v28
        self.assertEqual(ls.configured(), [])
        self.assertEqual(v28.load_settings()['excluded_leagues'], [])


class ExistingLeaguesUnchangedTest(unittest.TestCase):
    """Every pooled fit stays on the eight leagues, so adding the Championship moves no existing forecast."""

    def test_pooled_fits_and_offline_studies_stay_eight_league(self):
        import research_fotmob_v2 as rf
        import research_xg as rx
        self.assertEqual(tuple(load('evaluation_harness_config.json')['leagues']), EIGHT)
        self.assertEqual(rx.LEAGUES, EIGHT)
        self.assertEqual(rf.LEAGUES, EIGHT)
        self.assertEqual(tuple(load('research_c6_live_fits.json')['built_with']['leagues']), EIGHT)
        self.assertEqual(rf.LIVE_LEAGUES, (*EIGHT, 'Championship'))

    def test_live_c6s2_prices_the_championship(self):
        import research_no_loss_live as nl
        from team_research import C6_VERSIONS
        context = {'version': sorted(C6_VERSIONS)[0], 'c6_fit': {'origin': '2026-11-30'}, 'goal_rates': [1.4, 1.1],
                   'margin_distribution': {'0': 1.0}}
        self.assertTrue(nl.is_domestic_v5({'league': 'Championship'}, context))
        self.assertTrue(nl.is_domestic_v5({'league': 'Premier League'}, context))
        self.assertFalse(nl.is_domestic_v5({'league': 'UEFA Champions League'}, context))


class HeadsUpLabelTest(unittest.TestCase):
    def test_play_offs_label_for_the_championship_and_europe_unchanged_elsewhere(self):
        import master_heads_up as hu
        rows = [{'position': i + 1, 'team': t, 'played': 10, 'points': p, 'goal_difference': 0, 'goals_for': 0}
                for i, (t, p) in enumerate([('A', 30), ('B', 28), ('C', 20), ('D', 15), ('E', 14), ('F', 10),
                                            ('G', 2), ('H', 1)])]
        table, stakes = pd.DataFrame(rows), {'last_rounds': 6, 'fighting_within_points': 3}
        plain, _ = hu.table_facts(table, 'D', {'european_places': 2, 'relegation_places': 2}, stakes)
        self.assertEqual(hu.table_text(plain), '4th (13 pts off Europe)')
        self.assertNotIn('upper_label', plain)
        labelled, _ = hu.table_facts(table, 'D', {'european_places': 2, 'relegation_places': 2,
                                                  'upper_label': 'play-offs'}, stakes)
        self.assertEqual(hu.table_text(labelled), '4th (13 pts off play-offs)')
        config = load('master_heads_up_config.json')['stakes']['leagues']['Championship']
        self.assertEqual(config, {'european_places': 6, 'relegation_places': 3, 'upper_label': 'play-offs'})


class GateRuleTest(unittest.TestCase):
    def setUp(self):
        import sys
        sys.path.insert(0, str(REPO / 'scripts'))
        import championship_release_gate as gate
        self.gate = gate
        self.rule = load('championship_config.json')['gate']

    def tearDown(self):
        import sys
        sys.path.remove(str(REPO / 'scripts'))

    def events(self, shift=0.0, n=400):
        import numpy as np
        rng = np.random.default_rng(7)
        p = rng.uniform(0.5, 0.8, n)
        y = (rng.uniform(0, 1, n) < p).astype(int)
        return pd.DataFrame({'fixture_key': [f'm{i}' for i in range(n)], 'line_band': 0, 'y': y,
                             'p_research': np.clip(p + shift, 0.01, 0.99)})

    def test_calibrated_events_pass_and_a_shifted_band_fails(self):
        good = self.gate.check(self.events(), 'p_research', self.rule)
        self.assertTrue(good['slope_in_range'] or abs(good['slope'] - 1) < 0.3)
        bad = self.gate.check(self.events(shift=0.12), 'p_research', self.rule)
        self.assertFalse(bad['bands_pass'])
        self.assertFalse(bad['passes'])

    def test_a_band_under_30_matches_is_not_checked(self):
        bands = self.gate.bands([0.55] * 20, [0] * 20, [f'm{i}' for i in range(20)], self.rule)
        self.assertEqual(len(bands), 1)
        self.assertFalse(bands[0]['checked'])
        self.assertFalse(bands[0]['fails'])

    def test_the_gate_is_recorded_once(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'championship_config.json'
            path.write_text(json.dumps({'league': 'Championship', 'shortlists': 'excluded', 'result': None}),
                            encoding='utf-8')
            result = {'passes': False, 'shortlists': 'excluded',
                      'tiers': {'research': {'passes': False}, 'cagey': {'passes': True}}}
            self.gate.record(result, path)
            self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['result']['cagey_passes'], True)
            with self.assertRaises(SystemExit):
                self.gate.record(result, path)


if __name__ == '__main__':
    unittest.main()
