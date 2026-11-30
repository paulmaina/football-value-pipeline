# AH blend: cagey tier plus research model

Offline evaluation only (ah-blend-report-v1, blend ah-blend-log-pool-v1). The live master, the cagey tier, the value shortlist and every pick are unchanged. No holdout row was read: the training set comes from a locked harness pass, which skips every holdout match before its prices or result are read. The holdout has not been scored (Step 5 waits for the review of these folds).

- Cagey tier: D_pow2, live for domestic leagues (D where D_pow2's power fit fails its check, as live falls back; 1 matches).
- Research: C6, live research v5 for domestic leagues (the harness's walk-forward C6, no odds).
- Pinnacle alone: M, the margin-free fit to the period bookmaker's 1X2, totals and main AH line (Pinnacle to 15 Jan 2026; Bet365 with the margin removed after, the existing convention).
- Blend: p(margin) proportional to p_cagey^w1 x p_research^w2 on margins -10 to +10, renormalised; w1 and w2 by maximum likelihood of the realised margin on the training fold only.
- Blend + draw term: the same with the margin-0 probability times exp(delta), all three fitted jointly on the training fold.

Dataset: 9,616 matches, 2022-10-28 to 2026-11-08 (development 6,875, retrospective 1,436, validation 1,305); 0 dropped (no C6 or market grid). sha256 `6495ab8aa607f45a7ebe6caba91b5e82c6410bfedd9a3b4eba0b824ba0a5af56`.

Folds are time-ordered (expanding window, nothing shuffled): train on every development or validation match before the test block, test on the block. **Caveat:** the cagey correction was fitted on matches to 30 Jun 2025, so on the 2023/24 and 2024/25 test folds the cagey tier is in-sample and the blend is compared with a cagey tier that has seen those results; that biases the research weight towards zero there. Validation is the first fold where both inputs are out-of-sample. Retrospective is Bet365-priced and already scored elsewhere: diagnostic only, never release evidence.

## Verdict

- **The research weight w2 is not clearly above zero in every Pinnacle-priced fold** (2023/24 0.087 (-0.140 to +0.273); 2024/25 -0.080 (-0.204 to +0.045); validation -0.075 (-0.171 to +0.019); retrospective -0.069 (-0.163 to +0.023)).
- Held-out folds pooled, cagey minus blend (positive: blend better): AH all lines +0.00013 (-0.00022 to +0.00048); goal margin +0.00045 (-0.00031 to +0.00119); main-line AH -0.00005 (-0.00049 to +0.00038); 1X2 +0.00020 (-0.00035 to +0.00072).
- Split of that difference: sharpening the cagey tier alone (p^a, no research) gives AH all lines +0.00024 (+0.00007 to +0.00043) **clear**, goal margin +0.00081 (+0.00026 to +0.00137) **clear**; the research view on top of the sharpened cagey tier gives AH all lines -0.00011 (-0.00040 to +0.00016), goal margin -0.00036 (-0.00089 to +0.00011).
- Draw (Step 4b): the blend's draw slope is 1.01 and its draw bands pass; its main-line cover slope is 0.95 with bands passing. The condition for a draw term (draw miscalibrated while AH is fine) is not met. The draw term was fitted on the training folds anyway; held out, blend minus blend + draw (positive: the draw term helps): goal margin -0.00126 (-0.00215 to -0.00046) **clearly worse**, draw -0.00135 (-0.00220 to -0.00059) **clearly worse**, AH all lines -0.00017 (-0.00045 to +0.00007).
- **Reading: the research model does not add measurable information beyond the cagey tier.** By the ground rules a mixed or small result keeps the current rule; no production change is proposed.

## Research weight by fold (Step 2)

Week-bootstrap 95% intervals (whole weeks of the training fold resampled, weights refitted 1000 times).

| Test fold | Train / test fixtures | w1 cagey (train fit) | w2 research (train fit) | w2 clear above zero | w2 fitted on the test fold itself | Draw term delta (train fit) | Cagey alone sharpened: a (train fit) |
|---|---|---|---|---|---|---|---|
| 2023/24 | 1,504 / 2,704 | 0.925 (+0.728 to +1.164) | 0.087 (-0.140 to +0.273) | no | -0.160 (-0.286 to -0.033) | -0.137 (-0.238 to -0.029) | 1.008 (+0.958 to +1.068) |
| 2024/25 | 4,208 / 2,667 | 1.113 (+0.974 to +1.245) | -0.080 (-0.204 to +0.045) | no | -0.073 (-0.246 to +0.084) | 0.004 (-0.075 to +0.078) | 1.035 (+1.000 to +1.078) |
| validation | 6,875 / 1,305 | 1.121 (+1.016 to +1.229) | -0.075 (-0.171 to +0.019) | no | -0.029 (-0.274 to +0.298) | -0.004 (-0.061 to +0.051) | 1.047 (+1.017 to +1.081) |
| retrospective | 8,180 / 1,436 | 1.121 (+1.023 to +1.227) | -0.069 (-0.163 to +0.023) | no | 0.123 (-0.049 to +0.267) | 0.004 (-0.051 to +0.058) | 1.054 (+1.026 to +1.083) |

Sensitivity (train fit, w2 with interval): other cagey and research inputs, and M as the market view.

| Test fold | D with C6: w1 / w2 | D_pow2 with C (v4): w1 / w2 | M with C6: w1 / w2 |
|---|---|---|---|
| 2023/24 | 0.901 / 0.109 (-0.138 to +0.294) | 0.923 / 0.089 (-0.164 to +0.277) | 0.956 / 0.107 (-0.134 to +0.279) |
| 2024/25 | 1.105 / -0.074 (-0.183 to +0.042) | 1.160 / -0.128 (-0.240 to +0.003) | 1.167 / -0.077 (-0.200 to +0.047) |
| validation | 1.126 / -0.081 (-0.182 to +0.013) | 1.153 / -0.110 (-0.206 to -0.015) | 1.179 / -0.076 (-0.178 to +0.019) |
| retrospective | 1.125 / -0.074 (-0.167 to +0.021) | 1.155 / -0.105 (-0.205 to -0.003) | 1.185 / -0.073 (-0.174 to +0.023) |

### Logistic check at the main line

logit P(home covers the main line) = c0 + c1 logit(cagey) + c2 logit(research); refunds dropped, half-wins count as covers and half-losses as not.

| Test fold | Fitted on | Fixtures | c1 cagey | c2 research | c2 clear above zero |
|---|---|---|---|---|---|
| 2023/24 | train | 1,408 | 0.750 (+0.227 to +1.394) | -0.022 (-0.340 to +0.236) | no |
| 2023/24 | test | 2,542 | 1.135 (+0.788 to +1.483) | -0.177 (-0.296 to -0.027) | no |
| 2024/25 | train | 3,950 | 1.013 (+0.697 to +1.331) | -0.139 (-0.268 to +0.000) | no |
| 2024/25 | test | 2,505 | 1.449 (+1.084 to +1.861) | -0.142 (-0.321 to +0.029) | no |
| validation | train | 6,455 | 1.173 (+0.932 to +1.412) | -0.132 (-0.236 to -0.031) | no |
| validation | test | 1,206 | 0.485 (-0.186 to +1.046) | -0.090 (-0.366 to +0.244) | no |
| retrospective | train | 7,661 | 1.063 (+0.840 to +1.287) | -0.129 (-0.221 to -0.029) | no |
| retrospective | test | 1,333 | 0.401 (+0.054 to +0.813) | 0.092 (-0.176 to +0.306) | no |

## Held-out folds pooled: 2023/24, 2024/25, validation (Step 4)

6,676 matches, 101 weeks, Pinnacle prices; each match forecast with the weights of its own fold.

| Metric | Pinnacle alone (M) | Cagey tier (D_pow2) | Cagey sharpened (p^a) | Blend | Blend + draw term |
|---|---|---|---|---|---|
| Goal margin log loss | 1.86357 | 1.85946 | 1.85865 | 1.85901 | 1.86027 |
| Goal margin Brier | 0.81079 | 0.80957 | 0.80942 | 0.80947 | 0.81005 |
| Main-line AH log loss | 0.99146 | 0.98987 | 0.98974 | 0.98992 | 0.99039 |
| Main-line AH Brier | 0.61878 | 0.61784 | 0.61777 | 0.61792 | 0.61810 |
| AH all lines log loss (release metric) | 0.69280 | 0.69122 | 0.69098 | 0.69109 | 0.69127 |
| 1X2 log loss | 0.95260 | 0.95125 | 0.95081 | 0.95105 | 0.95214 |
| 1X2 Brier | 0.56534 | 0.56474 | 0.56457 | 0.56477 | 0.56522 |
| Double chance log loss | 0.55846 | 0.55777 | 0.55758 | 0.55771 | 0.55813 |
| Double chance Brier | 0.18845 | 0.18825 | 0.18819 | 0.18826 | 0.18841 |
| Draw log loss | 0.56065 | 0.56031 | 0.56016 | 0.56027 | 0.56162 |
| Draw Brier | 0.18792 | 0.18782 | 0.18777 | 0.18781 | 0.18831 |

Differences (positive: the second model is better), 95% interval, whole weeks resampled:

| Metric | Cagey minus blend | Of which: cagey minus sharpened cagey | Of which: sharpened cagey minus blend (research) | M minus blend | M minus cagey | Blend minus blend + draw |
|---|---|---|---|---|---|---|
| Goal margin log loss | +0.00045 (-0.00031 to +0.00119) | +0.00081 (+0.00026 to +0.00137) **clear** | -0.00036 (-0.00089 to +0.00011) | +0.00456 (+0.00263 to +0.00654) **clear** | +0.00411 (+0.00269 to +0.00561) **clear** | -0.00126 (-0.00215 to -0.00046) **clearly worse** |
| Goal margin Brier | +0.00010 (-0.00006 to +0.00027) | +0.00016 (+0.00003 to +0.00029) **clear** | -0.00005 (-0.00016 to +0.00004) | +0.00132 (+0.00070 to +0.00195) **clear** | +0.00121 (+0.00070 to +0.00176) **clear** | -0.00058 (-0.00098 to -0.00022) **clearly worse** |
| Main-line AH log loss | -0.00005 (-0.00049 to +0.00038) | +0.00013 (-0.00007 to +0.00035) | -0.00018 (-0.00056 to +0.00018) | +0.00155 (+0.00044 to +0.00267) **clear** | +0.00159 (+0.00069 to +0.00250) **clear** | -0.00047 (-0.00111 to +0.00014) |
| Main-line AH Brier | -0.00008 (-0.00040 to +0.00022) | +0.00006 (-0.00007 to +0.00020) | -0.00015 (-0.00044 to +0.00012) | +0.00085 (+0.00015 to +0.00154) **clear** | +0.00094 (+0.00039 to +0.00148) **clear** | -0.00017 (-0.00062 to +0.00025) |
| AH all lines log loss (release metric) | +0.00013 (-0.00022 to +0.00048) | +0.00024 (+0.00007 to +0.00043) **clear** | -0.00011 (-0.00040 to +0.00016) | +0.00170 (+0.00100 to +0.00245) **clear** | +0.00157 (+0.00108 to +0.00209) **clear** | -0.00017 (-0.00045 to +0.00007) |
| 1X2 log loss | +0.00020 (-0.00035 to +0.00072) | +0.00044 (+0.00015 to +0.00074) **clear** | -0.00024 (-0.00069 to +0.00019) | +0.00155 (+0.00064 to +0.00240) **clear** | +0.00135 (+0.00080 to +0.00189) **clear** | -0.00109 (-0.00193 to -0.00035) **clearly worse** |
| 1X2 Brier | -0.00002 (-0.00034 to +0.00029) | +0.00017 (+0.00003 to +0.00032) **clear** | -0.00019 (-0.00048 to +0.00007) | +0.00057 (+0.00008 to +0.00104) **clear** | +0.00060 (+0.00031 to +0.00088) **clear** | -0.00045 (-0.00094 to -0.00003) **clearly worse** |
| Double chance log loss | +0.00006 (-0.00023 to +0.00033) | +0.00019 (+0.00006 to +0.00033) **clear** | -0.00014 (-0.00038 to +0.00010) | +0.00075 (+0.00025 to +0.00122) **clear** | +0.00069 (+0.00036 to +0.00101) **clear** | -0.00042 (-0.00085 to -0.00005) **clearly worse** |
| Double chance Brier | -0.00001 (-0.00011 to +0.00010) | +0.00006 (+0.00001 to +0.00011) **clear** | -0.00006 (-0.00016 to +0.00002) | +0.00019 (+0.00003 to +0.00035) **clear** | +0.00020 (+0.00010 to +0.00029) **clear** | -0.00015 (-0.00031 to -0.00001) **clearly worse** |
| Draw log loss | +0.00005 (-0.00022 to +0.00032) | +0.00016 (-0.00007 to +0.00041) | -0.00011 (-0.00027 to +0.00006) | +0.00039 (-0.00012 to +0.00091) | +0.00034 (-0.00001 to +0.00070) | -0.00135 (-0.00220 to -0.00059) **clearly worse** |
| Draw Brier | +0.00001 (-0.00009 to +0.00012) | +0.00006 (-0.00003 to +0.00016) | -0.00004 (-0.00010 to +0.00001) | +0.00011 (-0.00006 to +0.00028) | +0.00010 (-0.00001 to +0.00020) | -0.00050 (-0.00080 to -0.00022) **clearly worse** |

### Each fold

Cagey minus blend (positive: blend better).

| Test fold | Fixtures | Goal margin | Main-line AH | AH all lines | 1X2 |
|---|---|---|---|---|---|
| 2023/24 | 2,704 | -0.00078 (-0.00165 to -0.00010) **clearly worse** | -0.00074 (-0.00129 to -0.00023) **clearly worse** | -0.00049 (-0.00091 to -0.00010) **clearly worse** | -0.00072 (-0.00139 to -0.00008) **clearly worse** |
| 2024/25 | 2,667 | +0.00109 (-0.00022 to +0.00240) | +0.00045 (-0.00027 to +0.00121) | +0.00048 (-0.00011 to +0.00110) | +0.00046 (-0.00041 to +0.00135) |
| validation | 1,305 | +0.00168 (-0.00059 to +0.00350) | +0.00037 (-0.00083 to +0.00133) | +0.00070 (-0.00020 to +0.00144) | +0.00156 (+0.00030 to +0.00278) **clear** |
| retrospective | 1,436 | -0.00009 (-0.00286 to +0.00293) | -0.00024 (-0.00148 to +0.00096) | -0.00046 (-0.00157 to +0.00071) | -0.00079 (-0.00230 to +0.00076) |

### Calibration

Rule v2: home and away 1X2 slopes in 0.90-1.10 and no Bonferroni-clear band more than 5 points off (tenths, 30+ matches). Rule v3: a slope outside 0.90-1.10 also passes when closer to 1 than the baseline's (the blends against the cagey tier, the cagey tier against M).

| Model | 1X2 home slope | away slope | draw slope | Rule v2 | Rule v3 | 1X2 bands (30+) | Main-line cover: slope; bands | DC bands 1X / X2 / 12 (bands checked) |
|---|---|---|---|---|---|---|---|---|
| Pinnacle alone (M) | 1.207 | 1.242 | 1.182 | fail | n/a | 21, 1 failing; widest away 0.7+ +7.9% (n 157, z 2.27) | 1.043; bands pass | pass (8) / fail (9) / pass (4) |
| Cagey tier (D_pow2) | 1.146 | 1.190 | 1.048 | fail | fail (vs M) | 23, 1 failing; widest away 0.7+ +6.1% (n 177, z 1.86) | 0.990; bands pass | pass (9) / fail (10) / pass (4) |
| Cagey sharpened (p^a) | 1.131 | 1.174 | 1.019 | fail | fail (vs cagey) | 23, 1 failing; widest away 0.7+ +5.7% (n 180, z 1.76) | 0.967; bands pass | pass (9) / fail (10) / pass (4) |
| Blend | 1.128 | 1.169 | 1.007 | fail | fail (vs cagey) | 23, 1 failing; widest away 0.5+ +6.0% (n 487, z 2.66) | 0.952; bands pass | pass (9) / fail (10) / pass (4) |
| Blend + draw term | 1.113 | 1.154 | 0.938 | fail | fail (vs cagey) | 23, 1 failing; widest home 0.1+ -5.2% (n 627, z 3.57) | 0.992; bands pass | pass (9) / fail (10) / pass (4) |

A double chance event is the complement of one 1X2 outcome (1X = not away), so its calibration slope equals that outcome's: 1X the away slope, X2 the home slope, 12 the draw slope. Its bands differ, and are checked separately (tenths, 30+ matches, failing as v2 fails a band).

### Flat-stake returns at the main line

One unit on every main-line side (home and away) whose edge after a cost of 1% of stake beats the threshold; the cost is also deducted from each return. Pinnacle prices; the favourite is the side giving goals (at line 0, the shorter price). Week-bootstrap 95% intervals.

| Model choosing the bets | Edge threshold | All: bets, ROI (95%) | Favourite side | Underdog side |
|---|---|---|---|---|
| Cagey tier (D_pow2) | 0.00 | 375: +5.8% (-3.6% to +15.8%) | 5: +68.8% (+51.2% to +86.0%) | 370: +5.0% (-4.7% to +15.1%) |
| Cagey tier (D_pow2) | 0.02 | 98: +17.5% (-0.4% to +36.5%) | 1: +41.5%  | 97: +17.3% (-0.4% to +35.9%) |
| Cagey tier (D_pow2) | 0.04 | 25: +17.2% (-23.0% to +56.5%) | 0 | 25: +17.2% (-23.0% to +56.5%) |
| Cagey tier (D_pow2) | 0.06 | 5: +56.4% (-22.4% to +99.0%) | 0 | 5: +56.4% (-22.4% to +99.0%) |
| Cagey sharpened (p^a) | 0.00 | 466: -1.5% (-10.3% to +7.7%) | 5: +68.8% (+51.2% to +86.0%) | 461: -2.3% (-11.3% to +7.1%) |
| Cagey sharpened (p^a) | 0.02 | 135: +18.9% (+3.7% to +34.2%) | 1: +41.5%  | 134: +18.7% (+3.5% to +34.2%) |
| Cagey sharpened (p^a) | 0.04 | 37: +24.2% (-9.5% to +57.1%) | 0 | 37: +24.2% (-9.5% to +57.1%) |
| Cagey sharpened (p^a) | 0.06 | 8: +21.5% (-51.5% to +73.9%) | 0 | 8: +21.5% (-51.5% to +73.9%) |
| Blend | 0.00 | 680: +3.3% (-3.3% to +10.2%) | 65: +9.9% (-14.3% to +32.4%) | 615: +2.6% (-4.0% to +9.6%) |
| Blend | 0.02 | 187: +4.0% (-8.4% to +16.3%) | 11: -12.1% (-64.7% to +46.1%) | 176: +5.0% (-8.2% to +18.2%) |
| Blend | 0.04 | 60: +2.9% (-18.9% to +26.3%) | 6: -10.9% (-77.2% to +62.8%) | 54: +4.4% (-17.4% to +28.3%) |
| Blend | 0.06 | 17: +20.6% (-24.4% to +64.9%) | 4: -12.6% (-101.0% to +75.8%) | 13: +30.9% (-14.6% to +76.5%) |
| Blend + draw term | 0.00 | 811: +3.3% (-3.1% to +9.7%) | 412: +2.7% (-5.6% to +11.7%) | 399: +3.9% (-4.3% to +12.4%) |
| Blend + draw term | 0.02 | 156: +2.1% (-12.8% to +16.1%) | 30: -13.1% (-45.6% to +15.5%) | 126: +5.7% (-9.5% to +21.1%) |
| Blend + draw term | 0.04 | 54: +5.1% (-18.2% to +28.8%) | 6: -10.9% (-77.2% to +62.8%) | 48: +7.1% (-15.3% to +32.7%) |
| Blend + draw term | 0.06 | 17: +20.6% (-24.4% to +64.9%) | 4: -12.6% (-101.0% to +75.8%) | 13: +30.9% (-14.6% to +76.5%) |

Without the cost (edge > threshold at the quoted price):

| Model choosing the bets | Edge threshold | All: bets, ROI (95%) | Favourite side | Underdog side |
|---|---|---|---|---|
| Cagey tier (D_pow2) | 0.00 | 697: +0.3% (-6.4% to +7.0%) | 16: +36.5% (-9.9% to +72.9%) | 681: -0.5% (-7.2% to +6.3%) |
| Cagey tier (D_pow2) | 0.02 | 195: +8.6% (-4.6% to +22.2%) | 3: +72.8% (+42.5% to +90.0%) | 192: +7.6% (-5.5% to +21.1%) |
| Cagey sharpened (p^a) | 0.00 | 805: -1.0% (-7.1% to +5.4%) | 13: +52.4% (+13.0% to +85.7%) | 792: -1.9% (-8.1% to +4.7%) |
| Cagey sharpened (p^a) | 0.02 | 255: +6.4% (-6.0% to +18.9%) | 3: +72.8% (+42.5% to +90.0%) | 252: +5.6% (-6.8% to +18.1%) |
| Blend | 0.00 | 1375: +0.1% (-4.8% to +5.2%) | 238: +6.0% (-5.1% to +16.0%) | 1137: -1.1% (-6.8% to +4.5%) |
| Blend | 0.02 | 362: +7.5% (-1.6% to +16.6%) | 27: +16.4% (-20.4% to +53.0%) | 335: +6.7% (-2.0% to +16.3%) |
| Blend + draw term | 0.00 | 1786: +1.0% (-2.9% to +4.9%) | 1042: +1.3% (-3.9% to +6.4%) | 744: +0.5% (-6.5% to +7.8%) |
| Blend + draw term | 0.02 | 339: +6.0% (-3.3% to +15.2%) | 117: -0.2% (-17.7% to +15.8%) | 222: +9.3% (-2.4% to +20.8%) |

### By main-line size

Log loss, cagey minus blend (positive: blend better).

| Main line (absolute) | Fixtures | Goal margin | Main-line AH | AH all lines | 1X2 |
|---|---|---|---|---|---|
| 0 to 0.25 | 2,582 | +0.00012 (-0.00115 to +0.00137) | -0.00011 (-0.00087 to +0.00065) | +0.00005 (-0.00048 to +0.00057) | -0.00011 (-0.00087 to +0.00065) |
| 0.5 to 0.75 | 2,087 | +0.00019 (-0.00122 to +0.00154) | -0.00031 (-0.00106 to +0.00041) | -0.00006 (-0.00073 to +0.00057) | +0.00008 (-0.00083 to +0.00103) |
| 1.0 to 1.25 | 1,105 | +0.00016 (-0.00186 to +0.00208) | +0.00011 (-0.00116 to +0.00138) | +0.00019 (-0.00055 to +0.00093) | +0.00038 (-0.00068 to +0.00139) |
| 1.5 and above | 902 | +0.00234 (+0.00024 to +0.00433) **clear** | +0.00052 (-0.00100 to +0.00198) | +0.00075 (-0.00033 to +0.00174) | +0.00112 (-0.00052 to +0.00258) |

Returns by main-line size, edge threshold 0.02 after cost:

| Main line | Model | All | Favourite | Underdog |
|---|---|---|---|---|
| 0 to 0.25 | Cagey tier (D_pow2) | 0 | 0 | 0 |
| 0 to 0.25 | Cagey sharpened (p^a) | 0 | 0 | 0 |
| 0 to 0.25 | Blend | 7: -64.7% (-101.0% to -8.6%) | 1: -101.0%  | 6: -58.7% (-101.0% to +11.4%) |
| 0.5 to 0.75 | Cagey tier (D_pow2) | 0 | 0 | 0 |
| 0.5 to 0.75 | Cagey sharpened (p^a) | 0 | 0 | 0 |
| 0.5 to 0.75 | Blend | 7: -36.3% (-94.8% to +44.3%) | 2: +4.5% (-101.0% to +110.0%) | 5: -52.6% (-101.0% to +43.0%) |
| 1.0 to 1.25 | Cagey tier (D_pow2) | 12: +29.5% (-11.9% to +67.7%) | 0 | 12: +29.5% (-11.9% to +67.7%) |
| 1.0 to 1.25 | Cagey sharpened (p^a) | 22: +39.5% (+4.3% to +69.3%) | 0 | 22: +39.5% (+4.3% to +69.3%) |
| 1.0 to 1.25 | Blend | 39: +12.2% (-14.3% to +36.6%) | 2: +17.5% (-51.0% to +86.0%) | 37: +11.9% (-14.3% to +38.3%) |
| 1.5 and above | Cagey tier (D_pow2) | 86: +15.9% (-4.1% to +36.4%) | 1: +41.5%  | 85: +15.6% (-4.5% to +36.7%) |
| 1.5 and above | Cagey sharpened (p^a) | 113: +14.9% (-1.8% to +32.3%) | 1: +41.5%  | 112: +14.6% (-2.1% to +32.3%) |
| 1.5 and above | Blend | 134: +7.3% (-8.2% to +23.0%) | 6: -12.8% (-80.6% to +82.3%) | 128: +8.3% (-7.9% to +24.3%) |

## 1X2, double chance and the draw (Step 4b)

All from the same margin distributions: home = margin > 0, draw = margin 0, away = margin < 0; double chance the sums of two. No separate model. Log loss and Brier are in the held-out table above; calibration slopes for 1X2 and double chance are in the calibration table.

| Group | Fixtures | Draws observed | Pinnacle alone (M): forecast / log loss | Cagey tier (D_pow2): forecast / log loss | Cagey sharpened (p^a): forecast / log loss | Blend: forecast / log loss | Blend + draw term: forecast / log loss | Draw log loss, cagey minus blend |
|---|---|---|---|---|---|---|---|---|
| all | 6,676 | 25.8% | 24.4% / 0.5607 | 24.5% / 0.5603 | 24.8% / 0.5602 | 24.8% / 0.5603 | 23.9% / 0.5616 | +0.00005 (-0.00022 to +0.00032) |
| line 0 to 0.25 | 2,582 | 30.3% | 28.4% / 0.6144 | 29.0% / 0.6141 | 29.5% / 0.6141 | 29.4% / 0.6142 | 28.5% / 0.6162 | -0.00018 (-0.00057 to +0.00026) |
| line 0.5 to 0.75 | 2,087 | 27.4% | 25.6% / 0.5844 | 25.9% / 0.5842 | 26.2% / 0.5839 | 26.2% / 0.5839 | 25.3% / 0.5853 | +0.00033 (-0.00017 to +0.00087) |
| line 1.0 to 1.25 | 1,105 | 22.2% | 20.9% / 0.5283 | 20.6% / 0.5284 | 20.7% / 0.5281 | 20.7% / 0.5283 | 19.9% / 0.5282 | +0.00009 (-0.00038 to +0.00057) |
| line 1.5 and above | 902 | 13.6% | 14.4% / 0.3913 | 13.3% / 0.3903 | 13.3% / 0.3902 | 13.3% / 0.3903 | 12.6% / 0.3913 | -0.00002 (-0.00094 to +0.00085) |
| balanced | 2,223 | 30.2% | 28.2% / 0.6132 | 28.7% / 0.6128 | 29.2% / 0.6127 | 29.2% / 0.6129 | 28.3% / 0.6150 | -0.00015 (-0.00062 to +0.00033) |

Draw calibration by band (2% wide, 30+ matches), all held-out matches; failing = more than 5 points off and Bonferroni-clear:

| Model | Draw slope | Bands | Band: forecast vs observed |
|---|---|---|---|
| Pinnacle alone (M) | 1.182 | pass | 0.06: 7.1% vs 2.9% (n 35, z 1.0); 0.08: 9.1% vs 5.7% (n 35, z 0.7); 0.10: 11.1% vs 10.0% (n 110, z 0.4); 0.12: 13.1% vs 9.2% (n 173, z 1.5); 0.14: 15.0% vs 18.1% (n 215, z 1.3); 0.16: 17.1% vs 16.1% (n 310, z 0.4); 0.18: 19.1% vs 18.5% (n 406, z 0.3); 0.20: 21.1% vs 23.7% (n 482, z 1.4); 0.22: 23.1% vs 23.6% (n 691, z 0.3); 0.24: 25.1% vs 25.6% (n 1119, z 0.4); 0.26: 27.0% vs 31.5% (n 1397, z 3.8); 0.28: 28.9% vs 30.0% (n 1027, z 0.8); 0.30: 30.8% vs 32.7% (n 535, z 1.0); 0.32: 32.7% vs 31.2% (n 128, z 0.3) |
| Cagey tier (D_pow2) | 1.048 | pass | 0.06: 7.0% vs 6.1% (n 33, z 0.2); 0.08: 9.2% vs 7.1% (n 84, z 0.7); 0.10: 11.1% vs 9.6% (n 135, z 0.5); 0.12: 13.1% vs 16.5% (n 188, z 1.4); 0.14: 15.1% vs 13.7% (n 205, z 0.6); 0.16: 17.0% vs 19.9% (n 296, z 1.3); 0.18: 19.0% vs 17.7% (n 384, z 0.6); 0.20: 21.0% vs 25.1% (n 442, z 2.1); 0.22: 23.1% vs 22.8% (n 615, z 0.2); 0.24: 25.1% vs 25.6% (n 975, z 0.4); 0.26: 27.0% vs 30.2% (n 1268, z 2.5); 0.28: 28.9% vs 31.0% (n 1083, z 1.5); 0.30: 30.9% vs 31.1% (n 682, z 0.1); 0.32: 32.7% vs 32.9% (n 219, z 0.0); 0.34: 34.6% vs 30.3% (n 33, z 0.5) |
| Cagey sharpened (p^a) | 1.019 | pass | 0.04: 5.2% vs 3.1% (n 32, z 0.5); 0.06: 7.1% vs 6.2% (n 32, z 0.2); 0.08: 9.2% vs 7.1% (n 84, z 0.7); 0.10: 11.0% vs 9.8% (n 132, z 0.4); 0.12: 13.0% vs 16.4% (n 189, z 1.4); 0.14: 15.1% vs 14.4% (n 195, z 0.3); 0.16: 17.0% vs 19.2% (n 291, z 1.0); 0.18: 19.0% vs 17.0% (n 370, z 1.0); 0.20: 21.1% vs 25.7% (n 417, z 2.3); 0.22: 23.1% vs 22.8% (n 571, z 0.2); 0.24: 25.1% vs 24.4% (n 849, z 0.5); 0.26: 27.0% vs 29.2% (n 1201, z 1.7); 0.28: 28.9% vs 31.7% (n 1160, z 2.1); 0.30: 30.9% vs 29.8% (n 755, z 0.7); 0.32: 32.8% vs 34.5% (n 319, z 0.7); 0.34: 34.6% vs 34.3% (n 67, z 0.1) |
| Blend | 1.007 | pass | 0.04: 5.0% vs 0.0% (n 32, z 1.3); 0.06: 7.0% vs 8.3% (n 36, z 0.3); 0.08: 9.2% vs 8.0% (n 87, z 0.4); 0.10: 11.0% vs 8.8% (n 137, z 0.9); 0.12: 13.0% vs 16.8% (n 179, z 1.5); 0.14: 15.0% vs 16.0% (n 194, z 0.4); 0.16: 17.0% vs 18.4% (n 310, z 0.6); 0.18: 19.0% vs 18.5% (n 367, z 0.3); 0.20: 21.1% vs 24.1% (n 406, z 1.5); 0.22: 23.1% vs 23.4% (n 586, z 0.2); 0.24: 25.1% vs 23.9% (n 857, z 0.8); 0.26: 27.0% vs 29.7% (n 1209, z 2.1); 0.28: 28.9% vs 31.9% (n 1131, z 2.2); 0.30: 30.9% vs 29.5% (n 748, z 0.8); 0.32: 32.8% vs 34.0% (n 318, z 0.4); 0.34: 34.7% vs 35.3% (n 68, z 0.1) |
| Blend + draw term | 0.938 | pass | 0.04: 5.0% vs 2.7% (n 37, z 0.6); 0.06: 7.2% vs 5.0% (n 40, z 0.5); 0.08: 9.1% vs 10.2% (n 108, z 0.4); 0.10: 11.0% vs 11.5% (n 157, z 0.2); 0.12: 13.0% vs 16.2% (n 198, z 1.3); 0.14: 15.0% vs 16.2% (n 234, z 0.5); 0.16: 17.1% vs 17.8% (n 349, z 0.3); 0.18: 19.0% vs 19.7% (n 396, z 0.3); 0.20: 21.1% vs 26.3% (n 495, z 2.8); 0.22: 23.0% vs 24.9% (n 776, z 1.2); 0.24: 25.0% vs 28.3% (n 1014, z 2.4); 0.26: 27.0% vs 29.2% (n 1082, z 1.7); 0.28: 28.9% vs 31.2% (n 907, z 1.5); 0.30: 30.9% vs 29.1% (n 543, z 0.9); 0.32: 32.8% vs 34.8% (n 264, z 0.7); 0.34: 34.7% vs 32.3% (n 62, z 0.4) |

## Retrospective (Bet365 margin removed, synthetic Pinnacle-like prices; diagnostic only)

| Metric | Pinnacle alone (M) | Cagey tier (D_pow2) | Cagey sharpened (p^a) | Blend | Blend + draw term |
|---|---|---|---|---|---|
| Goal margin log loss | 1.88161 | 1.87885 | 1.87800 | 1.87894 | 1.87900 |
| Goal margin Brier | 0.81624 | 0.81492 | 0.81476 | 0.81480 | 0.81483 |
| Main-line AH log loss | 0.97819 | 0.97675 | 0.97649 | 0.97699 | 0.97702 |
| Main-line AH Brier | 0.61299 | 0.61222 | 0.61209 | 0.61253 | 0.61255 |
| AH all lines log loss (release metric) | 0.71315 | 0.71220 | 0.71217 | 0.71266 | 0.71267 |
| 1X2 log loss | 0.96976 | 0.96918 | 0.96966 | 0.96997 | 0.97002 |
| 1X2 Brier | 0.57532 | 0.57492 | 0.57512 | 0.57530 | 0.57533 |
| Double chance log loss | 0.56714 | 0.56670 | 0.56689 | 0.56707 | 0.56709 |
| Double chance Brier | 0.19177 | 0.19164 | 0.19171 | 0.19177 | 0.19178 |
| Draw log loss | 0.53597 | 0.53531 | 0.53571 | 0.53561 | 0.53566 |
| Draw Brier | 0.17660 | 0.17641 | 0.17656 | 0.17652 | 0.17654 |

Differences (positive: the second model is better), 95% interval, whole weeks resampled:

| Metric | Cagey minus blend | Of which: cagey minus sharpened cagey | Of which: sharpened cagey minus blend (research) | M minus blend | M minus cagey | Blend minus blend + draw |
|---|---|---|---|---|---|---|
| Goal margin log loss | -0.00009 (-0.00286 to +0.00293) | +0.00085 (-0.00180 to +0.00368) | -0.00094 (-0.00191 to +0.00008) | +0.00267 (-0.00429 to +0.01055) | +0.00277 (-0.00187 to +0.00768) | -0.00007 (-0.00013 to -0.00000) **clearly worse** |
| Goal margin Brier | +0.00012 (-0.00052 to +0.00078) | +0.00015 (-0.00048 to +0.00083) | -0.00004 (-0.00026 to +0.00016) | +0.00144 (-0.00061 to +0.00363) | +0.00132 (-0.00021 to +0.00292) | -0.00003 (-0.00006 to +0.00000) |
| Main-line AH log loss | -0.00024 (-0.00148 to +0.00096) | +0.00025 (-0.00066 to +0.00121) | -0.00050 (-0.00134 to +0.00029) | +0.00119 (-0.00162 to +0.00428) | +0.00144 (-0.00049 to +0.00350) | -0.00002 (-0.00008 to +0.00003) |
| Main-line AH Brier | -0.00031 (-0.00123 to +0.00056) | +0.00013 (-0.00044 to +0.00072) | -0.00044 (-0.00116 to +0.00023) | +0.00045 (-0.00138 to +0.00242) | +0.00076 (-0.00044 to +0.00204) | -0.00002 (-0.00005 to +0.00003) |
| AH all lines log loss (release metric) | -0.00046 (-0.00157 to +0.00071) | +0.00003 (-0.00088 to +0.00101) | -0.00049 (-0.00106 to +0.00006) | +0.00049 (-0.00202 to +0.00318) | +0.00095 (-0.00056 to +0.00258) | -0.00001 (-0.00004 to +0.00001) |
| 1X2 log loss | -0.00079 (-0.00230 to +0.00076) | -0.00048 (-0.00157 to +0.00078) | -0.00031 (-0.00129 to +0.00058) | -0.00021 (-0.00312 to +0.00277) | +0.00058 (-0.00097 to +0.00223) | -0.00005 (-0.00012 to +0.00002) |
| 1X2 Brier | -0.00038 (-0.00120 to +0.00043) | -0.00020 (-0.00072 to +0.00039) | -0.00018 (-0.00079 to +0.00037) | +0.00002 (-0.00157 to +0.00162) | +0.00040 (-0.00050 to +0.00130) | -0.00003 (-0.00007 to +0.00001) |
| Double chance log loss | -0.00037 (-0.00113 to +0.00040) | -0.00019 (-0.00068 to +0.00039) | -0.00018 (-0.00074 to +0.00032) | +0.00008 (-0.00146 to +0.00165) | +0.00044 (-0.00044 to +0.00135) | -0.00003 (-0.00006 to +0.00001) |
| Double chance Brier | -0.00013 (-0.00040 to +0.00014) | -0.00007 (-0.00024 to +0.00013) | -0.00006 (-0.00026 to +0.00012) | +0.00001 (-0.00052 to +0.00054) | +0.00013 (-0.00017 to +0.00043) | -0.00001 (-0.00002 to +0.00000) |
| Draw log loss | -0.00029 (-0.00103 to +0.00046) | -0.00040 (-0.00117 to +0.00045) | +0.00010 (-0.00044 to +0.00056) | +0.00037 (-0.00100 to +0.00170) | +0.00066 (-0.00024 to +0.00148) | -0.00005 (-0.00011 to +0.00002) |
| Draw Brier | -0.00011 (-0.00040 to +0.00019) | -0.00015 (-0.00046 to +0.00018) | +0.00004 (-0.00011 to +0.00017) | +0.00008 (-0.00040 to +0.00053) | +0.00019 (-0.00007 to +0.00043) | -0.00002 (-0.00004 to +0.00001) |

Calibration:

| Model | 1X2 home slope | away slope | draw slope | Rule v2 | Rule v3 | 1X2 bands (30+) | Main-line cover: slope; bands | DC bands 1X / X2 / 12 (bands checked) |
|---|---|---|---|---|---|---|---|---|
| Pinnacle alone (M) | 1.123 | 1.057 | 1.295 | fail | n/a | 18, 0 failing; widest home 0.8+ +9.3% (n 30, z 1.39) | 0.515; bands pass | pass (7) / pass (8) / pass (3) |
| Cagey tier (D_pow2) | 1.058 | 1.005 | 1.141 | pass | pass (vs M) | 18, 0 failing; widest away 0.4+ +7.4% (n 156, z 1.87) | 0.493; bands pass | pass (7) / pass (8) / pass (3) |
| Cagey sharpened (p^a) | 1.031 | 0.979 | 1.096 | pass | pass (vs cagey) | 18, 0 failing; widest home 0.6+ +5.0% (n 150, z 1.28) | 0.474; bands fail | pass (7) / pass (8) / pass (3) |
| Blend | 1.015 | 0.963 | 1.057 | pass | pass (vs cagey) | 19, 0 failing; widest away 0.4+ +8.4% (n 151, z 2.07) | 0.439; bands pass | pass (8) / pass (8) / pass (3) |
| Blend + draw term | 1.016 | 0.964 | 1.058 | pass | pass (vs cagey) | 19, 0 failing; widest away 0.4+ +7.7% (n 151, z 1.90) | 0.438; bands pass | pass (8) / pass (8) / pass (3) |

A double chance event is the complement of one 1X2 outcome (1X = not away), so its calibration slope equals that outcome's: 1X the away slope, X2 the home slope, 12 the draw slope. Its bands differ, and are checked separately (tenths, 30+ matches, failing as v2 fails a band).

Returns (edge after cost):

| Model choosing the bets | Edge threshold | All: bets, ROI (95%) | Favourite side | Underdog side |
|---|---|---|---|---|
| Cagey tier (D_pow2) | 0.00 | 97: -14.9% (-39.1% to +9.9%) | 13: +6.1% (-41.6% to +76.5%) | 84: -18.2% (-43.4% to +5.8%) |
| Cagey tier (D_pow2) | 0.02 | 33: -2.4% (-34.6% to +29.3%) | 4: +24.6% (-51.0% to +100.3%) | 29: -6.2% (-39.8% to +30.0%) |
| Cagey tier (D_pow2) | 0.04 | 8: -1.6% (-74.2% to +61.1%) | 0 | 8: -1.6% (-74.2% to +61.1%) |
| Cagey sharpened (p^a) | 0.00 | 120: -11.6% (-30.6% to +7.2%) | 10: -1.0% (-54.7% to +71.6%) | 110: -12.6% (-31.2% to +5.8%) |
| Cagey sharpened (p^a) | 0.02 | 48: -13.4% (-38.9% to +11.6%) | 3: -0.1% (-101.0% to +101.6%) | 45: -14.3% (-41.9% to +10.6%) |
| Cagey sharpened (p^a) | 0.04 | 16: -8.2% (-60.7% to +42.1%) | 0 | 16: -8.2% (-60.7% to +42.1%) |
| Blend | 0.00 | 155: -7.1% (-23.3% to +9.1%) | 62: -4.9% (-30.8% to +15.4%) | 93: -8.6% (-29.3% to +11.6%) |
| Blend | 0.02 | 51: -16.3% (-41.5% to +7.7%) | 19: -25.3% (-63.0% to +1.9%) | 32: -11.0% (-43.7% to +20.0%) |
| Blend | 0.04 | 15: -22.2% (-68.1% to +34.2%) | 8: -51.0% (-89.9% to +13.3%) | 7: +10.8% (-72.1% to +70.9%) |
| Blend + draw term | 0.00 | 156: -6.5% (-23.4% to +9.7%) | 61: -3.3% (-28.8% to +15.8%) | 95: -8.6% (-28.0% to +12.0%) |
| Blend + draw term | 0.02 | 51: -16.1% (-39.1% to +7.9%) | 18: -28.9% (-64.5% to -1.5%) | 33: -9.1% (-40.5% to +22.5%) |
| Blend + draw term | 0.04 | 15: -22.2% (-68.1% to +34.2%) | 8: -51.0% (-89.9% to +13.3%) | 7: +10.8% (-72.1% to +70.9%) |

## Pricing every line from the blend (Step 3)

Last validation match, `SerieA|2026-01-15|Verona|Bologna`, validation-fold weights. The files quote only the main line (home +0.25), so only that line has an edge; live, the feed quotes every line and `ah_blend.price_lines` prices each one the same way.

| Side | Line | Win | Half win | Refund | Half loss | Loss | Fair odds | Price | Edge |
|---|---|---|---|---|---|---|---|---|---|
| home | -1.50 | 0.081 | 0.000 | 0.000 | 0.000 | 0.919 | 12.384 |  |  |
| away | +1.50 | 0.919 | 0.000 | 0.000 | 0.000 | 0.081 | 1.088 |  |  |
| home | -1.25 | 0.081 | 0.000 | 0.000 | 0.178 | 0.742 | 11.285 |  |  |
| away | +1.25 | 0.742 | 0.178 | 0.000 | 0.000 | 0.081 | 1.097 |  |  |
| home | -1.00 | 0.081 | 0.000 | 0.178 | 0.000 | 0.742 | 10.185 |  |  |
| away | +1.00 | 0.742 | 0.000 | 0.178 | 0.000 | 0.081 | 1.109 |  |  |
| home | -0.75 | 0.081 | 0.178 | 0.000 | 0.000 | 0.742 | 5.375 |  |  |
| away | +0.75 | 0.742 | 0.000 | 0.000 | 0.178 | 0.081 | 1.229 |  |  |
| home | -0.50 | 0.258 | 0.000 | 0.000 | 0.000 | 0.742 | 3.872 |  |  |
| away | +0.50 | 0.742 | 0.000 | 0.000 | 0.000 | 0.258 | 1.348 |  |  |
| home | -0.25 | 0.258 | 0.000 | 0.000 | 0.306 | 0.436 | 3.279 |  |  |
| away | +0.25 | 0.436 | 0.306 | 0.000 | 0.000 | 0.258 | 1.439 |  |  |
| home | +0.00 | 0.258 | 0.000 | 0.306 | 0.000 | 0.436 | 2.687 |  |  |
| away | +0.00 | 0.436 | 0.000 | 0.306 | 0.000 | 0.258 | 1.593 |  |  |
| home | +0.25 | 0.258 | 0.306 | 0.000 | 0.000 | 0.436 | 2.059 | 2.05 | -0.4% |
| away | -0.25 | 0.436 | 0.000 | 0.000 | 0.306 | 0.258 | 1.944 | 1.86 | -3.7% |
| home | +0.50 | 0.564 | 0.000 | 0.000 | 0.000 | 0.436 | 1.772 |  |  |
| away | -0.50 | 0.436 | 0.000 | 0.000 | 0.000 | 0.564 | 2.295 |  |  |
| home | +0.75 | 0.564 | 0.000 | 0.000 | 0.255 | 0.181 | 1.546 |  |  |
| away | -0.75 | 0.181 | 0.255 | 0.000 | 0.000 | 0.564 | 2.830 |  |  |
| home | +1.00 | 0.564 | 0.000 | 0.255 | 0.000 | 0.181 | 1.321 |  |  |
| away | -1.00 | 0.181 | 0.000 | 0.255 | 0.000 | 0.564 | 4.119 |  |  |
| home | +1.25 | 0.564 | 0.255 | 0.000 | 0.000 | 0.181 | 1.262 |  |  |
| away | -1.25 | 0.181 | 0.000 | 0.000 | 0.255 | 0.564 | 4.823 |  |  |
| home | +1.50 | 0.819 | 0.000 | 0.000 | 0.000 | 0.181 | 1.221 |  |  |
| away | -1.50 | 0.181 | 0.000 | 0.000 | 0.000 | 0.819 | 5.527 |  |  |

## Holdout (Step 5): not scored

The frozen blend is scored once on the untouched holdout only after these folds are reviewed. That needs the blend registered as a harness candidate and a declaration (candidate, baseline D_pow2, primary metric, calibration rule) committed before the run; neither is in this PR.
