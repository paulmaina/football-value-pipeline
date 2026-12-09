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

Research leans **Amed SK win** at **59.2%**. Cagey leans **Amed SK win** at **36.2%**. The two views agree on the lean.

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, C6S2
- **Cagey:** cagey D_pow2 (fit B)

| Measure | Research | Cagey |
| --- | --- | --- |
| Çorum FK win | 21.4% | 35.6% |
| Draw | 19.5% | 28.2% |
| Amed SK win | 59.2% | 36.2% |
| Çorum FK expected goals | 1.59 | 1.38 |
| Amed SK expected goals | 2.59 | 1.39 |
| Expected total goals | 4.19 | 2.77 |
| Most likely score | 1-2 | 1-1 |
| Most likely score probability | 8.3% | 13.4% |
| Over 1.5 | 92.3% | 77.9% |
| Under 1.5 | 7.7% | 22.1% |
| Over 2.5 | 78.6% | 52.1% |
| Under 2.5 | 21.4% | 47.9% |
| Over 3.5 | 60.4% | 30.3% |
| Under 3.5 | 39.6% | 69.7% |
| BTTS Yes | 74.3% | 58.2% |
| BTTS No | 25.7% | 41.8% |
| Double Chance 1X | 40.8% | 63.8% |
| Double Chance X2 | 78.6% | 64.4% |

_Cagey Over/Under 1.5 come from the uncorrected Pinnacle grid, as the cagey tier prices Over 1.5; its other figures from the corrected grid._

### 5 most likely scorelines

| Rank | Research | Cagey |
| --- | --- | --- |
| 1 | 1-2 (8.30%) | 1-1 (13.35%) |
| 2 | 1-3 (7.07%) | 1-2 (8.48%) |
| 3 | 2-2 (6.89%) | 2-1 (8.39%) |
| 4 | 1-1 (6.71%) | 0-1 (7.59%) |
| 5 | 2-3 (5.76%) | 1-0 (7.50%) |

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Çorum FK +0.00 | 1.93 | 46.4% | 63.8% |
| Amed SK +0.00 | 1.92 | 78.2% | 64.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.92 | 78.2% | 64.4% | +13.8 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.00 | 1.93 | 46.4% | 63.8% | -17.4 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Away win | 2.62 | 61.5% | 36.2% | +25.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Home win | 2.66 | 23.0% | 35.6% | -12.6 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |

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
| Training as of utc | 2026-12-09T08:48:42.624605+00:00 |
| Training data provenance | {'bbs_confirmed_rows': 0, 'bbs_added_results': 0, 'bbs_result_conflicts': 0, 'note': 'Confirmed rows retain primary results; BBS-only verified additions extend score history.'} |
| Model version | dc-blend70-hl480-pinnacle-ou25-anchor-gated-shots-production-v2 |
| Totals anchor enabled | 1 |
| Shot features model | {'version': 'football-data-lagged-shot-strength-v1', 'status': 'BASELINE_RETAINED_AUDIT_NOT_IMPROVED', 'cutoff_date': '2026-12-09', 'selected_weight': 0.0, 'feature_source': 'football-data.co.uk HST/AST (+HS/AS candidate)', 'lag_rule': 'matches dated strictly before the origin date', 'gates': {'min_form': 3, 'min_train': 60, 'min_tune': 20, 'min_audit': 40, 'min_audit_matchdays': 8, 'min_audit_gain': 0.01, 'bootstrap_lower95': '>0', 'market_brier_safety': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'max_goal_rate_ratio': 1.25}, 'shot_matches': 1845, 'tune_start_date': '2025-12-10', 'audit_start_date': '2026-06-10', 'training_shot_matches': 1548, 'tuning_matches': 171, 'audit_matches': 118, 'audit_matchdays': 48, 'selected_shrinkage': 5.0, 'selected_component': 'shots_on_target_and_total_shots', 'proposed_weight': 0.3, 'audit_baseline_poisson_score': 0.8171974335784602, 'audit_candidate_poisson_score': 0.8079358826829702, 'audit_gain': 0.009261550895489967, 'audit_gain_lower95': -0.001777132473341918, 'audit_baseline_briers': [0.5810488343823696, 0.1664815084216859, 0.22840408931444414, 0.24526416665078474], 'audit_candidate_briers': [0.5775642171148506, 0.1650809493874123, 0.22343292177139235, 0.24673318435400857], 'audit_brier_order': ['1x2', 'over_1_5', 'under_3_5', 'btts_yes'], 'failed_gates': ['audit_gain_below_minimum', 'bootstrap_lower95_not_positive', 'market_brier_worse']} |
| Optimizer objective | 1697.114 |
| Base scoring parameter | 0.143 |
| Home-advantage parameter | 0.230 |
| Dixon-Coles low-score adjustment | -0.087 |
| Xi per day | 0.0014 |
| Elo ratings | {'version': 'venue-elo-v1', 'teams': 32, 'matches': 1876, 'k_factor': 20.0, 'home_advantage': 60.0, 'venue_weight': 0.5, 'season_regression': 0.2, 'last_match_date': '2026-12-07'} |
| Training data health | {'training_end': '2026-12-07', 'days_since_latest_result': 2, 'status': 'RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED'} |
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

The model's most likely 1X2 outcome is **Amed SK win** at **42.0%**. Expected goals are 1.92 for Çorum FK and 2.71 for Amed SK (4.63 combined). The most likely exact score is 2-2 at 8.7%. Goal-market probabilities: at least one goal: 98.1%; Over 2.5 goals: 82.4%; Under 3.5 goals: 32.9%; Double Chance 1X: 58.0%; Double Chance X2: 66.8%; Double Chance 12 (either team wins): 75.1%; Under 4.5 goals: 52.6%; BTTS Yes (both teams score): 81.4%; BTTS No (at least one team does not score): 18.6%.

| Outcome | Benchmark probability | Benchmark fair odds |
| --- | --- | --- |
| Çorum FK win | 33.2% | 3.01 |
| Draw | 24.9% | 4.02 |
| Amed SK win | 42.0% | 2.38 |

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
| 5 | 3-2 | 5.28% |

| Selection | Benchmark | Market fair | Best quoted odds | Benchmark EV (display only) |
| --- | --- | --- | --- | --- |
| Çorum FK win | 33.2% | 36.0% | 2.66 | -11.8% |
| Draw | 24.9% | 27.4% | 3.45 | -14.2% |
| Amed SK win | 42.0% | 36.6% | 2.62 | +9.9% |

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
| Market best home last update utc | 2026-12-09T08:48:15Z |
| Market best draw last update utc | 2026-12-09T08:48:15Z |
| Market best away last update utc | 2026-12-09T08:48:15Z |
| Odds bookmakers 1x2 | 1.00 |
| Odds bookmakers ou25 | 0.00 |
| Best home bookmaker | Pinnacle |
| Best draw bookmaker | Pinnacle |
| Best away bookmaker | Pinnacle |
| Matched home-team name | Corum |
| Matched away-team name | Amedspor |
| Home-name matching confidence | 100/100 |
| Away-name matching confidence | 100/100 |
| Dc lambda home | 1.9211 |
| Dc lambda away | 2.7100 |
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
| Fair Under 0.5 odds | 53.58 |
| Fair Over 1.5 odds | 1.06 |
| Fair Under 1.5 odds | 18.73 |
| Fair Over 2.5 odds | 1.21 |
| Fair Under 2.5 odds | 5.68 |
| Fair Over 3.5 odds | 1.49 |
| Fair Under 3.5 odds | 3.04 |
| Fair Over 4.5 odds | 2.11 |
| Fair Under 4.5 odds | 1.90 |
| Score matrix json | [[0.018664298328246832,0.016907740720378928,0.027537620909241257,0.02487576433884998,0.016853407202862377,0.009134588364045413,0.004125807894322119,0.001597284340961065,0.0005410825382143215,0.00016292670734395615,4.415333906023364e-05,1.087782677895277e-05,2.456587084663998e-06,5.12106258595519e-07,9.912959215678326e-08,1.790949466277909e-08,3.033434493085209e-09,4.835673510668008e-10,7.280408322578852e-11,1.0384208703544164e-11],[0.017818694591471246,0.07260449663818268,0.05290184466598213,0.047788217629206896,0.03237666510396215,0.017548232518527065,0.00792598783556736,0.0030685035708575346,0.0010394603252920612,0.0003129944809777462,8.482189119195336e-05,2.089712486275474e-05,4.719288888087662e-06,9.837947088452335e-07,1.9043541573050143e-07,3.440548868833566e-08,5.827456223851675e-09,9.289693171384861e-10,1.398621295047096e-10,1.994884734685561e-11],[0.022433506937681594,0.06079508106908927,0.0868961184930906,0.0459023834015389,0.031099006587703124,0.016855738444458705,0.007613209918961032,0.0029474132823151984,0.0009984408029707133,0.0003006429907029077,8.14746220615903e-05,2.007247570693543e-05,4.5330547710410025e-06,9.449718812324892e-07,1.8292039125456716e-07,3.304776807419723e-08,5.597491246031287e-09,8.923100270116573e-10,1.343428445416037e-10,1.9161619427598964e-11],[0.014365485714274843,0.038930643836573506,0.052751262981108514,0.05026590877703121,0.019914511632302033,0.010793714531574215,0.004875183297663797,0.001887400998817649,0.00063936000427703,0.00019251927931005075,5.2172962638122204e-05,1.2853579416679003e-05,2.9027799236343897e-06,6.051207284686654e-07,1.1713461808341833e-07,2.1162417515788178e-08,3.584400814104326e-09,5.713982651641934e-10,8.602757560102194e-11,1.2270304902136347e-11],[0.006899295116239695,0.018697175037168376,0.02533478771966531,0.0228858626155933,0.01635570341127746,0.0051838847244668005,0.002341398612294889,0.0009064598825634524,0.0003070646856475032,9.246101036499953e-05,2.5057048086530567e-05,6.173173637113531e-06,1.394114737850361e-06,2.906206284769547e-07,5.625610679369392e-08,1.016364964739189e-08,1.7214760101582754e-09,2.7442478024657273e-10,4.1316363679669197e-11,5.893045064390616e-12],[0.002650813153009869,0.007183736407505172,0.0097340072260316,0.008793093296820195,0.005957347878257052,0.00340600192009147,0.0008996006306935774,0.00034827554683363127,0.00011797887955586961,3.552491352909501e-05,9.627295473566808e-06,2.3718263383974668e-06,5.356398909795893e-07,1.1166082498621757e-07,2.1614443984986196e-08,3.9050273562692065e-09,6.614170249910455e-10,1.0543813603177735e-10,1.5874369545203457e-11,2.264196719342629e-12],[0.0008487352999813796,0.002300083152932945,0.0031166268862164834,0.0028153657939138654,0.0019074190245377547,0.001033825826266289,0.0004925587724131888,0.00011151059454431511,3.777438617943407e-05,1.1374339268949887e-05,3.082460000052928e-06,7.594095179955584e-07,1.715007649771016e-07,3.5751476366125015e-08,6.920495916016637e-09,1.2503086311064108e-09,2.1177199022162713e-10,3.375910064155128e-11,5.082643332543239e-12,7.249487500188841e-13],[0.00023292635165818857,0.0006312332918577654,0.000855325011345884,0.0007726471173921989,0.0005234708094252086,0.0002837224726808253,0.0001281485679410218,5.233324307870076e-05,1.0366777438261507e-05,3.1215661095951703e-06,8.459482738144391e-07,2.0841184341583252e-07,4.706655596106479e-08,9.811611413520977e-09,1.899256299836373e-09,3.431338697668749e-10,5.8118564252953046e-11,9.264825143800038e-12,1.3948772582630733e-12,1.9895445315490878e-13],[5.59336340031295e-05,0.00015158083946283132,0.00020539297420735347,0.0001855391662219812,0.00012570335841038035,6.813153098572688e-05,3.0772881841024197e-05,1.1913555732577079e-05,4.257095033048718e-06,7.495954624614108e-07,2.031412967930397e-07,5.004685682213106e-08,1.1302300045369132e-08,2.3561056010964112e-09,4.5607680709771274e-10,8.239825227582042e-11,1.395626762953147e-11,2.22480339818642e-12,3.349580392581256e-13,4.777581191152541e-14],[1.1939191710737709e-05,3.235535709909431e-05,4.384170881804311e-05,3.9603857586845206e-05,2.683173588651748e-05,1.4542867176109955e-05,6.568558298416847e-06,2.5429820247301954e-06,8.614390896404267e-07,2.7361757962295424e-07,4.336108193228191e-08,1.0682642541799315e-08,2.412507776741122e-09,5.029173763438842e-10,9.7350878980187e-11,1.758813901660149e-11,2.9790046322757494e-12,4.748905513302108e-13,7.149773686315136e-14,1.0197881609407567e-14],[2.2936086868233036e-06,6.2157078892543705e-06,8.422322601605021e-06,7.6081994488124824e-06,5.154578635044173e-06,2.7937943618448087e-06,1.261869541771793e-06,4.88526007762405e-07,1.6548893987450341e-07,4.983078582535028e-08,1.424490861279583e-08,2.052216123647884e-09,4.6346092162886574e-10,9.661421736777224e-11,1.87018373696124e-11,3.3788140278585473e-12,5.722892360066089e-13,9.123005310666697e-14,1.3735253971175082e-14,1.9590898959681395e-15],[4.005631914337195e-07,1.0855311995647705e-06,1.4709014837469337e-06,1.3287204002098257e-06,9.002121767375499e-07,4.879172250346038e-07,2.203769517132346e-07,8.531775184314963e-08,2.8901520247957092e-08,8.702608564627474e-09,2.358417677043567e-09,6.129004886481778e-10,8.094030465571446e-11,1.6873017384803506e-11,3.2661489754043023e-12,5.900869394310531e-13,9.994643119156991e-14,1.593270963657171e-14,2.3987688908986127e-15,3.421417548437313e-16],[6.412600602516548e-08,1.7378226889655174e-07,2.3547604828984443e-07,2.1271433374754898e-07,1.441146183771392e-07,7.811047939867491e-08,3.5280060763418555e-08,1.3658485816345104e-08,4.626833171873226e-09,1.3931972312595775e-09,3.775581715999417e-10,9.301702831669278e-11,2.2158642257304148e-11,2.701194811754609e-12,5.228765232427026e-13,9.446678936696176e-14,1.600038542194637e-14,2.55066130888132e-15,3.8401798178252444e-16,5.477334089046025e-17],[9.476222256017822e-09,2.5680679435617915e-08,3.479747933603811e-08,3.1433866360575744e-08,2.1296541586373306e-08,1.1542778182933542e-08,5.213511923208931e-09,2.0183831069341765e-09,6.837303957614357e-10,2.0587975812345704e-10,5.5793668909501226e-11,1.3745593848108516e-11,3.1042274348067093e-12,6.826091601768806e-13,7.726809221140686e-14,1.3959832326099414e-14,2.364457383807883e-15,3.76924043161198e-16,5.674826753206034e-17,8.09413191551237e-18],[1.3003240690264558e-09,3.523894298477491e-09,4.774898551304725e-09,4.313344696538828e-09,2.922304359651143e-09,1.583896186602244e-09,7.153963736551086e-10,2.7696185922572695e-10,9.382125770308726e-11,2.8250751995951575e-11,7.655988707551167e-12,1.8861658201829188e-12,4.259610570708237e-13,8.879690225749426e-14,1.8131415532539454e-14,1.915563552941482e-15,3.2445005649801345e-16,5.172139195089291e-17,7.786978413326047e-18,1.1106740917702841e-18],[1.665347008777372e-10,4.513110976720472e-10,6.115293263458731e-10,5.524173442074871e-10,3.7426445760753577e-10,2.0285226117107792e-10,9.162202248926262e-11,3.547097333607841e-11,1.2015847018239608e-11,3.6181215477610386e-12,9.805154112773922e-13,2.4156444393523214e-13,5.455355239095487e-14,1.1372369325896567e-14,2.2013758164647887e-15,4.195317788467341e-16,4.155286700884892e-17,6.624046068739583e-18,9.97291484249428e-19,1.422459078098119e-19],[1.9995356775658647e-11,5.4187663995576785e-11,7.342461958148303e-11,6.632720885360633e-11,4.4936888941873795e-11,2.4355904886409295e-11,1.1000800545018031e-11,4.258900777414959e-12,1.4427092181095923e-12,4.3441775692318547e-13,1.177277490468299e-13,2.9003968634408896e-14,6.550092789595612e-15,1.3654486473831182e-15,2.643130507667345e-16,4.775277562448613e-17,8.531798083145208e-18,7.95330725336856e-19,1.1974200531055363e-19,1.7079069176235964e-20],[2.259563939547761e-12,6.123446203360014e-12,8.297307447061867e-12,7.495268577498294e-12,5.0780676207852226e-12,2.7523252029881697e-12,1.2431392195982114e-12,4.812746642497344e-13,1.6303253605667158e-13,4.90911319690879e-14,1.3303757438035644e-14,3.2775770077713903e-15,7.401895167021606e-16,1.5430174912843136e-16,2.986854623126359e-17,5.39627529656069e-18,9.139982968246816e-19,1.5369452479049057e-19,1.3531377323471195e-20,1.9300105151733794e-21],[2.411551433920883e-13,6.535334191607678e-13,8.855418216511825e-13,7.999430938566759e-13,5.419639178213643e-13,2.937457831448283e-13,1.3267578381452514e-13,5.136471627855461e-14,1.7399876994935292e-14,5.239320190095948e-15,1.4198622470781528e-15,3.498040216759329e-16,7.899776851340438e-17,1.646807146522457e-17,3.1877626577609578e-18,5.759250801221997e-19,9.754775533149793e-20,1.5550330740845778e-20,2.4696138768340866e-21,2.0598309009482075e-22],[2.4383010577224443e-14,6.607826002723127e-14,8.953645068556213e-14,8.088162932926637e-14,5.4797553785642646e-14,2.970040960640115e-14,1.3414746186156785e-14,5.193446852094876e-15,1.7592881447281224e-15,5.297436240240946e-16,1.4356117684962498e-16,3.536841487395679e-17,7.987403453832618e-18,1.6650740061977557e-18,3.2231222402539287e-19,5.823134071611568e-20,9.862978315852287e-21,1.5722819492881708e-21,2.367168619590451e-22,3.5615375323798903e-23]] |
| Score matrix version | published-score-matrix-v1 |
| Goal margin distribution | {"-1": 0.14183263823982617, "-10": 7.024902193861931e-05, "-11": 1.6670082434782438e-05, "-12": 3.646296798023563e-06, "-13": 7.394648673128639e-07, "-14": 1.397475509167134e-07, "-15": 2.4721181534307835e-08, "-16": 4.109016959667435e-09, "-17": 6.425910999991093e-10, "-18": 9.275293057264412e-11, "-19": 1.0384208703544164e-11, "-2": 0.11994934407395347, "-3": 0.08002006279393857, "-4": 0.04424814293471392, "-5": 0.02075024672505537, "-6": 0.008412882208515295, "-7": 0.0029963071693258556, "-8": 0.000949918274308195, "-9": 0.00027103739996439685, "0": 0.24874196517669372, "1": 0.1613830508099647, "10": 3.6491864576641467e-06, "11": 6.138562009885661e-07, "12": 9.518182843967114e-08, "13": 1.3683358317844907e-08, "14": 1.8331267191849123e-09, "15": 2.298744129680182e-10, "16": 2.7085226429999108e-11, "17": 3.0026338093940914e-12, "18": 3.072334034193196e-13, "19": 2.4383010577224443e-14, "2": 0.09771666373511476, "3": 0.04621072354855907, "4": 0.018113903780850846, "5": 0.006021620762187994, "6": 0.0017306453154977578, "7": 0.0004369409249817205, "8": 9.81964438612013e-05, "9": 1.986149190459822e-05} |
| Raw goal margin distribution | {"-1": 0.18429199663889567, "-10": 9.127893745519035e-05, "-11": 2.1660478252165683e-05, "-12": 4.737860943610958e-06, "-13": 9.608328416691427e-07, "-14": 1.815827125790931e-07, "-15": 3.212177366768392e-08, "-16": 5.339102121471786e-09, "-17": 8.34958711273319e-10, "-18": 1.2051967009481753e-10, "-19": 1.3492850300473247e-11, "-2": 0.15585766710153148, "-3": 0.10397506051131056, "-4": 0.057494373017394046, "-5": 0.026962090300005178, "-6": 0.010931382782808386, "-7": 0.0038932888623617575, "-8": 0.0012342880848061, "-9": 0.0003521758053939085, "0": 0.1890010411938254, "1": 0.12934919092455688, "10": 2.92483822472491e-06, "11": 4.920083152684488e-07, "12": 7.62886340145408e-08, "13": 1.0967268983086786e-08, "14": 1.469258740609426e-09, "15": 1.8424530446312931e-10, "16": 2.1708922387731228e-11, "17": 2.4066235700624427e-12, "18": 2.462488592069247e-13, "19": 1.954308506772976e-14, "2": 0.07832031511702989, "3": 0.03703808840547343, "4": 0.014518369722092635, "5": 0.004826354253029386, "6": 0.0013871194664711794, "7": 0.00035020998081617197, "8": 7.870486089689653e-05, "9": 1.5919068920314322e-05} |
| Research history json | {"away": [{"away": "Alanyaspor", "away_goals": 1.0, "away_xg": 0.78, "date": "2026-12-05T00:00:00+00:00", "home": "Amedspor", "home_goals": 1.0, "home_xg": 1.32, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 1.34, "date": "2026-11-28T00:00:00+00:00", "home": "Gaziantep", "home_goals": 1.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Rizespor", "away_goals": 2.0, "away_xg": 1.19, "date": "2026-11-21T00:00:00+00:00", "home": "Amedspor", "home_goals": 0.0, "home_xg": 0.56, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 3.0, "away_xg": 1.39, "date": "2026-11-07T00:00:00+00:00", "home": "Galatasaray", "home_goals": 4.0, "home_xg": 1.73, "source": "pipeline training history"}, {"away": "Eyupspor", "away_goals": 1.0, "away_xg": 0.98, "date": "2026-11-01T00:00:00+00:00", "home": "Amedspor", "home_goals": 5.0, "home_xg": 4.95, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 1.63, "date": "2026-10-24T00:00:00+00:00", "home": "Samsunspor", "home_goals": 1.0, "home_xg": 1.08, "source": "pipeline training history"}, {"away": "Konyaspor", "away_goals": 0.0, "away_xg": 0.25, "date": "2026-10-17T00:00:00+00:00", "home": "Amedspor", "home_goals": 1.0, "home_xg": 1.65, "source": "pipeline training history"}, {"away": "Amedspor", "away_goals": 2.0, "away_xg": 2.16, "date": "2026-10-10T00:00:00+00:00", "home": "Genclerbirligi", "home_goals": 2.0, "home_xg": 0.5, "source": "pipeline training history"}, {"away": "Besiktas", "away_goals": 2.0, "away_xg": 2.04, "date": "2026-09-20T00:00:00+00:00", "home": "Amedspor", "home_goals": 3.0, "home_xg": 1.54, "source": "pipeline training history"}, {"away": "Buyuksehyr", "away_goals": 0.0, "away_xg": 0.4, "date": "2026-09-13T00:00:00+00:00", "home": "Amedspor", "home_goals": 5.0, "home_xg": 4.25, "source": "pipeline training history"}], "h2h": [], "home": [{"away": "Corum", "away_goals": 0.0, "away_xg": 0.95, "date": "2026-12-06T00:00:00+00:00", "home": "Trabzonspor", "home_goals": 3.0, "home_xg": 1.7, "source": "pipeline training history"}, {"away": "Kocaelispor", "away_goals": 1.0, "away_xg": 2.6, "date": "2026-11-29T00:00:00+00:00", "home": "Corum", "home_goals": 0.0, "home_xg": 0.42, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 2.0, "away_xg": 1.33, "date": "2026-11-23T00:00:00+00:00", "home": "Buyuksehyr", "home_goals": 4.0, "home_xg": 1.83, "source": "pipeline training history"}, {"away": "Fenerbahce", "away_goals": 5.0, "away_xg": 1.17, "date": "2026-11-08T00:00:00+00:00", "home": "Corum", "home_goals": 0.0, "home_xg": 2.27, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 3.0, "away_xg": 1.22, "date": "2026-10-31T00:00:00+00:00", "home": "Erzurumspor", "home_goals": 1.0, "home_xg": 0.59, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 0.0, "away_xg": 0.56, "date": "2026-10-25T00:00:00+00:00", "home": "Goztep", "home_goals": 2.0, "home_xg": 2.0, "source": "pipeline training history"}, {"away": "Rizespor", "away_goals": 1.0, "away_xg": 0.84, "date": "2026-10-16T00:00:00+00:00", "home": "Corum", "home_goals": 2.0, "home_xg": 0.71, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 3.0, "away_xg": 2.67, "date": "2026-10-11T00:00:00+00:00", "home": "Gaziantep", "home_goals": 0.0, "home_xg": 0.99, "source": "pipeline training history"}, {"away": "Alanyaspor", "away_goals": 2.0, "away_xg": 1.16, "date": "2026-09-19T00:00:00+00:00", "home": "Corum", "home_goals": 1.0, "home_xg": 1.14, "source": "pipeline training history"}, {"away": "Corum", "away_goals": 5.0, "away_xg": 1.73, "date": "2026-09-12T00:00:00+00:00", "home": "Samsunspor", "home_goals": 1.0, "home_xg": 1.24, "source": "pipeline training history"}], "teams": {"away": "Amedspor", "home": "Corum"}} |
| Unadjusted home-win probability | 26.6% |
| Unadjusted draw probability | 18.9% |
| Unadjusted away-win probability | 54.5% |
| Raw p over 1 5 | 95.0% |
| Raw p under 3 5 | 32.1% |
| Raw p btts yes | 80.1% |
| P home draw | 58.0% |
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
| Asian handicap offers | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "line": -0.0, "market_key": "spreads", "opposite_price": 1.9346, "price": 1.9174, "quote_source": "The Odds API", "side": "away"}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "line": 0.0, "market_key": "spreads", "opposite_price": 1.9174, "price": 1.9346, "quote_source": "The Odds API", "side": "home"}] |
| Price edge quotes | [{"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "market": "h2h", "market_key": "h2h", "point": null, "prices": {"away": 2.62, "draw": 3.45, "home": 2.66}}, {"bookmaker": "Pinnacle", "last_update_utc": "2026-12-09T08:48:15Z", "market": "totals", "market_key": "totals", "point": 2.75, "prices": {"over": 2.03, "under": 1.8197}}] |
| 1X2 market source | The Odds API / Pinnacle |
| Reference home odds | 2.66 |
| Reference draw odds | 3.45 |
| Reference away odds | 2.62 |
| Market reference 1x2 last update utc | 2026-12-09T08:48:15Z |
| Market reference home last update utc | 2026-12-09T08:48:15Z |
| Market reference draw last update utc | 2026-12-09T08:48:15Z |
| Market reference away last update utc | 2026-12-09T08:48:15Z |
| O/U 2.5 market source | The Odds API / unavailable reference |
| Home probability edge | -2.8% |
| Draw probability edge | -2.6% |
| Away probability edge | +5.4% |
| Raw edge prob home | -0.0941 |
| Raw ev home | -0.2927 |
| Raw edge prob draw | -0.0853 |
| Raw ev draw | -0.3479 |
| Raw edge prob away | 0.1794 |
| Raw ev away | 0.4282 |
| Training data status | RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED |
| Training cutoff | 2026-12-07 |
| Elo home rating | 1,414.9148 |
| Elo away rating | 1,453.5100 |
| Elo rating diff | 21.4048 |
| Elo home expectancy | 0.5308 |
| Odds schedule provider | — |
| Odds provider | — |
| Research p home | 0.2137 |
| Research p draw | 0.1946 |
| Research p away | 0.5917 |
| Research p over 1 5 | 0.9227 |
| Research model | C6S2 |
| C6 research p home | 0.2346 |
| C6 research p draw | 0.1948 |
| C6 research p away | 0.5706 |
| C6 research p over 1 5 | 0.9314 |
| Research v4 p home | 0.2565 |
| Research v4 p draw | 0.1848 |
| Research v4 p away | 0.5588 |
| Research v4 p over 1 5 | 0.9300 |
| Research version | team-form-research-v5 |
| Research probability basis | team_form_poisson_v1 |
| Team research json | {"base_rates": [1.9210753478064253, 2.7100123595465004], "c6_fit": {"candidate_version": "research-low-score-then-sharpen-walk-forward-v1", "delta": 0.05338904060945406, "end_exclusive": "2026-12-14", "expected_origin": "2026-11-30", "fits_version": "research-c6-live-fits-v1", "low_score_status": "fitted", "origin": "2026-11-30", "rho": -0.014873623667532965, "slope": 1.1386771872930632, "slope_status": "fitted", "stale": false}, "coverage": {"form": "last ten, exponential rank half-life five matches", "training_cache": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED", "venue_splits": "home team home matches / away team away matches", "xg": "verified supplied xG; no goals-to-xG substitution"}, "evidence": {"coverage": {}, "errors": ["free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing"], "news": [], "quality_review": {"absence_note": "Reported absences only; not proof of complete coverage or a fitted player-value effect", "assessed_at_utc": "2026-12-09T08:49:17.844157+00:00", "availability": "UNAVAILABLE_OR_STALE", "form": {"away": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}, "home": {"matches": 10.0, "venue_matches": 4.0, "xg_matches": 10.0}}, "lineups": "UNCONFIRMED_OR_STALE", "probability_effect": "NONE; factual coverage/freshness review, not a calibrated confidence score", "status": "REVIEW_REQUIRED", "summary_max_age_minutes": 180, "training": {"cutoff": "2026-12-07", "status": "RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED"}, "version": "pre-match-research-quality-v1", "warnings": ["Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"], "weather": "UNAVAILABLE_INCOMPLETE_OR_STALE", "weather_max_age_minutes": 180}, "review_links": [{"label": "Sofascore", "status": "reference only; no authorized public bulk API", "url": "https://www.sofascore.com/football"}, {"label": "Sports Mole previews", "status": "reference only; article reproduction requires permission", "url": "https://www.sportsmole.co.uk/football/"}], "sources": [{"observed_at_utc": "2026-12-09T08:49:17.550323+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/scoreboard?dates=20261211"}, {"observed_at_utc": "2026-12-09T08:49:17.589246+00:00", "reason": null, "status": "available", "url": "https://site.api.espn.com/apis/site/v2/sports/soccer/tur.1/news?limit=20"}, {"observed_at_utc": "2026-12-09T08:49:17.791641+00:00", "reason": null, "status": "available", "url": "https://www.bing.com/news/search?q=%22%C3%87orum+FK%22+%22Amed+SK%22+injury+suspension+lineup+preview&format=rss"}, {"observed_at_utc": "2026-12-09T08:48:45.838118+00:00", "reason": null, "status": "available", "url": "https://feeds.bbci.co.uk/sport/football/rss.xml"}, {"observed_at_utc": "2026-12-09T08:48:45.976687+00:00", "reason": null, "status": "available", "url": "https://www.theguardian.com/football/rss"}, {"observed_at_utc": "2026-12-09T08:49:17.843794+00:00", "reason": "TheSportsDB free source limit: 30 requests per minute", "status": "unavailable", "url": "https://www.thesportsdb.com/api/v1/json/123/searchevents.php?e=%C3%87orum+FK_vs_Amed+SK&d=2026-12-11"}]}, "evidence_quality_version": "pre-match-research-quality-v1", "form": {"away": {"all": {"goals_against": 1.4700699808548803, "goals_for": 2.1075656441511743, "last_match": "2026-12-05T00:00:00+00:00", "matches": 10, "points_per_game": 1.7899593086046026, "results": "DWLLWWWDWW", "xg_against": 1.140069419600246, "xg_for": 1.8556522431947604, "xg_matches": 10}, "venue": {"goals_against": 1.9949037934943261, "goals_for": 2.264752877437545, "last_match": "2026-11-28T00:00:00+00:00", "matches": 4, "points_per_game": 1.8044510453239824, "results": "WLWD", "xg_against": 1.3638060729439525, "xg_for": 1.5846060983512464, "xg_matches": 4}}, "home": {"all": {"goals_against": 2.270941215903004, "goals_for": 1.2102403903564904, "last_match": "2026-12-06T00:00:00+00:00", "matches": 10, "points_per_game": 0.8676882808104591, "results": "LLLLWLWWLW", "xg_against": 1.5431434575946534, "xg_for": 1.2074332829784495, "xg_matches": 10}, "venue": {"goals_against": 2.2596566709318706, "goals_for": 0.6616066943567402, "last_match": "2026-11-29T00:00:00+00:00", "matches": 4, "points_per_game": 0.6914422997625728, "results": "LLWL", "xg_against": 1.5268282039686323, "xg_for": 1.1210967616206577, "xg_matches": 4}}}, "goal_rates": [1.7516981752690275, 2.5820673351574164], "h2h": [], "margin_distribution": {"-1": 0.199301683315495, "-10": 7.298420865918434e-05, "-11": 1.6579373118520115e-05, "-12": 3.4692258253251164e-06, "-13": 6.726880608011008e-07, "-14": 1.2149595357651056e-07, "-15": 2.0530455541850797e-08, "-16": 3.253213391279098e-09, "-17": 4.757877468523846e-10, "-18": 5.454494763791808e-11, "-2": 0.1642621543657614, "-3": 0.10756235458631902, "-4": 0.057914588748075924, "-5": 0.026302982972836595, "-6": 0.010289702430346409, "-7": 0.003526782556781365, "-8": 0.0010739445088070682, "-9": 0.0002939056367577893, "0": 0.19475426522672207, "1": 0.12107709073415476, "10": 1.3525046121586878e-06, "11": 2.0843453160100865e-07, "12": 2.9588697636589243e-08, "13": 3.892231945764024e-09, "14": 4.769122974519368e-10, "15": 5.467225749920762e-11, "16": 5.8772299945249234e-12, "17": 5.831296204846149e-13, "18": 4.535217211050602e-14, "2": 0.06784434502059987, "3": 0.03013895250479447, "4": 0.011008991699587394, "5": 0.0033920034499351414, "6": 0.0009002140999168348, "7": 0.00020932128566030232, "8": 4.324224819134398e-05, "9": 8.028345474590513e-06}, "model_note": "Poisson team rates with ten-match shrinkage; qualitative context has no fitted coefficient", "no_loss_model": {"blended_goal_rates": [1.629200837428017, 2.55754017641317], "calibration_version": "no-loss-calibration-shrunk-win-level-v1", "features_cutoff_day": "2026-12-11", "group": "blend", "margin_distribution": {"-1": 0.20423271318924166, "-10": 7.45988986943556e-05, "-11": 1.682687722223123e-05, "-12": 3.4949840337813896e-06, "-13": 6.724802030891094e-07, "-14": 1.2049828183068165e-07, "-15": 2.0197726379440765e-08, "-16": 3.1753513569411556e-09, "-17": 4.6196119761385803e-10, "-18": 5.329985244620097e-11, "-2": 0.17071525059431156, "-3": 0.11255248687845139, "-4": 0.060737540279107556, "-5": 0.027564033235656624, "-6": 0.010752838385293081, "-7": 0.0036699539891351064, "-8": 0.0011116728001307288, "-9": 0.00030240125123678544, "0": 0.1945633262975841, "1": 0.11461400723099795, "10": 7.2507839473396e-07, "11": 1.0418572886919898e-07, "12": 1.37848506257888e-08, "13": 1.6896180173556017e-09, "14": 1.9285994673025311e-10, "15": 2.059282042811832e-11, "16": 2.0623258972266563e-12, "17": 1.9112749432367294e-13, "18": 1.4047396285363237e-14, "2": 0.0611938234904523, "3": 0.02570055634830761, "4": 0.008834801360905005, "5": 0.002554080104645602, "6": 0.0006346978504733249, "7": 0.0001379928830685496, "8": 2.662718210767623e-05, "9": 4.614067806946403e-06}, "p_over_1_5": 0.922742223833912, "parameters_sha256": "e648cb2a6f00c184706ca9dadd9fe3b14f7c16a2e79afc3babba4f9d90db0e45", "research_view": "C6S2", "version": "c6s2-v1", "w": 0.8, "xg_goal_rates": [1.598576502967764, 2.5514083867271085]}, "observed_at_utc": "2026-12-09T08:49:17.844157+00:00", "p_over_1_5": 0.9313557277465364, "shadow_v4": {"grid": "independent Poisson (C)", "margin_distribution": {"-1": 0.1957328132831512, "-10": 7.135411960634885e-05, "-11": 1.6209075829286264e-05, "-12": 3.391741296225342e-06, "-13": 6.576636950645958e-07, "-14": 1.1878236350644883e-07, "-15": 2.0071911543863845e-08, "-16": 3.1805534606847226e-09, "-17": 4.6516111388799844e-10, "-18": 5.332669613303087e-11, "-2": 0.16059338896368422, "-3": 0.10515996892057676, "-4": 0.0566210769206263, "-5": 0.02571551062246615, "-6": 0.010059883794277231, "-7": 0.0034480125085317994, "-8": 0.0010499581531375273, "-9": 0.0002873413077084365, "0": 0.1847527185661186, "1": 0.13278693673086045, "10": 1.4734526752252135e-06, "11": 2.270738416977661e-07, "12": 3.223467431987368e-08, "13": 4.240295760566439e-09, "14": 5.195602988789742e-10, "15": 5.956133779406109e-11, "16": 6.402802756084478e-12, "17": 6.352761325780295e-13, "18": 4.9407801439466717e-14, "2": 0.07391134253505705, "3": 0.03283413586723109, "4": 0.011993473534555309, "5": 0.003695334206441644, "6": 0.0009807159708541458, "7": 0.00022803989396049938, "8": 4.710919704635564e-05, "9": 8.74628227573075e-06}, "p_over_1_5": 0.9300313536727413, "version": "team-form-research-v4"}, "version": "team-form-research-v5", "warnings": ["availability unavailable or unconfirmed", "lineups unavailable or unconfirmed", "rotation unavailable or unconfirmed", "h2h unavailable or unconfirmed", "tactics unavailable or unconfirmed", "motivation unavailable or unconfirmed", "rivalry unavailable or unconfirmed", "weather unavailable or unconfirmed", "travel unavailable or unconfirmed", "free-source fixture identity missing or ambiguous", "TheSportsDB venue: exact fixture identity/time unavailable", "weather unavailable: verified venue coordinates/location missing", "Research review: starting XIs not freshly confirmed for both teams; check before betting tight AH", "Research review: missing absence reports do not mean both teams have full squads", "Research review: match-window weather missing, incomplete or stale; no numerical weather adjustment", "Research review: inspect training status RESULT_DATE_ONLY_NOT_COMPLETENESS_VERIFIED; completeness/freshness not established by this review"]} |

</details>
