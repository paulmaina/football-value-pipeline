"""C6S2: the research model's no-loss probabilities for the domestic leagues (docs/plan.md Phase 12 step B8).

Released by Paul on 8 Dec 2026, a deliberate exception after the first forward holdout (neither C6-NL0 nor C6S2 met
the absolute level check; C6S2 was more accurate than live C6 there). Exactly the frozen C6S2 the declaration scored
(evaluation/declarations/c6_nl0_c6s2_forward_holdout.json; parameters in
evaluation/research_no_loss_model/c6s2_frozen_parameters.json, checked by sha256):

1. At forecast time (team_research.enrich) every domestic v5 forecast (C6) gets a frozen block, BLOCK, in its
   research JSON: where both teams have fresh FotMob features at the match day, C6's and C6F2xg's goal rates
   blended per side, (1 - w) C6 + w C6F2xg with w frozen (C6F2xg's rates from the frozen development coefficients),
   priced on the forecast's own C6 grid (its frozen C6 fit); otherwise C6's distribution, flagged 'c6_fallback'.
   FotMob features come from the compact export and the training histories as the B8.2 live replay built them
   (fotmob_features.FotmobFeaturesV2; matches finished before the match day only). A broken FotMob source or
   parameter file makes the block 'unavailable' (the value list then uses C6 exactly, flagged); it never stops a
   forecast. UCL/UEL forecasts (v6, CE3n) get no block.
2. profit_shortlist reads the block for the research shortlist's own no-loss columns only (research no-loss
   probability, positive-return probability, expected return), calibrated per line family and group with the
   frozen parameters, and records C6's no-loss probability beside it (NO_LOSS_MODEL_COLUMNS). The research
   settlement probabilities (research_p_*), and so the master's research view, stay C6's unless the research view
   below is "C6S2" (C6S2 everywhere, 9 Dec 2026); the cagey tier and the
   master rules are unchanged.

The live switch is research_config.json `no_loss` `domestic`: "C6S2" or "C6" (rolling back: new forecasts get no
block, so the value list uses C6 exactly). Frozen forecasts replay from their own block whatever it says. The weekly
price-edge report compares C6S2 with C6 replayed on the same runs (research_no_loss_review.py). Reads no odds.

C6S2 everywhere (Paul, 9 Dec 2026, a deliberate exception: research has no say in master inclusion or ranking, so no
pick changes; docs/plan.md, Decisions). Behind research_config.json `research_view` ("C6S2" or "C6"; absent: C6),
read at forecast time: under "C6S2" each block is frozen with VIEW_KEY = "C6S2" (and, for a blend, P(Over 1.5) of
the blended grid), and every reader of research settlement probabilities reads the forecast through it: research_p_*
(home/draw/away and Over 1.5 on the forecast, the five settlement probabilities on each offer) come from the blended
grid; a research no-loss probability that is shown or compared (master p_r and gap, labels, inspection flag, the
Heads-up research-gap fact, readable views) is C6S2's calibrated one for the line family (view_no_loss). A
'c6_fallback' or 'unavailable' block gives C6 exactly, flagged ("C6 fallback" in research_model). C6's values stay
beside them in c6_* columns in raw files. "C6" freezes no marker, so every output is byte-identical to the release
before; a frozen forecast replays under the marker it carries (none: C6), which is what its run summary records
(`research_view`). c6_only() ignores the marker with the block.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Optional

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
VERSION = 'c6s2-v1'
CALIBRATION_VERSION = 'no-loss-calibration-shrunk-win-level-v1'
PARAMETERS = ROOT / 'evaluation' / 'research_no_loss_model' / 'c6s2_frozen_parameters.json'
PARAMETERS_SHA256 = 'e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45'
CONFIG = ROOT / 'research_config.json'
BLOCK = 'no_loss_model'
LIVE = 'C6S2'
ROLLBACK = 'C6'
BLEND, FALLBACK, UNAVAILABLE = 'blend', 'c6_fallback', 'unavailable'
# Decision-row columns written only when a forecast carries a block, so runs before the release replay byte for byte.
NO_LOSS_MODEL_COLUMNS = ['research_no_loss_model', 'research_no_loss_group', 'research_no_loss_probability_c6']
# C6S2 everywhere (9 Dec 2026): the research view. VIEW_KEY in a block marks a forecast made under "C6S2".
VIEW_KEY = 'research_view'
VIEW_LIVE, VIEW_ROLLBACK = 'C6S2', 'C6'
MODEL_C6S2, MODEL_FALLBACK = 'C6S2', 'C6 fallback'  # research_model: the view a row's research_p_* come from
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')
# Written only for forecasts and offers whose block carries the marker (none under "C6": byte-identical outputs).
FORECAST_VIEW_COLUMNS = ['research_model', 'c6_research_p_home', 'c6_research_p_draw', 'c6_research_p_away',
                         'c6_research_p_over_1_5']
OFFER_VIEW_COLUMNS = ['research_model', *('c6_research_p_' + k for k in KINDS)]

_C6_ONLY = False


def configured(path: Optional[Path] = None) -> str:
    """The live switch: 'C6S2' or 'C6' (research_config.json no_loss.domestic; absent means C6)."""
    try:
        data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return ROLLBACK
    value = (data.get('no_loss') or {}).get('domestic', ROLLBACK) if isinstance(data, dict) else ROLLBACK
    if value not in (LIVE, ROLLBACK):
        raise ValueError(f'research_config.json no_loss.domestic must be {LIVE!r} or {ROLLBACK!r}')
    return value


@lru_cache(maxsize=1)
def parameters() -> dict:
    """The frozen parameters (development plus validation), refused if the file is not the declared one."""
    raw = PARAMETERS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARAMETERS_SHA256:
        raise ValueError('c6s2_frozen_parameters.json is not the frozen file the release names')
    return json.loads(raw)


@contextlib.contextmanager
def c6_only():
    """Ignore every block (the weekly review's C6 replay of a C6S2 run)."""
    global _C6_ONLY
    previous, _C6_ONLY = _C6_ONLY, True
    try:
        yield
    finally:
        _C6_ONLY = previous


def active_block(evidence: Mapping) -> Optional[dict]:
    """The forecast's frozen block, unless c6_only() is in force."""
    if _C6_ONLY:
        return None
    block = evidence.get(BLOCK) if isinstance(evidence, Mapping) else None
    return block if isinstance(block, dict) else None


# ---------------------------------------------------------------------------
# Forecast time
# ---------------------------------------------------------------------------

class Features:
    """FotMob v2 features for the forecasts of one run, built once (as the B8.2 live replay built them)."""

    def __init__(self, clock):
        import fotmob_features as ff
        import research_fotmob_v2 as rf
        self.clock = pd.Timestamp(clock)
        self.ff, self.rf = ff, rf
        self.keys = ff._league_keys_by_name()
        self.store = ff.load_export()
        self.histories = {}
        self.v2 = ff.FotmobFeaturesV2(ff.FotmobFeatures(self.store, self.history))
        self.spec = rf.spec(['xg'])

    def history(self, key):
        if key not in self.histories:
            self.histories[key] = self.ff.training_history(key, self.clock)
        return self.histories[key]

    def league_key(self, league) -> Optional[str]:
        return self.keys.get(str(league or '').casefold())

    def feature(self, key: str, home: str, away: str, day: str):
        value = self.rf.row_values(self.v2, key, home, away, day, None)
        return self.rf.candidate_features([value], self.spec)[0]


def unavailable(reason: str) -> dict:
    return {'version': VERSION, 'group': UNAVAILABLE, 'reason': reason}


def is_domestic_v5(row: Mapping, context: Mapping) -> bool:
    import research_fotmob_v2 as rf
    import fotmob_features as ff
    from team_research import C6_VERSIONS
    key = ff._league_keys_by_name().get(str(row.get('league') or '').casefold())
    return (context.get('version') in C6_VERSIONS and key in rf.LIVE_LEAGUES and bool(context.get('c6_fit'))
            and bool(context.get('goal_rates')) and bool(context.get('margin_distribution')))


def block(row: Mapping, context: Mapping, features: Optional[Features], error: Optional[str] = None,
          view: bool = False) -> dict:
    """The frozen block for one domestic v5 forecast (`features` None with `error`: the source failed). `view`: the
    research view is "C6S2", so the block carries VIEW_KEY and a blend also P(Over 1.5) of its blended grid."""
    out = _block(row, context, features, error)
    return mark_view(out, context) if view else out


def mark_view(out: dict, context: Mapping) -> dict:
    """Freeze the research view's marker in a block (C6S2 everywhere): VIEW_KEY, and for a blend P(Over 1.5) of the
    blended grid on the forecast's C6 fit. A failure leaves the blend read as C6, flagged (view_model)."""
    out[VIEW_KEY] = VIEW_LIVE
    if out.get('group') == BLEND:
        import research_low_score_sharpen as c6
        from team_research import grid_outputs
        try:
            out['p_over_1_5'] = grid_outputs(c6.live_grid(out['blended_goal_rates'], context['c6_fit']))['p_over_1_5']
        except Exception as exc:  # noqa: BLE001 - read as C6, flagged (view_model: C6 fallback)
            out['view_reason'] = f'blended grid unavailable ({type(exc).__name__}: {exc})'
    return out


def _block(row: Mapping, context: Mapping, features: Optional[Features], error: Optional[str] = None) -> dict:
    import research_low_score_sharpen as c6
    from asian_handicap import margins as margin_json
    try:
        params = parameters()
    except (OSError, ValueError) as exc:
        return unavailable(f'parameters unavailable ({type(exc).__name__}: {exc})')
    if features is None:
        return unavailable(f'FotMob source unavailable ({error})')
    w = float(params[LIVE]['w'])
    out = {'version': VERSION, 'calibration_version': CALIBRATION_VERSION, 'parameters_sha256': PARAMETERS_SHA256,
           'w': w, 'features_cutoff_day': str(pd.Timestamp(row.get('kickoff_utc')).date())}
    try:
        key = features.league_key(row.get('league'))
        home = row.get('model_home_team') or row.get('home_team')
        away = row.get('model_away_team') or row.get('away_team')
        feature = features.feature(key, home, away, out['features_cutoff_day'])
    except Exception as exc:  # noqa: BLE001 - this fixture falls back to C6, flagged; the forecast goes on
        return {**out, 'group': FALLBACK, 'reason': f'features failed ({type(exc).__name__}: {exc})'}
    if feature is None:
        return {**out, 'group': FALLBACK, 'reason': 'no fresh FotMob features for both teams'}
    try:
        fit = params['C6F2xg_fit']
        rf = features.rf
        rates = [float(v) for v in context['goal_rates']]
        scales = {k: tuple(v) for k, v in fit['scales'].items()}
        xg = [float(v) for v in rf.adjusted_rates(rates, fit, rf.vectors(feature, features.spec, scales),
                                                 features.spec)]
        blended = [(1 - w) * a + w * b for a, b in zip(rates, xg)]
        distribution = json.loads(margin_json(c6.live_grid(blended, context['c6_fit'])))
    except Exception as exc:  # noqa: BLE001
        return {**out, 'group': FALLBACK, 'reason': f'blend failed ({type(exc).__name__}: {exc})'}
    return {**out, 'group': BLEND, 'xg_goal_rates': xg, 'blended_goal_rates': blended,
            'margin_distribution': distribution}


class Recorder:
    """team_research.enrich's hook: one Features per run, built on first use; never raises."""

    def __init__(self):
        self.features, self.error, self.built = None, None, False
        self.view = None

    def __call__(self, row: Mapping, context: Mapping, clock) -> Optional[dict]:
        if configured() != LIVE or not is_domestic_v5(row, context):
            return None
        if not self.built:
            self.built = True
            self.view = view_configured() == VIEW_LIVE
            try:
                self.features = Features(clock)
            except Exception as exc:  # noqa: BLE001 - every fixture falls back, flagged
                self.error = f'{type(exc).__name__}: {exc}'
        return block(row, context, self.features, self.error, view=self.view)


# ---------------------------------------------------------------------------
# Shortlist time
# ---------------------------------------------------------------------------

def offer_probabilities(distribution: Mapping, item: Mapping) -> Optional[dict]:
    """Settlement probabilities of one offer from a goal-margin distribution (profit_shortlist.probabilities)."""
    import profit_shortlist as ps
    return ps.probabilities(None, item, {'margin_distribution': distribution})


def calibrated(p: float, family: str, group: str) -> float:
    import research_no_loss_calibration as nlc
    params = parameters()[LIVE]['groups'][group][family]
    return float(nlc.apply([p], (params['a'], params['b']))[0])


def no_loss_view(block: Mapping, item: Mapping, c6_probs: Optional[dict]):
    """(settlement probabilities, group, family) of one offer under C6S2, or None to use C6 exactly."""
    import research_no_loss_calibration as nlc
    group = block.get('group')
    if group not in (BLEND, FALLBACK):
        return None
    try:
        line = item.get('handicap_line')
        line = None if line is None or (isinstance(line, float) and np.isnan(line)) else float(line)
        family = nlc.family(str(item.get('market')), line)
    except (ValueError, TypeError):
        return None
    probs = offer_probabilities(block['margin_distribution'], item) if group == BLEND else c6_probs
    if probs is None:
        return None
    return probs, group, family


# ---------------------------------------------------------------------------
# The research view (C6S2 everywhere, 9 Dec 2026)
# ---------------------------------------------------------------------------

def view_configured(path: Optional[Path] = None) -> str:
    """The research view switch: 'C6S2' or 'C6' (research_config.json research_view; absent means C6)."""
    try:
        data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return VIEW_ROLLBACK
    value = data.get(VIEW_KEY, VIEW_ROLLBACK) if isinstance(data, dict) else VIEW_ROLLBACK
    if value not in (VIEW_LIVE, VIEW_ROLLBACK):
        raise ValueError(f'research_config.json research_view must be {VIEW_LIVE!r} or {VIEW_ROLLBACK!r}')
    return value


def view_block(evidence: Mapping) -> Optional[dict]:
    """The forecast's block when it was frozen under the "C6S2" view (and c6_only() is not in force), else None."""
    found = active_block(evidence)
    return found if found is not None and found.get(VIEW_KEY) == VIEW_LIVE else None


def view_model(found: Optional[Mapping]) -> Optional[str]:
    """research_model for a view block: 'C6S2' for a usable blend, 'C6 fallback' otherwise; None without one."""
    if found is None:
        return None
    usable = found.get('group') == BLEND and isinstance(found.get('margin_distribution'), dict) \
        and found.get('p_over_1_5') is not None
    return MODEL_C6S2 if usable else MODEL_FALLBACK


def view_context(evidence: Mapping) -> Optional[dict]:
    """C6S2's research outputs (margin distribution and P(Over 1.5) of the blended grid) for a forecast read through
    the view, in the shape profit_shortlist.probabilities and team_research.outcome_columns read; None: C6 exactly."""
    found = view_block(evidence)
    if view_model(found) != MODEL_C6S2:
        return None
    return {'margin_distribution': found['margin_distribution'], 'p_over_1_5': found['p_over_1_5']}


def view_grid(evidence: Mapping):
    """C6S2's blended score grid rebuilt from the block (blended goal rates on the forecast's frozen C6 fit), or None
    when the forecast is not read through a usable C6S2 view. Callers check it against the frozen block."""
    found = view_block(evidence)
    if view_model(found) != MODEL_C6S2 or not evidence.get('c6_fit'):
        return None
    import research_low_score_sharpen as c6
    return c6.live_grid([float(v) for v in found['blended_goal_rates']], evidence['c6_fit'])


def calibrated_no_loss(p: Optional[float], market, line=None) -> Optional[float]:
    """C6S2's calibrated no-loss probability for a raw blended-grid no-loss `p` on one bet (its line family, group
    blend); None when the bet has no family or `p` is missing."""
    import research_no_loss_calibration as nlc
    if p is None:
        return None
    try:
        line = None if line is None or (isinstance(line, float) and np.isnan(line)) else float(line)
        family = nlc.family(str(market), line)
    except (ValueError, TypeError):
        return None
    return calibrated(min(max(float(p), 1e-12), 1 - 1e-12), family, BLEND)


def view_no_loss(record: Mapping) -> Optional[float]:
    """The research no-loss probability to show or compare for an offer row read through the C6S2 view: C6S2's
    calibrated no-loss (win, half win or push of research_p_*, calibrated for the line family); None for any row
    not priced by C6S2 (no marker, or C6 fallback), where the readers use their raw research no-loss as before."""
    if record.get('research_model') != MODEL_C6S2:
        return None
    try:
        mass = [float(record.get('research_p_' + k)) for k in KINDS]
    except (TypeError, ValueError):
        return None
    if not all(np.isfinite(mass)):
        return None
    return calibrated_no_loss(mass[0] + mass[1] + mass[2], record.get('market'), record.get('handicap_line'))
