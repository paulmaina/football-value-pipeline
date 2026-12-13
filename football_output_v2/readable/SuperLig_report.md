# Super Lig — football model report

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

## 2026-12-14 — Gazişehir Gaziantep vs Besiktas

Research leans **Besiktas win** at **59.5%**. Cagey leans **Besiktas win** at **62.6%**. The two views agree on the lean.

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

| Measure | Research | Cagey |
| --- | --- | --- |
| Gazişehir Gaziantep win | 17.9% | 17.2% |
| Draw | 22.7% | 20.2% |
| Besiktas win | 59.5% | 62.6% |
| Gazişehir Gaziantep expected goals | 1.06 | 1.08 |
| Besiktas expected goals | 2.02 | 2.20 |
| Expected total goals | 3.08 | 3.28 |
| Most likely score | 1-1 | 1-2 |
| Most likely score probability | 10.5% | 10.4% |
| Over 1.5 | 81.6% | 84.1% |
| Under 1.5 | 18.4% | 15.9% |
| Over 2.5 | 59.3% | 63.9% |
| Under 2.5 | 40.7% | 36.1% |
| Over 3.5 | 37.3% | 41.2% |
| Under 3.5 | 62.7% | 58.8% |
| BTTS Yes | 57.7% | 59.3% |
| BTTS No | 42.3% | 40.7% |
| Double Chance 1X | 40.5% | 37.4% |
| Double Chance X2 | 82.1% | 82.8% |

_Cagey Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey tier prices Over 1.5; its other figures from the corrected grid._

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-1 (10.54%) | 1-2 (10.36%) |
| 2 | 1-2 (10.16%) | 1-1 (9.22%) |
| 3 | 0-2 (9.30%) | 0-1 (8.51%) |
| 4 | 0-1 (9.19%) | 0-2 (8.46%) |
| 5 | 1-3 (6.74%) | 1-3 (6.73%) |

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Gazişehir Gaziantep +0.00 | 4.27 | 46.1% | 37.4% |
| Gazişehir Gaziantep +0.25 | 3.10 | 45.8% | 37.4% |
| Gazişehir Gaziantep +0.50 | 2.55 | 45.8% | 37.4% |
| Gazişehir Gaziantep +0.75 | 2.26 | 45.8% | 37.4% |
| Gazişehir Gaziantep +1.00 | 1.96 | 65.9% | 61.3% |
| Gazişehir Gaziantep +1.25 | 1.72 | 65.9% | 61.3% |
| Gazişehir Gaziantep +1.50 | 1.57 | 65.9% | 61.3% |
| Gazişehir Gaziantep +1.75 | 1.42 | 65.9% | 61.3% |
| Gazişehir Gaziantep +2.00 | 1.28 | 81.4% | 78.9% |
| Gazişehir Gaziantep +2.25 | 1.28 | 81.4% | 78.9% |
| Besiktas -2.25 | 3.90 | 24.1% | 21.1% |
| Besiktas -2.00 | 3.86 | 41.8% | 38.7% |
| Besiktas -1.75 | 2.95 | 41.8% | 38.7% |
| Besiktas -1.50 | 2.49 | 41.8% | 38.7% |
| Besiktas -1.25 | 2.21 | 41.8% | 38.7% |
| Besiktas -1.00 | 1.92 | 62.2% | 62.6% |
| Besiktas -0.75 | 1.69 | 62.2% | 62.6% |
| Besiktas -0.50 | 1.55 | 62.2% | 62.6% |
| Besiktas -0.25 | 1.39 | 62.2% | 62.6% |
| Besiktas +0.00 | 1.24 | 81.3% | 82.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.25 @ 1.28; Away win @ 1.56
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.24 (safe, fair price); Away win @ 1.56 (in between, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Away +0.00 @ 1.24

### The master's verdict on every Pinnacle offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Over 1.5 | 1.17 | 81.6% | 84.1% | -2.5 | both agree (gap within ±4 points) | safe, fair price | none | market outside the native Pinnacle master markets |
| **best** Asian Handicap Away +0.00 | 1.24 | 81.3% | 82.8% | -1.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +2.00 | 1.28 | 81.4% | 78.9% | +2.5 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +2.25 | 1.28 | 81.4% | 78.9% | +2.5 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away -0.25 | 1.39 | 62.2% | 62.6% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.55 | 62.2% | 62.6% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.69 | 62.2% | 62.6% | -0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.92 | 62.2% | 62.6% | -0.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Away win | 1.56 | 61.7% | 62.6% | -0.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.96 | 65.9% | 61.3% | +4.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.72 | 65.9% | 61.3% | +4.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.57 | 65.9% | 61.3% | +4.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.42 | 65.9% | 61.3% | +4.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.21 | 41.8% | 38.7% | +3.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 2.49 | 41.8% | 38.7% | +3.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.95 | 41.8% | 38.7% | +3.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 3.86 | 41.8% | 38.7% | +3.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.55 | 45.8% | 37.4% | +8.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.26 | 45.8% | 37.4% | +8.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.00 | 4.27 | 46.1% | 37.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.10 | 45.8% | 37.4% | +8.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.25 | 3.90 | 24.1% | 21.1% | +3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Home win | 5.37 | 19.3% | 17.2% | +2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (20 lines checked)._


---

## Benchmark (70% Pinnacle blend), display only

The production forecasting model blends 70% of Pinnacle's prices into its score grid, so it is neither independent research nor the cagey tier's market view. It is shown for comparison only: no list, probability or stake reads it, and its EV is not a recommendation.

- **Benchmark EV:** Model-estimated return per unit staked at the available decimal price. +5% EV means +0.05 expected units per 1 unit staked under the model; it is not a guaranteed return.
- **Fair odds:** Decimal odds implied by the model probability, before any bookmaker margin.
- **Probability edge:** Model probability minus the de-vigged market probability.

### Model context

| Item | Value |
| --- | --- |
| League | Super Lig |
| Training matches | 1,876 |
| Training data through | 2026-12-07 |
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
| Training sha256 | 4cbdf194f3110ff7be777d5e07f2488230a4ca6cd4d97dd3c1023e915544cbdf |
| Training as of utc | 2026-12-13T20:34:08.480058+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 0, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.'} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-13', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1845, 'tune_start_date': '2025-12-14', 'audit_start_date': '2026-06-14', 'training_shot_matches': 1552, 'tuning_matches': 167, 'audit_matches': 117, 'audit_matchdays': 48, 'selected_shrinkage': 40.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.2, 'audit_baseline_poisson_score': 0.8045030028323765, 'audit_candidate_poisson_score': 0.8007410791121989, 'audit_gain': 0.0037619237201775846, 'audit_gain_lower95': -0.005338865047258551, 'audit_baseline_briers': [0.5673620134722045, 0.16269699513667377, 0.22628033438222192, 0.24798181278207648], 'audit_candidate_briers': [0.5682243692398111, 0.16163660818497308, 0.22330907078701054, 0.2483187297182232], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['audit_gain_below_minimum', 'bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1686.148 |
| Base scoring parameter | 0.143 |
| Home-advantage parameter | 0.230 |
| Dixon-Coles low-score adjustment | -0.087 |
| Xi per day | 0.0014 |
| Elo ratings | {'version': 'venue-elo-v1', 'teams': 32, 'matches': 1876, 'k_factor': 20.0, 'home_advantage': 60.0, 'venue_weight': 0.5, 'season_regression': 0.2, 'last_match_date': '2026-12-07'} |
| Training data health | {'training_end': '2026-12-07', 'days_since_latest_result': 6, 'status': 'RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED'} |
| Training source | Football-Data.co.uk |
| Fixture provider mode | auto |
| Fixture sources | ['The Odds API'] |
| The odds api enabled | 1.00 |
| Odds regions | — |
| Live odds matched | 1.00 |
| Excluded started fixtures | [] |
| Excluded unresolved team fixtures | [] |
| Additional event odds calls used before this league | 5.00 |
| Over 1 5 in window quote fixtures | 1 |
| Additional odds coverage mode | — |
| Additional odds coverage | — |
| Additional odds in window linked fixtures | 1.00 |
| Additional odds unrequested linked fixtures | 0.00 |
| Additional event odds hard cap applies | 0.00 |
| Additional event odds calls this league | 1.00 |
| Totals anchor fixtures | {'ANCHORED_ALTERNATE': 1} |
| Shot features applied fixtures | 0 |
| Goal rate features used | {'none': 1} |
| Legacy comparison status | {'None': 1} |
| Goal market validation | SKIPPED: not required by 48h-ah-price-edge-cagey-v28 |

</details>

### 2026-12-14 — Gazişehir Gaziantep vs Besiktas

The model's most likely 1X2 outcome is **Besiktas win** at **60.8%**. Expected goals are 1.00 for Gazişehir Gaziantep and 1.84 for Besiktas (2.84 combined). The most likely exact score is 1-2 at 10.2%. Goal-market probabilities: at least one goal: 95.6%; Over 2.5 goals: 63.8%; Under 3.5 goals: 58.5%; Double Chance 1X: 39.2%; Double Chance X2: 82.1%; Double Chance 12 (either team wins): 78.7%; Under 4.5 goals: 76.6%; BTTS Yes (both teams score): 60.7%; BTTS No (at least one team does not score): 39.3%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Gazişehir Gaziantep win | 17.9% | 5.59 |
| Draw | 21.3% | 4.69 |
| Besiktas win | 60.8% | 1.65 |

| Measure | Benchmark estimate |
| --- | --- |
| Gazişehir Gaziantep expected goals | 1.00 |
| Besiktas expected goals | 1.84 |
| Expected total goals | 2.84 |
| Over 0.5 | 95.6% |
| Under 0.5 | 4.4% |
| Over 1.5 | 84.7% |
| Under 1.5 | 15.3% |
| Over 2.5 | 63.8% |
| Under 2.5 | 36.2% |
| Over 3.5 | 41.5% |
| Under 3.5 | 58.5% |
| Over 4.5 | 23.4% |
| Under 4.5 | 76.6% |

| Rank | Score | Benchmark probability |
| --- | --- | --- |
| 1 | 1-2 | 10.21% |
| 2 | 1-1 | 9.71% |
| 3 | 0-2 | 8.84% |
| 4 | 0-1 | 7.53% |
| 5 | 1-3 | 7.18% |

| Selection | Benchmark | Market fair | Best quoted odds | Benchmark EV (display only) |
| --- | --- | --- | --- | --- |
| Gazişehir Gaziantep win | 17.9% | 17.2% | 5.37 | -3.9% |
| Draw | 21.3% | 19.9% | 4.68 | -0.3% |
| Besiktas win | 60.8% | 62.9% | 1.56 | -5.2% |

<details>
<summary>Additional technical details (forecast row)</summary>

| Field | Value |
| --- | --- |
| Kickoff utc | 2026-12-14T17:00:00+00:00 |
| Fixture id | 1,641,413,655 |
| Odds source | — |
| Odds schedule provider | — |
| Odds provider | — |
| Odds match method | — |
| Odds event id | 1641413655.00 |
| Odds last update utc | — |
| Odds h2h last update utc | — |
| Market best home last update utc | 2026-12-13T20:33:47Z |
| Market best draw last update utc | 2026-12-13T20:33:47Z |
| Market best away last update utc | 2026-12-13T20:33:47Z |
| Odds bookmakers 1x2 | 1.00 |
| Odds bookmakers ou25 | 0.00 |
| Best home bookmaker | Pinnacle |
| Best draw bookmaker | Pinnacle |
| Best away bookmaker | Pinnacle |
| Matched home-team name | Gaziantep |
| Matched away-team name | Besiktas |
| Home-name matching confidence | 100/100 |
| Away-name matching confidence | 100/100 |
| Dc lambda home | 1.0038 |
| Dc lambda away | 1.8368 |
| Shot features applied | 0 |
| Shot features status | BASELINE_RETAINED_AUDIT_NOT_IMPROVED |
| Shot features version | football-data-lagged-shot-strength-v1 |
| Shot features weight | 0 |
| Goal rate features used | none |
| Score engine version | dc-positive-tail-bounded-v1 |
| Score grid max goals | 16 |
| Score grid omitted mass | 0 |
| P btts yes | 60.7% |
| P btts no | 39.3% |
| Fair Over 0.5 odds | 1.05 |
| Fair Under 0.5 odds | 22.51 |
| Fair Over 1.5 odds | 1.18 |
| Fair Under 1.5 odds | 6.54 |
| Fair Over 2.5 odds | 1.57 |
| Fair Under 2.5 odds | 2.76 |
| Fair Over 3.5 odds | 2.41 |
| Fair Under 3.5 odds | 1.71 |
| Fair Over 4.5 odds | 4.28 |
| Fair Under 4.5 odds | 1.31 |
| Score matrix json | [[0.04442932216316113,0.07528390579565046,0.0884225222114894,0.062247738815842,0.03286589963825248,0.013882173130527057,0.004886390173074387,0.001474253060218191,0.0003891920738025789,9.132788778751122e-05,1.9287917931142735e-05,3.703178107437064e-06,6.517413715844405e-07,1.0587998568831236e-07,1.597231160305009e-08,2.2488394496910548e-09,2.968386204145904e-10,3.687681623326091e-11],[0.03330668160050246,0.0970719084416263,0.10205029197005634,0.07184142412765365,0.037931225778882256,0.016021707882984113,0.005639485635222708,0.0017014664530058678,0.00044917475514879787,0.0001054034354667282,2.2260591613296462e-05,4.273915713206928e-06,7.521884198245022e-07,1.2219831761227097e-07,1.843398063933744e-08,2.5954328907950217e-09,3.4258769286001605e-10,4.2560308950804807e-11],[0.023574165766765697,0.04978726494391898,0.05439452289849058,0.041456849026746484,0.021888612588196944,0.009245494962283666,0.003254324470969658,0.0009818491033947417,0.0002592010144139344,6.082416049103007e-05,1.2845708405204897e-05,2.4663079918992956e-06,4.340582350500494e-07,7.051582378952748e-08,1.0637522315385357e-08,1.4977218341545086e-09,1.9769382962234626e-10,2.4559873695850518e-11],[0.009069146786286193,0.019153509750095832,0.020225548466243505,0.014731465438278205,0.008420702665557993,0.0035568067075793662,0.0012519614314002597,0.0003777242312100733,9.971644681434542e-05,2.339948081740591e-05,4.941834050597537e-06,9.488059692130594e-07,1.6698524505222794e-07,2.7127931610826895e-08,4.092329386121077e-09,5.7618408614578e-10,7.605420176164709e-11,9.448355534783209e-12],[0.002616723246273633,0.005526367076403701,0.0058356826818905215,0.004108207301818549,0.0022441881111789127,0.0010262463507921889,0.0003612287526249872,0.00010898486922527628,2.877121195231605e-05,6.751458196511737e-06,1.4258686449952768e-06,2.7375922943460116e-07,4.818029554594918e-08,7.827229059376697e-09,1.180760846462917e-09,1.6624654202647433e-10,2.1943938323660383e-11,2.726136443652128e-12],[0.00060400306303943,0.0012756192869771458,0.0013470168157093069,0.0009482736844383412,0.0005006746965468044,0.00021880262976234314,8.338033964964025e-05,2.5156345796507267e-05,6.641092125926079e-06,1.5583999708348694e-06,3.291249964227089e-07,6.319025649704578e-08,1.1121178416303635e-08,1.8067139250233053e-09,2.72548183685931e-10,3.8373725898104956e-11,5.06519211823947e-12,6.292582773413851e-13],[0.00011618210570559244,0.0002453698398380412,0.00025910340467881504,0.0001824037661147669,9.630653233048072e-05,4.067875731770236e-05,1.4814374712705591e-05,4.838911266093109e-06,1.277437341943665e-06,2.9976369528991835e-07,6.330834637214358e-08,1.2154867266664849e-08,2.139197638885804e-09,3.4752775451259666e-10,5.242559818740343e-11,7.381320644594175e-12,9.743074532421949e-13,1.210400346751606e-13],[1.9155458703792715e-05,4.045521300917157e-05,4.271952671364113e-05,3.007371735955287e-05,1.587848482998533e-05,6.706887013180942e-06,2.3607591178257645e-06,7.369203236842615e-07,2.1061675635567986e-07,4.942336903905792e-08,1.0437927658240302e-08,2.0040268384072932e-09,3.526989959604034e-10,5.729844118040822e-11,8.643640731088055e-12,1.216991049768608e-12,1.606383880893971e-13,1.9956406984058233e-14],[2.7634647042566473e-06,5.836276488220805e-06,6.16293799491849e-06,4.338588688166457e-06,2.290711648479138e-06,9.675699142977507e-07,3.405752166128945e-07,1.0275357422187362e-07,2.8065568836776036e-08,7.130068666945836e-09,1.505828971008673e-09,2.8911118861513233e-10,5.088216584290674e-11,8.26616695843637e-12,1.2469759375643425e-12,1.755693697257121e-13,2.317451764002059e-14,2.879013610533195e-15],[3.543747463442478e-07,7.484188225463456e-07,7.903084795403766e-07,5.563618248833702e-07,2.9375094175337733e-07,1.2407697569700784e-07,4.367389089950286e-08,1.3176673378441514e-08,3.478545832026897e-09,8.445436850245372e-10,1.93100986170388e-10,3.7074366816756884e-11,6.524908599792064e-12,1.0600174536779757e-12,1.5990679413819821e-13,2.2514255661211612e-14,2.9717997836855636e-15,3.6919223769452056e-16],[4.0899134549394296e-08,8.637658986254987e-08,9.121116324934127e-08,6.421088796194029e-08,3.390241379985873e-08,1.4319984637348355e-08,5.040495573178217e-09,1.5207475785951947e-09,4.014662881256749e-10,9.420815730951645e-11,2.0585215017411716e-11,4.27883062327235e-12,7.530534201389127e-13,1.22338843018365e-13,1.8455179315930448e-14,2.5984175821401684e-15,3.429816612517474e-16,4.2609252379942485e-17],[4.291141008072642e-09,9.062639857305947e-09,9.569883747553606e-09,6.737012348402384e-09,3.5570444150480475e-09,1.5024541225458724e-09,5.288492652320436e-10,1.5955697765574502e-10,4.212188036043183e-11,9.884328643619465e-12,2.087512634981208e-12,4.1467067733915537e-13,7.901043501360111e-14,1.2835802809525276e-14,1.936319133557217e-15,2.7262621484942326e-16,3.598566785898039e-17,4.470566730209597e-18],[4.127080048971162e-10,8.71615266795844e-10,9.204003366750527e-10,6.479439664289202e-10,3.421049788630153e-10,1.445011576638587e-10,5.0863004672795347e-11,1.5345671883500487e-11,4.051145644798293e-12,9.506426254885148e-13,2.0077018516983486e-13,3.854681241392908e-14,7.018981905229119e-15,1.2345058246294519e-15,1.862288852664483e-16,2.6220303877567968e-17,3.4609846563025507e-18,4.2996458809283513e-19],[3.663961428061935e-11,7.73807311647858e-11,8.17117984613188e-11,5.7523519591844227e-11,3.037158068243688e-11,1.2828601861566993e-11,4.515543314526059e-12,1.362366351068399e-12,3.596547972386023e-13,8.439666472012701e-14,1.7824083992519317e-14,3.4221297426635394e-15,6.022782236004967e-16,1.0123267361582241e-16,1.6533128611773288e-17,2.3278003067428053e-18,3.07261166086855e-19,3.817162854879469e-20],[3.020467799291715e-12,6.379052054937015e-12,6.736093185489063e-12,4.742078813886319e-12,2.5037485592039968e-12,1.057554223579612e-12,3.7224881990767484e-13,1.1230968925394191e-13,2.9648940231737244e-14,6.957426085394196e-15,1.4693678633989556e-15,2.821108490266274e-16,4.96501400551634e-17,8.066015673799076e-18,1.258919395099633e-18,1.9189737686231915e-19,2.5329755139618826e-20,3.1467627905445784e-21],[2.323990261716538e-13,4.908132064222915e-13,5.182844514602223e-13,3.648621907622514e-13,1.9264192357029447e-13,8.136970430251042e-14,2.864134597308973e-14,8.641264912136334e-15,2.2812310194113185e-15,5.353141150142463e-16,1.1305522297636022e-16,2.1706004149960045e-17,3.8201513688746996e-18,6.20610551821069e-19,9.36209525661202e-20,1.3637937476240282e-20,1.94890686435864e-21,2.421163398223425e-22],[1.6763537643758493e-14,3.5403615055756416e-14,3.738518639837522e-14,2.6318445349721616e-14,1.3895755893363417e-14,5.869405408476734e-15,2.0659737232856057e-15,6.233165948694305e-16,1.6455104265267184e-16,3.861357969567572e-17,8.154963114122063e-18,1.5657097349223541e-18,2.7555731334986795e-19,4.4766230388082294e-20,6.753119358716613e-21,9.508129818513067e-22,1.2985001930651843e-22,1.746447239319763e-23],[1.1380677204980392e-15,2.403532735162046e-15,2.538060567462293e-15,1.7867453602409447e-15,9.433755314795017e-16,3.984708344894634e-16,1.4025786536435027e-16,4.231663455212105e-17,1.117128341266484e-17,2.621455539898458e-18,5.536361404891176e-19,1.0629520730357982e-19,1.870744052568228e-20,3.039155747177493e-21,4.584657080235875e-22,6.455019136598239e-23,8.520390264057468e-24,1.0951597263096497e-24]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.22832643300400426, "-10": 2.4024239939846765e-05, "-11": 4.530146113211395e-06, "-12": 7.851759687948436e-07, "-13": 1.258904685000096e-07, "-14": 1.877488667900224e-08, "-15": 2.6159870162469216e-09, "-16": 3.3939892936539523e-10, "-17": 3.687681623326091e-11, "-2": 0.18609707913772128, "-3": 0.11079235744714272, "-4": 0.052550051199673604, "-5": 0.020610317415146757, "-6": 0.006871948377979004, "-7": 0.0019894790466664465, "-8": 0.0005084400643193289, "-9": 0.00011622987995984032, "0": 0.2131057899086534, "1": 0.10797152285392073, "10": 5.094228548952101e-08, "11": 5.249408803730535e-09, "12": 4.97203985664881e-10, "13": 4.3564212607897796e-11, "14": 3.550452937472623e-12, "15": 2.703407017948725e-13, "16": 1.9167070378920538e-14, "17": 1.1380677204980392e-15, "2": 0.0496149994659789, "3": 0.01614182573698736, "4": 0.0041839396481029075, "5": 0.0008967396337673334, "6": 0.00016339207565805181, "7": 2.584996073526195e-05, "8": 3.6101870170387187e-06, "9": 4.5100062233152015e-07} |
| Raw goal margin distribution | {"-1": 0.2322246663839142, "-10": 8.307392638752088e-06, "-11": 1.3682755655209181e-06, "-12": 2.0701238714060398e-07, "-13": 2.895785246651722e-08, "-14": 3.7655576388336615e-09, "-15": 4.55074804199163e-10, "-16": 4.684410666574557e-11, "-2": 0.17484629316915826, "-3": 0.09379467177324312, "-4": 0.03962088813130016, "-5": 0.01374471175830853, "-6": 0.004036004980781048, "-7": 0.0010260798864007246, "-8": 0.00022981634071905395, "-9": 4.597584555360545e-05, "0": 0.24593679209129704, "1": 0.1226345103929431, "10": 1.9731445642629685e-08, "11": 1.7759762607460811e-09, "12": 1.4683491463429184e-10, "13": 1.1224545626188985e-11, "14": 7.976293661953506e-13, "15": 5.267736502522695e-14, "16": 2.9632318302420993e-15, "2": 0.05221499768548733, "3": 0.015306870866703572, "4": 0.003533473784607353, "5": 0.0006698579571648255, "6": 0.00010749003253970489, "7": 1.4933688635514778e-05, "8": 1.8278318460326127e-06, "9": 1.9982714175722584e-07} |
| Research history json | {"away": [{"away": "Samsunspor", "away_goals": 2.0, "away_xg": 0.85, "date": "2026-12-06T00:00:00+00:00", "home": "Besiktas", "home_goals": 6.0, "home_xg": 4.11, "source": "pipeline training history"}, {"away": "Galatasaray", "away_goals": 1.0, "away_xg": 0.95, "date": "2026-11-30T00:00:00+00:00", "home": "Besiktas", "home_goals": 1.0, "home_xg": 1.18, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 4.0, "away_xg": 1.42, "date": "2026-11-22T00:00:00+00:00", "home": "Konyaspor", "home_goals": 2.0, "home_xg": 0.77, "source": "pipeline training history"}, {"away": "Genclerbirligi", "away_goals": 0.0, "away_xg": 0.29, "date": "2026-11-08T00:00:00+00:00", "home": "Besiktas", "home_goals": 3.0, "home_xg": 3.94, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 2.0, "away_xg": 1.26, "date": "2026-11-01T00:00:00+00:00", "home": "Kasimpasa", "home_goals": 2.0, "home_xg": 1.33, "source": "pipeline training history"}, {"away": "Buyuksehyr", "away_goals": 0.0, "away_xg": 0.38, "date": "2026-10-26T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": 1.88, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 0.0, "away_xg": 1.19, "date": "2026-10-19T00:00:00+00:00", "home": "Trabzonspor", "home_goals": 2.0, "home_xg": 2.35, "source": "pipeline training history"}, {"away": "Kocaelispor", "away_goals": 1.0, "away_xg": 1.65, "date": "2026-10-11T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": 2.21, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 2.0, "away_xg": 2.04, "date": "2026-09-20T00:00:00+00:00", "home": "Amedspor", "home_goals": 3.0, "home_xg": 1.54, "source": "pipeline training history"}, {"away": "Erzurumspor", "away_goals": 0.0, "away_xg": 0.49, "date": "2026-09-11T00:00:00+00:00", "home": "Besiktas", "home_goals": 3.0, "home_xg": 2.29, "source": "pipeline training history"}], "h2h": [{"away": "Besiktas", "away_goals": 2.0, "away_xg": null, "date": "2026-05-01T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 2.0, "away_xg": null, "date": "2025-12-08T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 2.0, "away_xg": null, "date": "2025-03-10T00:00:00+00:00", "home": "Besiktas", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 1.0, "away_xg": null, "date": "2024-10-06T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 0.0, "away_xg": null, "date": "2024-03-11T00:00:00+00:00", "home": "Gaziantep", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": null, "date": "2023-10-30T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": null, "date": "2023-05-17T00:00:00+00:00", "home": "Besiktas", "home_goals": 3.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 1.0, "away_xg": null, "date": "2022-12-25T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}], "home": [{"away": "Gaziantep", "away_goals": 0.0, "away_xg": 1.17, "date": "2026-12-05T00:00:00+00:00", "home": "Konyaspor", "home_goals": 2.0, "home_xg": 1.56, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 1.34, "date": "2026-11-28T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": 0.96, "date": "2026-11-21T00:00:00+00:00", "home": "Genclerbirligi", "home_goals": 1.0, "home_xg": 0.49, "source": "pipeline training history"}, {"away": "Kasimpasa", "away_goals": 2.0, "away_xg": 2.46, "date": "2026-11-06T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": 1.15, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": 0.51, "date": "2026-11-01T00:00:00+00:00", "home": "Trabzonspor", "home_goals": 2.0, "home_xg": 1.37, "source": "pipeline training history"}, {"away": "Erzurumspor", "away_goals": 3.0, "away_xg": 1.2, "date": "2026-10-24T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": 1.6, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 1.0, "away_xg": 1.42, "date": "2026-10-18T00:00:00+00:00", "home": "Buyuksehyr", "home_goals": 2.0, "home_xg": 1.95, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 3.0, "away_xg": 2.67, "date": "2026-10-11T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": 0.99, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": 0.88, "date": "2026-09-19T00:00:00+00:00", "home": "Kocaelispor", "home_goals": 2.0, "home_xg": 1.16, "source": "pipeline training history"}, {"away": "Fenerbahce", "away_goals": 0.0, "away_xg": 1.33, "date": "2026-09-14T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": 0.49, "source": "pipeline training history"}], "teams": {"away": "Besiktas", "home": "Gaziantep"}} |
| Unadjusted home-win probability | 19.4% |
| Unadjusted draw probability | 24.6% |
| Unadjusted away-win probability | 56.0% |
| Raw p over 1 5 | 78.5% |
| Raw p under 3 5 | 68.3% |
| Raw p btts yes | 54.2% |
| P home draw | 39.2% |
| P draw away | 82.1% |
| P home away | 78.7% |
| Raw p home draw | 44.0% |
| Raw p draw away | 80.6% |
| Raw p home away | 75.4% |
| Market blending weight | 70.0% |
| Market blend applied | Yes |
| Totals anchor applied | 1 |
| Totals anchor status | ANCHORED_ALTERNATE |
| Totals anchor scale | 1.1498 |
| Totals anchor target over 2 5 | 0.6379 |
| Totals anchor reference over odds | 1.53 |
| Totals anchor reference under odds | 2.60 |
| Totals anchor reference last update utc | 2026-12-13T20:33:47Z |
| Totals anchor reference source | live_pinnacle_alternate |
| Unanchored p over 2 5 | 0.5541 |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Bet365 pinnacle quotes | [] |
| Asian handicap offers | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -0.0, "market_key": "alternate_spreads", "opposite_price": 4.27, "price": 1.2415, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 2.25, "market_key": "alternate_spreads", "opposite_price": 3.9, "price": 1.2755, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 2.0, "market_key": "alternate_spreads", "opposite_price": 3.86, "price": 1.2801, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -0.25, "market_key": "alternate_spreads", "opposite_price": 3.1, "price": 1.3922, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 1.75, "market_key": "alternate_spreads", "opposite_price": 2.95, "price": 1.4237, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -0.5, "market_key": "alternate_spreads", "opposite_price": 2.55, "price": 1.5525, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 1.5, "market_key": "alternate_spreads", "opposite_price": 2.49, "price": 1.5747, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -0.75, "market_key": "alternate_spreads", "opposite_price": 2.26, "price": 1.6944, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 1.25, "market_key": "alternate_spreads", "opposite_price": 2.21, "price": 1.7246, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -1.0, "market_key": "spreads", "opposite_price": 1.9615, "price": 1.9174, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 1.0, "market_key": "spreads", "opposite_price": 1.9174, "price": 1.9615, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -1.25, "market_key": "alternate_spreads", "opposite_price": 1.7246, "price": 2.21, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 0.75, "market_key": "alternate_spreads", "opposite_price": 1.6944, "price": 2.26, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -1.5, "market_key": "alternate_spreads", "opposite_price": 1.5747, "price": 2.49, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 0.5, "market_key": "alternate_spreads", "opposite_price": 1.5525, "price": 2.55, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -1.75, "market_key": "alternate_spreads", "opposite_price": 1.4237, "price": 2.95, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 0.25, "market_key": "alternate_spreads", "opposite_price": 1.3922, "price": 3.1, "quote_source": "The Odds API", "side": "home"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -2.0, "market_key": "alternate_spreads", "opposite_price": 1.2801, "price": 3.86, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": -2.25, "market_key": "alternate_spreads", "opposite_price": 1.2755, "price": 3.9, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "line": 0.0, "market_key": "alternate_spreads", "opposite_price": 1.2415, "price": 4.27, "quote_source": "The Odds API", "side": "home"}] |
| Price edge quotes | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "market": "h2h", "market_key": "h2h", "point": null, "prices": {"away": 1.5587, "draw": 4.68, "home": 5.37}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "market": "totals", "market_key": "totals", "point": 3.0, "prices": {"over": 1.8333, "under": 2.05}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "market": "totals", "market_key": "alternate_totals", "point": 2.5, "prices": {"over": 1.5263, "under": 2.6}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-13T20:33:47Z", "market": "totals", "market_key": "alternate_totals", "point": 1.5, "prices": {"over": 1.1656, "under": 5.36}}] |
| 1X2 market source | The Odds API / Pinnacle |
| Reference home odds | 5.37 |
| Reference draw odds | 4.68 |
| Reference away odds | 1.56 |
| Market reference 1x2 last update utc | 2026-12-13T20:33:47Z |
| Market reference home last update utc | 2026-12-13T20:33:47Z |
| Market reference draw last update utc | 2026-12-13T20:33:47Z |
| Market reference away last update utc | 2026-12-13T20:33:47Z |
| O/U 2.5 market source | The Odds API / unavailable reference |
| Home probability edge | +0.7% |
| Draw probability edge | +1.4% |
| Away probability edge | -2.1% |
| Raw edge prob home | 0.0221 |
| Raw ev home | 0.0444 |
| Raw edge prob draw | 0.0469 |
| Raw ev draw | 0.1510 |
| Raw edge prob away | -0.0690 |
| Raw ev away | -0.1278 |
| Market p over 1 5 | 84.4% |
| Market over 1 5 odds | 1.17 |
| Best over 1 5 bookmaker | Pinnacle |
| Market best over 1 5 last update utc | 2026-12-13T20:33:47Z |
| Market reference over 1 5 odds | 1.17 |
| Market reference over 1 5 opposite odds | 5.36 |
| Market reference over 1 5 last update utc | 2026-12-13T20:33:47Z |
| Market over 1 5 bookmakers | 1 |
| Market p under 3 5 | 59.1% |
| Market under 3 5 odds | 1.64 |
| Best under 3 5 bookmaker | Pinnacle |
| Market best under 3 5 last update utc | 2026-12-13T20:33:47Z |
| Market reference under 3 5 odds | 1.64 |
| Market reference under 3 5 opposite odds | 2.32 |
| Market reference under 3 5 last update utc | 2026-12-13T20:33:47Z |
| Market under 3 5 bookmakers | 1 |
| Odds extra markets provider | — |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-07 |
| Elo home rating | 1,364.9793 |
| Elo away rating | 1,592.6393 |
| Elo rating diff | -167.6600 |
| Elo home expectancy | 0.2759 |
| Research p home | 0.1786 |
| Research p draw | 0.2268 |
| Research p away | 0.5946 |
| Research p over 1 5 | 0.8159 |
| Research model | C6S2 |
| C6 research p home | 0.1903 |
| C6 research p draw | 0.2338 |
| C6 research p away | 0.5759 |
| C6 research p over 1 5 | 0.8053 |
| Research v4 p home | 0.2143 |
| Research v4 p draw | 0.2213 |
| Research v4 p away | 0.5643 |
| Research v4 p over 1 5 | 0.8025 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.0037501683366175, 1.8367760770339139], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "h2h": "last four years; descriptive only", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-13T20:34:25.434356+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 5.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-07", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-13T20:34:24.962600+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/scoreboard?dates=20261214"}, {"observed_at_utc": "2026-12-13T20:34:25.015817+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/news?limit=20"}, {"observed_at_utc": "2026-12-13T20:34:25.195866+00:00", "reason": null, "status": "available", "url": "https://www.bing.com/news/search?q=%22Gazi%C5%9Fehir+Gaziantep%22+%22Besiktas%22+injury+suspension+lineup+preview&format=rss"}, {"observed_at_utc": "2026-12-13T20:34:11.669756+00:00", "reason": null, "status": "available", "url": "https://feeds.bbci.co.uk/sport/football/rss.xml"}, {"observed_at_utc": "2026-12-13T20:34:11.748031+00:00", "reason": null, "status": "available", "url": "https://www.theguardian.com/football/rss"}, {"observed_at_utc": "2026-12-13T20:34:25.433807+00:00", "reason": null, "status": "available", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=Gazi%C5%9Fehir+Gaziantep_vs_Besiktas&d=2026-12-14"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 1.3417996999872148, "goals_for": 2.814934945477794, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 2.1050286640371105, "results": "WDWWDWLWLW", "xg_against": 0.9842719084413688, "xg_for": 2.2718391340051722, "xg_matches": 10}, "venue": {"goals_against": 2.2006451611816917, "goals_for": 2.14728085641143, "last_match": "2026-11-22T00:00:00+00:00", "matches": 4, "points_per_game": 1.1771164618172625, "results": "WDLL", "xg_against": 1.4369179966832162, "xg_for": 1.449028963227511, "xg_matches": 4}}, "home": {"all": {"goals_against": 1.921764502558726, "goals_for": 0.3116841845511008, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 0.049566118332345, "results": "LLLLLLLLLD", "xg_against": 1.5072865478991664, "xg_for": 1.167897072683744, "xg_matches": 10}, "venue": {"goals_against": 2.069621501519293, "goals_for": 0.45510752914525554, "last_match": "2026-11-28T00:00:00+00:00", "matches": 5, "points_per_game": 0.148698354997035, "results": "LLLLD", "xg_against": 1.7906512211203442, "xg_for": 1.2888746857769673, "xg_matches": 5}}}, "goal_rates": [1.096357647430005, 1.914397534728613], "h2h": [{"away": "Besiktas", "away_goals": 2.0, "away_xg": null, "date": "2026-05-01T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 2.0, "away_xg": null, "date": "2025-12-08T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 2.0, "away_xg": null, "date": "2025-03-10T00:00:00+00:00", "home": "Besiktas", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 1.0, "away_xg": null, "date": "2024-10-06T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 0.0, "away_xg": null, "date": "2024-03-11T00:00:00+00:00", "home": "Gaziantep", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": null, "date": "2023-10-30T00:00:00+00:00", "home": "Besiktas", "home_goals": 2.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Gaziantep", "away_goals": 0.0, "away_xg": null, "date": "2023-05-17T00:00:00+00:00", "home": "Besiktas", "home_goals": 3.0, "home_xg": null, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 1.0, "away_xg": null, "date": "2022-12-25T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": null, "source": "pipeline training history"}], "margin_distribution": {"-1": 0.23848301813319733, "-10": 1.1097181994686749e-05, "-11": 1.9014732488520972e-06, "-12": 2.993655897153714e-07, "-13": 4.358672758200936e-08, "-14": 5.899765226221273e-09, "-15": 7.412221916590002e-10, "-16": 7.840237413836774e-11, "-2": 0.17651634792803783, "-3": 0.09716783324318325, "-4": 0.042339250966138206, "-5": 0.015196552502892908, "-6": 0.004625675909001466, "-7": 0.0012205754181039154, "-8": 0.00028399001972420114, "-9": 5.905592369944145e-05, "0": 0.23383874110106842, "1": 0.11875522080046558, "10": 3.679868030632699e-08, "11": 3.6110198792830876e-09, "12": 3.2558295664189154e-10, "13": 2.7147770647034162e-11, "14": 2.1044313409945446e-12, "15": 1.5141488412484436e-13, "16": 9.172115039002084e-15, "2": 0.050587530282452414, "3": 0.01594781489995329, "4": 0.003979623276616795, "5": 0.0008180201293023408, "6": 0.00014259826485635112, "7": 2.1548834359548734e-05, "8": 2.8713250873706836e-06, "9": 3.4195021276575356e-07}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.0924281480573363, 1.9912632932367658], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-14", "group": "blend", "margin_distribution": {"-1": 0.23772763212503747, "-10": 1.5412624919227193e-05, "-11": 2.74542544615546e-06, "-12": 4.493790602865418e-07, "-13": 6.802837928532546e-08, "-14": 9.577456076367918e-09, "-15": 1.2597018842810106e-09, "-16": 1.5448816105342886e-10, "-17": 1.604284734426573e-11, "-2": 0.1816479477623971, "-3": 0.1035344604109299, "-4": 0.046781575089530555, "-5": 0.017427297417311187, "-6": 0.005508779867790363, "-7": 0.0015100841584895436, "-8": 0.00036509680983145925, "-9": 7.890741006642447e-05, "0": 0.2267925170628231, "1": 0.11205826815985873, "10": 3.28780031755174e-08, "11": 3.2129404182839084e-09, "12": 2.8851609323047696e-10, "13": 2.396136359487578e-11, "14": 1.850698903189849e-12, "15": 1.3354190629124924e-13, "16": 8.984816045716032e-15, "17": 5.118699459358688e-16, "2": 0.047222151348380835, "3": 0.014766051928823664, "4": 0.0036603153300116035, "5": 0.0007480625227895295, "6": 0.00012972613124551352, "7": 1.9509107138632997e-05, "8": 2.5876675165204667e-06, "9": 3.0681911910905504e-07}, "p_over_1_5": 0.8159112789663946, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "research_view": "C6S2", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.0914457732141691, 2.010479732863804]}, "observed_at_utc": "2026-12-13T20:34:25.434356+00:00", "p_over_1_5": 0.8052512496712448, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.2345979174756176, "-10": 1.0844850271215113e-05, "-11": 1.858236864854089e-06, "-12": 2.925585070490558e-07, "-13": 4.2595636862174094e-08, "-14": 5.76561423831072e-09, "-15": 7.243680143384617e-10, "-16": 7.661963270003912e-11, "-2": 0.17250265559471156, "-3": 0.09495839603290805, "-4": 0.04137652581916854, "-5": 0.014851007815447202, "-6": 0.00452049562315066, "-7": 0.00119282153436796, "-8": 0.00027753255230949516, "-9": 5.7713088823395966e-05, "0": 0.2213346577459583, "1": 0.1343520435174442, "10": 4.1155207887585957e-08, "11": 4.03852183233183e-09, "12": 3.641281196420538e-10, "13": 3.0361744914833146e-11, "14": 2.353571068386675e-12, "15": 1.693406117164829e-13, "16": 1.0257984744471447e-14, "2": 0.05657649426454892, "3": 0.017835847158015367, "4": 0.004450763502931385, "5": 0.0009148640167913691, "6": 0.00015948020922813204, "7": 2.4099960933922475e-05, "8": 3.211255944503633e-06, "9": 3.824330648933402e-07}, "p_over_1_5": 0.8024523847478785, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
