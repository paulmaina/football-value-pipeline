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
block, so the value list uses C6 exactly). Frozen forecasts replay from their own block whatever it says. Reads no
odds.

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

A2 (Paul, 15 Dec 2026, a direct release; docs/plan.md, Decisions, "A2 is the domestic research model"). Behind
research_config.json `research_model` `domestic` ("A2" or "C6S2"; absent: C6S2), read at forecast time and only where
the two switches above are on. Each new block is then A2's (a2_block), built from the C6S2 block the same forecast
would have frozen: C6S2's goal rates (the blend, or C6's on the fallback) with the supremacy scaled by k (0.896, the
expected total kept) on the forecast's C6 grid, and the AH no-loss step (a, b) per family and group of PR #325, fitted
on development only (A2_PARAMETERS, checked by sha256). Bets outside the Asian handicap (never on a list since 14 Dec
2026) read A2's grid through C6S2's frozen step: A2 has none for them. Everything that read C6S2 reads A2: the value
list's no-loss columns, and under the research view research_p_* and view_no_loss. Unlike C6S2, A2 also prices the view
of a fixture without fresh features (research_model "A2 fallback": C6's rates scaled, the fallback step). An
'unavailable' block is C6 exactly, "C6 fallback", as before. The C6S2 block stays whole inside A2's (C6S2_KEY), so
c6s2_only() replays a run exactly as C6S2 would have made it (the weekly A2 against C6S2 section,
research_a2_review.py), and "C6S2" freezes that block alone: outputs byte-identical to before. UCL/UEL: no block.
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
# A2 (15 Dec 2026): the domestic research model switch, its frozen parameters and its block.
MODEL_KEY = 'research_model'  # research_config.json
A2, C6S2 = 'A2', 'C6S2'
A2_VERSION = 'a2-v1'
A2_CALIBRATION_VERSION = 'a2-ah-no-loss-step-v1'
A2_PARAMETERS = ROOT / 'evaluation' / 'research_calibration_fix' / 'frozen_parameters.json'
A2_PARAMETERS_SHA256 = 'e892db9b8a9d15bab487f25f8c3e86db7be9fa3a55cde144dadf98fc75c538bb'
A2_FAMILIES = ('ah_plus', 'ah_zero_minus')  # the families A2's step was fitted on
C6S2_KEY = 'c6s2'  # the C6S2 block inside an A2 block
NEW_CLUBS = 'new_clubs'  # in a fallback block: the clubs new to their league that alone leave the match without features
MODEL_A2, MODEL_A2_FALLBACK = 'A2', 'A2 fallback'
# research_model values priced by a calibrated research grid -> (block version, group of its no-loss step).
PRICED_MODELS = {MODEL_C6S2: (VERSION, BLEND), MODEL_A2: (A2_VERSION, BLEND), MODEL_A2_FALLBACK: (A2_VERSION, FALLBACK)}
# After NO_LOSS_MODEL_COLUMNS, only for forecasts frozen with an A2 block: the replaced model's no-loss beside A2's.
A2_COLUMNS = ['research_no_loss_probability_c6s2']
KINDS = ('win', 'half_win', 'push', 'half_loss', 'loss')
# Written only for forecasts and offers whose block carries the marker (none under "C6": byte-identical outputs).
FORECAST_VIEW_COLUMNS = ['research_model', 'c6_research_p_home', 'c6_research_p_draw', 'c6_research_p_away',
                         'c6_research_p_over_1_5']
OFFER_VIEW_COLUMNS = ['research_model', *('c6_research_p_' + k for k in KINDS)]

_C6_ONLY = False
_C6S2_ONLY = False


def model_configured(path: Optional[Path] = None) -> str:
    """The domestic research model switch: 'A2' or 'C6S2' (research_config.json research_model.domestic; absent:
    C6S2)."""
    try:
        data = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return C6S2
    value = (data.get(MODEL_KEY) or {}).get('domestic', C6S2) if isinstance(data, dict) else C6S2
    if value not in (A2, C6S2):
        raise ValueError(f'research_config.json research_model.domestic must be {A2!r} or {C6S2!r}')
    return value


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


@lru_cache(maxsize=1)
def a2_parameters() -> dict:
    """A2's frozen parameters (PR #325, development only), refused if the file is not the released one."""
    raw = A2_PARAMETERS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != A2_PARAMETERS_SHA256:
        raise ValueError('research_calibration_fix/frozen_parameters.json is not the frozen file the release names')
    return json.loads(raw)['A2']


@contextlib.contextmanager
def c6s2_only():
    """Read every A2 block as the C6S2 block frozen inside it (the weekly review's C6S2 replay of an A2 run)."""
    global _C6S2_ONLY
    previous, _C6S2_ONLY = _C6S2_ONLY, True
    try:
        yield
    finally:
        _C6S2_ONLY = previous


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
    """The forecast's frozen block, unless c6_only() is in force; under c6s2_only() the C6S2 block inside an A2 one."""
    if _C6_ONLY:
        return None
    block = evidence.get(BLOCK) if isinstance(evidence, Mapping) else None
    if not isinstance(block, dict):
        return None
    return block[C6S2_KEY] if _C6S2_ONLY and is_a2(block) else block


def is_a2(block: Optional[Mapping]) -> bool:
    return isinstance(block, Mapping) and block.get('version') == A2_VERSION


def version_of(block: Mapping) -> str:
    """The version a decision row priced by this block records (research_no_loss_model)."""
    return A2_VERSION if is_a2(block) else VERSION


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

    def new_clubs(self, key: str, home: str, away: str, day: str) -> list:
        """The clubs new to their league this season, when they are the only reason a match has no fresh features (Paul,
        24 Dec 2026): every club without them played no match in the league last season, and no match of this season is
        missing for it. Empty when anything else is wrong too, or when last season is not in the training history."""
        from research_rest import season_of
        base, season = self.v2.base, season_of(day)
        last = {team for when, *teams in base.history(key) or () if season_of(when) == season - 1 for team in teams}
        checks = {team: base.staleness(team, key, self.rf.rx.cutoff(day)) for team in (home, away)}
        without = {team: check['missing'] for team, check in checks.items() if check['stale']}
        ordinary = any(team in last or any(season_of(m['date']) >= season for m in missing)
                       for team, missing in without.items())
        return [] if ordinary or not last else list(without)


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
        out.update(group=FALLBACK, reason='no fresh FotMob features for both teams')
        try:
            new = features.new_clubs(key, home, away, out['features_cutoff_day'])
        except Exception:  # noqa: BLE001 - not known: the run warns as for any other match (run_faults)
            new = []
        return {**out, NEW_CLUBS: new} if new else out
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


def a2_block(c6s2: Mapping, context: Mapping, league_key: Optional[str]) -> dict:
    """A2's frozen block, from the C6S2 block of the same forecast (kept whole under C6S2_KEY) and the forecast's C6
    goal rates and fit. The research view's marker follows the C6S2 block's. Never raises: without C6S2's rates or A2's
    parameters the block is 'unavailable' (C6 exactly, flagged), as C6S2's is."""
    import research_low_score_sharpen as c6
    from asian_handicap import margins as margin_json
    from team_research import grid_outputs
    marked = {VIEW_KEY: A2} if c6s2.get(VIEW_KEY) == VIEW_LIVE else {}
    out = {'version': A2_VERSION, 'calibration_version': A2_CALIBRATION_VERSION,
           'parameters_sha256': A2_PARAMETERS_SHA256, **marked, C6S2_KEY: dict(c6s2)}
    group = c6s2.get('group')
    if group not in (BLEND, FALLBACK):
        return {**out, 'group': UNAVAILABLE, 'reason': c6s2.get('reason')}
    try:
        k = float(a2_parameters()['scales']['leagues'][league_key]['k'])
        rates = [float(v) for v in (c6s2['blended_goal_rates'] if group == BLEND else context['goal_rates'])]
        total, difference = rates[0] + rates[1], rates[0] - rates[1]
        scaled = [max(total / 2 + k * difference / 2, 0.02), max(total / 2 - k * difference / 2, 0.02)]
        try:
            grid = c6.live_grid(scaled, context['c6_fit'])
        except ValueError as exc:  # outside the low-score correction's range: C6S2's own grid (PR #325's rule)
            scaled, grid = rates, c6.live_grid(rates, context['c6_fit'])
            out['scale_reason'] = f'scaled grid unavailable ({exc}): C6S2 goal rates'
        distribution, over = json.loads(margin_json(grid)), grid_outputs(grid)['p_over_1_5']
    except Exception as exc:  # noqa: BLE001 - read as C6, flagged; the forecast goes on
        return {**out, 'group': UNAVAILABLE, 'reason': f'A2 unavailable ({type(exc).__name__}: {exc})'}
    return {**out, 'group': group, 'k': k, 'scaled_goal_rates': scaled, 'margin_distribution': distribution,
            'p_over_1_5': over, **({'reason': c6s2['reason']} if c6s2.get('reason') else {})}


class Recorder:
    """team_research.enrich's hook: one Features per run, built on first use; never raises."""

    def __init__(self):
        self.features, self.error, self.built = None, None, False
        self.view, self.model = None, C6S2

    def __call__(self, row: Mapping, context: Mapping, clock) -> Optional[dict]:
        if configured() != LIVE or not is_domestic_v5(row, context):
            return None
        if not self.built:
            self.built = True
            self.view, self.model = view_configured() == VIEW_LIVE, model_configured()
            try:
                self.features = Features(clock)
            except Exception as exc:  # noqa: BLE001 - every fixture falls back, flagged
                self.error = f'{type(exc).__name__}: {exc}'
        found = block(row, context, self.features, self.error, view=self.view)
        if self.model != A2:
            return found
        import fotmob_features as ff
        return a2_block(found, context, ff._league_keys_by_name().get(str(row.get('league') or '').casefold()))


# ---------------------------------------------------------------------------
# Shortlist time
# ---------------------------------------------------------------------------

def offer_probabilities(distribution: Mapping, item: Mapping) -> Optional[dict]:
    """Settlement probabilities of one offer from a goal-margin distribution (profit_shortlist.probabilities)."""
    import profit_shortlist as ps
    return ps.probabilities(None, item, {'margin_distribution': distribution})


def calibrated(p: float, family: str, group: str, version: str = VERSION) -> float:
    """The no-loss step of one family and group: C6S2's, or for an A2 block A2's own on Asian handicap lines."""
    import research_no_loss_calibration as nlc
    if version == A2_VERSION and family in A2_FAMILIES:
        params = a2_parameters()['steps'][f'{group}|{family}']
    else:
        params = parameters()[LIVE]['groups'][group][family]
    return float(nlc.apply([p], (params['a'], params['b']))[0])


def no_loss_view(block: Mapping, item: Mapping, c6_probs: Optional[dict]):
    """(settlement probabilities, group, family) of one offer under the block (C6S2 or A2), or None to use C6
    exactly. A C6S2 fallback is priced on C6's grid, an A2 fallback on its own."""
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
    own = group == BLEND or is_a2(block)
    probs = offer_probabilities(block['margin_distribution'], item) if own else c6_probs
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
    """The forecast's block when it was frozen under the research view ("C6S2", or "A2" in an A2 block) and c6_only()
    is not in force, else None."""
    found = active_block(evidence)
    return found if found is not None and found.get(VIEW_KEY) == (A2 if is_a2(found) else VIEW_LIVE) else None


def view_model(found: Optional[Mapping]) -> Optional[str]:
    """research_model for a view block: 'C6S2' for a usable blend, 'C6 fallback' otherwise; for an A2 block 'A2' (blend)
    or 'A2 fallback' (no fresh features), 'C6 fallback' when unavailable. None without a block."""
    if found is None:
        return None
    if is_a2(found):
        return {BLEND: MODEL_A2, FALLBACK: MODEL_A2_FALLBACK}.get(found.get('group'), MODEL_FALLBACK)
    usable = found.get('group') == BLEND and isinstance(found.get('margin_distribution'), dict) \
        and found.get('p_over_1_5') is not None
    return MODEL_C6S2 if usable else MODEL_FALLBACK


def new_clubs(evidence: Mapping) -> list:
    """The clubs new to their league that are the only reason this forecast is rated by the older model (Features.new_clubs),
    or an empty list."""
    found = view_block(evidence) or {}
    return list((found.get(C6S2_KEY) or found).get(NEW_CLUBS) or []) if found.get('group') == FALLBACK else []


def view_context(evidence: Mapping) -> Optional[dict]:
    """The view's research outputs (margin distribution and P(Over 1.5) of C6S2's or A2's grid) for a forecast read
    through the view, in the shape profit_shortlist.probabilities and team_research.outcome_columns read; None: C6 exactly."""
    found = view_block(evidence)
    if view_model(found) not in PRICED_MODELS:
        return None
    return {'margin_distribution': found['margin_distribution'], 'p_over_1_5': found['p_over_1_5']}


def view_rates(evidence: Mapping) -> Optional[list]:
    """The goal rates of the view's grid (C6S2's blended, A2's scaled), or None when the view is not priced."""
    found = view_block(evidence)
    if view_model(found) not in PRICED_MODELS:
        return None
    return [float(v) for v in found['scaled_goal_rates' if is_a2(found) else 'blended_goal_rates']]


def view_grid(evidence: Mapping):
    """The view's score grid rebuilt from the block (view_rates on the forecast's frozen C6 fit), or None when the
    forecast is not read through a usable C6S2 or A2 view. Callers check it against the frozen block."""
    rates = view_rates(evidence)
    if rates is None or not evidence.get('c6_fit'):
        return None
    import research_low_score_sharpen as c6
    return c6.live_grid(rates, evidence['c6_fit'])


def calibrated_no_loss(p: Optional[float], market, line=None, model: str = MODEL_C6S2) -> Optional[float]:
    """The calibrated no-loss probability for a raw no-loss `p` of the view's grid on one bet, under the step of
    `model` (research_model, PRICED_MODELS); None when the bet has no family or `p` is missing."""
    import research_no_loss_calibration as nlc
    if p is None:
        return None
    try:
        line = None if line is None or (isinstance(line, float) and np.isnan(line)) else float(line)
        family = nlc.family(str(market), line)
    except (ValueError, TypeError):
        return None
    version, group = PRICED_MODELS[model]
    return calibrated(min(max(float(p), 1e-12), 1 - 1e-12), family, group, version)


def view_no_loss(record: Mapping) -> Optional[float]:
    """The research no-loss probability to show or compare for an offer row read through the research view: the
    model's (C6S2's or A2's) calibrated no-loss (win, half win or push of research_p_*, calibrated for the line
    family); None for any row not priced by one (no marker, or C6 fallback), where the readers use their raw research no-loss as before."""
    model = record.get('research_model')
    if model not in PRICED_MODELS:
        return None
    try:
        mass = [float(record.get('research_p_' + k)) for k in KINDS]
    except (TypeError, ValueError):
        return None
    if not all(np.isfinite(mass)):
        return None
    return calibrated_no_loss(mass[0] + mass[1] + mass[2], record.get('market'), record.get('handicap_line'), model)
