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

## 2026-12-11 — Hamburger SV vs Schalke 04

Research leans **Hamburger SV win** at **67.1%**. Cagey leans **Hamburger SV win** at **41.3%**. The two views agree on the lean.

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

| Measure | Research | Cagey |
| --- | --- | --- |
| Hamburger SV win | 67.1% | 41.3% |
| Draw | 22.5% | 27.5% |
| Schalke 04 win | 10.4% | 31.1% |
| Hamburger SV expected goals | 1.92 | 1.52 |
| Schalke 04 expected goals | 0.66 | 1.30 |
| Expected total goals | 2.58 | 2.82 |
| Most likely score | 1-0 | 1-1 |
| Most likely score probability | 14.5% | 13.0% |
| Over 1.5 | 73.3% | 78.5% |
| Under 1.5 | 26.7% | 21.5% |
| Over 2.5 | 47.5% | 53.5% |
| Under 2.5 | 52.5% | 46.5% |
| Over 3.5 | 26.1% | 31.2% |
| Under 3.5 | 73.9% | 68.8% |
| BTTS Yes | 42.6% | 58.6% |
| BTTS No | 57.4% | 41.4% |
| Double Chance 1X | 89.6% | 68.9% |
| Double Chance X2 | 32.9% | 58.7% |

_Cagey Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey tier prices Over 1.5; its other figures from the corrected grid._

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-0 (14.50%) | 1-1 (13.01%) |
| 2 | 2-0 (13.82%) | 2-1 (9.20%) |
| 3 | 1-1 (10.48%) | 1-0 (8.17%) |
| 4 | 2-1 (9.55%) | 1-2 (7.78%) |
| 5 | 3-0 (8.68%) | 0-0 (7.00%) |

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Hamburger SV -0.25 | 2.03 | 68.5% | 41.3% |
| Schalke 04 +0.25 | 1.88 | 39.0% | 58.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.88 | 39.0% | 58.7% | -19.7 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 2.03 | 68.5% | 41.3% | +27.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Home win | 2.34 | 69.2% | 41.3% | +27.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Away win | 3.08 | 11.3% | 31.1% | -19.8 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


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
| Training as of utc | 2026-12-09T08:48:22.564293+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 108, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.', 'api_football': {'status': 'AVAILABLE', 'matched_results': 254, 'added_results': 2, 'conflicts': 0, 'unmapped': 668, 'ambiguous': 0, 'excluded_phase': 0, 'source': 'api-football', 'usage': 'supplementary_cached_observations'}} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-09', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1637, 'tune_start_date': '2025-12-10', 'audit_start_date': '2026-06-10', 'training_shot_matches': 1340, 'tuning_matches': 189, 'audit_matches': 100, 'audit_matchdays': 36, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.7229923649577055, 'audit_candidate_poisson_score': 0.7113271498853153, 'audit_gain': 0.011665215072390156, 'audit_gain_lower95': -0.006858637051343828, 'audit_baseline_briers': [0.5851533943539027, 0.15645535767612623, 0.2694953641904761, 0.23180495838164547], 'audit_candidate_briers': [0.5824623982913686, 0.15532908858648337, 0.2643540414670875, 0.23362365425776294], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1628.164 |
| Base scoring parameter | 0.242 |
| Home-advantage parameter | 0.240 |
| Dixon-Coles low-score adjustment | -0.075 |
| Xi per day | 0.0014 |
| Elo ratings | {'version': 'venue-elo-v1', 'teams': 27, 'matches': 1640, 'k_factor': 20.0, 'home_advantage': 60.0, 'venue_weight': 0.5, 'season_regression': 0.2, 'last_match_date': '2026-12-06'} |
| Training data health | {'training_end': '2026-12-06', 'days_since_latest_result': 3, 'status': 'RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED'} |
| Training source | Football-Data.co.uk |
| Fixture provider mode | auto |
| Fixture sources | ['The Odds API'] |
| The odds api enabled | 1.00 |
| Odds regions | — |
| Live odds matched | 1.00 |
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
| Totals anchor fixtures | {'NOT_ANCHORED_PINNACLE_NO_2_5_LINE': 1} |
| Shot features applied fixtures | 0 |
| Goal rate features used | {'none': 1} |
| Legacy comparison status | {'None': 1} |
| Goal market validation | SKIPPED: not required by 48h-ah-price-edge-cagey-v28 |

</details>

### 2026-12-11 — Hamburger SV vs Schalke 04

The model's most likely 1X2 outcome is **Hamburger SV win** at **45.8%**. Expected goals are 1.44 for Hamburger SV and 0.65 for Schalke 04 (2.09 combined). The most likely exact score is 1-0 at 14.1%. Goal-market probabilities: at least one goal: 87.3%; Over 2.5 goals: 34.3%; Under 3.5 goals: 85.0%; Double Chance 1X: 73.2%; Double Chance X2: 54.2%; Double Chance 12 (either team wins): 72.6%; Under 4.5 goals: 94.2%; BTTS Yes (both teams score): 37.4%; BTTS No (at least one team does not score): 62.6%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Hamburger SV win | 45.8% | 2.18 |
| Draw | 27.4% | 3.65 |
| Schalke 04 win | 26.8% | 3.73 |

| Measure | Benchmark estimate |
| --- | --- |
| Hamburger SV expected goals | 1.44 |
| Schalke 04 expected goals | 0.65 |
| Expected total goals | 2.09 |
| Over 0.5 | 87.3% |
| Under 0.5 | 12.7% |
| Over 1.5 | 61.2% |
| Under 1.5 | 38.8% |
| Over 2.5 | 34.3% |
| Under 2.5 | 65.7% |
| Over 3.5 | 15.0% |
| Under 3.5 | 85.0% |
| Over 4.5 | 5.8% |
| Under 4.5 | 94.2% |

| Rank | Score | Benchmark probability |
| --- | --- | --- |
| 1 | 1-0 | 14.06% |
| 2 | 0-0 | 12.69% |
| 3 | 0-1 | 12.09% |
| 4 | 1-1 | 11.88% |
| 5 | 2-0 | 10.62% |

| Selection | Benchmark | Market fair | Best quoted odds | Benchmark EV (display only) |
| --- | --- | --- | --- | --- |
| Hamburger SV win | 45.8% | 41.7% | 2.34 | +7.2% |
| Draw | 27.4% | 26.9% | 3.59 | -1.6% |
| Schalke 04 win | 26.8% | 31.4% | 3.08 | -17.5% |

<details>
<summary>Additional technical details (forecast row)</summary>

| Field | Value |
| --- | --- |
| Kickoff utc | 2026-12-11T19:30:00+00:00 |
| Fixture id | 1,641,404,067 |
| Odds source | — |
| Odds match method | — |
| Odds event id | 1641404067.00 |
| Odds last update utc | — |
| Odds h2h last update utc | — |
| Market best home last update utc | 2026-12-09T08:48:15Z |
| Market best draw last update utc | 2026-12-09T08:48:15Z |
| Market best away last update utc | 2026-12-09T08:48:15Z |
| Odds bookmakers 1x2 | 1.00 |
| Odds bookmakers ou25 | 0.00 |
| Best home bookmaker | Pinnacle |
| Best draw bookmaker | Pinnacle |
| Best away bookmaker | Pinnacle |
| Matched home-team name | Hamburg |
| Matched away-team name | Schalke 04 |
| Home-name matching confidence | 100/100 |
| Away-name matching confidence | 100/100 |
| Dc lambda home | 1.4372 |
| Dc lambda away | 0.6481 |
| Shot features applied | 0 |
| Shot features status | BASELINE_RETAINED_AUDIT_NOT_IMPROVED |
| Shot features version | football-data-lagged-shot-strength-v1 |
| Shot features weight | 0 |
| Goal rate features used | none |
| Score engine version | dc-positive-tail-bounded-v1 |
| Score grid max goals | 14 |
| Score grid omitted mass | 0 |
| P btts yes | 37.4% |
| P btts no | 62.6% |
| Fair Over 0.5 odds | 1.15 |
| Fair Under 0.5 odds | 7.88 |
| Fair Over 1.5 odds | 1.63 |
| Fair Under 1.5 odds | 2.58 |
| Fair Over 2.5 odds | 2.92 |
| Fair Under 2.5 odds | 1.52 |
| Fair Over 3.5 odds | 6.64 |
| Fair Under 3.5 odds | 1.18 |
| Fair Over 4.5 odds | 17.14 |
| Fair Under 4.5 odds | 1.06 |
| Score matrix json | [[0.1268855180898738,0.12086370342743225,0.04391166349263992,0.009486188541378018,0.001536968185986416,0.00019921773171008216,2.151839412897961e-05,1.992255043544699e-06,1.6139425265178104e-07,1.1621941175956643e-08,7.532025647154637e-10,4.43764158049921e-11,2.3966471185229753e-12,1.1947962704331423e-13,5.5309399054391564e-15],[0.14058615549417897,0.11875527411504729,0.06311022177928995,0.01363363204827962,0.0022089439426856085,0.00028631744348964807,3.092642177041858e-05,2.8632861440124885e-06,2.3195721292735535e-07,1.6703154168673714e-08,1.0825092270050366e-09,6.37781678139443e-11,3.444481924535444e-12,1.7171715123191045e-13,7.949114570407846e-15],[0.10620247222544485,0.06882841106166883,0.025718885618013654,0.009797186826779842,0.0015873566500648976,0.0002057489505144763,2.2223860149344112e-05,2.057569779797615e-06,1.6668545423706188e-07,1.2002958669230958e-08,7.778958021695803e-10,4.5831266630213644e-11,2.4752195758721725e-12,1.233966859325446e-13,5.712268035251157e-15],[0.05087836991023361,0.03297359548180268,0.01068487454409254,0.0026617212476024756,0.0007604542260563449,9.856805584239335e-05,1.0646774541287223e-05,9.85719015565247e-07,7.9853924504939e-08,5.750251932874157e-09,3.7266618700161845e-10,2.1956363992324086e-11,1.1858023128025017e-12,5.911559402539726e-14,2.7365736412139764e-15],[0.018280708093316632,0.011847484006532537,0.003839098479351586,0.0008293562372136261,0.00015495140649383944,3.541571515281773e-05,3.825409066132032e-06,3.541709692620335e-07,2.8691687382203536e-08,2.066077927287501e-09,1.3389976512308932e-10,7.888968959549e-12,4.260613296960625e-13,2.124036049205135e-14,9.832568142249981e-16],[0.0052546382910091645,0.0034054612542937807,0.0011035170940632826,0.00023839158848246465,3.862460520430353e-05,5.773091593820863e-06,1.0995821854964082e-06,1.0180351478444652e-07,8.247188149528529e-09,5.938770059406423e-10,3.8488379628475695e-11,2.267618855890174e-12,1.2246780408674145e-13,6.105365885535673e-15,2.826290360060655e-16],[0.001258668584225239,0.0008157263846133656,0.0002643307153661815,5.710307475965261e-05,9.251935995659712e-06,1.1992113563491017e-06,1.4936845231025026e-07,2.4385481688080856e-08,1.9754883318548363e-09,1.422541931288051e-10,9.219305233432772e-12,5.4317356530312e-13,2.9335297511682515e-14,1.462447424492164e-15,6.769948165973166e-17],[0.00025842419328456,0.00016748128580201094,5.427119794277165e-05,1.172414741559197e-05,1.8995660382438585e-06,2.462167017006774e-07,2.659496211935056e-08,2.8393291093127183e-09,4.0559841160799995e-10,2.9206993454345965e-11,1.892866436370544e-12,1.1152196232287783e-13,6.022991825831177e-15,3.0026315158100347e-16,1.3899754194999635e-17],[4.642618513546029e-05,3.0088193688611815e-05,9.749879263200034e-06,2.106255732304232e-06,3.4125908819780485e-07,4.423309610184632e-08,4.77781363784291e-09,4.4234821892634206e-10,4.1322700431459075e-11,5.247067885275499e-12,3.400554974931147e-13,2.0035040851498694e-14,1.082036979670467e-15,5.394259913314904e-17,2.4971058374703627e-18],[7.413790443059694e-06,4.804779073850296e-06,1.5569567366259464e-06,3.3634765753927574e-07,5.449561189027612e-08,7.063576388841235e-09,7.629683331423445e-10,7.063851980109667e-11,5.722485757366456e-12,4.751783113793043e-13,5.4303410673705083e-14,3.1993926263327663e-15,1.7279032071043217e-16,8.61408545113655e-18,3.987624513866445e-19],[1.065516361422061e-06,6.905469955653298e-07,2.2376716601886924e-07,4.8340175647880375e-08,7.832156376790145e-09,1.0151832952751688e-09,1.0965446736778503e-10,1.0152229034901344e-11,8.224405922056595e-13,5.922364660627612e-14,4.425980985043378e-15,4.598194696967661e-16,2.4833574030229477e-17,1.2380237959741622e-18,5.731048369069985e-20],[1.392153919323204e-07,9.022364565759475e-08,2.9236372942528624e-08,6.315901606536835e-09,1.023312976832049e-09,1.3263910855977498e-10,1.4326940631265621e-11,1.3264428358417613e-12,1.0745624706517998e-13,7.737885097278301e-15,5.014820512773629e-16,3.4070390191667145e-17,3.2446388125702884e-18,1.6175440773903973e-19,7.487920165001837e-21],[1.6673463572709927e-08,1.0805850189326264e-08,3.501563961349888e-09,7.564390251949116e-10,1.2255952022162394e-10,1.5885839304056783e-11,1.7159002277558254e-12,1.5886459103201425e-13,1.2869753812656117e-14,9.267462707141363e-16,6.006119437142321e-17,3.538623817853826e-18,2.203776507713242e-19,1.9372902577276066e-20,8.968086242016534e-22],[1.8433265967445439e-09,1.1946354737610641e-09,3.87113688287465e-10,8.362774584157213e-11,1.3549507714674067e-11,1.7562511815904844e-12,1.8970050903876232e-13,1.756319703181273e-14,1.4228093277063375e-15,1.0245597993432017e-16,6.640035919009365e-18,3.9121082256717493e-19,2.1128211317488792e-20,1.214601403036324e-21,9.91462380909566e-23],[1.892317782035134e-10,1.2263860099672373e-10,3.974022385991183e-11,8.585037009014234e-12,1.3909621025152094e-12,1.8029281118784057e-13,1.9474229208711117e-14,1.802998454608192e-15,1.4606241758889361e-16,1.0517901333814342e-17,6.816512095623357e-19,4.0160826484892854e-20,2.168974833287277e-21,1.0812952067270064e-22,5.772057396514294e-24]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.19456810635327862, "-10": 8.195160509561198e-10, "-11": 4.79470309891013e-11, "-12": 2.574076537790137e-12, "-13": 1.2742874161372208e-13, "-14": 5.5309399054391564e-15, "-2": 0.05923514946444635, "-3": 0.01191189077144407, "-4": 0.0018465245035372796, "-5": 0.0002322836823003611, "-6": 2.455425217618407e-05, "-7": 2.2365958942413977e-06, "-8": 1.788976912210117e-07, "-9": 1.2751488994894224e-08, "0": 0.27418227581820864, "1": 0.22096864819680714, "10": 1.1593265897489498e-06, "11": 1.5041694084694317e-07, "12": 1.79078392703309e-08, "13": 1.9659651977412676e-09, "14": 1.892317782035134e-10, "2": 0.14326306077706136, "3": 0.06388841865795238, "4": 0.021962572644050653, "5": 0.00612679765458003, "6": 0.001436244063477084, "7": 0.00029011872327576525, "8": 5.146117161218163e-05, "9": 8.13434398039327e-06} |
| Raw goal margin distribution | {"-1": 0.11563671358332708, "-10": 4.870589771238487e-10, "-11": 2.8496125051402526e-11, "-12": 1.5298383528569735e-12, "-13": 7.573410243051105e-14, "-14": 3.287176535143805e-15, "-2": 0.035204937443594174, "-3": 0.007079535938291479, "-4": 0.0010974359011976763, "-5": 0.00013805202786666674, "-6": 1.4593208924975162e-05, "-7": 1.329265128142003e-06, "-8": 1.0632339219502311e-07, "-9": 7.578530255036754e-09, "0": 0.28734314817969436, "1": 0.26703821063698074, "10": 1.4010335882341967e-06, "11": 1.8177723881209254e-07, "12": 2.1641429198881784e-08, "13": 2.375847582286073e-09, "14": 2.2868454805458862e-10, "2": 0.17313185247080795, "3": 0.0772084598338617, "4": 0.02654153042846344, "5": 0.007404168401105971, "6": 0.0017356853466710417, "7": 0.0003506053250904812, "8": 6.219026679459107e-05, "9": 9.830266324909806e-06} |
| Research history json | {"away": [{"away": "Dortmund", "away_goals": 1.0, "away_xg": 2.18, "date": "2026-12-06T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.42, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 1.29, "date": "2026-11-28T00:00:00+00:00", "home": "Paderborn", "home_goals": 8.0, "home_xg": 4.93, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.46, "date": "2026-11-21T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 2.6, "date": "2026-11-08T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 1.9, "source": "pipeline training history"}, {"away": "RB Leipzig", "away_goals": 2.0, "away_xg": 3.66, "date": "2026-10-31T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.49, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 0.0, "away_xg": 0.61, "date": "2026-10-24T00:00:00+00:00", "home": "FC Koln", "home_goals": 0.0, "home_xg": 1.24, "source": "pipeline training history"}, {"away": "Mainz", "away_goals": 1.0, "away_xg": 1.94, "date": "2026-10-17T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 0.43, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 1.0, "away_xg": 0.32, "date": "2026-10-11T00:00:00+00:00", "home": "Freiburg", "home_goals": 2.0, "home_xg": 1.15, "source": "pipeline training history"}, {"away": "Elversberg", "away_goals": 0.0, "away_xg": 1.01, "date": "2026-09-20T00:00:00+00:00", "home": "Schalke 04", "home_goals": 0.0, "home_xg": 1.01, "source": "pipeline training history"}, {"away": "Schalke 04", "away_goals": 3.0, "away_xg": 2.51, "date": "2026-09-11T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": 1.95, "source": "pipeline training history"}], "h2h": [], "home": [{"away": "Hamburg", "away_goals": 2.0, "away_xg": 3.5, "date": "2026-12-05T00:00:00+00:00", "home": "Union Berlin", "home_goals": 1.0, "home_xg": 2.3, "source": "pipeline training history"}, {"away": "Bayern Munich", "away_goals": 0.0, "away_xg": 0.47, "date": "2026-11-28T00:00:00+00:00", "home": "Hamburg", "home_goals": 0.0, "home_xg": 0.55, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.54, "date": "2026-11-22T00:00:00+00:00", "home": "Werder Bremen", "home_goals": 4.0, "home_xg": 1.52, "source": "pipeline training history"}, {"away": "M'gladbach", "away_goals": 1.0, "away_xg": 2.22, "date": "2026-11-06T00:00:00+00:00", "home": "Hamburg", "home_goals": 3.0, "home_xg": 2.27, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 1.0, "away_xg": 1.06, "date": "2026-11-01T00:00:00+00:00", "home": "Ein Frankfurt", "home_goals": 3.0, "home_xg": 1.95, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 0.46, "date": "2026-10-24T00:00:00+00:00", "home": "Paderborn", "home_goals": 1.0, "home_xg": 1.37, "source": "pipeline training history"}, {"away": "Stuttgart", "away_goals": 0.0, "away_xg": 2.28, "date": "2026-10-17T00:00:00+00:00", "home": "Hamburg", "home_goals": 1.0, "home_xg": 1.5, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 3.0, "away_xg": 1.28, "date": "2026-10-10T00:00:00+00:00", "home": "Hoffenheim", "home_goals": 2.0, "home_xg": 0.93, "source": "pipeline training history"}, {"away": "FC Koln", "away_goals": 1.0, "away_xg": 1.41, "date": "2026-09-19T00:00:00+00:00", "home": "Hamburg", "home_goals": 2.0, "home_xg": 1.45, "source": "pipeline training history"}, {"away": "Hamburg", "away_goals": 0.0, "away_xg": 1.1, "date": "2026-09-13T00:00:00+00:00", "home": "RB Leipzig", "home_goals": 5.0, "home_xg": 2.43, "source": "pipeline training history"}], "teams": {"away": "Schalke 04", "home": "Hamburg"}} |
| Unadjusted home-win probability | 55.3% |
| Unadjusted draw probability | 28.7% |
| Unadjusted away-win probability | 15.9% |
| Raw p over 1 5 | 62.5% |
| Raw p under 3 5 | 84.1% |
| Raw p btts yes | 37.2% |
| P home draw | 73.2% |
| P draw away | 54.2% |
| P home away | 72.6% |
| Raw p home draw | 84.1% |
| Raw p draw away | 44.7% |
| Raw p home away | 71.3% |
| Market blending weight | 70.0% |
| Market blend applied | Yes |
| Totals anchor applied | 0 |
| Totals anchor status | NOT_ANCHORED_PINNACLE_NO_2_5_LINE |
| Unanchored p over 2 5 | 0.3428 |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Bet365 pinnacle quotes | [] |
| Asian handicap offers | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "line": 0.25, "market_key": "spreads", "opposite_price": 2.03, "price": 1.8772, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "line": -0.25, "market_key": "spreads", "opposite_price": 1.8772, "price": 2.03, "quote_source": "The Odds API", "side": "home"}] |
| Price edge quotes | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "market": "h2h", "market_key": "h2h", "point": null, "prices": {"away": 3.08, "draw": 3.59, "home": 2.34}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "market": "totals", "market_key": "totals", "point": 2.75, "prices": {"over": 2.01, "under": 1.8772}}] |
| 1X2 market source | The Odds API / Pinnacle |
| Reference home odds | 2.34 |
| Reference draw odds | 3.59 |
| Reference away odds | 3.08 |
| Market reference 1x2 last update utc | 2026-12-09T08:48:15Z |
| Market reference home last update utc | 2026-12-09T08:48:15Z |
| Market reference draw last update utc | 2026-12-09T08:48:15Z |
| Market reference away last update utc | 2026-12-09T08:48:15Z |
| O/U 2.5 market source | The Odds API / unavailable reference |
| Home probability edge | +4.1% |
| Draw probability edge | +0.6% |
| Away probability edge | -4.7% |
| Raw edge prob home | 0.1364 |
| Raw ev home | 0.2952 |
| Raw edge prob draw | 0.0188 |
| Raw ev draw | 0.0316 |
| Raw edge prob away | -0.1552 |
| Raw ev away | -0.5097 |
| Count model | {"corners": {"alpha": 0.011621569577854556, "mu": 9.75685973550659, "version": "count-markets-nb2-v1"}} |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-06 |
| Elo home rating | 1,443.8550 |
| Elo away rating | 1,404.4844 |
| Elo rating diff | 99.3705 |
| Elo home expectancy | 0.6392 |
| Odds schedule provider | — |
| Odds provider | — |
| Research p home | 0.6713 |
| Research p draw | 0.2245 |
| Research p away | 0.1041 |
| Research p over 1 5 | 0.7326 |
| Research model | C6S2 |
| C6 research p home | 0.6206 |
| C6 research p draw | 0.2532 |
| C6 research p away | 0.1262 |
| C6 research p over 1 5 | 0.6841 |
| Research v4 p home | 0.6085 |
| Research v4 p draw | 0.2400 |
| Research v4 p away | 0.1515 |
| Research v4 p over 1 5 | 0.6799 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.4372086311389214, 0.6480867122900965], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "team_news": "dated news leads; absences and tactics require confirmation", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [{"headline": "Schalke 04 and Borussia Dortmund fans clash in the stands before Dortmund win derby", "published_at_utc": "2026-12-06T18:59:43+00:00", "source": "ESPN league news; unconfirmed context lead", "url": "https://www.espn.com/soccer/story/_/id/50703946/schalke-dortmund-rivalry-german-bundesliga"}], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-09T08:48:56.286869+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 5.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-06", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-09T08:48:56.118428+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-09T08:48:56.154519+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/news?limit=20"}, {"observed_at_utc": "2026-12-09T08:48:56.286303+00:00", "reason": null, "status": "available", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=Hamburger+SV_vs_Schalke+04&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 2.056160859256859, "goals_for": 0.4782306508146759, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.42274026854990787, "results": "LLDLLDLLDW", "xg_against": 2.5001285848267627, "xg_for": 1.3107345630820388, "xg_matches": 10}, "venue": {"goals_against": 3.012277573974468, "goals_for": 1.1011880542565662, "last_match": "2026-11-28T00:00:00+00:00", "matches": 5, "points_per_game": 0.6423037207286088, "results": "LLDLW", "xg_against": 2.4342936245566924, "xg_for": 1.4675586117995203, "xg_matches": 5}}, "home": {"all": {"goals_against": 1.6289645832977522, "goals_for": 1.171159725708771, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.6020760033503354, "results": "WDLWLLWWWL", "xg_against": 1.663603136468578, "xg_for": 1.6249377110126684, "xg_matches": 10}, "venue": {"goals_against": 0.4653980386192365, "goals_for": 1.4260297212635418, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 2.391757610413521, "results": "DWWW", "xg_against": 1.5390941745499125, "xg_for": 1.4049123225142472, "xg_matches": 4}}}, "goal_rates": [1.660621492990374, 0.6867170934751836], "h2h": [], "margin_distribution": {"-1": 0.09207207600689012, "-10": 5.739084426376165e-10, "-11": 3.5523745693093453e-11, "-12": 2.0182318403059233e-12, "-13": 1.0594441681556402e-13, "-14": 5.15584673865016e-15, "-15": 2.1936340461985984e-16, "-2": 0.027319437659418532, "-3": 0.005736810843363546, "-4": 0.0009335615017062221, "-5": 0.0001236404937629169, "-6": 1.3784099696446162e-05, "-7": 1.3256737572784871e-06, "-8": 1.1204273794575926e-07, "-9": 8.443179850135537e-09, "0": 0.2531971701958651, "1": 0.27266553876065097, "10": 4.7645025710979416e-06, "11": 7.131592198235323e-07, "12": 9.797868335266558e-08, "13": 1.243745198230658e-08, "14": 1.463679999034749e-09, "15": 1.50592420511934e-10, "2": 0.19395649772180906, "3": 0.09849085440766218, "4": 0.03875797741439201, "5": 0.012412855476837731, "6": 0.0033464332791786856, "7": 0.0007782752522487037, "8": 0.00015906442923774278, "9": 2.89859938445988e-05}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.8855954193711073, 0.6910317977141924], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-11", "group": "blend", "margin_distribution": {"-1": 0.07623894200547753, "-10": 4.768040580652652e-10, "-11": 2.9662940154927156e-11, "-12": 1.6941191731778005e-12, "-13": 8.941668095272796e-14, "-14": 4.386122383024708e-15, "-15": 2.0040178071910054e-16, "-16": 8.003464811536661e-18, "-2": 0.02235236103905593, "-3": 0.004671342280433205, "-4": 0.0007595295236522895, "-5": 0.00010072572155497763, "-6": 1.1259278715600004e-05, "-7": 1.0866616070157324e-06, "-8": 9.22193387349632e-08, "-9": 6.980826209132039e-09, "0": 0.22454884796194138, "1": 0.2636356333604737, "10": 1.3690246662056072e-05, "11": 2.3239993822332494e-06, "12": 3.621731521563833e-07, "13": 5.216044926237938e-08, "14": 6.981584617198993e-09, "15": 8.704129015120671e-10, "16": 9.485326092075164e-11, "2": 0.20882903050421234, "3": 0.11908570760003641, "4": 0.052833951593994795, "5": 0.019118741613509425, "6": 0.005831495827969111, "7": 0.0015357276557588576, "8": 0.0003556250693545047, "9": 7.345606733623604e-05}, "p_over_1_5": 0.7325727376661363, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "research_view": "C6S2", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.9418389009662906, 0.6921104737739446]}, "observed_at_utc": "2026-12-09T08:48:56.286869+00:00", "p_over_1_5": 0.6841175275624464, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.11094096108869443, "-10": 6.814131280145779e-10, "-11": 4.2178063386340246e-11, "-12": 2.3962875768841974e-12, "-13": 1.257899537532295e-13, "-14": 6.1216413503185684e-15, "-15": 2.604546171632653e-16, "-2": 0.03243692214309914, "-3": 0.00681143180894562, "-4": 0.0011084364958075773, "-5": 0.00014680086464149533, "-6": 1.6366140996031645e-05, "-7": 1.5739993256108339e-06, "-8": 1.3303061405414028e-07, "-9": 1.0024758593250596e-08, "0": 0.2399917123541588, "1": 0.2682777903555307, "10": 4.6594908598774524e-06, "11": 6.97440880095765e-07, "12": 9.581919050982239e-08, "13": 1.2163325125117432e-08, "14": 1.4314198545423883e-09, "15": 1.4727329799309578e-10, "2": 0.18968161205973527, "3": 0.09632007309175805, "4": 0.03790373471623087, "5": 0.012139270737338897, "6": 0.003272676432605977, "7": 0.0007611217268135477, "8": 0.00015555857995771678, "9": 2.8347129919220233e-05}, "p_over_1_5": 0.6799163810613363, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
