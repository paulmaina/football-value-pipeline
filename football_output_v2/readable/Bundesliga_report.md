# Bundesliga — football model report

Fixtures in this report: **1**.

> Each match shows the two models the shortlists use, side by side, and the master's verdict on them: **Research** (the value shortlist's model, independent of bookmaker odds) and **Cagey** (the cagey tier's market view, built from Pinnacle's prices). Probabilities are model estimates, not guarantees. No probability here is blended or averaged. The production model (70% Pinnacle blend) is kept only as a benchmark at the end of this report.

## Quick reference

- **Research:** The value shortlist's model: team form, goal rates and xG, never bookmaker odds. Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly as the forecast carries it.
- **Cagey:** The cagey tier's market view: Pinnacle's 1X2, O/U 2.5 and main AH line with the margin removed, plus the narrow-margin correction (D_pow2 for domestic leagues, D for UCL/UEL, D where D_pow2's power fit fails). Blank without Pinnacle 1X2 and O/U 2.5.
- **No-loss:** The chance a bet does not lose: a win, a half win or a refund (push) on that exact line.
- **Gap:** Research minus cagey no-loss on the same Pinnacle offer, in percentage points (the master's g). +4 or more: research too optimistic; -4 or less: research too pessimistic; -8 or less with cagey no-loss of 85% or more: flagged for inspection.
- **Cagey tier:** The master's market classes from the cagey no-loss: safe (75% or more), risky (below 50%), in between otherwise; fair price when the Pinnacle price is within its 2.70% margin of the cagey fair odds.
- **Best offer:** The fixture's master pick, or else the Pinnacle offer the master's own rule would choose for it (safe first, then chance of profit), shown with both views and the master's labels.
- **Expected goals:** A view's average goal expectation for each team, from its score grid. It is not a prediction that the team will score exactly that many goals.
- **Fixture source:** Football-Data may include bookmaker prices. A schedule fallback may supply fixtures without betting prices, so EV fields can legitimately be blank.

---

## 2026-12-11 — Hamburger SV vs FC Schalke 04

Research leans **Hamburger SV win** at **62.1%**. Cagey: no cagey grid: needs Pinnacle 1X2 and O/U 2.5 (no Pinnacle 1X2 or O/U 2.5 quote). Only one view is available.

**Fixture source:** football-data.org

### The two views

- **Research:** research v5, C6
- **Cagey:** unavailable: no cagey grid: needs Pinnacle 1X2 and O/U 2.5 (no Pinnacle 1X2 or O/U 2.5 quote)

| Measure | Research | Cagey |
| --- | --- | --- |
| Hamburger SV win | 62.1% | — |
| Draw | 25.3% | — |
| FC Schalke 04 win | 12.6% | — |
| Hamburger SV expected goals | 1.69 | — |
| FC Schalke 04 expected goals | 0.66 | — |
| Expected total goals | 2.35 | — |
| Most likely score | 1-0 | — |
| Most likely score probability | 16.1% | — |
| Over 1.5 | 68.4% | — |
| Under 1.5 | 31.6% | — |
| Over 2.5 | 41.5% | — |
| Under 2.5 | 58.5% | — |
| Over 3.5 | 21.2% | — |
| Under 3.5 | 78.8% | — |
| BTTS Yes | 40.5% | — |
| BTTS No | 59.5% | — |
| Double Chance 1X | 87.4% | — |
| Double Chance X2 | 37.9% | — |

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-0 (16.07%) | — |
| 2 | 2-0 (13.48%) | — |
| 3 | 1-1 (11.52%) | — |
| 4 | 0-0 (10.13%) | — |
| 5 | 2-1 (9.26%) | — |

### No-loss on the quoted Pinnacle Asian handicap lines

_No Pinnacle Asian handicap quotes in this forecast._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle offer

_No Pinnacle offer of this match in the run's decision rows._

### Safest Asian handicap (cagey tier)

_no cagey grid: needs Pinnacle 1X2 and O/U 2.5 (no Pinnacle 1X2 or O/U 2.5 quote)._


---

## Benchmark (70% Pinnacle blend), display only

The production forecasting model blends 70% of Pinnacle's prices into its score grid, so it is neither independent research nor the cagey tier's market view. It is shown for comparison only: no list, probability or stake reads it, and its EV is not a recommendation.

- **Benchmark EV:** Model-estimated return per unit staked at the available decimal price. +5% EV means +0.05 expected units per 1 unit staked under the model; it is not a guaranteed return.
- **Fair odds:** Decimal odds implied by the model probability, before any bookmaker margin.
- **Probability edge:** Model probability minus the de-vigged market probability.

### Model context

| Item | Value |
| --- | --- |
| League | Bundesliga |
| Training matches | 1,640 |
| Training data through | 2026-12-06 |
| Model fit succeeded | Yes |
| Recency half-life (days) | 480 |
| Maximum goals per team in score matrix | 10 |
| Bookmaker margin-removal method | power |
| Market blending weight | 70.0% |

<details>
<summary>Technical model diagnostics</summary>

| Parameter | Value |
| --- | --- |
| Training seasons requested | 6 |
| Training seasons loaded | ['2122', '2223', '2324', '2425', '2526', '2627'] |
| Training sha256 | cc14d36eac49a31c1f8341106839d580f23c68a06dfc4a3844e3d4089d847031 |
| Training as of utc | 2026-12-08T01:19:39.797892+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 108, 'bbs_added_results': 9, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.', 'api_football': {'status': 'AVAILABLE', 'matched_results': 254, 'added_results': 2, 'conflicts': 0, 'unmapped': 668, 'ambiguous': 0, 'excluded_phase': 0, 'source': 'api-football', 'usage': 'supplementary_cached_observations'}} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-08', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1628, 'tune_start_date': '2025-12-09', 'audit_start_date': '2026-06-09', 'training_shot_matches': 1340, 'tuning_matches': 189, 'audit_matches': 91, 'audit_matchdays': 33, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.7145866092679931, 'audit_candidate_poisson_score': 0.7002271244129352, 'audit_gain': 0.014359484855057891, 'audit_gain_lower95': -0.00653034067783454, 'audit_baseline_briers': [0.5918774524474407, 0.1568323905871565, 0.2785098262563668, 0.2385897262073632], 'audit_candidate_briers': [0.5885540240906135, 0.15494008256590797, 0.2721070369107728, 0.23949600436967058], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1631.251 |
| Base scoring parameter | 0.242 |
| Home-advantage parameter | 0.240 |
| Dixon-Coles low-score adjustment | -0.075 |
| Xi per day | 0.0014 |
| Elo ratings | {'version': 'venue-elo-v1', 'teams': 27, 'matches': 1640, 'k_factor': 20.0, 'home_advantage': 60.0, 'venue_weight': 0.5, 'season_regression': 0.2, 'last_match_date': '2026-12-06'} |
| Training data health | {'training_end': '2026-12-06', 'days_since_latest_result': 2, 'status': 'RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED'} |
| Training source | Football-Data.co.uk |
| Fixture provider mode | auto |
| Fixture sources | ['football-data.org'] |
| The odds api enabled | 1.00 |
| Odds regions | — |
| Live odds matched | 0.00 |
| Excluded started fixtures | [] |
| Excluded unresolved team fixtures | [] |
| Additional event odds calls used before this league | 0.00 |
| Over 1 5 in window quote fixtures | 0 |
| Additional odds coverage mode | — |
| Additional odds coverage | — |
| Additional odds in window linked fixtures | 0.00 |
| Additional odds unrequested linked fixtures | 0.00 |
| Additional event odds hard cap applies | 0.00 |
| Additional event odds calls this league | 0.00 |
| Totals anchor fixtures | {'NOT_ANCHORED_NO_PINNACLE': 1} |
| Shot features applied fixtures | 0 |
| Goal rate features used | {'none': 1} |
| Legacy comparison status | {'None': 1} |
| Goal market validation | SKIPPED: not required by 48h-ah-price-edge-cagey-v28 |

</details>

### 2026-12-11 — Hamburger SV vs FC Schalke 04

The model's most likely 1X2 outcome is **Hamburger SV win** at **55.3%**. Expected goals are 1.44 for Hamburger SV and 0.65 for FC Schalke 04 (2.08 combined). The most likely exact score is 1-0 at 17.0%. Goal-market probabilities: at least one goal: 86.7%; Over 2.5 goals: 34.6%; Under 3.5 goals: 84.1%; Double Chance 1X: 84.1%; Double Chance X2: 44.7%; Double Chance 12 (either team wins): 71.3%; Under 4.5 goals: 93.9%; BTTS Yes (both teams score): 37.2%; BTTS No (at least one team does not score): 62.8%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Hamburger SV win | 55.3% | 1.81 |
| Draw | 28.7% | 3.48 |
| FC Schalke 04 win | 15.9% | 6.28 |

| Measure | Benchmark estimate |
| --- | --- |
| Hamburger SV expected goals | 1.44 |
| FC Schalke 04 expected goals | 0.65 |
| Expected total goals | 2.08 |
| Over 0.5 | 86.7% |
| Under 0.5 | 13.3% |
| Over 1.5 | 62.5% |
| Under 1.5 | 37.5% |
| Over 2.5 | 34.6% |
| Under 2.5 | 65.4% |
| Over 3.5 | 15.9% |
| Under 3.5 | 84.1% |
| Over 4.5 | 6.1% |
| Under 4.5 | 93.9% |

| Rank | Score | Benchmark probability |
| --- | --- | --- |
| 1 | 1-0 | 16.99% |
| 2 | 0-0 | 13.30% |
| 3 | 2-0 | 12.84% |
| 4 | 1-1 | 12.45% |
| 5 | 2-1 | 8.32% |

<details>
<summary>Additional technical details (forecast row)</summary>

| Field | Value |
| --- | --- |
| Kickoff utc | 2026-12-11T19:30:00+00:00 |
| Fixture id | fdorg:565888 |
| Matched home-team name | Hamburg |
| Matched away-team name | Schalke 04 |
| Home-name matching confidence | 100/100 |
| Away-name matching confidence | 100/100 |
| Dc lambda home | 1.4369 |
| Dc lambda away | 0.6479 |
| Shot features applied | 0 |
| Shot features status | BASELINE_RETAINED_AUDIT_NOT_IMPROVED |
| Shot features version | football-data-lagged-shot-strength-v1 |
| Shot features weight | 0 |
| Goal rate features used | none |
| Score engine version | dc-positive-tail-bounded-v1 |
| Score grid max goals | 14 |
| Score grid omitted mass | 0 |
| P btts yes | 37.2% |
| P btts no | 62.8% |
| Fair Over 0.5 odds | 1.15 |
| Fair Under 0.5 odds | 7.52 |
| Fair Over 1.5 odds | 1.60 |
| Fair Under 1.5 odds | 2.67 |
| Fair Over 2.5 odds | 2.89 |
| Fair Under 2.5 odds | 1.53 |
| Fair Over 3.5 odds | 6.31 |
| Fair Under 3.5 odds | 1.19 |
| Fair Over 4.5 odds | 16.49 |
| Fair Under 4.5 odds | 1.06 |
| Score matrix json | [[0.13303361833183855,0.07184376132622551,0.02609517939281474,0.005635779080787871,0.000912869922333005,0.00011829157717569988,1.277372318551252e-05,1.1823182385365682e-06,9.575453039536887e-08,6.893372541717784e-09,4.4662875294186754e-10,2.6306854452288314e-11,1.4203736423092101e-12,7.079036977316103e-14,3.2761296013710855e-15],[0.16994047439166454,0.12445629410799292,0.037497241030147725,0.008098283725275155,0.0013117404939671777,0.00016997805282054803,1.835509041457042e-05,1.6989219080422415e-06,1.3759363949620516e-07,9.905371709326764e-09,6.417793013780491e-10,3.78014056655262e-11,2.040993549682297e-12,1.0172160604990513e-13,4.707605932091763e-15],[0.12835372730136582,0.0831617104880338,0.02694066715747786,0.00581837917659187,0.0009424470460784752,0.00012212424219245377,1.3187593751411684e-05,1.2206255285372635e-06,9.885699168301341e-08,7.116718856129094e-09,4.6109959218289125e-10,2.715920052093836e-11,1.4663939634476459e-12,7.308398847561249e-14,3.382276696653083e-15],[0.061478923971456996,0.03983283215785306,0.012904052439599743,0.002786889781509241,0.0004514136948819737,5.849512249218313e-05,6.316599374678797e-06,5.846557450596403e-07,4.735056475186806e-08,3.4087690843204608e-09,2.208576826485361e-10,1.300872564481076e-11,7.023740166059205e-13,3.500580049750692e-14,1.6200443590994407e-15],[0.022085401251031513,0.014309360417231904,0.004635591475628723,0.001001149257192708,0.00016216374551883408,2.1013514356039996e-05,2.26914563105503e-06,2.1002899675599074e-07,1.700999553104527e-08,1.224550270825836e-09,7.933988146784252e-11,4.673193788551282e-12,2.5231755832685567e-13,1.2575320128568554e-14,5.819771623165154e-16],[0.006347085041963596,0.004112342195278732,0.0013322145693070815,0.00028771854325282024,4.660395669665772e-05,6.039037332051162e-06,6.521258151120867e-07,6.035986797506374e-08,4.888473022147268e-09,3.519213718939394e-10,2.2801350501711536e-11,1.3430210325984313e-12,7.251310411244463e-14,3.613999373555113e-15,1.6725340417037025e-16],[0.0015200647731057329,0.0009848657241349357,0.00031905235610257875,6.890577631721902e-05,1.1161191695647795e-05,1.4462903602566935e-06,1.5617775287883576e-07,1.445559787077034e-08,1.1707414641706011e-09,8.42817256712735e-11,5.4607003762731725e-12,3.216403983396746e-13,1.7366179028818458e-14,8.655174936915271e-16,4.0055554034729363e-17],[0.00031203483612585685,0.00020217060501213387,6.549421538703849e-05,1.4144793696743876e-05,2.29113961677111e-06,2.968906217272839e-07,3.205975191865216e-08,2.967406516165187e-09,2.4032668040311777e-10,1.7301127506894042e-11,1.1209579862583144e-12,6.602548178412039e-14,3.564882841352928e-15,1.7767111907757652e-16,8.222497133211173e-18],[5.604696792789436e-05,3.6313411527255804e-05,1.1763917884410132e-05,2.540654782366439e-06,4.1152914275156385e-07,5.3326799535069075e-08,5.758497704519762e-09,5.329986225430722e-10,4.316691660458708e-11,3.1075880838644247e-12,2.0134385341191937e-13,1.185934271289437e-14,6.403159235573951e-16,3.191287112775311e-17,1.4769057161502674e-18],[8.948467002129275e-06,5.797804534304938e-06,1.8782288301453414e-06,4.056413098574225e-07,6.570480242686105e-08,8.514164523273544e-09,9.194025760149306e-10,8.50986371313276e-11,6.892036145769179e-12,4.961579627366592e-13,3.214658874421297e-14,1.89346437205679e-15,1.0223293292623523e-16,5.0952136179301694e-18,2.3580298015816834e-19],[1.2858421817232493e-06,8.331104791269487e-07,2.698904579024453e-07,5.828827515819559e-08,9.441394429028653e-09,1.2234354648177967e-09,1.3211275338487693e-10,1.2228174636458319e-11,9.903451386793535e-13,7.129498685449272e-14,4.619276105726618e-15,2.720797158442237e-16,1.469027236582057e-17,7.321522885725997e-19,3.388350411207596e-20],[1.679708852421703e-07,1.0883007780623658e-07,3.525606779483113e-08,7.614257267902079e-09,1.2333390541280013e-09,1.59818631697635e-10,1.7258024704165818e-11,1.5973790156962154e-12,1.293698029227152e-13,9.31333737957549e-15,6.034207834254284e-16,3.554205280895715e-17,1.9190053715834305e-18,9.564180565207919e-20,4.426236953266385e-21],[2.0113691866102602e-08,1.3031869467156061e-08,4.2217416608436406e-09,9.117700621450617e-10,1.4768631876527777e-10,1.913749938147813e-11,2.0665640394567034e-12,1.9127832343545735e-13,1.5491401078313995e-14,1.1152265943455742e-15,7.225668713910077e-17,4.255986967368999e-18,2.297915062945353e-19,1.1452638388076017e-20,5.300202238977408e-22],[2.2232457354439738e-09,1.4404639591076376e-09,4.666457657847915e-10,1.0078154303366491e-10,1.6324351618992244e-11,2.1153433278272283e-12,2.284254784417283e-13,2.1142747919760956e-14,1.7123256939944054e-15,1.2327039642637907e-16,7.986816771815396e-18,4.704310346552859e-19,2.5399762003491682e-20,1.2659053159098478e-21,5.858522693517043e-23],[2.2819097284563957e-10,1.4784729683163573e-10,4.789589813267563e-11,1.0344082969822582e-11,1.6755096468309426e-12,2.1711601384587123e-13,2.344528601465622e-14,2.170063407532827e-15,1.757508221929141e-16,1.265230884519646e-17,8.19756206003236e-19,4.8284413073813226e-20,2.6069976472785368e-21,1.299308308400956e-22,6.0131094442645795e-24]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.11563247556708278, "-10": 4.859321403485012e-10, "-11": 2.8422552034805324e-11, "-12": 1.5254775250557683e-12, "-13": 7.549797570525279e-14, "-14": 3.2761296013710855e-15, "-2": 0.03519673598040542, "-3": 0.007076175419206605, "-4": 0.0010966375920942984, "-5": 0.00013791589136041816, "-6": 1.4574991554769923e-05, "-7": 1.3272542011521836e-06, "-8": 1.061342663941366e-07, "-9": 7.563026160206911e-09, "0": 0.28738583135049656, "1": 0.26705546942326214, "10": 1.3989964582430099e-06, "11": 1.8147974455808098e-07, "12": 2.1602051723342917e-08, "13": 2.3710930322756094e-09, "14": 2.2819097284563957e-10, "2": 0.17312133340501393, "3": 0.07719175013249074, "4": 0.026531360773142592, "5": 0.007400052581956857, "6": 0.0017344145406130776, "7": 0.00035028601746556524, "8": 6.212242700247702e-05, "9": 9.817761860580834e-06} |
| Raw goal margin distribution | {"-1": 0.11563247556708278, "-10": 4.859321403485012e-10, "-11": 2.8422552034805324e-11, "-12": 1.5254775250557683e-12, "-13": 7.549797570525279e-14, "-14": 3.2761296013710855e-15, "-2": 0.03519673598040542, "-3": 0.007076175419206605, "-4": 0.0010966375920942984, "-5": 0.00013791589136041816, "-6": 1.4574991554769923e-05, "-7": 1.3272542011521836e-06, "-8": 1.061342663941366e-07, "-9": 7.563026160206911e-09, "0": 0.28738583135049656, "1": 0.26705546942326214, "10": 1.3989964582430099e-06, "11": 1.8147974455808098e-07, "12": 2.1602051723342917e-08, "13": 2.3710930322756094e-09, "14": 2.2819097284563957e-10, "2": 0.17312133340501393, "3": 0.07719175013249074, "4": 0.026531360773142592, "5": 0.007400052581956857, "6": 0.0017344145406130776, "7": 0.00035028601746556524, "8": 6.212242700247702e-05, "9": 9.817761860580834e-06} |
| Research history json | {"away": [{"away": "Dortmund", "away_goals": 1.0, "away_xg": null, "date": "2026-12-06T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 1.29, "date": "2026-11-28T00:00:00+00:00", "home": "Paderborn", "home_goals": 8.0, "home_xg": 4.93, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.46, "date": "2026-11-21T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 2.6, "date": "2026-11-08T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 1.9, "source": "pipeline training history"}, {"away": "RB Leipzig", "away_goals": 2.0, "away_xg": 3.66, "date": "2026-10-31T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.49, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 0.0, "away_xg": 0.61, "date": "2026-10-24T00:00:00+00:00", "home": "FC Koln", "home_goals": 0.0, "home_xg": 1.24, "source": "pipeline training history"}, {"away": "Mainz", "away_goals": 1.0, "away_xg": 1.94, "date": "2026-10-17T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.43, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 0.32, "date": "2026-10-11T00:00:00+00:00", "home": "Freiburg", "home_goals": 2.0, "home_xg": 1.15, "source": "pipeline training history"}, {"away": "Elversberg", "away_goals": 0.0, "away_xg": 1.01, "date": "2026-09-20T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.01, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 3.0, "away_xg": 2.51, "date": "2026-09-11T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": 1.95, "source": "pipeline training history"}], "h2h": [], "home": [{"away": "Hamburg", "away_goals": 2.0, "away_xg": null, "date": "2026-12-05T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Bayern Munich", "away_goals": 0.0, "away_xg": 0.47, "date": "2026-11-28T00:00:00+00:00", "home": "Hamburg", "home_goals": 0.0, "home_xg": 0.55, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.54, "date": "2026-11-22T00:00:00+00:00", "home": "Werder Bremen", "home_goals": 4.0, "home_xg": 1.52, "source": "pipeline training history"}, {"away": "M'gladbach", "away_goals": 1.0, "away_xg": 2.22, "date": "2026-11-06T00:00:00+00:00", "home": "Hamburg", "home_goals": 3.0, "home_xg": 2.27, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 1.0, "away_xg": 1.06, "date": "2026-11-01T00:00:00+00:00", "home": "Ein Frankfurt", "home_goals": 3.0, "home_xg": 1.95, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 0.46, "date": "2026-10-24T00:00:00+00:00", "home": "Paderborn", "home_goals": 1.0, "home_xg": 1.37, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.28, "date": "2026-10-17T00:00:00+00:00", "home": "Hamburg", "home_goals": 1.0, "home_xg": 1.5, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 3.0, "away_xg": 1.28, "date": "2026-10-10T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 0.93, "source": "pipeline training history"}, {"away": "FC Koln", "away_goals": 1.0, "away_xg": 1.41, "date": "2026-09-19T00:00:00+00:00", "home": "Hamburg", "home_goals": 2.0, "home_xg": 1.45, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.1, "date": "2026-09-13T00:00:00+00:00", "home": "RB Leipzig", "home_goals": 5.0, "home_xg": 2.43, "source": "pipeline training history"}], "teams": {"away": "Schalke 04", "home": "Hamburg"}} |
| Unadjusted home-win probability | 55.3% |
| Unadjusted draw probability | 28.7% |
| Unadjusted away-win probability | 15.9% |
| Raw p over 1 5 | 62.5% |
| Raw p under 3 5 | 84.1% |
| Raw p btts yes | 37.2% |
| P home draw | 84.1% |
| P draw away | 44.7% |
| P home away | 71.3% |
| Raw p home draw | 84.1% |
| Raw p draw away | 44.7% |
| Raw p home away | 71.3% |
| Market blending weight | 0.0% |
| Market blend applied | No |
| Totals anchor applied | 0 |
| Totals anchor status | NOT_ANCHORED_NO_PINNACLE |
| Unanchored p over 2 5 | 0.3463 |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Bet365 pinnacle quotes | [] |
| Asian handicap offers | [] |
| Price edge quotes | [] |
| Count model | {"corners": {"alpha": 0.011832196300162254, "mu": 9.854797722479688, "version": "count-markets-nb2-v1"}} |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-06 |
| Elo home rating | 1,443.7184 |
| Elo away rating | 1,404.6326 |
| Elo rating diff | 99.0858 |
| Elo home expectancy | 0.6389 |
| Research p home | 0.6206 |
| Research p draw | 0.2532 |
| Research p away | 0.1262 |
| Research p over 1 5 | 0.6840 |
| Research v4 p home | 0.6085 |
| Research v4 p draw | 0.2400 |
| Research v4 p away | 0.1515 |
| Research v4 p over 1 5 | 0.6798 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.436941301138268, 0.6479103664264907], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "team_news": "dated news leads; absences and tactics require confirmation", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [{"headline": "Schalke 04 and Borussia Dortmund fans clash in the stands before Dortmund win derby", "published_at_utc": "2026-12-06T18:59:43+00:00", "source": "ESPN league news; unconfirmed context lead", "url": "https://www.espn.com/soccer/story/_/id/50703946/schalke-dortmund-rivalry-german-bundesliga"}], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-08T01:20:05.620328+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 5.0, "xg_matches": 9.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 9.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-06", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-08T01:20:05.346526+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-08T01:20:05.456098+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/news?limit=20"}, {"observed_at_utc": "2026-12-08T01:20:05.619863+00:00", "reason": null, "status": "available", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=Hamburger+SV_vs_FC+Schalke+04&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 2.056160859256859, "goals_for": 0.4782306508146759, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.42274026854990787, "results": "LLDLLDLLDW", "xg_against": 2.56690874333394, "xg_for": 1.2879413370391781, "xg_matches": 9}, "venue": {"goals_against": 3.012277573974468, "goals_for": 1.1011880542565662, "last_match": "2026-11-28T00:00:00+00:00", "matches": 5, "points_per_game": 0.6423037207286088, "results": "LLDLW", "xg_against": 2.4342936245566924, "xg_for": 1.4675586117995203, "xg_matches": 5}}, "home": {"all": {"goals_against": 1.6289645832977522, "goals_for": 1.171159725708771, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.6020760033503354, "results": "WDLWLLWWWL", "xg_against": 1.5308480954181294, "xg_for": 1.233791893974287, "xg_matches": 9}, "venue": {"goals_against": 0.4653980386192365, "goals_for": 1.4260297212635418, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 2.391757610413521, "results": "DWWW", "xg_against": 1.5390941745499125, "xg_for": 1.4049123225142472, "xg_matches": 4}}}, "goal_rates": [1.660430542989907, 0.6865911321440367], "h2h": [], "margin_distribution": {"-1": 0.09207033849658584, "-10": 5.730165954374768e-10, "-11": 3.546212570784637e-11, "-12": 2.014365746345441e-12, "-13": 1.0572227618897857e-13, "-14": 5.144108001959145e-15, "-15": 2.1882843030684656e-16, "-2": 0.02731503841179732, "-3": 0.0057349692366867365, "-4": 0.0009331046361407335, "-5": 0.00012355860191273264, "-6": 1.3772547770576453e-05, "-7": 1.3243274518301644e-06, "-8": 1.1190892885054082e-07, "-9": 8.43158043319748e-09, "0": 0.25321888804534953, "1": 0.27268078099499876, "10": 4.760382734064675e-06, "11": 7.124624170628737e-07, "12": 9.787190606091998e-08, "13": 1.2422492607788902e-08, "14": 1.4617558609894086e-09, "15": 1.503803302973129e-10, "2": 0.1939529092241361, "3": 0.09848001336691438, "4": 0.038749836738613645, "5": 0.012408950123516917, "6": 0.0033450211218285066, "7": 0.0007778618679315882, "8": 0.00015896238241302932, "9": 2.8964173152294653e-05}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "observed_at_utc": "2026-12-08T01:20:05.620328+00:00", "p_over_1_5": 0.6840465453543931, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.11093969497924466, "-10": 6.803589927330503e-10, "-11": 4.210519611276375e-11, "-12": 2.3917140639412447e-12, "-13": 1.2552708230459475e-13, "-14": 6.107746558458662e-15, "-15": 2.598212540620309e-16, "-2": 0.032431926349579435, "-3": 0.0068092930017992085, "-4": 0.0011079018224150518, "-5": 0.00014670466197697266, "-6": 1.635253987958823e-05, "-7": 1.5724118609304922e-06, "-8": 1.3287267195544284e-07, "-9": 1.0011056601769671e-08, "0": 0.24001279414065435, "1": 0.26829309227792036, "10": 4.655468209565198e-06, "11": 6.967603905902935e-07, "12": 9.571489788324536e-08, "13": 1.2148712120409568e-08, "14": 1.429540085566016e-09, "15": 1.4706608400061964e-10, "2": 0.18967836274682687, "3": 0.09630960305491208, "4": 0.03789582542839436, "5": 0.012135468100226988, "6": 0.003271299885524113, "7": 0.0007607184967870094, "8": 0.00015545899545953398, "9": 2.832582900570988e-05}, "p_over_1_5": 0.6798452405782843, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
