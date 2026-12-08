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
| BTTS Yes | 40.6% | — |
| BTTS No | 59.4% | — |
| Double Chance 1X | 87.4% | — |
| Double Chance X2 | 37.9% | — |

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-0 (16.07%) | — |
| 2 | 2-0 (13.48%) | — |
| 3 | 1-1 (11.52%) | — |
| 4 | 0-0 (10.12%) | — |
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
| Training sha256 | 665439edc2304a5e50d973ceac11d8323e472a5c11d0289bed817d08297b0a30 |
| Training as of utc | 2026-12-08T17:11:05.168553+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 108, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.', 'api_football': {'status': 'AVAILABLE', 'matched_results': 254, 'added_results': 2, 'conflicts': 0, 'unmapped': 668, 'ambiguous': 0, 'excluded_phase': 0, 'source': 'api-football', 'usage': 'supplementary_cached_observations'}} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-08', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1637, 'tune_start_date': '2025-12-09', 'audit_start_date': '2026-06-09', 'training_shot_matches': 1340, 'tuning_matches': 189, 'audit_matches': 100, 'audit_matchdays': 36, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.7229710657884496, 'audit_candidate_poisson_score': 0.7113095905912975, 'audit_gain': 0.011661475197152105, 'audit_gain_lower95': -0.006865052663191222, 'audit_baseline_briers': [0.5851420297989651, 0.15645521719806718, 0.2694897191277106, 0.2318047241355734], 'audit_candidate_briers': [0.5824536954579721, 0.15532958986765796, 0.26434969128278213, 0.23362389764226987], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1629.695 |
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

The model's most likely 1X2 outcome is **Hamburger SV win** at **55.4%**. Expected goals are 1.44 for Hamburger SV and 0.65 for FC Schalke 04 (2.09 combined). The most likely exact score is 1-0 at 17.0%. Goal-market probabilities: at least one goal: 86.7%; Over 2.5 goals: 34.6%; Under 3.5 goals: 84.1%; Double Chance 1X: 84.1%; Double Chance X2: 44.6%; Double Chance 12 (either team wins): 71.3%; Under 4.5 goals: 93.9%; BTTS Yes (both teams score): 37.2%; BTTS No (at least one team does not score): 62.8%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Hamburger SV win | 55.4% | 1.81 |
| Draw | 28.7% | 3.48 |
| FC Schalke 04 win | 15.9% | 6.28 |

| Measure | Benchmark estimate |
| --- | --- |
| Hamburger SV expected goals | 1.44 |
| FC Schalke 04 expected goals | 0.65 |
| Expected total goals | 2.09 |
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
| 2 | 0-0 | 13.29% |
| 3 | 2-0 | 12.84% |
| 4 | 1-1 | 12.44% |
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
| Dc lambda home | 1.4375 |
| Dc lambda away | 0.6481 |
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
| Fair Over 3.5 odds | 6.30 |
| Fair Under 3.5 odds | 1.19 |
| Fair Over 4.5 odds | 16.47 |
| Fair Under 4.5 odds | 1.06 |
| Score matrix json | [[0.13294414104149355,0.07180319942395684,0.02608904654413047,0.00563585694940539,0.0009131097460892188,0.0001183521038078988,1.2783440084600563e-05,1.1835121168500885e-06,9.587507793508805e-08,6.903768641515907e-09,4.474136577918911e-10,2.6359645206867155e-11,1.4235781803264668e-12,7.096774060724464e-14,3.2851556528718315e-15],[0.1698790235219788,0.12444790161483663,0.03750333865938986,0.008101616571226473,0.0013126069587421486,0.0001701326655480053,1.8376358902723288e-05,1.7013138310992115e-06,1.3782165288075472e-07,9.924255873087767e-09,6.431628653282738e-10,3.7892327703977046e-11,2.0464118730668186e-12,1.0201703635980602e-13,4.722453340334121e-15],[0.128361752847419,0.0831876100492152,0.026955764907348086,0.005823088809421993,0.0009434446601394431,0.0001222839432303257,1.3208125680054342e-05,1.2228302146973746e-06,9.906019589180218e-08,7.1331224834390395e-09,4.6227742954785187e-10,2.7235353275004008e-11,1.4708716430552706e-12,7.332539840345114e-14,3.3942935903413306e-15],[0.0615072214285617,0.03986108508109864,0.012916419136962953,0.0027902549229367264,0.0004520712621131651,5.859491169745697e-05,6.3289499624163915e-06,5.859447001657192e-07,4.746676691706058e-08,3.417984986442625e-09,2.2150990922057806e-10,1.3050389757157775e-11,7.04798943887373e-13,3.5135399882701575e-14,1.6264468412396705e-15],[0.022104354708129405,0.014325205125822464,0.0046418794985546175,0.001002756800099203,0.00016246455780330335,2.105773407040405e-05,2.27448666432997e-06,2.1057575339921277e-07,1.705852139657196e-08,1.2283493022870464e-09,7.960583312097924e-11,4.6900256192941775e-12,2.532893779260708e-13,1.2626896871308808e-14,5.845095430694211e-16],[0.006355058618673527,0.004118533180506871,0.0013345522501629215,0.0002882951494874564,4.6708976666808104e-05,6.054152503472076e-06,6.539207441279518e-07,6.054106868051549e-08,4.904368612183091e-09,3.531535719235441e-10,2.288688100386431e-11,1.3483943832449205e-12,7.282134518116187e-14,3.6302652055977426e-15,1.6804799137674528e-16],[0.0015225796975321597,0.0009867407022535381,0.00031973932630979416,6.907132850305973e-05,1.1190792065460081e-05,1.450486964898227e-06,1.5666990794998524e-07,1.4504760313146125e-08,1.1750154524432342e-09,8.461046403911616e-11,5.48336411153227e-12,3.230557002515327e-13,1.7446936113857806e-14,8.697587906520754e-16,4.026185677177878e-17],[0.00031267540320784694,0.00020263605736947139,6.566133972320918e-05,1.4184417094750922e-05,2.2981295671775486e-06,2.978705136633413e-07,3.217357141842699e-08,2.978682683538375e-09,2.412999667364728e-10,1.737551801190682e-11,1.1260580232927849e-12,6.634238687043032e-14,3.582884884767624e-15,1.7861277212713055e-16,8.26813356333133e-18],[5.618436226257644e-05,3.641149107958001e-05,1.1798627137941443e-05,2.548785163012041e-06,4.12948837049428e-07,5.352408496256443e-08,5.7812401401211724e-09,5.352368150491711e-10,4.335897421409129e-11,3.1221912196014877e-12,2.0234035443877476e-13,1.1921003887902586e-14,6.438053657104605e-16,3.2094768539381773e-17,1.4856934910507736e-18],[8.973971176119705e-06,5.815776103332898e-06,1.884519741611371e-06,4.07101258533405e-07,6.595769377206389e-08,8.549061986989423e-09,9.234007522806854e-10,8.548997545263077e-11,6.925453438537075e-12,4.986877644013136e-13,3.231853909835841e-14,1.904066202273256e-15,1.028309401807552e-16,5.1262934414134964e-18,2.373003808947552e-19],[1.2900198539963052e-06,8.360252660116891e-07,2.7090212729854524e-07,5.852132749127632e-08,9.481502984564064e-09,1.2289386136662526e-09,1.3274004119904906e-10,1.2289293500855277e-11,9.955428046630756e-13,7.168700505018708e-14,4.6458314018193e-15,2.737119560615669e-16,1.4782079397723168e-17,7.369112499973384e-19,3.4112233782266873e-20],[1.685836425292112e-07,1.0925427554784516e-07,3.540229807116723e-08,7.647741640224775e-09,1.2390710924624077e-09,1.6060136384323377e-10,1.734686453506114e-11,1.6060015325087226e-12,1.3010050332475655e-13,9.36827165561214e-15,6.071311056717522e-16,3.5769494875376184e-17,1.9317662292593815e-18,9.630176028721904e-20,4.457888464280204e-21],[2.019509550209099e-08,1.308786840525281e-08,4.240938087553962e-09,9.161438825412473e-10,1.4843171419684248e-10,1.9238876512103944e-11,2.0780283347282236e-12,1.9238731491934796e-13,1.5585095031140432e-14,1.1222508775834342e-15,7.272989524595545e-17,4.284925596767838e-18,2.3141155869168974e-19,1.1536251185715567e-20,5.340226484797242e-22],[2.2331314248697635e-09,1.4472291164606786e-09,4.689540642807681e-10,1.013052745204015e-10,1.6413268527793612e-11,2.1273947287805468e-12,2.297840272937013e-13,2.1273786927535357e-14,1.7233672140851112e-15,1.2409615498276564e-16,8.042319709971797e-18,4.738181110547527e-19,2.5589006189101693e-20,1.2756545293556607e-21,5.905110762109425e-23],[2.292967881481016e-10,1.48600742626781e-10,4.8151962545083814e-11,1.0401973574548793e-11,1.6853059853630798e-12,2.1843979848209335e-13,2.3594105944415803e-14,2.184381519110732e-15,1.7695446071316818e-16,1.274212947889383e-17,8.257812586486045e-19,4.865140037048714e-20,2.6274660173236795e-21,1.3098355211444395e-22,6.0633374119010765e-24]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.11560342455891146, "-10": 4.868125770483491e-10, "-11": 2.8481008925178663e-11, "-12": 1.528989510276614e-12, "-13": 7.569019394757876e-14, "-14": 3.2851556528718315e-15, "-2": 0.035195038907522076, "-3": 0.007077292367210839, "-4": 0.001097053899242768, "-5": 0.00013800001125509074, "-6": 1.4587313068432558e-05, "-7": 1.3286931658484943e-06, "-8": 1.0627491858738582e-07, "-9": 7.574884454007935e-09, "0": 0.2873067408893748, "1": 0.26703400168769387, "10": 1.4036180582122102e-06, "11": 1.8215086697231933e-07, "12": 2.169047658109675e-08, "13": 2.3817321674965447e-09, "14": 2.292967881481016e-10, "2": 0.17316450710687395, "3": 0.07723840272252357, "4": 0.02655723326430161, "5": 0.00741007664998666, "6": 0.0017374311275019333, "7": 0.000351031193898467, "8": 6.227883881755113e-05, "9": 9.846331515793428e-06} |
| Raw goal margin distribution | {"-1": 0.11560342455891146, "-10": 4.868125770483491e-10, "-11": 2.8481008925178663e-11, "-12": 1.528989510276614e-12, "-13": 7.569019394757876e-14, "-14": 3.2851556528718315e-15, "-2": 0.035195038907522076, "-3": 0.007077292367210839, "-4": 0.001097053899242768, "-5": 0.00013800001125509074, "-6": 1.4587313068432558e-05, "-7": 1.3286931658484943e-06, "-8": 1.0627491858738582e-07, "-9": 7.574884454007935e-09, "0": 0.2873067408893748, "1": 0.26703400168769387, "10": 1.4036180582122102e-06, "11": 1.8215086697231933e-07, "12": 2.169047658109675e-08, "13": 2.3817321674965447e-09, "14": 2.292967881481016e-10, "2": 0.17316450710687395, "3": 0.07723840272252357, "4": 0.02655723326430161, "5": 0.00741007664998666, "6": 0.0017374311275019333, "7": 0.000351031193898467, "8": 6.227883881755113e-05, "9": 9.846331515793428e-06} |
| Research history json | {"away": [{"away": "Dortmund", "away_goals": 1.0, "away_xg": 2.18, "date": "2026-12-06T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.42, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 1.29, "date": "2026-11-28T00:00:00+00:00", "home": "Paderborn", "home_goals": 8.0, "home_xg": 4.93, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.46, "date": "2026-11-21T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 2.6, "date": "2026-11-08T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 1.9, "source": "pipeline training history"}, {"away": "RB Leipzig", "away_goals": 2.0, "away_xg": 3.66, "date": "2026-10-31T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.49, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 0.0, "away_xg": 0.61, "date": "2026-10-24T00:00:00+00:00", "home": "FC Koln", "home_goals": 0.0, "home_xg": 1.24, "source": "pipeline training history"}, {"away": "Mainz", "away_goals": 1.0, "away_xg": 1.94, "date": "2026-10-17T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.43, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 0.32, "date": "2026-10-11T00:00:00+00:00", "home": "Freiburg", "home_goals": 2.0, "home_xg": 1.15, "source": "pipeline training history"}, {"away": "Elversberg", "away_goals": 0.0, "away_xg": 1.01, "date": "2026-09-20T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.01, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 3.0, "away_xg": 2.51, "date": "2026-09-11T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": 1.95, "source": "pipeline training history"}], "h2h": [], "home": [{"away": "Hamburg", "away_goals": 2.0, "away_xg": 3.5, "date": "2026-12-05T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": 2.3, "source": "pipeline training history"}, {"away": "Bayern Munich", "away_goals": 0.0, "away_xg": 0.47, "date": "2026-11-28T00:00:00+00:00", "home": "Hamburg", "home_goals": 0.0, "home_xg": 0.55, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.54, "date": "2026-11-22T00:00:00+00:00", "home": "Werder Bremen", "home_goals": 4.0, "home_xg": 1.52, "source": "pipeline training history"}, {"away": "M'gladbach", "away_goals": 1.0, "away_xg": 2.22, "date": "2026-11-06T00:00:00+00:00", "home": "Hamburg", "home_goals": 3.0, "home_xg": 2.27, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 1.0, "away_xg": 1.06, "date": "2026-11-01T00:00:00+00:00", "home": "Ein Frankfurt", "home_goals": 3.0, "home_xg": 1.95, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 0.46, "date": "2026-10-24T00:00:00+00:00", "home": "Paderborn", "home_goals": 1.0, "home_xg": 1.37, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.28, "date": "2026-10-17T00:00:00+00:00", "home": "Hamburg", "home_goals": 1.0, "home_xg": 1.5, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 3.0, "away_xg": 1.28, "date": "2026-10-10T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 0.93, "source": "pipeline training history"}, {"away": "FC Koln", "away_goals": 1.0, "away_xg": 1.41, "date": "2026-09-19T00:00:00+00:00", "home": "Hamburg", "home_goals": 2.0, "home_xg": 1.45, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.1, "date": "2026-09-13T00:00:00+00:00", "home": "RB Leipzig", "home_goals": 5.0, "home_xg": 2.43, "source": "pipeline training history"}], "teams": {"away": "Schalke 04", "home": "Hamburg"}} |
| Unadjusted home-win probability | 55.4% |
| Unadjusted draw probability | 28.7% |
| Unadjusted away-win probability | 15.9% |
| Raw p over 1 5 | 62.5% |
| Raw p under 3 5 | 84.1% |
| Raw p btts yes | 37.2% |
| P home draw | 84.1% |
| P draw away | 44.6% |
| P home away | 71.3% |
| Raw p home draw | 84.1% |
| Raw p draw away | 44.6% |
| Raw p home away | 71.3% |
| Market blending weight | 0.0% |
| Market blend applied | No |
| Totals anchor applied | 0 |
| Totals anchor status | NOT_ANCHORED_NO_PINNACLE |
| Unanchored p over 2 5 | 0.3465 |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Bet365 pinnacle quotes | [] |
| Asian handicap offers | [] |
| Price edge quotes | [] |
| Count model | {"corners": {"alpha": 0.011627700103384282, "mu": 9.75663912494843, "version": "count-markets-nb2-v1"}} |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-06 |
| Elo home rating | 1,443.8550 |
| Elo away rating | 1,404.4844 |
| Elo rating diff | 99.3705 |
| Elo home expectancy | 0.6392 |
| Research p home | 0.6207 |
| Research p draw | 0.2532 |
| Research p away | 0.1262 |
| Research p over 1 5 | 0.6842 |
| Research v4 p home | 0.6086 |
| Research v4 p draw | 0.2400 |
| Research v4 p away | 0.1514 |
| Research v4 p over 1 5 | 0.6800 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.4375128119746248, 0.6480716272868182], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "team_news": "dated news leads; absences and tactics require confirmation", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [{"headline": "Schalke 04 and Borussia Dortmund fans clash in the stands before Dortmund win derby", "published_at_utc": "2026-12-06T18:59:43+00:00", "source": "ESPN league news; unconfirmed context lead", "url": "https://www.espn.com/soccer/story/_/id/50703946/schalke-dortmund-rivalry-german-bundesliga"}], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-08T17:11:46.954184+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 5.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-06", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-08T17:11:46.688377+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-08T17:11:46.735038+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/news?limit=20"}, {"observed_at_utc": "2026-12-08T17:11:46.953616+00:00", "reason": null, "status": "available", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=Hamburger+SV_vs_FC+Schalke+04&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 2.056160859256859, "goals_for": 0.4782306508146759, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.42274026854990787, "results": "LLDLLDLLDW", "xg_against": 2.5001285848267627, "xg_for": 1.3107345630820388, "xg_matches": 10}, "venue": {"goals_against": 3.012277573974468, "goals_for": 1.1011880542565662, "last_match": "2026-11-28T00:00:00+00:00", "matches": 5, "points_per_game": 0.6423037207286088, "results": "LLDLW", "xg_against": 2.4342936245566924, "xg_for": 1.4675586117995203, "xg_matches": 5}}, "home": {"all": {"goals_against": 1.6289645832977522, "goals_for": 1.171159725708771, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.6020760033503354, "results": "WDLWLLWWWL", "xg_against": 1.663603136468578, "xg_for": 1.6249377110126684, "xg_matches": 10}, "venue": {"goals_against": 0.4653980386192365, "goals_for": 1.4260297212635418, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 2.391757610413521, "results": "DWWW", "xg_against": 1.5390941745499125, "xg_for": 1.4049123225142472, "xg_matches": 4}}}, "goal_rates": [1.6608387650158762, 0.6867063184728419], "h2h": [], "margin_distribution": {"-1": 0.09205324811063513, "-10": 5.736854151044172e-10, "-11": 3.5509349056073515e-11, "-12": 2.0173805947116602e-12, "-13": 1.0589799265592856e-13, "-14": 5.1535005870742834e-15, "-15": 2.1925835986640841e-16, "-2": 0.027313022591375153, "-3": 0.005735321923641456, "-4": 0.0009332991569170222, "-5": 0.00012360331423884492, "-6": 1.3779698167059413e-05, "-7": 1.3252266962961254e-06, "-8": 1.1200299981776929e-07, "-9": 8.440040965044877e-09, "0": 0.2531677503816603, "1": 0.27266028388365326, "10": 4.7698116793299746e-06, "11": 7.140466145416324e-07, "12": 9.811335391918652e-08, "13": 1.2456167523711481e-08, "14": 1.4660725825221593e-09, "15": 1.508570923473042e-10, "2": 0.19397499576786242, "3": 0.09851224505610719, "4": 0.038771242568358295, "5": 0.012418678720560624, "6": 0.0033484314337949087, "7": 0.0007788401129099835, "8": 0.00015920042372333042, "9": 2.901453058943992e-05}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.885842126485145, 0.6910209550115579], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-11", "group": "blend", "margin_distribution": {"-1": 0.07622136049331413, "-10": 4.766038699192072e-10, "-11": 2.964998798416956e-11, "-12": 1.6933512820221802e-12, "-13": 8.937467646555464e-14, "-14": 4.383989963645382e-15, "-15": 2.0030095746414114e-16, "-16": 7.999243346067345e-18, "-2": 0.022346493208942185, "-3": 0.0046699956667410145, "-4": 0.0007592937171513349, "-5": 0.00010069241441742185, "-6": 1.125534167202146e-05, "-7": 1.08626184145948e-06, "-8": 9.218378279060915e-08, "-9": 6.9780139961092485e-09, "0": 0.22451812109684322, "1": 0.2636242572296079, "10": 1.3705104553291592e-05, "11": 2.326823416690679e-06, "12": 3.6266035344529735e-07, "13": 5.223740781377759e-08, "14": 6.992795081637697e-09, "15": 8.719235168686607e-10, "16": 9.502948818025715e-11, "2": 0.20884363548062557, "3": 0.11910841841317149, "4": 0.0528505975590073, "5": 0.01912718092076881, "6": 0.005834813913533925, "7": 0.0015367986345181201, "8": 0.00035591892681889766, "9": 7.352626570792023e-05}, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.942092966852462, 0.692099614146237]}, "observed_at_utc": "2026-12-08T17:11:46.954184+00:00", "p_over_1_5": 0.6841643671392382, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.11092251519555693, "-10": 6.811736066682076e-10, "-11": 4.2162534954045195e-11, "-12": 2.395365786791143e-12, "-13": 1.257395005993535e-13, "-14": 6.119082844776832e-15, "-15": 2.6033955866765987e-16, "-2": 0.03243050915664459, "-3": 0.0068099167544969225, "-4": 0.001108166141371842, "-5": 0.00014676216814906012, "-6": 1.6361522277059682e-05, "-7": 1.5735269271308247e-06, "-8": 1.3298836842425608e-07, "-9": 1.0021403705270478e-08, "0": 0.23996336940451712, "1": 0.2682724888268656, "10": 4.664682702857006e-06, "11": 6.983086787933401e-07, "12": 9.595088773198833e-08, "13": 1.2181627514465758e-08, "14": 1.4337596275466944e-09, "15": 1.4753212843292425e-10, "2": 0.18969969222604874, "3": 0.09634098711364318, "4": 0.03791670546672387, "5": 0.012144964982826106, "6": 0.003274630371386042, "7": 0.0007616740968466788, "8": 0.00015569156871493993, "9": 2.8375036179853525e-05}, "p_over_1_5": 0.6799627286986516, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
