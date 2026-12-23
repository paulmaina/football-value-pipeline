---
paths:
  - "championship_config.json"
  - "championship_review.py"
  - "league_shortlists.py"
  - "league_registry.py"
  - "price_edge_cagey_shortlist.py"
  - "scripts/championship_*.py"
  - "tests/test_championship*.py"
---

# Championship

- Championship (14 Dec 2026; `docs/championship-onboarding.md`; plan, Decisions, "Championship onboarded (14 Dec 2026)"): the eleventh league, collected, forecast and reported like every domestic league, with its own Dixon-Coles fit; the pooled fits (C6 windows, C6S2's calibration, D_pow2, `evaluation_harness_config.json` `leagues`) stay the eight leagues', which it only reads (`research_fotmob_v2.LIVE_LEAGUES` is the registry's domestic leagues for C6S2; `LEAGUES` stays the eight for offline work). Its release gate `championship-ah-no-loss-v1` (`championship_config.json`, `scripts/championship_release_gate.py`, `evaluation/championship_gate/`) failed on 14 Dec 2026 (it stays recorded in `result`; `--record` refuses a second result). **Included since 14 Dec 2026** (Paul's direct release, an exception to the gate: the eight leagues' research model would fail it too; `championship_config.json` `shortlists` "included", decision in `release`): it feeds the cagey tier, the value shortlist, the master (research fills included) and Lucky_Picks on the same rules as every domestic league, no Championship-specific rule. `league_shortlists.py` turns the switch into the v28 setting `excluded_leagues`; `price_edge_cagey_shortlist.build_shortlist` drops an excluded league's forecasts before any list, and the run summary records it (with `excluded_league_fixtures`; `n_fixtures` still counts every forecast) only when non-empty, so the runs made while it was excluded replay without it (`scripts/championship_inclusion_check.py`, `evaluation/championship_inclusion/`; pinned replay in `tests/test_championship_inclusion.py`). Rolling back is `shortlists` "excluded". Weekly monitoring, report only: `championship_review.py` puts its graded cagey, research and master picks (no-loss hit rate against predicted, flat-stake return at the recorded Pinnacle price) beside every other league in the price-edge report, in every report; whether to keep it in is judged once, at 200 graded Championship master picks and 12 weeks (`one_time_reviews.py`, "championship"; Paul, 22 Dec 2026).
