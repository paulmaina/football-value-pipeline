#!/usr/bin/env python3
"""
format_football_output.py

Human-readable reporting layer for the Football Value Pipeline V2.

The model pipeline writes machine-friendly CSV/JSON files into
`football_output_v2/raw`. This script DOES NOT modify those raw files.

Recommended directory structure:

    football_output_v2/
    ├── raw/
    │   ├── EPL_predictions.csv
    │   ├── EPL_scorelines.json
    │   ├── EPL_diagnostics.json
    │   └── ...
    └── readable/
        ├── EPL_report.md
        ├── EPL_predictions_readable.csv
        └── ...

For backward compatibility, if `football_output_v2/raw` does not exist, the
script will also look directly inside `football_output_v2`.

It creates a `readable/` subfolder containing:
  - <LEAGUE>_report.md
  - <LEAGUE>_predictions_readable.csv
  - <LEAGUE>_scorelines_readable.csv
  - <LEAGUE>_backtest_bets_readable.csv   (if backtest data exists)
  - league_predictions.xlsx               (master, old master, value and cagey lists first, then one tab per league)
  - README.md

Design goals
------------
1. Preserve raw model outputs untouched.
2. Translate technical fields into football-friendly labels.
3. Present probabilities as percentages and odds as decimal odds.
4. Parse JSON scoreline structures safely.
5. Work even when some optional market/backtest fields are absent.
6. Keep important technical details available in a compact appendix.

Usage
-----
    python format_football_output.py

    python format_football_output.py \
        --input-dir football_output_v2 \
        --output-dir football_output_v2/readable

    python format_football_output.py --top-scorelines 8

Dependencies
------------
    pip install pandas
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import pandas as pd


# ---------------------------------------------------------------------------
# Friendly labels and explanations
# ---------------------------------------------------------------------------

EXPLICIT_LABELS: Dict[str, str] = {
    "league": "League",
    "date": "Match date",
    "home_team": "Home team",
    "away_team": "Away team",
    "fixture_source": "Fixture source",

    "lambda_home": "Expected home goals",
    "lambda_away": "Expected away goals",
    "raw_p_home": "Unadjusted home-win probability",
    "raw_p_draw": "Unadjusted draw probability",
    "raw_p_away": "Unadjusted away-win probability",
    "p_home": "Home-win probability",
    "p_draw": "Draw probability",
    "p_away": "Away-win probability",
    "fair_home": "Fair home odds",
    "fair_draw": "Fair draw odds",
    "fair_away": "Fair away odds",
    "predicted_1x2": "Most likely 1X2 outcome",

    "market_source_1x2": "1X2 market source",
    "market_source_ou25": "O/U 2.5 market source",
    "market_weight": "Market blending weight",
    "market_blend_applied": "Market blend applied",

    "market_home_odds": "Best available home odds",
    "market_draw_odds": "Best available draw odds",
    "market_away_odds": "Best available away odds",
    "market_reference_home_odds": "Reference home odds",
    "market_reference_draw_odds": "Reference draw odds",
    "market_reference_away_odds": "Reference away odds",

    "market_p_home": "Market fair home probability",
    "market_p_draw": "Market fair draw probability",
    "market_p_away": "Market fair away probability",

    "ev_home": "Home expected value",
    "ev_draw": "Draw expected value",
    "ev_away": "Away expected value",
    "edge_home": "Home probability edge",
    "edge_draw": "Draw probability edge",
    "edge_away": "Away probability edge",
    "edge_prob_home": "Home probability edge",
    "edge_prob_draw": "Draw probability edge",
    "edge_prob_away": "Away probability edge",

    "market_over_2_5_odds": "Best Over 2.5 odds",
    "market_under_2_5_odds": "Best Under 2.5 odds",
    "market_reference_over_2_5_odds": "Reference Over 2.5 odds",
    "market_reference_under_2_5_odds": "Reference Under 2.5 odds",
    "market_p_over_2_5": "Market fair Over 2.5 probability",
    "market_p_under_2_5": "Market fair Under 2.5 probability",
    "ev_over_2_5": "Over 2.5 expected value",
    "ev_under_2_5": "Under 2.5 expected value",
    "edge_over_2_5": "Over 2.5 probability edge",
    "edge_under_2_5": "Under 2.5 probability edge",
    "edge_prob_over_2_5": "Over 2.5 probability edge",
    "edge_prob_under_2_5": "Under 2.5 probability edge",

    "model_home_team": "Matched home-team name",
    "model_away_team": "Matched away-team name",
    "home_name_match_score": "Home-name matching confidence",
    "away_name_match_score": "Away-name matching confidence",
    "top_scorelines": "Most likely scorelines",

    # Backtest fields
    "actual_class": "Actual 1X2 outcome",
    "home_goals": "Home goals",
    "away_goals": "Away goals",
    "actual_over_2_5": "Actual Over 2.5",
    "selection": "Selection",
    "model_prob": "Model probability",
    "odds_taken": "Odds taken",
    "edge_ev": "Expected value at bet time",
    "closing_fair_prob": "Closing fair probability",
    "clv": "Closing-line value",
    "won": "Won",
    "stake": "Stake",
    "pnl": "Profit / loss",
    "bankroll_after": "Bankroll after",
}

DIAGNOSTIC_LABELS: Dict[str, str] = {
    "league": "League",
    "training_matches": "Training matches",
    "training_end": "Training data through",
    "fit_success": "Model fit succeeded",
    "objective": "Optimizer objective",
    "base": "Base scoring parameter",
    "home_adv": "Home-advantage parameter",
    "rho": "Dixon-Coles low-score adjustment",
    "half_life_days": "Recency half-life (days)",
    "max_goals": "Maximum goals per team in score matrix",
    "devig_method": "Bookmaker margin-removal method",
    "market_weight": "Market blending weight",
}

TECH_EXPLANATIONS: Dict[str, str] = {
    "Research": (
        "The value shortlist's model: team form, goal rates and xG, never bookmaker odds. Live research v5 "
        "(C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly as the forecast carries it."
    ),
    "Cagey": (
        "The cagey tier's market view: Pinnacle's 1X2, O/U 2.5 and main AH line with the margin removed, plus the "
        "narrow-margin correction (D_pow2 for domestic leagues, D for UCL/UEL, D where D_pow2's power fit fails). "
        "Blank without Pinnacle 1X2 and O/U 2.5."
    ),
    "No-loss": (
        "The chance a bet does not lose: a win, a half win or a refund (push) on that exact line."
    ),
    "Gap": (
        "Research minus cagey no-loss on the same Pinnacle offer, in percentage points (the master's g). "
        "+4 or more: research too optimistic; -4 or less: research too pessimistic; -8 or less with cagey "
        "no-loss of 85% or more: flagged for inspection."
    ),
    "Cagey tier": (
        "The master's market classes from the cagey no-loss: safe (75% or more), risky (below 50%), in between "
        "otherwise; fair price when the Pinnacle price is within its 2.70% margin of the cagey fair odds."
    ),
    "Best offer": (
        "The fixture's master pick, or else the Pinnacle offer the master's own rule would choose for it "
        "(safe first, then chance of profit), shown with both views and the master's labels."
    ),
    "Expected goals": (
        "A view's average goal expectation for each team, from its score grid. It is not a prediction "
        "that the team will score exactly that many goals."
    ),
    "Fair odds": (
        "Decimal odds implied by the model probability, before any bookmaker margin."
    ),
    "Expected value": (
        "Model-estimated return per unit staked at the available decimal price. "
        "+5% EV means +0.05 expected units per 1 unit staked under the model; "
        "it is not a guaranteed return."
    ),
    "Probability edge": (
        "Model probability minus the de-vigged market probability."
    ),
    "Fixture source": (
        "Football-Data may include bookmaker prices. A schedule fallback may supply "
        "fixtures without betting prices, so EV fields can legitimately be blank."
    ),
    "Closing-line value": (
        "How the price taken compares with the market's de-vigged closing probability. "
        "Positive CLV over a large sample is generally more informative than short-run ROI."
    ),
}


# ---------------------------------------------------------------------------
# Generic formatting helpers
# ---------------------------------------------------------------------------

def is_missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        missing = pd.isna(value)
        if isinstance(missing, bool):
            return missing
    except Exception:
        pass
    if isinstance(value, str) and value.strip().lower() in {"", "nan", "none", "null"}:
        return True
    return False


def to_float(value: Any) -> Optional[float]:
    if is_missing(value):
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def pct(value: Any, digits: int = 1) -> str:
    number = to_float(value)
    return "—" if number is None else f"{100 * number:.{digits}f}%"


def decimal(value: Any, digits: int = 2) -> str:
    number = to_float(value)
    return "—" if number is None else f"{number:.{digits}f}"


def signed_pct(value: Any, digits: int = 1) -> str:
    number = to_float(value)
    return "—" if number is None else f"{100 * number:+.{digits}f}%"


def yes_no(value: Any) -> str:
    if is_missing(value):
        return "—"
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"true", "1", "yes", "y"}:
            return "Yes"
        if v in {"false", "0", "no", "n"}:
            return "No"
    return "Yes" if bool(value) else "No"


def friendly_label(key: str) -> str:
    if key in EXPLICIT_LABELS:
        return EXPLICIT_LABELS[key]

    m = re.fullmatch(r"p_(over|under|push)_(\d+)_(\d+)", key)
    if m:
        side, whole, frac = m.groups()
        return f"{side.title()} {whole}.{frac} probability"

    m = re.fullmatch(r"fair_(over|under)_(\d+)_(\d+)", key)
    if m:
        side, whole, frac = m.groups()
        return f"Fair {side.title()} {whole}.{frac} odds"

    text = key.replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def looks_like_probability(key: str) -> bool:
    return (
        key.startswith("p_")
        or key.startswith("raw_p_")
        or key.startswith("market_p_")
        or key.startswith("edge_prob_")
        or key.startswith("edge_")
        or key.startswith("ev_")
        or key in {
            "model_prob",
            "closing_fair_prob",
            "clv",
            "market_weight",
            "model_accuracy",
            "hit_rate",
            "avg_model_edge",
            "avg_ev_at_bet",
            "avg_clv",
            "pct_positive_clv",
            "roi_on_stake",
            "flat_unit_roi",
            "max_drawdown",
        }
    )


def looks_like_odds(key: str) -> bool:
    return (
        "odds" in key
        or key.startswith("fair_")
        or key in {"avg_odds", "odds_taken"}
    )


def format_value(key: str, value: Any) -> str:
    if is_missing(value):
        return "—"

    if key in {"market_blend_applied", "fit_success", "won", "actual_over_2_5"}:
        return yes_no(value)

    if key == "actual_class":
        mapping = {0: "Home win", 1: "Draw", 2: "Away win", "0": "Home win", "1": "Draw", "2": "Away win"}
        return mapping.get(value, str(value))

    if key == "predicted_1x2":
        mapping = {
            "home": "Home win", "draw": "Draw", "away": "Away win",
            "H": "Home win", "D": "Draw", "A": "Away win",
        }
        return mapping.get(str(value), str(value))

    if key == "selection":
        return {"H": "Home win", "D": "Draw", "A": "Away win"}.get(str(value), str(value))

    if looks_like_probability(key):
        return signed_pct(value) if key.startswith(("ev_", "edge_", "edge_prob_")) or key == "clv" else pct(value)

    if looks_like_odds(key):
        return decimal(value, 2)

    if key in {"lambda_home", "lambda_away", "base", "home_adv", "rho", "objective"}:
        return decimal(value, 3)

    if key.endswith("_name_match_score"):
        number = to_float(value)
        return "—" if number is None else f"{number:.0f}/100"

    number = to_float(value)
    if number is not None:
        if abs(number - round(number)) < 1e-9:
            return f"{int(round(number)):,}"
        return f"{number:,.4f}"

    return str(value)


def md_escape(value: Any) -> str:
    return str(value).replace("|", r"\|").replace("\n", " ").strip()


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    rows = list(rows)
    if not rows:
        return "_No data available._"
    head = "| " + " | ".join(md_escape(x) for x in headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = [
        "| " + " | ".join(md_escape(x) for x in row) + " |"
        for row in rows
    ]
    return "\n".join([head, sep, *body])


# ---------------------------------------------------------------------------
# Scoreline parsing
# ---------------------------------------------------------------------------

def parse_top_scorelines(value: Any) -> List[Tuple[str, float]]:
    """Accept V2's JSON string, a Python-like list already decoded, or malformed blanks."""
    if is_missing(value):
        return []

    data = value
    if isinstance(value, str):
        try:
            data = json.loads(value)
        except json.JSONDecodeError:
            return []

    out: List[Tuple[str, float]] = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                score = item.get("score")
                prob = to_float(item.get("p"))
                if score is not None and prob is not None:
                    out.append((str(score), prob))
            elif isinstance(item, (list, tuple)) and len(item) >= 2:
                prob = to_float(item[1])
                if prob is not None:
                    out.append((str(item[0]), prob))
    return out


def load_scoreline_json(path: Path) -> Dict[str, Dict[str, float]]:
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}

    result: Dict[str, Dict[str, float]] = {}
    if isinstance(payload, dict):
        for match_id, scores in payload.items():
            if not isinstance(scores, dict):
                continue
            clean: Dict[str, float] = {}
            for score, p in scores.items():
                prob = to_float(p)
                if prob is not None:
                    clean[str(score)] = prob
            result[str(match_id)] = clean
    return result


def match_id_from_row(row: Mapping[str, Any]) -> str:
    return f"{row.get('date', '')}__{row.get('home_team', '')}__{row.get('away_team', '')}"


def ranked_scorelines(
    row: Mapping[str, Any],
    full_scorelines: Mapping[str, Mapping[str, float]],
    top_n: int,
) -> List[Tuple[str, float]]:
    mid = match_id_from_row(row)
    if mid in full_scorelines:
        return sorted(
            full_scorelines[mid].items(),
            key=lambda x: x[1],
            reverse=True,
        )[:top_n]

    return parse_top_scorelines(row.get("top_scorelines"))[:top_n]


# ---------------------------------------------------------------------------
# Football interpretation helpers
# ---------------------------------------------------------------------------

def outcome_name(code: Any, home: str, away: str) -> str:
    value = str(code).strip().lower()
    if value in {"home", "h", "0"}:
        return f"{home} win"
    if value in {"draw", "d", "1"}:
        return "Draw"
    if value in {"away", "a", "2"}:
        return f"{away} win"
    return str(code)


def model_lean(row: Mapping[str, Any]) -> Tuple[str, Optional[float]]:
    options = [
        (str(row.get("home_team", "Home")) + " win", to_float(row.get("p_home"))),
        ("Draw", to_float(row.get("p_draw"))),
        (str(row.get("away_team", "Away")) + " win", to_float(row.get("p_away"))),
    ]
    valid = [(label, p) for label, p in options if p is not None]
    if not valid:
        return ("Unavailable", None)
    return max(valid, key=lambda x: x[1])


def positive_value_candidates(row: Mapping[str, Any]) -> List[Dict[str, Any]]:
    candidates = [
        ("Home win", "p_home", "market_p_home", "market_home_odds", "ev_home"),
        ("Draw", "p_draw", "market_p_draw", "market_draw_odds", "ev_draw"),
        ("Away win", "p_away", "market_p_away", "market_away_odds", "ev_away"),
        ("Over 2.5", "p_over_2_5", "market_p_over_2_5", "market_over_2_5_odds", "ev_over_2_5"),
        ("Under 2.5", "p_under_2_5", "market_p_under_2_5", "market_under_2_5_odds", "ev_under_2_5"),
    ]

    found: List[Dict[str, Any]] = []
    for label, prob_col, market_prob_col, odds_col, ev_col in candidates:
        ev = to_float(row.get(ev_col))
        odds = to_float(row.get(odds_col))
        if ev is None or odds is None or ev <= 0:
            continue
        found.append({
            "selection": label,
            "model_probability": to_float(row.get(prob_col)),
            "market_probability": to_float(row.get(market_prob_col)),
            "odds": odds,
            "ev": ev,
        })
    return sorted(found, key=lambda x: x["ev"], reverse=True)


SAFEST_AH_MIN_ODDS = 1.20
# Display only: the quoted Pinnacle AH line the cagey tier rates safest (readable_views.safest_ah).
SAFEST_AH_COLUMNS = [
    "Safest AH line",
    "Safest AH Pinnacle odds",
    "Safest AH cagey expected value",
    "Safest AH cagey no-loss probability",
    "Safest AH research no-loss probability",
    "Safest AH cagey break-even win share",
    "Safest AH Pinnacle no-vig win share",
    "Safest AH cagey minus Pinnacle win share",
    "Safest AH reason",
]
# Per view (Research, Cagey): (column after the view's name, readable_views.grid_markets key, format).
VIEW_FIELDS = [
    ("home win", "home", "pct"), ("draw", "draw", "pct"), ("away win", "away", "pct"),
    ("expected home goals", "xg_home", "goals"), ("expected away goals", "xg_away", "goals"),
    ("expected total goals", "xg_total", "goals"), ("most likely score", "score", "text"),
    ("most likely score probability", "score_p", "pct"),
    ("Over 1.5", "over_1_5", "pct"), ("Under 1.5", "under_1_5", "pct"),
    ("Over 2.5", "over_2_5", "pct"), ("Under 2.5", "under_2_5", "pct"),
    ("Over 3.5", "over_3_5", "pct"), ("Under 3.5", "under_3_5", "pct"),
    ("BTTS Yes", "btts_yes", "pct"), ("BTTS No", "btts_no", "pct"),
    ("Double Chance 1X", "dc_1x", "pct"), ("Double Chance X2", "dc_x2", "pct"),
]
BEST_OFFER_COLUMNS = [
    "Best offer", "Best offer basis", "Best offer research no-loss", "Best offer cagey no-loss",
    "Best offer gap (points)", "Best offer gap label", "Best offer cagey tier", "Best offer master labels",
    "Best offer master check", "Best offer note",
]
BENCHMARK_PREFIX = "Benchmark "


def ah_only_run(run) -> bool:
    """Whether the run bundle is an Asian-handicap-only run (its master summary records VERSION_AH_LIVE; Paul, 14 Dec
    2026). Its league files then show Asian handicap lines only, as the workbook's league tabs do; every earlier run
    is formatted exactly as before."""
    return bool(getattr(run, "ah_only", False))


def ah_only_column(column: str) -> bool:
    """Whether an Asian-handicap-only run's readable league CSV keeps a column: identity, each view's model and its
    AH no-loss, the lists, the best offer, the safest AH line and training status. The 1X2 leans, every view's 1X2,
    goals, Over/Under, BTTS and double chance, Pinnacle's 1X2 odds and the benchmark columns are dropped."""
    import readable_views as rv
    if column.startswith(BENCHMARK_PREFIX) or column in ("Views agree on the lean", "Pinnacle home odds",
                                                          "Pinnacle draw odds", "Pinnacle away odds"):
        return False
    for view in (rv.RESEARCH, rv.CAGEY):
        if column in (f"{view} lean", f"{view} lean probability",
                      *(f"{view} {suffix}" for suffix, _, _ in VIEW_FIELDS)):
            return False
    return True


def view_value(markets: Optional[Mapping[str, Any]], key: str, kind: str) -> str:
    if not markets:
        return "—"
    if key == "xg_total":
        return decimal(markets["xg_home"] + markets["xg_away"], 2)
    if kind == "text":
        return str(markets[key])
    return decimal(markets[key], 2) if kind == "goals" else pct(markets[key])


def view_model_text(view_name: str, info: Mapping[str, Any], row: Mapping[str, Any]) -> str:
    """Which model priced the view, or why it is blank."""
    view = info["research"] if view_name == "Research" else info["cagey"]
    if "reason" in view:
        return "unavailable: " + view["reason"]
    if view_name == "Research":
        version = str(view.get("version") or row.get("research_version") or "")
        grid = {"team-form-research-v5": "v5, C6", "team-form-research-v6": "v6, CE3n"}.get(version, version)
        if view.get("model") == "C6S2":  # C6S2 everywhere (9 Dec 2026)
            grid = "v5, C6S2"
        elif str(view.get("model")).startswith("A2"):  # A2 (15 Dec 2026); "A2 fallback": no fresh FotMob features
            grid = f"v5, {view['model']}"
        elif view.get("model"):
            grid = f"{grid}; {view['model']}"
        text = f"research {grid}" if grid else "research"
        if not view.get("frozen", True):
            text += " (forecast saved without research: computed at the run clock, as the value shortlist does)"
        return text
    text = f"cagey {view['correction']} (fit {view['fit']})"
    return text + (f"; {view['fallback']}" if view.get("fallback") else "")


def ah_no_loss_text(info: Mapping[str, Any], view_name: str) -> str:
    key = "research" if view_name == "Research" else "cagey"
    if "reason" in info[key]:
        return "—"
    if not info["lines"]:
        return "no Pinnacle AH quotes"
    return "; ".join(f"{line['label']} @ {line['price']:.2f}: {pct(line[key])}" for line in info["lines"])


def best_offer_values(info: Mapping[str, Any]) -> Dict[str, str]:
    import master_reconciliation as mr
    import readable_views as rv
    out = dict.fromkeys(BEST_OFFER_COLUMNS, "—")
    if info["offers"] is None:
        out["Best offer note"] = rv.MISSING_DECISIONS
        return out
    best = info["best"]
    if best is None:
        if not info["offers"]:
            out["Best offer note"] = info.get("left_out") or "no Pinnacle offer of this match in the run's decision rows"
        else:
            reasons = sorted({rv.master_check(o) for o in info["offers"] if not o.get("new_master_executable")})
            out["Best offer note"] = ("no offer passes the master's execution and timing checks with a market view"
                                      + (f" ({'; '.join(reasons)})" if reasons else " (no market view)"))
        return out
    gap = to_float(best.get("gap_points"))
    out.update({
        "Best offer": rv._offer_text(best),
        "Best offer basis": info["best_basis"] or "—",
        "Best offer research no-loss": pct(best.get("research_no_loss_probability")),
        "Best offer cagey no-loss": pct(best.get("cagey_no_loss_probability")),
        "Best offer gap (points)": f"{gap:+.1f}" if gap is not None else "—",
        "Best offer gap label": rv.gap_label(best, mr.load_config()),
        "Best offer cagey tier": rv.cagey_tier(best),
        "Best offer master labels": best.get("new_master_labels") or "none",
        "Best offer master check": rv.master_check(best),
        "Best offer note": best.get("missing_evidence_reason") or "",
    })
    return out


def safest_ah_values(info: Mapping[str, Any]) -> Dict[str, str]:
    out = dict.fromkeys(SAFEST_AH_COLUMNS, "—")
    safest = info["safest"]
    if "reason" in safest:
        out["Safest AH reason"] = safest["reason"]
        return out
    out.update({
        "Safest AH line": safest["label"],
        "Safest AH Pinnacle odds": decimal(safest["price"]),
        "Safest AH cagey expected value": signed_pct(safest["ev"]),
        "Safest AH cagey no-loss probability": pct(safest["cagey"]),
        "Safest AH research no-loss probability": pct(safest["research"]),
        "Safest AH cagey break-even win share": pct(safest["share"]),
        "Safest AH Pinnacle no-vig win share": pct(safest["pinnacle_share"]),
        "Safest AH reason": "",
    })
    if safest["share"] is not None and safest["pinnacle_share"] is not None:
        out["Safest AH cagey minus Pinnacle win share"] = f"{100 * (safest['share'] - safest['pinnacle_share']):+.1f} pp"
    return out


def pinnacle_1x2(row: Mapping[str, Any]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    from price_edge_shortlist import pinnacle_quotes
    h2h = pinnacle_quotes(row).get("h2h")
    return tuple(h2h[:3]) if h2h else (None, None, None)


def benchmark_values(row: Mapping[str, Any], scorelines: Mapping[str, Mapping[str, float]]) -> Dict[str, str]:
    """The production model (70% Pinnacle blend): display only, never a shortlist's probability."""
    ranked = ranked_scorelines(row, scorelines, top_n=1)
    lh, la = to_float(row.get("lambda_home")), to_float(row.get("lambda_away"))
    lean_label, lean_p = model_lean(row)
    values = positive_value_candidates(row)
    best_value = values[0] if values else None
    out = {
        "lean": lean_label, "lean probability": pct(lean_p),
        "home win": pct(row.get("p_home")), "draw": pct(row.get("p_draw")), "away win": pct(row.get("p_away")),
        "expected home goals": decimal(lh, 2), "expected away goals": decimal(la, 2),
        "expected total goals": decimal(None if lh is None or la is None else lh + la, 2),
        "most likely score": ranked[0][0] if ranked else "—",
        "most likely score probability": pct(ranked[0][1] if ranked else None),
        "Over 0.5": pct(row.get("p_over_0_5")), "Over 1.5": pct(row.get("p_over_1_5")),
        "Over 2.5": pct(row.get("p_over_2_5")), "Under 2.5": pct(row.get("p_under_2_5")),
        "Over 3.5": pct(row.get("p_over_3_5")), "Under 3.5": pct(row.get("p_under_3_5")),
        "Under 4.5": pct(row.get("p_under_4_5")),
        "BTTS Yes": pct(row.get("p_btts_yes")), "BTTS No": pct(row.get("p_btts_no")),
        "Double Chance 1X": pct(row.get("p_home_draw")), "Double Chance X2": pct(row.get("p_draw_away")),
        "Double Chance 12": pct(row.get("p_home_away")),
        "best quoted home odds": decimal(row.get("market_home_odds"), 2),
        "best quoted draw odds": decimal(row.get("market_draw_odds"), 2),
        "best quoted away odds": decimal(row.get("market_away_odds"), 2),
        "best EV (display only)": (f"{best_value['selection']} ({signed_pct(best_value['ev'])})"
                                   if best_value else "No positive EV found / no odds available"),
        "totals anchor status": format_value("totals_anchor_status", row.get("totals_anchor_status")),
    }
    return {BENCHMARK_PREFIX + k: v for k, v in out.items()}


def fixture_infos(df: pd.DataFrame, run=None) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """(forecast row, readable_views.fixture) for every row, computed once for the CSV, the report and the
    scorelines."""
    import readable_views as rv
    run = run if run is not None else rv.Run(None)
    return [(row, rv.fixture(row, run)) for row in
            df.astype(object).where(df.notna(), None).to_dict("records")]


def readable_predictions_frame(
    df: pd.DataFrame,
    scorelines: Mapping[str, Mapping[str, float]],
    run=None,
    infos: Optional[List[Tuple[Dict[str, Any], Dict[str, Any]]]] = None,
) -> pd.DataFrame:
    """One row per fixture: research, cagey, the lists and the master's verdict on the best offer, the cagey tier's
    safest AH line, then the production model as the last (benchmark) columns. `run` is readable_views.Run (the run
    bundle); without it the views that need the bundle show why they are blank."""
    import readable_views as rv
    rows: List[Dict[str, Any]] = []
    for row, info in (infos if infos is not None else fixture_infos(df, run)):
        home, away = str(row.get("home_team", "Home")), str(row.get("away_team", "Away"))
        pin_home, pin_draw, pin_away = pinnacle_1x2(row)
        out: Dict[str, Any] = {
            "Match date": row.get("date"),
            "Kickoff (UTC)": row.get("kickoff_utc"),
            "League": row.get("league"),
            "Home team": home,
            "Away team": away,
            "Fixture source": row.get("fixture_source"),
        }
        for view in (rv.RESEARCH, rv.CAGEY):
            markets = info["markets"][view]
            label, probability = info["leans"][view]
            out[f"{view} model"] = view_model_text(view, info, row)
            out[f"{view} lean"] = label or "—"
            out[f"{view} lean probability"] = pct(probability)
            for suffix, key, kind in VIEW_FIELDS:
                out[f"{view} {suffix}"] = view_value(markets, key, kind)
            out[f"{view} AH no-loss (quoted Pinnacle lines)"] = ah_no_loss_text(info, view)
        out.update({
            "Views agree on the lean": info["agree"],
            "Pinnacle home odds": decimal(pin_home), "Pinnacle draw odds": decimal(pin_draw),
            "Pinnacle away odds": decimal(pin_away),
            "On value shortlist": rv.list_text(info["value"], info["offers"]),
            "On cagey tier": rv.list_text(info["cagey_picks"], info["offers"], with_tier=True),
            "On master": rv.master_text(info),
            **best_offer_values(info),
            **safest_ah_values(info),
            "Training status": row.get("training_data_status"),
            "Training cutoff": row.get("training_cutoff"),
            "Training refresh warning": row.get("training_refresh_warning"),
            **benchmark_values(row, scorelines),
        })
        if ah_only_run(run):
            out = {k: v for k, v in out.items() if ah_only_column(k)}
        rows.append(out)
    return pd.DataFrame(rows)


def flattened_scorelines_frame(
    predictions: pd.DataFrame,
    full_scorelines: Mapping[str, Mapping[str, float]],
    run=None,
    infos: Optional[List[Tuple[Dict[str, Any], Dict[str, Any]]]] = None,
) -> pd.DataFrame:
    """Ranked scorelines per fixture and model: research and cagey (cells at or above 0.01%), then the benchmark's
    scorelines as the pipeline wrote them."""
    import readable_views as rv
    rows: List[Dict[str, Any]] = []
    for row, info in (infos if infos is not None else fixture_infos(predictions, run)):
        ranked_by_model = []
        for view, source in ((rv.RESEARCH, info["research"]), (rv.CAGEY, info["cagey"])):
            if "matrix" in source:
                ranked_by_model.append((view, rv.ranked_scores(source["matrix"], rv.SCORELINE_MIN)))
        scores = full_scorelines.get(match_id_from_row(row))
        ranked_by_model.append((rv.BENCHMARK, sorted(scores.items(), key=lambda x: x[1], reverse=True) if scores
                                else parse_top_scorelines(row.get("top_scorelines"))))
        for model, ranked in ranked_by_model:
            for rank, (score, probability) in enumerate(ranked, start=1):
                rows.append({
                    "Match date": row.get("date"),
                    "League": row.get("league"),
                    "Home team": row.get("home_team"),
                    "Away team": row.get("away_team"),
                    "Model": model,
                    "Rank": rank,
                    "Score": score,
                    "Probability": pct(probability, 2),
                    "Probability (decimal)": probability,
                })
    return pd.DataFrame(rows)


def build_match_summary(
    row: Mapping[str, Any],
    scorelines: Sequence[Tuple[str, float]],
) -> str:
    home = str(row.get("home_team", "Home team"))
    away = str(row.get("away_team", "Away team"))

    lean_label, lean_prob = model_lean(row)

    lh = to_float(row.get("lambda_home"))
    la = to_float(row.get("lambda_away"))
    expected_goals = (
        f"Expected goals are {lh:.2f} for {home} and {la:.2f} for {away} "
        f"({lh + la:.2f} combined)."
        if lh is not None and la is not None
        else ""
    )

    top_score = ""
    if scorelines:
        top_score = (
            f"The most likely exact score is {scorelines[0][0]} "
            f"at {100 * scorelines[0][1]:.1f}%."
        )

    totals = []
    for label, col in [
        ("at least one goal", "p_over_0_5"),
        ("Over 2.5 goals", "p_over_2_5"),
        ("Under 3.5 goals", "p_under_3_5"),
        ("Double Chance 1X", "p_home_draw"),
        ("Double Chance X2", "p_draw_away"),
        ("Double Chance 12 (either team wins)", "p_home_away"),
        ("Under 4.5 goals", "p_under_4_5"),
        ("BTTS Yes (both teams score)", "p_btts_yes"),
        ("BTTS No (at least one team does not score)", "p_btts_no"),
    ]:
        p = to_float(row.get(col))
        if p is not None:
            totals.append(f"{label}: {100 * p:.1f}%")

    lean = (
        f"The model's most likely 1X2 outcome is **{lean_label}** "
        f"at **{100 * lean_prob:.1f}%**."
        if lean_prob is not None
        else "A 1X2 model probability is not available."
    )

    pieces = [lean]
    if expected_goals:
        pieces.append(expected_goals)
    if top_score:
        pieces.append(top_score)
    if totals:
        pieces.append("Goal-market probabilities: " + "; ".join(totals) + ".")
    return " ".join(pieces)


def readable_bets_frame(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    friendly = pd.DataFrame()
    for col in df.columns:
        label = friendly_label(col)
        friendly[label] = [format_value(col, x) for x in df[col]]
    return friendly


# ---------------------------------------------------------------------------
# Markdown report generation
# ---------------------------------------------------------------------------

MAIN_MATCH_FIELDS = {
    "league", "date", "home_team", "away_team", "fixture_source",
    "lambda_home", "lambda_away",
    "p_home", "p_draw", "p_away",
    "fair_home", "fair_draw", "fair_away",
    "predicted_1x2", "top_scorelines",
    "p_over_0_5", "p_under_0_5",
    "p_over_1_5", "p_under_1_5",
    "p_over_2_5", "p_under_2_5",
    "p_over_3_5", "p_under_3_5",
    "p_over_4_5", "p_under_4_5",
    "market_home_odds", "market_draw_odds", "market_away_odds",
    "market_p_home", "market_p_draw", "market_p_away",
    "ev_home", "ev_draw", "ev_away",
    "market_over_2_5_odds", "market_under_2_5_odds",
    "market_p_over_2_5", "market_p_under_2_5",
    "ev_over_2_5", "ev_under_2_5",
}


def diagnostics_markdown(diag: Mapping[str, Any]) -> str:
    if not diag:
        return "_No diagnostics file was found._"

    key_rows = []
    for key in [
        "league", "training_matches", "training_end", "fit_success",
        "half_life_days", "max_goals", "devig_method", "market_weight",
    ]:
        if key in diag and not is_missing(diag[key]):
            key_rows.append([
                DIAGNOSTIC_LABELS.get(key, friendly_label(key)),
                format_value(key, diag[key]),
            ])

    appendix_rows = []
    for key, value in diag.items():
        if key in {
            "league", "training_matches", "training_end", "fit_success",
            "half_life_days", "max_goals", "devig_method", "market_weight",
        } or is_missing(value):
            continue
        appendix_rows.append([
            DIAGNOSTIC_LABELS.get(key, friendly_label(key)),
            format_value(key, value),
        ])

    out = ["### Model context", "", markdown_table(["Item", "Value"], key_rows)]
    if appendix_rows:
        out.extend([
            "",
            "<details>",
            "<summary>Technical model diagnostics</summary>",
            "",
            markdown_table(["Parameter", "Value"], appendix_rows),
            "",
            "</details>",
        ])
    return "\n".join(out)


def views_summary(row: Mapping[str, Any], info: Mapping[str, Any]) -> str:
    import readable_views as rv
    pieces = []
    for view in (rv.RESEARCH, rv.CAGEY):
        label, probability = info["leans"][view]
        source = info["research"] if view == rv.RESEARCH else info["cagey"]
        pieces.append(f"{view} leans **{label}** at **{100 * probability:.1f}%**." if label else
                      f"{view}: {source['reason']}.")
    pieces.append({"yes": "The two views agree on the lean.", "no": "The two views lean differently.",
                   "one view missing": "Only one view is available."}[info["agree"]])
    return " ".join(pieces)


def match_markdown(
    row: Mapping[str, Any],
    full_scorelines: Mapping[str, Mapping[str, float]],
    top_n: int,
    include_technical: bool,
    run=None,
    info: Optional[Mapping[str, Any]] = None,
) -> str:
    """One fixture: the research and cagey views, each view's AH no-loss on the quoted Pinnacle lines, the lists
    and the master's verdict on every Pinnacle offer. The production model is in benchmark_markdown, at the end of
    the report. `include_technical` is kept for the command line; the technical appendix is in the benchmark
    section."""
    import master_reconciliation as mr
    import readable_views as rv
    if info is None:
        info = rv.fixture(dict(row), run if run is not None else rv.Run(None))
    home = str(row.get("home_team", "Home"))
    away = str(row.get("away_team", "Away"))
    date = str(row.get("date", "Date unavailable"))
    ah_only = ah_only_run(run)  # Asian handicap lines only: no 1X2 leans, market table or scorelines
    lines = [f"## {date} — {home} vs {away}", ""] + ([] if ah_only else [views_summary(row, info), ""])
    source = row.get("fixture_source")
    if not is_missing(source):
        lines.extend([f"**Fixture source:** {source}", ""])

    research, cagey = info["markets"][rv.RESEARCH], info["markets"][rv.CAGEY]
    lines.extend([
        "### The two views",
        "",
        f"- **Research:** {view_model_text(rv.RESEARCH, info, row)}",
        f"- **Cagey:** {view_model_text(rv.CAGEY, info, row)}",
        "",
    ])
    if (research or cagey) and not ah_only:
        table = []
        for suffix, key, kind in VIEW_FIELDS:
            label = suffix[0].upper() + suffix[1:]
            label = {"Home win": f"{home} win", "Away win": f"{away} win",
                     "Expected home goals": f"{home} expected goals",
                     "Expected away goals": f"{away} expected goals"}.get(label, label)
            table.append([label, view_value(research, key, kind), view_value(cagey, key, kind)])
        lines.extend([markdown_table(["Measure", "Research", "Cagey"], table), ""])
        if cagey:
            lines.extend(["_Cagey Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey tier prices "
                          "Over 1.5; its other figures from the corrected grid._", ""])

    ranked = {view: rv.ranked_scores(source["matrix"])[:top_n] for view, source in
              ((rv.RESEARCH, info["research"]), (rv.CAGEY, info["cagey"])) if "matrix" in source}
    if ranked and not ah_only:
        cell = lambda view, i: (f"{ranked[view][i][0]} ({pct(ranked[view][i][1], 2)})"
                                if view in ranked and i < len(ranked[view]) else "—")
        lines.extend([
            f"### {top_n} most likely scorelines",
            "",
            markdown_table(["Rank", "Research", "Cagey"],
                           [[i + 1, cell(rv.RESEARCH, i), cell(rv.CAGEY, i)] for i in range(top_n)]),
            "",
        ])

    lines.extend(["### No-loss on the quoted Pinnacle Asian handicap lines", ""])
    if info["lines"]:
        lines.extend([markdown_table(["Line", "Pinnacle odds", "Research no-loss", "Cagey no-loss"],
                                     [[l["label"], decimal(l["price"]), pct(l["research"]), pct(l["cagey"])]
                                      for l in info["lines"]]), "",
                      "_No-loss: win, half win or refund, from each view's own goal-margin distribution._", ""])
    else:
        lines.extend(["_No Pinnacle Asian handicap quotes in this forecast._", ""])

    lines.extend([
        "### On the lists",
        "",
        f"- **Value shortlist:** {rv.list_text(info['value'], info['offers'])}",
        f"- **Cagey tier:** {rv.list_text(info['cagey_picks'], info['offers'], with_tier=True)}",
        f"- **Master shortlist:** {rv.master_text(info)}",
        "",
        "### The master's verdict on every Pinnacle " + ("Asian handicap offer" if ah_only else "offer"),
        "",
    ])
    offers = info["offers"]
    if ah_only and offers is not None:  # the master refuses every other market in such a run
        offers = [o for o in offers if mr.asian_handicap(o)]
    if offers is None:
        lines.extend([f"_{rv.MISSING_DECISIONS[0].upper() + rv.MISSING_DECISIONS[1:]}._", ""])
    elif info.get("left_out"):
        lines.extend([f"_{info['left_out'][0].upper() + info['left_out'][1:]}._", ""])
    elif not offers:
        lines.extend(["_No Pinnacle " + ("Asian handicap " if ah_only else "")
                      + "offer of this match in the run's decision rows._", ""])
    else:
        config = mr.load_config()
        best = info["best"]
        table = []
        for offer in sorted(offers, key=lambda o: (-(to_float(o.get("ranking_no_loss_probability")) or -1),
                                                           str(o.get("market_to_bet")))):
            gap = to_float(offer.get("gap_points"))
            table.append([("**best** " if best is not None and rv.offer_key(offer) == rv.offer_key(best) else "")
                          + str(offer.get("market_to_bet")), decimal(offer.get("offered_decimal_odds")),
                          pct(offer.get("research_no_loss_probability")), pct(offer.get("cagey_no_loss_probability")),
                          f"{gap:+.1f}" if gap is not None else "—", rv.gap_label(offer, config),
                          rv.cagey_tier(offer), offer.get("new_master_labels") or "none", rv.master_check(offer)])
        lines.extend([
            markdown_table(["Offer", "Pinnacle odds", "Research no-loss", "Cagey no-loss", "Gap (points)",
                            "Gap label", "Cagey tier", "Master labels", "Master check"], table),
            "",
            f"_Best offer: {info['best_basis'] or 'none (no offer passes the master checks with a market view)'}. "
            "Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky "
            "below 50%) and fair price; the research view only labels. No probability is blended._",
            "",
        ])
        missing = sorted({o.get("missing_evidence_reason") for o in offers if o.get("missing_evidence_reason")})
        if missing:
            lines.extend(["_Views the master could not use: " + "; ".join(missing) + "._", ""])

    safest = info["safest"]
    lines.extend(["### Safest Asian handicap (cagey tier)", ""])
    if "reason" in safest:
        lines.extend([f"_{safest['reason']}._", ""])
    else:
        lines.extend([
            f"{safest['label']} at {decimal(safest['price'])} (Pinnacle): cagey no-loss **{pct(safest['cagey'])}**, "
            f"research no-loss {pct(safest['research'])}, cagey expected value {signed_pct(safest['ev'])}.",
            "",
        ])
    return "\n".join(lines)


def benchmark_markdown(
    row: Mapping[str, Any],
    full_scorelines: Mapping[str, Mapping[str, float]],
    top_n: int,
    include_technical: bool,
) -> str:
    """The production model for one fixture (70% Pinnacle blend): display only. Its EV is never a headline."""
    home = str(row.get("home_team", "Home"))
    away = str(row.get("away_team", "Away"))
    date = str(row.get("date", "Date unavailable"))
    scorelines = ranked_scorelines(row, full_scorelines, top_n=top_n)
    lines = [f"### {date} — {home} vs {away}", "", build_match_summary(row, scorelines), ""]
    lines.extend([
        markdown_table(["Outcome", "Benchmark probability", "Benchmark fair odds"], [
            [home + " win", pct(row.get("p_home")), decimal(row.get("fair_home"))],
            ["Draw", pct(row.get("p_draw")), decimal(row.get("fair_draw"))],
            [away + " win", pct(row.get("p_away")), decimal(row.get("fair_away"))]]),
        "",
    ])
    goals_rows = []
    lh, la = to_float(row.get("lambda_home")), to_float(row.get("lambda_away"))
    if lh is not None:
        goals_rows.append([f"{home} expected goals", f"{lh:.2f}"])
    if la is not None:
        goals_rows.append([f"{away} expected goals", f"{la:.2f}"])
    if lh is not None and la is not None:
        goals_rows.append(["Expected total goals", f"{lh + la:.2f}"])
    for line_value in ("0_5", "1_5", "2_5", "3_5", "4_5"):
        label = line_value.replace("_", ".")
        for side in ("over", "under"):
            key = f"p_{side}_{line_value}"
            if key in row and not is_missing(row.get(key)):
                goals_rows.append([f"{side.title()} {label}", pct(row.get(key))])
    if goals_rows:
        lines.extend([markdown_table(["Measure", "Benchmark estimate"], goals_rows), ""])
    if scorelines:
        lines.extend([markdown_table(["Rank", "Score", "Benchmark probability"],
                                     [[i, s, pct(p, 2)] for i, (s, p) in enumerate(scorelines, 1)]), ""])
    specs = [
        (home + " win", "p_home", "market_p_home", "market_home_odds", "ev_home"),
        ("Draw", "p_draw", "market_p_draw", "market_draw_odds", "ev_draw"),
        (away + " win", "p_away", "market_p_away", "market_away_odds", "ev_away"),
        ("Over 2.5", "p_over_2_5", "market_p_over_2_5", "market_over_2_5_odds", "ev_over_2_5"),
        ("Under 2.5", "p_under_2_5", "market_p_under_2_5", "market_under_2_5_odds", "ev_under_2_5"),
    ]
    market_rows = [[label, pct(row.get(m)), pct(row.get(mk)), decimal(row.get(o)), signed_pct(row.get(ev))]
                   for label, m, mk, o, ev in specs if not is_missing(row.get(m)) and not is_missing(row.get(o))]
    if market_rows:
        lines.extend([markdown_table(["Selection", "Benchmark", "Market fair", "Best quoted odds",
                                      "Benchmark EV (display only)"], market_rows), ""])
    if include_technical:
        technical_rows = [[friendly_label(k), format_value(k, v)] for k, v in row.items()
                          if k not in MAIN_MATCH_FIELDS and not is_missing(v)]
        if technical_rows:
            lines.extend(["<details>", "<summary>Additional technical details (forecast row)</summary>", "",
                          markdown_table(["Field", "Value"], technical_rows), "", "</details>", ""])
    return "\n".join(lines)


def backtest_markdown(
    metrics: Mapping[str, Any],
    bets: Optional[pd.DataFrame],
) -> str:
    if not metrics:
        return ""

    rows = []
    order = [
        "n_predictions",
        "model_log_loss",
        "model_brier",
        "model_accuracy",
        "over_2_5_brier",
        "opening_market_n",
        "opening_market_log_loss",
        "opening_market_brier",
        "closing_market_n",
        "closing_market_log_loss",
        "closing_market_brier",
        "model_minus_closing_log_loss",
    ]
    labels = {
        "n_predictions": "Out-of-sample predictions",
        "model_log_loss": "Model 1X2 log loss",
        "model_brier": "Model 1X2 Brier score",
        "model_accuracy": "Model 1X2 accuracy",
        "over_2_5_brier": "Over 2.5 Brier score",
        "opening_market_n": "Matches with opening market",
        "opening_market_log_loss": "Opening-market log loss",
        "opening_market_brier": "Opening-market Brier score",
        "closing_market_n": "Matches with closing market",
        "closing_market_log_loss": "Closing-market log loss",
        "closing_market_brier": "Closing-market Brier score",
        "model_minus_closing_log_loss": "Model minus closing-line log loss",
    }

    for key in order:
        if key not in metrics or is_missing(metrics[key]):
            continue
        value = metrics[key]
        if key == "model_accuracy":
            display = pct(value)
        elif key in {"n_predictions", "opening_market_n", "closing_market_n"}:
            display = format_value(key, value)
        else:
            display = decimal(value, 4)
        rows.append([labels[key], display])

    lines = [
        "# Historical model evaluation",
        "",
        "These results are from walk-forward testing, where each prediction is made "
        "using only information available before that match.",
        "",
        markdown_table(["Metric", "Result"], rows),
        "",
    ]

    bet_summary = metrics.get("bet_summary")
    if isinstance(bet_summary, dict) and bet_summary:
        br = []
        for key, value in bet_summary.items():
            if key == "flat_unit_roi_95ci" and isinstance(value, list) and len(value) == 2:
                display = f"{signed_pct(value[0])} to {signed_pct(value[1])}"
            elif key in {
                "hit_rate", "avg_ev_at_bet", "avg_clv", "pct_positive_clv",
                "roi_on_stake", "flat_unit_roi", "max_drawdown",
            }:
                display = pct(value) if key in {"hit_rate", "pct_positive_clv", "max_drawdown"} else signed_pct(value)
            elif value is None:
                display = "—"
            else:
                display = format_value(key, value)
            br.append([friendly_label(key), display])

        lines.extend([
            "## Value-bet simulation",
            "",
            markdown_table(["Metric", "Result"], br),
            "",
            "_Short-run ROI can be dominated by variance. Closing-line value and "
            "probability calibration should be evaluated over large samples._",
            "",
        ])

    if bets is not None and not bets.empty:
        lines.extend([
            f"Selected historical bets: **{len(bets):,}**.",
            "",
        ])

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Discovery and orchestration
# ---------------------------------------------------------------------------

def load_json_file(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def discover_prediction_files(input_dir: Path) -> List[Path]:
    files = sorted(input_dir.glob("*_predictions.csv"))
    # Prefer per-league prediction files; avoid duplicating all_leagues if both exist.
    league_files = [
        p for p in files
        if p.name != "all_leagues_predictions.csv"
        and "_backtest_" not in p.name
    ]
    if league_files:
        return league_files

    combined = input_dir / "all_leagues_predictions.csv"
    return [combined] if combined.exists() else []


def league_key_from_path(path: Path) -> str:
    return path.name.removesuffix("_predictions.csv")


def write_readme(output_dir: Path, ah_only: bool = False) -> None:
    """The readable folder's README; `ah_only` (an Asian-handicap-only run) describes its Asian-handicap-only league
    files (README_AH_ONLY), every other run the files exactly as before."""
    text = """# Human-readable football reports

This folder is generated by `format_football_output.py`. Display only: no list, grade, stake
or decision reads these files.

## The two views, and the master's verdict

Every league file shows, for each fixture, the two models the shortlists use, side by side:

- **Research**: the value shortlist's model (team form, goal rates and xG; never bookmaker
  odds). Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly
  as the forecast row carries it: home/draw/away are the row's research probabilities, and
  the other markets come from the score grid rebuilt from the goal rates and fit frozen in
  the forecast by the live grid function, shown only when it reproduces the frozen forecast.
- **Cagey**: the cagey tier's market view, the grid the cagey tier builds from Pinnacle's
  1X2, O/U 2.5 and main AH line at the run's clock, with the run's correction (D_pow2 for
  domestic leagues, D for UCL/UEL; D where D_pow2's power fit fails its check, flagged in
  the model column). Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey
  tier prices Over 1.5. Without Pinnacle 1X2 and O/U 2.5 there is no cagey grid, and its
  columns are blank with the reason.

For every Pinnacle offer in the run's decision rows, the master's own reconciliation
(`master_reconciliation.offer_row`, the function the master builds its rows with) gives
research's and cagey's no-loss probability, the gap, its label and the cagey tier. No
probability is blended or averaged.

The production forecasting model blends 70% of Pinnacle's prices into its grid. It is kept
only as a benchmark: the last columns of the CSV (prefixed "Benchmark") and the section
"Benchmark (70% Pinnacle blend), display only" at the end of each report. Its EV is never
a headline.

## Files

- `*_report.md` — per match: both views (1X2, expected goals, most likely scores, Over/Under
  1.5, 2.5 and 3.5, BTTS, double chance 1X and X2), each view's no-loss on the quoted
  Pinnacle AH lines, the lists the match is on, the master's verdict on every Pinnacle
  offer and the cagey tier's safest AH line; then the benchmark section.
- `*_predictions_readable.csv` — one row per fixture: for each view its model (or why it is
  blank), lean and lean probability, the markets above and its AH no-loss on the quoted
  Pinnacle lines; whether the two leans agree; Pinnacle's 1X2 odds; whether the fixture is
  on the value shortlist, the cagey tier (with its cagey tier class) and the master (with
  its rank); the fixture's best offer with research and cagey no-loss, gap, gap label,
  cagey tier, master labels and master check; the **Safest AH** columns; training status;
  then the benchmark columns.
  The **Safest AH** columns show, for display only, the quoted Pinnacle AH line with the
  highest cagey no-loss probability (win, half win or refund) among lines with cagey
  expected value >= 0 at odds >= 1.20; ties go to higher expected value, then higher odds.
  Research's no-loss on the same line is beside it. The cagey break-even win share,
  (full win + ½ half win) / (that + full loss + ½ half loss), excludes refunds and is
  compared with Pinnacle's no-vig share at the same line.
- `*_scorelines_readable.csv` — ranked scorelines per match with a **Model** column:
  Research and Cagey (every score at 0.01% or more), then the benchmark's scorelines.
- `master_shortlist_readable.csv` — the master's picks (since 28 Nov 2026 the previous
  master, the only master list): Rank, Tier, Kickoff (UTC), League, Home, Away, Market to
  bet, Price, Chance of profit, Cagey, Pinnacle and Research no-loss, Heads-up, Research
  gap, Market price, Labels, On value shortlist, On cagey tier, Offered quote (UTC) and
  Research disagreement (one line for picks whose research and cagey no-loss differ by 4+
  points; for a strongly disputed pick the full detail is in the report's "For inspection"
  section). Heads-up (since 30 Nov 2026):
  RED FLAG, GREEN, MIXED or No flags, then each pre-kickoff fact for (+) or against (−)
  the pick and neutral context; an alert to check a pick, not a verdict.
- `league_predictions.xlsx` — tabs: Master shortlist (the readable master's columns),
  Value shortlist, Cagey tier, then one tab per league with fixtures in
  the latest run. League tabs show both views, the lists, the best offer's verdict, the
  safest AH line and the benchmark's 1X2 last. Only the columns used to choose a bet are
  shown; each tab's title line names the CSV with the full columns. The master tab's
  times are in UTC, as in the readable master; the other tabs' kickoff and quote times are
  in Nairobi time (EAT, UTC+3); blanks carry a short reason. Refreshes and price
  checks rewrite the list tabs and keep the league tabs. Display only.
- `*_backtest_bets_readable.csv` — historical selected bets, when backtest files exist.
- `conservative_bet_shortlist_readable.csv` — shortlisted matches with
  **the actual selected betting market** beside each fixture, probability,
  odds, bookmaker, and expected value.
- `conservative_bet_shortlist_report.md` — human-readable shortlist
  plus the four-day kickoff-window status and selection caveats.

The original machine-generated files in `football_output_v2/raw` are not changed.

## Terms

**Research** — the value shortlist's model, independent of bookmaker odds.

**Cagey** — the cagey tier's market view: Pinnacle's prices with the margin removed and
the narrow-margin correction.

**No-loss probability** — the chance a bet does not lose on that exact line: a win, a half
win or a refund.

**Gap** — research minus cagey no-loss on the same Pinnacle offer, in percentage points (the
master's g). Labels: both agree (within ±4 points), research too optimistic (+4 or more),
research too pessimistic (−4 or less), and flagged for inspection (−8 or less with cagey
no-loss of 85% or more). The research view only labels; it never adds or removes a bet.

**Cagey tier** — the master's market classes from the cagey no-loss: safe (75% or more),
risky (below 50%), in between otherwise; "fair price" when the Pinnacle price is within its
average 2.70% margin of the cagey fair odds. Where the cagey view is missing, the master
uses Pinnacle's margin-free price as a stand-in, marked as such.

**Best offer** — the fixture's master pick; otherwise the Pinnacle offer the master's own
rule would choose for it (safe first, then chance of profit), marked "not on the master".

**Master check** — whether the offer passes the master's execution rule (Pinnacle, the live
master's odds window: above 1.20 up to 1.50 since 20 Dec 2026, up to 2.00 from 24 Nov 2026, above 1.15 before; native
markets) and quote timing checks.

**Fair odds** — 1 / probability. These do not include a bookmaker margin.

**Expected value (EV)** — probability × available decimal odds − 1. It is a model estimate,
not a guaranteed return. In the league files it is shown for the cagey view (Safest AH) and
for the benchmark (display only).

**Expected goals** — a view's average scoring expectation from its score grid, not an
exact-score forecast.

**Scoreline probability** — estimated probability assigned to a particular final score.

**Closing-line value (CLV)** — compares the price taken with the de-vigged closing
market probability. It is mainly useful when evaluated over many bets.
"""
    if ah_only:
        for old, new in README_AH_ONLY:
            if text.count(old) != 1:
                raise ValueError(f"README_AH_ONLY: {old[:60]!r} is not in the README once")
            text = text.replace(old, new)
    (output_dir / "README.md").write_text(text, encoding="utf-8")


# An Asian-handicap-only run's README (14 Dec 2026): (text of the full README, its replacement).
README_AH_ONLY = [
    ("""Every league file shows, for each fixture, the two models the shortlists use, side by side:""",
     """Since 14 Dec 2026 the lists and the master take Asian handicap lines only, and every league
file shows those lines only: for each fixture, the two models the shortlists use, side by
side, on Pinnacle's quoted Asian handicap lines:"""),
    ("""  odds). Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly
  as the forecast row carries it: home/draw/away are the row's research probabilities, and
  the other markets come from the score grid rebuilt from the goal rates and fit frozen in
  the forecast by the live grid function, shown only when it reproduces the frozen forecast.""",
     """  odds). Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly
  as the forecast row carries it: its Asian handicap no-loss probabilities come from the
  score grid rebuilt from the goal rates and fit frozen in the forecast by the live grid
  function, shown only when it reproduces the frozen forecast."""),
    ("""  the model column). Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey
  tier prices Over 1.5. Without Pinnacle 1X2 and O/U 2.5 there is no cagey grid, and its
  columns are blank with the reason.""",
     """  the model column). Without Pinnacle 1X2 and O/U 2.5 there is no cagey grid, and its
  columns are blank with the reason."""),
    ("""For every Pinnacle offer in the run's decision rows, the master's own reconciliation""",
     """For every Pinnacle Asian handicap offer in the run's decision rows, the master's own reconciliation"""),
    ("""The production forecasting model blends 70% of Pinnacle's prices into its grid. It is kept
only as a benchmark: the last columns of the CSV (prefixed "Benchmark") and the section
"Benchmark (70% Pinnacle blend), display only" at the end of each report. Its EV is never
a headline.""",
     """The production forecasting model (70% Pinnacle blend) prices 1X2 and goals markets, so the
league files no longer show it. Files of runs before 14 Dec 2026 keep every view, the
benchmark and the scorelines."""),
    ("""- `*_report.md` — per match: both views (1X2, expected goals, most likely scores, Over/Under
  1.5, 2.5 and 3.5, BTTS, double chance 1X and X2), each view's no-loss on the quoted
  Pinnacle AH lines, the lists the match is on, the master's verdict on every Pinnacle
  offer and the cagey tier's safest AH line; then the benchmark section.""",
     """- `*_report.md` — per match: each view's model and its no-loss on the quoted Pinnacle AH
  lines, the lists the match is on, the master's verdict on every Pinnacle Asian handicap
  offer and the cagey tier's safest AH line."""),
    ("""- `*_predictions_readable.csv` — one row per fixture: for each view its model (or why it is
  blank), lean and lean probability, the markets above and its AH no-loss on the quoted
  Pinnacle lines; whether the two leans agree; Pinnacle's 1X2 odds; whether the fixture is
  on the value shortlist, the cagey tier (with its cagey tier class) and the master (with
  its rank); the fixture's best offer with research and cagey no-loss, gap, gap label,
  cagey tier, master labels and master check; the **Safest AH** columns; training status;
  then the benchmark columns.""",
     """- `*_predictions_readable.csv` — one row per fixture: for each view its model (or why it is
  blank) and its AH no-loss on the quoted Pinnacle lines; whether the fixture is on the
  value shortlist, the cagey tier (with its cagey tier class) and the master (with its
  rank); the fixture's best offer (an Asian handicap line) with research and cagey no-loss,
  gap, gap label, cagey tier, master labels and master check; the **Safest AH** columns;
  training status. The league tabs of `league_predictions.xlsx` show these columns."""),
    ("""- `*_scorelines_readable.csv` — ranked scorelines per match with a **Model** column:
  Research and Cagey (every score at 0.01% or more), then the benchmark's scorelines.
""", ""),
    ("""  the latest run. League tabs show both views, the lists, the best offer's verdict, the
  safest AH line and the benchmark's 1X2 last. Only the columns used to choose a bet are""",
     """  the latest run. League tabs show the lists, the best offer's verdict and the safest AH
  line with both views' no-loss. Only the columns used to choose a bet are"""),
    ("""- `*_backtest_bets_readable.csv` — historical selected bets, when backtest files exist.
""", ""),
    ("""not a guaranteed return. In the league files it is shown for the cagey view (Safest AH) and
for the benchmark (display only).""",
     """not a guaranteed return. In the league files it is shown for the cagey view (Safest AH)."""),
    ("""**Expected goals** — a view's average scoring expectation from its score grid, not an
exact-score forecast.

**Scoreline probability** — estimated probability assigned to a particular final score.

""", ""),
]



def readable_shortlist_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Explain *which market* passed for each shortlisted football fixture.

    The selection is produced by the model pipeline. This formatter never
    changes the market, probabilities, prices, or shortlist membership.
    """
    columns = [
        "Match", "Shortlisted market", "Kickoff (UTC)", "League",
        "Model chance", "Reliability-adjusted chance",
        "Unblended Dixon-Coles chance", "Market implied chance",
        "Bookmaker", "Quoted decimal odds", "Estimated EV",
        "Conservative estimated EV", "Unblended estimated EV",
        "Historical reliability", "High-confidence tier",
        "High-confidence audit matches", "High-confidence observed rate",
        "Observed 95% Wilson lower", "Observed 95% Wilson upper",
        "High-confidence evidence status", "Data/selection status",
        "Qualification", "Near-miss reasons", "Historical gap score",
    ]
    if 'p_no_loss' in df.columns:
        columns += ['Any loss chance','Conservative loss estimate','Full refund chance','Full win chance',
                    'Half win chance','Half loss chance','Full loss chance','Probability meaning']
    if 'loss_risk_tolerance' in df.columns:
        columns += ['Minimum eligible loss estimate','Allowed risk difference']
    if 'selection_warnings' in df.columns:
        columns += ['Value warning', 'Quote checked (UTC)']
    rows: List[Dict[str, str]] = []
    for _, item in df.iterrows():
        home = item.get("home_team")
        away = item.get("away_team")
        fixture = (
            f"{home if not is_missing(home) else 'Unknown home'} vs "
            f"{away if not is_missing(away) else 'Unknown away'}"
        )
        rows.append({
            "Match": fixture,
            "Shortlisted market": (
                str(item.get("market"))
                if not is_missing(item.get("market"))
                else "Market not provided"
            ),
            "Kickoff (UTC)": (
                str(item.get("kickoff_utc"))
                if not is_missing(item.get("kickoff_utc"))
                else "—"
            ),
            "League": (
                str(item.get("league")) if not is_missing(item.get("league")) else "—"
            ),
            "Model chance": pct(item.get("predicted_probability")),
            "Value warning": item.get('selection_warnings') or '—',
            "Quote checked (UTC)": item.get('quote_last_update_utc') or '—',
            "Any loss chance": pct(item.get('p_any_loss')),
            "Conservative loss estimate": pct(item.get('loss_probability_upper')),
            "Full refund chance": pct(item.get('p_refund')),
            "Full win chance": pct(item.get('p_full_win')),
            "Half win chance": pct(item.get('p_half_win')),
            "Half loss chance": pct(item.get('p_half_loss')),
            "Full loss chance": pct(item.get('p_full_loss')),
            "Probability meaning": item.get('probability_basis') or 'win',
            "Minimum eligible loss estimate": pct(item.get('fixture_minimum_loss_probability')),
            "Allowed risk difference": pct(item.get('loss_risk_tolerance')),
            "Reliability-adjusted chance": pct(item.get("rank_probability")),
            "Unblended Dixon-Coles chance": pct(item.get("raw_dc_probability")),
            "Market implied chance": pct(item.get("market_probability")),
            "Bookmaker": (
                str(item.get("bookmaker"))
                if not is_missing(item.get("bookmaker"))
                else "—"
            ),
            "Quoted decimal odds": decimal(item.get("offered_decimal_odds")),
            "Estimated EV": signed_pct(item.get("estimated_ev")),
            "Conservative estimated EV": signed_pct(
                item.get("conservative_estimated_ev")
            ),
            "Unblended estimated EV": signed_pct(item.get("raw_dc_ev")),
            "Historical reliability": (
                str(item.get("validation_status"))
                if not is_missing(item.get("validation_status"))
                else "Not assessed"
            ),
            "High-confidence tier": (
                str(item.get("high_confidence_tier"))
                if not is_missing(item.get("high_confidence_tier"))
                else "Not applicable"
            ),
            "High-confidence audit matches": (
                str(int(float(item.get("high_confidence_audit_matches"))))
                if to_float(item.get("high_confidence_audit_matches")) is not None
                else "—"
            ),
            "High-confidence observed rate": pct(
                item.get("high_confidence_audit_observed_rate")
            ),
            "Observed 95% Wilson lower": pct(
                item.get("high_confidence_wilson95_lower")
            ),
            "Observed 95% Wilson upper": pct(
                item.get("high_confidence_wilson95_upper")
            ),
            "High-confidence evidence status": (
                str(item.get("high_confidence_status"))
                if not is_missing(item.get("high_confidence_status"))
                else "Not assessed"
            ),
            "Data/selection status": (
                str(item.get("decision"))
                if not is_missing(item.get("decision"))
                else "—"
            ),
            "Qualification": (
                str(item.get("selection_tier"))
                if not is_missing(item.get("selection_tier"))
                else "STRICT" if item.get("decision") == "SHORTLISTED"
                else "Not classified"
            ),
            "Near-miss reasons": (
                str(item.get("near_miss_reason"))
                if not is_missing(item.get("near_miss_reason"))
                else "—"
            ),
            "Historical gap score": (
                decimal(item.get("historical_gap_score"))
                if not is_missing(item.get("historical_gap_score")) else "—"
            ),
        })
    if 'market_group' in df.columns:
        columns.append('Market group')
        for result, (_, original) in zip(rows, df.iterrows()):
            result['Market group'] = original.get('market_group') if not is_missing(original.get('market_group')) else '—'
    if 'selection_score' in df.columns:
        for output, source in [('Combined ranking score', 'selection_score'),
                               ('Probability percentile', 'probability_percentile'),
                               ('EV percentile', 'ev_percentile')]:
            columns.append(output)
            for result, (_, original) in zip(rows, df.iterrows()):
                value = to_float(original.get(source))
                result[output] = (decimal(100*value) + ' / 100' if value is not None else '—') if source == 'selection_score' else pct(value)
    return pd.DataFrame(rows, columns=columns)


def add_shortlist_alternatives(readable, raw, input_dir, summary):
    """Explain frozen candidate decisions without changing the selected picks."""
    from asian_handicap import qualifying_alternatives
    path = input_dir / 'conservative_bet_rejections.csv'
    alternatives = {}
    available = set()
    from performance_tracking import fixture_key
    if path.exists():
        try:
            decisions = pd.read_csv(path, low_memory=False)
        except pd.errors.EmptyDataError:
            decisions = pd.DataFrame()
        if not decisions.empty:
            alternatives = qualifying_alternatives(raw, decisions, summary['loss_risk_tolerance'])
            available = {(fixture_key(r), pd.Timestamp(r['evaluated_at_utc'])) for r in decisions.to_dict('records')}
    fields = ['Alternative market', 'Alternative bookmaker', 'Alternative odds',
              'Alternative loss chance', 'Alternative conservative loss estimate',
              'Alternative refund chance', 'Alternative adjusted EV', 'Alternative unblended EV',
              'Alternative risk increase', 'Alternative comparison']
    for field in fields:
        readable[field] = '—'
    for pos, (idx, pick) in enumerate(raw.iterrows()):
        alternative = alternatives.get(idx)
        if alternative is None:
            readable.loc[pos, 'Alternative comparison'] = (
                'No qualifying alternative' if (fixture_key(pick), pd.Timestamp(pick.evaluated_at_utc)) in available else 'Candidate ledger unavailable')
            continue
        values = [alternative['market'], alternative['bookmaker'], decimal(alternative['offered_decimal_odds']),
                  pct(alternative['p_any_loss']), pct(alternative['loss_probability_upper']),
                  pct(alternative['p_refund']), signed_pct(alternative['conservative_estimated_ev']),
                  signed_pct(alternative['raw_dc_ev']),
                  signed_pct(alternative['loss_probability_upper'] - pick['loss_probability_upper']).replace('%', ' pp'),
                  alternative['alternative_scope'] + '; ' +
                  ('within selected risk band' if alternative['within_selected_risk_band'] else
                   'outside selected risk band; higher-risk comparison only')]
        for field, value in zip(fields, values):
            readable.loc[pos, field] = value
    return readable


def process_bet365_list(input_dir: Path, output_dir: Path) -> Optional[int]:
    """Render the separate bet365 vs Pinnacle list; never part of the shortlist."""
    from bet365_pinnacle import FILE, TITLE, MIN_EDGE
    names = ("bet365_vs_pinnacle_readable.csv", "bet365_vs_pinnacle_report.md")
    source = input_dir / FILE
    if not source.exists():
        for name in names:
            (output_dir / name).unlink(missing_ok=True)
        return None
    try:
        raw = pd.read_csv(source, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame()
    columns = {"league": "League", "kickoff_utc": "Kickoff (UTC)", "home_team": "Home",
               "away_team": "Away", "market": "Market", "bet365_decimal_odds": "bet365 odds",
               "pinnacle_decimal_odds": "Pinnacle odds", "pinnacle_fair_probability": "Pinnacle fair probability",
               "ev_vs_pinnacle_fair": "EV vs Pinnacle fair", "bet365_quote_age_seconds": "bet365 quote age (s)",
               "pinnacle_quote_age_seconds": "Pinnacle quote age (s)"}
    readable = raw.reindex(columns=list(columns)).rename(columns=columns)
    if not readable.empty:
        readable["Pinnacle fair probability"] = raw["pinnacle_fair_probability"].map(pct)
        readable["EV vs Pinnacle fair"] = raw["ev_vs_pinnacle_fair"].map(signed_pct)
        readable["Pinnacle odds"] = raw["pinnacle_decimal_odds"].map(decimal)
    readable.to_csv(output_dir / names[0], index=False, encoding="utf-8-sig")
    lines = [f"# {TITLE}", "",
             f"Separate list, **not** part of the shortlist. bet365 prices with EV of at least "
             f"{MIN_EDGE:.0%} against Pinnacle's margin-removed probability from the same capture; "
             "both quotes within the live freshness window. Closing quotes are tracked in the forward review.", ""]
    lines.append(markdown_table(list(readable.columns), readable.astype(str).values.tolist())
                 if not readable.empty else "No entries this run (no qualifying bet365 quotes in the feed).")
    (output_dir / names[1]).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(readable)


def process_price_edge_shortlist(raw: pd.DataFrame, summary: dict, output_dir: Path,
                                 input_dir: Optional[Path] = None) -> int:
    """Readable v27/v28 price-edge shortlist: safest first, one row per fixture (per market group under per-market-v2)."""
    from price_edge_shortlist import OUTPUT_COLUMNS
    import price_edge_cagey_shortlist as v28
    from price_edge_cagey_shortlist import REFERENCES  # superset of v27's (adds c-cagey)
    if summary.get('selection_policy_version') == v28.POLICY:
        OUTPUT_COLUMNS = v28.OUTPUT_COLUMNS
    headers = {
        "kickoff_utc": "Kickoff (UTC)", "league": "League", "home_team": "Home", "away_team": "Away",
        "balanced": "Balanced", "low_total": "Low total", "high_draw": "High draw", "even_odds": "Even odds",
        "pinnacle_draw_probability": "Pinnacle draw probability", "pinnacle_over_2_5_probability": "Pinnacle P(over 2.5)",
        "handicap_line": "AH line", "handicap_side": "Side", "side_role": "Favourite/underdog",
        "market_to_bet": "Market to bet", "bookmaker": "Bookmaker", "offered_decimal_odds": "Price",
        "fair_odds": "Fair odds", "reference_type": "Reference", "edge": "Edge",
        "minimum_odds": "Minimum odds still worth taking", "pinnacle_no_loss_probability": "Pinnacle no-loss probability",
        "offered_quote_age_minutes": "Offered quote age (min)", "pinnacle_quote_age_minutes": "Pinnacle quote age (min)",
        "model_vs_pinnacle_gap": "Model vs Pinnacle gap (info only)",
        "cagey_score": "Cagey score: P(2+ goal margin) (info only)", "cagey_fit": "Cagey fit",
        "fair_odds_uncorrected": "Fair (uncorrected)",
        "qualified_only_by_correction": "Qualified only because of correction",
        "corrected_cagey_score": "Corrected cagey score",
        "other_value_lines": "Other value lines", "value_market_group": "Market group"}
    per_market = summary.get('value_rule') == v28.VALUE_RULE_PER_MARKET
    GROUP_NAMES = {v28.GROUP_AH: 'Asian handicap', v28.GROUP_WIN: 'Match winner', v28.GROUP_DC: 'Double chance',
                   v28.GROUP_OVER_1_5: 'Over 1.5'}
    if per_market:
        # One pick per match AND market group: show the group beside the market.
        at = OUTPUT_COLUMNS.index('market_to_bet')
        OUTPUT_COLUMNS = [*OUTPUT_COLUMNS[:at], 'value_market_group', *OUTPUT_COLUMNS[at:]]
    readable = raw.reindex(columns=OUTPUT_COLUMNS).rename(columns=headers)
    if not readable.empty:
        for column in ("Pinnacle draw probability", "Pinnacle P(over 2.5)", "Pinnacle no-loss probability",
                       "Corrected cagey score"):
            if column not in readable:
                continue
            readable[column] = readable[column].map(pct)
        readable["Edge"] = readable["Edge"].map(signed_pct)
        readable["Model vs Pinnacle gap (info only)"] = readable["Model vs Pinnacle gap (info only)"].map(signed_pct)
        readable["Cagey score: P(2+ goal margin) (info only)"] = readable["Cagey score: P(2+ goal margin) (info only)"].map(pct)
        for column in ("Price", "Fair odds", "Minimum odds still worth taking", "Fair (uncorrected)"):
            if column not in readable:
                continue
            readable[column] = readable[column].map(decimal)
        for column in ("Offered quote age (min)", "Pinnacle quote age (min)"):
            readable[column] = readable[column].map(lambda v: decimal(v, 0))
        # Over 1.5 is not a handicap: no AH line.
        readable["AH line"] = raw["handicap_line"].map(lambda v: "" if pd.isna(v) else f"{float(v):+.2f}")
        if per_market:
            readable["Market group"] = raw["value_market_group"].map(lambda v: GROUP_NAMES.get(v, v))
        readable["Reference"] = raw["reference_type"].map(lambda v: f"{v}: {REFERENCES.get(v, v)}")
    profit_rule = summary.get('value_rule') in v28.PROFIT_RULES
    if profit_rule:
        from team_research import decode
        def form_text(value):
            parts = []
            for side, forms in decode(value).items():
                for venue, data in forms.items():
                    if data.get('matches'):
                        parts.append(f"{side} {venue}: {data['matches']} matches {data.get('results', '')}; "
                                     f"GF {data['goals_for']:.2f}, GA {data['goals_against']:.2f}"
                                     + (f"; xG {data['xg_for']:.2f}, xGA {data['xg_against']:.2f}"
                                        if 'xg_for' in data else ''))
            return '; '.join(parts) or 'Recent form unavailable'
        def details_text(value):
            data = decode(value)
            parts = [n['headline'] + ' (' + n['url'] + ')' for n in data.get('news', [])]
            if data.get('weather'):
                weather = data['weather']
                if weather.get('hours'):
                    units = weather.get('units', {})
                    fields = [('temperature_2m', 'temperature'), ('wind_speed_10m', 'wind'),
                              ('wind_gusts_10m', 'gusts'), ('precipitation', 'precipitation')]
                    values = [label + ' ' + str(weather[key]) + ' ' + str(units.get(key, 'unit unknown'))
                              for key, label in fields if weather.get(key) is not None]
                    parts.append('Weather ' + str(weather.get('time')) + ': ' + ', '.join(values)
                                 + '; ' + str(weather.get('location_precision'))
                                 + ('; incomplete match window' if not weather.get('complete_match_window') else '')
                                 + '; roof/pitch exposure unverified; context only')
                else:
                    parts.append('Kickoff weather: ' + str(weather))
            for side, rest in data.get('rest_and_travel', {}).items():
                parts.append(f"{side}: {rest['days_between_kickoffs']:.1f} days between scheduled kickoffs")
            for category in ('availability', 'lineups'):
                if data.get(category):
                    groups = data[category]
                    if isinstance(groups, list) and all(isinstance(g, dict) and 'players' in g for g in groups):
                        for group in groups:
                            people = [p['player'] for p in group['players']
                                      if category == 'availability' or p.get('starter')]
                            parts.append(category + ' ' + str(group.get('team')) + ': '
                                         + (', '.join(people) if people else 'starters unavailable')
                                         + '; ' + str(group.get('status') or 'provider report; not independently confirmed')
                                         + ('; formation ' + str(group['formation']) if group.get('formation') else ''))
                    else:
                        parts.append(category + ': provider report available; confirmation status unverified (see source)')
            for link in data.get('review_links', []):
                parts.append(str(link.get('label')) + ': ' + str(link.get('url')) + ' [reference only]')
            return '; '.join(parts) or 'No additional verified context'
    if profit_rule:
        readable = pd.DataFrame({
            'Kickoff (UTC)': raw.kickoff_utc, 'League': raw.league, 'Home': raw.home_team, 'Away': raw.away_team,
            'Market to bet': raw.market_to_bet, 'Market group': raw.value_market_group.map(GROUP_NAMES),
            'Bookmaker': raw.bookmaker, 'Price': raw.offered_decimal_odds.map(decimal),
            'Chance of positive return': raw.profit_probability.map(pct),
            'Expected return after cost': raw.profit_expected_return.map(signed_pct),
            'Price assessment': raw.profit_price_flag, 'Model fair odds after cost': raw.profit_model_fair_odds.map(decimal),
            'Model price edge': raw.profit_model_edge.map(signed_pct),
            'Probability basis': raw.research_probability_basis,
            'Coverage': raw.research_coverage.map(lambda v: '; '.join(decode(v))), 'Coverage warnings': raw.research_warnings,
            'Recent form and venue splits': raw.research_summary.map(form_text),
            'Research details': raw.research_details.map(details_text),
            'Research sources': raw.research_sources.map(lambda v: '; '.join(
                f"{r.get('url')} [{r.get('status')}, {r.get('observed_at_utc')}]"
                for r in (json.loads(v) if isinstance(v, str) and v else []))),
            'Offered quote age (min)': raw.offered_quote_age_minutes.map(lambda v: decimal(v, 0)),
        })
        from profit_shortlist import NO_LOSS_RULES
        if summary.get('value_rule') in NO_LOSS_RULES:
            # No-loss first (docs/plan.md Phase 12): the ranking figure leads; identifiers and eligibility follow.
            # The comparable schema already shows chance of no loss, chance of positive return, expected return and
            # the five settlement probabilities (shortlist_schema.readable); they are added here only without it.
            first = pd.DataFrame({
                **({} if 'shortlist_schema_version' in raw else {
                    'Chance of no loss': raw.research_no_loss_probability.map(pct),
                    'Chance of positive return': raw.research_positive_return_probability.map(pct),
                    'Expected return after cost': raw.research_expected_return.map(signed_pct),
                    **{k.replace('_', ' ').title(): raw['research_p_' + k].map(pct)
                       for k in ('win', 'half_win', 'push', 'half_loss', 'loss')}}),
                'Expected value (payout per unit)': raw.research_expected_value.map(decimal)})
            readable = readable.drop(columns=[c for c in first if c in readable])
            last = pd.DataFrame({
                'Rule': raw.research_rule_version, 'Research version': raw.research_model_version,
                'Evaluated (UTC)': raw.research_evaluated_at_utc, 'Research data cutoff (UTC)': raw.research_data_cutoff_utc,
                'Research snapshot': raw.research_snapshot_id, 'Quote': raw.research_quote_id,
                'Odds provider': raw.research_quote_provenance, 'Eligibility': raw.research_eligibility_status,
                'Exclusion reasons': raw.research_exclusion_reasons})
            at = list(readable).index('Price') + 1
            readable = pd.concat([readable.iloc[:, :at], first, readable.iloc[:, at:], last], axis=1)
    if 'shortlist_schema_version' in raw:
        from shortlist_schema import readable as common_readable
        common = common_readable(raw, pct, decimal, signed_pct, GROUP_NAMES)
        readable = pd.concat([common, readable[[c for c in readable if c not in common]]], axis=1)
    readable.to_csv(output_dir / "conservative_bet_shortlist_readable.csv", index=False, encoding="utf-8-sig")
    rejected = summary.get("rejection_counts") or {}
    lines = [
        ("# Asian handicap and over 1.5 price edge vs Pinnacle (v28), per market group" if per_market else
         "# Asian handicap price edge vs Pinnacle (" + ("v28" if summary.get('selection_policy_version') == v28.POLICY else "v27") + ")"), "",
        f"**Generated (UTC):** {summary.get('generated_at_utc') or 'not recorded'}. **Picks:** {len(readable)} "
        f"({'one per match and market group' if per_market else 'one per match'}, no cap, safest first). "
        f"**Status:** {summary.get('status')}.",
        f"**Rule:** edge = price x Pinnacle fair win-share - 1, at least {pct(summary.get('min_edge'))} against Pinnacle "
        f"(a: same AH line, b: equivalent market) or {pct(summary.get('min_edge_derived'))} against the derived "
        "market-implied price (c: plus lines only). Odds above 3.00, prices above 1.15 x fair, quotes more than "
        "10 minutes apart and Pinnacle overrounds outside [1.00, 1.10] are rejected.",
        *([f"**Market groups (per-market rule):** each match can list one Asian handicap pick (AH lines and draw no "
           f"bet), one match-winner pick (home or away win = AH -0.5), one double-chance pick (1X / X2 = AH +0.5) and "
           f"one over 1.5 pick. Every group qualifies at a {pct(v28.GROUP_MIN_EDGE, 0)} edge, whether fair comes from "
           f"Pinnacle or the market-implied fit; over 1.5 is priced only against Pinnacle's own over/under 1.5 (no "
           f"Pinnacle quote, no pick). Picks this run: "
           + ', '.join(f"{GROUP_NAMES.get(k, k)} {v}" for k, v in (summary.get('value_market_group_counts') or {}).items())
           + "."] if per_market else []),
        "**Tags** (balanced, low total, high draw, even odds) are tracked hypotheses only; they never change a pick.",
        "**Model vs Pinnacle gap** is information only; the model does not select picks.", "",
        "> A price edge is not a guaranteed profit. Grade it by closing line value against the Pinnacle close.", "",
        "## Picks", "",
        markdown_table(list(readable.columns), readable.astype(str).values.tolist()) if not readable.empty
        else "No pick this run: no candidate cleared the price-edge rule.", "",
        "## Rejections by reason", "",
        markdown_table(["Reason", "Candidates"], [[k, v] for k, v in rejected.items()]) if rejected else "None.", "",
        f"Tagged candidates: {summary.get('tagged_candidates')}.",
    ]
    if profit_rule:
        lines = ['# Main shortlist: team research and chance of positive return', '',
                 f"Generated (UTC): {summary.get('generated_at_utc')}. Picks: {len(readable)}.", '',
                 'One pick per fixture and market group. Highest probability of a positive net return first; '
                 'expected return then offered odds break ties. Pushes are not wins. No minimum edge or forced quota.', '',
                 'Recent ten-match form is weighted newest first, with home/away splits and supplied xG. '
                 'Form is shrunk toward the fitted team goal rates with a ten-match prior. '
                 'Qualitative news is evidence for review, without unvalidated probability adjustments. '
                 'Missing research stays visible and does not exclude a match. Model probabilities are unvalidated estimates.', '',
                 markdown_table(list(readable.columns), readable.astype(str).values.tolist()) if len(readable)
                 else 'No candidate had a usable offered quote and team goal distribution.', '',
                 '## Rejections by reason', '',
                 markdown_table(['Reason', 'Candidates'], [[k, v] for k, v in rejected.items()]) if rejected else 'None.']
    if summary.get('cagey_correction_enabled') and not profit_rule:
        lines[5:5] = [f"**Cagey correction (v28):** derived plus lines (+1 or more) are priced from the cagey-corrected "
                      f"matrix (c-cagey). Picks that qualified only because of the correction: "
                      f"{summary.get('correction_only_value_picks', 0)}."]
    tier = summary.get('cagey_tier') or {}
    tier_path = Path(input_dir) / v28.TIER_FILE if input_dir is not None else None
    if tier.get('enabled') and tier_path is not None and tier_path.exists():
        try:
            tier_raw = pd.read_csv(tier_path, low_memory=False)
        except pd.errors.EmptyDataError:
            tier_raw = pd.DataFrame()
        tier_headers = {**headers, "corrected_no_loss_probability": "Corrected no-loss probability",
                        "corrected_fair_odds": "Corrected fair odds", "corrected_expected_profit": "Expected profit",
                        "pinnacle_fair_odds": "Pinnacle fair odds (if quoted)", "in_value_tier": "Also in value tier",
                        "corrected_p_win": "Full win", "corrected_p_half_win": "Half win", "corrected_p_push": "Push",
                        "corrected_p_half_loss": "Half loss", "corrected_p_loss": "Full loss",
                        "corrected_p_profit": "Profit probability",
                        "uncorrected_matrix_fair_odds": "Uncorrected fair odds",
                        "price_flag": "Price vs fair (value / below fair)"}
        narrow_rule = tier.get('rule_version') == v28.TIER_RULE_NARROW
        tier_columns = v28.tier_output_columns(v28.TIER_RULE_NARROW if narrow_rule else v28.TIER_RULE_VALUE)
        tier_readable = tier_raw.reindex(columns=tier_columns).rename(columns=tier_headers)
        # Narrow-margin columns (information only; never change a tier decision), after the corrected cagey score.
        import narrow_margin_report
        narrow = narrow_margin_report.for_fixtures(tier_raw, input_dir).rename(
            columns=narrow_margin_report.SHORTLIST_COLUMNS)
        at = (list(tier_readable.columns).index("Corrected cagey score") + 1
              if "Corrected cagey score" in tier_readable.columns else len(tier_readable.columns))
        for offset, column in enumerate(narrow.columns):
            tier_readable.insert(at + offset, column, narrow[column].to_numpy() if len(narrow) else [])
        if not tier_readable.empty:
            for column in narrow.columns[:-1]:
                tier_readable[column] = tier_readable[column].map(pct)
            tier_readable[narrow.columns[-1]] = tier_readable[narrow.columns[-1]].map(
                lambda v: '—' if pd.isna(v) else ('yes' if bool(v) else 'no'))
            for column in ("Corrected no-loss probability", "Corrected cagey score", "Full win", "Half win", "Push",
                           "Half loss", "Full loss", "Profit probability"):
                tier_readable[column] = tier_readable[column].map(pct)
            tier_readable["Expected profit"] = tier_readable["Expected profit"].map(signed_pct)
            for column in ("Price", "Corrected fair odds", "Uncorrected fair odds", "Pinnacle fair odds (if quoted)"):
                tier_readable[column] = tier_readable[column].map(decimal)
        expanded_rule = tier.get('rule_version') in v28.EXPANDED_RULES
        if expanded_rule:
            from shortlist_schema import readable as common_readable
            tier_readable = common_readable(tier_raw, pct, decimal, signed_pct, GROUP_NAMES)
            tier_readable['Also in value tier'] = tier_raw.in_value_tier.map(
                lambda v: 'yes' if str(v) == 'True' else 'no')
        tier_readable.to_csv(output_dir / "cagey_tier_shortlist_readable.csv", index=False, encoding="utf-8-sig")
        if tier.get('rule_version') in v28.TIER_MARKET_BASIS_RULES:
            horizon = summary.get('shortlist_lookahead_hours', 48)
            from cagey_tier_v3 import odds_floor, odds_ceiling
            window = (f'Odds above {odds_floor(tier["rule_version"]):.2f} up to {odds_ceiling(tier["rule_version"]):.2f}. '
                      if tier.get('rule_version') in (v28.TIER_RULE_MARKET_BASIS_120, v28.TIER_RULE_MARKET_BASIS_150)
                      else '')
            rule_text = (f'Kickoff 20 minutes–{horizon:g} hours. {window}'
                         'No narrow gate; rank no-loss, expected return, then odds. Over 1.5 uses the uncorrected '
                         'Pinnacle grid consistently for selection, EV and stakes; other markets use the corrected grid. '
                         'Binary price checks use independent Pinnacle fair prices, or are visibly unavailable. '
                         'Corrected totals/draw deltas are comparison information, not separately validated improvements.')
        elif tier.get('rule_version') == v28.TIER_RULE_NO_GATE:
            rule_text = ('No general P(narrow) gate. Corrected chance of no loss selects each market; 67% narrow '
                         'is market-specific supporting information, not a probability boost or ranking bonus. '
                         '20 minutes–48 hours; odds >1.15 and <=2.00; one per fixture/market group; '
                         'no EV/no-loss floor or cap. Corrected-grid bounds include execution costs and do not '
                         'apply to the value list’s research probabilities. Weather does not affect selection.')
        elif expanded_rule:
            rule_text = ('P(narrow: draw or 1-goal win) >= 67%; 20 minutes–48 hours; real quoted home/away win, '
                         'DC 1X/X2/12, AH and Over 1.5; odds >1.15 and <=2.00. One pick per fixture/market group, '
                         'ranked by corrected chance of no loss, then expected return, then odds. Negative EV is flagged; '
                         'no minimum no-loss probability or list cap. All probabilities use the Pinnacle grid with corrected '
                         'margin masses; weather does not change selection.')
        elif narrow_rule:
            rule_text = (f"Every match with P(narrow: draw or 1-goal win) >= {pct(tier.get('min_p_narrow'), 0)} in the "
                         "20-minute to 48-hour window, with its safest AH +1 to +2.25 line at Pinnacle or 1xBet after "
                         "the data-quality checks; one per match, safest first. **Price vs fair** says whether the "
                         "price gives expected profit >= 0 after stake cost under the corrected matrix (value) or "
                         f"not (below fair). This run: {tier.get('n_shortlisted', 0)} matches, "
                         f"{tier.get('value_picks', 0)} value, {tier.get('below_fair_picks', 0)} below fair.")
        else:
            rule_text = (f"Cagiest 20% of this run's fixtures by corrected cagey score (cutoff {tier.get('cutoff_used')}, "
                         f"run 20th percentile {tier.get('cutoff_run_p20')}, training cap "
                         f"{tier.get('cutoff_training_p20')}); AH +1 to +2.25 at Pinnacle or 1xBet with expected "
                         "profit >= 0 and no-loss >= 85% under the corrected matrix; one per match, safest first.")
        lines += ["", "## Cagey tier (separate list, never merged with the picks above)", "", rule_text, "",
                  markdown_table(list(tier_readable.columns), tier_readable.astype(str).values.tolist())
                  if not tier_readable.empty else "No cagey-tier pick this run."]
    lines += master_section(summary, input_dir, output_dir)
    stale = stale_banner(summary)
    if stale:  # right under the title
        lines[1:1] = stale
    (output_dir / "conservative_bet_shortlist_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(readable)


MASTER_READABLE = "master_shortlist_readable.csv"


def stale_banner(summary: dict) -> list:
    """The run's stale research-fit warning (model_activity.stale_warning) as report lines, or nothing."""
    text = (summary.get('stale_fit_warning') or {}).get('text')
    return ['', f'> **⚠️ {text}**'] if text else []


def master_section(summary: dict, input_dir: Optional[Path], output_dir: Path) -> list:
    """master_shortlist_readable.csv and its report section, when the run recorded a master shortlist, with the run's
    release incident (new master failed and old master published, or comparison baseline missing) under its heading."""
    import master_shortlist
    lines = _master_section(summary, input_dir, output_dir)
    heading = next((i for i, line in enumerate(lines) if line.startswith('## ')), None)
    if heading is not None and stale_banner(summary):  # the master's own heading carries it too
        lines = [*lines[:heading + 1], *stale_banner(summary), *lines[heading + 1:]]
    incident = summary.get(master_shortlist.RELEASE_STATUS_KEY) or {}
    if not incident.get('status'):
        return lines
    banner = ['', f"**{incident['status']}** in this run ({incident.get('error') or 'error not recorded'}). "
                  f"{incident.get('note') or ''}".rstrip()]
    heading = next((i for i, line in enumerate(lines) if line.startswith('## ')), None)
    return banner if heading is None else [*lines[:heading + 1], *banner, *lines[heading + 1:]]


def _master_section(summary: dict, input_dir: Optional[Path], output_dir: Path) -> list:
    import master_shortlist
    info = summary.get('master_shortlist')
    path = Path(input_dir) / master_shortlist.FILE if input_dir is not None else None
    if info is None or path is None or not path.exists():
        return []
    if master_shortlist.is_previous_live(info):
        return previous_master_section(info, path, output_dir)
    if master_shortlist.strong_rule(info.get('version')) is not None:
        return strong_master_section(info, path, summary, output_dir)
    if info.get('version') == master_shortlist.VERSION_NEW_LIVE:
        return new_master_section(info, path, summary, output_dir)
    try:
        raw = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame(columns=master_shortlist.COLUMNS)
    from price_edge_cagey_shortlist import REFERENCES
    groups = {'asian_handicap': 'Asian handicap', 'match_winner': 'Match winner', 'double_chance': 'Double chance',
              'over_1_5': 'Over 1.5'}
    readable = pd.DataFrame({
        "Rank": raw.master_rank, "Kickoff (UTC)": raw.kickoff_utc, "League": raw.league, "Home": raw.home_team,
        "Away": raw.away_team, "Market to bet": raw.market_to_bet,
        "Market group": raw.value_market_group.map(lambda v: groups.get(v, '' if pd.isna(v) else v)),
        "Bookmaker": raw.bookmaker, "Price": raw.offered_decimal_odds.map(decimal),
        "Fair odds": raw.fair_odds.map(decimal), "Edge": raw.edge.map(signed_pct),
        "Value price from (1% edge)": raw.minimum_odds_master.map(decimal),
        "No-loss probability": raw.master_no_loss_probability.map(pct),
        # master-10-v2: which distribution the no-loss probability (the ranking safety) comes from.
        "No-loss basis": raw.master_probability_basis if "master_probability_basis" in raw
        else pd.Series("", index=raw.index),
        "Price flag (value / below value threshold)": raw.master_price_flag,
        "Reference": raw.reference_type.map(lambda v: '' if pd.isna(v) else f"{v}: {REFERENCES.get(v, v)}"),
        "P(narrow: draw or 1-goal win)": raw.p_narrow.map(pct),
        "On value shortlist": raw.in_value_shortlist.map(lambda v: 'yes' if str(v) == 'True' else 'no'),
        "On cagey tier": raw.in_cagey_tier.map(lambda v: 'yes' if str(v) == 'True' else 'no'),
    })
    if info.get('version') in master_shortlist.MARKET_VERSIONS:
        readable = readable.drop(columns=['Value price from (1% edge)', 'Price flag (value / below value threshold)'])
        readable['Nomination price assessment'] = raw.master_price_flag
        readable['Lowest comparison no-loss (diagnostic only)'] = raw.master_consensus_no_loss.map(pct)
        readable['Lowest comparison profit (diagnostic only)'] = raw.master_consensus_profit.map(pct)
        readable['Lowest comparison EV (diagnostic only)'] = raw.master_consensus_ev.map(signed_pct)
        readable['Available comparison scenarios'] = raw.master_consensus_sources
        readable['Nomination reason'] = raw.master_nomination_reason
        readable['Offered quote age (minutes)'] = raw.master_offer_age_minutes.map(decimal)
        readable['Market reference age (minutes)'] = raw.master_reference_age_minutes.map(decimal)
        readable['Re-check price before betting'] = raw.master_price_recheck_required
        readable['Quote freshness status'] = raw.master_freshness_status
        readable['Minimum price for 2% net EV'] = raw.minimum_odds_master.map(decimal)
        readable['Chance of positive return'] = raw.master_profit_probability.map(pct)
        readable['Expected return after cost'] = raw.master_expected_return.map(signed_pct)
        readable['Push probability (before costs)'] = raw.master_push_probability.map(pct)
        readable['Half-loss probability'] = raw.master_half_loss_probability.map(pct)
        readable['Full-loss probability'] = raw.master_full_loss_probability.map(pct)
        readable['Research profit probability (unvalidated)'] = raw.master_research_profit_probability.map(pct)
        readable['Corrected profit probability (unvalidated)'] = raw.master_corrected_profit_probability.map(pct)
        readable['Model disagreement'] = raw.master_model_gap.map(pct)
        readable['Coverage and uncertainty'] = raw.master_coverage_warning
        readable['Validation status'] = raw.master_validation_status
        readable['Suggested stake'] = raw.master_suggested_stake
        readable['Pinnacle reference time (UTC)'] = raw.master_reference_utc
        if info.get('version') in (master_shortlist.VERSION_AH, master_shortlist.VERSION_NO_TOTALS, master_shortlist.VERSION_CONTEXT):
            readable['Original nominated market'] = raw.master_original_market
            readable['Original nominated bookmaker'] = raw.master_original_bookmaker
            readable['Original nominated price'] = raw.master_original_odds.map(decimal)
            readable['AH replacement status'] = raw.master_replacement_status
            readable['AH replacement reason'] = raw.master_replacement_reason
            readable['Actual offered market type'] = raw.master_offer_source_market
        if info.get('version') in master_shortlist.CONTEXT_VERSIONS:
            for label, column in {
                'Context review status': 'master_context_status',
                'Research observed at (UTC)': 'master_context_observed_utc',
                'Evidence coverage': 'master_context_coverage', 'Missing evidence': 'master_context_missing',
                'Training data review': 'master_training_summary', 'Form and xG review': 'master_form_summary',
                'Match-window weather': 'master_weather_summary', 'Team news and lineups': 'master_team_news_summary',
                'Rest and travel': 'master_schedule_summary', 'Research sources': 'master_research_sources',
                'H2H, tactics and motivation': 'master_other_context',
            }.items():
                readable[label] = raw[column]
        readable.to_csv(output_dir / MASTER_READABLE, index=False, encoding="utf-8-sig")
        return ["", f"## Master shortlist ({info.get('target_size', 10)} profit-first nominations when available)", "",
                ("One market per match; DC 1X/X2 nominations use actual Pinnacle AH +0.5 quotes, DC 12 is excluded. "
                 if info.get('version') in (master_shortlist.VERSION_AH, master_shortlist.VERSION_NO_TOTALS, master_shortlist.VERSION_CONTEXT) else
                 "One market per match from the union of the value and cagey shortlists. ") +
                ("Over 1.5 is excluded. " if info.get('version') in (master_shortlist.VERSION_NO_TOTALS, master_shortlist.VERSION_CONTEXT) else "") +
                ("Eligible markets are Pinnacle Asian Handicap, home or away win, and native Double Chance 1X or X2. "
                 if info.get('version') == master_shortlist.VERSION_PINNACLE_MARKETS else "") +
                (info.get('context_influence', '') + " " if info.get('version') in master_shortlist.CONTEXT_VERSIONS else "") +
                "Fresh market references and valid execution evidence are required. There is no minimum EV or probability gate. "
                "Ranked by Pinnacle-referenced profit probability, market net EV, no-loss probability and odds. Refunds are not wins. "
                "Negative-EV nominations remain visible and flagged; they are not proven value bets. This selection rule is unvalidated; suggested stakes are zero. "
                "Model comparisons do not affect ranking or reward missing data. Quotes up to 15 minutes old are allowed with ages and re-check warnings; all prices must be re-checked before betting. "
                f"This run: {len(raw)} nominations; target shortfall {info.get('shortfall', 0)}; "
                f"{info.get('negative_ev_bets', 0)} negative market EV. Review master_shortlist_audit.csv for exclusions.", "",
                markdown_table(list(readable.columns), readable.astype(str).values.tolist())
                if not readable.empty else "No shortlisted offer passed the market-reference and execution checks."]
    readable.to_csv(output_dir / MASTER_READABLE, index=False, encoding="utf-8-sig")
    return ["", "## Master shortlist (the 10 best bets this run)", "",
            f"One bet per match from every evaluated bet that passed the data checks. Value bets (edge >= "
            f"{pct(info.get('min_edge_for_value'), 0)} against fair) come first, safest first; bets below the value threshold (edge under "
            f"{pct(info.get('min_edge_for_value'), 0)}, which may still be slightly above fair) fill the list up to "
            f"{info.get('size')}, closest to fair price first. Fewer than {info.get('size')} only when "
            f"fewer matches qualify. This run: {info.get('n_bets')} bets, {info.get('value_bets')} value, "
            f"{info.get('below_threshold_bets')} below value threshold. Information for your own decision, not a recommendation to bet.",
            "", markdown_table(list(readable.columns), readable.astype(str).values.tolist())
            if not readable.empty else "No bet passed the data checks this run."]


def previous_master_section(info: dict, path: Path, output_dir: Path) -> list:
    """The live master since 28 Nov 2026 (live "previous": rule master-new-fill-rule-v4, the only master list, no
    shadow): its ranked picks in master_readable.COLUMNS (the readable CSV and the workbook's master tab use the same
    columns), then the "For inspection" section with the full detail of each disputed pick."""
    import master_readable
    import master_reconciliation as mr
    try:
        raw = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame(columns=mr.COLUMNS)
    picks = master_readable.ranked(raw)
    readable = master_readable.frame(raw)
    readable.to_csv(output_dir / MASTER_READABLE, index=False, encoding="utf-8-sig")
    tiers = info.get('picks_by_tier') or {}
    target = info.get('target_fixtures', 15)
    execution = info.get('odds_window') or mr.load_config()['execution']  # the run's recorded window (20 Dec 2026)
    short = f" Short of the {target}-match target: {info['short_reason']}." if info.get('short_reason') else ''
    floor = (info.get('fill_floor') or {}).get('min_market_no_loss')  # the run's fill floor (22 Dec 2026), if any
    fill = ("Step 2 (fill): if fewer than 15 matches are safe, each remaining match's "
            "best offer with no-loss chance at least 50%, ranked by chance of profit. Step 3 (risky fill, labelled): "
            "only if still short. " if floor is None else
            f"No place is filled below {floor:.0%} market no-loss, so a short list stays short. ")
    return ["", f"## Master shortlist (previous master, the only master list since 28 Nov 2026; target {target} "
                "matches)", "",
            "One bet per match, only from the value shortlist's and the cagey tier's nominations, Pinnacle prices only "
            f"(odds above {execution['min_odds_exclusive']:.2f} up to {execution['max_odds_inclusive']:.2f}; native "
            "AH, home or away win, double chance 1X or X2), quotes at most 15 minutes old. Step 1 (safe): market "
            "no-loss chance at least 75% (cagey tier, or Pinnacle's margin-free chance where the cagey score is "
            f"missing), ranked by that chance. {fill}"
            "The research view only labels and flags; it never removes or reorders a bet. Back "
            "live by Paul's decision of 28 Nov 2026 as the only master list; no shadow list runs. Information for "
            "your own decision, not a recommendation to bet. "
            f"This run: {info.get('ranked_fixtures', len(readable))} matches (safe {tiers.get('safe', 0)}, fill "
            f"{tiers.get('fill', 0)}, risky fill {tiers.get('risky fill', 0)}).{short}", "",
            markdown_table(list(readable.columns), readable.astype(str).values.tolist())
            if not readable.empty else "No nominated offer passed the master's execution and timing checks this run.",
            *inspection_lines(picks, info)]


def new_master_section(info: dict, path: Path, summary: dict, output_dir: Path) -> list:
    """The live master since the release of 14 Nov 2026 (rule master-new-fill-rule-v4): its ranked picks only
    (the raw file lists every nominated offer), readable CSV (the workbook's master tab) and report section."""
    import master_reconciliation as mr
    try:
        raw = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame(columns=mr.COLUMNS)
    picks = raw.loc[raw.new_master_decision.eq('SHORTLISTED')].copy()
    picks = picks.assign(_rank=pd.to_numeric(picks.new_master_rank, errors='coerce')).sort_values('_rank', kind='stable')
    yes = lambda v: 'yes' if str(v) == 'True' else 'no'
    text = lambda v: '' if pd.isna(v) else v
    readable = pd.DataFrame({
        "Rank": picks.new_master_rank, "Tier (safe / fill / risky fill)": picks.new_master_tier.map(text),
        "Kickoff (UTC)": picks.kickoff_utc, "League": picks.league, "Home": picks.home_team, "Away": picks.away_team,
        "Market to bet": picks.market_to_bet, "Bookmaker": picks.bookmaker,
        "Price": picks.offered_decimal_odds.map(decimal),
        "Ranking no-loss probability": picks.ranking_no_loss_probability.map(pct),
        "Ranking profit probability": picks.ranking_profit_probability.map(pct),
        "Probability source": picks.probability_source.map(text),
        "Cagey no-loss probability": picks.cagey_no_loss_probability.map(pct),
        "Pinnacle no-loss probability": picks.pinnacle_no_loss_probability.map(pct),
        "Research no-loss probability": picks.research_no_loss_probability.map(pct),
        "Research gap (points)": picks.gap_points.map(lambda v: '' if pd.isna(v) else f"{float(v):+.1f}"),
        "Research expected return": picks.research_expected_return.map(signed_pct),
        "Market price (fair / below fair)": picks.market_price.map(text),
        "Labels": picks.new_master_labels.map(text),
        "Offered quote (UTC)": picks.offered_last_update_utc.map(text),
        "On value shortlist": picks.in_value_shortlist.map(yes), "On cagey tier": picks.in_cagey_tier.map(yes),
        "In old master (shadow)": picks.in_old_master.map(yes),
        # "research strongly disagrees" picks only (master_inspection): what the disagreement is about
        **{label: (picks[column].map(text) if column in picks else '') for column, label in INSPECTION_LABELS},
    })
    readable.to_csv(output_dir / MASTER_READABLE, index=False, encoding="utf-8-sig")
    tiers = info.get('picks_by_tier') or {}
    old = summary.get('master_shortlist_old') or {}
    target = info.get('target_fixtures', 15)
    short = f" Short of the {target}-match target: {info['short_reason']}." if info.get('short_reason') else ''
    return ["", f"## Master shortlist (new master rule, live since 14 Nov 2026; target {target} matches)", "",
            "One bet per match, only from the value shortlist's and the cagey tier's nominations, Pinnacle prices only "
            "(odds above 1.15 up to 2.00; native AH, home or away win, double chance 1X or X2), quotes at most 15 "
            "minutes old. Step 1 (safe): market no-loss chance at least 75% (cagey tier, or Pinnacle's margin-free "
            "chance where the cagey score is missing), ranked by that chance. Step 2 (fill): if fewer than 15 matches "
            "are safe, each remaining match's best offer with no-loss chance at least 50%, ranked by chance of "
            "profit. Step 3 (risky fill, labelled): only if still short. The research view only labels and flags; it "
            "never removes or reorders a bet. Released by Paul on 14 Nov 2026 without waiting for the live comparison "
            "verdict; the old master runs in shadow (master_shortlist_old.csv) and is graded beside it, with a "
            "rollback rule in the weekly report. Information for your own decision, not a recommendation to bet. "
            f"This run: {info.get('ranked_fixtures', len(readable))} matches (safe {tiers.get('safe', 0)}, fill "
            f"{tiers.get('fill', 0)}, risky fill {tiers.get('risky fill', 0)}).{short} "
            f"Old master (shadow): {old.get('n_bets', 'no')} picks.", "",
            markdown_table(list(readable.columns), readable.astype(str).values.tolist())
            if not readable.empty else "No nominated offer passed the master's execution and timing checks this run.",
            *inspection_lines(picks, info)]


def strong_master_section(info: dict, path: Path, summary: dict, output_dir: Path) -> list:
    """The live master since the strong release of 23 Nov 2026 (rule master-strong-team-v1): its ranked picks only,
    readable CSV (the workbook's master tab) and report section, with the strong-team checks behind each pick."""
    import master_shortlist
    try:
        raw = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame(columns=master_shortlist.strong_live_columns(master_shortlist.strong_rule(info.get('version'))))
    picks = raw.loc[raw.new_master_decision.eq('SHORTLISTED')].copy()
    picks = picks.assign(_rank=pd.to_numeric(picks.new_master_rank, errors='coerce')).sort_values('_rank', kind='stable')
    yes = lambda v: 'yes' if str(v) == 'True' else 'no'
    text = lambda v: '' if pd.isna(v) else v
    groups = {'match_result': 'Match result', 'double_chance': 'Double chance', 'asian_handicap': 'Asian handicap'}
    weak = 'weak_link' in picks  # since master-strong-team-v5 (24 Nov 2026): flag only
    readable = pd.DataFrame({
        "Rank": picks.new_master_rank, "Tier (proven / not proven)": picks.new_master_tier.map(text),
        **({"Weak link": picks.weak_link.map(text), "Weak-link reasons": picks.weak_link_reasons.map(text)}
           if weak else {}),
        "Market group": picks.strong_market_group.map(lambda v: groups.get(v, text(v))),
        "Kickoff (UTC)": picks.kickoff_utc, "League": picks.league, "Home": picks.home_team, "Away": picks.away_team,
        "Market to bet": picks.market_to_bet, "Bookmaker": picks.bookmaker,
        "Price": picks.offered_decimal_odds.map(decimal),
        "Cagey chance of winning (profit)": picks.ranking_profit_probability.map(pct),
        "Cagey no-loss probability": picks.ranking_no_loss_probability.map(pct),
        "Research no-loss probability": picks.research_no_loss_probability.map(pct),
        "Backed team Elo expected score": picks.strong_elo_expectancy.map(pct),
        "Record on this bet (last 10)": picks.strong_record_reason.map(text),
        "Research expected margin after the line": picks.strong_research_margin.map(
            lambda v: '' if pd.isna(v) else f"{float(v):+.2f}"),
        "League trust": picks.strong_league_trust.map(text),
        "Labels": picks.strong_labels.map(text), "Checks failed": picks.strong_failed_checks.map(text),
        "Offered quote (UTC)": picks.offered_last_update_utc.map(text),
        "On value shortlist": picks.in_value_shortlist.map(yes), "On cagey tier": picks.in_cagey_tier.map(yes),
        "In today's master (shadow)": picks.in_old_master.map(yes),
        **{label: (picks[column].map(text) if column in picks else '') for column, label in INSPECTION_LABELS},
    })
    readable.to_csv(output_dir / MASTER_READABLE, index=False, encoding="utf-8-sig")
    strong = info.get('strong') or {}
    tiers, by_group = strong.get('picks_by_tier') or {}, strong.get('picks_by_market_group') or {}
    target = info.get('target_fixtures', 15)
    short = f" Short of the {target}-match target: {strong['short_reason']}." if strong.get('short_reason') else ''
    floor = (strong.get('execution') or {}).get('min_odds_exclusive', 1.15)
    return ["", f"## Master shortlist (strong-team master, live since 23 Nov 2026; target {target} matches)", "",
            *(weak_link_lines(picks) if weak else []),
            "At most 6 picks each in match result, double chance and Asian handicap, one bet per match, only from the "
            f"value shortlist's and the cagey tier's nominations, Pinnacle prices only (odds above {floor:.2f} up to 2.00), "
            "quotes at most 15 minutes old. Proven picks first: the cagey tier rates the bet safe (no-loss at least "
            "75%), the backed team is stronger by Elo, it has a strong record on this exact bet over its last 10 "
            "matches, and the research model's expected margin agrees; "
            + ("ranked by the backed team's Elo expected score, then its record on this exact bet, then the cagey "
               "chance of winning (league trust is a label only). " if strong.get('proven_order') else
               "ranked by league trust, then the cagey chance of winning. ")
            + "Today's fill rule completes the list, labelled 'not proven'. Released by Paul on 23 Nov 2026 "
            "as a deliberate exception (offline: no measurable difference from today's master); today's master runs "
            "in shadow (master_shortlist_new.csv) and is graded beside it, with a rollback rule in the weekly report. "
            + (f"Since 24 Nov 2026 every pick also needs the research model's no-loss chance at least "
               f"{strong['research_gate']['min_research_no_loss']:.0%} on the exact bet (no research view: not "
               f"eligible); this run it left out {strong['research_gate']['left_out_offers']} offers. "
               if strong.get('research_gate') else '')
            + "Information for your own decision, not a recommendation to bet. "
            f"This run: {info.get('ranked_fixtures', len(readable))} matches (proven {tiers.get('proven', 0)}, not "
            f"proven {sum(v for k, v in tiers.items() if k != 'proven')}; match result "
            f"{by_group.get('match_result', 0)}, double chance {by_group.get('double_chance', 0)}, Asian handicap "
            f"{by_group.get('asian_handicap', 0)}).{short}", "",
            markdown_table(list(readable.columns), readable.astype(str).values.tolist())
            if not readable.empty else "No nominated offer passed the master's execution and timing checks this run.",
            *inspection_lines(picks, info)]


def weak_link_lines(picks: pd.DataFrame) -> list:
    """The master report's weak links, first and whatever their rank (flag only: nothing is removed or reordered)."""
    flagged = picks.loc[picks.weak_link.astype(str).eq('yes')] if len(picks) else picks
    if not len(picks):
        return []
    head = (f"**Weak links: {len(flagged)} of {len(picks)} picks** (flag only: a weak link is never removed or "
            "reordered; reasons a-g in docs/plan.md Phase 4d).")
    if not len(flagged):
        return [head + ' None this run.', '']
    lines = [head, '']
    for r in flagged.to_dict('records'):
        rank = pd.to_numeric(pd.Series([r.get('new_master_rank')]), errors='coerce').iloc[0]
        reasons = [x for x in str(r.get('weak_link_reasons') or '').split('; ') if x and not x.startswith('note:')]
        lines.append(f"- Rank {'' if pd.isna(rank) else int(rank)}: {r.get('home_team')} v {r.get('away_team')}, "
                     f"{r.get('market_to_bet')} at {decimal(r.get('offered_decimal_odds'))}: " + '; '.join(reasons))
    return lines + ['']


INSPECTION_LABELS = (('inspection_summary', 'Inspection: research take'),
                     ('inspection_expected_goals', 'Inspection: expected goals'),
                     ('inspection_home_draw_away', 'Inspection: home / draw / away'),
                     ('inspection_likely_scores', 'Inspection: likely scores'),
                     ('inspection_no_loss', 'Inspection: no-loss chances'),
                     ('inspection_driver', 'Inspection: main driver'),
                     ('inspection_warnings', 'Inspection: warnings'),
                     ('inspection_history', 'Inspection: historical record'))


def inspection_lines(picks: pd.DataFrame, info: dict) -> list:
    """The "For inspection" section: each pick the research view strongly disputes, with what the dispute is about
    (the row's inspection columns). The flag never removes or reorders a bet."""
    flagged = picks.loc[picks.inspection_flag.astype(str).eq('True')] if 'inspection_flag' in picks else picks.iloc[:0]
    rule = (info.get('for_inspection') or {}).get('rule', '')
    lines = ["", "### For inspection (research strongly disagrees)", "", rule[:1].upper() + rule[1:] + '.' if rule
             else '']
    if flagged.empty:
        return [*lines, "", "No pick carries the flag this run."]
    for _, row in flagged.iterrows():
        lines += ["", f"**{row.new_master_rank:.0f}. {row.home_team} v {row.away_team}, {row.market_to_bet} at "
                      f"{float(row.offered_decimal_odds):.2f}**", ""]
        lines += [f"- {label.split(': ', 1)[1].capitalize()}: {row[column]}" for column, label in INSPECTION_LABELS
                  if column in row and not pd.isna(row[column])]
    return lines


def process_conservative_shortlist(
    input_dir: Path,
    output_dir: Path,
) -> Optional[int]:
    """Render the raw shortlist as an Excel-friendly CSV plus Markdown report.

    Only the pipeline may select markets. This function reads but never
    mutates the shortlist or its summary file.
    """
    # Only a run with the cagey tier enabled rewrites this; never leave an old tier's picks behind.
    (output_dir / "cagey_tier_shortlist_readable.csv").unlink(missing_ok=True)
    (output_dir / MASTER_READABLE).unlink(missing_ok=True)
    source = input_dir / "conservative_bet_shortlist.csv"
    if not source.exists():
        # Prevent an obsolete report from appearing current when input
        # has no shortlist, e.g. an older pipeline run.
        for filename in (
            "conservative_bet_shortlist_readable.csv",
            "conservative_bet_shortlist_report.md",
        ):
            (output_dir / filename).unlink(missing_ok=True)
        return None

    try:
        raw = pd.read_csv(source, low_memory=False)
    except pd.errors.EmptyDataError:
        raw = pd.DataFrame()

    summary = load_json_file(input_dir / "conservative_bet_summary.json")
    from price_edge_shortlist import OBJECTIVE as PRICE_EDGE_OBJECTIVE
    if summary.get('selection_objective') in (PRICE_EDGE_OBJECTIVE, 'TEAM_RESEARCH_PROFIT_PROBABILITY',
                                              'TEAM_RESEARCH_NO_LOSS_PROBABILITY'):
        return process_price_edge_shortlist(raw, summary, output_dir, input_dir)
    balanced = summary.get('selection_objective') == 'BALANCED_PROBABILITY_EV'
    per_market = summary.get('selection_objective') == 'PER_MARKET_PROBABILITY_WEIGHTED'
    win_first = per_market or summary.get('selection_objective') == 'MAXIMIZE_PROFITABLE_WIN_PROBABILITY'
    probability_first = balanced or win_first or summary.get('selection_objective') == 'PROBABILITY_FIRST'
    if "decision" in raw.columns:
        # Fail closed if a mistakenly supplied mixed decision file slips in.
        raw = raw.loc[
            raw["decision"].isin(["SHORTLISTED", "SHORTLISTED_PROVISIONAL"])
        ].copy()

    readable = readable_shortlist_frame(raw)
    if summary.get('min_adjusted_no_loss_probability') is not None:
        readable['Minimum adjusted no-loss chance'] = pct(summary['min_adjusted_no_loss_probability'])
    from asian_handicap import ALTERNATIVE_POLICIES
    show_alternatives = summary.get('selection_policy_version') in ALTERNATIVE_POLICIES
    if show_alternatives:
        readable = add_shortlist_alternatives(readable, raw, input_dir, summary)
    if probability_first:
        readable = readable.rename(columns={'Near-miss reasons': 'Selection warnings'})
    readable.to_csv(
        output_dir / "conservative_bet_shortlist_readable.csv",
        index=False,
        encoding="utf-8-sig",
    )

    count = len(readable)
    n_strict = int(summary.get("n_strict_qualified", count))
    n_provisional = int(summary.get("n_provisional_watchlist", 0))
    target = summary.get("target_distinct_matches", 10)
    status = summary.get("status") or ("CANDIDATES_FOUND" if count else "NO BET")
    span = to_float(summary.get("selected_kickoff_span_hours"))
    current_window = "shortlist_lookahead_hours" in summary
    window = summary.get("selected_matches_within_72_hours", summary.get("selected_matches_within_60_hours")) if current_window else summary.get("selected_matches_within_four_days")
    window_label = (f"Kickoffs within next {summary['shortlist_lookahead_hours']:g} hours of run" if current_window
                    else "Kickoffs within 4 days (96 hours)")
    window_text = (
        "Yes" if window is True else
        "No" if window is False else "Not available"
    )
    generated = summary.get("generated_at_utc") or "not recorded"

    refresh_note = summary.get("refresh_source", "")
    if summary.get("ucl_validation_available") is False:
        refresh_note += "; UCL historical validation missing: rerun the full six-league pipeline"

    ranking_notes = []
    if probability_first:
        ranking_notes = [
            "**Ranking:** highest reliability-adjusted probability across all usable markets; strict qualifications do not take priority.",
            "**Selection warnings:** EV and historical qualification failures are disclosed, not used to fill a smaller strict-only list.",
        ]
        if summary.get('shortfall_reason'):
            ranking_notes.append(f"**Shortfall:** {summary['shortfall_reason']}")
    if balanced:
        ranking_notes[0] = "**Ranking:** 50% adjusted-probability percentile + 50% adjusted-EV percentile across usable fixture-market candidates; no probability or EV cutoff."
        ranking_notes.append("Percentiles and the combined score are relative ranks, not win probabilities. The equal weights are a transparent policy choice, not a proven optimum.")
    if win_first:
        ranking_notes = [
            '**Ranking:** highest reliability-adjusted probability of a profitable outcome; one market per match, then the top twelve distinct matches within 48 hours. Adjusted EV breaks probability ties.',
            '**Win definition:** full and half wins count; full refunds and losses do not. Half wins pay less than full wins; EV retains the actual settlement amounts.',
            '**Value:** no fixed probability or EV cutoff. Negative adjusted EV is explicitly flagged; high winning probability does not imply a profitable price.',
            '**Availability:** only quoted Pinnacle and bet365 selections. Fewer than twelve are returned when usable quotes or validated evidence are insufficient.',
        ]
    if per_market:
        cap = summary.get('max_per_market_group')
        weights = summary.get('ranking_weights') or {}
        ranking_notes[0] = (f"**Ranking:** within each market group, {pct(weights.get('adjusted_probability_percentile'))} adjusted-probability percentile "
                            f"+ {pct(weights.get('adjusted_ev_percentile'))} adjusted-EV percentile; higher probability breaks ties; "
                            f"at most {cap} per group and {target} in total; one market per match. Fill as many slots as possible, then prefer higher scores. "
                            "All Asian handicap lines and sides form one group; Draw is excluded.")
        ranking_notes[3] = ('**Availability:** only quoted Pinnacle and bet365 selections. A slot stays empty only when no allocation of '
                            'eligible candidates can fill it; slots are never filled from another group.')
        ranking_notes.append('Percentiles and the combined score are relative ranks within a market group, not win probabilities.')
        negative = summary.get('negative_adjusted_ev_markets') or []
        ranking_notes.append(f"**Negative adjusted EV:** {len(negative)} of {count} selections"
                             + (": " + "; ".join(negative) + "." if negative else "."))
    if summary.get('unproven_edge_market_groups'):
        unproven = summary.get('unproven_edge_markets') or []
        ranking_notes.append(f"**UNPROVEN EDGE ({', '.join(summary['unproven_edge_market_groups'])}):** validated on "
                             "probability accuracy only; no historical corner or card odds exist, so profitability is untested. "
                             f"{len(unproven)} of {count} selections" + (": " + "; ".join(unproven) + "." if unproven else "."))

    lines = [
        f"# Up to {summary.get('max_per_market_group')} matches per market group (maximum {target})" if per_market else
        f"# Top {target} probability-and-EV-ranked matches" if balanced else f"# Top {target} probability-ranked matches" if probability_first else "# Conservative shortlisted matches and markets",
        "",
        refresh_note,
        f"**Candidates:** {count} of target {target} distinct matches.",
        f"**Strictly qualified:** {n_strict}. **Provisional watchlist:** {n_provisional}.",
        f"**Pipeline status:** {status}.",
        f"**Generated (UTC):** {generated}.",
        *ranking_notes,
        (
            f"**{window_label}:** "
            + window_text
            + (f" (span: {span:.1f} hours)." if span is not None else ".")
        ),
        "",
        "> WARNING: PROVISIONAL watchlist entries FAILED one or more strict "
        "historical/EV rules; they are for research only, NOT qualified bets. "
        "Even STRICT candidates are not guaranteed outcomes or proven "
        "profitable selections. The shortlist is not an accumulator recommendation.",
        "",
        "## Shortlisted market for each match",
        "",
    ]
    from asian_handicap import POLICIES as AH_POLICIES
    asian = summary.get('selection_policy_version') in AH_POLICIES
    if asian and not win_first:
        if summary.get('min_adjusted_no_loss_probability') is not None:
            lines += ['**Common safety cutoff:** adjusted probability of avoiding any loss >= '+pct(summary['min_adjusted_no_loss_probability'])+' for every market. Zero risk tolerance: the lowest conservative estimated loss risk wins; EV breaks equal-risk ties. Refunds count as avoiding loss; half-losses do not. This cutoff is a policy setting, not a guarantee.', '']
        if summary.get('loss_risk_tolerance') is not None:
            lines += ['**Shortlist policy:** require adjusted estimated EV >= '+pct(summary.get('min_estimated_ev'))+' and unblended EV >= 0. For each match, admit candidates within '+pct(summary.get('loss_risk_tolerance'))+' of its lowest eligible estimated loss risk; rank highest adjusted EV, unblended EV, then full-refund probability. The risk tolerance is a provisional policy setting, not empirically tuned.',
                      '**Probability meaning:** Asian model chance includes refunds. Half-losses lose money. Estimates do not guarantee outcomes. Pinnacle/bet365 take priority, with 1xBet as an exact-line fallback.', '']
        else:
            lines += ['**Asian handicap policy:** archived loss-first rules rank loss risk, refund probability, then EV. v17 requires positive adjusted EV; v18 permits negative EV.',
                      '**Probability meaning:** Asian model chance includes refunds. Estimates do not guarantee outcomes.', '']
    if count:
        headers = [
            "Match", "Shortlisted market", "Qualification", "Kickoff (UTC)",
            "Model chance", "Reliability-adjusted chance",
            "Bookmaker", "Quoted decimal odds", "Conservative estimated EV",
            "Selection warnings" if probability_first else "Near-miss reasons",
        ]
        if asian:
            headers = [*headers, 'Unblended estimated EV', 'Any loss chance', 'Conservative loss estimate', 'Full refund chance', 'Probability meaning']
        if win_first:
            headers += ['Full win chance', 'Half win chance', 'Value warning', 'Quote checked (UTC)']
        if balanced:
            headers = ['Combined ranking score', *headers]
        if per_market:
            headers = ['Market group', 'Combined ranking score', *headers]
        lines.append(markdown_table(
            headers,
            [[r[c] for c in headers] for _, r in readable.iterrows()],
        ))
    else:
        lines.append("_No qualifying matches were shortlisted. No bet is a valid outcome._")
    if per_market:
        lines += ['', '## Shortfall by market group', '',
                  markdown_table(['Market group', 'Eligible matches', 'Selected', 'Empty slots'],
                                 [[group, str(v['eligible_fixtures']), str(v['selected']), str(v['shortfall'])]
                                  for group, v in (summary.get('group_shortfall') or {}).items()])]

    if show_alternatives:
        lines += ['', '## Qualifying alternatives for comparison', '',
                  'Prefer another market type when one qualifies; otherwise show another qualifying line. '
                  'Alternatives meet the eligibility checks, including adjusted EV >= 1% and unblended EV >= 0. '
                  'Their risk band is ranked separately; an alternative outside the selected risk band is explicitly marked. '
                  'Risk increase is measured in percentage points against the selected pick. '
                  'These are comparisons, not additional selections. Double Chance 1X/X2 and Asian +0.5 cover the same outcomes; '
                  'different market names do not guarantee diversification.', '']
        headers = ['Match', 'Shortlisted market', 'Alternative market', 'Alternative bookmaker',
                   'Alternative odds', 'Alternative conservative loss estimate', 'Alternative refund chance',
                   'Alternative adjusted EV', 'Alternative unblended EV', 'Alternative risk increase', 'Alternative comparison']
        lines.append(markdown_table(headers, [[r[c] for c in headers] for _, r in readable.iterrows()]))

    lines.extend([
        "",
        "## Interpretation",
        "",
        "**STRICT** means every configured historical, probability, odds "
        "and EV rule passed. " + ("**PROVISIONAL** means a probability-ranked selection failed at least one legacy strict rule. Negative EV, lower probability and weak historical evidence remain explicit warnings; essential identity, quote and timing checks still apply. " if probability_first else "**PROVISIONAL** means the specified historical "
        "or small adjusted-EV checks FAILED, although the essential source, "
        "reference-market integrity, team and price rules passed. "
        "Never count provisional candidates as verified reliable bets. ") +
        "Model chance describes the selected market, not necessarily the "
        "home or away match winner.",
        "",
        "Reliability-adjusted chance discounts historical overconfidence "
        "using an earlier chronological development sample; " + ("audit failures are shown as selection warnings. It remains an estimate." if probability_first else "a later audit must pass the predefined quality gate. It remains an estimate."),
        "",
        ("Historical >=75% and >=85% audit status, sample sizes and Wilson uncertainty ranges are shown for context; these checks no longer shorten the probability-ranked shortlist." if probability_first else "When forecast probability is 75% or higher, the chosen market "
        "must separately pass the >=75% historical audit; >=85% forecasts "
        "must pass the >=85% audit. The readable CSV includes the group "
        "sample size, observed rate and Wilson 95% uncertainty range."),
        "",
        ("Conservative estimated EV adjusts the blended model's settlement payoff using the market calibration penalty. "
         "The loss-risk comparison separately uses the worse blended/unblended loss estimate plus that penalty. "
         "Neither measure is assured; bookmaker prices may change before kickoff."
         if summary.get('min_adjusted_no_loss_probability') is not None else
         "Conservative estimated EV uses that adjusted chance and the quoted price. Neither the original EV nor the adjusted EV is assured; bookmaker prices may change before kickoff."),
        "",
        (
            "**Selection method:** "
            + str(summary.get("selection_method") or
                  "See the raw summary JSON for selection details.")
        ),
        "",
        "The readable CSV includes raw Dixon-Coles probabilities, "
        "bookmaker-implied probabilities, and unblended EV for audit.",
        "",
    ])
    (output_dir / "conservative_bet_shortlist_report.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return count


def process_league(
    predictions_path: Path,
    input_dir: Path,
    output_dir: Path,
    top_scorelines: int,
    include_technical: bool,
    run=None,
) -> Tuple[str, int]:
    """One league's readable CSVs and report. `run` (readable_views.Run) is the run bundle, read once per formatter
    call; without it the bundle at `input_dir` is read."""
    key = league_key_from_path(predictions_path)
    try:
        df = pd.read_csv(predictions_path, low_memory=False)
    except pd.errors.EmptyDataError:
        # No upcoming fixtures can produce a CSV without even a header.
        df = pd.DataFrame()

    if df.empty:
        report = (
            f"# {key} football model report\n\n"
            "_The prediction file exists but contains no fixtures._\n"
        )
        (output_dir / f"{key}_report.md").write_text(report, encoding="utf-8")
        return key, 0

    score_path = input_dir / f"{key}_scorelines.json"
    diag_path = input_dir / f"{key}_diagnostics.json"
    metrics_path = input_dir / f"{key}_backtest_metrics.json"
    bets_path = input_dir / f"{key}_backtest_bets.csv"

    scorelines = load_scoreline_json(score_path)
    diagnostics = load_json_file(diag_path)
    metrics = load_json_file(metrics_path)

    import readable_views as rv
    run = run if run is not None else rv.Run(input_dir)
    sort_cols = [c for c in ("date", "home_team") if c in df.columns]
    if sort_cols:
        df = df.sort_values(sort_cols, kind="stable")
    infos = fixture_infos(df, run)

    readable = readable_predictions_frame(df, scorelines, run, infos)
    readable.to_csv(
        output_dir / f"{key}_predictions_readable.csv",
        index=False,
        encoding="utf-8-sig",
    )

    ah_only = ah_only_run(run)
    if ah_only:
        # Asian handicap lines only (14 Dec 2026): no scoreline or benchmark backtest file; an earlier run's copy goes.
        for name in (f"{key}_scorelines_readable.csv", f"{key}_backtest_bets_readable.csv"):
            (output_dir / name).unlink(missing_ok=True)
    flat_scores = pd.DataFrame() if ah_only else flattened_scorelines_frame(df, scorelines, run, infos)
    if not flat_scores.empty:
        flat_scores.to_csv(
            output_dir / f"{key}_scorelines_readable.csv",
            index=False,
            encoding="utf-8-sig",
        )

    bets: Optional[pd.DataFrame] = None
    if bets_path.exists() and not ah_only:
        try:
            bets = pd.read_csv(bets_path, low_memory=False)
        except pd.errors.EmptyDataError:
            bets = pd.DataFrame()

        if bets is not None and not bets.empty:
            readable_bets_frame(bets).to_csv(
                output_dir / f"{key}_backtest_bets_readable.csv",
                index=False,
                encoding="utf-8-sig",
            )

    league_name = (
        str(df["league"].dropna().iloc[0])
        if "league" in df.columns and df["league"].notna().any()
        else key
    )

    if ah_only:
        intro = ("> Asian handicap lines only, as the lists and the master take them. Each match shows the two "
                 "models the shortlists use, side by side, on Pinnacle's quoted Asian handicap lines, and the "
                 "master's verdict: **Research** (the value shortlist's model, independent of bookmaker odds) and "
                 "**Cagey** (the cagey tier's market view, built from Pinnacle's prices). Probabilities are model "
                 "estimates, not guarantees. No probability here is blended or averaged.")
        terms = ("Research", "Cagey", "No-loss", "Gap", "Cagey tier", "Best offer", "Fixture source")
    else:
        intro = ("> Each match shows the two models the shortlists use, side by side, and the master's verdict on them: "
                 "**Research** (the value shortlist's model, independent of bookmaker odds) and **Cagey** (the cagey "
                 "tier's market view, built from Pinnacle's prices). Probabilities are model estimates, not guarantees. "
                 "No probability here is blended or averaged. The production model (70% Pinnacle blend) is kept only as "
                 "a benchmark at the end of this report.")
        terms = ("Research", "Cagey", "No-loss", "Gap", "Cagey tier", "Best offer", "Expected goals",
                 "Fixture source")
    lines = [
        f"# {league_name} — football model report",
        "",
        f"Fixtures in this report: **{len(df):,}**.",
        "",
        intro,
        "",
        "## Quick reference",
        "",
        *[f"- **{term}:** {TECH_EXPLANATIONS[term]}" for term in terms],
        "",
        "---",
        "",
    ]

    for row, info in infos:
        lines.append(match_markdown(row, scorelines, top_n=top_scorelines, include_technical=include_technical,
                                    run=run, info=info))
        lines.extend(["", "---", ""])

    if ah_only:  # no benchmark, model-context or backtest section: the production model prices 1X2 and goals
        (output_dir / f"{key}_report.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        return key, len(df)

    lines.extend([
        f"## {rv.BENCHMARK}",
        "",
        "The production forecasting model blends 70% of Pinnacle's prices into its score grid, so it is neither "
        "independent research nor the cagey tier's market view. It is shown for comparison only: no list, "
        "probability or stake reads it, and its EV is not a recommendation.",
        "",
        f"- **Benchmark EV:** {TECH_EXPLANATIONS['Expected value']}",
        f"- **Fair odds:** {TECH_EXPLANATIONS['Fair odds']}",
        f"- **Probability edge:** {TECH_EXPLANATIONS['Probability edge']}",
        "",
        diagnostics_markdown(diagnostics),
        "",
    ])
    for row, _ in infos:
        lines.extend([benchmark_markdown(row, scorelines, top_n=top_scorelines,
                                         include_technical=include_technical), ""])

    if metrics:
        lines.extend([
            "",
            backtest_markdown(metrics, bets),
        ])

    (output_dir / f"{key}_report.md").write_text(
        "\n".join(lines).rstrip() + "\n",
        encoding="utf-8",
    )

    return key, len(df)


# ---------------------------------------------------------------------------
# League predictions workbook (display only)
# ---------------------------------------------------------------------------

WORKBOOK_NAME = "league_predictions.xlsx"
# The value and cagey tabs read their readable files (tab name, readable file, message when absent); the master
# tabs read the run bundle's raw master files (predictions_workbook.MasterFiles).
WORKBOOK_SHORTLISTS = [
    ("conservative_bet_shortlist_readable.csv", "Value shortlist", "No value shortlist in this run."),
    ("cagey_tier_shortlist_readable.csv", "Cagey tier", "No cagey-tier shortlist in this run."),
]


def read_shortlist_tabs(output_dir: Path) -> List[Tuple[str, Optional[pd.DataFrame], str]]:
    """The value shortlist and the cagey tier as written this run (None when a list was not produced)."""
    tabs = []
    for filename, name, message in WORKBOOK_SHORTLISTS:
        path = Path(output_dir) / filename
        frame = None
        if path.exists():
            try:
                frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            except pd.errors.EmptyDataError:
                frame = None
        tabs.append((name, frame, message))
    return tabs


def write_predictions_workbook(
    frames: Sequence[Tuple[str, pd.DataFrame]], destination: Path,
    shortlists: Optional[Sequence[Tuple[str, Optional[pd.DataFrame], str]]] = None,
    input_dir: Optional[Path] = None,
) -> Path:
    """Display-only workbook, published atomically: master shortlist (and, in runs before 28 Nov 2026, the shadow
    master), value shortlist and cagey tier, then one tab per league with fixtures (predictions_workbook.py). `input_dir` is the run bundle
    whose raw master files and forecasts the workbook reads."""
    import predictions_workbook
    return predictions_workbook.write(frames, Path(destination), shortlists, input_dir)


def workbook_league_tabs(destination: Path) -> List[str]:
    """League tab names of an existing workbook (the list tabs and the empty-run note excluded)."""
    import predictions_workbook
    return predictions_workbook.league_tabs(destination)


def refresh_workbook_shortlists(output_dir: Path, input_dir: Optional[Path] = None) -> Optional[Path]:
    """After a shortlist-only refresh: rewrite the list tabs, keeping the league tabs as published.

    League tabs come from the same readable CSVs the full formatter used; the workbook is left
    alone when it does not exist yet (no forecast has been formatted).
    """
    output_dir = Path(output_dir)
    destination = output_dir / WORKBOOK_NAME
    if not destination.exists():
        return None
    frames = []
    for league in workbook_league_tabs(destination):
        path = output_dir / f"{league}_predictions_readable.csv"
        if path.exists():
            frames.append((league, pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")))
    return write_predictions_workbook(frames, destination, read_shortlist_tabs(output_dir), input_dir)


def publish_shortlists(input_dir: Path, output_dir: Path) -> Optional[int]:
    """Readable shortlists, the workbook's shortlist tabs and the narrow-margin report, for refreshes
    that do not reformat leagues. `input_dir` is the published run bundle; every output reads it."""
    count = process_conservative_shortlist(input_dir, output_dir)
    refresh_workbook_shortlists(output_dir, input_dir)
    import narrow_margin_report
    narrow_margin_report.write(Path(input_dir), Path(output_dir))
    return count


def process_combined_file(
    path: Path,
    input_dir: Path,
    output_dir: Path,
    top_scorelines: int,
    include_technical: bool,
    run=None,
) -> List[Tuple[str, int]]:
    try:
        df = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        return []
    if df.empty:
        return []

    if "league" not in df.columns:
        temp = output_dir / "__combined_predictions.csv"
        df.to_csv(temp, index=False)
        result = process_league(
            temp, input_dir, output_dir, top_scorelines, include_technical, run
        )
        temp.unlink(missing_ok=True)
        return [result]

    results = []
    for league, group in df.groupby("league", dropna=False):
        safe = re.sub(r"[^A-Za-z0-9_-]+", "_", str(league)).strip("_") or "League"
        temp = output_dir / f"{safe}_predictions.csv"
        group.to_csv(temp, index=False)
        result = process_league(
            temp, input_dir, output_dir, top_scorelines, include_technical, run
        )
        temp.unlink(missing_ok=True)
        results.append(result)
    return results


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Convert Football Value Pipeline V2 output into reader-friendly reports."
    )
    p.add_argument(
        "--root-dir",
        type=Path,
        default=Path("football_output_v2"),
        help="Main output folder containing raw/ and readable/ (default: football_output_v2).",
    )
    p.add_argument(
        "--input-dir",
        type=Path,
        default=None,
        help=(
            "Optional explicit raw-data folder. If omitted, the formatter uses "
            "<root-dir>/raw when it exists, otherwise <root-dir> for backward compatibility."
        ),
    )
    p.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Optional readable-report folder (default: <root-dir>/readable).",
    )
    p.add_argument(
        "--organize-raw",
        action="store_true",
        help=(
            "Move recognized machine-generated pipeline files currently in <root-dir> "
            "into <root-dir>/raw before formatting. Existing raw files are not overwritten."
        ),
    )
    p.add_argument(
        "--top-scorelines",
        type=int,
        default=5,
        help="Number of likely scores to show in the Markdown report (default: 5).",
    )
    p.add_argument(
        "--no-technical",
        action="store_true",
        help="Hide per-match technical appendix from Markdown reports.",
    )
    return p


RAW_FILE_PATTERNS = (
    "*_predictions.csv",
    "*_scorelines.json",
    "*_diagnostics.json",
    "*_backtest_predictions.csv",
    "*_backtest_bets.csv",
    "*_backtest_metrics.json",
    "*_reliability.csv",
    "*_reliability.png",
    "all_leagues_predictions.csv",
    "conservative_bet_shortlist.csv",
    "conservative_bet_rejections.csv",
    "conservative_bet_summary.json",
)


def organize_existing_raw_files(root_dir: Path, raw_dir: Path) -> List[Tuple[Path, Path]]:
    """
    Move known model-generated files from the output root into raw/.

    This is intentionally opt-in via --organize-raw because moving files should
    never be a surprise. Files already in raw/ are left alone, and existing
    destinations are never overwritten.
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    moved: List[Tuple[Path, Path]] = []
    seen: set[Path] = set()

    for pattern in RAW_FILE_PATTERNS:
        for src in root_dir.glob(pattern):
            if src in seen or not src.is_file():
                continue
            seen.add(src)

            # Do not move formatter outputs or files already under raw/readable.
            if src.parent != root_dir:
                continue
            if "_readable" in src.stem:
                continue

            dst = raw_dir / src.name
            if dst.exists():
                print(
                    f"  ! keeping existing raw file; not moving {src.name}",
                    file=sys.stderr,
                )
                continue

            shutil.move(str(src), str(dst))
            moved.append((src, dst))

    return moved


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    root_dir: Path = args.root_dir
    raw_dir = root_dir / "raw"
    readable_dir = root_dir / "readable"

    root_dir.mkdir(parents=True, exist_ok=True)

    if args.organize_raw:
        moved = organize_existing_raw_files(root_dir, raw_dir)
        if moved:
            print(f"Moved {len(moved)} raw pipeline file(s) into: {raw_dir.resolve()}")
            for old, new in moved:
                print(f"  {old.name} -> raw/{new.name}")
        else:
            print("No root-level raw pipeline files needed moving.")

    if args.input_dir is not None:
        input_dir = args.input_dir
    elif raw_dir.exists():
        input_dir = raw_dir
    else:
        # Backward compatibility for existing projects created before raw/ existed.
        input_dir = root_dir

    from prediction_runs import resolve_raw
    input_dir = resolve_raw(input_dir)
    output_dir: Path = args.output_dir or readable_dir

    if not input_dir.exists():
        raise SystemExit(
            f"Input folder not found: {input_dir}\n"
            "Run the football pipeline first, use --organize-raw, or pass --input-dir."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    import readable_views
    run = readable_views.Run(input_dir)  # the run bundle, read once for every league
    write_readme(output_dir, ah_only=ah_only_run(run))

    prediction_files = discover_prediction_files(input_dir)
    if not prediction_files:
        hint = (
            f"\nRecommended model command:\n"
            f"  python football_value_pipeline_v2_standalone.py "
            f"--leagues EPL --out-dir \"{raw_dir}\""
        )
        raise SystemExit(
            f"No *_predictions.csv files were found in {input_dir}.{hint}"
        )

    processed: List[Tuple[str, int]] = []
    for path in prediction_files:
        if path.name == "all_leagues_predictions.csv":
            processed.extend(
                process_combined_file(
                    path,
                    input_dir,
                    output_dir,
                    top_scorelines=max(1, args.top_scorelines),
                    include_technical=not args.no_technical,
                    run=run,
                )
            )
        else:
            processed.append(
                process_league(
                    path,
                    input_dir,
                    output_dir,
                    top_scorelines=max(1, args.top_scorelines),
                    include_technical=not args.no_technical,
                    run=run,
                )
            )

    # Only leagues with fixtures this run; stale CSVs from earlier runs are ignored.
    workbook_frames = [
        (league, pd.read_csv(
            output_dir / f"{league}_predictions_readable.csv",
            dtype=str, keep_default_na=False, encoding="utf-8-sig",
        ))
        for league, count in processed if count > 0
    ]
    # Shortlists first: their readable files become the workbook's first three tabs.
    shortlist_count = process_conservative_shortlist(input_dir, output_dir)
    workbook_path = write_predictions_workbook(workbook_frames, output_dir / WORKBOOK_NAME,
                                               read_shortlist_tabs(output_dir), input_dir)
    process_bet365_list(input_dir, output_dir)
    from performance_excel import export_existing, REPORT_NAME
    performance_path = export_existing(root_dir, output_dir / REPORT_NAME)

    print(f"Raw input folder:       {input_dir.resolve()}")
    print(f"Readable output folder: {output_dir.resolve()}")
    if shortlist_count is not None:
        print(
            f"  Conservative shortlist: {shortlist_count} "
            "match(es), with selected markets (readable CSV and Markdown report)"
        )
    print(f"  Excel league predictions: {workbook_path}")
    if performance_path is not None:
        print(f"  Excel performance report: {performance_path}")
    for league, count in processed:
        print(f"  {league}: {count} fixture(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



