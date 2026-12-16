"""Evaluation harness: one paired, time-ordered yardstick for every candidate in the plan.

Never selects, stakes or promotes a live pick. Builds on research_backtest.py.

Historical mode replays the football-data.co.uk files for the 8 domestic
leagues. The models are refit every 14 days on earlier matches only, and every
candidate is scored on the same matches:

  C  independent research model (team_form_poisson_v1, research v4's grid; uses no odds). Live research
     v5 (14 Nov 2026) prices domestic leagues with C6 below and keeps C (v4) in shadow
  C2 candidate: C's goal rates with a draw and low-score correction (research_low_score.py;
     uses no odds), fitted walk-forward on C's own forecasts of matches played before the
     fold origin, pooled across leagues (low_score_candidate)
  C3 candidate: C with Understat match xG in the team form (understat_history.py; uses no
     odds). The training history before the fold origin carries each match's Understat xG,
     so the research form uses xG wherever team_research.prepare would live (both sides with
     at least five xG matches in the form). Five big leagues only; elsewhere C3 equals C.
  C5 candidate: C with its home/away split sharpened by a calibration slope (research_sharpen.py;
     uses no odds), fitted walk-forward on C's own forecasts of decided matches played before
     the fold origin, pooled across leagues; the draw is held and C5 equals C until enough
     matches exist (sharpen_candidate)
  C6 candidate: C2's grid with C5's home/away sharpening on top (research_low_score_sharpen.py;
     uses no odds). C2's (rho, delta) are fitted as for C2; the slope is fitted walk-forward
     on C2's own forecasts of decided matches played before the fold origin, pooled across
     leagues; C2's draw is held and C6 equals C2 until enough matches exist
     (low_score_sharpen_candidate). Live as research v5 for domestic leagues, released without
     holdout proof by Paul's decision of 14 Nov 2026; its fits come from c6_walk_forward
  C7 candidate: fitted rate calibration on C0's goal rates (the fold's Dixon-Coles rates, without C's
     last-ten form term): log(home') = a_home + b log(home), log(away') = a_away + b log(away), by Poisson
     likelihood on goals, then C2's (rho, delta) grid refitted on C7's own rates. Both fits walk-forward
     on matches forecast and played before the fold origin, pooled across leagues, C2's half-life;
     C7 equals C0 until enough matches exist (research_rate_calibration.py; rate_calibration_candidate;
     uses no odds). Offline only
  C8 candidate: C7 plus Elo: + c z on the home rate and - c z on the away rate, z the pre-match Elo
     difference / 400 from elo_ratings on the fold's training rows (never later results), c fitted with
     C7's parameters; (rho, delta) refitted on C8's own rates (uses no odds). Offline only
  C9 candidate (docs/plan.md, Phase 2g-4): C8's grid with its home/away split sharpened by a slope fitted
     walk-forward on C8's own forecasts of decided development matches only (played before 1 Jul 2025),
     C8's draw held; from the first fold after development the slope is the development fit
     (rate_calibration_slope_candidate; research_rate_calibration.sharpened_grid; uses no odds). Offline only
  C8P1, C8P3, C8S70, C8S50 and their pairs (RATE_VARIANTS): C8 with both fits refitted on goal rates
     from a fold Dixon-Coles fit with one setting changed, the penalty l2 (1 or 3, against 0.08) or the
     season carry-over (0.7 or 0.5, against 1.0: earlier seasons' weights scaled after each summer gap).
     Computed only when asked (--rate-variants); not registered, so none can be declared (uses no odds)
  M  market reference: margin-free fit to Pinnacle, or to Bet365 on the holdout
  D  cagey tier: M corrected toward narrow margins (production correction)
  D_pow2 cagey candidate (docs/plan.md, Phase 3b-2; CAGEY_CANDIDATES): the power-method market grid with the
     correction refitted on that grid, then the 1X2 set separately from the power quote
     (narrow_margin.one_x_two_target; model cagey-correction-through-2425-power-1x2-v1, a and b as fitted on
     the correction's own training rows, nothing later). Computed only when asked (--cagey-candidates) or
     declared, so a plain run fits and scores exactly what it did before. Declared against D only, under
     rule cagey-events-v1 on the rule's own events (side chosen by D, prices from M, judged against M)
  S1 cagey candidate (docs/plan.md, Phase 3e; CAGEY_CANDIDATES): D_pow2's grid with its goal-margin
     distribution tilted, draw kept, the non-zero mean margin times s (cagey_margin_sharpen.tilt_grid); s is
     the month's walk-forward fit in cagey_margin_sharpen_fits.json (fitted on matches before the month,
     both holdouts excluded). Computed only when asked; offline only, judged on validation by
     scripts/cagey_margin_sharpen_study.py; no holdout declaration exists
  C6F-xG-F1, -F2, -F3 feature candidates (docs/plan.md, Phase 9 step 7; FEATURE_CANDIDATES): C's goal rates
     adjusted by rolling pre-kickoff FotMob team features (research_xg.py; fotmob_features.FotmobFeatures.as_of,
     last 8 league matches finished before the match day): F1 non-penalty xG for and against shrunk towards goals
     form, F2 F1 plus finishing and keeping regression, F3 F1 plus open-play and set-piece xG, big chances and
     touches in the opposition box; priced on C6's own fitted grid, every parameter fitted walk-forward on
     development matches only (before 1 Jul 2025). Where either side's window is stale each equals C6 exactly.
     Computed only when asked (--feature-candidates) or declared, so a plain run fits and scores exactly what it
     did before (uses no odds)
  A  published-grid production proxy (benchmark only; mixes model and market)

Diagnostic references (15 Nov 2026; reporting only, never live; scored wherever C is, locked runs only):

  C0 research baseline: the independent Poisson grid on the fold model's Dixon-Coles goal rates, i.e. C
     without its last-ten form term (team_research.prepare's base_rates; uses no odds)
  DC research baseline: the fold model's own Dixon-Coles score grid (model.score_matrix; uses no odds)
  QPROP, QPOW  quote references, Pinnacle periods only, 1X2 only: the plain Pinnacle 1X2 quote with the
     margin removed proportionally (market_implied.devig_three_way) and by the power method
     (football_value_pipeline_v2_standalone.devig), scored beside M

A locked run also writes diagnostics.json (evaluation_diagnostics.py): these baselines and references on
the common cohort, the information test p ~ M^a * R^b, the pre-declared segment tables for the gap to M
and the flat-stake return at Pinnacle 1X2 prices by odds band.

Periods (configured in evaluation_harness_config.json):

  development    Aug 2022 - Jun 2025, Pinnacle. Build and choose candidates here.
  validation     Jul 2025 - 15 Jan 2026, Pinnacle. Already inspected by earlier
                 diagnostics; the cagey correction is out-of-sample from here.
  holdout        16 Jan - 10 Oct 2026, Eredivisie, Primeira Liga and Super Lig only,
                 Bet365. No earlier benchmark or live report scored these results.
                 LOCKED: scored only for one declared candidate per run, once per
                 candidate; a frozen setup (code, data and config fingerprint) is never
                 scored twice for the same candidate. Recorded in evaluation/holdout_ledger.json.
  retrospective  Every other match from 16 Jan 2026, Bet365. The five big leagues
                 were scored by the earlier benchmark (to 13 Oct 2026) and every
                 league from 11 Oct 2026 by the live performance reports, so these
                 results are diagnostics only, never release evidence.
  forward holdout  Every priced match of the 8 leagues played from 11 Oct 2026 (cfg['forward_holdout'];
                 docs/plan.md, Phase 2g-4), Bet365. Scored only by a declaration that names it
                 (`holdout_period`), once per candidate, recorded in its own ledger
                 (evaluation/forward_holdout_ledger.json); evaluation/holdout_ledger.json never
                 records it. A plain run still labels these matches retrospective. It ends where
                 forward holdout 2 starts.
  forward holdout 2  Every priced match of the 8 leagues kicking off from 2 Dec 2026 (cfg['forward_holdout_2'];
                 Paul, 1 Dec 2026), Bet365. LOCKED like the 16 Jan - 10 Oct holdout: a plain run labels its
                 matches 'holdout', so no locked run trains on, forecasts or scores them. Scored only by a
                 declaration that names it (`holdout_period`), once per candidate, recorded in its own ledger
                 (evaluation/forward_holdout_2_ledger.json).

Pinnacle prices in the files stop on 15 Jan 2026; Bet365 continues for every league.

On matches priced by both bookmakers before the holdout, the harness measures
how far margin-free Bet365 sits from margin-free Pinnacle. On the holdout, a
candidate must beat M by more than that gap before it counts as beating the
market. Pinnacle's average margin is reported so expected-return work can
build synthetic Pinnacle-like prices from Bet365 probabilities.

European mode (--mode european) scores the cached UCL and UEL results, plus the older
backfilled seasons (european_backfill.py; harness only), as results-only test matches
(european_results.py; periods, the European holdout, its own ledger and its 250-fixture
sample minimum in cfg['european'] and benchmark_promotion_rules.json). Each competition's
development starts where its 250-match warm-up ends. Its one candidate so far is CE, the research model as live runs
it for UCL and UEL: walk-forward folds on the competition's own results, no odds and no
domestic results. There are no historical European prices, so there is no market
reference and no market bar. The European holdout (UCL, 21 Jan 2025 - 12 Oct 2026) is
locked like the domestic one: never scored or trained on by a locked run, scored only with
a declaration, once per candidate (evaluation/european_holdout_ledger.json); a frozen setup is never scored
twice for the same candidate.

Live-replay mode replays the frozen forecasts with the report's grading: each
forecast must precede the verified kickoff (performance_tracking.graded_match)
and the latest such forecast stands for its verified match. Scoring is limited
to PR #135's markets at Pinnacle (native Asian handicap, home or away win, Double
Chance 1X or X2) and to offers timestamped within 24 hours before kickoff. Each
such offer is scored for C, M, D and A, but each verified match counts once toward
the sample: its offers are averaged before pairing and week resampling.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

import historical_benchmark as hb
import research_backtest as rb

VERSION = 'evaluation-harness-v2'
CONFIG = Path(__file__).with_name('evaluation_harness_config.json')
LEDGER = Path(__file__).with_name('evaluation') / 'holdout_ledger.json'
CANDIDATES = {
    'C': 'independent research model team_form_poisson_v1 (value shortlist; uses no odds)',
    'C2': "candidate: C with a draw and low-score correction (rho, delta) fitted walk-forward on C's own "
          'earlier forecasts and their scores, pooled across leagues (research_low_score.py; uses no odds)',
    'C3': 'candidate: C with historical Understat match xG in the team form, from matches before the fold '
          'origin only (understat_history.py; five big leagues, C elsewhere; uses no odds)',
    'C5': "candidate: C with its home/away split sharpened by a calibration slope fitted walk-forward on C's "
          'own earlier forecasts of decided matches, draw held, pooled across leagues (research_sharpen.py; '
          'uses no odds)',
    'C6': "candidate: C2's draw and low-score corrected grid with its home/away split sharpened by a slope "
          "fitted walk-forward on C2's own earlier forecasts of decided matches, C2's draw held, pooled across "
          'leagues (research_low_score_sharpen.py; uses no odds)',
    'C7': "candidate: C0's Dixon-Coles goal rates (no form term) through a rate calibration (a_home, a_away, b) "
          "fitted walk-forward by Poisson likelihood on earlier forecasts' goals, on C2's (rho, delta) grid "
          "refitted on C7's own rates, pooled across leagues (research_rate_calibration.py; uses no odds)",
    'C8': 'candidate: C7 plus a fitted Elo term (+c z home, -c z away; z = pre-match Elo difference / 400 from '
          "elo_ratings on the fold's training rows), on C2's (rho, delta) grid refitted on C8's own rates "
          '(research_rate_calibration.py; uses no odds)',
    'C9': "candidate: C8's grid with its home/away split sharpened by a slope fitted walk-forward on C8's own "
          'forecasts of decided development matches only (played before 1 Jul 2025; never a validation, holdout '
          "or later result), C8's draw held, pooled across leagues (research_rate_calibration.sharpened_grid; "
          'uses no odds)',
    'M':'market reference: margin-free fit to the period bookmaker (Pinnacle, Bet365 on the holdout)',
    'D': 'cagey tier: M corrected toward narrow margins (production correction model)',
    'A': 'published-grid production proxy (benchmark only; mixes model and market)',
    'C0': "diagnostic baseline: C without its form term, the independent Poisson grid on the fold model's "
          'Dixon-Coles goal rates (team_research.prepare base_rates; uses no odds)',
    'DC': "diagnostic baseline: the fold model's own Dixon-Coles score grid (model.score_matrix; uses no odds)",
    'QPROP': 'diagnostic quote reference, Pinnacle periods, 1X2 only: the Pinnacle 1X2 quote with the margin '
             'removed proportionally (market_implied.devig_three_way)',
    'QPOW': 'diagnostic quote reference, Pinnacle periods, 1X2 only: the Pinnacle 1X2 quote with the margin '
            'removed by the power method (football_value_pipeline_v2_standalone.devig)',
}
# Cagey candidates (docs/plan.md, Phase 3b-2; Paul's decision of 17 Nov 2026). Kept apart from CANDIDATES and
# computed only when asked (--cagey-candidates, locked runs) or declared, so a plain run writes exactly the
# bytes it did before. A cagey candidate is a market view: it may only be declared against the cagey tier
# (D) under a cagey events rule. Its correction model is the one fitted on its own grid (cagey_candidate_models).
CAGEY_CANDIDATES = {
    'D_pow2': 'cagey candidate: the power-method market grid (fit B on power-de-vigged 1X2, totals and main AH '
              "line) corrected toward narrow margins by the correction refitted on that grid, then the 1X2 set "
              'separately from the power quote with the fitted draw uplift (narrow_margin_models/candidates/'
              'cagey-correction-through-2425-power-1x2-v1; rule power-quote-draw-uplift-v1; offline until declared)',
    'S1': 'cagey candidate: D_pow2 with its goal-margin distribution tilted, the draw kept and the non-zero mean '
          "margin times s, s the month's walk-forward fit (cagey_margin_sharpen.tilt_grid, "
          'cagey_margin_sharpen_fits.json; docs/plan.md, Phase 3e; offline only)',
}
# Research candidates on FotMob features (docs/plan.md, Phase 9 step 7). Kept apart from CANDIDATES and computed only
# when asked (--feature-candidates, locked runs) or declared, so a plain run writes exactly the bytes it did before.
FEATURE_CANDIDATES = {
    'C6F-xG-F1': "candidate: C's goal rates adjusted by rolling pre-kickoff FotMob non-penalty xG minus non-penalty goals, "
                 'for and against (the last 8 league matches finished before the match day, '
                 'fotmob_features.FotmobFeatures.as_of; shrunk n / (n + 4)), coefficients fitted walk-forward by penalised '
                 "Poisson likelihood on development matches only (before 1 Jul 2025), priced on C6's own fitted grid; C6 "
                 "exactly where either side's window is stale (research_xg.py, variant F1; uses no odds)",
    'C6F-xG-F2': 'candidate: C6F-xG-F1 plus finishing regression (xGOT minus xG for) and keeping regression (goals '
                 'conceded minus xGOT faced), same window, shrinkage, fit and grid (research_xg.py, variant F2; uses no odds)',
    'C6F-xG-F3': 'candidate: C6F-xG-F1 plus open-play and set-piece xG, big chances and touches in the opposition box, '
                 'for and against, each centred and scaled on the development fit rows and shrunk towards that centre; '
                 'same window, fit and grid (research_xg.py, variant F3; uses no odds)',
}
# Research no-loss candidates (release-gate-v2.1 declaration of A2 against C6S2, Paul, 15 Dec 2026). Kept apart from
# CANDIDATES and computed only when asked (--no-loss-candidates, locked runs) or declared, so a plain run writes exactly
# the bytes it did before. Each is a grid (AH all log loss) and a frozen no-loss calibration step per AH family and
# C6S2 group that the release gate's no-loss events read (calib rows' `gate_no_loss`, with `gate_margins`). Both read
# C6's walk-forward fits (c6_walk_forward on C's rates), the FotMob export (C6F2xg's xG family, the frozen development
# fit) and frozen parameter files only: no odds.
NO_LOSS_CANDIDATES = {
    'C6S2': "the live domestic research model until 15 Dec 2026 (A2 since), frozen: C6's and C6F2xg's goal rates blended (w 0.8) on C6's grid where "
            'both sides have fresh FotMob features, else C6; AH no-loss calibrated per family and group by its frozen '
            'step (c6s2-v1, no-loss-calibration-shrunk-win-level-v1; evaluation/research_no_loss_model/'
            'c6s2_frozen_parameters.json; research_no_loss_live; uses no odds)',
    'A2': "candidate (released directly on 15 Dec 2026): C6S2's goal rates with the supremacy scaled by k (0.896, the expected total kept; one k for every "
          "league, empirical Bayes found no league difference) on C6's grid, then an unbounded AH no-loss calibration "
          'step (a, b) per family and C6S2 group, both fitted on development only (PR #325, '
          'evaluation/research_calibration_fix/frozen_parameters.json; uses no odds)',
}
A2_PARAMETERS = Path(__file__).with_name('evaluation') / 'research_calibration_fix' / 'frozen_parameters.json'
A2_PARAMETERS_SHA256 = 'e892db9b8a9d15bab487f25f8c3e86db7be9fa3a55cde144dadf98fc75c538bb'
NO_LOSS_AH_FAMILIES = ('ah_plus', 'ah_zero_minus')
# Cagey candidates that are D_pow2's grid with its margins sharpened (cagey_margin_sharpen): same correction model
# and method as D_pow2, then the month's walk-forward parameter applied (margin_sharpened_grid).
MARGIN_SHARPENED = ('S1',)
RATE_CALIBRATION_CANDIDATES = {'C7': False, 'C8': True}  # candidate: whether its calibration has the Elo term
# C8 variants (docs/plan.md, Phase 2g, "Penalty and season carry-over"): C8's calibration and (rho, delta)
# refitted walk-forward on goal rates from a fold Dixon-Coles fit with these settings changed. The penalty
# is DixonColesModel's l2 (cfg['baseline_l2'], 0.08, for every other candidate); the season carry-over
# scales earlier seasons' recency weights after each summer gap (1.0 for every other candidate). Offline
# only and computed only when asked (--rate-variants). None is in CANDIDATES, so none can be declared: a
# variant is registered only if the plan's choice rule names it.
RATE_VARIANTS = {'C8P1': {'l2': 1.}, 'C8P3': {'l2': 3.},
                 'C8S70': {'season_carry_over': .7}, 'C8S50': {'season_carry_over': .5},
                 'C8P1S70': {'l2': 1., 'season_carry_over': .7}, 'C8P1S50': {'l2': 1., 'season_carry_over': .5},
                 'C8P3S70': {'l2': 3., 'season_carry_over': .7}, 'C8P3S50': {'l2': 3., 'season_carry_over': .5}}
SLOPE_FIT_END = 'development_end'  # C9's slope reads only matches played before cfg[SLOPE_FIT_END]
WALK_FORWARD_CANDIDATES = frozenset({'C2', 'C5', 'C6', *RATE_CALIBRATION_CANDIDATES, *RATE_VARIANTS, 'C9',
                                     *FEATURE_CANDIDATES, *NO_LOSS_CANDIDATES})  # fitted on earlier forecasts
FORWARD_RUN = 'scoring_period'  # in memory only: set by forward_run_config for a forward holdout run
# In memory only: the candidates whose calib rows carry their goal-margin distribution (`gate_margins`), for
# release-gate-v2's no-loss events (a --release-gate run or a release-gate-v2 declaration); absent, nothing changes.
GATE_MARGINS = 'release_gate_margins'
FORWARD_HOLDOUTS = ('forward_holdout', 'forward_holdout_2')  # config keys of the forward periods, oldest first
RESEARCH_BASELINES = ('C0', 'DC')  # diagnostics: scored wherever C is; never live and never a declared candidate
# Live comparison baselines (C6S2 everywhere, Paul, 9 Dec 2026; docs/plan.md, Decisions): the live domestic research
# model, frozen, reported beside the declared baseline (which stays C6, here and on every holdout) for future research
# candidates, the planned combined research model included. Never declared (validate_declaration refuses it as
# candidate or baseline); its figures come from the frozen live parameters (research_no_loss_live.parameters(),
# the file the release names) through scripts/research_no_loss_model.comparison_c6s2 (no-loss on the research bet
# menu) and comparison_c6s2_ah (AH lines on C6S2's blended grid), on development and validation rows only.
COMPARISON_BASELINES = {
    'C6S2': "live comparison baseline: C6's and C6F2xg's goal rates blended (w 0.8) on C6's grid where both sides have "
            'fresh FotMob features, else C6, no-loss calibrated per line family (c6s2-v1, '
            'no-loss-calibration-shrunk-win-level-v1; frozen parameters '
            'evaluation/research_no_loss_model/c6s2_frozen_parameters.json); the live domestic research model from '
            '9 to 15 Dec 2026 (A2, built on it, since; research_no_loss_live; uses no odds)',
}
QUOTE_REFERENCES = ('QPROP', 'QPOW')  # diagnostics: 1X2 forecasts only (no score grid), Pinnacle periods only
GAP_CANDIDATES = ('MP', 'MB')  # Pinnacle and Bet365 market fits on the same matches
BOOKS = {
    'pinnacle': {'hda': ('PSH', 'PSD', 'PSA'), 'ou': ('P>2.5', 'P<2.5'), 'ah': ('AHh', 'PAHH', 'PAHA')},
    'bet365': {'hda': ('B365H', 'B365D', 'B365A'), 'ou': ('B365>2.5', 'B365<2.5'), 'ah': ('AHh', 'B365AHH', 'B365AHA')},
}
DECLARATION_FIELDS = ('candidate', 'baseline', 'primary_metric', 'draw_sensitive_lines',
                      'calibration_tolerance', 'declared_by', 'declared_at')
# Everything that can change a score. The setup fingerprint hashes these files,
# the config and every input CSV, so a frozen setup is evaluated once per candidate.
SETUP_FILES = ('evaluation_harness.py', 'research_backtest.py', 'historical_benchmark.py', 'result_dates.py',
               'team_research.py', 'score_probability.py', 'football_value_pipeline_v2_standalone.py', 'market_implied.py',
               'narrow_margin.py', 'price_edge_cagey_shortlist.py', 'ah_close_backtest.py',
               'evaluation_harness_config.json', 'narrow_margin_models/cagey-correction-through-2425-v1.json',
               'research_low_score.py', 'understat_history.py', 'understat_team_aliases.json',
               'research_sharpen.py', 'research_low_score_sharpen.py', 'research_rate_calibration.py',
               'elo_ratings.py', 'narrow_margin_models/candidates/cagey-correction-through-2425-power-1x2-v1.json',
               'cagey_margin_sharpen.py', 'cagey_margin_sharpen_fits.json',
               'research_xg.py', 'fotmob_features.py', 'fotmob_features_config.json', 'release_gate.py',
               'research_fotmob_v2.py', 'fotmob_features_v2_config.json', 'research_no_loss_live.py',
               'research_no_loss_calibration.py', 'evaluation/research_no_loss_model/c6s2_frozen_parameters.json',
               'evaluation/research_calibration_fix/frozen_parameters.json')
CALIBRATION_MIN_BIN = 30  # diagnostics' smallest reported band; the release rule's own minimum is in the config
CAGEY_EVENT_CANDIDATES = ('D', 'M')  # calib rows carry their margin distribution for rule cagey-events-v1
# What decides a declared verdict; a declaration without one is log-loss superiority.
#   log_loss_superiority            the primary gain's interval clear of zero, and calibration
#   calibration                     calibration alone (D against M, 12 Nov 2026); log loss reported
#   calibration_and_point_estimates calibration, and the point estimates against the baseline on the primary
#                                   metric (AH all lines) and on the draw-sensitive lines both not negative;
#                                   intervals reported, not deciding (D_pow2 against D; Paul, 17 Nov 2026)
POINT_ESTIMATES = 'calibration_and_point_estimates'
DECIDING_CRITERIA = ('log_loss_superiority', 'calibration', POINT_ESTIMATES)
PROMOTION_RULES = Path(__file__).with_name('benchmark_promotion_rules.json')


def promotion_minimums(scope='domestic') -> dict:
    """The holdout sample minimum: the domestic release gate, or the European holdout's own minimum
    (european_holdout_review_gates, decided 11 Nov 2026 before any European holdout scoring)."""
    rules = json.loads(PROMOTION_RULES.read_text(encoding='utf-8'))
    gates = rules['promotion_review_gates' if scope == 'domestic' else 'european_holdout_review_gates']
    return {'fixtures': int(gates['minimum_distinct_paired_fixtures']), 'weeks': int(gates['minimum_gameweeks'])}
GROUPS = ('1X2', 'Over 1.5', 'AH all', 'AH draw-sensitive')


# ---------------------------------------------------------------------------
# Periods and market inputs
# ---------------------------------------------------------------------------

def phase(date, league, cfg) -> str:
    """The period of one match. In a forward holdout run (cfg[FORWARD_RUN], set in memory only) the forward
    period is the run's 'holdout' and the spent 16 Jan - 10 Oct holdout is retrospective (training and fits
    only). Outside a forward run, a forward period marked `locked_in_plain_runs` (forward holdout 2) is
    'holdout', so every locked run skips it as it skips the 16 Jan - 10 Oct holdout; every other match is
    labelled exactly as before."""
    date = pd.Timestamp(date)
    forward = cfg.get(FORWARD_RUN)
    if forward is not None and date >= pd.Timestamp(forward['start']):
        return 'holdout' if league in forward['leagues'] else 'retrospective'
    if forward is None and any(date >= pd.Timestamp(p['start']) and league in p['leagues']
                               for p in forward_periods(cfg) if p.get('locked_in_plain_runs')):
        return 'holdout'
    if date >= pd.Timestamp(cfg['holdout_start']):
        untouched = forward is None and league in cfg['holdout_leagues'] \
            and date < pd.Timestamp(cfg['holdout_end_exclusive'])
        return 'holdout' if untouched else 'retrospective'
    return 'validation' if date >= pd.Timestamp(cfg['development_end']) else 'development'


def period_book(date, cfg) -> str:
    return 'bet365' if pd.Timestamp(date) >= pd.Timestamp(cfg['holdout_start']) else 'pinnacle'


def book_prices(row, book):
    """Pre-match prices for one bookmaker, or None when any are missing or invalid."""
    cols = BOOKS[book]
    try:
        hda = tuple(float(row[k]) for k in cols['hda'])
        ou = tuple(float(row[k]) for k in cols['ou'])
        ah = tuple(float(row[k]) for k in cols['ah'])
    except (KeyError, TypeError, ValueError):
        return None
    prices = (*hda, *ou, *ah[1:])
    if not np.isfinite([*prices, ah[0]]).all() or min(prices) <= 1:
        return None
    if not .98 <= sum(1 / p for p in hda) <= 1.2 or not .98 <= sum(1 / p for p in ou) <= 1.2:
        return None
    if abs(ah[0] * 4 - round(ah[0] * 4)) > 1e-8 or not .98 <= sum(1 / p for p in ah[1:]) <= 1.2:
        return None
    return {'hda': hda, 'ou': ou, 'ah': ah}


def market_matrix(prices, method='proportional'):
    """Margin-free score grid fitted to 1X2, totals and the main AH line (fit B). `method` removes the margin
    (market_implied.DEVIG_METHODS); M is the default, proportional. Power and Shin are offline candidates only."""
    import market_implied as mi
    result = mi.fit(mi.targets_from_prices(prices['hda'], prices['ou'], prices['ah'], method=method), include_ah=True)
    if not result.usable:
        raise ValueError('; '.join(result.reasons))
    return rb.matrix_value(result.matrix)


def cagey_matrix(matrix, prices, model, method='proportional'):
    """The cagey correction applied to a market grid: by default the production correction on M. For another
    `method`, `matrix` is that method's grid and `model` must be the correction fitted on it (never the
    production coefficients on a new grid: narrow_margin.require_method). A model with a `one_x_two` block (the
    offline candidate D_pow2) then has its 1X2 set separately (narrow_margin.one_x_two_target)."""
    import market_implied as mi
    import narrow_margin as nm
    nm.require_method(model, method)
    margins, probs = mi.margin_distribution(matrix)
    p_home, p_draw, p_away = mi.devig_three_way(*prices['hda'], method=method)
    inputs = {'p_over_2_5': mi.devig_two_way(*prices['ou'], method=method)[0], 'p_home': p_home, 'p_away': p_away,
              'p_draw': p_draw}
    p2, p3 = nm.corrected_tails(model, nm.margin_tail(margins, probs, 2), nm.margin_tail(margins, probs, 3), inputs)
    corrected = nm.correct_matrix(matrix, p2, p3)
    spec = nm.one_x_two(model)
    if spec is not None:  # offline candidate D_pow2 only: the 1X2 set separately, the corrected grid moved onto it
        corrected = nm.set_one_x_two(corrected, nm.one_x_two_target(spec, p_home, p_draw, p_away))
    return rb.matrix_value(corrected)


def cagey_candidate_models(names) -> dict:
    """name -> (correction model, margin-removal method) for the cagey candidates asked for. Each model is the
    one fitted on its candidate's own grid, read from narrow_margin_models/candidates/ (nothing live loads from
    there); any other pairing is refused (narrow_margin.require_method)."""
    import market_implied as mi
    import narrow_margin as nm
    out = {}
    for name in names:
        if name not in ('D_pow2', *MARGIN_SHARPENED):
            raise ValueError(f'{name!r} is not a registered cagey candidate')
        model = nm.load(nm.ONE_X_TWO_VERSION, nm.CANDIDATE_DIR)
        nm.require_method(model, mi.DEVIG_POWER)
        if nm.one_x_two(model) is None:
            raise ValueError('D_pow2 needs the correction model that carries the 1X2 rule')
        out[name] = (model, mi.DEVIG_POWER)
    return out


def margin_sharpened_grid(name, grid, date, lookup=None):
    """S1: D_pow2's grid with its margin distribution tilted by the walk-forward parameter of `date`'s month
    (cagey_margin_sharpen.parameter_for, fitted on matches before that month). No fit for the month: ValueError,
    so the candidate is left out for that match (a gap), never scored at s = 1."""
    import cagey_margin_sharpen as cms
    if name not in MARGIN_SHARPENED:
        raise ValueError(f'{name!r} is not a margin-sharpened cagey candidate')
    parameter = (lookup or cms.parameter_for)(name, date)
    if parameter is None:
        raise ValueError(f'no {name} fit for {cms.month_key(date)}')
    return cms.tilt_grid(grid, parameter)


def overround(prices) -> float:
    return sum(1 / p for p in prices['hda']) - 1


def synthetic_prices(probabilities, margin):
    """Pinnacle-like decimal prices: margin-free probabilities plus a proportional margin."""
    probabilities = np.asarray(probabilities, dtype=float)
    if margin < 0 or not np.all((probabilities > 0) & (probabilities < 1)):
        raise ValueError('Invalid probabilities or margin')
    return 1 / (probabilities * (1 + margin))


# ---------------------------------------------------------------------------
# Candidates for one match
# ---------------------------------------------------------------------------

def research_inputs(row, train, origin, info):
    """The value model's inputs for one historical match, in team_research.INPUT_SCHEMA.

    The football-data files supply team history only: no ESPN schedules (so no cup
    or European results), no Understat xG and no news, and the history stops at the
    fold origin. The goal rates are the fold's Dixon-Coles fit without BBS statistics.
    """
    from team_research import INPUT_SCHEMA, form_history, utc
    inputs = {'league': None, 'home_team': row.HomeTeam, 'away_team': row.AwayTeam, 'kickoff_utc': None,
              'lambda_home': info['lambda_home'], 'lambda_away': info['lambda_away'],
              'research_history_json': json.dumps(form_history(train, row.HomeTeam, row.AwayTeam, utc(origin)))}
    assert set(inputs) == set(INPUT_SCHEMA)
    return inputs


def research_context(row, train, origin, model):
    """The research model's context for one match (goal rates from team history only, never odds).

    Research v4's rule: C is the independent Poisson grid on these goal rates. Live research v5 keeps
    the same goal rates and prices them on C6's grid (the C6 candidate here)."""
    from team_research import V4_VERSION, prepare, utc
    matrix, info = model.score_matrix(row.HomeTeam, row.AwayTeam)
    return prepare(research_inputs(row, train, origin, info), utc(origin), version=V4_VERSION), matrix, info


def research_matrix(row, train, origin, model):
    """C: the independent research model. Reads team history only, never odds."""
    from team_research import research_grid
    context, matrix, info = research_context(row, train, origin, model)
    return rb.matrix_value(research_grid(context['goal_rates'])), matrix, info


def rate_calibration_inputs(row, context, elo) -> dict:
    """What C7 and C8 read for one match: C0's goal rates (the fold's Dixon-Coles rates, before the form term)
    and the pre-match Elo difference / 400 from ratings fitted on the fold's training rows. No odds."""
    import research_rate_calibration as rrc
    return {'research_base_rates': [float(v) for v in context['base_rates']],
            'elo_z': None if elo is None else rrc.elo_z(elo, row.HomeTeam, row.AwayTeam)}


def low_score_matrix(goal_rates, params):
    """C2: C's goal rates on the draw and low-score corrected grid (research_low_score)."""
    import research_low_score as rls
    return rb.matrix_value(rls.adjusted_grid(goal_rates, params))


def c6_matrix(goal_rates, fit):
    """C6's grid for these goal rates under one window's fit, as the harness scores it (low_score_sharpen_candidate):
    research_backtest.matrix_value of research_low_score_sharpen.grid. Live research v5 prices the same way."""
    import research_low_score_sharpen as c6
    return rb.matrix_value(c6.grid(goal_rates, {'rho': float(fit['rho']), 'delta': float(fit['delta'])},
                                   {'slope': float(fit['slope'])}))


def c6_harness_fits(path=None) -> dict:
    """The harness's C6 fits by fold origin, from the locked, holdout-free fit file scripts/build_research_c6_fits.py
    --basis harness writes with c6_walk_forward (the C6 candidate's own fit). Live v5's fits (c6.FITS) also use the
    holdout period's results and differ by design."""
    import research_low_score_sharpen as c6
    return {w['origin']: w for w in c6.load_fits(path or c6.HARNESS_FITS)['windows']}


def published_proxy(matrix, info, prices, model, cfg):
    """A: production blend of the model grid toward the period bookmaker, then totals anchor."""
    from football_value_pipeline_v2_standalone import devig, reweight_matrix_to_1x2
    profile = cfg['production_v2']
    p = model.one_x_two(matrix)
    market = np.array(devig(list(prices['hda']), cfg['devig_method']), dtype=float)
    target = (1 - profile['market_weight']) * np.array([p[k] for k in ('home', 'draw', 'away')]) + profile['market_weight'] * market
    matrix = reweight_matrix_to_1x2(matrix, target)
    if profile['totals_anchor']:
        over = devig(list(prices['ou']), cfg['devig_method'])[0]
        p = model.one_x_two(matrix)
        matrix, _ = hb.anchor_totals(info['lambda_home'], info['lambda_away'], model.rho,
                                     [p[k] for k in ('home', 'draw', 'away')], float(over), cfg['max_goals'],
                                     tail_bounded=bool(info.get('score_engine_version')))
    return rb.matrix_value(matrix)


def quote_references(prices) -> dict:
    """QPROP and QPOW: the plain 1X2 quote with the margin removed proportionally and by the power method.
    1X2 probabilities only (no score grid), so they are scored on 1X2 alone."""
    import market_implied as mi
    from football_value_pipeline_v2_standalone import devig
    return {'QPROP': [float(v) for v in mi.devig_three_way(*prices['hda'])],
            'QPOW': [float(v) for v in devig(list(prices['hda']), 'power')]}


def score_1x2(identity, forecasts, home_goals, away_goals):
    """1X2 records for forecasts that have no score grid (the quote references), as research_backtest.score_fixture
    scores a grid's 1X2."""
    outcome = 0 if home_goals > away_goals else 1 if home_goals == away_goals else 2
    records = []
    for candidate, probs in forecasts.items():
        probs = np.array(probs, dtype=float)
        records.append({**identity, 'candidate': candidate, 'market': '1X2',
                        'log_loss': float(-np.log(max(probs[outcome], 1e-15))),
                        'brier': float(np.sum((probs - np.eye(3)[outcome]) ** 2))})
    return records


def candidates(row, train, origin, model, cfg, cagey_model, xg_train=None, elo=None, cagey_candidates=None):
    """C, M, D and A for one match (and C3 when `xg_train` is given: the same training rows with
    Understat xG). C's goal rates go out in extra['research_goal_rates'] for C2; C0's goal rates in
    extra['research_base_rates'] and, when `elo` (elo_ratings fitted on `train`) is given, the pre-match Elo
    difference / 400 in extra['elo_z'], for C7 and C8.

    Diagnostics (reporting only): the research baselines C0 and DC wherever C exists; in Pinnacle periods the
    quote references in extra['quote_references']; and extra['fixture'], what the pre-declared segment tables
    need (each team's matches in the fold's training rows, and the Pinnacle 1X2 quote).

    `cagey_candidates` (cagey_candidate_models; none by default) adds each asked-for cagey candidate: its own
    method's market grid from the same prices, corrected by its own model. M and D are unaffected."""
    from team_research import research_grid
    if train.Date.max() >= origin:
        raise ValueError('Training reaches prediction origin')
    if row.HomeTeam not in model.teams or row.AwayTeam not in model.teams:
        return {}, {'all': 'unresolved training team'}, {}
    matrices, gaps, extra = {}, {}, {}
    context, model_grid, info = research_context(row, train, origin, model)
    matrices['C'] = rb.matrix_value(research_grid(context['goal_rates']))
    extra['research_goal_rates'] = [float(v) for v in context['goal_rates']]
    extra.update(rate_calibration_inputs(row, context, elo))
    for name, build in (('C0', lambda: research_grid(context['base_rates'])), ('DC', lambda: model_grid)):
        try:
            matrices[name] = rb.matrix_value(build())
        except (ValueError, TypeError) as exc:
            gaps[name] = str(exc)
    extra['fixture'] = {side + '_training_matches': int(((train.HomeTeam == team) | (train.AwayTeam == team)).sum())
                        for side, team in (('home', row.HomeTeam), ('away', row.AwayTeam))}
    if xg_train is not None:
        if xg_train.Date.max() >= origin:
            raise ValueError('xG training reaches prediction origin')
        if xg_train[['HxG', 'AxG']].notna().any(axis=None):
            xg_context, _, _ = research_context(row, xg_train, origin, model)
            matrices['C3'] = rb.matrix_value(research_grid(xg_context['goal_rates']))
            extra['c3_used_xg'] = 'xg' in xg_context['coverage']
        else:
            matrices['C3'], extra['c3_used_xg'] = matrices['C'], False
    book = period_book(row.Date, cfg)
    prices = book_prices(row, book)
    if prices is None:
        gaps['market'] = book + ' prices missing'
    else:
        extra['market_book'] = book
        if book == 'pinnacle':
            extra['quote_references'] = quote_references(prices)
            extra['fixture']['pinnacle_hda'] = [float(v) for v in prices['hda']]
        try:
            matrices['M'] = market_matrix(prices)
            matrices['D'] = cagey_matrix(matrices['M'], prices, cagey_model)
        except (ValueError, TypeError, KeyError) as exc:
            gaps['M'] = str(exc)
        for name, (candidate_model, method) in (cagey_candidates or {}).items():
            try:
                matrices[name] = cagey_matrix(market_matrix(prices, method), prices, candidate_model, method)
                if name in MARGIN_SHARPENED:
                    matrices[name] = margin_sharpened_grid(name, matrices[name], row.Date)
            except (ValueError, TypeError, KeyError) as exc:
                gaps[name] = str(exc)
        try:
            matrices['A'] = published_proxy(model_grid, info, prices, model, cfg)
        except (ValueError, TypeError, KeyError) as exc:
            gaps['A'] = str(exc)
    # Bet365-vs-Pinnacle gap: both books on the same match, before the holdout only.
    if row.Date < pd.Timestamp(cfg['holdout_start']):
        both = {b: book_prices(row, b) for b in BOOKS}
        if all(both.values()):
            try:
                matrices['MP'], matrices['MB'] = market_matrix(both['pinnacle']), market_matrix(both['bet365'])
                extra['overround'] = {b: overround(p) for b, p in both.items()}
            except (ValueError, TypeError, KeyError) as exc:
                gaps['gap'] = str(exc)
    return matrices, gaps, extra


# ---------------------------------------------------------------------------
# Historical run
# ---------------------------------------------------------------------------

def fold_windows(cfg, end):
    start = pd.Timestamp(cfg['test_start'])
    fixed = [pd.Timestamp(cfg[k]) for k in ('development_end', 'holdout_start', 'holdout_end_exclusive')] + [end]
    if cfg.get(FORWARD_RUN) is not None:  # the forward start is a fold boundary (it is holdout_end_exclusive today)
        fixed.append(pd.Timestamp(cfg[FORWARD_RUN]['start']))
    bounds = sorted({*pd.date_range(start, end, freq=f"{cfg['step_days']}D"), *[b for b in fixed if start < b <= end]})
    return list(zip(bounds, bounds[1:]))


def training_rows(data, league, cfg, include_holdout):
    """Locked runs never train on holdout results, so no diagnostic can carry holdout information."""
    if include_holdout:
        return data
    locked = data.Date.map(lambda d: phase(d, league, cfg) == 'holdout')
    return data.loc[~locked]


def fold_model(train, origin, cfg, **settings):
    """One fold's Dixon-Coles fit as every candidate reads it: the production profile's half-life and shot
    features, cfg['baseline_l2'], no BBS statistics. `settings` are a C8 variant's changes (RATE_VARIANTS)."""
    from football_value_pipeline_v2_standalone import DixonColesModel
    profile = cfg['production_v2']
    return DixonColesModel(**{'half_life_days': profile['half_life_days'], 'l2': cfg['baseline_l2'],
                              'max_goals': cfg['max_goals'], 'shot_features': profile['shot_features'],
                              **settings}).fit(train.copy(), as_of=origin)


def variant_base_rates(league, cache, cfg, include_holdout, name) -> dict:
    """One C8 variant's goal rates for a league: fixture key -> the fold Dixon-Coles goal rates under the
    variant's settings (RATE_VARIANTS), i.e. what C0's rates (prepare's base_rates) are under the default fit.

    The same folds, training rows and matches as evaluate_league: each fold is fitted on the training rows
    before its origin (never a locked holdout result), and a locked run makes no forecast of a holdout
    match. Reads team names, dates and scores only, never a price."""
    from team_research import number
    load_cfg = {**cfg, 'test_end_exclusive': cfg['end_exclusive']}
    data, _, _ = hb.load_history(Path(cache), league, load_cfg)
    end = pd.Timestamp(cfg['end_exclusive'])
    history = training_rows(data, league, cfg, include_holdout)
    rates = {}
    for origin, stop in fold_windows(cfg, end):
        train = history.loc[history.Date < origin]
        test = data.loc[(data.Date >= origin) & (data.Date < stop)]
        if test.empty or len(train) < cfg['min_train']:
            continue
        model = fold_model(train, origin, cfg, **RATE_VARIANTS[name])
        for _, row in test.iterrows():
            if (phase(row.Date, league, cfg) == 'holdout' and not include_holdout) \
                    or row.HomeTeam not in model.teams or row.AwayTeam not in model.teams:
                continue
            _, info = model.score_matrix(row.HomeTeam, row.AwayTeam)
            rates[fixture_key(league, row)] = [number(info['lambda_home']), number(info['lambda_away'])]
    return rates


def fixture_key(league, row) -> str:
    return '|'.join((league, row.Date.date().isoformat(), row.HomeTeam, row.AwayTeam))


def evaluate_league(league, cache, cfg, include_holdout, keep=None, master_rows=None, cagey=()):
    """Locked runs skip every holdout match. A holdout run scores ONLY holdout matches,
    and only the candidates in `keep` (declared candidate, baseline and M).

    `master_rows`, a list in locked runs only, receives each scored match's C, D and M margin distributions,
    its period bookmaker's prices and its result, for the Phase 4 master backtest (--mode master); it changes
    nothing else.

    `cagey` names the cagey candidates (CAGEY_CANDIDATES) to compute beside D; none by default."""
    if master_rows is not None and include_holdout:
        raise ValueError('The master backtest never runs on the holdout')
    from elo_ratings import fit_history
    import narrow_margin as nm
    cagey_model = nm.production_model()
    cagey_candidates = cagey_candidate_models(cagey)
    load_cfg = {**cfg, 'test_end_exclusive': cfg['end_exclusive']}
    data, sources, _ = hb.load_history(Path(cache), league, load_cfg)
    end = pd.Timestamp(cfg['end_exclusive'])
    records, folds, coverage, overrounds, calib, research = [], [], Counter(), [], [], []
    if 'primary_date' in data:  # postponed matches moved to the day they were played (result_dates)
        coverage[league + ':postponed_date_corrected'] += int(data.primary_date.notna().sum())
    # C8's Elo difference (and its variants'): ratings from the fold's training rows only
    with_elo = keep is None or 'C8' in keep or 'C9' in keep or bool(keep & set(RATE_VARIANTS))
    forward = cfg.get(FORWARD_RUN) is not None
    history = training_rows(data, league, cfg, include_holdout)
    xg_history = None
    if keep is None or 'C3' in keep:
        import understat_history as uh
        xg_data, attached = uh.with_xg(history, cache, league)
        coverage.update({f'{league}:understat_xg:{k}': v for k, v in attached.items()})
        xg_history = xg_data
    for origin, stop in fold_windows(cfg, end):
        train = history.loc[history.Date < origin]
        test = data.loc[(data.Date >= origin) & (data.Date < stop)]
        if test.empty:
            continue
        if len(train) < cfg['min_train']:
            coverage[league + ':insufficient_training'] += len(test)
            continue
        model = fold_model(train, origin, cfg)
        folds.append({'league': league, 'origin': origin.date().isoformat(), 'end_exclusive': stop.date().isoformat(),
                      'training_end': train.Date.max().date().isoformat(), 'training_matches': len(train)})
        elo = fit_history(train) if with_elo else None
        for _, row in test.iterrows():
            name = phase(row.Date, league, cfg)
            if forward and name == 'holdout' and book_prices(row, period_book(row.Date, cfg)) is None:
                # The forward holdout scores priced fixtures only (the declared count); an unpriced one still
                # feeds the walk-forward fits of later windows, as any other earlier match does.
                coverage[league + ':forward_unpriced'] += 1
                name = 'forward_unpriced'
            if include_holdout and name != 'holdout' and keep is not None and keep & WALK_FORWARD_CANDIDATES \
                    and row.HomeTeam in model.teams and row.AwayTeam in model.teams:
                # Not scored in a holdout run, but the walk-forward fits (C2, C5, C6, C7, C8) learn from the
                # research model's forecast of it.
                context, _, _ = research_context(row, train, origin, model)
                inputs = rate_calibration_inputs(row, context, elo)
                research.append({'identity': {'league': league, 'phase': name}, 'date': row.Date,
                                 'fixture_key': fixture_key(league, row),
                                 'goal_rates': [float(v) for v in context['goal_rates']],
                                 'base_rates': inputs['research_base_rates'], 'elo_z': inputs['elo_z'],
                                 'home_goals': row.FTHG, 'away_goals': row.FTAG, 'scored': False})
            if include_holdout and name != 'holdout':
                # A holdout run still measures the Bet365-Pinnacle gap on pre-holdout matches.
                both = {b: book_prices(row, b) for b in BOOKS} if row.Date < pd.Timestamp(cfg['holdout_start']) else {}
                if not both or not all(both.values()):
                    coverage[league + ':outside_holdout_run'] += 1
                    continue
                try:
                    matrices = {'MP': market_matrix(both['pinnacle']), 'MB': market_matrix(both['bet365'])}
                except (ValueError, TypeError, KeyError):
                    continue
                identity = {'league': league, 'date': row.Date.date().isoformat(),
                            'week': f'{row.Date.isocalendar().year}-W{row.Date.isocalendar().week:02d}',
                            'fixture_key': '|'.join((league, row.Date.date().isoformat(), row.HomeTeam, row.AwayTeam)),
                            'phase': name, 'market_book': 'both'}
                records.extend(rb.score_fixture(identity, matrices, row.FTHG, row.FTAG))
                overrounds.append({b: overround(p) for b, p in both.items()})
                continue
            if name == 'holdout' and not include_holdout:
                coverage[league + ':locked_holdout'] += 1
                continue
            xg_train = None if xg_history is None else xg_history.loc[xg_history.Date < origin]
            matrices, gaps, extra = candidates(row, train, origin, model, cfg, cagey_model, xg_train, elo,
                                               cagey_candidates)
            if 'c3_used_xg' in extra:
                coverage[f"{league}:C3:{'xg_form' if extra['c3_used_xg'] else 'goals_form'}"] += 1
            quotes = extra.get('quote_references', {})
            if keep is not None:
                matrices = {k: v for k, v in matrices.items() if k in keep}
                quotes = {k: v for k, v in quotes.items() if k in keep}
            date = row.Date
            identity = {'league': league, 'date': date.date().isoformat(),
                        'week': f'{date.isocalendar().year}-W{date.isocalendar().week:02d}',
                        'fixture_key': '|'.join((league, date.date().isoformat(), row.HomeTeam, row.AwayTeam)),
                        'phase': name, 'market_book': extra.get('market_book', '')}
            if 'research_goal_rates' in extra:
                research.append({'identity': identity, 'date': date, 'fixture_key': identity['fixture_key'],
                                 'goal_rates': extra['research_goal_rates'],
                                 'base_rates': extra['research_base_rates'], 'elo_z': extra['elo_z'],
                                 'home_goals': row.FTHG, 'away_goals': row.FTAG, 'scored': True})
            records.extend(rb.score_fixture(identity, matrices, row.FTHG, row.FTAG))
            records.extend(score_1x2(identity, quotes, row.FTHG, row.FTAG))
            outcome = 0 if row.FTHG > row.FTAG else 1 if row.FTHG == row.FTAG else 2
            quote = book_prices(row, extra['market_book']) if extra.get('market_book') else None
            if master_rows is not None and quote is not None and {'C', 'D', 'M'} <= set(matrices):
                master_rows.append(master_inputs(identity, matrices, quote, row))
            for cand, matrix in matrices.items():
                h, a = np.indices(matrix.shape)
                probs = [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())]
                calib.append({'phase': identity['phase'], 'league': league, 'fixture_key': identity['fixture_key'],
                              'candidate': cand, 'probs': probs, 'outcome': outcome,
                              **({'cagey': cagey_inputs(matrix, quote, extra['market_book'], identity['week'],
                                                        row.FTHG - row.FTAG)}
                                 if cand in (*CAGEY_EVENT_CANDIDATES, *CAGEY_CANDIDATES) and quote is not None
                                 else {}),
                              # Diagnostics: C's row carries what the segment tables need for this fixture.
                              **({'fixture': {'date': identity['date'], 'week': identity['week'], **extra['fixture']}}
                                 if cand == 'C' else {}),
                              **gate_margins(cfg, cand, matrix)})
            for cand, probs in quotes.items():
                calib.append({'phase': identity['phase'], 'league': league, 'fixture_key': identity['fixture_key'],
                              'candidate': cand, 'probs': probs, 'outcome': outcome})
            if 'overround' in extra:
                overrounds.append(extra['overround'])
            for key, reason in gaps.items():
                coverage[f'{league}:{key}:{reason}'] += 1
            for key in (*matrices, *quotes):
                coverage[f'{league}:{key}:available'] += 1
    return records, folds, coverage, overrounds, sources, calib, research


def low_score_candidate(research, cfg, end, keep=None):
    """C2 for every scored match: C's goal rates on the corrected grid, walk-forward.

    For each fold window, (rho, delta) is fitted on C's forecasts of the matches played
    before the window opens, pooled across leagues (research_low_score.fit), and applied
    to the scored matches inside it. A locked run never computes C for a holdout match,
    so no holdout result can reach the fit. Reads C's goal rates and final scores only.
    """
    import research_low_score as rls
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and 'C2' not in keep) or not research:
        return records, calib, coverage, fits
    research = sorted(research, key=lambda r: r['date'])
    dates = pd.DatetimeIndex([r['date'] for r in research])
    rates = np.array([r['goal_rates'] for r in research], dtype=float)
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], dtype=float)
    half_life = cfg['production_v2']['half_life_days']
    for origin, stop in fold_windows(cfg, end):
        inside = [i for i in np.flatnonzero((dates >= origin) & (dates < stop)) if research[i]['scored']]
        if not inside:
            continue
        past = np.asarray(dates < origin)
        params = rls.fit(rates[past], goals[past, 0], goals[past, 1],
                         (origin - dates[past]).total_seconds().to_numpy() / 86400, half_life)
        fits.append({'origin': origin.date().isoformat(), 'end_exclusive': stop.date().isoformat(),
                     'scored_matches': len(inside), **params})
        for i in inside:
            r = research[i]
            try:
                matrix = low_score_matrix(r['goal_rates'], params)
            except ValueError as exc:
                coverage[f"{r['identity']['league']}:C2:{exc}"] += 1
                continue
            coverage[f"{r['identity']['league']}:C2:available"] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {'C2': matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': r['identity']['phase'], 'league': r['identity']['league'],
                          'fixture_key': r['identity']['fixture_key'], 'candidate': 'C2',
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': 0 if hg > ag else 1 if hg == ag else 2, **gate_margins(cfg, 'C2', matrix)})
    return records, calib, coverage, fits


def sharpen_candidate(research, cfg, end, keep=None):
    """C5 for every scored match: C's grid moved onto its sharpened 1X2, walk-forward.

    For each fold window the slope is fitted on C's forecasts of the decided matches
    played before the window opens, pooled across leagues (research_sharpen.fit), and
    applied to the scored matches inside it. C's forecasts are rebuilt from the goal
    rates C used (team_research.research_grid), so the fit reads C's own forecasts and
    the final scores only. A locked run never computes C for a holdout match, so no
    holdout result can reach the fit.
    """
    import research_sharpen as rs
    from team_research import research_grid
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and 'C5' not in keep) or not research:
        return records, calib, coverage, fits
    research = sorted(research, key=lambda r: r['date'])
    dates = pd.DatetimeIndex([r['date'] for r in research])
    probs = np.array([rs.one_x_two(research_grid(r['goal_rates'])) for r in research], dtype=float)
    outcomes = np.array([0 if r['home_goals'] > r['away_goals'] else 1 if r['home_goals'] == r['away_goals'] else 2
                         for r in research])
    half_life = cfg['production_v2']['half_life_days']
    for origin, stop in fold_windows(cfg, end):
        inside = [i for i in np.flatnonzero((dates >= origin) & (dates < stop)) if research[i]['scored']]
        if not inside:
            continue
        past = np.asarray(dates < origin)
        params = rs.fit(probs[past], outcomes[past], (origin - dates[past]).total_seconds().to_numpy() / 86400,
                        half_life)
        fits.append({'origin': origin.date().isoformat(), 'end_exclusive': stop.date().isoformat(),
                     'scored_matches': len(inside), **params})
        for i in inside:
            r = research[i]
            try:
                matrix = rb.matrix_value(rs.sharpened_grid(r['goal_rates'], params))
            except ValueError as exc:
                coverage[f"{r['identity']['league']}:C5:{exc}"] += 1
                continue
            coverage[f"{r['identity']['league']}:C5:available"] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {'C5': matrix}, hg, ag))
            calib.append({'phase': r['identity']['phase'], 'league': r['identity']['league'],
                          'fixture_key': r['identity']['fixture_key'], 'candidate': 'C5',
                          'probs': [float(v) for v in rs.one_x_two(matrix)], 'outcome': int(outcomes[i]),
                          **gate_margins(cfg, 'C5', matrix)})
    return records, calib, coverage, fits


def c6_walk_forward(research, cfg, end, every_window=False):
    """C6's walk-forward fits: one (rho, delta) and one slope per fold window, as the C6 candidate uses them.

    Returns (research sorted by date, each row's (rho, delta), windows). Each window is a dict with its
    `origin`, `stop`, `low_score` (research_low_score.fit on C's forecasts before the origin), `slope`
    (research_sharpen.fit on C2's forecasts of the decided matches before the origin) and `scored`
    (indices of the scored rows inside it). The candidate fits only windows holding research rows (low
    score) or scored rows (slope); `every_window` fits every window, for the fit files
    (scripts/build_research_c6_fits.py). A fit reads only rows played before its origin, so the fit at an
    origin is the same whatever `end` is and whether or not the window holds a match.
    """
    import research_low_score as rls
    import research_low_score_sharpen as c6
    research = sorted(research, key=lambda r: r['date'])
    dates = pd.DatetimeIndex([r['date'] for r in research])
    rates = np.array([r['goal_rates'] for r in research], dtype=float).reshape(-1, 2)
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], dtype=float).reshape(-1, 2)
    outcomes = np.where(goals[:, 0] > goals[:, 1], 0, np.where(goals[:, 0] == goals[:, 1], 1, 2))
    half_life = cfg['production_v2']['half_life_days']
    low = [None] * len(research)
    c2_probs = np.full((len(research), 3), np.nan)  # NaN: C2 made no forecast (invalid grid); left out of the fit
    windows = []
    for origin, stop in fold_windows(cfg, end):
        inside = np.flatnonzero((dates >= origin) & (dates < stop))
        window = {'origin': origin, 'stop': stop, 'low_score': None, 'slope': None,
                  'scored': [i for i in inside if research[i]['scored']]}
        windows.append(window)
        if not len(inside) and not every_window:
            continue
        past = np.asarray(dates < origin)
        params = rls.fit(rates[past], goals[past, 0], goals[past, 1],
                         (origin - dates[past]).total_seconds().to_numpy() / 86400, half_life)
        window['low_score'] = params
        for i in inside:
            low[i] = params
            try:
                c2_probs[i] = c6.c2_one_x_two(rates[i], params)
            except ValueError:
                pass
    for window in windows:
        if not window['scored'] and not every_window:
            continue
        origin = window['origin']
        past = np.asarray(dates < origin) & np.isfinite(c2_probs).all(axis=1)
        window['slope'] = c6.fit_slope(c2_probs[past], outcomes[past],
                                       (origin - dates[past]).total_seconds().to_numpy() / 86400, half_life)
    return research, low, windows


def low_score_sharpen_candidate(research, cfg, end, keep=None, matrices=None):
    """C6 for every scored match: C2's grid moved onto its sharpened 1X2, walk-forward.

    First C2 is rebuilt for every match C forecast, scored or not: (rho, delta) for the
    window holding the match, fitted on C's forecasts of matches before that window opens
    (research_low_score.fit, exactly as low_score_candidate), so each match carries the
    forecast C2 made of it. Then, for each window, the slope is fitted on C2's forecasts of
    the decided matches played before the window opens, pooled across leagues
    (research_sharpen.fit), and applied to C2's grid of the scored matches inside it. A
    neutral slope gives C2 exactly. A locked run never computes C for a holdout match, so
    no holdout result can reach either fit. Reads C's goal rates and final scores only.

    `matrices`, a dict, receives each scored match's C6 grid by fixture key (the master backtest's C6 research
    view); it changes nothing else.
    """
    import research_low_score_sharpen as c6
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and 'C6' not in keep) or not research:
        return records, calib, coverage, fits
    research, low, windows = c6_walk_forward(research, cfg, end)
    outcomes = np.array([0 if r['home_goals'] > r['away_goals'] else 1 if r['home_goals'] == r['away_goals'] else 2
                         for r in research])
    for window in windows:
        inside = window['scored']
        if not inside:
            continue
        params, low_score = window['slope'], window['low_score']
        fits.append({'origin': window['origin'].date().isoformat(), 'end_exclusive': window['stop'].date().isoformat(),
                     'scored_matches': len(inside), **params,
                     'low_score': {k: low_score.get(k) for k in ('rho', 'delta', 'status')}})
        for i in inside:
            r = research[i]
            try:
                matrix = rb.matrix_value(c6.grid(r['goal_rates'], low[i], params))
            except ValueError as exc:
                coverage[f"{r['identity']['league']}:C6:{exc}"] += 1
                continue
            coverage[f"{r['identity']['league']}:C6:available"] += 1
            if matrices is not None:
                matrices[r['identity']['fixture_key']] = matrix
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {'C6': matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': r['identity']['phase'], 'league': r['identity']['league'],
                          'fixture_key': r['identity']['fixture_key'], 'candidate': 'C6',
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': int(outcomes[i]), **gate_margins(cfg, 'C6', matrix)})
    return records, calib, coverage, fits


def rate_calibration_walk_forward(research, cfg, end, elo, every_window=False):
    """C7's (`elo` False) or C8's (`elo` True) walk-forward fits: one rate calibration and one (rho, delta) per
    fold window.

    Returns (research sorted by date, each row's calibrated goal rates, windows). For each window the
    calibration (research_rate_calibration.fit) is fitted on C0's goal rates, and for C8 the Elo
    differences, of the matches forecast and played before the origin, and gives every match inside the
    window its calibrated rates: the candidate's forecast of it, scored or not. (rho, delta)
    (research_low_score.fit, C2's fit) is fitted on the candidate's own calibrated rates of the matches
    before the origin, each as it was forecast (under the calibration of the window it was played in).
    Rates are NaN where the candidate made no forecast (C8 without an Elo difference); such rows feed
    neither fit. Each window is a dict with its `origin`, `stop`, `calibration`, `low_score` and `scored`
    (indices of the scored rows inside it). Windows without research rows are fitted only with
    `every_window`. A fit reads only rows played before its origin, so it is the same whatever `end` is.
    """
    import research_low_score as rls
    import research_rate_calibration as rrc
    research = sorted(research, key=lambda r: r['date'])
    dates = pd.DatetimeIndex([r['date'] for r in research])
    base = np.array([r['base_rates'] for r in research], dtype=float).reshape(-1, 2)
    z = np.array([np.nan if r.get('elo_z') is None else r['elo_z'] for r in research], dtype=float)
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], dtype=float).reshape(-1, 2)
    usable = np.isfinite(base).all(axis=1) & (base > 0).all(axis=1)
    if elo:
        usable &= np.isfinite(z)
    half_life = cfg['production_v2']['half_life_days']
    rates = np.full((len(research), 2), np.nan)
    windows = []
    for origin, stop in fold_windows(cfg, end):
        inside = np.flatnonzero((dates >= origin) & (dates < stop))
        window = {'origin': origin, 'stop': stop, 'calibration': None, 'low_score': None,
                  'scored': [i for i in inside if research[i]['scored']]}
        windows.append(window)
        if not len(inside) and not every_window:
            continue
        earlier = np.asarray(dates < origin)
        age = lambda mask: (origin - dates[mask]).total_seconds().to_numpy() / 86400
        past = earlier & usable
        window['calibration'] = rrc.fit(base[past], goals[past, 0], goals[past, 1], age(past), half_life,
                                        z[past] if elo else None)
        forecast = earlier & np.isfinite(rates).all(axis=1)
        window['low_score'] = rls.fit(rates[forecast], goals[forecast, 0], goals[forecast, 1], age(forecast),
                                      half_life)
        for i in inside:
            try:
                rates[i] = rrc.calibrated_rates(base[i], window['calibration'], z[i] if elo else None)
            except ValueError:
                pass
    return research, rates, windows


def with_variant_rates(research, rates, name) -> list:
    """The research rows as one C8 variant reads them: `base_rates` are the variant's goal rates
    (variant_base_rates, by fixture key) instead of C0's. Everything else, the Elo difference included, is
    C8's own input. Every row must have the variant's rates: the two are built from the same folds."""
    missing = [r['fixture_key'] for r in research if r['fixture_key'] not in rates]
    if missing:
        raise ValueError(f'{name}: no goal rates for {len(missing)} research rows, first {missing[0]}')
    return [{**r, 'base_rates': rates[r['fixture_key']]} for r in research]


def expected_goals(matrix) -> list:
    """Home and away expected goals of a score grid (rows: home goals)."""
    goals = np.arange(matrix.shape[0])
    return [float(matrix.sum(axis=1) @ goals), float(matrix.sum(axis=0) @ goals)]


def rate_calibration_candidate(research, cfg, end, name, keep=None):
    """C7 or C8 (`name`) for every scored match: C0's goal rates through the walk-forward rate calibration, on
    C2's grid with (rho, delta) refitted on the candidate's own rates (rate_calibration_walk_forward). A C8
    variant (`name` in RATE_VARIANTS) is C8's procedure on the rows with_variant_rates gives it.

    Before enough earlier forecasts exist both fits are neutral and the candidate is C0 exactly. A locked
    run never computes a research forecast for a holdout match, so no holdout result can reach either
    fit. Reads C0's goal rates, the Elo difference (C8) and final scores only: no odds and no form term.
    """
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and name not in keep) or not research:
        return records, calib, coverage, fits
    research, rates, windows = rate_calibration_walk_forward(
        research, cfg, end, name in RATE_VARIANTS or RATE_CALIBRATION_CANDIDATES[name])
    for window in windows:
        inside = window['scored']
        if not inside:
            continue
        low_score = window['low_score']
        fits.append({'origin': window['origin'].date().isoformat(), 'end_exclusive': window['stop'].date().isoformat(),
                     'scored_matches': len(inside), **window['calibration'],
                     'low_score': {k: low_score.get(k) for k in ('rho', 'delta', 'status', 'matches')}})
        for i in inside:
            r = research[i]
            try:
                if not np.isfinite(rates[i]).all():
                    raise ValueError('no calibrated goal rates')
                matrix = low_score_matrix(rates[i], low_score)
            except ValueError as exc:
                coverage[f"{r['identity']['league']}:{name}:{exc}"] += 1
                continue
            coverage[f"{r['identity']['league']}:{name}:available"] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {name: matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': r['identity']['phase'], 'league': r['identity']['league'],
                          'fixture_key': r['identity']['fixture_key'], 'candidate': name,
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': 0 if hg > ag else 1 if hg == ag else 2,
                          # Reporting only (rate_goals_frame): the grid's expected goals beside the score.
                          'goals': {'expected': expected_goals(matrix), 'actual': [float(hg), float(ag)]},
                          **gate_margins(cfg, name, matrix)})
    return records, calib, coverage, fits


def rate_calibration_slope_walk_forward(research, cfg, end, every_window=False):
    """C9's walk-forward fits: C8's (rate_calibration_walk_forward with the Elo term), then one slope per window.

    Returns (research sorted by date, C8's calibrated rates per row, windows); each window also carries its
    `slope` (research_sharpen.fit on C8's forecasts of the decided matches played before the origin and before
    cfg[SLOPE_FIT_END], with `slope_rows_last_date`). C8's forecast of a row is its window's calibrated rates on
    its window's (rho, delta) grid, as C8 scores it (low_score_matrix); a row C8 did not forecast feeds no fit.
    Windows without scored rows get a slope only with `every_window`."""
    import research_sharpen as rs
    research, rates, windows = rate_calibration_walk_forward(research, cfg, end, True, every_window)
    dates = pd.DatetimeIndex([r['date'] for r in research])
    goals = np.array([(r['home_goals'], r['away_goals']) for r in research], dtype=float).reshape(-1, 2)
    outcomes = np.where(goals[:, 0] > goals[:, 1], 0, np.where(goals[:, 0] == goals[:, 1], 1, 2))
    c8_probs = np.full((len(research), 3), np.nan)  # NaN: C8 made no forecast; left out of the slope fit
    for window in windows:
        if window['low_score'] is None:
            continue
        for i in np.flatnonzero((dates >= window['origin']) & (dates < window['stop'])):
            if np.isfinite(rates[i]).all():
                try:
                    c8_probs[i] = rs.one_x_two(low_score_matrix(rates[i], window['low_score']))
                except ValueError:
                    pass
    development = np.asarray(dates < pd.Timestamp(cfg[SLOPE_FIT_END])) & np.isfinite(c8_probs).all(axis=1)
    half_life = cfg['production_v2']['half_life_days']
    for window in windows:
        window['slope'] = None
        if not window['scored'] and not every_window:
            continue
        origin = window['origin']
        past = np.asarray(dates < origin) & development
        window['slope'] = {**rs.fit(c8_probs[past], outcomes[past],
                                    (origin - dates[past]).total_seconds().to_numpy() / 86400, half_life),
                           'slope_rows_last_date': dates[past].max().date().isoformat() if past.any() else None}
    return research, rates, windows


def rate_calibration_slope_candidate(research, cfg, end, keep=None):
    """C9 for every scored match: C8's grid moved onto its sharpened 1X2 (draw held), walk-forward.

    C8's fits are exactly C8's (rate_calibration_walk_forward with the Elo term), so every match C8 forecast
    carries the grid C8 made of it: its window's calibrated rates on its window's (rho, delta). For each
    window the slope (research_sharpen.fit, C6's slope fit) is fitted on C8's forecasts of the decided matches
    played before the origin AND before cfg[SLOPE_FIT_END] (1 Jul 2025): development only, never a validation,
    holdout or later result, whatever the run. The fit's recency weights are relative, so from the first window
    after development the slope is the one fitted on every development forecast. A neutral slope (warm-up)
    gives C8 exactly. Reads C0's goal rates, the Elo difference and final scores only: no odds.
    """
    import research_rate_calibration as rrc
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and 'C9' not in keep) or not research:
        return records, calib, coverage, fits
    research, rates, windows = rate_calibration_slope_walk_forward(research, cfg, end)
    outcomes = np.array([0 if r['home_goals'] > r['away_goals'] else 1 if r['home_goals'] == r['away_goals'] else 2
                         for r in research])
    for window in windows:
        inside = window['scored']
        if not inside:
            continue
        origin, low_score, slope = window['origin'], window['low_score'], window['slope']
        fits.append({'origin': origin.date().isoformat(), 'end_exclusive': window['stop'].date().isoformat(),
                     'scored_matches': len(inside), **slope, 'calibration': window['calibration'],
                     'low_score': {k: low_score.get(k) for k in ('rho', 'delta', 'status', 'matches')}})
        for i in inside:
            r = research[i]
            try:
                if not np.isfinite(rates[i]).all():
                    raise ValueError('no calibrated goal rates')
                matrix = rb.matrix_value(rrc.sharpened_grid(rates[i], low_score, float(slope['slope'])))
            except ValueError as exc:
                coverage[f"{r['identity']['league']}:C9:{exc}"] += 1
                continue
            coverage[f"{r['identity']['league']}:C9:available"] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {'C9': matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': r['identity']['phase'], 'league': r['identity']['league'],
                          'fixture_key': r['identity']['fixture_key'], 'candidate': 'C9',
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': int(outcomes[i]), **gate_margins(cfg, 'C9', matrix)})
    return records, calib, coverage, fits


def fotmob_feature_builder(cfg, cache, end, include_holdout, store=None):
    """C6F-xG's feature source for one run: fotmob_features over the FotMob compact export (cache/fotmob), checked
    against the training history the harness itself trains on (historical_benchmark.load_history, every league).

    The store keeps only matches kicking off before the run end, and a locked run (no holdout scored) drops every
    stored match of a holdout period (phase 'holdout'), so no locked run's features read a holdout result; a window
    reaching one is stale and the match is C6. The history is the run's full fixture list (dates and teams only),
    so a stale window is never refilled from older matches. `store` replaces the export (tests, placebo)."""
    import fotmob_features as ff
    import research_xg as rx
    stop = rx.cutoff(end)
    store = store if store is not None else ff.load_export(Path(cache) / 'fotmob')
    store = rx.feature_store(store, lambda m: m.kickoff < stop and (
        include_holdout or phase(m.kickoff.date(), m.league_key, cfg) != 'holdout'))
    load_cfg = {**cfg, 'test_end_exclusive': pd.Timestamp(end).date().isoformat()}
    histories = {}

    def history(league):
        if league not in histories:
            data, _, _ = hb.load_history(Path(cache), league, load_cfg)
            histories[league] = data.loc[data.Date < pd.Timestamp(end), ['Date', 'HomeTeam', 'AwayTeam']]
        return histories[league]
    return rx.builder_for(store, history)


def fotmob_xg_candidate(research, cfg, end, cache, include_holdout, variant, keep=None, builder=None, name=None,
                        values=None):
    """C6F-xG's `variant` (research_xg.VARIANTS) for every scored match: C's goal rates adjusted by FotMob form,
    on C6's own fitted grid.

    C6's fits are exactly C6's (c6_walk_forward on C's rates), so a match without fresh FotMob windows for both
    sides gets C6's grid exactly. The four xG coefficients (research_xg.walk_forward) are fitted on C's rates and
    the final scores of matches played before the fold origin and before cfg[research_xg.FIT_END] (1 Jul 2025):
    development only, whatever the run. Features come from matches finished before the match day
    (research_xg.cutoff). Reads C's goal rates, final scores and FotMob post-match statistics only: no odds.
    `builder` replaces the run's feature source (fotmob_feature_builder) and `name` the candidate's label (a placebo
    study scores another store under another name); `values`, one research_xg.match_values_both value per research row
    in date order, replaces the builder (a study scoring several variants on the same values)."""
    import research_low_score_sharpen as c6
    import research_xg as rx
    name = name or rx.candidate_name(variant)
    records, calib, coverage, fits = [], [], Counter(), []
    if (keep is not None and rx.candidate_name(variant) not in keep and name not in keep) or not research:
        return records, calib, coverage, fits
    research, low, windows = c6_walk_forward(research, cfg, end)
    if values is None:
        builder = builder or fotmob_feature_builder(cfg, cache, end, include_holdout)
        values = rx.research_values(research, builder)
    elif len(values) != len(research):
        raise ValueError('One feature value per research row')
    features = rx.variant_features(values, variant)
    adjusted, fits = rx.walk_forward(research, features, variant, fold_windows(cfg, end), pd.Timestamp(cfg[rx.FIT_END]))
    outcomes = np.array([0 if r['home_goals'] > r['away_goals'] else 1 if r['home_goals'] == r['away_goals'] else 2
                         for r in research])
    for window in windows:
        for i in window['scored']:
            r = research[i]
            league = r['identity']['league']
            coverage[f"{league}:{name}:{'fotmob_features' if features[i] is not None else 'stale_equals_C6'}"] += 1
            try:
                matrix = rb.matrix_value(c6.grid(adjusted[i], low[i], window['slope']))
            except ValueError as exc:
                coverage[f'{league}:{name}:{exc}'] += 1
                continue
            coverage[f'{league}:{name}:available'] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], {name: matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': r['identity']['phase'], 'league': league,
                          'fixture_key': r['identity']['fixture_key'], 'candidate': name,
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': int(outcomes[i]), **gate_margins(cfg, name, matrix)})
    return records, calib, coverage, fits


def no_loss_parameters() -> dict:
    """The frozen parameters NO_LOSS_CANDIDATES read: C6S2's released file (research_no_loss_live.parameters, sha256
    checked) and A2's (PR #325, sha256 checked here)."""
    import research_no_loss_live as nll
    raw = A2_PARAMETERS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != A2_PARAMETERS_SHA256:
        raise ValueError(f'{A2_PARAMETERS} is not the file PR #325 froze (sha256)')
    return {'c6s2': nll.parameters(), 'a2': json.loads(raw)['A2']}


def no_loss_features(cfg, cache, end, include_holdout, research):
    """C6F2xg's xG-family features per research row (research_fotmob_v2, as the live C6S2 builds them), from the
    run's FotMob source (fotmob_feature_builder: a locked run reads no domestic holdout match) without any stored match
    of the European holdout (scripts/fotmob_phase10_candidates.locked_european)."""
    import fotmob_features as ff
    import research_fotmob_v2 as rf
    import research_xg as rx
    base = fotmob_feature_builder(cfg, cache, end, include_holdout)
    e = cfg['european']
    start, stop = pd.Timestamp(e['holdout_start']).date(), pd.Timestamp(e['holdout_end_exclusive']).date()
    store = rx.feature_store(base.store, lambda m: not (m.league_key in e['holdout_competitions']
                                                         and start <= m.kickoff.date() < stop))
    locked = ff.FotmobFeatures(store, base._histories, base.config, [], base.aliases)
    s = rf.spec(['xg'])
    return rf.candidate_features(rf.research_values(research, ff.FotmobFeaturesV2(locked), store), s), s


def no_loss_candidates(research, cfg, end, cache, include_holdout, names, features=None):
    """C6S2 and A2 (NO_LOSS_CANDIDATES) for every scored match: C6's walk-forward grid on C6S2's blended rates (A2:
    the supremacy scaled by its frozen k first), scored on every market as any grid, and on calib rows (for the
    release gate's no-loss events) the frozen AH no-loss calibration step of the match's C6S2 group. A match whose
    sides are not both fresh is C6's grid with the fallback group's step; a scaled grid outside the low-score
    correction's range is C6S2's own grid (PR #325's rule). `features`, (per-row features, spec), replaces the
    run's FotMob source (tests)."""
    import research_fotmob_v2 as rf
    import research_low_score_sharpen as c6
    import research_no_loss_live as nll
    records, calib, coverage, fits = [], [], Counter(), []
    names = [n for n in NO_LOSS_CANDIDATES if n in names]
    if not names or not research:
        return records, calib, coverage, fits
    params = no_loss_parameters()
    live = params['c6s2'][nll.LIVE]
    w, fit = float(live['w']), params['c6s2']['C6F2xg_fit']
    scales = {k: tuple(v) for k, v in fit['scales'].items()}
    research, low, windows = c6_walk_forward(research, cfg, end)
    values, s = features if features is not None else no_loss_features(cfg, cache, end, include_holdout, research)
    if len(values) != len(research):
        raise ValueError('One feature value per research row')
    outcomes = np.array([0 if r['home_goals'] > r['away_goals'] else 1 if r['home_goals'] == r['away_goals'] else 2
                         for r in research])
    wanted = set(cfg.get(GATE_MARGINS) or ())
    for window in windows:
        for i in window['scored']:
            r = research[i]
            league = r['identity']['league']
            rates = [float(x) for x in r['goal_rates']]
            fresh = values[i] is not None
            if fresh:
                xg = rf.adjusted_rates(np.asarray(rates, float), fit, rf.vectors(values[i], s, scales), s)
                rates = [(1 - w) * a + w * float(b) for a, b in zip(rates, xg)]
            group = 'blend' if fresh else 'c6_fallback'
            try:
                own = rb.matrix_value(c6.grid(rates, low[i], window['slope']))
            except ValueError as exc:
                coverage[f'{league}:C6S2:{exc}'] += 1
                continue
            matrices, steps = {}, {}
            for name in names:
                matrix = own
                if name == 'A2':
                    k = float(params['a2']['scales']['leagues'][league]['k'])
                    total, diff = rates[0] + rates[1], rates[0] - rates[1]
                    scaled = [max(total / 2 + k * diff / 2, 0.02), max(total / 2 - k * diff / 2, 0.02)]
                    try:
                        matrix = rb.matrix_value(c6.grid(scaled, low[i], window['slope']))
                    except ValueError:
                        coverage[f'{league}:A2:scaled_grid_invalid_c6s2_grid'] += 1
                    steps[name] = {f: [float(params['a2']['steps'][f'{group}|{f}'][x]) for x in ('a', 'b')]
                                   for f in NO_LOSS_AH_FAMILIES}
                else:
                    steps[name] = {f: [float(live['groups'][group][f][x]) for x in ('a', 'b')]
                                   for f in NO_LOSS_AH_FAMILIES}
                matrices[name] = matrix
                coverage[f'{league}:{name}:{group}'] += 1
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(r['identity'], matrices, hg, ag))
            for name, matrix in matrices.items():
                h, a = np.indices(matrix.shape)
                calib.append({'phase': r['identity']['phase'], 'league': league,
                              'fixture_key': r['identity']['fixture_key'], 'candidate': name,
                              'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()),
                                        float(matrix[h < a].sum())],
                              'outcome': int(outcomes[i]), **gate_margins(cfg, name, matrix),
                              **({'gate_no_loss': steps[name]} if name in wanted else {})})
    fits.append({'c6s2_parameters_sha256': nll.PARAMETERS_SHA256, 'a2_parameters_sha256': A2_PARAMETERS_SHA256,
                 'w': w, 'a2_k': {lg: v['k'] for lg, v in sorted(params['a2']['scales']['leagues'].items())}})
    return records, calib, coverage, fits


RATE_GOALS_COLUMNS = ['phase', 'league', 'fixture_key', 'candidate', 'expected_home_goals', 'expected_away_goals',
                      'home_goals', 'away_goals']


def rate_goals_frame(calib) -> pd.DataFrame:
    """Expected and actual goals per fixture for the rate-calibration candidates (C7, C8 and any variant in
    the run), from their calibration rows. Written only by a locked run with --rate-variants."""
    return pd.DataFrame([[r['phase'], r['league'], r['fixture_key'], r['candidate'], *r['goals']['expected'],
                          *r['goals']['actual']] for r in calib if 'goals' in r], columns=RATE_GOALS_COLUMNS)


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------

def fixture_scores(records, draw_lines=(-.5, 0., .5)) -> pd.DataFrame:
    """One log loss per fixture, candidate and group; AH groups average their lines per fixture."""
    if not records:
        return pd.DataFrame(columns=['fixture_key', 'league', 'week', 'phase', 'candidate', 'group', 'log_loss'])
    frame = pd.DataFrame(records)
    frame['line'] = frame.market.str.extract(r'^AH ([+-]\d\.\d\d)$')[0].astype(float)
    parts = []
    for group, mask in (('1X2', frame.market == '1X2'), ('Over 1.5', frame.market == 'Over 1.5'),
                        ('AH all', frame.line.notna()), ('AH draw-sensitive', frame.line.round(2).isin([round(float(v), 2) for v in draw_lines]))):
        part = frame.loc[mask].groupby(['fixture_key', 'league', 'week', 'phase', 'candidate'], as_index=False).log_loss.mean()
        parts.append(part.assign(group=group))
    return pd.concat(parts, ignore_index=True)


def paired(scores, baseline, candidate, samples=2000, seed=136):
    """Baseline minus candidate log loss (positive = candidate better), resampling whole weeks."""
    table = scores.pivot_table(index=['fixture_key', 'week'], columns='candidate', values='log_loss')
    if baseline not in table or candidate not in table:
        return None
    pairs = table[[baseline, candidate]].dropna()
    if pairs.empty:
        return None
    gain = (pairs[baseline] - pairs[candidate]).rename('gain').reset_index()
    weeks = gain.groupby('week').gain.agg(['sum', 'count'])
    interval = None
    if len(weeks) >= 2:
        draws = np.random.default_rng(seed).integers(0, len(weeks), size=(samples, len(weeks)))
        means = weeks['sum'].to_numpy()[draws].sum(1) / weeks['count'].to_numpy()[draws].sum(1)
        interval = [float(v) for v in np.quantile(means, [.025, .975])]
    return {'fixtures': len(pairs), 'weeks': len(weeks), 'mean_gain': float(gain.gain.mean()),
            'interval_95': interval, 'clear_of_zero': bool(interval and interval[0] > 0)}


def common_cohort(scores, names=('C', 'C2', 'C3', 'C5', 'C6', 'M', 'D', 'A')):
    """Mean log loss on the fixtures where every named candidate is available."""
    output = []
    for (name, group), part in scores.groupby(['phase', 'group']):
        table = part.pivot_table(index='fixture_key', columns='candidate', values='log_loss')
        present = [n for n in names if n in table]
        if len(present) < 2:
            continue
        common = table[present].dropna()
        output.append({'phase': name, 'group': group, 'fixtures': len(common),
                       **{n: float(common[n].mean()) for n in present}})
    return output


def bookmaker_gap(scores):
    gap = {}
    pre = scores.loc[scores.phase.isin(['development', 'validation'])]
    for group in GROUPS:
        result = paired(pre.loc[pre.group == group], 'MB', 'MP')
        if result:
            gap[group] = {**result, 'bet365_minus_pinnacle_log_loss': result['mean_gain']}
    return gap


def summarize(records, overrounds, coverage, cfg, metadata):
    scores = fixture_scores(records, cfg['draw_sensitive_lines'])
    available = (scores.groupby(['phase', 'group', 'candidate']).log_loss.agg(['mean', 'count']).reset_index()
                 .to_dict('records') if not scores.empty else [])
    gap = bookmaker_gap(scores)
    margins = {b: float(np.mean([o[b] for o in overrounds])) for b in BOOKS} if overrounds else {}
    comparisons = {}
    for name in sorted(scores.phase.unique()) if not scores.empty else []:
        part = scores.loc[scores.phase == name]
        comparisons[name] = {}
        for group in GROUPS:
            sub = part.loc[part.group == group]
            entry = {}
            for base, cand in (('C', 'C2'), ('C', 'C3'), ('C2', 'C3'), ('C', 'C5'), ('C2', 'C5'), ('C3', 'C5'),
                               ('C', 'C6'), ('C2', 'C6'), ('C5', 'C6'), ('C', 'M'), ('C', 'D'), ('C', 'A'), ('M', 'D'),
                               ('C6', 'C7'), ('C6', 'C8'), ('C', 'C7'), ('C', 'C8'), ('C0', 'C7'), ('C0', 'C8'),
                               ('C7', 'C8'), ('C6', 'C9'), ('C8', 'C9'),
                               *((b, c) for c in CAGEY_CANDIDATES for b in ('D', 'M'))):
                result = paired(sub, base, cand)
                if result:
                    entry[f'{cand}_vs_{base}'] = result
            versus = paired(sub, 'M', 'C')
            if versus:
                bar = max(0., gap.get(group, {}).get('bet365_minus_pinnacle_log_loss', 0.)) \
                    if name in ('holdout', 'retrospective') else 0.
                entry['C_vs_M'] = {**versus, 'gap_bar': bar, 'gain_after_gap_bar': versus['mean_gain'] - bar}
            comparisons[name][group] = entry
    return {'version': VERSION, 'candidates': CANDIDATES, 'config': cfg, **metadata,
            'coverage': dict(coverage),
            'log_loss_common_cohort': common_cohort(scores) if not scores.empty else [],
            'log_loss_all_available': available, 'paired': comparisons,
            'bet365_gap': gap, 'average_margin': margins,
            'synthetic_price_margin': margins.get('pinnacle'),
            'notes': ['Headline means use the common cohort: fixtures where C, C2, C3, C5, C6, M, D and A are all '
                      'available (C3 and C5 exist wherever C does, C6 wherever C2 does).',
                      'Positive mean_gain means the first-named candidate has the lower log loss than the second.',
                      'Intervals resample whole calendar weeks across all leagues.',
                      'The cagey correction was trained on seasons through 2024/25; D is in-sample in development.',
                      'Retrospective results were already scored elsewhere; they are diagnostics, never release evidence.',
                      'Historical prices are pre-match snapshots without timestamps; returns are not claimed.',
                      'No automatic promotion: every production change goes through a reviewed PR.']}


def calibration(rows) -> list[dict]:
    """1X2 reliability per phase and candidate: deciles of each outcome's forecast probability."""
    bins = defaultdict(list)
    for r in rows:
        for k, outcome in enumerate(('home', 'draw', 'away')):
            p = r['probs'][k]
            bins[(r['phase'], r['candidate'], outcome, min(9, int(p * 10)))].append((p, int(r['outcome'] == k)))
    return [{'phase': k[0], 'candidate': k[1], 'outcome': k[2], 'bin_lower': k[3] / 10, 'n': len(v),
             'mean_forecast': float(np.mean([p for p, _ in v])), 'observed_rate': float(np.mean([y for _, y in v]))}
            for k, v in sorted(bins.items())]


def calibration_slope(p, y) -> float:
    """Logistic calibration slope b of logit P(y) = a + b * logit(p), by Newton's method (b > 1: too flat).
    NaN when it is undefined (constant forecasts, or a single outcome); NaN fails any slope tolerance."""
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    x = np.column_stack([np.ones(len(p)), np.log(p / (1 - p))])
    w = np.zeros(2)
    for _ in range(50):
        q = 1 / (1 + np.exp(-x @ w))
        try:
            step = np.linalg.solve((x * (q * (1 - q))[:, None]).T @ x, x.T @ (np.asarray(y, float) - q))
        except np.linalg.LinAlgError:
            return float('nan')
        if not np.isfinite(step).all():
            return float('nan')
        w += step
        if np.abs(step).max() < 1e-10:
            break
    return float(w[1])


def band_z_threshold(alpha, bands) -> float:
    """Two-sided normal quantile for alpha / bands (Bonferroni over the bands checked): about 3.02 for
    alpha 0.05 and 20 bands."""
    from statistics import NormalDist
    return float(NormalDist().inv_cdf(1 - alpha / (2 * max(1, bands))))


def calibration_rules(cfg) -> dict:
    """Every named calibration rule a declaration may name: cfg['calibration_tolerance'] (v2) and the rules in
    cfg['calibration_tolerance_rules'] (v3, decided 12 Nov 2026), by name."""
    rules = {cfg['calibration_tolerance']['name']: cfg['calibration_tolerance']}
    for name, rule in (cfg.get('calibration_tolerance_rules') or {}).get('rules', {}).items():
        if rule['name'] != name or name in rules:
            raise ValueError(f'Calibration rule {name!r} is misnamed or duplicated in the config')
        rules[name] = rule
    return rules


def is_1x2_rule(rule) -> bool:
    """v1-v3 judge 1X2 forecasts (calibration_check); cagey-events-v1 judges the cagey tier's events."""
    return rule.get('kind', '1x2') == '1x2'


def _slopes(rows, named):
    names = ('home', 'draw', 'away')
    probs = np.array([r['probs'] for r in rows], dtype=float)
    outcomes = np.array([r['outcome'] for r in rows])
    return {o: calibration_slope(probs[:, names.index(o)], outcomes == names.index(o)) for o in named}


def calibration_check(rows, rule, baseline_rows=None) -> dict:
    """A configured calibration tolerance on one candidate's 1X2 forecasts in one period: the logistic
    calibration slope of each named outcome inside [slope_min, slope_max], and no failing outcome band
    (home, draw and away; width band_width; at least band_min_matches forecasts).

    v1 (no band_alpha in the rule): a band fails when it is more than band_max_deviation from its observed
    rate. v2 (band_alpha set): it fails only when it is more than band_max_deviation away AND the gap is
    statistically clear, |gap| / sqrt(p(1 - p) / n) above band_z_threshold(band_alpha, bands checked), with
    p the band's mean forecast. v3 (slope_relative_to_baseline): bands as v2; a slope outside
    [slope_min, slope_max] also passes when its distance from 1 is smaller than the baseline's slope for the
    same outcome, both fitted on the fixtures both forecast (`baseline_rows`: the declared baseline's rows,
    matched by fixture_key). Fails when there are no forecasts."""
    if not is_1x2_rule(rule):
        raise ValueError(f"Calibration rule {rule['name']!r} is not a 1X2 rule; use cagey_events_check")
    rows = list(rows)
    relative = bool(rule.get('slope_relative_to_baseline'))
    if relative and baseline_rows is None:
        raise ValueError(f"Calibration rule {rule['name']!r} compares slopes with the baseline's: pass baseline_rows")
    out = {'rule': rule['name'], 'forecasts': len(rows)}
    if not rows:
        return {**out, 'slopes': {}, 'slopes_pass': False, 'bands_checked': 0, 'band_z_threshold': None,
                'failing_bands': [], 'worst_band': None, 'bands_pass': False, 'passes': False}
    probs = np.array([r['probs'] for r in rows], dtype=float)
    outcomes = np.array([r['outcome'] for r in rows])
    names = ('home', 'draw', 'away')
    slopes = _slopes(rows, rule['slope_outcomes'])
    in_band = {o: bool(rule['slope_min'] <= v <= rule['slope_max']) for o, v in slopes.items()}
    slopes_pass = all(in_band.values())
    if relative:
        common = {r['fixture_key'] for r in rows} & {r['fixture_key'] for r in baseline_rows}
        cand = [r for r in rows if r['fixture_key'] in common]
        base = [r for r in baseline_rows if r['fixture_key'] in common]
        cand_common = _slopes(cand, rule['slope_outcomes']) if cand else {}
        base_common = _slopes(base, rule['slope_outcomes']) if base else {}
        closer = {o: bool(o in cand_common and abs(cand_common[o] - 1) < abs(base_common[o] - 1))
                  for o in rule['slope_outcomes']}
        slope_pass = {o: in_band[o] or closer[o] for o in rule['slope_outcomes']}
        slopes_pass = all(slope_pass.values())
        out['relative_slopes'] = {'fixtures_compared': len(common), 'candidate_on_common_fixtures': cand_common,
                                  'baseline_on_common_fixtures': base_common, 'in_band': in_band,
                                  'closer_to_one_than_baseline': closer, 'slope_passes': slope_pass}
    nbins = int(round(1 / rule['band_width']))
    bands = []
    for k, outcome in enumerate(names):
        p, y = probs[:, k], (outcomes == k).astype(float)
        index = np.minimum(nbins - 1, (p * nbins).astype(int))
        for b in np.unique(index):
            m = index == b
            if m.sum() >= rule['band_min_matches']:
                n, mean = int(m.sum()), float(p[m].mean())
                deviation = float(y[m].mean() - mean)
                se = float(np.sqrt(mean * (1 - mean) / n))
                bands.append({'outcome': outcome, 'band_lower': b / nbins, 'n': n,
                              'mean_forecast': mean, 'observed_rate': float(y[m].mean()),
                              'observed_minus_forecast': deviation,
                              'z': abs(deviation) / se if se > 0 else float('inf')})
    worst = max(bands, key=lambda b: abs(b['observed_minus_forecast'])) if bands else None
    z_bar = band_z_threshold(rule['band_alpha'], len(bands)) if 'band_alpha' in rule else None
    failing = [b for b in bands if abs(b['observed_minus_forecast']) > rule['band_max_deviation']
               and (z_bar is None or b['z'] > z_bar)]
    return {**out, 'slopes': slopes, 'slopes_pass': bool(slopes_pass), 'bands_checked': len(bands),
            'band_z_threshold': z_bar, 'failing_bands': failing, 'worst_band': worst, 'bands_pass': not failing,
            'passes': bool(slopes_pass and not failing)}


def calibration_checks(calib, rule) -> dict:
    """calibration_check for every period and candidate in `calib` (gap fits excluded)."""
    groups = defaultdict(list)
    for r in calib:
        if r['candidate'] not in GAP_CANDIDATES:
            groups[(r['phase'], r['candidate'])].append(r)
    output = defaultdict(dict)
    for (name, cand), rows in sorted(groups.items()):
        output[name][cand] = calibration_check(rows, rule)
    return dict(output)


# ---------------------------------------------------------------------------
# Calibration of the cagey tier's events (rule cagey-events-v1, decided 12 Nov 2026)
# ---------------------------------------------------------------------------

def cagey_inputs(matrix, quote, book, week, margin) -> dict:
    """What rule cagey-events-v1 needs from one D or M forecast: its goal-margin distribution, the period
    bookmaker's real main AH quote (home line, home price, away price), the bookmaker and the result margin."""
    import market_implied as mi
    margins, probs = mi.margin_distribution(np.asarray(matrix, float))
    return {'margins': [int(m) for m in margins], 'margin_probs': [float(p) for p in probs],
            'main_ah': [float(v) for v in quote['ah']], 'book': book, 'week': week, 'margin': float(margin)}


def no_loss_family(line) -> int:
    """The no-loss event a line belongs to, floor(line) in quarter units: lines k .. k + 0.75 share the event
    'side margin >= -k' (e.g. +1.00 to +1.75: lose by at most 1; -1.00 to -0.25: win by 1 or more)."""
    return int(np.floor(round(float(line) * 4) / 4))


def cagey_bettable(selector, price_basis, rule) -> dict:
    """Bettable AH lines of one fixture under rule cagey-events-v1, by side: [(line, price, expected return
    under the selector)], from the selector's (D) and price basis's (M) `cagey_inputs`.

    Every line in rule['lines'], both sides, is priced: the main line at the bookmaker's real quote, every
    other line synthetically, the price basis's fair odds (1 / effective probability) divided by 1 + the
    bookmaker's average AH margin (rule['synthetic_ah_margin']). A line is bettable when its price is in
    the odds window (min_exclusive, max_inclusive]. Expected return per unit stake, cost 0."""
    from ah_close_backtest import expected_return, effective_probability, outcome_probabilities
    margins = np.asarray(selector['margins'], int)
    assert margins.tolist() == list(price_basis['margins']), 'D and M grids differ in size'
    p_sel, p_base = np.asarray(selector['margin_probs'], float), np.asarray(price_basis['margin_probs'], float)
    low, high = rule['odds_window']['min_exclusive'], rule['odds_window']['max_inclusive']
    book_margin = rule['synthetic_ah_margin'][selector['book']]['margin']
    main_line, main_home, main_away = selector['main_ah']
    quoted = {('home', round(main_line * 4)): main_home, ('away', round(-main_line * 4)): main_away}
    best = {}
    for side in ('home', 'away'):
        side_margins = margins if side == 'home' else -margins
        for line in rule['lines']:
            price = quoted.get((side, round(line * 4)))
            if price is None:
                fair = outcome_probabilities(side_margins, p_base, line)
                q = effective_probability(fair)
                if fair['p_win'] + fair['p_half_win'] + fair['p_loss'] + fair['p_half_loss'] <= 0 or q <= 0:
                    continue  # never settles, or never wins: no price
                price = 1 / (q * (1 + book_margin))
            if not low < price <= high:
                continue
            ev = expected_return(outcome_probabilities(side_margins, p_sel, line), price)
            best.setdefault(side, []).append((line, price, ev))
    return best


def cagey_fixture_events(selector, price_basis, rule) -> list[dict]:
    """The events of one fixture under rule cagey-events-v1. Every candidate is scored on these same events.

    narrow: P(|margin| <= 1).
    no_loss: one side only, the side whose best bettable line (cagey_bettable) has the higher expected return
    under the selector (home on an exact tie). That side's bettable lines give one event per family
    (no_loss_family): 'side margin >= -k'."""
    events = [{'family': 'narrow', 'side': None, 'k': None, 'y': int(abs(selector['margin']) <= 1)}]
    best = cagey_bettable(selector, price_basis, rule)
    if best:
        side = max(best, key=lambda s: (max(ev for _, _, ev in best[s]), s == 'home'))
        sign = 1 if side == 'home' else -1
        for k in sorted({no_loss_family(line) for line, _, _ in best[side]}):
            events.append({'family': 'no_loss', 'side': side, 'k': k, 'y': int(sign * selector['margin'] >= -k),
                           'lines': [line for line, _, _ in best[side] if no_loss_family(line) == k]})
    return events


def cagey_event_probability(event, inputs) -> float:
    margins, probs = np.asarray(inputs['margins'], int), np.asarray(inputs['margin_probs'], float)
    if event['family'] == 'narrow':
        return float(probs[np.abs(margins) <= 1].sum())
    side_margins = margins if event['side'] == 'home' else -margins
    return float(probs[side_margins >= -event['k']].sum())


def cagey_events(calib, rule) -> pd.DataFrame:
    """One row per fixture event (rule cagey-events-v1) with every candidate's probability (p_<candidate>),
    for the fixtures where both the selector and the price basis forecast. Fixtures are matched by phase
    and fixture_key."""
    by_fixture = defaultdict(dict)
    for r in calib:
        if 'cagey' in r:
            by_fixture[(r['phase'], r['fixture_key'])][r['candidate']] = r['cagey']
    rows = []
    for (name, key), forecasts in sorted(by_fixture.items()):
        if rule['event_selector'] not in forecasts or rule['price_basis'] not in forecasts:
            continue
        if not np.isfinite(forecasts[rule['event_selector']]['margin']):
            continue
        for event in cagey_fixture_events(forecasts[rule['event_selector']], forecasts[rule['price_basis']], rule):
            rows.append({'phase': name, 'fixture_key': key, 'week': forecasts[rule['event_selector']]['week'],
                         **{k: v for k, v in event.items() if k != 'lines'},
                         'lines': ' '.join(f'{v:+.2f}' for v in event.get('lines', [])),
                         **{f'p_{c}': cagey_event_probability(event, f) for c, f in forecasts.items()}})
    scored = [c for c in CAGEY_CANDIDATES if any(c in forecasts for forecasts in by_fixture.values())]
    return pd.DataFrame(rows, columns=['phase', 'fixture_key', 'week', 'family', 'side', 'k', 'y', 'lines',
                                       *[f'p_{c}' for c in (*CAGEY_EVENT_CANDIDATES, *scored)]])


def cagey_candidate_events(events, candidate) -> pd.DataFrame:
    """The rule's events on which `candidate` has a forecast. D and M have one on every event by construction;
    a cagey candidate lacks it where its own grid could not be fitted, and it and its references are then
    judged on the same remaining events."""
    column = f'p_{candidate}'
    if not len(events) or column not in events:
        return events.iloc[0:0]
    return events.loc[events[column].notna()]


def binary_bands(p, y, rule) -> list[dict]:
    """Calibration bands of one binary event family, exactly as v2/v3 build them for a 1X2 outcome."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    nbins = int(round(1 / rule['band_width']))
    index = np.minimum(nbins - 1, (p * nbins).astype(int))
    bands = []
    for b in np.unique(index):
        m = index == b
        if m.sum() >= rule['band_min_matches']:
            n, mean = int(m.sum()), float(p[m].mean())
            deviation = float(y[m].mean() - mean)
            se = float(np.sqrt(mean * (1 - mean) / n))
            bands.append({'band_lower': b / nbins, 'n': n, 'mean_forecast': mean, 'observed_rate': float(y[m].mean()),
                          'observed_minus_forecast': deviation, 'z': abs(deviation) / se if se > 0 else float('inf')})
    return bands


def cagey_events_check(events, rule, candidate, baseline) -> dict:
    """Rule cagey-events-v1 for `candidate` against `baseline` on the same events (cagey_events). Per family,
    calibration v3's logic on the binary event: the candidate's logistic calibration slope passes if it is
    in [slope_min, slope_max] or strictly closer to 1 than the baseline's on the same events; bands of
    band_width with at least band_min_matches events fail only when more than band_max_deviation from the
    observed rate AND |gap| / sqrt(p(1-p)/n) is above the Bonferroni bar for the family's bands checked.
    Pass means every family passes. A baseline checked against itself passes a slope only inside the band.
    No events: fails."""
    out = {'rule': rule['name'], 'candidate': candidate, 'baseline': baseline, 'families': {}}
    for family in rule['families']:
        part = events.loc[events.family == family] if len(events) else events
        if part.empty:
            out['families'][family] = {'events': 0, 'fixtures': 0, 'passes': False}
            continue
        p, y, base = part[f'p_{candidate}'].to_numpy(float), part.y.to_numpy(float), part[f'p_{baseline}'].to_numpy(float)
        slope, base_slope = calibration_slope(p, y), calibration_slope(base, y)
        in_band = bool(rule['slope_min'] <= slope <= rule['slope_max'])
        closer = bool(abs(slope - 1) < abs(base_slope - 1))
        bands = binary_bands(p, y, rule)
        z_bar = band_z_threshold(rule['band_alpha'], len(bands))
        failing = [b for b in bands if abs(b['observed_minus_forecast']) > rule['band_max_deviation'] and b['z'] > z_bar]
        entry = {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()),
                 'weeks': int(part.week.nunique()), 'mean_forecast': float(p.mean()),
                 'baseline_mean_forecast': float(base.mean()), 'observed_rate': float(y.mean()),
                 'slope': slope, 'baseline_slope': base_slope, 'slope_in_band': in_band,
                 'closer_to_one_than_baseline': closer, 'slope_passes': in_band or closer,
                 'bands': bands, 'bands_checked': len(bands), 'band_z_threshold': z_bar,
                 'failing_bands': failing, 'bands_pass': not failing,
                 'passes': bool((in_band or closer) and not failing)}
        if family == 'no_loss':
            entry['events_by_family_k'] = {f'{int(k):+d}': int(v) for k, v in part.groupby('k').size().items()}
            entry['events_by_side'] = {s: int(v) for s, v in part.groupby('side').size().items()}
        out['families'][family] = entry
    out['passes'] = bool(out['families'] and all(f['passes'] for f in out['families'].values()))
    return out


def cagey_events_checks(calib, rule) -> dict:
    """Rule cagey-events-v1 per period: the selector (D) against the price basis (M), and M against itself."""
    events = cagey_events(calib, rule)
    output = {}
    for name in sorted(events.phase.unique()) if len(events) else []:
        part = events.loc[events.phase == name]
        output[name] = {c: cagey_events_check(part, rule, c, rule['price_basis'])
                        for c in (rule['event_selector'], rule['price_basis'])}
        for c in CAGEY_CANDIDATES:  # only when computed: the candidate on the rule's own events, against M
            own = cagey_candidate_events(part, c)
            if len(own):
                output[name][c] = cagey_events_check(own, rule, c, rule['price_basis'])
    return output


# ---------------------------------------------------------------------------
# Holdout lock
# ---------------------------------------------------------------------------

def file_sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup_fingerprint(cfg, cache, root=Path(__file__).parent) -> dict:
    """Hash of everything that can change a score: scoring code, model files, config and input data."""
    parts = {name: file_sha256(root / name) for name in SETUP_FILES}
    for league in cfg['leagues']:
        for season in cfg['seasons']:
            name = f"{season}_{hb.CODES[league]}.csv"
            parts['data/' + name] = file_sha256(Path(cache) / name)
    import understat_history as uh
    for league in cfg['leagues']:
        for path in uh.files(cache, league) if league in uh.LEAGUES else []:
            parts['data/understat/' + path.name] = file_sha256(path)
    for league in cfg['leagues']:  # the FotMob compact export C6F-xG reads (Phase 9 step 7)
        for path in sorted((Path(cache) / 'fotmob' / league).glob('*.jsonl')):
            parts[f'data/fotmob/{league}/{path.name}'] = file_sha256(path)
    digest = hashlib.sha256(json.dumps({'parts': parts, 'config': cfg}, sort_keys=True).encode()).hexdigest()
    return {'sha256': digest, 'parts': parts}


def validate_declaration(path, cfg, setup, ledger=LEDGER, candidates=None):
    """A declaration names one registered candidate and how it is judged. It must match the
    configured scoring, and the candidate may not have been scored before.

    Frozen setup (Paul, 17 Nov 2026): a setup already scored is refused only for the same candidate. Before
    that, any second declaration on a scored setup was refused, so two declared candidates could not both be
    scored from one commit (C8 and D_pow2, Prompt 5). Every second run of a candidate stays refused, whatever
    the setup; different declared candidates may share one. The rule's records are unchanged (C6, D, CE3n).
    `candidates` is the registry it must name (CANDIDATES; EUROPEAN_CANDIDATES for the European holdout)."""
    domestic = candidates is None or candidates is CANDIDATES
    registry = {**CANDIDATES, **CAGEY_CANDIDATES, **FEATURE_CANDIDATES, **NO_LOSS_CANDIDATES} if domestic else candidates
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    # A live comparison baseline is reported beside the declared baseline. Since 15 Dec 2026 (Paul: A2 declared against
    # C6S2) one the harness computes itself (NO_LOSS_CANDIDATES) may be named in a release-gate-v2-family declaration;
    # a v1 declaration never names one.
    named = {data.get('candidate'), data.get('baseline')} & set(COMPARISON_BASELINES)
    if named and not (data.get('release_gate') and named <= set(NO_LOSS_CANDIDATES)):
        raise ValueError('A live comparison baseline (C6S2) is reported beside the declared baseline; it is declared '
                         'only in a release-gate-v2-family declaration, as a harness-computed no-loss candidate')
    import release_gate as rg
    # The gate it is judged under (docs/release-gate.md): none named is release-gate-v1, every declaration before
    # 14 Dec 2026, validated below exactly as before; one made from then names the v2-family version in force.
    if rg.declared_gate(data, cfg if cfg and 'release_gates' in cfg else None) in rg.V2_FAMILY:
        return validate_declaration_v2(data, cfg, setup, ledger, domestic, registry)
    missing = [k for k in DECLARATION_FIELDS if data.get(k) in (None, '', [])]
    if missing:
        raise ValueError('Declaration missing ' + ', '.join(missing))
    if data['candidate'] in COMPARISON_BASELINES or data['baseline'] in COMPARISON_BASELINES:
        raise ValueError('A live comparison baseline (C6S2) is reported beside the declared baseline, never declared: '
                         'the harness and holdout baselines stay C6')
    if data['candidate'] in NO_LOSS_CANDIDATES or data['baseline'] in NO_LOSS_CANDIDATES:
        raise ValueError('The research no-loss candidates are judged under release-gate-v2 or later only')
    if data['candidate'] not in registry or data['baseline'] not in registry or data['candidate'] == data['baseline']:
        raise ValueError('Candidate and baseline must be two different candidates registered in the harness')
    # Diagnostic references are yardsticks, not candidates: a research baseline (C0, DC) may be the declared
    # baseline; a quote reference exists only in Pinnacle periods, so it can be neither (the holdout is Bet365).
    if data['candidate'] in (*RESEARCH_BASELINES, *QUOTE_REFERENCES) or data['baseline'] in QUOTE_REFERENCES:
        raise ValueError('Diagnostic references cannot be declared: C0 and DC may only be the baseline, and the '
                         'quote references (QPROP, QPOW) neither candidate nor baseline')
    if data['primary_metric'] not in GROUPS:
        raise ValueError('Primary metric must be one of ' + ', '.join(GROUPS))
    if sorted(round(float(v), 2) for v in data['draw_sensitive_lines']) != sorted(round(float(v), 2) for v in cfg['draw_sensitive_lines']):
        raise ValueError('Draw-sensitive lines differ from the configured scoring; change the config in a reviewed PR first')
    rules = calibration_rules(cfg)
    if not isinstance(data['calibration_tolerance'], str) or data['calibration_tolerance'] not in rules:
        raise ValueError(f"Calibration tolerance must name the configured rule {cfg['calibration_tolerance']['name']!r} "
                         f"or one in calibration_tolerance_rules ({', '.join(sorted(rules))}); "
                         'change the config in a reviewed PR first')
    rule = rules[data['calibration_tolerance']]
    # Optional, for declarations from 12 Nov 2026: what decides the verdict. Without it (C6, CE3n) the
    # verdict is log-loss superiority on the primary metric, read exactly as before.
    criterion = data.get('deciding_criterion', 'log_loss_superiority')
    if criterion not in DECIDING_CRITERIA:
        raise ValueError('Deciding criterion must be one of ' + ', '.join(DECIDING_CRITERIA))
    # An events rule judges the cagey tier (D) against the market fit (M), or a registered cagey candidate
    # declared against the cagey tier: the candidate is then scored on the rule's own events (side chosen by
    # D, prices from M) and judged against M, exactly as D was.
    challenger = data['candidate'] in CAGEY_CANDIDATES
    if data['baseline'] in CAGEY_CANDIDATES:
        raise ValueError('A cagey candidate cannot be the baseline')
    if challenger and is_1x2_rule(rule):
        raise ValueError(f"Cagey candidate {data['candidate']!r} must be declared under a cagey events rule")
    if not is_1x2_rule(rule) and (data['candidate'], data['baseline']) != (rule['event_selector'], rule['price_basis']) \
            and not (challenger and data['baseline'] == rule['event_selector']):
        raise ValueError(f"Calibration rule {rule['name']!r} judges {rule['event_selector']} against "
                         f"{rule['price_basis']} only (or a registered cagey candidate, "
                         f"{', '.join(CAGEY_CANDIDATES)}, declared against {rule['event_selector']})")
    if criterion == POINT_ESTIMATES and data['primary_metric'] != 'AH all':
        raise ValueError(f'Deciding criterion {POINT_ESTIMATES!r} reads AH all lines and the draw-sensitive lines: '
                         "the primary metric must be 'AH all'")
    if criterion in ('calibration', POINT_ESTIMATES):
        minimum = promotion_minimums('domestic' if domestic else 'european')
        declared = data.get('sample_minimum') or {}
        if not isinstance(declared, dict) or {k: declared.get(k) for k in minimum} != minimum:
            raise ValueError(f'A calibration-deciding declaration must state the sample minimum {minimum}')
        reported = data.get('reported_not_deciding', [])
        if not isinstance(reported, list) or not set(reported) <= set(GROUPS):
            raise ValueError('reported_not_deciding must list metrics from ' + ', '.join(GROUPS))
    entries = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else []
    if any(e['candidate'] == data['candidate'] for e in entries):
        raise ValueError(f"Holdout already scored for candidate {data['candidate']!r}")
    if any(e.get('setup_sha256') == setup['sha256'] and e['candidate'] == data['candidate'] for e in entries):
        raise ValueError(f"Holdout already scored for candidate {data['candidate']!r} on this frozen setup "
                         '(same code, data and config)')
    period = data.get('holdout_period')  # absent: the 16 Jan - 10 Oct holdout; else it must name a forward holdout
    if period is not None and (not domestic or period not in {p['name'] for p in forward_periods(cfg)}):
        raise ValueError(f"holdout_period {period!r} is not a configured forward holdout")
    digest = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return {**data, 'calibration_rule': rule, 'sha256': digest}


V2_DECLARATION_FIELDS = ('candidate', 'baseline', 'primary_metric', 'draw_sensitive_lines', 'release_gate', 'claim',
                         'declared_by', 'declared_at')


def validate_declaration_v2(data, cfg, setup, ledger, domestic, registry):
    """A release-gate-v2 declaration (docs/release-gate.md): a registered domestic candidate and baseline, the gate's
    primary metric, the configured draw-sensitive lines, a claim (improvement, inclusion, simplification) and, for an
    improvement, its development + validation evidence; scored once per candidate, as every declaration. The
    calibration rule, deciding criterion and sample minimum are the gate's own, so a declaration states none."""
    import release_gate as rg
    gate_v2 = rg.gate(data['release_gate'], cfg if 'release_gates' in cfg else None)
    missing = [k for k in V2_DECLARATION_FIELDS if data.get(k) in (None, '', [])]
    if missing:
        raise ValueError('Declaration missing ' + ', '.join(missing))
    if not domestic:
        raise ValueError('release-gate-v2 judges domestic candidates only (no historical European prices for its '
                         'no-loss events); a European declaration under it is Paul\'s decision first')
    stated = [k for k in ('calibration_tolerance', 'deciding_criterion') if k in data]
    if stated:
        raise ValueError(f"A release-gate-v2 declaration states no {', '.join(stated)}: the gate decides")
    if {data['candidate'], data['baseline']} & (set(COMPARISON_BASELINES) - set(NO_LOSS_CANDIDATES)):
        raise ValueError('A live comparison baseline the harness does not compute is reported beside the declared '
                         'baseline, never declared')
    if data['candidate'] not in registry or data['baseline'] not in registry or data['candidate'] == data['baseline']:
        raise ValueError('Candidate and baseline must be two different candidates registered in the harness')
    if data['candidate'] in (*RESEARCH_BASELINES, *QUOTE_REFERENCES) or data['baseline'] in QUOTE_REFERENCES:
        raise ValueError('Diagnostic references cannot be declared: C0 and DC may only be the baseline, and the '
                         'quote references (QPROP, QPOW) neither candidate nor baseline')
    if data['primary_metric'] != gate_v2['log_loss']['metric']:
        raise ValueError(f"release-gate-v2's primary metric is {gate_v2['log_loss']['metric']!r}")
    if sorted(round(float(v), 2) for v in data['draw_sensitive_lines']) != sorted(round(float(v), 2) for v in cfg['draw_sensitive_lines']):
        raise ValueError('Draw-sensitive lines differ from the configured scoring; change the config in a reviewed PR first')
    if data['claim'] not in rg.CLAIMS:
        raise ValueError('claim must be one of ' + ', '.join(rg.CLAIMS))
    evidence = validate_v2_evidence(data) if data['claim'] == 'improvement' else None
    if evidence is None and 'development_validation_evidence' in data:
        raise ValueError('Only an improvement claim names development + validation evidence')
    entries = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else []
    if any(e['candidate'] == data['candidate'] for e in entries):
        raise ValueError(f"Holdout already scored for candidate {data['candidate']!r}")
    period = data.get('holdout_period')
    if period is not None and period not in {p['name'] for p in forward_periods(cfg)}:
        raise ValueError(f"holdout_period {period!r} is not a configured forward holdout")
    digest = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return {**data, 'release_gate_definition': gate_v2, 'sha256': digest}


# ---------------------------------------------------------------------------
# Forward holdouts (docs/plan.md, Phase 2g-4): matches played after 10 Oct 2026 (forward_holdout) and
# from 2 Dec 2026 (forward_holdout_2, Paul, 1 Dec 2026)
# ---------------------------------------------------------------------------

def forward_periods(cfg) -> list:
    """The configured forward periods, oldest first (FORWARD_HOLDOUTS); each starts after the one before."""
    periods = [cfg[key] for key in FORWARD_HOLDOUTS if key in cfg]
    if any(pd.Timestamp(b['start']) <= pd.Timestamp(a['start']) for a, b in zip(periods, periods[1:])):
        raise ValueError('Each forward holdout starts after the one before')
    return periods


def forward_period(cfg, name=None) -> dict:
    """The forward period a declaration names (`holdout_period`); None is the first, cfg['forward_holdout']."""
    if name is None:
        return cfg['forward_holdout']
    for period in forward_periods(cfg):
        if period['name'] == name:
            return period
    raise ValueError(f'holdout_period {name!r} is not a configured forward holdout')


def declared_period(path):
    """The holdout a declaration names: None for the 16 Jan - 10 Oct holdout, else its `holdout_period`."""
    return json.loads(Path(path).read_text(encoding='utf-8')).get('holdout_period')


def forward_ledger(cfg, name=None) -> Path:
    """A forward period's own ledger (`name` as in forward_period); evaluation/holdout_ledger.json never records
    a forward period, and no forward period's ledger records another's."""
    return Path(__file__).parent / forward_period(cfg, name)['ledger']


def file_dates(path) -> pd.Series:
    """The match dates of one football-data.co.uk file, parsed as historical_benchmark.load_history parses them.
    Reads the Date column only: no result and no price."""
    raw = Path(path).read_bytes()
    try:
        content = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        content = raw.decode('latin1')
    import io
    text = pd.read_csv(io.StringIO(content), usecols=['Date'], dtype=str)['Date'].dropna().str.strip()
    text = text.loc[text != '']
    iso = text.str.match(r'^\d{4}-\d{2}-\d{2}(?:$|T|\s)')
    dates = pd.Series(pd.NaT, index=text.index, dtype='datetime64[ns]')
    dates.loc[iso] = pd.to_datetime(text.loc[iso], format='ISO8601', errors='coerce')
    dates.loc[~iso] = pd.to_datetime(text.loc[~iso], format='mixed', dayfirst=True, errors='coerce')
    if dates.isna().any():
        raise ValueError('Invalid historical date ' + Path(path).name)
    return dates.dt.normalize()


def forward_end(cfg, cache, name=None) -> pd.Timestamp:
    """A forward period's end (exclusive): the day after the last match of its leagues in the cached files, and
    never later than the next forward period's start, so a run on one period never reads the next one's matches.
    The published dates are read; each match's own period follows the day it was played (hb.load_history).
    Fixed by the data and the config, so nothing is chosen at scoring time; dates only are read."""
    forward = forward_period(cfg, name)
    last = max(file_dates(Path(cache) / f"{season}_{hb.CODES[league]}.csv").max()
               for league in forward['leagues'] for season in cfg['seasons'])
    end = pd.Timestamp(last) + pd.Timedelta(days=1)
    later = [pd.Timestamp(p['start']) for p in forward_periods(cfg) if pd.Timestamp(p['start']) > pd.Timestamp(forward['start'])]
    return min([end, *later])


def forward_run_config(cfg, cache, name=None) -> dict:
    """A forward run's config, in memory only: the forward period (`name` as in forward_period) is the run's
    'holdout' (phase), its end the day after the last cached match or the next forward period's start. The
    configured end (plain runs) and the spent holdout's dates are unchanged."""
    forward = forward_period(cfg, name)
    if sorted(forward['leagues']) != sorted(cfg['leagues']):
        raise ValueError('The forward holdout covers every configured league')
    if forward is forward_periods(cfg)[0] and pd.Timestamp(forward['start']) != pd.Timestamp(cfg['holdout_end_exclusive']):
        raise ValueError('The forward holdout starts where the 16 Jan - 10 Oct holdout ends')
    end = forward_end(cfg, cache, name)
    if end <= pd.Timestamp(forward['start']):
        raise ValueError('No cached match in the forward holdout yet')
    return {**cfg, FORWARD_RUN: forward, 'end_exclusive': end.date().isoformat()}


def holdout_verdict(records, calib, declaration, gap, minimum=None):
    """Apply the declaration: primary metric, draw-sensitive lines, the configured calibration
    tolerance (calibration_check on the candidate's holdout forecasts, or cagey_events_check for rule
    cagey-events-v1) and the market bar. `minimum` is the sample minimum (promotion_minimums(); the
    European holdout passes its own).

    Deciding criterion: without one (C6, CE3n) the candidate must beat the baseline on the primary metric
    with the interval clear of zero, meet the sample minimum and pass calibration. With
    'deciding_criterion': 'calibration' it must meet the sample minimum and pass calibration; log loss is
    reported, not deciding. With 'calibration_and_point_estimates' it must meet the sample minimum, pass
    calibration, and have both point estimates against the baseline (baseline minus candidate log loss on
    the primary metric and on the draw-sensitive lines) not negative; the intervals are reported only.

    An events rule is always judged against its price basis (M) on its own events. For D against M that is
    the declared baseline; for a cagey candidate declared against D, the candidate, D and M are all scored
    on the rule's events on which the candidate has a forecast, and D's check is reported as context."""
    scores = fixture_scores(records, declaration['draw_sensitive_lines'])
    hold = scores.loc[scores.phase == 'holdout']
    cand, base = declaration['candidate'], declaration['baseline']
    rule = declaration['calibration_rule']
    criterion = declaration.get('deciding_criterion', 'log_loss_superiority')
    primary = paired(hold.loc[hold.group == declaration['primary_metric']], base, cand)
    draw = paired(hold.loc[hold.group == 'AH draw-sensitive'], base, cand)
    held = [r for r in calib if r['phase'] == 'holdout']
    baseline_calibration = None
    if is_1x2_rule(rule):
        calibrated = calibration_check([r for r in held if r['candidate'] == cand], rule,
                                       [r for r in held if r['candidate'] == base])
    else:
        events = cagey_candidate_events(cagey_events(held, rule), cand)
        against = rule['price_basis']
        calibrated = cagey_events_check(events, rule, cand, against)
        baseline_calibration = cagey_events_check(events, rule, base, against)
    market = paired(hold.loc[hold.group == declaration['primary_metric']], 'M', cand) if cand != 'M' else None
    bar = max(0., gap.get(declaration['primary_metric'], {}).get('bet365_minus_pinnacle_log_loss', 0.))
    minimum = minimum or promotion_minimums()
    enough = bool(primary and primary['fixtures'] >= minimum['fixtures'] and primary['weeks'] >= minimum['weeks'])
    point_estimates = None
    if criterion == 'calibration':
        passed = bool(enough and calibrated['passes'])
    elif criterion == POINT_ESTIMATES:
        gains = {declaration['primary_metric']: primary and primary['mean_gain'],
                 'AH draw-sensitive': draw and draw['mean_gain']}
        point_estimates = {'baseline_minus_candidate': gains,
                           'not_negative': {k: bool(v is not None and v >= 0) for k, v in gains.items()}}
        point_estimates['all_not_negative'] = all(point_estimates['not_negative'].values())
        passed = bool(enough and calibrated['passes'] and point_estimates['all_not_negative'])
    else:
        passed = bool(enough and primary and primary['clear_of_zero'] and calibrated['passes'])
    verdict = {'candidate': cand, 'baseline': base, 'primary_metric': declaration['primary_metric'],
               'primary': primary, 'draw_sensitive': draw,
               'sample_minimum': minimum, 'sample_minimum_met': enough,
               'calibration': calibrated, 'calibration_tolerance': declaration['calibration_rule'],
               'versus_market': {**market, 'gap_bar': bar, 'beats_market_after_gap': market['mean_gain'] - bar > 0
                                 and market['interval_95'] is not None and market['interval_95'][0] > bar} if market else None,
               'passes_holdout_gate': passed,
               'next_steps': 'Passing the holdout is necessary, not sufficient: parity test and live replay follow, then a reviewed PR.'}
    if 'deciding_criterion' in declaration or baseline_calibration is not None:
        verdict.update(deciding_criterion=criterion, baseline_calibration=baseline_calibration,
                       reported_not_deciding=declaration.get('reported_not_deciding', []))
        if criterion == 'calibration':
            verdict['primary_metric_role'] = 'reported, not deciding'
            verdict['next_steps'] = ('Calibration-deciding test: passing confirms the candidate against its baseline '
                                     'on the declared rule; any production change still needs a reviewed PR.')
        if criterion == POINT_ESTIMATES:
            verdict['point_estimates'] = point_estimates
            verdict['primary_metric_role'] = 'point estimate decides (not negative); interval reported, not deciding'
            verdict['next_steps'] = ('Passing needs the sample minimum, the calibration rule and both point estimates '
                                     'not negative; parity test and live replay follow, then a reviewed PR.')
        if not is_1x2_rule(rule) and base != rule['price_basis']:
            verdict['calibration_judged_against'] = rule['price_basis']
            verdict['price_basis_calibration'] = cagey_events_check(events, rule, rule['price_basis'],
                                                                    rule['price_basis'])
    return verdict


def record_holdout(declaration, setup, commit, fixtures, verdict, ledger=LEDGER):
    entries = json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else []
    entries.append({'candidate': declaration['candidate'], 'baseline': declaration['baseline'],
                    'declaration_sha256': declaration['sha256'], 'setup_sha256': setup['sha256'],
                    'source_commit': commit, 'holdout_fixtures': fixtures,
                    'passes_holdout_gate': verdict['passes_holdout_gate'],
                    **({'holdout_period': declaration['holdout_period']} if 'holdout_period' in declaration else {}),
                    **({'deciding_criterion': declaration['deciding_criterion'],
                        'calibration_tolerance': declaration['calibration_rule']['name']}
                       if 'deciding_criterion' in declaration else {}),
                    **({'release_gate': declaration['release_gate'], 'claim': declaration['claim']}
                       if 'release_gate' in declaration else {}),
                    'scored_at_utc': datetime.now(timezone.utc).isoformat()})
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(json.dumps(entries, indent=2) + '\n', encoding='utf-8')


# ---------------------------------------------------------------------------
# Release gate v2 (Paul, 14 Dec 2026; docs/release-gate.md, release_gate.py)
# ---------------------------------------------------------------------------

def gate_margins(cfg, cand, matrix) -> dict:
    """A calib row's goal-margin distribution, only for the candidates a release-gate-v2 run names (GATE_MARGINS)."""
    names = cfg.get(GATE_MARGINS)
    return {'gate_margins': _margins(matrix)} if names and cand in names else {}


def gate_bet_rule(cfg, gate_v2) -> dict:
    """The no-loss events' bettable lines: release-gate-v2's ladder and odds window, priced as cagey-events-v1."""
    cagey = cfg['calibration_tolerance_rules']['rules']['cagey-events-v1']
    if gate_v2['events']['synthetic_margin_rule'] != cagey['name']:
        raise ValueError('release-gate-v2 prices its synthetic lines as cagey-events-v1')
    return {'lines': gate_v2['events']['lines'], 'odds_window': gate_v2['events']['odds_window'],
            'synthetic_ah_margin': cagey['synthetic_ah_margin']}


def release_gate_inputs(calib, records, cfg, cand, base, phases, version=None) -> dict | None:
    """release-gate-v2's inputs for one scope (`phases`, every league the run scored): per match with the period
    bookmaker's main AH quote (M's calib row) and both forecasts' margins, the no-loss events on the bettable lines
    (both sides, odds in the window; scripts/gate_false_fail.py builds them the same way), each forecast's no-loss
    probability, the result margin and league; and baseline minus candidate AH-all log loss per fixture both scored
    (as paired()). None when no match has events. A forecast whose calib row carries `gate_no_loss` (the research
    no-loss candidates, NO_LOSS_CANDIDATES) has its no-loss probability calibrated by that step, per the line's AH
    family; every other forecast reads its margins as they are."""
    import release_gate as rg
    import research_no_loss_calibration as nlc
    gate_v2 = rg.gate(version or rg.gates(cfg)['current'], cfg)
    rule = gate_bet_rule(cfg, gate_v2)
    quotes, dists, steps = {}, {cand: {}, base: {}}, {cand: {}, base: {}}
    for r in calib:
        if r.get('phase') not in phases or 'fixture_key' not in r:
            continue
        key = (r['phase'], r['fixture_key'])
        if r['candidate'] == 'M' and 'cagey' in r:
            quotes[key] = (r['league'], r['cagey'])
        if r['candidate'] in dists and 'gate_margins' in r:
            dists[r['candidate']][key] = r['gate_margins']
            if 'gate_no_loss' in r:
                steps[r['candidate']][key] = r['gate_no_loss']
    keys = sorted(k for k, (_, q) in quotes.items()
                  if k in dists[cand] and k in dists[base] and np.isfinite(q['margin']))
    match, sign, line, price, p_cand, p_base, kept = [], [], [], [], [], [], []
    for key in keys:
        league, quote = quotes[key]
        bettable = cagey_bettable(quote, quote, rule)
        events = [(side, float(ln), float(pr)) for side, lines in sorted(bettable.items()) for ln, pr, _ in lines]
        if not events:
            continue
        i = len(kept)
        kept.append(key)
        dc, db = rg.aligned(*dists[cand][key]), rg.aligned(*dists[base][key])
        sc, sb = steps[cand].get(key), steps[base].get(key)
        for side, ln, pr in events:
            s = 1 if side == 'home' else -1
            k = no_loss_family(ln)
            match.append(i), sign.append(s), line.append(ln), price.append(pr)
            pc, pb = float(dc[s * rg.SUPPORT >= -k].sum()), float(db[s * rg.SUPPORT >= -k].sum())
            family = nlc.family('Asian Handicap ', ln) if sc or sb else None
            p_cand.append(float(nlc.apply(pc, sc[family])) if sc else pc)
            p_base.append(float(nlc.apply(pb, sb[family])) if sb else pb)
    if not kept:
        return None
    week_names = sorted({quotes[k][1]['week'] for k in kept})
    index = {w: i for i, w in enumerate(week_names)}
    weeks = np.array([index[quotes[k][1]['week']] for k in kept])
    events = rg.EventSet(match, sign, line, price, p_cand, len(kept), weeks, len(week_names),
                         params={k: gate_v2['calibration'][k] for k in rg.PR326})
    scores = fixture_scores(records, cfg['draw_sensitive_lines'])
    part = scores.loc[scores.phase.isin(phases) & (scores.group == gate_v2['log_loss']['metric'])]
    table = part.pivot_table(index=['fixture_key', 'week'], columns='candidate', values='log_loss')
    diff = loss_weeks = None
    n_loss_weeks = 0
    if cand in table and base in table:
        pairs = table[[base, cand]].dropna()
        if len(pairs):
            diff = (pairs[base] - pairs[cand]).to_numpy(float)
            names = pairs.index.get_level_values('week')
            loss_index = {w: i for i, w in enumerate(sorted(set(names)))}
            loss_weeks, n_loss_weeks = np.array([loss_index[w] for w in names]), len(loss_index)
    return {'events': events, 'p_base': np.array(p_base), 'leagues': np.array([quotes[k][0] for k in kept]),
            'margins': np.array([int(quotes[k][1]['margin']) for k in kept]), 'books': sorted({quotes[k][1]['book']
                                                                                           for k in kept}),
            'll_diff': diff, 'loss_weeks': loss_weeks, 'n_loss_weeks': n_loss_weeks, 'gate': gate_v2}


def release_gate_report(calib, records, cfg, cand, base, phases, claim, version=None) -> dict:
    """A v2-family gate (`version`; None: the current one) on one scope: the decision and everything it reports
    (release_gate.one_report), with the scope. No events: fails, with the reason."""
    import release_gate as rg
    version = version or rg.gates(cfg)['current']
    inputs = release_gate_inputs(calib, records, cfg, cand, base, phases, version)
    scope = {'candidate': cand, 'baseline': base, 'phases': list(phases)}
    if inputs is None:
        return {'release_gate': version, 'claim': claim, **scope, 'passes': False,
                'reason': 'no priced no-loss event with both forecasts'}
    report = rg.one_report(inputs['events'], inputs['p_base'], inputs['leagues'], inputs['margins'],
                           inputs['ll_diff'], inputs['loss_weeks'], inputs['n_loss_weeks'], claim, inputs['gate'])
    if inputs['ll_diff'] is None:  # no paired log loss: "no worse" cannot be shown
        report['passes'] = False
        report['reason'] = f"no fixture with both {cand} and {base} scored on {inputs['gate']['log_loss']['metric']}"
    return {**report, **scope, 'leagues': sorted(set(inputs['leagues'].tolist())), 'books': inputs['books'],
            'weeks': int(inputs['events'].n_weeks)}


RELEASE_GATE_SCOPES = {'development': ('development',), 'validation': ('validation',),
                       'development+validation': ('development', 'validation')}


def release_gate_run(calib, records, cfg, cand, base) -> dict:
    """A locked run's report under the current release gate (--release-gate CAND:BASE): development, validation and
    both pooled. The pooled gain clear of zero is an improvement claim's precondition (declared with this file's
    sha256)."""
    import release_gate as rg
    version = rg.gates(cfg)['current']
    out = {'release_gate': version, 'candidate': cand, 'baseline': base,
           'scopes': {name: release_gate_report(calib, records, cfg, cand, base, phases, 'improvement', version)
                      for name, phases in RELEASE_GATE_SCOPES.items()}}
    pooled = out['scopes']['development+validation'].get('log_loss')
    out['improvement_evidence'] = {
        'scope': 'development+validation', 'gain_clear_of_zero': bool(pooled and pooled['clear_of_zero']),
        'rule': 'An improvement claim needs the development + validation gain on the primary metric clear of zero '
                'before its holdout is scored (release-gate-v2 claims.improvement).'}
    return out


def validate_v2_evidence(data, root=Path(__file__).parent):
    """An improvement claim's development + validation evidence: a locked run's release_gate.json for the same
    candidate and baseline under the declaration's own gate, unchanged (sha256), whose pooled gain is clear of zero."""
    evidence = data.get('development_validation_evidence')
    if not isinstance(evidence, dict) or not evidence.get('path') or not evidence.get('sha256'):
        raise ValueError('An improvement claim names its development + validation evidence: '
                         '{"path": <a --release-gate run\'s release_gate.json>, "sha256": ...}')
    path = root / evidence['path']
    if not path.exists() or file_sha256(path) != evidence['sha256']:
        raise ValueError(f"Development + validation evidence {evidence['path']!r} is missing or changed (sha256)")
    report = json.loads(path.read_text(encoding='utf-8'))
    if (report.get('release_gate'), report.get('candidate'), report.get('baseline')) != \
            (data['release_gate'], data['candidate'], data['baseline']):
        raise ValueError(f"The evidence is not a {data['release_gate']} report for this candidate and baseline")
    if not report.get('improvement_evidence', {}).get('gain_clear_of_zero'):
        raise ValueError('An improvement claim needs the development + validation gain clear of zero first; '
                         'the evidence does not show it, so the holdout is not scored')
    return {'path': evidence['path'], 'sha256': evidence['sha256']}


def holdout_verdict_v2(records, calib, declaration, cfg, minimum=None) -> dict:
    """release-gate-v2 on the holdout a declaration names: calibration pooled across every league scored (slope
    0.90-1.10 or closer to 1 than the baseline's on the same events; bands fail only when more than 5 points off AND
    Bonferroni-clear), per-league warnings, log loss "no worse" with its power, the pick check, pick return reported,
    and the sample minimum. An improvement's development + validation gain was checked when the declaration was
    validated."""
    cand, base = declaration['candidate'], declaration['baseline']
    report = release_gate_report(calib, records, cfg, cand, base, ('holdout',), declaration['claim'],
                                 declaration['release_gate'])
    scores = fixture_scores(records, declaration['draw_sensitive_lines'])
    hold = scores.loc[scores.phase == 'holdout']
    primary = paired(hold.loc[hold.group == declaration['primary_metric']], base, cand)
    draw = paired(hold.loc[hold.group == 'AH draw-sensitive'], base, cand)
    minimum = minimum or promotion_minimums()
    enough = bool(primary and primary['fixtures'] >= minimum['fixtures'] and primary['weeks'] >= minimum['weeks'])
    return {'candidate': cand, 'baseline': base, 'release_gate': report['release_gate'],
            'claim': declaration['claim'], 'primary_metric': declaration['primary_metric'], 'primary': primary,
            'draw_sensitive': draw, 'sample_minimum': minimum, 'sample_minimum_met': enough,
            'gate': report, 'passes_holdout_gate': bool(enough and report['passes']),
            **({'development_validation_evidence': declaration['development_validation_evidence']}
               if declaration['claim'] == 'improvement' else {}),
            'next_steps': 'Passing the holdout is necessary, not sufficient: parity test and live replay follow, '
                          'then a reviewed PR.'}


# ---------------------------------------------------------------------------
# Live replay
# ---------------------------------------------------------------------------

def usable_results(records, root, coverage=None, clock=None):
    """The report's result checks: a verified source, and for Turkish T1 results the retained
    source CSV must validate (turkey_results.validate_evidence). Anything else is not scored."""
    import performance_tracking as pt
    from turkey_results import validate_evidence
    clock = clock or pd.Timestamp.now(tz='UTC')
    coverage = coverage if coverage is not None else Counter()
    output, evidence_cache = [], {}
    for record in records:
        if not isinstance(record, dict):
            continue
        try:
            if not pt.verified_result_source(record):
                raise ValueError('unverified result source')
            if record.get('league_code') == 'T1':
                validate_evidence(root, record, clock, evidence_cache=evidence_cache)
        except (OSError, ValueError, KeyError) as exc:
            coverage['result_rejected:' + str(exc)[:60]] += 1
            continue
        output.append(record)
    return output


# PR #135's markets, as events on the score grid. Draw, 12, totals, draw-no-bet
# and every non-Pinnacle offer are out of scope.
BINARY_MARKETS = {'Home win': lambda h, a: h > a, 'Away win': lambda h, a: h < a,
                  'Double Chance 1X': lambda h, a: h >= a, 'Double Chance X2': lambda h, a: h <= a}
DOUBLE_CHANCE_KEYS = {'home_draw': 'Double Chance 1X', 'draw_away': 'Double Chance X2'}
NATIVE_AH_KEYS = ('spreads', 'alternate_spreads')
OFFER_WINDOW = pd.Timedelta(hours=24)
LIVE_GROUPS = ('All offers', 'Asian handicap', 'AH draw-sensitive', 'Win', 'Double chance')
SETTLEMENT_INDEX = {(1., 0.): 0, (.5, 0.): 1, (0., 0.): 2, (0., .5): 3, (0., 1.): 4}


def scoped_offers(row, kickoff, cutoff, coverage=None):
    """The frozen row's offers in PR #135's scope: Pinnacle only; native Asian handicap
    (spreads or alternate spreads, one offer per side and line), home or away win, and
    Double Chance 1X or X2. Each must be timestamped within the 24 hours before kickoff
    and no later than the forecast (cutoff)."""
    import asian_handicap
    from price_edge_shortlist import _json_list, _price, pinnacle_quotes
    from team_research import utc
    coverage = coverage if coverage is not None else Counter()
    found = []
    h2h = pinnacle_quotes(row)['h2h']
    if h2h is not None:
        found += [{'market': 'Home win', 'group': 'Win', 'price': h2h[0], 'stamp': h2h[3]},
                  {'market': 'Away win', 'group': 'Win', 'price': h2h[2], 'stamp': h2h[3]}]
    for quote in _json_list(row.get('price_edge_quotes')):
        if isinstance(quote, dict) and quote.get('bookmaker') == 'Pinnacle' and quote.get('market') == 'double_chance':
            for key, market in DOUBLE_CHANCE_KEYS.items():
                price = _price((quote.get('prices') or {}).get(key))
                if price:
                    found.append({'market': market, 'group': 'Double chance', 'price': price,
                                  'stamp': quote.get('last_update_utc')})
    handicaps = {}
    for offer in _json_list(row.get('asian_handicap_offers')):
        if not isinstance(offer, dict) or offer.get('bookmaker') != 'Pinnacle':
            continue
        if offer.get('market_key') not in NATIVE_AH_KEYS:
            coverage['offer_out_of_scope:pinnacle ' + str(offer.get('market_key'))] += 1
            continue
        price, side = _price(offer.get('price')), offer.get('side')
        try:
            point = asian_handicap.line(offer.get('line'))
        except (ValueError, TypeError):
            point = None
        if not price or side not in ('home', 'away') or point is None:
            coverage['offer_out_of_scope:invalid handicap offer'] += 1
            continue
        item = {'market': asian_handicap.label(side, point), 'group': 'Asian handicap', 'side': side,
                'line': point, 'price': price, 'stamp': offer.get('last_update_utc'),
                'source_market': offer.get('market_key')}
        # One offer per side and line: the main-line copy wins over its alternate duplicate.
        held = handicaps.get((side, point))
        if held is None or (held['source_market'] != 'spreads' and item['source_market'] == 'spreads'):
            handicaps[(side, point)] = item
    found += handicaps.values()
    output = []
    for offer in found:
        stamp = utc(offer['stamp'])
        if pd.isna(stamp):
            reason = 'no timestamp'
        elif stamp > cutoff or stamp >= kickoff:
            reason = 'after forecast'
        elif stamp < kickoff - OFFER_WINDOW:
            reason = 'older than 24h before kickoff'
        else:
            output.append({**offer, 'stamp': stamp})
            continue
        coverage['offer_excluded:' + reason] += 1
    return output


def score_offers(identity, matrices, offers, home_goals, away_goals, draw_lines=(-.5, 0., .5)):
    """One record per offer and candidate: binary log loss for win and Double Chance, the
    five-way settlement log loss for Asian handicap (quarter lines included)."""
    from ah_close_backtest import outcome_probabilities, settle
    if any(not np.isfinite(v) or v < 0 or int(v) != v for v in (home_goals, away_goals)):
        raise ValueError('Invalid regulation score')
    draw_lines = {round(float(v), 2) for v in draw_lines}
    records = []
    for candidate, matrix in matrices.items():
        matrix = rb.matrix_value(matrix)
        h, a = np.indices(matrix.shape)
        for offer in offers:
            base = {**identity, 'candidate': candidate, 'market': offer['market'], 'market_group': offer['group'],
                    'offered_decimal_odds': offer['price'], 'offer_utc': offer['stamp'].isoformat()}
            if offer['group'] == 'Asian handicap':
                sign = 1 if offer['side'] == 'home' else -1
                masses = outcome_probabilities((sign * (h - a)).ravel(), matrix.ravel(), offer['line'])
                won, lost = settle(sign * (home_goals - away_goals), offer['line'])
                probs, outcome = np.array([masses[k] for k in rb.KINDS]), SETTLEMENT_INDEX[(float(won), float(lost))]
                base.update(handicap_side=offer['side'], handicap_line=offer['line'],
                            draw_sensitive=round(offer['line'], 2) in draw_lines)
            else:
                event = BINARY_MARKETS[offer['market']]
                p = float(matrix[event(h, a)].sum())
                probs, outcome = np.array([1 - p, p]), int(event(home_goals, away_goals))
                base.update(probability=p, won=outcome)
            records.append({**base, 'log_loss': float(-np.log(max(probs[outcome], 1e-15))),
                            'brier': float(np.sum((probs - np.eye(len(probs))[outcome]) ** 2))})
    return records


def match_scores(records) -> pd.DataFrame:
    """One log loss per verified match, candidate and group: the mean over that match's offers,
    so each match counts once toward the sample however many offers it carried."""
    columns = ['fixture_key', 'league', 'week', 'phase', 'candidate', 'group', 'log_loss', 'offers']
    if not records:
        return pd.DataFrame(columns=columns)
    frame = pd.DataFrame(records)
    sensitive = (frame['draw_sensitive'] if 'draw_sensitive' in frame else pd.Series(False, index=frame.index))
    sensitive = sensitive.fillna(False).astype(bool)
    parts = []
    for group, mask in (('All offers', frame.market_group.notna()),
                        ('Asian handicap', frame.market_group == 'Asian handicap'),
                        ('AH draw-sensitive', sensitive), ('Win', frame.market_group == 'Win'),
                        ('Double chance', frame.market_group == 'Double chance')):
        part = (frame.loc[mask].groupby(['fixture_key', 'league', 'week', 'phase', 'candidate'], as_index=False)
                .log_loss.agg(log_loss='mean', offers='count'))
        parts.append(part.assign(group=group))
    return pd.concat(parts, ignore_index=True)[columns]


def offer_counts(records) -> dict:
    """Matches and distinct offers scored, overall, per market group and per market."""
    if not records:
        return {'matches': 0, 'offers': 0, 'per_group': {}, 'per_market': {}}
    offers = pd.DataFrame(records).drop_duplicates(['fixture_key', 'market'])

    def grouped(key):
        return {name: {'matches': int(part.fixture_key.nunique()), 'offers': len(part)}
                for name, part in offers.groupby(key)}
    return {'matches': int(offers.fixture_key.nunique()), 'offers': len(offers),
            'per_group': grouped('market_group'), 'per_market': grouped('market')}


def offer_calibration(records) -> list[dict]:
    """Reliability of the binary offers (win and Double Chance) per candidate: probability deciles."""
    bins = defaultdict(list)
    for r in records:
        if r.get('market_group') in ('Win', 'Double chance'):
            p = r['probability']
            bins[(r['candidate'], r['market_group'], min(9, int(p * 10)))].append((p, r['won']))
    return [{'candidate': k[0], 'market_group': k[1], 'bin_lower': k[2] / 10, 'n': len(v),
             'mean_forecast': float(np.mean([p for p, _ in v])), 'observed_rate': float(np.mean([y for _, y in v]))}
            for k, v in sorted(bins.items())]


def live_replay(root):
    """Frozen forecasts graded exactly as the performance report grades them; one forecast
    (the latest made before the verified kickoff) stands for each verified match. Every
    in-scope offer on that forecast (scoped_offers) is scored for C (frozen research),
    M (fit to frozen Pinnacle quotes), D (cagey) and A (published grid)."""
    import narrow_margin as nm
    import performance_tracking as pt
    from price_edge_shortlist import pinnacle_quotes
    from team_research import utc
    cagey_model = nm.production_model()
    verified = pt.load_json(root / 'performance' / 'verified_results.json', {})
    coverage, latest = Counter(), {}
    results = usable_results(verified.values() if isinstance(verified, dict) else verified, root, coverage)
    for meta, rows, _ in pt.snapshots(root):
        for row in rows:
            frozen = {**row, 'snapshot_generated_utc': meta['generated_at_utc'],
                      'snapshot_captured_utc': meta['captured_at_utc']}
            final, state = pt.graded_match(frozen, results)
            if final is None:
                coverage['ungraded:' + state] += 1
                continue
            identity = (final.get('league_code'), str(final.get('match_id')))
            generated = utc(meta['generated_at_utc'])
            # The latest forecast made before the verified kickoff stands for the match.
            if identity not in latest or generated > latest[identity][0]:
                latest[identity] = (generated, frozen, final)
    records = []
    for identity, (generated, row, final) in sorted(latest.items()):
        # The kickoff the lead check used: the verified one when the result carries it.
        kickoff = utc(final.get('kickoff_utc')) if 'kickoff_utc' in final else utc(row.get('kickoff_utc'))
        offers = scoped_offers(row, kickoff, generated, coverage)
        if not offers:
            coverage['no_in_scope_offer'] += 1
            continue
        matrices, gaps = rb.archived_candidates(row, generated)
        if 'B' in matrices:
            matrices['M'] = matrices.pop('B')
            pin = pinnacle_quotes(row)
            if pin['h2h'] is not None and pin['ou25'] is not None:
                try:
                    matrices['D'] = cagey_matrix(matrices['M'], {'hda': pin['h2h'][:3], 'ou': pin['ou25'][:2]}, cagey_model)
                except (ValueError, TypeError, KeyError) as exc:
                    gaps['D'] = str(exc)
        for key, reason in gaps.items():
            coverage[key.replace('B', 'M') + ':' + reason] += 1
        date = pd.Timestamp(str(row['kickoff_utc'])[:10])
        ident = {'league': row['league'], 'date': date.date().isoformat(),
                 'week': f'{date.isocalendar().year}-W{date.isocalendar().week:02d}',
                 'fixture_key': ':'.join(identity), 'phase': 'live_replay', 'market_book': 'pinnacle'}
        if not matrices:
            coverage['no_candidate_available'] += 1
            continue
        coverage['matches_scored'] += 1
        records.extend(score_offers(ident, matrices, offers, final['home_goals'], final['away_goals']))
    coverage['verified_matches_graded'] = len(latest)
    return records, coverage


# ---------------------------------------------------------------------------
# Parity of C between the harness and the live pipeline
# ---------------------------------------------------------------------------

LIVE_LEAGUES = {'Premier League': 'EPL', 'La Liga': 'LaLiga', 'Bundesliga': 'Bundesliga', 'Serie A': 'SerieA',
                'Ligue 1': 'Ligue1', 'Eredivisie': 'Eredivisie', 'Primeira Liga': 'PrimeiraLiga',
                'Super Lig': 'SuperLig', 'Süper Lig': 'SuperLig'}
DERIVED_EVIDENCE = ('quality_review', 'rest_and_travel')  # written by enrich()/prepare(), not inputs
TRAINING_HISTORY = 'pipeline training history'
EVIDENCE_CLASSES = ('league', 'off_league_in_season', 'off_league_before_season', 'holdout_period_unchecked',
                    'double_counted')
# Holdout leagues lose their locked-period results (16 Jan - 10 Oct 2026) from every
# harness fit, so their parity is reported apart from the other leagues.
LEAGUE_GROUPS = ('holdout_leagues', 'other_domestic', 'no_football_data')


def _hda(margins) -> list[float]:
    m = {int(d): float(p) for d, p in margins.items()}
    return [sum(p for d, p in m.items() if d > 0), m.get(0, 0.), sum(p for d, p in m.items() if d < 0)]


def _max_gap(a, b) -> float:
    return max(abs(float(a.get(k, 0.)) - float(b.get(k, 0.))) for k in set(a) | set(b))


def _result_key(r):
    from team_research import name, utc
    return utc(r.get('date')).date().isoformat(), name(r.get('home')), name(r.get('away'))


def _used_rows(inputs, evidence, cutoff, side, version=None):
    """The ten results prepare() keeps for one side, under the forecast's research version.

    Like prepare(), all pre-kickoff evidence is dropped when any source was observed after the cutoff.
    """
    from team_research import VERSION, decode, form_rows, history_name, observed_by, research_evidence
    version = version or VERSION
    history = decode(inputs.get('research_history_json'))
    rows = list(history.get(side, []))
    if observed_by(evidence, cutoff):
        rows += research_evidence(evidence).get('recent', {}).get(side, [])
    return form_rows(inputs.get(side + '_team'), rows, cutoff, version, history_name(history, side, version))


def _team_day(r, team):
    """(day, team, venue side, home goals, away goals): identifies a result whatever the opponent is called."""
    from team_research import name, utc
    side = 'home' if name(r.get('home')) == name(team) else 'away'
    return utc(r.get('date')).date().isoformat(), name(team), side, int(r['home_goals']), int(r['away_goals'])


def league_index(history):
    """Lookup for _classify. Build it from the holdout-free history (training_rows), never the full files."""
    results = set()
    for d, h, a, hg, ag in zip(history.Date, history.HomeTeam, history.AwayTeam, history.FTHG, history.FTAG):
        for team in (h, a):
            results.add(_team_day({'date': d, 'home': h, 'away': a, 'home_goals': hg, 'away_goals': ag}, team))
    starts = {}
    if len(history):
        for year in range(history.Date.min().year, history.Date.max().year + 1):
            later = history.Date.loc[history.Date >= pd.Timestamp(f'{year}-07-01')]
            if len(later):
                starts[year] = later.min()
    return results, starts


def _classify(r, team, league_results, season_starts, locked=None):
    """League result in the football-data file (matched on day +/- 1, team, venue and
    score, since ESPN and the files name opponents differently), or a game they don't have.

    `locked(date)` is true inside a holdout league's holdout window. The lookup has no
    results there, so those rows can't be checked and are counted apart.
    """
    from team_research import utc
    day, key, side, hg, ag = _team_day(r, team)
    days = {day, *[(utc(r['date']) + pd.Timedelta(days=k)).date().isoformat() for k in (-1, 1)]}
    if any((d, key, side, hg, ag) in league_results for d in days):
        return 'league'
    date = utc(r['date']).tz_convert(None)
    if locked is not None and locked(date):
        return 'holdout_period_unchecked'
    start = season_starts.get(date.year if date.month >= 7 else date.year - 1)
    return 'off_league_before_season' if start is not None and date < start else 'off_league_in_season'


def _double_counted(rows, team) -> int:
    """Rows kept twice because two sources name the same match differently (research v1 only)."""
    seen = Counter(_team_day(r, team) for r in rows)
    return sum(n - 1 for n in seen.values() if n > 1)


def _parity_summary(frame) -> dict:
    """Summary of a set of parity rows. A missing column reads as a typed all-zero Series."""
    def col(name, dtype=float):
        if name in frame:
            return frame[name]
        return pd.Series(None if dtype is object else 0, index=frame.index, dtype=dtype)

    def stats(name, rows):
        values = rows[name].dropna() if name in rows else pd.Series(dtype=float)
        return {'matches': int(len(values)), 'mean': float(values.mean()) if len(values) else None,
                'max': float(values.max()) if len(values) else None}

    def positive(name, rows=frame):
        values = rows[name] if name in rows else pd.Series(0, index=rows.index, dtype=float)
        return values.fillna(0) > 0

    compared = frame.loc[col('harness_compared', bool).fillna(False).astype(bool)]
    return {
        'forecasts': int(len(frame)),
        'research_versions': {str(k): int(v) for k, v in col('research_version', object).dropna().value_counts().items()},
        'same_inputs': {**stats('same_inputs_max_abs_diff', frame),
                        'identical_within_1e-12': bool((col('same_inputs_max_abs_diff') <= 1e-12).all())},
        'evidence_effect_1x2': {**stats('evidence_effect_1x2_max_abs', frame),
                                'matches_changed': int((col('evidence_effect_1x2_max_abs') > 1e-12).sum())},
        'evidence_rows_used': {k: int(col('evidence_rows_used_' + k).fillna(0).sum()) for k in EVIDENCE_CLASSES},
        'matches_with_double_counted_rows': int(positive('evidence_rows_used_double_counted').sum()),
        'matches_using_off_league_rows': int((positive('evidence_rows_used_off_league_in_season')
                                              | positive('evidence_rows_used_off_league_before_season')).sum()),
        'live_goal_rate_features': {str(k): int(v) for k, v in
                                    col('live_goal_rate_features', object).dropna().value_counts().items()},
        'live_bbs_applied': int(col('live_bbs_applied', bool).fillna(False).astype(bool).sum()),
        'c6': {
            'forecasts_frozen_v5': int(col('research_version', object).isin(C6_PARITY_VERSIONS).sum()),
            'forecasts_with_v5': int(col('c6_same_inputs_max_abs_diff').notna().sum()),
            'same_inputs': {**stats('c6_same_inputs_max_abs_diff', frame),
                            'identical_within_1e-12': bool((col('c6_same_inputs_max_abs_diff').dropna() <= 1e-12).all())},
            'same_inputs_harness_fit': {
                **stats('c6_same_inputs_harness_fit_max_abs_diff', compared),
                'identical_within_1e-12': bool((col('c6_same_inputs_harness_fit_max_abs_diff').dropna() <= 1e-12).all())},
            'harness_vs_live_1x2_max_abs': stats('harness_vs_live_c6_1x2_max_abs', compared),
            'input_gap_same_fit_1x2_max_abs': stats('harness_vs_live_c6_same_fit_1x2_max_abs', compared),
            'fit_effect_1x2_max_abs': stats('c6_fit_effect_1x2_max_abs', compared),
            'fit_max_abs_diff': stats('c6_fit_max_abs_diff', compared),
            'live_minus_harness_fit': {k: stats(f'c6_{k}_live_minus_harness_fit', compared)
                                       for k in ('rho', 'delta', 'slope')},
            'matches_fit_origin_differs': int(col('c6_fit_origin_differs', bool).fillna(False).astype(bool).sum()),
            'matches_harness_fit_missing': int(col('c6_harness_fit_missing', bool).fillna(False).astype(bool).sum())},
        'harness_vs_live': {
            '1x2_max_abs': stats('harness_vs_live_1x2_max_abs', compared),
            'lambda_max_abs': stats('lambda_max_abs_diff', compared),
            'history_days_stale': stats('harness_history_days_stale', compared),
            'training_end': sorted(compared['harness_training_end'].dropna().unique().tolist())
            if 'harness_training_end' in compared else [],
            'matches_history_differs': int((positive('history_rows_only_live', compared)
                                            | positive('history_rows_only_harness', compared)).sum())},
    }


C6_PARITY_VERSIONS = ('team-form-research-v5',)  # = team_research.C6_VERSIONS (asserted in research_parity)


def research_parity(root, cache, cfg):
    """Release-gate parity for C, on every frozen live forecast that carries research.

    Compares probabilities only; no result is scored. Harness fits and the league
    lookup use only holdout-free history (training_rows), as in a locked run. So the
    harness has no results for the holdout leagues from 16 Jan - 10 Oct 2026, and their
    parity is reported separately (summary['by_group']['holdout_leagues']).

      same_inputs      the shared research step (team_research.prepare + research_grid),
                       fed the live row's own frozen inputs under the research version
                       it was frozen with, must reproduce the frozen live probabilities.
                       It does not show the harness inputs match live.
      evidence_effect  live minus live without pre-kickoff evidence: what the ESPN and
                       Understat rows add. The harness never has them.
      harness          C exactly as the historical harness computes it for that match
                       (fold refit on football-data, no BBS, history to the fold origin),
                       with its inputs compared field by field against the live row.
      c6               research v5 (C6), on every domestic forecast: live v5 (the frozen numbers of a
                       v5 forecast; otherwise v5 recomputed from the frozen inputs, its fit taken from
                       the live fit file for the research day) against the harness's C6 code
                       (c6_matrix) fed live's goal rates and fit (same inputs: must be identical), and
                       against the harness's own C6 for that match (its goal rates, and its walk-forward
                       fit for the fold holding the kickoff). Two fits: the live fit uses every result
                       before its origin, holdout period included; the harness's fit is holdout-free
                       (the tested fit). They differ by design since 14 Nov 2026, so the gap is split
                       into the input gap (both on the harness's fit), the fit effect (live's goal
                       rates under the live fit against the harness's fit) and the total. The same-
                       inputs check also runs on the harness's fit. UCL/UEL stay v4.
    """
    import copy
    import performance_tracking as pt
    from asian_handicap import margins as margin_json
    from football_value_pipeline_v2_standalone import DixonColesModel
    from team_research import (C6_VERSIONS, LEGACY_VERSION, V4_VERSION, VERSION as LIVE_VERSION, decode,
                               form_history, name, prepare, research_grid, research_inputs, research_version, utc)
    assert tuple(C6_VERSIONS) == C6_PARITY_VERSIONS
    latest = {}
    for meta, rows, _ in pt.snapshots(root):
        for row in rows:
            research = decode(row.get('team_research_json'))
            stamp = utc(research.get('observed_at_utc'))
            if not research.get('margin_distribution') or pd.isna(stamp):
                continue
            key = (str(row.get('league')), name(row.get('home_team')), name(row.get('away_team')), str(row.get('kickoff_utc')))
            if key not in latest or stamp > latest[key][0]:
                latest[key] = (stamp, row, research)
    profile = cfg['production_v2']
    load_cfg = {**cfg, 'test_end_exclusive': cfg['end_exclusive']}
    histories, models, matches, coverage, c6_fits = {}, {}, [], Counter(), {}
    for key, (stamp, row, research) in sorted(latest.items()):
        inputs = research_inputs(row)
        evidence = copy.deepcopy(research.get('evidence', {}))
        for k in DERIVED_EVIDENCE:
            evidence.pop(k, None)
        live = research['margin_distribution']
        version = research.get('version', LEGACY_VERSION)
        frozen_fit = research.get('c6_fit')
        same = prepare(row, stamp, copy.deepcopy(evidence), version=version, c6_fit=frozen_fit)
        # Live without pre-kickoff evidence, under the frozen version for v5 forecasts (v4 before them, as until v5).
        bare = (prepare(row, stamp, version=version, c6_fit=frozen_fit) if version in C6_VERSIONS
                else prepare(row, stamp, version=V4_VERSION))
        # Live v5: the frozen v5 forecast itself, or v5 recomputed from the frozen inputs of an older one.
        live_v5 = None
        if research_version(key[0], LIVE_VERSION) in C6_VERSIONS:
            live_v5 = research if version in C6_VERSIONS else prepare(row, stamp, copy.deepcopy(evidence),
                                                                     version=LIVE_VERSION)
        league = LIVE_LEAGUES.get(key[0])
        group = ('no_football_data' if league is None else
                 'holdout_leagues' if league in cfg['holdout_leagues'] else 'other_domestic')
        record = {'league': key[0], 'league_group': group, 'home_team': row.get('home_team'),
                  'away_team': row.get('away_team'), 'kickoff_utc': key[3], 'research_observed_utc': stamp.isoformat(),
                  'research_version': version,
                  'same_inputs_max_abs_diff': _max_gap(live, same.get('margin_distribution') or {}),
                  'evidence_effect_1x2_max_abs': max(abs(a - b) for a, b in zip(_hda(live), _hda(bare['margin_distribution']))),
                  'live_lambda_home': float(row['lambda_home']), 'live_lambda_away': float(row['lambda_away']),
                  'live_goal_rate_features': row.get('goal_rate_features_used'),
                  'live_bbs_applied': str(row.get('bbs_statistics_applied')).lower() == 'true',
                  'harness_compared': False}
        if live_v5 is not None and live_v5.get('margin_distribution') and live_v5.get('c6_fit'):
            through_harness = json.loads(margin_json(c6_matrix(live_v5['goal_rates'], live_v5['c6_fit'])))
            record.update(c6_live_origin=live_v5['c6_fit']['origin'], c6_live_fit_stale=live_v5['c6_fit']['stale'],
                          c6_same_inputs_max_abs_diff=_max_gap(live_v5['margin_distribution'], through_harness),
                          live_c6_p_home=_hda(live_v5['margin_distribution'])[0])
        if league is None:
            coverage['no_football_data_file:' + key[0]] += 1
            matches.append(record)
            continue
        if league not in histories:
            data, _, _ = hb.load_history(Path(cache), league, load_cfg)
            history = training_rows(data, league, cfg, False)
            histories[league] = (history, *league_index(history))
        history, league_results, season_starts = histories[league]

        def locked(date, league=league):
            return phase(date, league, cfg) == 'holdout'
        # Off-league games actually used in the live ten-match form.
        used = Counter()
        for side in ('home', 'away'):
            team = inputs[side + '_team']
            rows = _used_rows(inputs, evidence, stamp, side, version)
            used['double_counted'] += _double_counted(rows, team)
            for r in rows:
                if r.get('source') != TRAINING_HISTORY:
                    used[_classify(r, team, league_results, season_starts, locked)] += 1
        record.update({'evidence_rows_used_' + k: used[k] for k in EVIDENCE_CLASSES})
        kickoff = utc(row['kickoff_utc']).tz_convert(None).normalize()
        bounds = {b for w in fold_windows(cfg, kickoff + pd.Timedelta(days=1)) for b in w}
        origin = max(b for b in bounds if b <= kickoff)
        if (league, origin) not in models:
            train = history.loc[history.Date < origin]
            models[(league, origin)] = (train, DixonColesModel(
                half_life_days=profile['half_life_days'], l2=cfg['baseline_l2'], max_goals=cfg['max_goals'],
                shot_features=profile['shot_features']).fit(train.copy(), as_of=origin))
        train, model = models[(league, origin)]
        teams = (row.get('model_home_team'), row.get('model_away_team'))
        if not all(t in model.teams for t in teams):
            coverage['harness_team_unresolved'] += 1
            matches.append(record)
            continue
        fd_row = pd.Series({'HomeTeam': teams[0], 'AwayTeam': teams[1]})
        context_h, _, info = research_context(fd_row, train, origin, model)
        matrix = rb.matrix_value(research_grid(context_h['goal_rates']))  # = research_matrix
        harness = json.loads(margin_json(matrix))
        if 'c6_same_inputs_max_abs_diff' in record:
            fit_h = c6_fits.setdefault('windows', c6_harness_fits()).get(origin.date().isoformat())
            live_fit = live_v5['c6_fit']
            record.update(c6_harness_origin=origin.date().isoformat(),
                          c6_fit_origin_differs=live_fit['origin'] != origin.date().isoformat(),
                          c6_harness_fit_missing=fit_h is None)
            if fit_h is not None:
                harness_c6 = json.loads(margin_json(c6_matrix(context_h['goal_rates'], fit_h)))
                # Live's goal rates on the harness's (tested) fit, live code and harness code.
                live_on_h = prepare(row, stamp, copy.deepcopy(evidence), version=LIVE_VERSION, c6_fit=fit_h)
                live_on_h_harness = json.loads(margin_json(c6_matrix(live_v5['goal_rates'], fit_h)))
                live_hda = _hda(live_v5['margin_distribution'])
                record.update(c6_fit_max_abs_diff=max(abs(float(live_fit[k]) - float(fit_h[k]))
                                                      for k in ('rho', 'delta', 'slope')),
                              **{f'c6_{k}_live_minus_harness_fit': float(live_fit[k]) - float(fit_h[k])
                                 for k in ('rho', 'delta', 'slope')},
                              c6_same_inputs_harness_fit_max_abs_diff=_max_gap(
                                  live_on_h.get('margin_distribution') or {}, live_on_h_harness),
                              c6_fit_effect_1x2_max_abs=max(abs(a - b) for a, b in zip(
                                  live_hda, _hda(live_on_h_harness))),
                              harness_vs_live_c6_same_fit_1x2_max_abs=max(abs(a - b) for a, b in zip(
                                  _hda(live_on_h_harness), _hda(harness_c6))),
                              harness_vs_live_c6_1x2_max_abs=max(abs(a - b) for a, b in zip(
                                  live_hda, _hda(harness_c6))),
                              harness_c6_p_home=_hda(harness_c6)[0])
        live_history = decode(row.get('research_history_json'))
        fd_history = form_history(train, teams[0], teams[1], utc(origin))
        record.update(
            harness_compared=True, harness_origin=origin.date().isoformat(),
            harness_training_end=train.Date.max().date().isoformat(),
            harness_history_days_stale=int((stamp.tz_convert(None).normalize() - origin).days),
            harness_lambda_home=info['lambda_home'], harness_lambda_away=info['lambda_away'],
            lambda_max_abs_diff=max(abs(float(row['lambda_home']) - info['lambda_home']),
                                    abs(float(row['lambda_away']) - info['lambda_away'])),
            history_rows_only_live=sum(len({_result_key(r) for r in live_history.get(s, [])}
                                           - {_result_key(r) for r in fd_history[s]}) for s in ('home', 'away')),
            history_rows_only_harness=sum(len({_result_key(r) for r in fd_history[s]}
                                              - {_result_key(r) for r in live_history.get(s, [])}) for s in ('home', 'away')),
            harness_vs_live_1x2_max_abs=max(abs(a - b) for a, b in zip(_hda(live), _hda(harness))),
            live_p_home=_hda(live)[0], harness_p_home=_hda(harness)[0])
        coverage['harness_compared'] += 1
        matches.append(record)
    frame = pd.DataFrame(matches)
    groups = frame['league_group'] if 'league_group' in frame else pd.Series(index=frame.index, dtype=object)
    summary = {**_parity_summary(frame), 'coverage': dict(coverage),
               'holdout_leagues': list(cfg['holdout_leagues']),
               'by_group': {g: _parity_summary(frame.loc[groups.eq(g)]) for g in LEAGUE_GROUPS},
               'note': ('same_inputs shows the shared research step is identical given the same inputs. Harness '
                        'and live inputs do not match yet (ESPN form, goal rates): see the measured gap. Harness '
                        'fits for the holdout leagues exclude their 16 Jan - 10 Oct 2026 results. c6: live research '
                        'v5 through the harness C6 code on the same goal rates and fit (same_inputs, also on the '
                        "harness's fit), and against the harness C6 (its goal rates and the walk-forward fit of the "
                        'fold holding the kickoff); live uses the fit window opening on or before the research day. '
                        "The live fit includes the holdout period's results and the harness's fit does not, by "
                        'design (Paul, 14 Nov 2026): input_gap_same_fit puts both on the harness fit, fit_effect is '
                        "live's goal rates under the live fit minus under the harness fit.")}
    return summary, frame


def ce3n_harness_matrix(ce_rates, fit):
    """CE3n's grid as the harness computes it (european_candidates.build then european_candidate_records) for CE's
    goal rates under one window's factors and the two teams' strengths: the harness code path, for parity."""
    import european_candidates as ec
    from team_research import research_grid
    rates = [float(v) for v in ce_rates]
    if (fit['factors'].get('status') == 'fitted' and (fit.get('home') or {}).get('strength') is not None
            and (fit.get('away') or {}).get('strength') is not None):
        pair = {side: ({fit['kind']: tuple(fit[side]['strength'])}, fit[side]['league']) for side in ('home', 'away')}
        rates = ec.blended_rates(rates, ec.domestic_rates(pair, fit['factors'], fit['competition'], fit['kind']),
                                 fit['weight'])
    return rb.matrix_value(research_grid(rates))


def research_ce3n_parity(root, cache, cfg):
    """Release parity for research v6 (CE3n, UCL/UEL) on the latest live forecast of every European fixture with
    research. Probabilities only: no result is scored.

      same_inputs        live v6 (the frozen v6 numbers, or v6 recomputed from the frozen inputs of an older
                         forecast, its fit from the live fit file for the research day) against the harness's
                         CE3n code (ce3n_harness_matrix) fed live's CE goal rates and the same fit: must be
                         identical. Also on the tested fit (research_ce3n_fits.json).
      harness            CE3n exactly as the harness computes it for that match: CE's goal rates from the fold's
                         Dixon-Coles fit on the backfilled and cached European results before the fold origin and
                         the competition's own ten-match form (european_matrices), blended under the fit window of
                         the fold holding the kickoff. Two bases: tested (European holdout results left out of the
                         training, as in a locked run, on the tested fit) and live (every European result before
                         the origin, on the live fit; nothing scored).
    The gap is split into the input gap (harness against live, same fit; mostly CE's goal rates: live trains UCL from
    2023/24 and UEL from 2022/23 and adds ESPN form), the fit effect (live's goal rates under the live fit against
    the tested fit) and the total (live against the harness on the tested basis)."""
    import copy
    import performance_tracking as pt
    import research_ce3n as ce3n
    import european_results as er
    from asian_handicap import margins as margin_json
    from football_value_pipeline_v2_standalone import DixonColesModel
    from team_research import CE3N_VERSION, CE3N_VERSIONS, EUROPEAN_COMPETITIONS, LEGACY_VERSION, decode, name, prepare, utc
    latest = {}
    for meta, rows, _ in pt.snapshots(root):
        for row in rows:
            if str(row.get('league')) not in EUROPEAN_COMPETITIONS:
                continue
            research = decode(row.get('team_research_json'))
            stamp = utc(research.get('observed_at_utc'))
            if not research.get('margin_distribution') or pd.isna(stamp):
                continue
            key = (str(row.get('league')), name(row.get('home_team')), name(row.get('away_team')), str(row.get('kickoff_utc')))
            if key not in latest or stamp > latest[key][0]:
                latest[key] = (stamp, row, research)
    e = cfg['european']
    end = pd.Timestamp(e['end_exclusive'])
    profile = cfg['production_v2']
    data, models, out, coverage = {}, {}, [], Counter()

    def gap(a, b):
        return max(abs(x - y) for x, y in zip(_hda(a), _hda(b)))

    for key, (stamp, row, research) in sorted(latest.items()):
        evidence = copy.deepcopy(research.get('evidence', {}))
        for k in DERIVED_EVIDENCE:
            evidence.pop(k, None)
        version = research.get('version', LEGACY_VERSION)
        live = research if version in CE3N_VERSIONS else prepare(row, stamp, copy.deepcopy(evidence), version=CE3N_VERSION)
        competition = ce3n.COMPETITIONS[key[0]]
        record = {'league': key[0], 'competition': competition, 'home_team': row.get('home_team'),
                  'away_team': row.get('away_team'), 'kickoff_utc': key[3], 'research_observed_utc': stamp.isoformat(),
                  'research_version': version, 'harness_compared': False}
        fit = live.get('ce3n_fit')
        if not live.get('margin_distribution') or not fit:
            coverage['no_live_v6:' + '; '.join(w for w in live.get('warnings', []) if 'CE3n' in w)[:80]] += 1
            out.append(record)
            continue
        ce_rates = live['ce3n']['ce_goal_rates']
        teams = {side: (row.get(side + '_team'), fit[side]['european_name']) for side in ('home', 'away')}
        fit_t = ce3n.fit_for(stamp, key[0], *teams.values(), path=ce3n.HARNESS_FITS)
        live_t = prepare(row, stamp, copy.deepcopy(evidence), version=CE3N_VERSION, ce3n_fit=fit_t)
        record.update(
            live_origin=fit['origin'], live_fit_stale=fit['stale'], domestic_used_live=live['ce3n']['domestic_used'],
            home_league=fit['home']['league'], away_league=fit['away']['league'],
            home_european_name=fit['home']['european_name'], away_european_name=fit['away']['european_name'],
            same_inputs_max_abs_diff=_max_gap(live['margin_distribution'],
                                              json.loads(margin_json(ce3n_harness_matrix(ce_rates, fit)))),
            same_inputs_tested_fit_max_abs_diff=_max_gap(live_t['margin_distribution'],
                                                         json.loads(margin_json(ce3n_harness_matrix(ce_rates, fit_t)))),
            fit_effect_1x2_max_abs=gap(live['margin_distribution'], live_t['margin_distribution']),
            live_ce3n_p_home=_hda(live['margin_distribution'])[0],
            live_ce_p_home=_hda(live['shadow_v4']['margin_distribution'])[0],
            live_vs_ce_1x2_max_abs=gap(live['margin_distribution'], live['shadow_v4']['margin_distribution']))
        names = [fit['home']['european_name'], fit['away']['european_name']]
        kickoff = utc(row['kickoff_utc']).tz_convert(None)
        bounds = {b for w in fold_windows(e, kickoff.normalize() + pd.Timedelta(days=1)) for b in w}
        origin = max(b for b in bounds if b <= kickoff)
        if competition not in data:
            data[competition] = er.load_with_backfill(cache, competition, end)
        harness = {}
        for basis, include in (('tested', False), ('live', True)):
            history = european_training_rows(data[competition], competition, cfg, include)
            if (competition, origin, basis) not in models:
                train = history.loc[history.Date < origin]
                models[(competition, origin, basis)] = (train, DixonColesModel(
                    half_life_days=profile['half_life_days'], l2=cfg['baseline_l2'], max_goals=cfg['max_goals'],
                    shot_features=profile['shot_features']).fit(train.copy(), as_of=origin))
            train, model = models[(competition, origin, basis)]
            if not all(isinstance(t, str) and t in model.teams for t in names):
                coverage[f'harness_team_unresolved:{basis}'] += 1
                continue
            _, info = european_matrices(pd.Series({'HomeTeam': names[0], 'AwayTeam': names[1]}), train, origin, model)
            path = ce3n.HARNESS_FITS if basis == 'tested' else ce3n.FITS
            fit_h = ce3n.fit_for(pd.Timestamp(origin, tz='UTC'), key[0], *teams.values(), path=path)
            harness[basis] = (info['research_goal_rates'], fit_h,
                              json.loads(margin_json(ce3n_harness_matrix(info['research_goal_rates'], fit_h))))
            record.update({f'harness_{basis}_origin': fit_h['origin'],
                           f'harness_{basis}_training_matches': int(len(train)),
                           f'harness_{basis}_ce_rate_max_abs_diff': max(abs(a - b) for a, b in zip(
                               info['research_goal_rates'], ce_rates)),
                           f'harness_{basis}_domestic_used': ce3n.domestic_used(fit_h),
                           f'harness_{basis}_ce3n_p_home': _hda(harness[basis][2])[0]})
        if 'tested' in harness:
            _, fit_h, grid_h = harness['tested']
            record.update(harness_compared=True, fit_origin_differs=fit_t['origin'] != fit_h['origin'],
                          input_gap_tested_fit_1x2_max_abs=gap(live_t['margin_distribution'], grid_h),
                          total_gap_1x2_max_abs=gap(live['margin_distribution'], grid_h))
        if 'live' in harness:
            record.update(input_gap_live_fit_1x2_max_abs=gap(live['margin_distribution'], harness['live'][2]))
        coverage['compared'] += bool(harness)
        out.append(record)
    frame = pd.DataFrame(out)

    def stats(column, rows=frame):
        values = rows[column].dropna() if column in rows else pd.Series(dtype=float)
        return {'matches': int(len(values)), 'mean': float(values.mean()) if len(values) else None,
                'max': float(values.max()) if len(values) else None}

    def identical(column):
        values = frame[column].dropna() if column in frame else pd.Series(dtype=float)
        return bool(len(values) and (values <= 1e-12).all())

    def section(rows):
        return {'fixtures': int(len(rows)),
                'domestic_used_live': int(rows['domestic_used_live'].fillna(False).astype(bool).sum())
                if 'domestic_used_live' in rows else 0,
                'live_vs_ce_1x2_max_abs': stats('live_vs_ce_1x2_max_abs', rows),
                'input_gap_tested_fit_1x2_max_abs': stats('input_gap_tested_fit_1x2_max_abs', rows),
                'input_gap_live_fit_1x2_max_abs': stats('input_gap_live_fit_1x2_max_abs', rows),
                'fit_effect_1x2_max_abs': stats('fit_effect_1x2_max_abs', rows),
                'total_gap_1x2_max_abs': stats('total_gap_1x2_max_abs', rows),
                'ce_goal_rate_gap_tested': stats('harness_tested_ce_rate_max_abs_diff', rows),
                'ce_goal_rate_gap_live': stats('harness_live_ce_rate_max_abs_diff', rows)}
    summary = {
        'forecasts': int(len(frame)),
        'research_versions': ({str(k): int(v) for k, v in frame['research_version'].value_counts().items()}
                              if len(frame) else {}),
        'same_inputs': {**stats('same_inputs_max_abs_diff'), 'identical_within_1e-12': identical('same_inputs_max_abs_diff')},
        'same_inputs_tested_fit': {**stats('same_inputs_tested_fit_max_abs_diff'),
                                   'identical_within_1e-12': identical('same_inputs_tested_fit_max_abs_diff')},
        'matches_fit_origin_differs': int(frame['fit_origin_differs'].fillna(False).astype(bool).sum())
        if 'fit_origin_differs' in frame else 0,
        'all': section(frame),
        'by_competition': {c: section(frame.loc[frame['competition'].eq(c)]) for c in ('UCL', 'UEL')} if len(frame) else {},
        'coverage': dict(coverage),
        'note': ('same_inputs: live research v6 through the harness CE3n code on the same CE goal rates and fit (also '
                 "on the tested fit). Harness CE3n: its own CE goal rates (backfilled European history, no ESPN) under "
                 'the fit window of the fold holding the kickoff; tested basis leaves the European holdout out of '
                 'training and uses the tested fit, live basis trains on every earlier result and uses the live fit. '
                 'Probabilities only, no result scored.')}
    return summary, frame


# ---------------------------------------------------------------------------
# European results (UCL, UEL): results-only test matches
# ---------------------------------------------------------------------------
# No historical European prices are cached, so there is no market reference (M, D, A)
# and no market bar: candidates are scored against the result only. Periods, the
# European holdout and its ledger are in cfg['european'].

EUROPEAN_CANDIDATES = {
    'CE': 'European baseline: the research model team_form_poisson_v1 exactly as live runs it for UCL and UEL '
          "today: Dixon-Coles goal rates and ten-match form from the competition's own European results before "
          'the fold origin (uses no odds and no domestic results)',
    'CE2': "CE's home/away split rescaled by a slope fitted walk-forward on CE's own earlier European forecasts "
           '(european_candidates; per competition only when each competition has 1,000 earlier decided matches, '
           'otherwise pooled; neutral below 300)',
    'CE2p': 'Context: CE2 always pooled over UCL and UEL',
    'CE2c': 'Context: CE2 always fitted per competition',
    'CE3': "CE's goal rates blended (domestic weight 0.85) with domestic research strength (league Dixon-Coles and "
           'last-ten form, Understat xG where it exists) put on the European scale by league-strength factors fitted '
           'walk-forward on earlier European results; CE exactly where a team has no domestic form',
    'CE3n': 'Context: CE3 with goals-only domestic form (no xG)',
    'CE4': "CE3 followed by CE2's calibration, the slope refitted on CE3's own earlier forecasts",
}
# Everything that can change a European score: the European setup fingerprint hashes these files,
# the config and every cached European result file, so a frozen setup is evaluated once per candidate.
EUROPEAN_SETUP_FILES = ('evaluation_harness.py', 'european_results.py', 'research_backtest.py', 'team_research.py',
                        'score_probability.py', 'football_value_pipeline_v2_standalone.py', 'europa_training.py',
                        'ucl_training.py', 'match_scores.py', 'scripts/europa_research.py', 'ah_close_backtest.py',
                        'asian_handicap.py', 'evaluation_harness_config.json', 'docs/audits/europa-team-aliases.json',
                        'european_backfill.py', 'docs/audits/european-backfill-aliases.json',
                        'european_candidates.py', 'research_sharpen.py', 'understat_history.py',
                        'understat_team_aliases.json', 'historical_benchmark.py', 'result_dates.py', 'shot_features.py',
                        'docs/audits/european-domestic-aliases.json', 'docs/audits/european-reviewed-aliases.json',
                        'benchmark_promotion_rules.json')


def european_phase(date, competition, cfg) -> str:
    e = cfg['european']
    date = pd.Timestamp(date)
    if date < pd.Timestamp(e.get('development_start', {}).get(competition, e['test_start'])):
        return 'warm_up'
    if date >= pd.Timestamp(e['holdout_start']):
        locked = competition in e['holdout_competitions'] and date < pd.Timestamp(e['holdout_end_exclusive'])
        return 'holdout' if locked else 'retrospective'
    return 'validation' if date >= pd.Timestamp(e['development_end']) else 'development'


def european_training_rows(data, competition, cfg, include_holdout):
    """Locked runs never train on European holdout results, so no diagnostic can carry them."""
    if include_holdout:
        return data
    locked = data.Date.map(lambda d: european_phase(d, competition, cfg) == 'holdout')
    return data.loc[~locked]


def european_ledger(cfg) -> Path:
    return Path(__file__).parent / cfg['european']['holdout_ledger']


def european_matrices(row, train, origin, model):
    """CE for one European match: the shared research step (team_research.prepare + research_grid) on the
    fold's Dixon-Coles goal rates and the competition's own history before the origin. Never odds. CE's goal
    rates go out in info['research_goal_rates'] for CE2-CE4."""
    from team_research import research_grid
    context, _, info = research_context(row, train, origin, model)
    matrix = rb.matrix_value(research_grid(context['goal_rates']))
    return {'CE': matrix}, {**info, 'research_goal_rates': [float(v) for v in context['goal_rates']]}


def evaluate_european(competition, cache, cfg, include_holdout=False, keep=None, data=None, fit_rows=False):
    """Walk-forward CE for one competition: 14-day folds, the live model settings (half-life, L2, max goals,
    shots; BBS off, as it is not applied live for UCL or UEL), refit on the competition's results before
    each origin. Locked runs skip every European holdout match and never train on one; a holdout run
    scores ONLY holdout matches, and only the candidates in `keep`. `data` replaces the cached results
    (tests only).

    Also returns, for CE2-CE4 (european_candidates): `research`, CE's goal rates for every forecast (scored, or,
    in a holdout run with `fit_rows`, unscored so the walk-forward fits can learn from earlier matches), and
    `factor_rows`, every result the league-strength factors may train on (warm-up included; never a locked
    holdout result)."""
    from football_value_pipeline_v2_standalone import DixonColesModel
    import european_results as er
    e = cfg['european']
    end = pd.Timestamp(e['end_exclusive'])
    if data is None:
        data = er.load_with_backfill(cache, competition, end)
    data = data.loc[data.Date < end].sort_values('Date', kind='stable').reset_index(drop=True)
    profile = cfg['production_v2']
    history = european_training_rows(data, competition, cfg, include_holdout)
    records, folds, coverage, calib, research, factor_rows = [], [], Counter(), [], [], []
    for origin, stop in fold_windows(e, end):
        train = history.loc[history.Date < origin]
        test = data.loc[(data.Date >= origin) & (data.Date < stop)]
        if test.empty:
            continue
        model = None
        for _, row in test.iterrows():
            name = european_phase(row.Date, competition, cfg)
            date = row.Date
            key = '|'.join((competition, date.date().isoformat(), row.HomeTeam, row.AwayTeam))
            if not (name == 'holdout' and not include_holdout):
                factor_rows.append({'fixture': key, 'competition': competition, 'date': date, 'origin': origin,
                                    'home': row.HomeTeam, 'away': row.AwayTeam,
                                    'home_goals': row.FTHG, 'away_goals': row.FTAG})
            if name == 'warm_up':
                coverage[competition + ':warm_up'] += 1  # training only, never scored
                continue
            if name == 'holdout' and not include_holdout:
                coverage[competition + ':locked_holdout'] += 1
                continue
            scored = True
            if include_holdout and name != 'holdout':
                coverage[competition + ':outside_holdout_run'] += 1
                if not fit_rows:
                    continue
                scored = False  # not scored in a holdout run; CE2-CE4's walk-forward fits learn from it
            if len(train) < e['min_train']:
                coverage[f'{competition}:{name}:insufficient_training'] += 1
                continue
            if model is None:
                if train.Date.max() >= origin:
                    raise ValueError('Training reaches prediction origin')
                model = DixonColesModel(half_life_days=profile['half_life_days'], l2=cfg['baseline_l2'],
                                        max_goals=cfg['max_goals'], shot_features=profile['shot_features']).fit(train.copy(), as_of=origin)
                folds.append({'competition': competition, 'origin': origin.date().isoformat(),
                              'end_exclusive': stop.date().isoformat(), 'training_end': train.Date.max().isoformat(),
                              'training_matches': len(train)})
            if row.HomeTeam not in model.teams or row.AwayTeam not in model.teams:
                # Live excludes a fixture with a team that has no earlier match (no league-average fallback).
                coverage[f'{competition}:{name}:team without earlier {competition} match'] += 1
                continue
            try:
                matrices, info = european_matrices(row, train, origin, model)
            except (RuntimeError, ValueError) as exc:
                # The fold's own Dixon-Coles grid is invalid (rho at its bound with very large goal rates):
                # no forecast can be made, live or here.
                coverage[f'{competition}:{name}:no forecast: {exc}'] += 1
                continue
            identity = {'league': competition, 'date': date.date().isoformat(),
                        'week': f'{date.isocalendar().year}-W{date.isocalendar().week:02d}',
                        'fixture_key': key, 'phase': name, 'stage_group': row.stage_group, 'market_book': ''}
            research.append({'identity': identity, 'competition': competition, 'date': date, 'origin': origin,
                             'fixture': key, 'goal_rates': info['research_goal_rates'],
                             'home_goals': row.FTHG, 'away_goals': row.FTAG, 'scored': scored})
            if not scored:
                continue
            if keep is not None:
                matrices = {k: v for k, v in matrices.items() if k in keep}
            records.extend(rb.score_fixture(identity, matrices, row.FTHG, row.FTAG))
            outcome = 0 if row.FTHG > row.FTAG else 1 if row.FTHG == row.FTAG else 2
            for cand, matrix in matrices.items():
                h, a = np.indices(matrix.shape)
                calib.append({'phase': name, 'league': competition, 'stage_group': row.stage_group,
                              'fixture_key': identity['fixture_key'], 'candidate': cand,
                              'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                              'outcome': outcome})
            for cand in matrices:
                coverage[f'{competition}:{name}:{cand}:scored'] += 1
    return records, folds, coverage, calib, (research, factor_rows)


def check_development_start(data, competition, cfg):
    """Each competition's development start is where its 250-match warm-up ends: the first fold origin with
    at least min_train earlier matches of that competition that has matches to score. Reads dates only."""
    e = cfg['european']
    dates = pd.Series(sorted(pd.to_datetime(data.Date)))
    for origin, stop in fold_windows(e, pd.Timestamp(e['end_exclusive'])):
        if int((dates < origin).sum()) >= e['min_train'] and bool(((dates >= origin) & (dates < stop)).any()):
            configured = pd.Timestamp(e['development_start'][competition])
            if origin != configured:
                raise ValueError(f'{competition} warm-up ends at {origin.date()}, config says {configured.date()}')
            return origin
    raise ValueError(f"{competition} never reaches {e['min_train']} training matches")


def european_holdout_reach(cache, cfg):
    """How many European holdout fixtures a declared run would score, by identity only (dates and team
    names; no score is read). A declared run trains on every result before the fold origin, holdout ones
    included, so a fixture is scored when its fold has at least min_train earlier matches and both teams have
    an earlier match in the competition before the origin. (A fold whose Dixon-Coles grid is invalid would
    still give no forecast; that needs the results, so it is not checked.)"""
    import european_results as er
    e = cfg['european']
    end = pd.Timestamp(e['end_exclusive'])
    out = {}
    for competition in e['holdout_competitions']:
        data = er.load_with_backfill(cache, competition, end)[['Date', 'HomeTeam', 'AwayTeam']]
        hold = data.loc[data.Date.map(lambda d, c=competition: european_phase(d, c, cfg) == 'holdout')]
        reasons, new_teams = Counter(), Counter()
        for origin, stop in fold_windows(e, end):
            test = hold.loc[(hold.Date >= origin) & (hold.Date < stop)]
            if test.empty:
                continue
            train = data.loc[data.Date < origin]
            teams = set(train.HomeTeam) | set(train.AwayTeam)
            for r in test.itertuples(index=False):
                if len(train) < e['min_train']:
                    reasons['insufficient training'] += 1
                elif r.HomeTeam not in teams or r.AwayTeam not in teams:
                    reasons['team without earlier match'] += 1
                    new_teams.update(t for t in (r.HomeTeam, r.AwayTeam) if t not in teams)
                else:
                    reasons['scored'] += 1
        out[competition] = {'fixtures': int(len(hold)), 'weeks': int(hold.Date.dt.strftime('%G-%V').nunique()),
                            'declared_run_would_score': int(reasons['scored']),
                            'left_out': {k: int(v) for k, v in reasons.items() if k != 'scored'},
                            'teams_without_earlier_match': dict(sorted(new_teams.items())),
                            'note': 'Identity only: dates and team names, no score read.'}
    return out


def european(cache, cfg, *, include_holdout=False, keep=None, competitions=None, data=None, strengths=None,
             extras=None):
    """Every European competition. A holdout run scores only the holdout competitions.

    CE2-CE4 (european_candidates) are built after CE from CE's walk-forward forecasts of both competitions; a
    holdout run that scores one of them still forecasts (unscored) every non-holdout match of every
    competition, so its fits learn from the same earlier matches. `strengths` (fixture key -> domestic
    strengths) replaces european_candidates.domestic_strengths (tests); with neither a cache nor `strengths`,
    no team has domestic form and CE3 = CE. `extras` (a dict) receives the strengths and the fits."""
    import european_candidates as ec
    e = cfg['european']
    needs = keep is None or bool(set(keep) & set(ec.CANDIDATE_NAMES))
    scored = list(competitions or (e['holdout_competitions'] if include_holdout else e['competitions']))
    run = list(e['competitions']) if include_holdout and needs and competitions is None else scored
    records, folds, coverage, calib, research, factor_rows = [], [], Counter(), [], [], []
    for competition in run:
        r, f, c, k, (x, y) = evaluate_european(competition, cache, cfg, include_holdout, keep,
                                               None if data is None else data[competition], fit_rows=needs)
        records += r; folds += f; coverage.update(c); calib += k; research += x; factor_rows += y
    if needs:
        r, k, c, fits, found = european_candidate_records(research, factor_rows, cache, cfg, keep, strengths)
        records += r; calib += k; coverage.update(c)
        folds.append({'candidate': 'CE2-CE4', 'walk_forward_fits': fits})
        if extras is not None:
            extras.update(strengths=found, fits=fits, factor_rows=factor_rows)
    if not include_holdout and any(r['phase'] == 'holdout' for r in records):
        raise ValueError('Locked European holdout rows leaked into an unlocked run')
    if include_holdout and any(r['phase'] != 'holdout' for r in records):
        raise ValueError('A European holdout run scored non-holdout matches')
    return records, folds, coverage, calib


def european_candidate_records(research, factor_rows, cache, cfg, keep, strengths=None):
    """Records and 1X2 rows of CE2-CE4 (european_candidates.build) for every scored CE forecast."""
    import european_candidates as ec
    e = cfg['european']
    if strengths is None:
        if cache is None or not any(r['scored'] for r in research):
            strengths = {}
        else:
            keys = {r['fixture']: r for r in factor_rows}
            keys.update({r['fixture']: r for r in research})
            fixtures = pd.DataFrame([{'competition': r['competition'], 'Date': r['date'], 'HomeTeam': r['fixture'].split('|')[2],
                                      'AwayTeam': r['fixture'].split('|')[3], 'origin': r['origin']} for r in keys.values()],
                                    index=list(keys))
            strengths = ec.domestic_strengths(cache, cfg, fixtures)
    out, fits = ec.build(research, factor_rows, strengths, fold_windows(e, pd.Timestamp(e['end_exclusive'])),
                         cfg['leagues'], keep)
    records, calib, coverage = [], [], Counter()
    for cand, rows in sorted(out.items()):
        for r, grid, extra in rows:
            identity = r['identity']
            try:
                matrix = rb.matrix_value(grid)
            except ValueError as exc:
                coverage[f"{identity['league']}:{cand}:{exc}"] += 1
                continue
            hg, ag = r['home_goals'], r['away_goals']
            records.extend(rb.score_fixture(identity, {cand: matrix}, hg, ag))
            h, a = np.indices(matrix.shape)
            calib.append({'phase': identity['phase'], 'league': identity['league'], 'stage_group': identity['stage_group'],
                          'fixture_key': identity['fixture_key'], 'candidate': cand,
                          'probs': [float(matrix[h > a].sum()), float(matrix[h == a].sum()), float(matrix[h < a].sum())],
                          'outcome': 0 if hg > ag else 1 if hg == ag else 2, 'domestic_used': bool(extra['domestic_used'])})
            coverage[f"{identity['league']}:{identity['phase']}:{cand}:scored"] += 1
            if extra['domestic_used']:
                coverage[f"{identity['league']}:{identity['phase']}:{cand}:domestic_used"] += 1
    return records, calib, coverage, fits, strengths


def week_mean(scores, samples=2000, seed=136):
    """Mean log loss per fixture with a 95% interval from resampling whole calendar weeks."""
    if scores.empty:
        return None
    weeks = scores.groupby('week').log_loss.agg(['sum', 'count'])
    interval = None
    if len(weeks) >= 2:
        draws = np.random.default_rng(seed).integers(0, len(weeks), size=(samples, len(weeks)))
        means = weeks['sum'].to_numpy()[draws].sum(1) / weeks['count'].to_numpy()[draws].sum(1)
        interval = [float(v) for v in np.quantile(means, [.025, .975])]
    return {'fixtures': int(scores.fixture_key.nunique()), 'weeks': int(len(weeks)),
            'mean_log_loss': float(scores.log_loss.mean()), 'interval_95': interval}


def european_setup_fingerprint(cfg, cache, root=Path(__file__).parent) -> dict:
    """Hash of everything that can change a European score: code, config and the cached European results."""
    import european_results as er
    import european_backfill as eb
    parts = {name: file_sha256(root / name) for name in EUROPEAN_SETUP_FILES}
    for path in er.ucl_files(cache):
        parts['data/' + path.name] = file_sha256(path)
    parts['data/europa/training.json'] = file_sha256(er.europa_snapshot(cache))
    for path in sorted(p for p in eb.folder(cache).rglob('*') if p.is_file()):
        parts['data/europa/backfill/' + path.relative_to(eb.folder(cache)).as_posix()] = file_sha256(path)
    for path in sorted((Path(cache) / cfg['european']['domestic_form']['backfill_folder']).glob('*')):
        parts['data/domestic_backfill/' + path.name] = file_sha256(path)
    digest = hashlib.sha256(json.dumps({'parts': parts, 'config': cfg}, sort_keys=True).encode()).hexdigest()
    return {'sha256': digest, 'parts': parts}


def european_domestic_form(cache, cfg, fixtures):
    """How many European fixtures have domestic league form for both teams in the 8 cached leagues
    (Phase 2c reach). Reads European identities and dates and domestic dates and names, never a score;
    the domestic histories are holdout-free (training_rows), as in every locked run."""
    import european_results as er
    load_cfg = {**cfg, 'test_end_exclusive': cfg['end_exclusive']}
    rule = cfg['european']['domestic_form']
    histories = {}
    for league in cfg['leagues']:
        data, _, _ = hb.load_history(Path(cache), league, load_cfg)
        # Older seasons (2015/16-2020/21) for European domestic-form coverage only: a separate folder that the
        # domestic harness never reads. They end before the domestic holdout, so training_rows keeps them all.
        old, _ = er.load_domestic_backfill(Path(cache) / rule['backfill_folder'], hb.CODES[league],
                                           rule['backfill_seasons'])
        if not old.empty and old.Date.max() >= data.Date.min():
            raise ValueError(f'{league} domestic backfill overlaps the cached seasons')
        data = pd.concat([old, data], ignore_index=True, sort=False)
        frame = training_rows(data, league, cfg, False)[['Date', 'HomeTeam', 'AwayTeam']]
        histories[league] = (frame, set(frame.HomeTeam) | set(frame.AwayTeam))
    import european_backfill as eb
    reviewed = eb.load_reviewed_aliases()
    flags, teams = er.domestic_form_coverage(fixtures, histories, rule['min_matches'], rule['days'],
                                             extra=eb.load_domestic_aliases(), reviewed=reviewed['domestic'],
                                             reviewed_before=reviewed['applies_before'])
    table = pd.concat([fixtures[['competition', 'phase', 'stage_group', 'Date', 'HomeTeam', 'AwayTeam']], flags], axis=1)
    summary = {}
    for (competition, name), part in table.groupby(['competition', 'phase']):
        summary.setdefault(name, {})[competition] = {
            'fixtures': int(len(part)), 'both_teams': int(part.both.sum()), 'one_team_or_more': int(part.one.sum()),
            'by_stage': {g: {'fixtures': int(len(p)), 'both_teams': int(p.both.sum())} for g, p in part.groupby('stage_group')}}
    return table, {'rule': rule, 'by_period': summary, 'teams': teams,
                   'note': ('Domestic form = at least min_matches league matches in the 8 football-data files within the '
                            'days before the fixture (earlier days only), team names resolved by the reviewed research '
                            'resolver (team_research.history_team; no fuzzy matching), over the cached seasons and the '
                            'older domestic files (2015/16-2020/21, European coverage only). Domestic holdout results (16 Jan - '
                            '10 Oct 2026, Eredivisie, Primeira Liga, Super Lig) are left out, so fixtures then involving '
                            'those clubs count as without form. European holdout fixtures are counted by identity only.')}


def european_summary(records, calib, coverage, cfg, metadata):
    scores = fixture_scores(records, cfg['draw_sensitive_lines'])
    stages = {r['fixture_key']: r['stage_group'] for r in records}
    scores['stage_group'] = scores.fixture_key.map(stages)
    rule = cfg['calibration_tolerance']
    extra_rules = {n: r for n, r in calibration_rules(cfg).items() if n != rule['name'] and is_1x2_rule(r)}
    periods = {}

    def table(frame):
        return {group: week_mean(frame.loc[frame.group == group]) for group in GROUPS}

    def relative(rows, base_rows):
        # Further named rules (v3): the candidate against CE, the baseline every European candidate is compared with.
        comps = sorted({r['league'] for r in rows})
        return {name: {'baseline': 'CE', 'overall': calibration_check(rows, r, base_rows),
                       **{c: calibration_check([x for x in rows if x['league'] == c], r,
                                               [x for x in base_rows if x['league'] == c]) for c in comps}}
                for name, r in extra_rules.items()}

    def block(part, rows, base_rows=None):
        return {
            'overall': table(part),
            'by_competition': {c: table(p) for c, p in part.groupby('league')},
            'by_stage': {g: table(p) for g, p in part.groupby('stage_group')},
            'by_competition_and_stage': {f'{c} {g}': table(p) for (c, g), p in part.groupby(['league', 'stage_group'])},
            'calibration_tolerance_check': {
                'overall': calibration_check(rows, rule),
                **{c: calibration_check([r for r in rows if r['league'] == c], rule) for c in sorted({r['league'] for r in rows})}},
            **({'calibration_tolerance_rules': relative(rows, base_rows)} if base_rows is not None and extra_rules else {}),
        }
    for name in sorted(scores.phase.unique()) if not scores.empty else []:
        part = scores.loc[scores.phase == name]
        rows = [r for r in calib if r['phase'] == name]
        # CE's block keeps its shape; each candidate also gets its own block (never mixed across candidates).
        ce_rows = [r for r in rows if r['candidate'] == 'CE']
        periods[name] = {**block(part.loc[part.candidate == 'CE'], ce_rows),
                         'by_candidate': {c: block(part.loc[part.candidate == c], [r for r in rows if r['candidate'] == c],
                                                   ce_rows)
                                          for c in sorted(part.candidate.unique())}}
    return {'version': VERSION, 'european_version': cfg['european']['version'], 'candidates': EUROPEAN_CANDIDATES,
            'config': cfg['european'], **metadata, 'coverage': dict(coverage), 'periods': periods,
            'calibration_1x2': calibration(calib),
            'notes': ['Results only: no historical European prices are cached, so there is no market reference (M), '
                      'no cagey tier (D), no published-grid proxy (A) and no market bar. Log loss is against the '
                      'result alone.',
                      'Calibration rules v2 (calibration_tolerance_check) and v3 (calibration_tolerance_rules, each '
                      'candidate against CE) are reported for information; only a declared run applies one, as a gate.',
                      'CE is the research model as live runs it for UCL/UEL, without the ESPN form live adds (the '
                      'harness has none) and with history to the fold origin.',
                      'Intervals resample whole calendar weeks.',
                      'Retrospective results were already scored elsewhere: diagnostics only, never release evidence.']}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def historical(cache, cfg, *, include_holdout=False, keep=None, leagues=None, workers=None, variants=(), cagey=(),
               features=(), no_loss=()):
    """`variants` are the C8 variants (RATE_VARIANTS) to score beside the candidates; a declared variant
    (`keep`) is always among them. None by default: a plain run fits and scores exactly what it did before.
    `cagey` are the cagey candidates (CAGEY_CANDIDATES) to compute beside D, on the same terms, and `features`
    the FotMob feature candidates (FEATURE_CANDIDATES)."""
    leagues = list(leagues or cfg['leagues'])
    variants = [name for name in RATE_VARIANTS if name in {*variants, *(keep or ())}]
    cagey = tuple(name for name in CAGEY_CANDIDATES if name in {*cagey, *(keep or ())})
    features = tuple(name for name in FEATURE_CANDIDATES if name in {*features, *(keep or ())})
    no_loss = tuple(name for name in NO_LOSS_CANDIDATES if name in {*no_loss, *(keep or ())})
    records, folds, coverage, overrounds, sources, calib, research = [], [], Counter(), [], [], [], []
    variant_rates = {name: {} for name in variants}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        # The cagey candidates go in only when asked for, so a default run calls evaluate_league exactly as before.
        extra = (None, cagey) if cagey else ()
        futures = [pool.submit(evaluate_league, league, str(cache), cfg, include_holdout, keep, *extra)
                   for league in leagues]
        variant_futures = [(name, pool.submit(variant_base_rates, league, str(cache), cfg, include_holdout, name))
                           for name in variants for league in leagues]
        for future in futures:
            r, f, c, o, s, k, x = future.result()
            records += r; folds += f; coverage.update(c); overrounds += o; sources += s; calib += k; research += x
        for name, future in variant_futures:
            variant_rates[name].update(future.result())
    r, k, c, fits = low_score_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), keep)
    records += r; calib += k; coverage.update(c)
    folds.append({'candidate': 'C2', 'walk_forward_fits': fits})
    r, k, c, fits = sharpen_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), keep)
    records += r; calib += k; coverage.update(c)
    folds.append({'candidate': 'C5', 'walk_forward_fits': fits})
    r, k, c, fits = low_score_sharpen_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), keep)
    records += r; calib += k; coverage.update(c)
    folds.append({'candidate': 'C6', 'walk_forward_fits': fits})
    for name in RATE_CALIBRATION_CANDIDATES:
        r, k, c, fits = rate_calibration_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), name, keep)
        records += r; calib += k; coverage.update(c)
        folds.append({'candidate': name, 'walk_forward_fits': fits})
    r, k, c, fits = rate_calibration_slope_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), keep)
    records += r; calib += k; coverage.update(c)
    folds.append({'candidate': 'C9', 'walk_forward_fits': fits})
    if features:  # never in a plain run, so its fold list is unchanged
        import research_xg as rx
        end = pd.Timestamp(cfg['end_exclusive'])
        ordered = sorted(research, key=lambda r: r['date'])
        values = rx.research_values(ordered, fotmob_feature_builder(cfg, cache, end, include_holdout))
        for name in features:
            variant = name.rsplit('-', 1)[1]
            r, k, c, fits = fotmob_xg_candidate(ordered, cfg, end, cache, include_holdout, variant, values=values)
            records += r; calib += k; coverage.update(c)
            folds.append({'candidate': name, 'walk_forward_fits': fits})
    if no_loss:  # never in a plain run, so its fold list is unchanged
        r, k, c, fits = no_loss_candidates(research, cfg, pd.Timestamp(cfg['end_exclusive']), cache, include_holdout,
                                           no_loss)
        records += r; calib += k; coverage.update(c)
        folds.append({'candidate': '+'.join(no_loss), 'frozen_parameters': fits})
    for name in variants:
        r, k, c, fits = rate_calibration_candidate(with_variant_rates(research, variant_rates[name], name), cfg,
                                                   pd.Timestamp(cfg['end_exclusive']), name, keep)
        records += r; calib += k; coverage.update(c)
        folds.append({'candidate': name, 'settings': RATE_VARIANTS[name], 'walk_forward_fits': fits})
    if not include_holdout and any(r['phase'] == 'holdout' for r in records):
        raise ValueError('Locked holdout rows leaked into an unlocked run')
    if include_holdout and any(r['phase'] != 'holdout' and r['candidate'] not in GAP_CANDIDATES for r in records):
        raise ValueError('A holdout run scored non-holdout candidates')
    return records, folds, coverage, overrounds, sources, calib


def european_main(args, cfg, commit):
    """--mode european: CE on the cached European results. Locked unless --declaration is given."""
    import european_results as er
    e = cfg['european']
    declaration = setup = keep = None
    ledger = european_ledger(cfg)
    for competition in e['competitions']:  # dates only: the configured development start is where the warm-up ends
        check_development_start(er.load_with_backfill(args.cache, competition, pd.Timestamp(e['end_exclusive']))[['Date']],
                                competition, cfg)
    if args.declaration:
        if args.leagues:
            raise ValueError('A European holdout run always covers every holdout competition')
        setup = european_setup_fingerprint(cfg, args.cache)
        declaration = validate_declaration(args.declaration, cfg, setup, ledger, EUROPEAN_CANDIDATES)
        keep = {declaration['candidate'], declaration['baseline']}
    extras = {}
    records, folds, coverage, calib = european(args.cache, cfg, include_holdout=declaration is not None, keep=keep,
                                               competitions=args.leagues, extras=extras)
    metadata = {'mode': 'european_holdout' if declaration else 'european', 'source_commit': commit, 'folds': folds,
                'config_sha256': hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()}
    summary = european_summary(records, calib, coverage, cfg, metadata)
    if declaration is not None:
        verdict = holdout_verdict(records, calib, declaration, {}, minimum=promotion_minimums('european'))
        summary.update(declaration=declaration, setup=setup, holdout_verdict=verdict)
        fixtures = len({r['fixture_key'] for r in records if r['phase'] == 'holdout'})
        record_holdout(declaration, setup, commit, fixtures, verdict, ledger)
    else:
        end = pd.Timestamp(e['end_exclusive'])
        summary['inventory'] = er.inventory(args.cache, end)
        summary['holdout_reach'] = european_holdout_reach(args.cache, cfg)
        summary['sample_minimum'] = promotion_minimums('european')
        frames = []
        for competition in args.leagues or e['competitions']:
            data = er.load_with_backfill(args.cache, competition, end)[['Date', 'HomeTeam', 'AwayTeam', 'stage_group']]
            frames.append(data.assign(competition=competition,
                                      phase=data.Date.map(lambda d, c=competition: european_phase(d, c, cfg))))
        fixtures = pd.concat(frames, ignore_index=True)
        form, summary['domestic_form'] = european_domestic_form(args.cache, cfg, fixtures)
        form.to_csv(args.output / 'domestic_form.csv', index=False)
        pd.DataFrame([{k: r[k] for k in ('phase', 'league', 'stage_group', 'fixture_key', 'candidate', 'outcome')}
                      | dict(zip(('p_home', 'p_draw', 'p_away'), r['probs'])) | {'domestic_used': r.get('domestic_used', False)}
                      for r in calib]).to_csv(args.output / 'forecasts_1x2.csv', index=False)
        strength_rows = []
        for key, sides in sorted((extras.get('strengths') or {}).items()):
            row = {'fixture_key': key}
            for side in ('home', 'away'):
                st = sides.get(side) or {}
                row.update({f'{side}_league': st.get('league'), f'{side}_domestic_matches': st.get('domestic_matches'),
                            f'{side}_att_goals': (st.get('goals') or (None, None))[0],
                            f'{side}_def_goals': (st.get('goals') or (None, None))[1],
                            f'{side}_att_xg': (st.get('xg') or (None, None))[0], f'{side}_def_xg': (st.get('xg') or (None, None))[1],
                            f'{side}_used_xg': st.get('used_xg')})
            strength_rows.append(row)
        pd.DataFrame(strength_rows).to_csv(args.output / 'domestic_strengths.csv', index=False)
    hb.write_json(args.output / 'results.json', summary)
    scores = fixture_scores(records, cfg['draw_sensitive_lines'])
    scores.to_csv(args.output / 'fixture_scores.csv', index=False)
    return 0


# ---------------------------------------------------------------------------
# Phase 4: the new master (revised master rule) backtest (--mode master; locked, development to retrospective)
# ---------------------------------------------------------------------------

MASTER_PERIODS = ('development', 'validation', 'retrospective')
MASTER_CANDIDATES = ('C', 'D', 'M')  # research model, cagey tier, uncorrected market fit (Pinnacle reference)
MASTER_RESEARCH = ('C', 'C6')  # the research views the backtest runs with (C was live until research v5, C6 since)
# Gap categories reported (context: since the revised rule, the gap never removes a bet).
MASTER_GAP_CATEGORIES = ('agree', 'research_too_optimistic', 'research_more_pessimistic', 'no_research_check')
MASTER_PREVIOUS = 'v1'  # column prefix of PR #171's rule (master_rule_v1, frozen), the offline comparison


def master_inputs(identity, matrices, prices, row) -> dict:
    """What the master backtest needs from one scored match: margin distributions, prices and result."""
    out = {**identity, 'home_team': row.HomeTeam, 'away_team': row.AwayTeam,
           'margin': int(row.FTHG) - int(row.FTAG), 'hda': list(prices['hda']), 'ah': list(prices['ah']),
           # Used by the shortlist entry audit (--mode lists) only; the master backtest never reads them.
           'ou': list(prices['ou']), 'total_goals': int(row.FTHG) + int(row.FTAG),
           'over15': {cand: _over_1_5(matrices[cand]) for cand in MASTER_CANDIDATES}}
    for cand in MASTER_CANDIDATES:
        out[cand] = _margins(matrices[cand])
    # A cagey candidate goes in only when evaluate_league computed it (cagey=...; the AH blend study,
    # scripts/ah_blend_report.py). The master backtest never asks for one, so its rows are unchanged.
    for cand in CAGEY_CANDIDATES:
        if cand in matrices:
            out[cand] = _margins(matrices[cand])
    return out


def _over_1_5(matrix):
    grid = np.asarray(matrix, float)
    h, a = np.indices(grid.shape)
    return float(grid[h + a >= 2].sum())


def _margins(matrix):
    import market_implied as mi
    margins, probs = mi.margin_distribution(matrix)
    return [np.asarray(margins, int).tolist(), np.asarray(probs, float).tolist()]


def master_league(league, cache, cfg):
    """One league's master inputs, and C's research rows (for C6's walk-forward fits), from a locked run (the
    holdout is skipped before it is read)."""
    rows = []
    out = evaluate_league(league, cache, cfg, False, keep=set(MASTER_CANDIDATES), master_rows=rows)
    research = list(out[6]) if out else []
    if any(r['phase'] == 'holdout' for r in rows) or any(r['identity']['phase'] == 'holdout' for r in research):
        raise ValueError('Locked holdout rows leaked into the master backtest')
    return rows, research


def master_attach_c6(fixtures, research, cfg):
    """C6's margin distribution for every master fixture it forecast (None where its grid is invalid): the
    harness's own walk-forward C6 (low_score_sharpen_candidate), fitted on C's earlier forecasts only."""
    grids = {}
    low_score_sharpen_candidate(research, cfg, pd.Timestamp(cfg['end_exclusive']), {'C6'}, grids)
    for f in fixtures:
        grid = grids.get(f['fixture_key'])
        f['C6'] = _margins(grid) if grid is not None else None
        if 'over15' in f:
            f['over15']['C6'] = _over_1_5(grid) if grid is not None else None
    return fixtures


def master_offers(fixture, synthetic=None) -> list:
    """The real quoted offers in the files (Home win, Away win, the main AH line both sides), at the period
    bookmaker's price; in the Bet365 period a synthetic Pinnacle-like price (Bet365 margin-free plus Pinnacle's
    average margin), as in the Phase 3 cagey check. `binary` is the margin-free 1X2 probability of a bet that
    can't push (wins and AH +/-0.5)."""
    import market_implied as mi
    h, d, a = mi.devig_three_way(*fixture['hda'])
    line, ph, pa = fixture['ah']
    q_home = (1 / ph) / (1 / ph + 1 / pa)
    prices = [fixture['hda'][0], fixture['hda'][2], ph, pa]
    if synthetic is not None:
        prices = [1 / (h * (1 + synthetic['hda'])), 1 / (a * (1 + synthetic['hda'])),
                  1 / (q_home * (1 + synthetic['ah'])), 1 / ((1 - q_home) * (1 + synthetic['ah']))]
    binary = {('home', -.5): h, ('away', -.5): a, ('home', .5): h + d, ('away', .5): d + a}
    return [{'group': 'match_winner', 'market': 'Home win', 'side': 'home', 'line': -.5, 'price': prices[0],
             'binary': h},
            {'group': 'match_winner', 'market': 'Away win', 'side': 'away', 'line': -.5, 'price': prices[1],
             'binary': a},
            {'group': 'asian_handicap', 'market': f'Asian Handicap Home {line:+.2f}', 'side': 'home', 'line': line,
             'price': prices[2], 'binary': binary.get(('home', line))},
            {'group': 'asian_handicap', 'market': f'Asian Handicap Away {-line:+.2f}', 'side': 'away',
             'line': -line, 'price': prices[3], 'binary': binary.get(('away', -line))}]


def _mass(distribution, side, line):
    import narrow_margin as nm
    margins, probs = distribution
    out = nm.price_distribution(np.asarray(margins, float), np.asarray(probs, float), side, float(line))
    return np.array([out['p_' + k] for k in ('win', 'half_win', 'push', 'half_loss', 'loss')])


MASTER_VARIANTS = (('fill_current', True), ('fill_sharpened', True), ('safe_only', False))  # (name, fill)
MASTER_SELECTION_FIELDS = ('rank', 'tier', 'step', 'decision', 'reason')


def master_fixture(fixture, rcfg, synthetic=None, research='C', slopes=None, final='fill_current') -> list:
    """One match on the same offers: the value list (research view `research`), the cagey list (D) and their union
    (the nominated pool, which the live master and every step of the new master draw from; rule v4), each nominated
    offer classified by the new master's rule with the current and with the sharpened cagey probabilities
    (`slopes`: this fixture's fold slopes, cagey_sharpen.KEYS) and, for comparison, by PR #171's rule
    (master_rule_v1, nominated offers only). The row's main classification columns are the `final` variant's.
    Pinnacle's margin-free reference for the missing-evidence fallback is the same M/1X2 reference."""
    import cagey_sharpen as cs
    import master_reconciliation as mr
    import master_rule_v1
    previous = master_rule_v1.config(rcfg)
    from ah_close_backtest import settle
    lo, hi = rcfg['execution']['min_odds_exclusive'], rcfg['execution']['max_odds_inclusive']
    offers = []
    for o in master_offers(fixture, synthetic):
        if not lo < o['price'] <= hi:
            continue
        grid = fixture.get(research)
        research_mass = _mass(grid, o['side'], o['line']) if grid is not None else None
        cagey = _mass(fixture['D'], o['side'], o['line'])
        reference = (np.array([o['binary'], 0., 0., 0., 1 - o['binary']]) if o['binary'] is not None
                     else _mass(fixture['M'], o['side'], o['line']))
        won, lost = settle(fixture['margin'] if o['side'] == 'home' else -fixture['margin'], o['line'])
        r = mr.scored(research_mass, o['price'], 0.) if research_mass is not None else None
        c, m = (mr.scored(x, o['price'], 0.) for x in (cagey, reference))
        offers.append({**o, 'research': research_mass, 'cagey': cagey, 'reference': reference, 'r': r, 'c': c, 'm': m,
                       'kind': cs.offer_line_type(o['market'], o['line']),
                       'return': float(won * (o['price'] - 1) - lost)})
    value, cagey_list = {}, {}
    for o in offers:
        if o['r'] is not None:
            key = (-o['r']['profit'], -o['r']['expected_return'], -o['price'])
            if o['group'] not in value or key < value[o['group']][0]:
                value[o['group']] = (key, o)
        # v5 price guard (cagey_market_basis.annotate): win bets and AH +/-0.5 against the independent margin-free
        # 1X2 price, other AH lines against D's own fair odds.
        guard = 1 / o['binary'] if o['binary'] is not None else o['c']['fair_odds']
        if o['price'] > 1.15 * guard:
            continue
        key = (-o['c']['no_loss'], -o['c']['expected_return'], -o['price'])
        if o['group'] not in cagey_list or key < cagey_list[o['group']][0]:
            cagey_list[o['group']] = (key, o)
    pooled = {id(o) for _, o in [*value.values(), *cagey_list.values()]}
    rows = []
    for o in offers:
        if id(o) not in pooled:  # rule v4: no step draws on an offer neither list nominated
            continue
        row = {k: fixture[k] for k in ('phase', 'week', 'league', 'fixture_key', 'market_book', 'home_team',
                                        'away_team')}
        row.update(kickoff_utc=fixture['date'], market=o['market'], handicap_side=o['side'], handicap_line=o['line'],
                   offered_decimal_odds=o['price'], group_market=o['group'], **{'return': o['return']},
                   observed_no_loss=float(o['return'] >= -1e-12), observed_profit=float(o['return'] > 1e-12),
                   nominated=id(o) in pooled,
                   in_value_shortlist=any(v is o for _, v in value.values()),
                   in_cagey_tier=any(v is o for _, v in cagey_list.values()),
                   research_profit_probability=o['r']['profit'] if o['r'] else None,
                   cagey_profit_probability=o['c']['profit'],
                   market_profit_probability=o['m']['profit'], market_expected_return=o['m']['expected_return'],
                   market_no_loss_probability=o['m']['no_loss'], market_fair_odds=o['m']['fair_odds'],
                   live_eligible=o['price'] <= 1.15 * o['m']['fair_odds'])
        sharp = (cs.sharpen(cs.no_loss(o['cagey']), cs.profit(o['cagey']), o['kind'], slopes)
                 if slopes is not None and o['kind'] is not None else None)
        arguments = (o['research'], o['cagey'], o['price'], 0., o['m']['no_loss'], o['m']['fair_odds'])
        common = dict(european=False, config=rcfg, pinnacle_profit=mr.profit_chance(o['reference']),
                      cagey_sharpened=sharp, line_kind=o['kind'])
        variants = {'fill_current': mr.classify(*arguments, use_sharpened=False, **common),
                    'fill_sharpened': mr.classify(*arguments, use_sharpened=True, **common)}
        variants['safe_only'] = variants['fill_current']
        row.update(variants[final])
        row['_variants'] = variants
        old = master_rule_v1.classify(*arguments, european=False, config=previous)
        row.update({f'{MASTER_PREVIOUS}_group': old['new_master_group'],
                    f'{MASTER_PREVIOUS}_gap_check': old['gap_check']})
        rows.append(row)
    return rows


def master_select_week(rows, rcfg, final='fill_current') -> list:
    """Per gameweek: the live master (v9: nominated pool, market profit probability then market EV, no-loss,
    odds; one per match; first 15), the new master under each variant (master_reconciliation.select: the fill rule
    with current or sharpened cagey probabilities, and #172's safe-only rule), and PR #171's rule
    (master_rule_v1.select on the nominated pool). The `final` variant's selection is the new master
    (new_master_*); every variant's is kept as <variant>_rank/_tier/_step/_decision/_reason/_no_loss/_profit."""
    import master_reconciliation as mr
    import master_rule_v1
    target = int(rcfg['target_fixtures'])
    floor = float(rcfg['fill']['step_2_min_no_loss'])
    keys = ('offered_decimal_odds', 'kickoff_utc', 'league', 'home_team', 'away_team', 'market', 'handicap_side',
            'handicap_line')
    for name, fill in MASTER_VARIANTS:
        temp = [{**row['_variants'][name], '_match': row['fixture_key'], 'new_master_nominated': row['nominated'],
                 **{k: row[k] for k in keys}} for row in rows]
        mr.select(temp, target, fill=fill, fill_min_no_loss=floor)
        for row, t in zip(rows, temp):
            for k in MASTER_SELECTION_FIELDS:
                row[f'{name}_{k}'] = t[f'new_master_{k}']
            row.update({f'{name}_no_loss': t['ranking_no_loss_probability'],
                        f'{name}_profit': t['ranking_profit_probability'], f'{name}_labels': t['new_master_labels']})
            if name == final:
                row.update({f'new_master_{k}': t[f'new_master_{k}'] for k in MASTER_SELECTION_FIELDS})
                row.update(new_master_labels=t['new_master_labels'], risky_fill=t['risky_fill'])
    nominated = [{f'{MASTER_PREVIOUS}_group': r[f'{MASTER_PREVIOUS}_group'], '_match': r['fixture_key'],
                  'ranking_no_loss_probability': r['_variants']['fill_current']['ranking_no_loss_probability'],
                  **{k: r[k] for k in keys}, '_row': r} for r in rows if r['nominated']]
    master_rule_v1.select(nominated, target, prefix=MASTER_PREVIOUS)
    for row in rows:
        row.update({f'{MASTER_PREVIOUS}_rank': None, f'{MASTER_PREVIOUS}_decision': None})
    for t in nominated:
        t['_row'].update({f'{MASTER_PREVIOUS}_rank': t[f'{MASTER_PREVIOUS}_rank'],
                          f'{MASTER_PREVIOUS}_decision': t[f'{MASTER_PREVIOUS}_decision']})
    live = sorted((r for r in rows if r['nominated'] and r['live_eligible']),
                  key=lambda r: (-r['market_profit_probability'], -r['market_expected_return'],
                                 -r['market_no_loss_probability'], -r['offered_decimal_odds'], r['kickoff_utc'],
                                 r['league'], r['home_team'], r['away_team'], r['market']))
    seen = []
    for row in live:
        if row['fixture_key'] not in seen:
            seen.append(row['fixture_key'])
            row['_live'] = len(seen) <= target and len(seen)
    for row in rows:
        row['live_master_rank'] = row.pop('_live', None) or None
        row.pop('_variants', None)
    return rows


def master_sharpen_events(fixtures, rule) -> pd.DataFrame:
    """The sharpening's events (config cagey_sharpening.events): per fixture, the cagey tier's bettable lines under
    rule cagey-events-v1 (cagey_fixture_events: one side by D's expected return, lines in the odds window at real
    or synthetic prices), each giving a no-loss and a profit event of its line type with D's probability and the
    observed outcome. Reads D, M, the main AH quote and the result margin only (never the research model)."""
    import cagey_sharpen as cs
    from ah_close_backtest import settle
    rows = []
    for f in fixtures:
        selector, basis = ({'margins': f[c][0], 'margin_probs': f[c][1], 'main_ah': list(f['ah']),
                            'book': f['market_book'], 'margin': float(f['margin'])} for c in ('D', 'M'))
        for event in cagey_fixture_events(selector, basis, rule):
            if event['family'] != 'no_loss':
                continue
            side_margin = f['margin'] if event['side'] == 'home' else -f['margin']
            for line in event['lines']:
                mass = _mass(f['D'], event['side'], line)
                won, lost = settle(side_margin, line)
                base = {'date': pd.Timestamp(f['date']), 'phase': f['phase'], 'week': f['week'],
                        'fixture_key': f['fixture_key'], 'side': event['side'], 'line': float(line),
                        'line_type': cs.line_type(line)}
                rows.append({**base, 'quantity': 'no_loss', 'p': cs.no_loss(mass), 'y': int(float(lost) == 0)})
                rows.append({**base, 'quantity': 'profit', 'p': cs.profit(mass), 'y': int(float(won) > 0)})
    return pd.DataFrame(rows, columns=['date', 'phase', 'week', 'fixture_key', 'side', 'line', 'line_type',
                                       'quantity', 'p', 'y'])


def master_sharpen(fixtures, cfg, rcfg):
    """The walk-forward sharpening (cagey_sharpen.walk_forward on master_sharpen_events), refitted at every harness
    fold origin on matches played before it: each fixture's fold slopes (fixture['sharpen_slopes']), every event's
    sharpened probability, and the fits per fold."""
    import cagey_sharpen as cs
    scfg = rcfg['cagey_sharpening']
    rule = calibration_rules(cfg)['cagey-events-v1']
    events = master_sharpen_events(fixtures, rule)
    windows = fold_windows(cfg, pd.Timestamp(cfg['end_exclusive']))
    fits = cs.walk_forward(events, [o for o, _ in windows], scfg)
    origins = list(fits)
    stamps = pd.DatetimeIndex([pd.Timestamp(o) for o in origins])

    def folds(dates):  # the latest origin on or before each date (cagey_sharpen.fold_for, vectorised)
        index = stamps.searchsorted(pd.DatetimeIndex(pd.to_datetime(list(dates))), side='right') - 1
        return [origins[i] if i >= 0 else None for i in index]
    for f, key in zip(fixtures, folds([f['date'] for f in fixtures])):
        f['sharpen_fold'] = key
        f['sharpen_slopes'] = cs.slopes(fits[key]) if key is not None else None
    if len(events):
        events['fold'] = folds(events.date)
        table = {k: cs.slopes(v) for k, v in fits.items()}
        events['slope'] = [table[k][f'{q}:{t}'] if k is not None else 1.
                           for k, q, t in zip(events.fold, events.quantity, events.line_type)]
        p, s = events.p.to_numpy(float), events.slope.to_numpy(float)
        events['p_sharpened'] = np.where(s == 1., p, 1 / (1 + np.exp(-s * cs.logit(p))))
        # On whole lines the sharpened chance of profit is capped at the sharpened no-loss chance (cs.sharpen).
        whole = events.line_type.eq('whole')
        cap = events.loc[whole & events.quantity.eq('no_loss')].set_index(['fixture_key', 'line']).p_sharpened
        profit = events.loc[whole & events.quantity.eq('profit')]
        if len(profit):
            limit = cap.reindex(pd.MultiIndex.from_arrays([profit.fixture_key, profit.line])).to_numpy()
            events.loc[profit.index, 'p_sharpened'] = np.minimum(profit.p_sharpened.to_numpy(), limit)
    return events, fits


def _log_loss(p, y):
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def master_sharpen_check(events, cfg, rcfg) -> dict:
    """The sharpening pass rule's inputs and verdict (cagey_sharpening.pass_rule) per period: per quantity, the
    current and sharpened calibration slopes, mean log loss and (current minus sharpened) with whole weeks resampled,
    and reliability bands before and after; per line type as context."""
    import cagey_sharpen as cs
    scfg = rcfg['cagey_sharpening']
    rule = calibration_rules(cfg)['cagey-events-v1']

    def stats(part):
        if part.empty:
            return {'events': 0}
        y = part.y.to_numpy(float)
        frame = part.assign(_diff=_log_loss(part.p, y) - _log_loss(part.p_sharpened, y))
        bands = {}
        for name, column in (('current', 'p'), ('sharpened', 'p_sharpened')):
            found = binary_bands(part[column], y, rule)
            bar = band_z_threshold(rule['band_alpha'], len(found))
            bands[name] = {'bands': found, 'band_z_threshold': bar,
                           'failing_bands': [b for b in found if abs(b['observed_minus_forecast'])
                                             > rule['band_max_deviation'] and b['z'] > bar]}
        return {'events': int(len(part)), 'fixtures': int(part.fixture_key.nunique()), 'weeks': int(part.week.nunique()),
                'observed_rate': float(y.mean()), 'mean_current': float(part.p.mean()),
                'mean_sharpened': float(part.p_sharpened.mean()),
                'slope_current': calibration_slope(part.p, y), 'slope_sharpened': calibration_slope(part.p_sharpened, y),
                'log_loss_current': float(_log_loss(part.p, y).mean()),
                'log_loss_sharpened': float(_log_loss(part.p_sharpened, y).mean()),
                'log_loss_current_minus_sharpened': _resampled({'a': frame}, lambda m: m['a'], '_diff',
                                                               scfg['bootstrap_samples'], scfg['seed']),
                'reliability': bands,
                'mean_slope_applied': float(part.slope.mean())}
    periods = {}
    for period in MASTER_PERIODS:
        part = events.loc[events.phase == period] if len(events) else events
        if part.empty:
            continue
        periods[period] = {q: stats(part.loc[part.quantity == q]) for q in cs.QUANTITIES}
        periods[period]['by_line_type'] = {f'{q}:{t}': stats(part.loc[(part.quantity == q) & (part.line_type == t)])
                                           for q in cs.QUANTITIES for t in cs.LINE_TYPES}
        periods[period]['events_with_neutral_slope'] = int(part.slope.eq(1.).sum())
    return {'version': scfg['version'], 'periods': periods, 'verdict': cs.verdict(periods)}


def master_backtest(cache, cfg, workers=None, leagues=None):
    """Locked: development, validation and retrospective only. The sharpening is fitted walk-forward and checked by
    the pass rule first; then, per research view (C, C6), every offer with both lists' decisions and its flat-stake
    return at the (Pinnacle or synthetic Pinnacle-like) price, the final variant chosen by the pass rule."""
    import master_reconciliation as mr
    leagues = list(leagues or cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(master_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    rcfg = mr.load_config()
    events, fits = master_sharpen(fixtures, cfg, rcfg)
    check = master_sharpen_check(events, cfg, rcfg)
    final = 'fill_sharpened' if check['verdict']['passes'] else 'fill_current'
    frames, synthetic = {}, None
    for name in MASTER_RESEARCH:
        frames[name], synthetic = master_frame(fixtures, name, final)
    return frames, synthetic, len(fixtures), {'check': check, 'fits': fits, 'events': events, 'final': final,
                                              'evaluated': master_evaluated(fixtures)}


def master_frame(fixtures, research='C', final='fill_current'):
    """Every offer of every week, both lists' picks per gameweek under every variant. Each week is selected on its
    own matches only; the synthetic Pinnacle-like margin for the Bet365 period comes from the Pinnacle period."""
    import master_reconciliation as mr
    rcfg = mr.load_config()
    if any(f['phase'] not in MASTER_PERIODS for f in fixtures):
        raise ValueError('The master backtest scored a period outside development, validation, retrospective')
    pre = [f for f in fixtures if f['market_book'] == 'pinnacle']
    synthetic = {'hda': float(np.mean([sum(1 / p for p in f['hda']) - 1 for f in pre])),
                 'ah': float(np.mean([sum(1 / p for p in f['ah'][1:]) - 1 for f in pre]))} if pre else None
    weeks = {}
    for f in fixtures:
        rows = master_fixture(f, rcfg, synthetic if f['market_book'] == 'bet365' else None, research,
                              f.get('sharpen_slopes'), final)
        weeks.setdefault((f['phase'], f['week']), []).extend(rows)
    out = [r for key in sorted(weeks) for r in master_select_week(weeks[key], rcfg, final)]
    return pd.DataFrame(out), synthetic


def master_evaluated(fixtures) -> pd.DataFrame:
    """(phase, week, fixture_key) of every evaluated fixture, nominated or not: the week index of a period (a week
    with fixtures but no nomination counts as zero nominations and zero picks)."""
    return pd.DataFrame([(f['phase'], f['week'], f['fixture_key']) for f in fixtures],
                        columns=['phase', 'week', 'fixture_key'])


def _resampled(parts, combine, value='return', samples=2000, seed=136):
    """combine(per-bet means of each part), with the same whole weeks resampled for every part; 95% interval."""
    weeks = sorted(set().union(*[set(f.week) for f in parts.values()])) if parts else []
    if not weeks:
        return None
    tables = {k: f.groupby('week')[value].agg(['sum', 'count']).reindex(weeks, fill_value=0)
              for k, f in parts.items()}
    with np.errstate(invalid='ignore', divide='ignore'):
        point = combine({k: t['sum'].sum() / t['count'].sum() if t['count'].sum() else np.nan
                         for k, t in tables.items()})
        draws = np.random.default_rng(seed).integers(0, len(weeks), size=(samples, len(weeks)))
        values = np.asarray(combine({k: t['sum'].to_numpy()[draws].sum(1) / t['count'].to_numpy()[draws].sum(1)
                                     for k, t in tables.items()}), float)
    values = values[np.isfinite(values)]
    interval = [float(v) for v in np.quantile(values, [.025, .975])] if len(weeks) >= 2 and len(values) else None
    reading = (None if interval is None else 'above zero' if interval[0] > 0 else
               'below zero' if interval[1] < 0 else 'spans zero')
    return {'value': float(point) if np.isfinite(point) else None, 'interval_95': interval, 'weeks': len(weeks),
            'interval_reading': reading}


def _week_ratio(frame, value='return'):
    if frame.empty:
        return None
    return _resampled({'a': frame}, lambda m: m['a'], value)


def _difference(a, b, value='return'):
    """mean(a) - mean(b), per bet, with the same whole weeks resampled for both."""
    return _resampled({'a': a, 'b': b}, lambda m: m['a'] - m['b'], value)


def master_list_stats(frame) -> dict:
    if frame.empty:
        return {'picks': 0}
    return {'picks': int(len(frame)), 'fixtures': int(frame.fixture_key.nunique()), 'weeks': int(frame.week.nunique()),
            'mean_odds': float(frame.offered_decimal_odds.mean()), 'hit_rate': float((frame['return'] > 1e-12).mean()),
            'no_loss_rate': float(frame.observed_no_loss.mean()),
            'mean_cagey_no_loss': float(pd.to_numeric(frame.cagey_no_loss_probability, errors='coerce').mean()),
            'flat_stake_return': _week_ratio(frame)}


def master_category_stats(rows) -> dict:
    """Bets in one gap-check category: observed no-loss (= win for bets with no push) rate against each view's
    predicted rate, and flat-stake return."""
    if rows.empty:
        return {'offers': 0}
    frame = rows.assign(
        _vs_cagey=rows.observed_no_loss - pd.to_numeric(rows.cagey_no_loss_probability, errors='coerce'),
        _vs_research=rows.observed_no_loss - pd.to_numeric(rows.research_no_loss_probability, errors='coerce'),
        _vs_pinnacle=rows.observed_no_loss - rows.market_no_loss_probability)
    mean = lambda column: (float(pd.to_numeric(rows[column], errors='coerce').mean())
                           if pd.to_numeric(rows[column], errors='coerce').notna().any() else None)
    gap = lambda column: _week_ratio(frame.dropna(subset=[column]), column)
    return {'offers': int(len(rows)), 'fixtures': int(rows.fixture_key.nunique()), 'weeks': int(rows.week.nunique()),
            'cagey_tier_picks': int(rows.in_cagey_tier.sum()), 'value_list_picks': int(rows.in_value_shortlist.sum()),
            'mean_odds': float(rows.offered_decimal_odds.mean()), 'mean_gap_points': mean('gap_points'),
            'observed_no_loss_rate': float(rows.observed_no_loss.mean()),
            'cagey_predicted_no_loss': mean('cagey_no_loss_probability'),
            'research_predicted_no_loss': mean('research_no_loss_probability'),
            'pinnacle_predicted_no_loss': mean('market_no_loss_probability'),
            'observed_minus_cagey': gap('_vs_cagey'), 'observed_minus_research': gap('_vs_research'),
            'observed_minus_pinnacle': gap('_vs_pinnacle'),
            'hit_rate': float((rows['return'] > 1e-12).mean()), 'flat_stake_return': _week_ratio(rows)}


def _reading(difference, better='new better', worse='new worse') -> str:
    if not difference or difference['interval_reading'] is None:
        return 'not measurable'
    return {'above zero': better, 'below zero': worse, 'spans zero': 'no measurable difference'}[
        difference['interval_reading']]


def master_flag_stats(frame, weeks) -> dict:
    """Bets the inspection flag fires on: how many (per week of the period), and their observed no-loss rate
    against the cagey tier's (and the research view's) predicted rate, whole weeks resampled."""
    stats = master_category_stats(frame)
    stats.update(weeks_in_period=int(weeks), weeks_with_flag=int(frame.week.nunique()) if len(frame) else 0,
                 per_week=float(len(frame) / weeks) if weeks else None)
    return stats


def master_tier_stats(frame, variant) -> dict:
    """One variant's list by tier (safe, fill, risky fill): picks, odds, return, and the observed no-loss and profit
    rates against the probabilities that variant ranked with."""
    import master_reconciliation as mr
    out = {}
    for tier in mr.TIERS:
        part = frame.loc[frame[f'{variant}_tier'].eq(tier)]
        if part.empty:
            out[tier] = {'picks': 0}
            continue
        nl, pr = (pd.to_numeric(part[f'{variant}_{k}'], errors='coerce') for k in ('no_loss', 'profit'))
        gaps = part.assign(_nl=part.observed_no_loss - nl, _pr=part.observed_profit - pr)
        out[tier] = {**master_list_stats(part), 'predicted_no_loss': float(nl.mean()),
                     'observed_profit_rate': float(part.observed_profit.mean()), 'predicted_profit': float(pr.mean()),
                     'observed_minus_predicted_no_loss': _week_ratio(gaps, '_nl'),
                     'observed_minus_predicted_profit': _week_ratio(gaps, '_pr')}
    return out


def master_list_size(part, chosen, target, evaluated=None) -> dict:
    """Per week of a period: how many matches were evaluated, how many the nominations cover (any nominated offer;
    with a market view, i.e. a no-loss chance and a chance of profit), and how many picks a list made; how often the
    nominations cover fewer than `target` matches (rule v4: the list is then shorter). The week index is every week
    with an evaluated fixture (`evaluated`: phase/week/fixture_key rows of the period), so a week with fixtures but no
    nomination counts as 0 nominated matches and 0 picks."""
    viewed = part.loc[pd.to_numeric(part.ranking_no_loss_probability, errors='coerce').notna()
                      & pd.to_numeric(part.ranking_profit_probability, errors='coerce').notna()]
    source = evaluated if evaluated is not None and len(evaluated) else part
    fixtures = source.groupby('week').fixture_key.nunique()
    index = fixtures.index.union(part.week.unique()).union(chosen.week.unique()) if len(part) else fixtures.index
    fixtures = fixtures.reindex(index, fill_value=0)
    covered = part.groupby('week').fixture_key.nunique().reindex(index, fill_value=0)
    with_view = viewed.groupby('week').fixture_key.nunique().reindex(index, fill_value=0)
    picks = chosen.groupby('week').size().reindex(index, fill_value=0)
    describe = lambda s: {'min': int(s.min()), 'median': float(s.median()), 'max': int(s.max())} if len(s) else None
    return {'weeks': int(len(covered)), 'evaluated_fixtures_per_week': describe(fixtures),
            'weeks_without_nomination': int((covered == 0).sum()),
            'picks_per_week_mean': float(picks.sum() / len(index)) if len(index) else None,
            'nominated_fixtures_per_week': describe(covered),
            'nominated_fixtures_with_market_view_per_week': describe(with_view),
            'weeks_nominations_cover_fewer_than_target': int((covered < target).sum()),
            'weeks_with_view_fewer_than_target': int((with_view < target).sum()),
            'weeks_list_short': int((picks < target).sum()), 'picks_per_week': describe(picks),
            'short_weeks': [{'week': str(w), 'evaluated_fixtures': int(fixtures[w]), 'nominated_fixtures': int(covered[w]),
                             'with_market_view': int(with_view[w]), 'picks': int(picks[w])}
                            for w in index if picks[w] < target]}


def master_summary(frames, synthetic, fixtures, cfg, sharpening=None, evaluated=None) -> dict:
    """Per period: the final new master (fill rule, the probabilities the pass rule chose) against the live master
    (C's value list, as live), PR #172's safe-only rule and with vs without sharpening; results by tier; #172's
    labels, gap categories and inspection flag on the nominated offers; PR #171's rule for continuity; C6 against
    C. `sharpening` is master_backtest's sharpening output (check, fits, final)."""
    import master_reconciliation as mr
    rcfg = mr.load_config()
    sharpening = sharpening or {}
    final = sharpening.get('final', 'fill_current')
    previous = f'{MASTER_PREVIOUS}_decision'
    shortlisted = lambda f, column: f.loc[f[column].eq('SHORTLISTED')]
    periods = {}
    # Every evaluated fixture (master_evaluated), else the rows of C's frame.
    evaluated_all = evaluated if evaluated is not None else sharpening.get('evaluated')
    for period in MASTER_PERIODS:
        base = frames['C'].loc[frames['C'].phase == period]
        evaluated = (evaluated_all.loc[evaluated_all.phase == period] if evaluated_all is not None
                     and len(evaluated_all) else base[['phase', 'week', 'fixture_key']])
        if evaluated.empty and base.empty:
            continue
        # Weeks: every week with an evaluated fixture of the period, nominated or not.
        weeks = int(pd.Index(evaluated.week.unique()).union(base.week.unique()).size)
        live = base.loc[base.live_master_rank.notna()]
        stats = lambda f: {**master_list_stats(f), 'picks_per_week': float(len(f) / weeks) if weeks else None}
        lists, views = {}, {}
        for name, frame in frames.items():
            part = frame.loc[frame.phase == period]
            nominated = part.loc[part.nominated.eq(True)]
            new = shortlisted(part, 'new_master_decision')
            chosen = {v: shortlisted(part, f'{v}_decision') for v, _ in MASTER_VARIANTS}
            old = shortlisted(part, previous)
            lists[name] = {'new': new, 'offers': nominated}
            flag = lambda f: f.loc[f.inspection_flag.eq(True)]
            same = lambda a, b: int(len(set(zip(a.week, a.fixture_key)) & set(zip(b.week, b.fixture_key))))
            differences = {
                'final_minus_live_master': _difference(new, live),
                'final_minus_safe_only_172': _difference(new, chosen['safe_only']),
                'fill_effect_fill_current_minus_safe_only': _difference(chosen['fill_current'], chosen['safe_only']),
                'sharpening_effect_fill_sharpened_minus_fill_current': _difference(chosen['fill_sharpened'],
                                                                                   chosen['fill_current']),
                'final_minus_previous_rule_171': _difference(new, old)}
            views[name] = {
                'final_new_master': stats(new),
                'lists': {'fill_current': stats(chosen['fill_current']),
                          'fill_sharpened': stats(chosen['fill_sharpened']),
                          'safe_only_172': stats(chosen['safe_only']), 'previous_rule_171': stats(old)},
                'differences': differences,
                'readings': {k: _reading(v) for k, v in differences.items()},
                'by_tier': {'final': master_tier_stats(part, final),
                            'fill_current': master_tier_stats(part, 'fill_current'),
                            'fill_sharpened': master_tier_stats(part, 'fill_sharpened')},
                'labels_on_list': {t: int(new[c].eq(True).sum()) for c, t in mr.LABELS},
                'nominated_offers': int(len(nominated)),
                'list_size': master_list_size(nominated, new, int(rcfg['target_fixtures']), evaluated),
                'offers_by_group_nominated': {g: int(nominated.new_master_group.eq(g).sum()) for g in mr.GROUPS},
                'gap_checks_nominated': {k: int(nominated.gap_check.eq(k).sum()) for k in mr.GAP_CHECKS},
                'bets_by_gap_check_nominated': {k: master_category_stats(nominated.loc[nominated.gap_check.eq(k)])
                                                for k in MASTER_GAP_CATEGORIES},
                'inspection_flag': {
                    'offers': master_flag_stats(flag(nominated), weeks), 'on_list': master_flag_stats(flag(new), weeks),
                    'offers_reaching_cagey_0_85': int((pd.to_numeric(nominated.cagey_no_loss_probability,
                                                                     errors='coerce') + 1e-9
                                                       >= rcfg['inspection_flag']['min_cagey_no_loss']).sum()),
                    'max_cagey_no_loss': float(pd.to_numeric(part.cagey_no_loss_probability, errors='coerce').max())},
                'overlap': {'live_picks': int(len(live)), 'final_picks': int(len(new)),
                            'same_fixture_as_live': same(new, live),
                            'same_offer_as_live': int(len(set(zip(new.week, new.fixture_key, new.market))
                                                          & set(zip(live.week, live.fixture_key, live.market)))),
                            'same_fixture_as_safe_only': same(new, chosen['safe_only'])}}
        compare = {}
        if {'C', 'C6'} <= set(lists):
            c, c6 = lists['C'], lists['C6']
            compare = {
                'final_return_C6_minus_C': _difference(c6['new'], c['new']),
                'same_final_picks': int(len(set(zip(c['new'].week, c['new'].fixture_key, c['new'].market))
                                            & set(zip(c6['new'].week, c6['new'].fixture_key, c6['new'].market)))),
                'reading': 'Inclusion, fill and ranking read the market view only, so C and C6 differ only through the '
                           'value list\'s nominations (step 1\'s pool) and the labels and flags.'}
        periods[period] = {
            'fixtures': int(evaluated.fixture_key.nunique()), 'nominated_fixtures': int(base.fixture_key.nunique()),
            'weeks': weeks,
            'market_book': sorted(base.market_book.unique()), 'live_master': stats(live),
            'research_views': views, 'C6_vs_C': compare}
    check = sharpening.get('check')
    return {'version': VERSION, 'mode': 'master_new_fill_backtest', 'rule': rcfg['version'],
            'safe_only_rule': rcfg['safe_only_rule']['version'], 'previous_rule': rcfg['previous_rule']['version'],
            'rule_config_sha256': hashlib.sha256(json.dumps(rcfg, sort_keys=True).encode()).hexdigest(),
            'config_sha256': hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
            'fixtures': fixtures, 'synthetic_pinnacle_margin_bet365_period': synthetic,
            'sharpening_check': check,
            'final_variant': final,
            'final_uses': (check or {}).get('verdict', {}).get('uses'),
            'sharpening_fits': sharpening.get('fits'),
            'scope': 'Domestic leagues only (no European prices are cached). Offers: Home win, Away win and the main '
                     'AH line, both sides, the only prices the files carry (no plus lines, alternate lines or double '
                     'chance); odds (1.15, 2.00]; cost 0. The live master and every step of the new master (rule v4) draw '
                     'from the nominated pool only (the picks of the value list and the cagey list among these '
                     'offers). Research view C or C6 (value list, p_r, labels and the flag), cagey view D (current, or '
                     'sharpened walk-forward), Pinnacle margin-free reference = binary margin-free 1X2 for wins and AH '
                     '+/-0.5, else M. The live master is always built on C\'s value list, as live; the safe-only rule '
                     'is PR #172\'s (step 1 alone, current probabilities); PR #171\'s rule (master_rule_v1) for '
                     'continuity. Slate = calendar week, 15-match target. Locked: no holdout match is read. '
                     'Development deciding, validation a check, retrospective (synthetic Pinnacle-like prices from '
                     'Bet365) a diagnostic. Observed no-loss = return >= 0; observed profit = return > 0.',
            'periods': periods}


# ---------------------------------------------------------------------------
# Shortlist entry audit (--mode lists): the value list's and the cagey tier's entry rules, one at a time
# ---------------------------------------------------------------------------

LISTS_RESEARCH = ('C', 'C6')  # the value list judged with C (live when audited, #174); C6 for information only
LISTS_TARGET = 15


def lists_margins(fixtures):
    """Margins for the Bet365-period synthetic Pinnacle-like prices: Pinnacle's average 1X2, main-AH and O/U 2.5
    overround over the Pinnacle-period fixtures (as the master backtest)."""
    pre = [f for f in fixtures if f['market_book'] == 'pinnacle']
    if not pre:
        return None
    return {key: float(np.mean([sum(1 / p for p in (f[key][1:] if key == 'ah' else f[key])) - 1 for f in pre]))
            for key in ('hda', 'ah', 'ou')}


def lists_offers(fixture, research='C', synthetic=None, ah_margin=None):
    """Every offer of one match in the audit's pool (docs/plan.md, fixed 14 Nov 2026), with both lists' scores and
    its settlement. `kind`: 'real' (home/away win, main AH line at Pinnacle's own price, Pinnacle period),
    'reconstructed' (the same offers in the Bet365 period: Bet365's margin-free probability plus Pinnacle's average
    margin, `synthetic`; never counted as a real price), 'derived' (double chance 1X/X2/12 and draw no bet from the
    margin-free 1X2 plus that match's 1X2 overround, or Pinnacle's average one in the Bet365 period) or 'synthetic'
    (alternate AH lines main -1 to +1 and Over 1.5: no historical price; accuracy only). Nothing in the selection
    reads the settlement fields (`observed_no_loss`, `return`)."""
    import market_implied as mi
    import shortlist_entry_audit as sea
    from asian_handicap import label
    from ah_close_backtest import settle
    if ah_margin is None:
        import master_reconciliation as mr
        ah_margin = float(mr.load_config()['market_view']['fair']['pinnacle_average_margin'])
    h, d, a = mi.devig_three_way(*fixture['hda'])
    line, ph, pa = fixture['ah']
    q_home = (1 / ph) / (1 / ph + 1 / pa)
    hda_margin = synthetic['hda'] if synthetic else sum(1 / p for p in fixture['hda']) - 1
    ou_margin = synthetic['ou'] if synthetic else sum(1 / p for p in fixture['ou']) - 1
    win_prices = list(fixture['hda'][::2]) if synthetic is None else [1 / (h * (1 + synthetic['hda'])),
                                                                     1 / (a * (1 + synthetic['hda']))]
    ah_prices = [ph, pa] if synthetic is None else [1 / (q_home * (1 + synthetic['ah'])),
                                                   1 / ((1 - q_home) * (1 + synthetic['ah']))]
    one_x_two = {('home', -.5): h, ('away', -.5): a, ('home', .5): h + d, ('away', .5): d + a}
    research_grid, cagey_grid, market_grid = fixture.get(research), fixture['D'], fixture['M']
    margin, goals = fixture['margin'], fixture['total_goals']
    margins_d, probs_d = (np.asarray(x, float) for x in cagey_grid)
    p_narrow = float(probs_d[np.abs(margins_d) <= 1].sum())

    def handicap(side, point, price, kind, alternate=False, market=None, market_to_bet=None):
        side_margin = margin if side == 'home' else -margin
        won, lost = settle(side_margin, point)
        binary = one_x_two.get((side, point))
        return {'market': market or label(side, point), 'market_to_bet': market_to_bet or market or label(side, point),
                'handicap_side': side, 'handicap_line': float(point), 'price': float(price), 'kind': kind,
                'alternate': alternate, 'binary_fair': 1 / binary if binary else None,
                'research_mass': _mass(research_grid, side, point) if research_grid is not None else None,
                'cagey_mass': _mass(cagey_grid, side, point),
                'return': float(won * (price - 1) - lost)}

    def binary(market, p_market, research_p, cagey_p, happened, price, kind, side=None, point=None):
        mass = lambda p: None if p is None else np.array([p, 0., 0., 0., 1 - p])
        return {'market': market, 'market_to_bet': market, 'handicap_side': side, 'handicap_line': point,
                'price': float(price), 'kind': kind, 'alternate': False, 'binary_fair': 1 / p_market,
                'research_mass': mass(research_p), 'cagey_mass': mass(cagey_p),
                'return': float(price - 1) if happened else -1.}

    # Bet365 period: wins and the main AH line are Bet365 prices moved to a Pinnacle-like margin, not real Pinnacle
    # prices, so they are 'reconstructed' and kept out of every real-price return.
    quoted = 'real' if synthetic is None else 'reconstructed'
    research_margins = (None if research_grid is None else
                        (np.asarray(research_grid[0], float), np.asarray(research_grid[1], float)))
    p12 = lambda grid: float(grid[1][grid[0] != 0].sum())
    offers = [
        binary('Home win', h, None, None, margin > 0, win_prices[0], quoted, 'home', -.5),
        binary('Away win', a, None, None, margin < 0, win_prices[1], quoted, 'away', -.5),
        handicap('home', line, ah_prices[0], quoted),
        handicap('away', -line, ah_prices[1], quoted),
        binary('Double Chance 1X', h + d, None, None, margin >= 0, 1 / ((h + d) * (1 + hda_margin)), 'derived', 'home', .5),
        binary('Double Chance X2', d + a, None, None, margin <= 0, 1 / ((d + a) * (1 + hda_margin)), 'derived', 'away', .5),
        binary('Double Chance 12', h + a, None if research_margins is None else p12(research_margins),
               p12((margins_d, probs_d)), margin != 0, 1 / ((h + a) * (1 + hda_margin)), 'derived'),
        handicap('home', 0., (h + a) / (h * (1 + hda_margin)), 'derived', market='Asian Handicap Home +0.00',
                 market_to_bet='Draw No Bet Home'),
        handicap('away', 0., (h + a) / (a * (1 + hda_margin)), 'derived', market='Asian Handicap Away +0.00',
                 market_to_bet='Draw No Bet Away'),
    ]
    # Win and double chance settle exactly like AH -0.5 / +0.5: both views' settlement from their own grids.
    for offer in offers[:2] + offers[4:6]:
        point = offer['handicap_line']
        offer['research_mass'] = _mass(research_grid, offer['handicap_side'], point) if research_grid is not None else None
        offer['cagey_mass'] = _mass(cagey_grid, offer['handicap_side'], point)
    p_over_market = fixture['over15']['M']
    over_research = (fixture.get('over15') or {}).get(research)
    # Over 1.5: the cagey tier's v5 basis is the uncorrected market grid (M), not D.
    offers.append(binary('Over 1.5', p_over_market, over_research, p_over_market, goals >= 2,
                         1 / (p_over_market * (1 + ou_margin)), 'synthetic'))
    for step in range(-4, 5):
        point = line + step / 4
        if step == 0:
            continue
        for side, side_line in (('home', point), ('away', -point)):
            fair = _mass(market_grid, side, side_line)
            win, loss = fair[0] + fair[1] / 2, fair[4] + fair[3] / 2
            if win <= 0:
                continue
            price = (1 + loss / win) / (1 + ah_margin)
            if price > 1:
                offers.append(handicap(side, side_line, price, 'synthetic', alternate=True))
    for offer in offers:
        price = offer['price']
        offer['r'] = sea.scored(offer['research_mass'], price) if offer['research_mass'] is not None else None
        offer['c'] = sea.scored(offer['cagey_mass'], price)
        offer['observed_no_loss'] = float(offer['return'] >= -1e-12)
        offer['observed_win'] = float(offer['return'] > 1e-12)
        offer['p_narrow'] = p_narrow
        offer['group'] = sea.market_group(offer)
        if offer['kind'] == 'synthetic':
            offer['return'] = None  # no historical price: judged on accuracy only, never on return
    return offers


def lists_pick_rows(fixtures_offers, select, rules):
    """Every pick of one list under `rules`, one row per pick with its quality fields."""
    rows = []
    for fixture, offers in fixtures_offers:
        for offer, rank in select(offers, rules):
            rows.append({'phase': fixture['phase'], 'week': fixture['week'], 'date': fixture['date'],
                         'league': fixture['league'], 'fixture_key': fixture['fixture_key'], 'market': offer['market'],
                         'market_to_bet': offer['market_to_bet'], 'group': offer['group'], 'kind': offer['kind'],
                         'alternate': offer['alternate'], 'rank': rank, 'price': offer['price'],
                         'observed_no_loss': offer['observed_no_loss'], 'observed_win': offer['observed_win'],
                         'cagey_no_loss': offer['c']['no_loss'], 'cagey_profit': offer['c']['profit'],
                         'cagey_ev': offer['c']['ev'],
                         'research_no_loss': offer['r']['no_loss'] if offer['r'] else None,
                         'research_profit': offer['r']['profit'] if offer['r'] else None,
                         'research_ev': offer['r']['ev'] if offer['r'] else None,
                         'quality': offer['observed_no_loss'] - offer['c']['no_loss'],
                         'quality_win': offer['observed_win'] - offer['c']['profit'],
                         'return': offer['return'], '_offer': offer})
    return pd.DataFrame(rows)


def _returns(frame, kinds):
    part = frame.loc[frame.kind.isin(kinds)]
    return part.assign(**{'return': part['return'].astype(float)}) if len(part) else part


def lists_set_stats(frame, weeks) -> dict:
    """Quality (observed no-loss minus the cagey tier's predicted), its win version, flat-stake return (real
    Pinnacle prices; real plus derived; reconstructed Bet365-period prices apart) and coverage of one set of bets."""
    if frame.empty:
        return {'bets': 0, 'matches': 0, 'bets_per_week': 0.0, 'matches_per_week': 0.0}
    real = _returns(frame, ['real'])
    priced = _returns(frame, ['real', 'derived'])
    rebuilt = _returns(frame, ['reconstructed'])
    matches = int(frame[['week', 'fixture_key']].drop_duplicates().shape[0])
    return {'bets': int(len(frame)), 'matches': matches, 'weeks_with_bets': int(frame.week.nunique()),
            'bets_per_week': float(len(frame) / weeks), 'matches_per_week': float(matches / weeks),
            'by_kind': {k: int(v) for k, v in frame.kind.value_counts().items()},
            'by_group': {k: int(v) for k, v in frame.group.value_counts().items()},
            'mean_odds': float(frame.price.mean()), 'observed_no_loss': float(frame.observed_no_loss.mean()),
            'cagey_predicted_no_loss': float(frame.cagey_no_loss.mean()),
            'quality': _week_ratio(frame, 'quality'), 'quality_win': _week_ratio(frame, 'quality_win'),
            'return_real_prices': _week_ratio(real) if len(real) else None,
            'return_real_and_derived_prices': _week_ratio(priced) if len(priced) else None,
            'return_reconstructed_prices': _week_ratio(rebuilt) if len(rebuilt) else None,
            'real_price_bets': int(len(real)), 'derived_price_bets': int(len(priced) - len(real)),
            'reconstructed_price_bets': int(len(rebuilt))}


def lists_difference(a, b, value='quality', kind='real'):
    """mean(a) - mean(b), same weeks resampled; for return, only bets priced as `kind` ('real' or 'reconstructed')."""
    if a.empty or b.empty:
        return None
    if value == 'return':
        a, b = _returns(a, [kind]), _returns(b, [kind])
        if a.empty or b.empty:
            return None
    return _difference(a, b, value)


# Rank rules: the chosen pick against its runner-up in the same fixture and market group (contested groups only),
# paired per group, whole weeks resampled. 'second' = the next eligible bet; 'rest' = every lower-ranked eligible bet.
RANK_TESTS = {'order_within_group': 'second', 'picks_per_match': 'rest'}


def lists_paired_ranks(frame, runner_up='second') -> pd.DataFrame:
    """One row per contested (week, fixture, market group): the first-ranked pick's quality minus its runner-up's
    (rank 2, or the mean of ranks 2+), the same for the win version, and for return where every bet compared has a
    price of the same kind (real or reconstructed). Uncontested groups (one eligible bet) are left out."""
    columns = ['week', 'fixture_key', 'group', 'diff_quality', 'diff_quality_win', 'diff_return', 'return_kind']
    if frame.empty:
        return pd.DataFrame(columns=columns)
    keys = ['week', 'fixture_key', 'group']
    first = frame.loc[frame['rank'].eq(1)].set_index(keys)
    rest = frame.loc[frame['rank'].eq(2) if runner_up == 'second' else frame['rank'].ge(2)].copy()
    if first.empty or rest.empty:
        return pd.DataFrame(columns=columns)
    rest['_ret'] = pd.to_numeric(rest['return'], errors='coerce')
    agg = rest.groupby(keys).agg(q=('quality', 'mean'), qw=('quality_win', 'mean'), ret=('_ret', 'mean'),
                                 kinds=('kind', lambda k: '|'.join(sorted(set(k)))),
                                 priced=('_ret', lambda r: bool(r.notna().all())))
    joined = first.join(agg, how='inner')
    first_ret = pd.to_numeric(joined['return'], errors='coerce')
    same = (joined.priced & first_ret.notna() & joined.kinds.eq(joined.kind)
            & joined.kind.isin(['real', 'reconstructed']))
    out = pd.DataFrame({'diff_quality': joined.quality - joined.q, 'diff_quality_win': joined.quality_win - joined.qw,
                        'diff_return': (first_ret - joined.ret).where(same), 'return_kind': joined.kind.where(same)})
    return out.reset_index()[columns]


def lists_paired_stats(paired) -> dict:
    """Pass minus fail for a rank rule: mean paired difference per contested group, whole weeks resampled."""
    if paired.empty:
        return {'pass_minus_fail': None, 'contested_groups': 0}
    out = {'pass_minus_fail': _week_ratio(paired.assign(diff_quality=paired.diff_quality.astype(float)), 'diff_quality'),
           'pass_minus_fail_win': _week_ratio(paired.assign(diff_quality_win=paired.diff_quality_win.astype(float)),
                                              'diff_quality_win'),
           'contested_groups': int(len(paired))}
    for kind in ('real', 'reconstructed'):
        part = paired.loc[paired.return_kind.eq(kind)]
        out[f'pass_minus_fail_return_{kind}_prices'] = (
            _week_ratio(part.assign(diff_return=part.diff_return.astype(float)), 'diff_return') if len(part) else None)
        out[f'paired_{kind}_price_groups'] = int(len(part))
    return out


def lists_rule_period(test, name, picks, period, weeks):
    """One rule, one list, one period: pass vs fail, looser and tighter against today."""
    part = lambda rules: picks(rules).pipe(lambda f: f.loc[f.phase.eq(period)] if len(f) else f)
    today = part(sea_today())
    base = part(test['removed']) if test['removed'] is not None else today
    if base.empty:
        return None
    if test['name'] in RANK_TESTS:
        runner_up = RANK_TESTS[test['name']]
        paired = lists_paired_ranks(base, runner_up)
        contested = set(zip(paired.week, paired.fixture_key, paired.group))
        inside = pd.Series([k in contested for k in zip(base.week, base.fixture_key, base.group)], index=base.index)
        passed = base.loc[inside & base['rank'].eq(1)]
        failed = base.loc[inside & (base['rank'].eq(2) if runner_up == 'second' else base['rank'].ge(2))]
        out = {'today': lists_set_stats(today, weeks), 'pass': lists_set_stats(passed, weeks),
               'fail': lists_set_stats(failed, weeks), 'comparison': f'paired within contested groups ({runner_up})',
               **lists_paired_stats(paired)}
    else:
        passed = base.loc[[test['passes'](o, k) for o, k in zip(base._offer, base['rank'])]]
        failed = base.drop(passed.index)
        out = {'today': lists_set_stats(today, weeks), 'pass': lists_set_stats(passed, weeks),
               'fail': lists_set_stats(failed, weeks), 'pass_minus_fail': lists_difference(passed, failed),
               'pass_minus_fail_return_real_prices': lists_difference(passed, failed, 'return'),
               'pass_minus_fail_return_reconstructed_prices': lists_difference(passed, failed, 'return',
                                                                               'reconstructed')}
    for step in ('looser', 'tighter'):
        if test[step] is None:
            continue
        other = part(test[step])
        out[step] = lists_set_stats(other, weeks)
        out[f'{step}_minus_today'] = lists_difference(other, today)
        out[f'{step}_minus_today_return_real_prices'] = lists_difference(other, today, 'return')
        out[f'{step}_minus_today_return_reconstructed_prices'] = lists_difference(other, today, 'return',
                                                                                  'reconstructed')
        if step == 'looser':
            out['looser_adds_coverage'] = bool(len(other) > len(today) or out['looser']['matches'] > out['today']['matches'])
        # Context, not deciding: the bets the step adds (looser) or removes (tighter) relative to today.
        key = lambda f: list(zip(f.fixture_key, f.market_to_bet, f.price)) if len(f) else []
        if step == 'looser':
            kept = set(key(today))
            moved = other.loc[[k not in kept for k in key(other)]] if len(other) else other
        else:
            kept = set(key(other))
            moved = today.loc[[k not in kept for k in key(today)]] if len(today) else today
        out[f'{step}_{"added" if step == "looser" else "removed"}_bets'] = lists_set_stats(moved, weeks)
    if test['name'] == 'order_within_group':
        alternative = part(sea_rules(ev_first=True))
        out['ev_first_order'] = lists_set_stats(alternative, weeks)
        out['ev_first_minus_today'] = lists_difference(alternative, today)
    return out


def sea_today():
    import shortlist_entry_audit as sea
    return sea.TODAY


def sea_rules(**changes):
    import shortlist_entry_audit as sea
    return sea.with_rules(**changes)


def lists_runs(frame, pool_counts, period) -> dict:
    """Runs (kickoff days) whose picks cover at least 15 matches; also over days with at least 15 priced matches."""
    days = {d: n for (p, d), n in pool_counts.items() if p == period}
    covered = (frame.loc[frame.phase.eq(period)].groupby('date').fixture_key.nunique()
               if len(frame) else pd.Series(dtype=int))
    big = [d for d, n in days.items() if n >= LISTS_TARGET]
    hit = lambda ds: int(sum(int(covered.get(d, 0)) >= LISTS_TARGET for d in ds))
    return {'days': len(days), 'days_covering_15': hit(days), 'share_covering_15': hit(days) / len(days) if days else None,
            'days_with_15_priced_matches': len(big), 'covering_15_on_those_days': hit(big),
            'share_on_those_days': hit(big) / len(big) if big else None,
            'mean_matches_per_day': float(np.mean([int(covered.get(d, 0)) for d in days])) if days else None}


def lists_backtest(cache, cfg, workers=None, leagues=None):
    """Locked (development, validation, retrospective; the holdout is skipped before it is read): the master
    backtest's per-match inputs, with C6 attached."""
    leagues = list(leagues or cfg['leagues'])
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(master_league, leagues, [str(cache)] * len(leagues), [cfg] * len(leagues)))
    fixtures = [f for rows, _ in parts for f in rows]
    master_attach_c6(fixtures, [r for _, research in parts for r in research], cfg)
    if any(f['phase'] not in MASTER_PERIODS for f in fixtures):
        raise ValueError('The shortlist entry audit scored a period outside development, validation, retrospective')
    return fixtures


def lists_summary(fixtures, cfg) -> tuple:
    """Every rule test for both lists, the verdicts, and the combined effect of the proposed changes."""
    import shortlist_entry_audit as sea
    import master_reconciliation as mr
    synthetic = lists_margins(fixtures)
    ah_margin = float(mr.load_config()['market_view']['fair']['pinnacle_average_margin'])
    offers = {name: [(f, lists_offers(f, name, synthetic if f['market_book'] == 'bet365' else None, ah_margin))
                     for f in fixtures] for name in LISTS_RESEARCH}
    cache = {}

    def picks(list_name, research):
        select = sea.value_select if list_name == 'value' else sea.cagey_select
        pool = offers[research if list_name == 'value' else 'C']

        def get(rules):
            key = (list_name, research if list_name == 'value' else 'D', rules)
            if key not in cache:
                cache[key] = lists_pick_rows(pool, select, rules)
            return cache[key]
        return get

    weeks = {p: len({f['week'] for f in fixtures if f['phase'] == p}) for p in MASTER_PERIODS}
    pool_counts = Counter((f['phase'], f['date']) for f in fixtures)
    views = {'value': ('C', 'C6'), 'cagey': ('D',)}
    tests = {}
    for test in sea.RULE_TESTS:
        tests[test['name']] = {'today': test['today'], 'lists': {}}
        for list_name in test['lists']:
            for view in views[list_name]:
                getter = picks(list_name, view if list_name == 'value' else 'C')
                per = {p: lists_rule_period(test, list_name, getter, p, weeks[p]) for p in MASTER_PERIODS}
                entry = {'periods': per}
                if view != 'C6':
                    entry.update(sea.verdict(per.get('development'), per.get('validation')))
                tests[test['name']]['lists'][f'{list_name}:{view}'] = entry
    # Combined effect: every loosen/tighten verdict applied together, per list.
    changes = {'value': [], 'cagey': []}
    for test in sea.RULE_TESTS:
        for list_name in test['lists']:
            entry = tests[test['name']]['lists'][f"{list_name}:{'C' if list_name == 'value' else 'D'}"]
            step = {'loosen': 'looser', 'tighten': 'tighter'}.get(entry['verdict'])
            if step:
                changes[list_name].append({'rule': test['name'], 'step': step, 'change': test['changes'][step]})
    proposed = {k: sea.combined_rules([c['change'] for c in v]) for k, v in changes.items()}
    combined = {}
    for period in MASTER_PERIODS:
        out = {}
        for label, rules in (('today', {'value': sea.TODAY, 'cagey': sea.TODAY}), ('proposed', proposed),
                             ('today_main_line_only', {'value': sea.with_rules(main_line_only=True),
                                                       'cagey': sea.with_rules(main_line_only=True)})):
            value = picks('value', 'C')(rules['value'])
            cagey = picks('cagey', 'C')(rules['cagey'])
            value, cagey = (f.loc[f.phase.eq(period)] if len(f) else f for f in (value, cagey))
            union = pd.concat([value, cagey]).drop_duplicates(['fixture_key', 'market_to_bet', 'price']) if len(value) or len(cagey) else value
            out[label] = {'value': lists_set_stats(value, weeks[period]), 'cagey': lists_set_stats(cagey, weeks[period]),
                          'both_lists': lists_set_stats(union, weeks[period]),
                          'runs': lists_runs(union, pool_counts, period)}
            out[label]['_frames'] = (value, cagey, union)
        today, new = out['today']['_frames'], out['proposed']['_frames']
        out['proposed_minus_today'] = {k: lists_difference(n, t) for k, n, t in zip(('value', 'cagey', 'both_lists'), new, today)}
        out['proposed_minus_today_return_real_prices'] = {
            k: lists_difference(n, t, 'return') for k, n, t in zip(('value', 'cagey', 'both_lists'), new, today)}
        out['proposed_minus_today_return_reconstructed_prices'] = {
            k: lists_difference(n, t, 'return', 'reconstructed')
            for k, n, t in zip(('value', 'cagey', 'both_lists'), new, today)}
        value_today, cagey_today = today[0], today[1]
        same = (set(zip(value_today.fixture_key, value_today.market_to_bet, value_today.price))
                & set(zip(cagey_today.fixture_key, cagey_today.market_to_bet, cagey_today.price))) if len(value_today) else set()
        out['today_same_offer_on_both_lists'] = {'bets': len(same), 'share_of_value_list': len(same) / len(value_today)
                                                 if len(value_today) else None}
        for label in ('today', 'proposed', 'today_main_line_only'):
            out[label].pop('_frames')
        combined[period] = out
    today_picks = pd.concat([picks('value', v)(sea.TODAY).assign(list='value', view=v) for v in LISTS_RESEARCH]
                            + [picks('cagey', 'C')(sea.TODAY).assign(list='cagey', view='D')], ignore_index=True)
    summary = {'version': VERSION, 'mode': 'shortlist_entry_audit',
               'config_sha256': hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
               'fixtures': len(fixtures), 'weeks': weeks, 'synthetic_pinnacle_margins_bet365_period': synthetic,
               'scope': 'Domestic leagues only (no European prices). Offers: home/away win and the main AH line at real '
                        'prices; double chance 1X/X2/12 and draw no bet at derived prices (margin-free 1X2 plus that '
                        "match's 1X2 overround); alternate AH lines (main -1.00 to +1.00) and Over 1.5 at synthetic prices "
                        '(no historical price; accuracy only, never return). Bet365 period: home/away win and the main '
                        "AH line are 'reconstructed' (Bet365's margin-free probabilities plus Pinnacle's average "
                        'margin), never counted as real prices; their return is reported apart. Rank rules (order '
                        'within a group, picks per group) pair the chosen pick with its runner-up in the same contested '
                        "fixture and group. Quality = observed no-loss minus the cagey tier's predicted no-loss "
                        "(Over 1.5: M's), per bet, whole weeks resampled. "
                        'Locked: no holdout match is read.',
               'rule_tests': tests, 'proposed_changes': changes, 'combined': combined}
    return summary, today_picks.drop(columns='_offer')


def git_commit():
    try:
        return subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--mode', choices=('historical', 'live', 'parity', 'european', 'master', 'lists'), default='historical')
    parser.add_argument('--cache', type=Path, default=Path('.football_cache'))
    parser.add_argument('--root', type=Path, default=Path('football_output_v2'))
    parser.add_argument('--config', type=Path, default=CONFIG)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--leagues', nargs='+')
    parser.add_argument('--declaration', type=Path, help='Scores the locked holdout for one declared candidate, once')
    parser.add_argument('--workers', type=int)
    parser.add_argument('--rate-variants', nargs='+', choices=sorted(RATE_VARIANTS), default=[],
                        help='Historical locked runs only: also score these C8 variants (offline research)')
    parser.add_argument('--cagey-candidates', nargs='+', choices=sorted(CAGEY_CANDIDATES), default=[],
                        help='Historical locked runs only: also score these cagey candidates (offline research)')
    parser.add_argument('--feature-candidates', nargs='+', choices=sorted(FEATURE_CANDIDATES), default=[],
                        help='Historical locked runs only: also score these FotMob feature candidates (offline research)')
    parser.add_argument('--no-loss-candidates', nargs='+', choices=sorted(NO_LOSS_CANDIDATES), default=[],
                        help='Historical locked runs only: also score these research no-loss candidates (C6S2, A2)')
    parser.add_argument('--release-gate', metavar='CANDIDATE:BASELINE',
                        help='Historical locked runs only: also write release_gate.json, release-gate-v2 on development, '
                             'validation and both pooled (docs/release-gate.md); an improvement claim declares it')
    args = parser.parse_args(argv)
    if args.release_gate and (args.mode != 'historical' or args.declaration):
        raise ValueError('--release-gate is for locked historical runs only (a declaration is judged by its own gate)')
    if args.rate_variants and (args.mode != 'historical' or args.declaration):
        raise ValueError('--rate-variants is for locked historical runs only')
    if args.cagey_candidates and (args.mode != 'historical' or args.declaration):
        raise ValueError('--cagey-candidates is for locked historical runs only')
    if args.feature_candidates and (args.mode != 'historical' or args.declaration):
        raise ValueError('--feature-candidates is for locked historical runs only')
    if args.no_loss_candidates and (args.mode != 'historical' or args.declaration):
        raise ValueError('--no-loss-candidates is for locked historical runs only')
    args.output.mkdir(parents=True, exist_ok=True)
    commit = git_commit()
    if args.mode == 'live':
        records, coverage = live_replay(args.root)
        scores = match_scores(records)
        summary = {'version': VERSION, 'mode': 'live_replay', 'source_commit': commit, 'candidates': CANDIDATES,
                   'scope': {'bookmaker': 'Pinnacle', 'markets': ['native Asian handicap', *BINARY_MARKETS],
                             'offer_window_hours': OFFER_WINDOW.total_seconds() / 3600,
                             'sample_unit': 'verified match (its offers averaged before pairing and resampling)'},
                   'counts': offer_counts(records), 'coverage': dict(coverage),
                   'log_loss_common_cohort': common_cohort(scores) if not scores.empty else [],
                   'paired': {g: {f'{c}_vs_{b}': paired(scores.loc[scores.group == g], b, c)
                                  for b, c in (('C', 'M'), ('C', 'D'), ('C', 'A'), ('M', 'D'))} for g in LIVE_GROUPS},
                   'calibration_binary_offers': offer_calibration(records),
                   'note': 'Integration check on frozen live inputs; too few matches to be release evidence.'}
        hb.write_json(args.output / 'results.json', summary)
        scores.to_csv(args.output / 'match_scores.csv', index=False)
        pd.DataFrame(records).to_csv(args.output / 'offer_scores.csv', index=False)
        return 0
    cfg = json.loads(args.config.read_text(encoding='utf-8'))
    if args.mode == 'parity':
        summary, frame = research_parity(args.root, args.cache, cfg)
        hb.write_json(args.output / 'results.json', {'version': VERSION, 'mode': 'research_parity',
                                                     'source_commit': commit, **summary})
        frame.to_csv(args.output / 'parity_matches.csv', index=False)
        # Research v6 (CE3n, UCL/UEL): its own files, so the C/C6 parity outputs above are unchanged.
        summary, frame = research_ce3n_parity(args.root, args.cache, cfg)
        hb.write_json(args.output / 'ce3n_parity.json', {'version': VERSION, 'mode': 'research_ce3n_parity',
                                                         'source_commit': commit, **summary})
        frame.to_csv(args.output / 'ce3n_parity_matches.csv', index=False)
        return 0
    if args.mode == 'european':
        return european_main(args, cfg, commit)
    if args.mode == 'master':
        if args.declaration:
            raise ValueError('The master backtest is locked: it never scores the holdout')
        frames, synthetic, fixtures, sharpening = master_backtest(args.cache, cfg, args.workers, args.leagues)
        summary = master_summary(frames, synthetic, fixtures, cfg, sharpening)
        hb.write_json(args.output / 'results.json', {**summary, 'source_commit': commit})
        pd.concat([f.assign(research_view=name) for name, f in frames.items()], ignore_index=True).to_csv(
            args.output / 'master_offers.csv', index=False)
        sharpening['events'].to_csv(args.output / 'sharpening_events.csv', index=False)
        return 0
    if args.mode == 'lists':
        if args.declaration:
            raise ValueError('The shortlist entry audit is locked: it never scores the holdout')
        fixtures = lists_backtest(args.cache, cfg, args.workers, args.leagues)
        summary, picks = lists_summary(fixtures, cfg)
        hb.write_json(args.output / 'results.json', {**summary, 'source_commit': commit})
        picks.to_csv(args.output / 'today_picks.csv', index=False)
        return 0
    declaration = setup = keep = None
    run_cfg, ledger, forward = cfg, LEDGER, False
    if args.declaration:
        if args.leagues:
            raise ValueError('A holdout run always covers every configured league')
        period = declared_period(args.declaration)
        if period is not None:  # a forward holdout: its own period and ledger
            run_cfg, ledger, forward = forward_run_config(cfg, args.cache, period), forward_ledger(cfg, period), True
        setup = setup_fingerprint(run_cfg, args.cache)
        declaration = validate_declaration(args.declaration, cfg, setup, ledger)
        keep = {declaration['candidate'], declaration['baseline'], 'M'}
    gate_pair = None
    if declaration is not None and 'release_gate' in declaration:
        gate_pair = (declaration['candidate'], declaration['baseline'])
    elif args.release_gate:
        gate_pair = tuple(args.release_gate.split(':'))
        computed = {*CANDIDATES, *args.cagey_candidates, *args.feature_candidates, *args.rate_variants,
                    *args.no_loss_candidates}
        if len(gate_pair) != 2 or gate_pair[0] == gate_pair[1] or not set(gate_pair) <= computed:
            raise ValueError('--release-gate names two different candidates this run computes, CANDIDATE:BASELINE')
    # The candidates' margin distributions ride on their calib rows (in memory; the setup and config hashes are of
    # run_cfg, unchanged).
    scored_cfg = {**run_cfg, GATE_MARGINS: list(gate_pair)} if gate_pair else run_cfg
    records, folds, coverage, overrounds, sources, calib = historical(
        args.cache, scored_cfg, include_holdout=declaration is not None, keep=keep, leagues=args.leagues,
        workers=args.workers, variants=args.rate_variants, cagey=args.cagey_candidates,
        features=args.feature_candidates, no_loss=args.no_loss_candidates)
    metadata = {'mode': 'forward_holdout' if forward else 'holdout' if declaration else 'historical',
                'source_commit': commit, 'folds': folds, 'inputs': sources,
                'config_sha256': hashlib.sha256(json.dumps(run_cfg, sort_keys=True).encode()).hexdigest()}
    summary = summarize(records, overrounds, coverage, run_cfg, metadata)
    scored_cagey = [c for c in CAGEY_CANDIDATES if c in {*args.cagey_candidates, *(keep or ())}]
    if scored_cagey:  # never in a plain run: its results.json is unchanged
        summary['cagey_candidates'] = {c: CAGEY_CANDIDATES[c] for c in scored_cagey}
    scored_features = [c for c in FEATURE_CANDIDATES if c in {*args.feature_candidates, *(keep or ())}]
    if scored_features:  # never in a plain run: its results.json is unchanged
        summary['feature_candidates'] = {c: FEATURE_CANDIDATES[c] for c in scored_features}
    scored_no_loss = [c for c in NO_LOSS_CANDIDATES if c in {*args.no_loss_candidates, *(keep or ())}]
    if scored_no_loss:  # never in a plain run: its results.json is unchanged
        summary['no_loss_candidates'] = {c: NO_LOSS_CANDIDATES[c] for c in scored_no_loss}
    summary['calibration_1x2'] = calibration(calib)
    summary['calibration_tolerance_check'] = calibration_checks(calib, cfg['calibration_tolerance'])
    cagey_rules = [r for r in calibration_rules(cfg).values() if r.get('kind') == 'cagey_events']
    if cagey_rules:  # rule cagey-events-v1: D against M, and M against itself, per period
        summary['cagey_events_check'] = {r['name']: cagey_events_checks(calib, r) for r in cagey_rules}
    import understat_history as uh
    summary['calibration_1x2_understat_leagues'] = calibration([r for r in calib if r.get('league') in uh.LEAGUES])
    if declaration is not None and 'release_gate' in declaration:  # release-gate-v2 (docs/release-gate.md)
        verdict = holdout_verdict_v2(records, calib, declaration, cfg)
        summary.update(declaration=declaration, setup=setup, holdout_verdict=verdict)
        fixtures = len({r['fixture_key'] for r in records if r['phase'] == 'holdout'})
        record_holdout(declaration, setup, commit, fixtures, verdict, ledger)
    elif declaration is not None:
        verdict = holdout_verdict(records, calib, declaration, summary['bet365_gap'])
        summary.update(declaration=declaration, setup=setup, holdout_verdict=verdict)
        fixtures = len({r['fixture_key'] for r in records if r['phase'] == 'holdout'})
        record_holdout(declaration, setup, commit, fixtures, verdict, ledger)
    hb.write_json(args.output / 'results.json', summary)
    if args.release_gate:
        hb.write_json(args.output / 'release_gate.json', {**release_gate_run(calib, records, cfg, *gate_pair),
                                                           'source_commit': commit,
                                                           'config_sha256': metadata['config_sha256']})
    fixture_scores(records, cfg['draw_sensitive_lines']).to_csv(args.output / 'fixture_scores.csv', index=False)
    if declaration is None:  # per-forecast 1X2 for calibration work; locked runs only
        pd.DataFrame([{k: r[k] for k in ('phase', 'league', 'fixture_key', 'candidate', 'outcome')}
                      | dict(zip(('p_home', 'p_draw', 'p_away'), r['probs'])) for r in calib
                      if 'fixture_key' in r]).to_csv(args.output / 'forecasts_1x2.csv', index=False)
        # Standing diagnostics (evaluation_diagnostics.py; reporting only, locked runs only): built from the
        # files just written, so `evaluation_diagnostics.py --run` rebuilds exactly the same report.
        import evaluation_diagnostics as ed
        ed.fixture_frame(calib).to_csv(args.output / 'diagnostic_fixtures.csv', index=False)
        ed.write_json(args.output / 'diagnostics.json', {**ed.from_run(args.output), 'source_commit': commit})
        if args.rate_variants:  # predicted against actual goals for C8 and the variants (scripts/c8_variants_report.py)
            rate_goals_frame(calib).to_csv(args.output / 'rate_goals.csv', index=False)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
