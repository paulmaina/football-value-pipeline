# Holdout ledger notes

Changes to the harness's setup fingerprint that did not come from a holdout run. The ledgers
(`holdout_ledger.json`, `forward_holdout_ledger.json`, `forward_holdout_2_ledger.json`, `european_holdout_ledger.json`,
`cagey_refit_forward_holdout_ledger.json`) hold scored candidates only, so a note never goes into them. Newest first.

## 22 Dec 2026: comments and one weekly report sentence that said nothing live reads the FotMob features

Wording only: `fotmob_features.py` (its opening text, one comment and the weekly report's "FotMob store" sentence) and
`research_no_loss_calibration.py` (its opening text) said nothing live reads them, but C6S2 and A2 do. No calculation,
setting or parameter changed. **No holdout was read or scored, and no ledger entry was added or changed.**

| Fingerprint | Before | After |
| --- | --- | --- |
| Domestic (`setup_fingerprint`) | `e47f670aba77888286671129b50bb099766dfb036df7d8c160f286cc296e6b74` | `aaa732761358eb2ce7e67921953022d4e5dcec1017dd0aee3fac8b846f752867` |
| European (`european_setup_fingerprint`) | `97a81b897fd3cb66a92826b00950ccc92b144cbd26a3a3f8a4e077167e4d1c8a` | unchanged (it covers neither file) |

Both were computed with the config and cached data of `main` at 3b089e9c1, from files with LF line endings (as on
GitHub). The daily data refresh also changes the domestic one, so the parts that changed here are the lasting record
(SHA-256 of the LF files):

| File | Before | After |
| --- | --- | --- |
| `fotmob_features.py` | `1f18c3d424abd93a6d01c98f632776c9141dabd7b2b9c87357e155433e2232b7` | `7aa19b73700ac05beab1dcadfb43ea0d0e533cff274ca3a24466611e2dce2628` |
| `research_no_loss_calibration.py` | `1e0ddfeb5007dbcf0993cc6e670d178037ed4d00eeca154d836398c5d2091b27` | `c262eb20c6ab848e8b06a137d400b47b8f70ba4cd2aef7bbf370441b0b964c4b` |

- **Holdout status:** no match changes.
- **Scored candidates:** none is affected. A candidate is locked by its name, so a new fingerprint unlocks nothing.

## 16 Dec 2026: results read through the postponed-match date correction

`historical_benchmark.load_history` now puts a postponed match on the day it was played (`result_dates.py`; report
`postponed_match_date/fotmob_check.md`). **No holdout was read or scored, and no ledger entry was added or changed.**

| Fingerprint | Before | After |
| --- | --- | --- |
| Domestic (`setup_fingerprint`) | `8301d9016e07b04b42f3aa500f9ade5b7a9fb0fed43c4f14b770ef163ce3d938` | `e451489d2b155ab85e67d79810f78badc2979b458877bbf1181c3b1cd752ddab` |
| European (`european_setup_fingerprint`) | `4350e83fab03453b3a3f4c1c70ea649a859102db61cdcb563f77464a1d21537c` | `a9379e13b8f603ec178ca4740e0d6949e95b981a39a9a8e2b42f1f577b5b12f4` |

Both were computed with the config and cached data of `main` at 3724350bc, from files with LF line endings (as on
GitHub). The daily data refresh also changes the domestic one, so the parts that changed here are the lasting record
(SHA-256 of the LF files; the same in both fingerprints):

| File | Before | After |
| --- | --- | --- |
| `evaluation_harness.py` | `3a78efa5792d13855bf8deff99443359b37879913263f00c5a70422ee61f50a8` | `dae6da470d2c998802de77a45ecf73ef52b3c74ca3de295c8ae2f2f475e926d8` |
| `historical_benchmark.py` | `05a05def03af17cf7d71c86dc44b875f680023d3e7b7d53a040e1c5222d3b474` | `78e5d6097eeb5c5b3a1cd2b886b3afa9f1d82bdee53438726d4d309b73f056a5` |
| `result_dates.py` | not part of it | `dc2209ad04a1cdf9b23079db00f5d0f3a5318f062be51faeba6bad6208ed646b` |

- **Holdout status:** one match changes. Rayo Vallecano v Athletic Club (published as 10 Oct 2026, played 9 Dec 2026)
  was `retrospective` and now belongs to forward holdout 2, so it is locked.
- **Scored candidates:** none is affected. The row reached the results file on 10 Dec 2026, after the last holdout run
  (8 Dec 2026). A candidate is locked by its name, so a new fingerprint unlocks nothing.
