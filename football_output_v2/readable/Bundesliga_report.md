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
| Training sha256 | 665439edc2304a5e50d973ceac11d8323e472a5c11d0289bed817d08297b0a30 |
| Training as of utc | 2026-12-08T16:36:02.338553+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 108, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.', 'api_football': {'status': 'AVAILABLE', 'matched_results': 254, 'added_results': 2, 'conflicts': 0, 'unmapped': 668, 'ambiguous': 0, 'excluded_phase': 0, 'source': 'api-football', 'usage': 'supplementary_cached_observations'}} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-08', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1637, 'tune_start_date': '2025-12-09', 'audit_start_date': '2026-06-09', 'training_shot_matches': 1340, 'tuning_matches': 189, 'audit_matches': 100, 'audit_matchdays': 36, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.7229710657884496, 'audit_candidate_poisson_score': 0.7113095905912975, 'audit_gain': 0.011661475197152105, 'audit_gain_lower95': -0.006865052663191222, 'audit_baseline_briers': [0.5851420297989651, 0.15645521719806718, 0.2694897191277106, 0.2318047241355734], 'audit_candidate_briers': [0.5824536954579721, 0.15532958986765796, 0.26434969128278213, 0.23362389764226987], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1629.753 |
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

The model's most likely 1X2 outcome is **Hamburger SV win** at **55.4%**. Expected goals are 1.44 for Hamburger SV and 0.65 for FC Schalke 04 (2.08 combined). The most likely exact score is 1-0 at 17.0%. Goal-market probabilities: at least one goal: 86.7%; Over 2.5 goals: 34.6%; Under 3.5 goals: 84.1%; Double Chance 1X: 84.1%; Double Chance X2: 44.6%; Double Chance 12 (either team wins): 71.3%; Under 4.5 goals: 93.9%; BTTS Yes (both teams score): 37.2%; BTTS No (at least one team does not score): 62.8%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Hamburger SV win | 55.4% | 1.81 |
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
| Dc lambda home | 1.4371 |
| Dc lambda away | 0.6478 |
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
| Score matrix json | [[0.13303259503818746,0.07182015742508956,0.02608747735054236,0.005633502152910276,0.0009124017458759257,0.00011821803535797055,1.276439166104542e-05,1.1813258731138346e-06,9.566374164964587e-08,6.8860867265564275e-09,4.4610811399565255e-10,2.6273327029554144e-11,1.4184089400084503e-12,7.068475253949035e-14,3.270885492505697e-15],[0.16993644181232959,0.12445524687271871,0.03749003329665225,0.008095845391696239,0.0013112027419585263,0.00016988986793477703,1.83435700567711e-05,1.6976707146547346e-06,1.3747733487358447e-07,9.895921218954827e-09,6.410971755862797e-10,3.775711587273656e-11,2.0383802417783597e-12,1.0158029811249744e-13,4.7005543838460095e-15],[0.12837022387497207,0.08316334188068138,0.02693826194265721,0.005817226196708717,0.0009421576834385809,0.00012207345156556944,1.3180673680460798e-05,1.2198521682249631e-06,9.878360012909682e-08,7.1106610082394735e-09,4.6065693006954646e-10,2.713017269232094e-11,1.4646671678647385e-12,7.298997728583015e-14,3.377558090327348e-15],[0.06149315631025487,0.03983771490912669,0.012904228896412916,0.0027866244134210163,0.00045132155999840027,5.8476815042132533e-05,6.313934824141589e-06,5.843454797517566e-07,4.732028332009937e-08,3.406218168434269e-09,2.2066837426223138e-10,1.2996159854936318e-11,7.01619147939842e-13,3.4964370605842587e-14,1.617950809198203e-15],[0.022092788492059458,0.014312587974078764,0.0046361321611658665,0.0010011569980552947,0.000162147340699898,2.100910058831489e-05,2.2684219674563423e-06,2.099391520141189e-07,1.7000867633150635e-08,1.2237598794466005e-09,7.928003719414039e-11,4.6691604092571286e-12,2.520723340205084e-13,1.2561730294921324e-14,5.812849292988941e-16],[0.006349861775086396,0.004113693267458245,0.0013325071393779308,0.00028775039217419094,4.660404009264174e-05,6.038390527417303e-06,6.519849654150457e-07,6.034025976157968e-08,4.8863528280211e-09,3.5173043380989395e-10,2.2786497860486778e-11,1.3420000474428478e-12,7.245008835932728e-14,3.610465517167954e-15,1.6707166477945896e-16],[0.0015208863508106318,0.0009852907297046964,0.00031915528123602996,6.892049928003021e-05,1.1162360848172304e-05,1.446284353786305e-06,1.56160097645589e-07,1.4452389788359745e-08,1.170354187950982e-09,8.424467096984826e-11,5.45770519206593e-12,3.2142897392680287e-13,1.735287387404994e-14,8.647601978798159e-16,4.0016148944727416e-17],[0.0003122356324790944,0.00020227867388063602,6.552208917034515e-05,1.4149272673796668e-05,2.291615542168094e-06,2.969199570424132e-07,3.205942826061871e-08,2.9670534317029823e-09,2.402719176910621e-10,1.7295301591235698e-11,1.1204584955482466e-12,6.598887478847381e-14,3.562518360761175e-15,1.7753394077331056e-16,8.215253932994445e-18],[5.608880891754347e-05,3.6336563502708876e-05,1.1770136259511625e-05,2.5417209593332914e-06,4.116570079993831e-07,5.333755984904183e-08,5.759032469927762e-09,5.329900743793957e-10,4.3161523790940256e-11,3.106861502064648e-12,2.012748575742764e-13,1.1853987833826827e-14,6.399571055214283e-16,3.189151475554094e-17,1.47575664058033e-18],[8.956069379925674e-06,5.802098315846868e-06,1.879415145119858e-06,4.058533189689489e-07,6.573198460668195e-08,8.516759328339794e-09,9.19582629000793e-10,8.510603411049718e-11,6.89188465712036e-12,4.960930300234613e-13,3.213888159971338e-14,1.8928042780266912e-15,1.021861641892279e-16,5.0923281184566374e-18,2.3564377842920214e-19],[1.2870671040699927e-06,8.338133125279992e-07,2.7008873039734935e-07,5.8324744233602084e-08,9.446272855157091e-09,1.2239343287533091e-09,1.3215223119128444e-10,1.2230496684963004e-11,9.904253362648618e-13,7.129299611420643e-14,4.618644129902304e-15,2.7201286829594935e-16,1.4685063819831843e-17,7.318130003645161e-19,3.386411411403126e-20],[1.681482091901658e-07,1.0893310446451952e-07,3.528560103443531e-08,7.619805729897134e-09,1.2341033805413468e-09,1.5990026075209575e-10,1.7264959181250918e-11,1.5978468477514215e-12,1.2939360046020386e-13,9.314036219632374e-15,6.034003486484184e-16,3.5536979024643757e-17,1.9185224883299778e-18,9.560732698726774e-20,4.424159491047109e-21],[2.0136998672470716e-08,1.3045549462315865e-08,4.225713164653268e-09,9.12528409350418e-10,1.4779305860788284e-10,1.9149245501931823e-11,2.0676072721055423e-12,1.91354044190818e-13,1.5495846035128166e-14,1.1154251115333947e-15,7.226167961122839e-17,4.2558175486338965e-18,2.297573372126371e-19,1.1449688497388307e-20,5.298260042559214e-22],[2.2260511036692257e-09,1.4421245316095869e-09,4.671328437254065e-10,1.0087575143663579e-10,1.6337831996706488e-11,2.1168596064061876e-12,2.285643220663898e-13,2.11532953937607e-14,1.712993367573834e-15,1.233050337329456e-16,7.988191004425903e-18,4.704607426976092e-19,2.5398599979921464e-20,1.2657095593458101e-21,5.856978890994982e-23],[2.285024367252956e-10,1.4803297596849857e-10,4.795082776389531e-11,1.0354818436904863e-11,1.6770659109767973e-12,2.1729401336378277e-13,2.3461952178253283e-14,2.171369531578609e-15,1.7583745401877963e-16,1.2657167044382242e-17,8.199816736146388e-19,4.829243403837413e-20,2.607146787985635e-21,1.299241145094544e-22,6.012143864240051e-24]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.11560041425980364, "-10": 4.85365442691789e-10, "-11": 2.838631519942753e-11, "-12": 1.523366796211275e-12, "-13": 7.538530692333635e-14, "-14": 3.270885492505697e-15, "-2": 0.035186287190799206, "-3": 0.007073307192140442, "-4": 0.001096073991093321, "-5": 0.00013783002473768767, "-6": 1.456433283356681e-05, "-7": 1.326139279853394e-06, "-8": 1.0603357168134088e-07, "-9": 7.555028422784928e-09, "0": 0.2873810731690251, "1": 0.2670532525113077, "10": 1.4003284745165134e-06, "11": 1.81671246314644e-07, "12": 2.16270740318442e-08, "13": 2.3740840796377244e-09, "14": 2.285024367252956e-10, "2": 0.17314328646338237, "3": 0.07720951780803725, "4": 0.026540206620960554, "5": 0.007403283288297746, "6": 0.0017353506225318005, "7": 0.0003505111893545185, "8": 6.216876570289777e-05, "9": 9.82609737702347e-06} |
| Raw goal margin distribution | {"-1": 0.11560041425980364, "-10": 4.85365442691789e-10, "-11": 2.838631519942753e-11, "-12": 1.523366796211275e-12, "-13": 7.538530692333635e-14, "-14": 3.270885492505697e-15, "-2": 0.035186287190799206, "-3": 0.007073307192140442, "-4": 0.001096073991093321, "-5": 0.00013783002473768767, "-6": 1.456433283356681e-05, "-7": 1.326139279853394e-06, "-8": 1.0603357168134088e-07, "-9": 7.555028422784928e-09, "0": 0.2873810731690251, "1": 0.2670532525113077, "10": 1.4003284745165134e-06, "11": 1.81671246314644e-07, "12": 2.16270740318442e-08, "13": 2.3740840796377244e-09, "14": 2.285024367252956e-10, "2": 0.17314328646338237, "3": 0.07720951780803725, "4": 0.026540206620960554, "5": 0.007403283288297746, "6": 0.0017353506225318005, "7": 0.0003505111893545185, "8": 6.216876570289777e-05, "9": 9.82609737702347e-06} |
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
| Unanchored p over 2 5 | 0.3463 |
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
| Research p home | 0.6206 |
| Research p draw | 0.2532 |
| Research p away | 0.1262 |
| Research p over 1 5 | 0.6841 |
| Research v4 p home | 0.6086 |
| Research v4 p draw | 0.2400 |
| Research v4 p away | 0.1514 |
| Research v4 p over 1 5 | 0.6799 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.4370892514017968, 0.6478398133953513], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "team_news": "dated news leads; absences and tactics require confirmation", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [{"headline": "Schalke 04 and Borussia Dortmund fans clash in the stands before Dortmund win derby", "published_at_utc": "2026-12-06T18:59:43+00:00", "source": "ESPN league news; unconfirmed context lead", "url": "https://www.espn.com/soccer/story/_/id/50703946/schalke-dortmund-rivalry-german-bundesliga"}], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-08T16:36:41.580195+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 5.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-06", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-08T16:36:41.324024+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-08T16:36:41.372814+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/news?limit=20"}, {"observed_at_utc": "2026-12-08T16:36:41.579894+00:00", "reason": null, "status": "available", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=Hamburger+SV_vs_FC+Schalke+04&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 2.056160859256859, "goals_for": 0.4782306508146759, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.42274026854990787, "results": "LLDLLDLLDW", "xg_against": 2.5001285848267627, "xg_for": 1.3107345630820388, "xg_matches": 10}, "venue": {"goals_against": 3.012277573974468, "goals_for": 1.1011880542565662, "last_match": "2026-11-28T00:00:00+00:00", "matches": 5, "points_per_game": 0.6423037207286088, "results": "LLDLW", "xg_against": 2.4342936245566924, "xg_for": 1.4675586117995203, "xg_matches": 5}}, "home": {"all": {"goals_against": 1.6289645832977522, "goals_for": 1.171159725708771, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.6020760033503354, "results": "WDLWLLWWWL", "xg_against": 1.663603136468578, "xg_for": 1.6249377110126684, "xg_matches": 10}, "venue": {"goals_against": 0.4653980386192365, "goals_for": 1.4260297212635418, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 2.391757610413521, "results": "DWWW", "xg_against": 1.5390941745499125, "xg_for": 1.4049123225142472, "xg_matches": 4}}}, "goal_rates": [1.6605362217495705, 0.6865407371217943], "h2h": [], "margin_distribution": {"-1": 0.09205508279374196, "-10": 5.725460123474091e-10, "-11": 3.5430405032665965e-11, "-12": 2.012416328223931e-12, "-13": 1.0561221679584054e-13, "-14": 5.138376194279421e-15, "-15": 2.1856870813684966e-16, "-2": 0.027308572012150024, "-3": 0.005733195122925808, "-4": 0.0009327479701440956, "-5": 0.00012350234971935756, "-6": 1.3765270564657543e-05, "-7": 1.3235307943722896e-06, "-8": 1.1183341688216693e-07, "-9": 8.425273674219345e-09, "0": 0.25320319489851706, "1": 0.27268176949927897, "10": 4.763143279411164e-06, "11": 7.129210038970446e-07, "12": 9.794114270164271e-08, "13": 1.2432072504544391e-08, "14": 1.4629763791108686e-09, "15": 1.5051557568407152e-10, "2": 0.19396613448844977, "3": 0.09849307215828235, "4": 0.03875746069712385, "5": 0.012412185702848924, "6": 0.003346107102101045, "7": 0.0007781640755889046, "8": 0.00015903428575506589, "9": 2.8979122232747786e-05}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.8854985959458164, 0.6908543332982359], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-11", "group": "blend", "margin_distribution": {"-1": 0.07622437152876406, "-10": 4.756756910037113e-10, "-11": 2.9585230098658534e-11, "-12": 1.68925129534949e-12, "-13": 8.913704718033216e-14, "-14": 4.3712912739286565e-15, "-15": 1.9967352393259862e-16, "-16": 7.972517447335026e-18, "-2": 0.022343425022637864, "-3": 0.004668401446593505, "-4": 0.000758869649073028, "-5": 0.00010061358468824685, "-6": 1.1243955352161904e-05, "-7": 1.0849113661348698e-06, "-8": 9.20476503573237e-08, "-9": 6.96607025241589e-09, "0": 0.22455186875772382, "1": 0.26364959362608315, "10": 1.3686439376122195e-05, "11": 2.3232406554303345e-06, "12": 3.6203723186725977e-07, "13": 5.213830947715348e-08, "14": 6.978276534895725e-09, "15": 8.699587081248756e-10, "16": 9.480109697406881e-11, "2": 0.20883892470826068, "3": 0.11908844482454656, "4": 0.052833373235661445, "5": 0.019117782042927422, "6": 0.0058309554505534735, "7": 0.001535516888419096, "8": 0.00035555989774976513, "9": 7.343915022568585e-05}, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.941739189494878, 0.6919327323423463]}, "observed_at_utc": "2026-12-08T16:36:41.580195+00:00", "p_over_1_5": 0.6840593927631236, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.11092489417056277, "-10": 6.798215159085353e-10, "-11": 4.2068848859513646e-11, "-12": 2.3894741896519527e-12, "-13": 1.2540032726146033e-13, "-14": 6.101131818876032e-15, "-15": 2.5952099445520797e-16, "-2": 0.03242526263781295, "-3": 0.006807399432382901, "-4": 0.0011075129777328857, "-5": 0.00014664245806245317, "-6": 1.6344410580714055e-05, "-7": 1.571515112458489e-06, "-8": 1.327871670651589e-07, "-9": 1.0003881256056384e-08, "0": 0.23999772827925261, "1": 0.26829406429130886, "10": 4.658169850178921e-06, "11": 6.972091602340049e-07, "12": 9.578264840298143e-08, "13": 1.2158085935862538e-08, "14": 1.4307342989566004e-09, "15": 1.4719840985353293e-10, "2": 0.18969137534354066, "3": 0.09632241405845886, "4": 0.037903297108281754, "5": 0.012138637413187452, "6": 0.003272363291243159, "7": 0.000761014360216495, "8": 0.0001555293787300407, "9": 2.8340460395708126e-05}, "p_over_1_5": 0.67985765164309, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
