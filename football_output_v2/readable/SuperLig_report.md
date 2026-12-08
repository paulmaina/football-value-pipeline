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

## 2026-12-11 — Çorum FK vs Amed SK

Research leans **Amed SK win** at **57.1%**. Cagey leans **Amed SK win** at **36.2%**. The two views agree on the lean.

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6
- **Cagey:** cagey D_pow2 (fit B)

| Measure | Research | Cagey |
| --- | --- | --- |
| Çorum FK win | 23.5% | 35.6% |
| Draw | 19.5% | 28.2% |
| Amed SK win | 57.1% | 36.2% |
| Çorum FK expected goals | 1.72 | 1.38 |
| Amed SK expected goals | 2.61 | 1.39 |
| Expected total goals | 4.33 | 2.77 |
| Most likely score | 1-2 | 1-1 |
| Most likely score probability | 7.8% | 13.4% |
| Over 1.5 | 93.1% | 77.9% |
| Under 1.5 | 6.9% | 22.1% |
| Over 2.5 | 80.5% | 52.1% |
| Under 2.5 | 19.5% | 47.9% |
| Over 3.5 | 63.0% | 30.3% |
| Under 3.5 | 37.0% | 69.7% |
| BTTS Yes | 76.6% | 58.2% |
| BTTS No | 23.4% | 41.8% |
| Double Chance 1X | 42.9% | 63.8% |
| Double Chance X2 | 76.5% | 64.4% |

_Cagey Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey tier prices Over 1.5; its other figures from the corrected grid._

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-2 (7.84%) | 1-1 (13.35%) |
| 2 | 2-2 (7.01%) | 1-2 (8.48%) |
| 3 | 1-3 (6.74%) | 2-1 (8.39%) |
| 4 | 1-1 (6.29%) | 0-1 (7.59%) |
| 5 | 2-3 (5.91%) | 1-0 (7.50%) |

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Çorum FK +0.00 | 1.93 | 42.9% | 63.8% |
| Amed SK +0.00 | 1.92 | 76.5% | 64.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.92 | 76.5% | 64.4% | +12.2 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.00 | 1.93 | 42.9% | 63.8% | -20.9 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Away win | 2.62 | 57.1% | 36.2% | +20.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Home win | 2.66 | 23.5% | 35.6% | -12.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |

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
| Training as of utc | 2026-12-08T17:11:34.351685+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 0, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.'} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-08', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1845, 'tune_start_date': '2025-12-09', 'audit_start_date': '2026-06-09', 'training_shot_matches': 1548, 'tuning_matches': 171, 'audit_matches': 118, 'audit_matchdays': 48, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.8171874289576085, 'audit_candidate_poisson_score': 0.8079278795644158, 'audit_gain': 0.009259549393192734, 'audit_gain_lower95': -0.0017817084248589114, 'audit_baseline_briers': [0.5810316850250107, 0.16647942374840452, 0.22841137863526337, 0.24526749244424992], 'audit_candidate_briers': [0.5775473855050711, 0.16508078254270933, 0.2234388104411208, 0.24673726418478498], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['audit_gain_below_minimum', 'bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1698.709 |
| Base scoring parameter | 0.143 |
| Home-advantage parameter | 0.230 |
| Dixon-Coles low-score adjustment | -0.088 |
| Xi per day | 0.0014 |
| Elo ratings | {'version': 'venue-elo-v1', 'teams': 32, 'matches': 1876, 'k_factor': 20.0, 'home_advantage': 60.0, 'venue_weight': 0.5, 'season_regression': 0.2, 'last_match_date': '2026-12-07'} |
| Training data health | {'training_end': '2026-12-07', 'days_since_latest_result': 1, 'status': 'RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED'} |
| Training source | Football-Data.co.uk |
| Fixture provider mode | auto |
| Fixture sources | ['The Odds API'] |
| The odds api enabled | 1.00 |
| Odds regions | — |
| Live odds matched | 1.00 |
| Excluded started fixtures | [] |
| Excluded unresolved team fixtures | [] |
| Additional event odds calls used before this league | 9.00 |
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

### 2026-12-11 — Çorum FK vs Amed SK

The model's most likely 1X2 outcome is **Amed SK win** at **41.9%**. Expected goals are 1.92 for Çorum FK and 2.71 for Amed SK (4.63 combined). The most likely exact score is 2-2 at 8.7%. Goal-market probabilities: at least one goal: 98.1%; Over 2.5 goals: 82.4%; Under 3.5 goals: 32.9%; Double Chance 1X: 58.1%; Double Chance X2: 66.8%; Double Chance 12 (either team wins): 75.1%; Under 4.5 goals: 52.6%; BTTS Yes (both teams score): 81.4%; BTTS No (at least one team does not score): 18.6%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Çorum FK win | 33.2% | 3.01 |
| Draw | 24.9% | 4.02 |
| Amed SK win | 41.9% | 2.38 |

| Measure | Benchmark estimate |
| --- | --- |
| Çorum FK expected goals | 1.92 |
| Amed SK expected goals | 2.71 |
| Expected total goals | 4.63 |
| Over 0.5 | 98.1% |
| Under 0.5 | 1.9% |
| Over 1.5 | 94.7% |
| Under 1.5 | 5.3% |
| Over 2.5 | 82.4% |
| Under 2.5 | 17.6% |
| Over 3.5 | 67.1% |
| Under 3.5 | 32.9% |
| Over 4.5 | 47.4% |
| Under 4.5 | 52.6% |

| Rank | Score | Benchmark probability |
| --- | --- | --- |
| 1 | 2-2 | 8.69% |
| 2 | 1-1 | 7.26% |
| 3 | 2-1 | 6.08% |
| 4 | 1-2 | 5.29% |
| 5 | 3-2 | 5.27% |

| Selection | Benchmark | Market fair | Best quoted odds | Benchmark EV (display only) |
| --- | --- | --- | --- | --- |
| Çorum FK win | 33.2% | 36.0% | 2.66 | -11.8% |
| Draw | 24.9% | 27.4% | 3.45 | -14.2% |
| Amed SK win | 41.9% | 36.6% | 2.62 | +9.9% |

<details>
<summary>Additional technical details (forecast row)</summary>

| Field | Value |
| --- | --- |
| Kickoff utc | 2026-12-11T17:00:00+00:00 |
| Fixture id | 1,641,413,656 |
| Odds source | — |
| Odds match method | — |
| Odds event id | 1641413656.00 |
| Odds last update utc | — |
| Odds h2h last update utc | — |
| Market best home last update utc | 2026-12-08T17:10:54Z |
| Market best draw last update utc | 2026-12-08T17:10:54Z |
| Market best away last update utc | 2026-12-08T17:10:54Z |
| Odds bookmakers 1x2 | 1.00 |
| Odds bookmakers ou25 | 0.00 |
| Best home bookmaker | Pinnacle |
| Best draw bookmaker | Pinnacle |
| Best away bookmaker | Pinnacle |
| Matched home-team name | Corum |
| Matched away-team name | Amedspor |
| Home-name matching confidence | 100/100 |
| Away-name matching confidence | 100/100 |
| Dc lambda home | 1.9210 |
| Dc lambda away | 2.7094 |
| Shot features applied | 0 |
| Shot features status | BASELINE_RETAINED_AUDIT_NOT_IMPROVED |
| Shot features version | football-data-lagged-shot-strength-v1 |
| Shot features weight | 0 |
| Goal rate features used | none |
| Score engine version | dc-positive-tail-bounded-v1 |
| Score grid max goals | 19 |
| Score grid omitted mass | 0 |
| P btts yes | 81.4% |
| P btts no | 18.6% |
| Fair Over 0.5 odds | 1.02 |
| Fair Under 0.5 odds | 53.54 |
| Fair Over 1.5 odds | 1.06 |
| Fair Under 1.5 odds | 18.72 |
| Fair Over 2.5 odds | 1.21 |
| Fair Under 2.5 odds | 5.68 |
| Fair Over 3.5 odds | 1.49 |
| Fair Under 3.5 odds | 3.04 |
| Fair Over 4.5 odds | 2.11 |
| Fair Under 4.5 odds | 1.90 |
| Score matrix json | [[0.018677292940455403,0.016914898832805905,0.027547528465077756,0.024879505774513946,0.016852414047836592,0.009132138292896408,0.004123837963899437,0.001596187537156709,0.0005405978221182516,0.0001627466828724901,4.4095321017006655e-05,1.0861259414012034e-05,2.4523322178609464e-06,5.111122790448221e-07,9.891647744661475e-08,1.786725132127519e-08,3.025646086902288e-09,4.822248298831842e-10,7.258676251665742e-11,1.0351044814147326e-11],[0.0178240813676234,0.07262841183238258,0.05291770541212994,0.04779254004743612,0.03237281642878375,0.017542474076356646,0.007921728543365793,0.003066212708731783,0.0010384668930847373,0.0003126298982489664,8.470535607538663e-05,2.086404690729447e-05,4.710832554069367e-06,9.818263387695134e-07,1.900146149430898e-07,3.432227842662332e-08,5.8121456707461855e-09,9.263346990465045e-10,1.3943628084625233e-10,1.9883944974490014e-11],[0.022442933360889435,0.06080789688887661,0.08689587464854535,0.04590378331641939,0.031093445738898957,0.01684919713486078,0.007608662569204994,0.0029450362680864834,0.0009974267781985007,0.00030027479379022166,8.135780829320636e-05,2.0039501716909353e-05,4.5246608903251915e-06,9.430246533140043e-07,1.8250525505953684e-07,3.296586518016744e-08,5.5824502152132556e-09,8.897260380240546e-10,1.3392577201506442e-10,1.909813332119729e-11],[0.014370660483282895,0.03893651631187165,0.05274817758961882,0.05025223435637014,0.019909757106340565,0.010788878955678153,0.004871979288788238,0.0018857658060589674,0.0006386723765532454,0.00019227197460590972,5.209503685837932e-05,1.2831694983763743e-05,2.897231142260761e-06,6.038376045689974e-07,1.1686177625274608e-07,2.1108704839245173e-08,3.574554868458598e-09,5.697094319168542e-10,8.575535865307077e-11,1.222891791416527e-11],[0.006901366659772637,0.01869887440699302,0.025331787262265055,0.02287836269120282,0.016346851628594818,0.005181251732142398,0.0023397195605490283,0.000905620258527016,0.0003067160518606453,9.233670203937243e-05,2.5018122927076057e-05,6.162293796609738e-06,1.3913664186912652e-06,2.899869993405797e-07,5.612170487019047e-08,1.0137245395089066e-08,1.7166443965053277e-09,2.7359728411667235e-10,4.1183157433411674e-11,5.872816108632794e-12],[0.0026514501168837462,0.007183958652857534,0.009732270955680487,0.008789684771464802,0.005953792187882904,0.0034032420531643188,0.0008989016245801504,0.00034793209210577615,0.00011783786482412761,3.547502567020826e-05,9.611763615728992e-06,2.3675042079029544e-06,5.345518989696182e-07,1.1141069605504449e-07,2.1561512128480937e-08,3.894648960525396e-09,6.59521107941225e-10,1.0511389797309008e-10,1.5822241155066888e-11,2.256289185218304e-12],[0.00084888835174501,0.002300016425349902,0.0031158841713429357,0.002814105749338569,0.0019061662917288196,0.0010329306018658942,0.0004920271471999346,0.0001113939494113497,3.77269744607799e-05,1.1357685320019688e-05,3.077302537642494e-06,7.579802207096294e-07,1.7114215257113974e-07,3.5669251908116395e-08,6.9031343925067475e-09,1.2469109321247617e-09,2.1115229839559394e-10,3.3653268838691833e-11,5.065649219462837e-12,7.223736155938536e-13],[0.00023295438947261123,0.000631177140130329,0.0008550699197491181,0.0007722550149273915,0.0005230956506944069,0.0002834597944836987,0.0001280031274428127,5.2262684317461735e-05,1.0353145126910315e-05,3.1168087583112234e-06,8.444822365690314e-07,2.0800711799702792e-07,4.696532304075487e-08,9.78845897003896e-09,1.8943780469458507e-09,3.421808937803651e-10,5.794502263739346e-11,9.23522708252451e-12,1.3901300669005337e-12,1.9823585074040117e-13],[5.593701342482408e-05,0.00015155826958591516,0.00020531940904162748,0.0001854338921673765,0.0001256057398257366,6.806437245217363e-05,3.073611394229557e-05,1.1896830681710352e-05,4.250210747800004e-06,7.484081916248336e-07,2.027770943098764e-07,4.9946674017175776e-08,1.1277314462197657e-08,2.350404995823372e-09,4.548781007458141e-10,8.216448418269004e-11,1.3913760185019796e-11,2.2175629421106435e-12,3.337980640352307e-13,4.760039709597727e-14],[1.1939197303234166e-05,3.234860019752092e-05,4.382337891574949e-05,3.9579013782499225e-05,2.6809291708317244e-05,1.4527661065055745e-05,6.560316796050101e-06,2.5392597869566445e-06,8.59998138480922e-07,2.7310155519945207e-07,4.328074720678119e-08,1.0660619136071733e-08,2.4070302322404945e-09,5.016704909595512e-10,9.708919123870407e-11,1.753718920467525e-11,2.9697532618914154e-12,4.733166802654102e-13,7.124586569696263e-14,1.0159829741445561e-14],[2.2934722675784566e-06,6.2140373061679765e-06,8.4182966125895e-06,7.602970968883998e-06,5.149958199433629e-06,2.7907058505900597e-06,1.260210737466775e-06,4.877816953393236e-07,1.6520221843061426e-07,4.9734038785820125e-08,1.4214215656878176e-08,2.047862492160473e-09,4.623809243332538e-10,9.636890397703087e-11,1.8650447088873423e-11,3.3688242241631794e-12,5.704777779200955e-13,9.092224982972344e-14,1.3686047144169409e-14,1.9516628432811132e-15],[4.005153558527783e-07,1.085174387388649e-06,1.470110239015647e-06,1.327727684431985e-06,8.993513329249505e-07,4.873486209666027e-07,2.2007405936454442e-07,8.518265603166602e-08,2.8849716753831393e-08,8.685191673728062e-09,2.353205043492832e-09,6.114152360995957e-10,8.074684968587029e-11,1.6829166157851695e-11,3.2569787558410145e-12,5.883070190208956e-13,9.962409986801948e-14,1.5878001997354073e-14,2.3900319701499928e-15,3.4082423809148595e-16],[6.41145043826105e-08,1.7371473277968594e-07,2.3533526988397352e-07,2.1254266833583944e-07,1.4396817533637482e-07,7.801477481005226e-08,3.5229458839559474e-08,1.3636040899945355e-08,4.6182631058233464e-09,1.390325617961415e-09,3.767010998940597e-10,9.278645155831968e-11,2.20989933769879e-11,2.6940131798089667e-12,5.213772097971595e-13,9.417619673788616e-14,1.594782745346131e-14,2.5417508062304027e-15,3.825963548850482e-16,5.4559149324723415e-17],[9.47395463713605e-09,2.566916041861082e-08,3.477459106747221e-08,3.140661567393697e-08,2.127362560877881e-08,1.1527944334812392e-08,5.205722139643693e-09,2.014945512879189e-09,6.824230427771415e-10,2.054430890833985e-10,5.5663678079114044e-11,1.3710698405441691e-11,3.0956987718811255e-12,6.805883552177654e-13,7.704191246613732e-14,1.3916055725367609e-14,2.3565493535335598e-15,3.755847770954937e-16,5.653479731955417e-17,8.061996434668776e-18],[1.2999349760474615e-09,3.5221025128332697e-09,4.771471781082962e-09,4.309347021126632e-09,2.9189848437516233e-09,1.5817658640680287e-09,7.142846407963314e-10,2.7647357912760223e-10,9.363624967017029e-11,2.8189142476987445e-11,7.637693529463708e-12,1.881264697363978e-12,4.247652921095211e-13,8.852909688500741e-14,1.8072871873689936e-14,1.9094420713311994e-15,3.2334553465482433e-16,5.153452881267056e-17,7.757221056492098e-18,1.106198155215568e-18],[1.664748889169469e-10,4.510545799458591e-10,6.11053821431397e-10,5.518722704330401e-10,3.7381691128223107e-10,2.0256728326058174e-10,9.147415710992386e-11,3.54063158710316e-11,1.1991433840666179e-11,3.610014692264991e-12,9.781136790127665e-13,2.4092230556738825e-13,5.4397147644041287e-14,1.1337391362959337e-14,2.1941457152103884e-15,4.1806458433732824e-16,4.1408926565791054e-17,6.599718537893467e-18,9.934208537185897e-19,1.4166417428783736e-19],[1.998697710166608e-11,5.415361812001043e-11,7.336312891566441e-11,6.62577912137401e-11,4.4880462720963e-11,2.4320230386793202e-11,1.0982388367667721e-11,4.250882695718235e-12,1.4396916865288286e-12,4.3341840598539305e-13,1.1743233969062836e-13,2.892513481152289e-14,6.530922179499489e-15,1.3611673390402096e-15,2.6342916011499716e-16,4.7583123971103123e-17,8.499671480858928e-18,7.923622845012139e-19,1.1927011926403372e-19,1.7008202414419522e-20],[2.2584816033299165e-12,6.119232020714229e-12,8.289861752277563e-12,7.486975232539426e-12,5.0713871781931315e-12,2.748129076144238e-12,1.2409841649808284e-12,4.803397891216292e-13,1.6268178884446406e-13,4.897526481785935e-14,1.3269579360510977e-14,3.2684724915313316e-15,7.379789109754563e-16,1.5380872148092827e-16,2.9766878146409546e-17,5.3767815698725646e-18,9.105059208319347e-19,1.5307456163804933e-19,1.347724414825747e-20,1.9218870399103995e-21],[2.410251800815138e-13,6.530445045815867e-13,8.846941319989482e-13,7.990100743030238e-13,5.412184921430697e-13,2.9328036344786254e-13,1.32437842930314e-13,5.1261867266334726e-14,1.7361402189155644e-14,5.226640768231231e-15,1.4161296466871828e-15,3.488114181232649e-16,7.875711701701012e-17,1.6414468348287327e-17,3.176721543856997e-18,5.738101847837767e-19,9.716920129446096e-20,1.548674240749677e-20,2.4589898787057214e-21,2.0510380478979903e-22],[2.4368409201588675e-14,6.602486806196316e-14,8.944537919027232e-14,8.078244953586582e-14,5.4718903973222976e-14,2.965157376864589e-14,1.3389885443546433e-14,5.182737162818856e-15,1.755292757029044e-15,5.284299380956385e-16,1.4317519315327851e-16,3.52659393020244e-17,7.962594009301617e-18,1.6595547461153827e-18,3.211766109832571e-19,5.801402733988764e-20,9.824114053702457e-21,1.5657587147444385e-21,2.3568540842882994e-22,3.545261432902234e-23]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.14184883893927777, "-10": 7.01481035045094e-05, "-11": 1.664281025515048e-05, "-12": 3.6395995387087905e-06, "-13": 7.379574559354252e-07, "-14": 1.3943435496698678e-07, "-15": 2.466075120480714e-08, "-16": 4.098135475878022e-09, "-17": 6.407592440506339e-10, "-18": 9.247070749114744e-11, "-19": 1.0351044814147326e-11, "-2": 0.11995110256042404, "-3": 0.08000921137128116, "-4": 0.04423480468488373, "-5": 0.020740331343066014, "-6": 0.008407316456184187, "-7": 0.002993758755443186, "-8": 0.0009489272604753245, "-9": 0.00027070162746523107, "0": 0.24875273545176196, "1": 0.16138605346655022, "10": 3.6485215732700173e-06, "11": 6.137134578640571e-07, "12": 9.515477506511453e-08, "13": 1.367874682004154e-08, "14": 1.8324105302074362e-09, "15": 2.2977209776751115e-10, "16": 2.7071685703915124e-11, "17": 3.0009714871017755e-12, "18": 3.0705004814347694e-13, "19": 2.4368409201588675e-14, "2": 0.097723997444691, "3": 0.046214150014576044, "4": 0.018114948124776285, "5": 0.006021804773429293, "6": 0.001730638563291264, "7": 0.0004369218696850922, "8": 9.81878852201127e-05, "9": 1.985883880131789e-05} |
| Raw goal margin distribution | {"-1": 0.184295355331362, "-10": 9.113905871812519e-05, "-11": 2.1622966057539524e-05, "-12": 4.728704833018303e-06, "-13": 9.587821273550678e-07, "-14": 1.8115836679523642e-07, "-15": 3.204017699414371e-08, "-16": 5.324451996722462e-09, "-17": 8.324985487876825e-10, "-18": 1.2014142676288458e-10, "-19": 1.3448467370894406e-11, "-2": 0.1558449912884042, "-3": 0.103950981549905, "-4": 0.057471524676376395, "-5": 0.02694661981827566, "-6": 0.010923102263381564, "-7": 0.003889604157048924, "-8": 0.001232882045145108, "-9": 0.0003517057523737583, "0": 0.18903694211071972, "1": 0.12937001487226105, "10": 2.924721684786342e-06, "11": 4.919639427680529e-07, "12": 7.627780964290077e-08, "13": 1.0965133860897398e-08, "14": 1.4688938260340943e-09, "15": 1.8418951989289856e-10, "16": 2.170115884802014e-11, "17": 2.4056336813394846e-12, "18": 2.4613693960292127e-13, "19": 1.9534162916229215e-14, "2": 0.07833734533583377, "3": 0.037046108670931666, "4": 0.014521274038083344, "5": 0.004827188944538315, "6": 0.0013873115542657754, "7": 0.000350244569248929, "8": 7.870920626877247e-05, "9": 1.5919208728930378e-05} |
| Research history json | {"away": [{"away": "Alanyaspor", "away_goals": 1.0, "away_xg": 0.78, "date": "2026-12-05T00:00:00+00:00", "home": "Amedspor", "home_goals": 1.0, "home_xg": 1.32, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 1.34, "date": "2026-11-28T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Rizespor", "away_goals": 2.0, "away_xg": 1.19, "date": "2026-11-21T00:00:00+00:00", "home": "Amedspor", "home_goals": 0.0, "home_xg": 0.56, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 3.0, "away_xg": 1.39, "date": "2026-11-07T00:00:00+00:00", "home": "Galatasaray", "home_goals": 4.0, "home_xg": 1.73, "source": "pipeline training history"}, {"away": "Eyupspor", "away_goals": 1.0, "away_xg": 0.98, "date": "2026-11-01T00:00:00+00:00", "home": "Amedspor", "home_goals": 5.0, "home_xg": 4.95, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 1.63, "date": "2026-10-24T00:00:00+00:00", "home": "Samsunspor", "home_goals": 1.0, "home_xg": 1.08, "source": "pipeline training history"}, {"away": "Konyaspor", "away_goals": 0.0, "away_xg": 0.25, "date": "2026-10-17T00:00:00+00:00", "home": "Amedspor", "home_goals": 1.0, "home_xg": 1.65, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 2.16, "date": "2026-10-10T00:00:00+00:00", "home": "Genclerbirligi", "home_goals": 2.0, "home_xg": 0.5, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 2.0, "away_xg": 2.04, "date": "2026-09-20T00:00:00+00:00", "home": "Amedspor", "home_goals": 3.0, "home_xg": 1.54, "source": "pipeline training history"}, {"away": "Buyuksehyr", "away_goals": 0.0, "away_xg": 0.4, "date": "2026-09-13T00:00:00+00:00", "home": "Amedspor", "home_goals": 5.0, "home_xg": 4.25, "source": "pipeline training history"}], "h2h": [], "home": [{"away": "Corum", "away_goals": 0.0, "away_xg": 0.95, "date": "2026-12-06T00:00:00+00:00", "home": "Trabzonspor", "home_goals": 3.0, "home_xg": 1.7, "source": "pipeline training history"}, {"away": "Kocaelispor", "away_goals": 1.0, "away_xg": 2.6, "date": "2026-11-29T00:00:00+00:00", "home": "Corum", "home_goals": 0.0, "home_xg": 0.42, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 2.0, "away_xg": 1.33, "date": "2026-11-23T00:00:00+00:00", "home": "Buyuksehyr", "home_goals": 4.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Fenerbahce", "away_goals": 5.0, "away_xg": 1.17, "date": "2026-11-08T00:00:00+00:00", "home": "Corum", "home_goals": 0.0, "home_xg": 2.27, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 3.0, "away_xg": 1.22, "date": "2026-10-31T00:00:00+00:00", "home": "Erzurumspor", "home_goals": 1.0, "home_xg": 0.59, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 0.0, "away_xg": 0.56, "date": "2026-10-25T00:00:00+00:00", "home": "Goztep", "home_goals": 2.0, "home_xg": 2.0, "source": "pipeline training history"}, {"away": "Rizespor", "away_goals": 1.0, "away_xg": 0.84, "date": "2026-10-16T00:00:00+00:00", "home": "Corum", "home_goals": 2.0, "home_xg": 0.71, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 3.0, "away_xg": 2.67, "date": "2026-10-11T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": 0.99, "source": "pipeline training history"}, {"away": "Alanyaspor", "away_goals": 2.0, "away_xg": 1.16, "date": "2026-09-19T00:00:00+00:00", "home": "Corum", "home_goals": 1.0, "home_xg": 1.14, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 5.0, "away_xg": 1.73, "date": "2026-09-12T00:00:00+00:00", "home": "Samsunspor", "home_goals": 1.0, "home_xg": 1.24, "source": "pipeline training history"}], "teams": {"away": "Amedspor", "home": "Corum"}} |
| Unadjusted home-win probability | 26.6% |
| Unadjusted draw probability | 18.9% |
| Unadjusted away-win probability | 54.5% |
| Raw p over 1 5 | 95.0% |
| Raw p under 3 5 | 32.1% |
| Raw p btts yes | 80.1% |
| P home draw | 58.1% |
| P draw away | 66.8% |
| P home away | 75.1% |
| Raw p home draw | 45.5% |
| Raw p draw away | 73.4% |
| Raw p home away | 81.1% |
| Market blending weight | 70.0% |
| Market blend applied | Yes |
| Totals anchor applied | 0 |
| Totals anchor status | NOT_ANCHORED_PINNACLE_NO_2_5_LINE |
| Unanchored p over 2 5 | 0.8240 |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Bet365 pinnacle quotes | [] |
| Asian handicap offers | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-08T17:10:54Z", "line": -0.0, "market_key": "spreads", "opposite_price": 1.9346, "price": 1.9174, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-08T17:10:54Z", "line": 0.0, "market_key": "spreads", "opposite_price": 1.9174, "price": 1.9346, "quote_source": "The Odds API", "side": "home"}] |
| Price edge quotes | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-08T17:10:54Z", "market": "h2h", "market_key": "h2h", "point": null, "prices": {"away": 2.62, "draw": 3.45, "home": 2.66}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-08T17:10:54Z", "market": "totals", "market_key": "totals", "point": 2.75, "prices": {"over": 2.03, "under": 1.8197}}] |
| 1X2 market source | The Odds API / Pinnacle |
| Reference home odds | 2.66 |
| Reference draw odds | 3.45 |
| Reference away odds | 2.62 |
| Market reference 1x2 last update utc | 2026-12-08T17:10:54Z |
| Market reference home last update utc | 2026-12-08T17:10:54Z |
| Market reference draw last update utc | 2026-12-08T17:10:54Z |
| Market reference away last update utc | 2026-12-08T17:10:54Z |
| O/U 2.5 market source | The Odds API / unavailable reference |
| Home probability edge | -2.8% |
| Draw probability edge | -2.6% |
| Away probability edge | +5.4% |
| Raw edge prob home | -0.0940 |
| Raw ev home | -0.2926 |
| Raw edge prob draw | -0.0853 |
| Raw ev draw | -0.3478 |
| Raw edge prob away | 0.1793 |
| Raw ev away | 0.4280 |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-07 |
| Elo home rating | 1,414.9148 |
| Elo away rating | 1,453.5100 |
| Elo rating diff | 21.4048 |
| Elo home expectancy | 0.5308 |
| Odds schedule provider | — |
| Odds provider | — |
| Research p home | 0.2347 |
| Research p draw | 0.1948 |
| Research p away | 0.5706 |
| Research p over 1 5 | 0.9313 |
| Research v4 p home | 0.2565 |
| Research v4 p draw | 0.1848 |
| Research v4 p away | 0.5587 |
| Research v4 p over 1 5 | 0.9300 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.9209601862909116, 2.709445147435341], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-08T17:12:17.734218+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-07", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-08T17:12:17.411953+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-08T17:12:17.457828+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/news?limit=20"}, {"observed_at_utc": "2026-12-08T17:12:17.648036+00:00", "reason": null, "status": "available", "url": "https://www.bing.com/news/search?q=%22%C3%87orum+FK%22+%22Amed+SK%22+injury+suspension+lineup+preview&format=rss"}, {"observed_at_utc": "2026-12-08T17:11:48.789401+00:00", "reason": null, "status": "available", "url": "https://feeds.bbci.co.uk/sport/football/rss.xml"}, {"observed_at_utc": "2026-12-08T17:11:49.071543+00:00", "reason": null, "status": "available", "url": "https://www.theguardian.com/football/rss"}, {"observed_at_utc": "2026-12-08T17:12:17.733755+00:00", "reason": "TheSportsDB free source limit: 30 requests per minute", "status": "unavailable", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=%C3%87orum+FK_vs_Amed+SK&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 1.4700699808548803, "goals_for": 2.1075656441511743, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.7899593086046026, "results": "DWLLWWWDWW", "xg_against": 1.140069419600246, "xg_for": 1.8556522431947604, "xg_matches": 10}, "venue": {"goals_against": 1.9949037934943261, "goals_for": 2.264752877437545, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 1.8044510453239824, "results": "WLWD", "xg_against": 1.3638060729439525, "xg_for": 1.5846060983512464, "xg_matches": 4}}, "home": {"all": {"goals_against": 2.270941215903004, "goals_for": 1.2102403903564904, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.8676882808104591, "results": "LLLLWLWWLW", "xg_against": 1.5431434575946534, "xg_for": 1.2074332829784495, "xg_matches": 10}, "venue": {"goals_against": 2.2596566709318706, "goals_for": 0.6616066943567402, "last_match": "2026-11-29T00:00:00+00:00", "matches": 4, "points_per_game": 0.6914422997625728, "results": "LLWL", "xg_against": 1.5268282039686323, "xg_for": 1.1210967616206577, "xg_matches": 4}}}, "goal_rates": [1.7516159170436605, 2.581662183649446], "h2h": [], "margin_distribution": {"-1": 0.19930781285381544, "-10": 7.289897290721674e-05, "-11": 1.6557518134382957e-05, "-12": 3.4641280291123237e-06, "-13": 6.715973813896734e-07, "-14": 1.212804339033247e-07, "-15": 2.0490898188404885e-08, "-16": 3.24644988821459e-09, "-17": 4.747294315446315e-10, "-18": 5.441730913335648e-11, "-2": 0.16425133075438042, "-3": 0.1075428606669555, "-4": 0.057896749073265516, "-5": 0.02629134604464232, "-6": 0.010283714163708473, "-7": 0.003524225144552473, "-8": 0.0010730091761274796, "-9": 0.0002936062457140249, "0": 0.19477561079882608, "1": 0.12109845017068518, "10": 1.352459366087833e-06, "11": 2.0841910447137337e-07, "12": 2.9585280446938705e-08, "13": 3.891618146134844e-09, "14": 4.76816677812771e-10, "15": 5.465893440059616e-11, "16": 5.8755474582027496e-12, "17": 5.82941886408416e-13, "18": 4.533729837351228e-14, "2": 0.06785720308598042, "3": 0.030144501936365715, "4": 0.011010833013863542, "5": 0.003392487755797997, "6": 0.0009003159292969756, "7": 0.00020933799126486482, "8": 4.3244144790722165e-05, "9": 8.02839323708116e-06}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.6291243315712745, 2.557138873455241], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-11", "group": "blend", "margin_distribution": {"-1": 0.20424071859240775, "-10": 7.451162364851445e-05, "-11": 1.6804653537698978e-05, "-12": 3.4898381686936437e-06, "-13": 6.713876583795901e-07, "-14": 1.2028409979068983e-07, "-15": 2.01587316121671e-08, "-16": 3.168735923430667e-09, "-17": 4.609310347537745e-10, "-18": 5.3174688060300175e-11, "-2": 0.17070512856964956, "-3": 0.112532626454282, "-4": 0.060719024867410556, "-5": 0.027551889870387272, "-6": 0.010746588922362207, "-7": 0.0036672922838181347, "-8": 0.0011107036268641446, "-9": 0.0003020927468962689, "0": 0.1945861977365188, "1": 0.11463522908999323, "10": 7.250528703886765e-07, "11": 1.0417778705279027e-07, "12": 1.3783222559257189e-08, "13": 1.6893465526711692e-09, "14": 1.9282064629583762e-10, "15": 2.0587728407502222e-11, "16": 2.061727153274107e-12, "17": 1.9106494312610616e-13, "18": 1.40426776114201e-14, "2": 0.06120584423966176, "3": 0.02570541943297523, "4": 0.00883630999505992, "5": 0.0025544503425576934, "6": 0.0006347703358311592, "7": 0.0001380039213073797, "8": 2.662833474450357e-05, "9": 4.614089684582106e-06}, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.5985014352031777, 2.5510080459066904]}, "observed_at_utc": "2026-12-08T17:12:17.734218+00:00", "p_over_1_5": 0.9313281302118391, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.19574015049594828, "-10": 7.127118784202692e-05, "-11": 1.6187799883756e-05, "-12": 3.386776378673141e-06, "-13": 6.566010632846418e-07, "-14": 1.1857232333421091e-07, "-15": 2.00333502050353e-08, "-16": 3.1739588443469506e-09, "-17": 4.6412904243273073e-10, "-18": 5.320220719758796e-11, "-2": 0.16058370894193277, "-3": 0.10514150087435228, "-4": 0.0566039535823818, "-5": 0.02570427795947634, "-6": 0.010054085738741891, "-7": 0.0034455315659204333, "-8": 0.0010490496024592058, "-9": 0.00028705021559782503, "0": 0.18477287002059486, "1": 0.13280651720611808, "10": 1.4733593880772532e-06, "11": 2.2705025520715666e-07, "12": 3.222998915042056e-08, "13": 4.239500479045963e-09, "14": 5.194406177831365e-10, "15": 5.954504524181548e-11, "16": 6.400778629436668e-12, "17": 6.350526474800759e-13, "18": 4.939012281152395e-14, "2": 0.07392314306979417, "3": 0.03283920097010368, "4": 0.011995121331041332, "5": 0.003695751465273599, "6": 0.0009807976194525089, "7": 0.0002280512837908745, "8": 4.71098565357155e-05, "9": 8.746073149129468e-06}, "p_over_1_5": 0.9300036389474239, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
