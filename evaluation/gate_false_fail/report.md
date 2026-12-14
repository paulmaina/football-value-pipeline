# How often does the release gate fail a good model?

Rule `evaluation/gate_false_fail/rule.md` (fixed before any figure). Evaluation only; no holdout read. 1,000 repetitions per league and truth, seed 20261214. Written by `scripts/gate_false_fail.py`. A share is the share of repetitions that FAIL the rule; a perfectly calibrated model should fail rarely.

## 1. A perfectly calibrated model on the development matches

Gate G0 = S0 (no-loss slope 0.90-1.10) + B0 (no line band x tenth with 30+ matches off by more than 5 points) + L0 (AH all lines log loss better than the baseline, week-resampled 95% interval above zero). The 1X2 v2 column is the main gate's calibration rule (context).

### Truth cagey-shaped (D_pow2); log-loss baseline D

| Scope | Matches | Events | Bands checked | Slope 95% range | True gain | S0 fails | B0 fails | S0 or B0 | L0 fails | G0 fails | 1X2 v2 fails |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 684 | 7,531 | 19 | 0.91-1.11 | +0.0002 | 5.5% | 99.7% | 99.7% | 92.5% | 100.0% | 57.0% |
| Championship | 1,628 | 16,399 | 16 | 0.93-1.07 | +0.0003 | 0.9% | 89.7% | 89.7% | 88.3% | 99.4% | 51.7% |
| EPL | 989 | 10,710 | 22 | 0.91-1.09 | +0.0003 | 3.0% | 98.6% | 98.6% | 90.7% | 99.9% | 41.0% |
| Eight leagues pooled | 6,875 | 72,034 | 27 | 0.97-1.03 | +0.0004 | 0.0% | 92.4% | 92.4% | 63.0% | 97.2% | 3.8% |
| Eredivisie | 709 | 7,724 | 25 | 0.90-1.10 | +0.0004 | 5.0% | 100.0% | 100.0% | 89.9% | 100.0% | 47.3% |
| LaLiga | 1,004 | 9,953 | 21 | 0.91-1.09 | +0.0005 | 2.8% | 99.6% | 99.6% | 88.5% | 100.0% | 52.2% |
| Ligue1 | 866 | 9,069 | 18 | 0.91-1.10 | +0.0003 | 3.1% | 99.2% | 99.3% | 93.1% | 100.0% | 51.0% |
| PrimeiraLiga | 719 | 7,259 | 23 | 0.90-1.10 | +0.0008 | 5.1% | 99.8% | 99.8% | 86.5% | 100.0% | 50.8% |
| SerieA | 1,004 | 10,096 | 16 | 0.92-1.09 | +0.0005 | 2.8% | 88.0% | 88.1% | 89.0% | 99.1% | 46.4% |
| SuperLig | 900 | 9,692 | 22 | 0.92-1.09 | +0.0003 | 1.9% | 100.0% | 100.0% | 91.3% | 100.0% | 53.3% |

Bands that fail B0 in at least 5% of repetitions (line band, tenth, matches): Ligue1 -2 0.5-0.6 (30 matches) 60.2%; Bundesliga +1 0.4-0.5 (33 matches) 58.8%; Eredivisie +1 0.4-0.5 (40 matches) 58.7%; Ligue1 +2 0.6-0.7 (32 matches) 58.4%; Eight leagues pooled +3 0.6-0.7 (31 matches) 55.8%; Eredivisie -3 0.4-0.5 (31 matches) 52.6%; Eredivisie +2 0.5-0.6 (39 matches) 52.3%; LaLiga +1 0.4-0.5 (30 matches) 52.1%; SuperLig +3 0.7-0.8 (30 matches) 51.9%; LaLiga -2 0.5-0.6 (46 matches) 50.0%; Championship -2 0.4-0.5 (55 matches) 49.9%; Bundesliga -2 0.4-0.5 (64 matches) 49.8%.

### Truth research-shaped (C6); log-loss baseline C

| Scope | Matches | Events | Bands checked | Slope 95% range | True gain | S0 fails | B0 fails | S0 or B0 | L0 fails | G0 fails | 1X2 v2 fails |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 684 | 7,531 | 21 | 0.84-1.16 | +0.0010 | 27.3% | 100.0% | 100.0% | 86.3% | 100.0% | 61.9% |
| Championship | 1,628 | 16,399 | 19 | 0.90-1.10 | +0.0006 | 5.0% | 98.2% | 98.2% | 79.9% | 99.7% | 51.5% |
| EPL | 989 | 10,710 | 21 | 0.89-1.13 | +0.0009 | 10.5% | 99.7% | 99.7% | 84.4% | 100.0% | 48.1% |
| Eight leagues pooled | 6,875 | 72,034 | 35 | 0.95-1.05 | +0.0009 | 0.0% | 99.9% | 99.9% | 29.9% | 99.9% | 4.8% |
| Eredivisie | 709 | 7,724 | 23 | 0.84-1.15 | +0.0012 | 21.5% | 100.0% | 100.0% | 82.7% | 100.0% | 50.2% |
| LaLiga | 1,004 | 9,953 | 21 | 0.87-1.13 | +0.0009 | 12.6% | 99.9% | 99.9% | 83.4% | 100.0% | 55.3% |
| Ligue1 | 866 | 9,069 | 18 | 0.86-1.13 | +0.0008 | 14.4% | 99.1% | 99.2% | 87.8% | 100.0% | 56.1% |
| PrimeiraLiga | 719 | 7,259 | 21 | 0.85-1.16 | +0.0011 | 21.5% | 99.9% | 99.9% | 83.5% | 100.0% | 55.1% |
| SerieA | 1,004 | 10,096 | 18 | 0.86-1.13 | +0.0009 | 13.1% | 99.1% | 99.1% | 81.4% | 99.9% | 53.0% |
| SuperLig | 900 | 9,692 | 23 | 0.86-1.14 | +0.0009 | 16.1% | 99.9% | 99.9% | 86.4% | 100.0% | 58.8% |

Bands that fail B0 in at least 5% of repetitions (line band, tenth, matches): SerieA +0 0.3-0.4 (32 matches) 66.6%; Bundesliga +0 0.3-0.4 (40 matches) 62.7%; LaLiga -2 0.3-0.4 (34 matches) 61.4%; Bundesliga -1 0.3-0.4 (33 matches) 60.8%; LaLiga +0 0.3-0.4 (33 matches) 60.7%; SuperLig -2 0.5-0.6 (35 matches) 60.4%; Bundesliga -2 0.3-0.4 (33 matches) 60.0%; LaLiga -2 0.5-0.6 (37 matches) 59.3%; Bundesliga -2 0.5-0.6 (33 matches) 59.1%; Ligue1 -2 0.4-0.5 (44 matches) 58.1%; LaLiga -2 0.4-0.5 (50 matches) 56.8%; Eredivisie +2 0.5-0.6 (35 matches) 56.7%.

## 2. Pinnacle margin-free AH probabilities (quoted lines only)

Pinnacle's main line, margin removed proportionally; each side priced in (1.20, 2.00] is an event, scored on the settlement the price is fair for (half lines: exactly the no-loss event). L0 here is the quoted line's log loss against C6 and against M. "Failed" lists every rule that fails.

| Scope | Period | Matches | Events | Slope | B0 failing bands | Gain vs C6 (95% interval) | Gain vs M (95% interval) | Picks: observed minus forecast | Picks ROI | Failed |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |
| Bundesliga | development | 684 | 943 | 2.11 | 4 | +0.0273 (+0.0128 to +0.0423) | -0.0001 (-0.0004 to +0.0003) | +0.019 | 1.0% | S0, B0, L0 vs M |
| Bundesliga | development, half lines only | 140 | 197 | -0.13 | 0 | +0.0110 (-0.0218 to +0.0429) | -0.0004 (-0.0014 to +0.0005) | -0.032 | -8.5% | S0, L0 vs C6, L0 vs M |
| Bundesliga | validation | 141 | 205 | 2.21 | 1 | +0.0464 (+0.0161 to +0.0776) | +0.0007 (+0.0002 to +0.0013) | +0.040 | 4.6% | S0, B0 |
| Bundesliga | validation, half lines only | 35 | 53 | 6.24 | 0 | +0.0562 (-0.0107 to +0.1541) | -0.0004 (-0.0018 to +0.0012) | +0.142 | 24.7% | S0, L0 vs C6, L0 vs M |
| Championship | development | 1,628 | 2,235 | 1.51 | 2 | +0.0149 (+0.0056 to +0.0251) | -0.0000 (-0.0002 to +0.0001) | +0.014 | -0.2% | S0, B0, L0 vs M |
| Championship | development, half lines only | 388 | 553 | 2.38 | 1 | +0.0235 (+0.0025 to +0.0478) | +0.0002 (-0.0002 to +0.0005) | +0.026 | 2.2% | S0, B0, L0 vs M |
| Championship | validation | 258 | 370 | 0.79 | 1 | +0.0178 (-0.0013 to +0.0402) | -0.0004 (-0.0010 to +0.0002) | +0.000 | -3.0% | S0, B0, L0 vs C6, L0 vs M |
| Championship | validation, half lines only | 59 | 82 | 3.33 | 0 | +0.0237 (-0.0105 to +0.0661) | -0.0006 (-0.0019 to +0.0010) | +0.039 | 3.9% | S0, L0 vs C6, L0 vs M |
| EPL | development | 989 | 1,342 | 0.70 | 3 | +0.0136 (+0.0035 to +0.0240) | -0.0003 (-0.0006 to -0.0000) | -0.004 | -2.8% | S0, B0, B1, B3, L0 vs M, L1 vs M |
| EPL | development, half lines only | 239 | 329 | -0.69 | 2 | +0.0079 (-0.0172 to +0.0309) | -0.0006 (-0.0013 to +0.0002) | -0.024 | -6.9% | S0, B0, L0 vs C6, L0 vs M |
| EPL | validation | 208 | 283 | -0.68 | 2 | +0.0028 (-0.0214 to +0.0265) | -0.0001 (-0.0008 to +0.0005) | +0.015 | 0.5% | S0, B0, L0 vs C6, L0 vs M |
| EPL | validation, half lines only | 51 | 72 | -2.28 | 0 | -0.0178 (-0.0576 to +0.0230) | -0.0008 (-0.0026 to +0.0011) | -0.028 | -7.9% | S0, L0 vs C6, L0 vs M |
| Eight leagues pooled | development | 6,875 | 9,472 | 1.38 | 3 | +0.0210 (+0.0166 to +0.0261) | -0.0000 (-0.0001 to +0.0001) | +0.003 | -1.7% | S0, B0, B3, L0 vs M |
| Eight leagues pooled | development, half lines only | 1,576 | 2,239 | 1.41 | 0 | +0.0177 (+0.0087 to +0.0267) | -0.0000 (-0.0003 to +0.0002) | +0.005 | -1.6% | S0, L0 vs M |
| Eight leagues pooled | validation | 1,305 | 1,836 | 0.78 | 4 | +0.0172 (+0.0069 to +0.0261) | +0.0000 (-0.0003 to +0.0003) | -0.003 | -2.8% | S0, B0, B3, L0 vs M |
| Eight leagues pooled | validation, half lines only | 316 | 443 | 1.85 | 4 | +0.0085 (-0.0048 to +0.0221) | -0.0008 (-0.0015 to +0.0000) | +0.013 | -0.6% | S0, B0, B1, B3, L0 vs C6, L0 vs M |
| Eredivisie | development | 709 | 1,065 | 1.33 | 2 | +0.0161 (+0.0011 to +0.0314) | -0.0002 (-0.0007 to +0.0002) | -0.009 | -4.2% | S0, B0, L0 vs M |
| Eredivisie | development, half lines only | 164 | 248 | 1.41 | 3 | +0.0043 (-0.0167 to +0.0243) | -0.0003 (-0.0015 to +0.0009) | -0.016 | -6.2% | S0, B0, L0 vs C6, L0 vs M |
| Eredivisie | validation | 141 | 207 | 0.18 | 1 | +0.0239 (-0.0050 to +0.0544) | -0.0006 (-0.0019 to +0.0008) | -0.045 | -10.4% | S0, B0, P-ROI, L0 vs C6, L0 vs M |
| Eredivisie | validation, half lines only | 33 | 46 | -1.41 | 0 | -0.0389 (-0.0818 to +0.0055) | -0.0018 (-0.0038 to +0.0002) | -0.038 | -10.7% | S0, L0 vs C6, L0 vs M |
| LaLiga | development | 1,004 | 1,326 | 1.23 | 3 | +0.0198 (+0.0103 to +0.0291) | +0.0002 (-0.0000 to +0.0005) | +0.005 | -1.3% | S0, B0, B3, L0 vs M |
| LaLiga | development, half lines only | 230 | 317 | 1.30 | 3 | +0.0271 (+0.0042 to +0.0482) | +0.0005 (-0.0001 to +0.0011) | +0.008 | -1.0% | S0, B0, B3, L0 vs M |
| LaLiga | validation | 186 | 254 | 1.45 | 2 | +0.0045 (-0.0169 to +0.0263) | -0.0001 (-0.0007 to +0.0005) | +0.028 | 2.5% | S0, B0, L0 vs C6, L0 vs M |
| LaLiga | validation, half lines only | 34 | 48 | 6.72 | 0 | +0.0113 (-0.0296 to +0.0524) | -0.0009 (-0.0017 to -0.0000) | +0.042 | 5.3% | S0, L0 vs C6, L0 vs M, L1 vs M |
| Ligue1 | development | 866 | 1,135 | 2.30 | 3 | +0.0136 (+0.0028 to +0.0245) | -0.0001 (-0.0004 to +0.0002) | +0.009 | -0.7% | S0, B0, B1, B3, L0 vs M |
| Ligue1 | development, half lines only | 197 | 268 | 4.71 | 1 | +0.0191 (-0.0019 to +0.0426) | -0.0004 (-0.0012 to +0.0004) | +0.057 | 8.4% | S0, B0, B1, L0 vs C6, L0 vs M |
| Ligue1 | validation | 150 | 202 | -1.78 | 1 | +0.0188 (-0.0049 to +0.0445) | -0.0002 (-0.0010 to +0.0006) | -0.057 | -11.4% | S0, B0, L0 vs C6, L0 vs M |
| Ligue1 | validation, half lines only | 42 | 57 | 1.70 | 0 | +0.0537 (-0.0093 to +0.1112) | +0.0011 (-0.0003 to +0.0026) | -0.017 | -5.9% | S0, L0 vs C6, L0 vs M |
| PrimeiraLiga | development | 719 | 1,020 | 1.98 | 7 | +0.0267 (+0.0097 to +0.0469) | +0.0002 (-0.0001 to +0.0006) | +0.007 | -1.4% | S0, B0, B3, L0 vs M |
| PrimeiraLiga | development, half lines only | 168 | 242 | 1.39 | 1 | -0.0117 (-0.0319 to +0.0084) | +0.0000 (-0.0009 to +0.0009) | -0.007 | -4.6% | S0, B0, L0 vs C6, L0 vs M |
| PrimeiraLiga | validation | 152 | 227 | 2.77 | 0 | +0.0011 (-0.0274 to +0.0315) | +0.0007 (-0.0007 to +0.0019) | +0.008 | -2.0% | S0, L0 vs C6, L0 vs M |
| PrimeiraLiga | validation, half lines only | 36 | 49 | 5.61 | 0 | +0.0147 (-0.0295 to +0.0612) | -0.0003 (-0.0023 to +0.0021) | +0.060 | 6.7% | S0, L0 vs C6, L0 vs M |
| SerieA | development | 1,004 | 1,332 | 0.74 | 2 | +0.0130 (+0.0028 to +0.0228) | +0.0001 (-0.0002 to +0.0003) | +0.003 | -1.6% | S0, B0, L0 vs M |
| SerieA | development, half lines only | 230 | 322 | 0.60 | 2 | +0.0220 (+0.0010 to +0.0444) | +0.0005 (-0.0000 to +0.0010) | +0.013 | 0.2% | S0, B0, L0 vs M |
| SerieA | validation | 199 | 266 | 0.93 | 0 | +0.0281 (+0.0109 to +0.0472) | +0.0002 (-0.0003 to +0.0008) | -0.009 | -3.8% | L0 vs M |
| SerieA | validation, half lines only | 49 | 64 | 2.74 | 0 | -0.0013 (-0.0347 to +0.0341) | -0.0005 (-0.0018 to +0.0009) | +0.051 | 7.2% | S0, L0 vs C6, L0 vs M |
| SuperLig | development | 900 | 1,309 | 1.09 | 4 | +0.0414 (+0.0237 to +0.0614) | -0.0002 (-0.0005 to +0.0002) | +0.001 | -2.5% | B0, B1, B3, L0 vs M |
| SuperLig | development, half lines only | 208 | 316 | 2.89 | 1 | +0.0512 (+0.0199 to +0.0837) | -0.0000 (-0.0009 to +0.0009) | +0.032 | 2.8% | S0, B0, L0 vs M |
| SuperLig | validation | 128 | 192 | 0.73 | 0 | +0.0194 (-0.0168 to +0.0586) | -0.0007 (-0.0016 to +0.0002) | -0.013 | -5.1% | S0, L0 vs C6, L0 vs M |
| SuperLig | validation, half lines only | 36 | 54 | -1.16 | 0 | -0.0054 (-0.0471 to +0.0469) | -0.0030 (-0.0051 to -0.0009) | -0.101 | -22.8% | S0, L0 vs C6, L0 vs M, L1 vs M |

## 3. Power of the log-loss rule (L0)

Minimum detectable gain (AH all lines, mean per fixture) at 80% power, one-sided 2.5%: 2.80 x SE, SE the week-resampled standard error on development scaled by 1 / sqrt(fixtures). Observed: the real development gain of the pair (already inspected data).

| Dataset | Fixtures | MDE C6 vs C | MDE D_pow2 vs D | MDE M vs C6 |
| --- | ---: | ---: | ---: | ---: |
| development, Bundesliga | 684 | 0.0035 | 0.0023 | 0.0171 |
| development, EPL | 989 | 0.0029 | 0.0019 | 0.0142 |
| development, Eredivisie | 709 | 0.0034 | 0.0023 | 0.0168 |
| development, LaLiga | 1,004 | 0.0029 | 0.0019 | 0.0141 |
| development, Ligue1 | 866 | 0.0031 | 0.0020 | 0.0152 |
| development, PrimeiraLiga | 719 | 0.0034 | 0.0022 | 0.0167 |
| development, SerieA | 1,004 | 0.0029 | 0.0019 | 0.0141 |
| development, SuperLig | 900 | 0.0030 | 0.0020 | 0.0149 |
| development, eight leagues pooled | 6,875 | 0.0011 | 0.0007 | 0.0054 |
| first domestic holdout (~640) | 640 | 0.0036 | 0.0024 | 0.0177 |
| first forward holdout (401) | 401 | 0.0045 | 0.0030 | 0.0223 |
| minimum (300) | 300 | 0.0052 | 0.0035 | 0.0258 |
| validation, eight leagues pooled | 1,305 | 0.0025 | 0.0017 | 0.0124 |

| Pair | Scope | Fixtures | Observed gain (95% interval) | MDE at own size | Baseline mean log loss |
| --- | --- | ---: | --- | ---: | ---: |
| C6 vs C | eight leagues | 6,875 | +0.0007 (-0.0001 to +0.0015) | 0.0011 | 0.7174 |
| C6 vs C | Championship | 1,628 | -0.0011 (-0.0026 to +0.0002) | 0.0021 | 0.7413 |
| D_pow2 vs D | eight leagues | 6,875 | +0.0010 (+0.0004 to +0.0015) | 0.0007 | 0.6977 |
| D_pow2 vs D | Championship | 1,628 | +0.0004 (-0.0005 to +0.0012) | 0.0012 | 0.7277 |
| M vs C6 | eight leagues | 6,875 | +0.0186 (+0.0151 to +0.0225) | 0.0054 | 0.7167 |
| M vs C6 | Championship | 1,628 | +0.0144 (+0.0067 to +0.0224) | 0.0113 | 0.7424 |

## 4. Revised gates

S1: slope fails only when its 95% interval (clustered by match) is entirely outside 0.90-1.10. B1: band off by more than 5 points AND z > 1.96; B2: same with a Bonferroni bar; B3: 100+ matches. L1: "no worse" (fails only when clearly worse). P-NL / P-ROI: one pick per match (highest no-loss probability), fails when observed minus forecast no-loss / ROI is clearly below zero.

### False-fail rate, truth cagey-shaped (D_pow2)

| Scope | S0 | S1 | B0 | B1 | B2 | B3 | L0 | L1 | P-NL | P-ROI | S0+B0 (current calibration) | S0+B2 | S1+B2 | S1+B2+P-NL | G0 current (S0+B0+L0) | G1 (S0+B1+L0) | G2 (S0+B2+L0) | G3 (S0+B3+L0) | G4 (S1+B2+L1) | G5 (G4+P-NL) | G6 (G5+P-ROI) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 5.5% | 0.0% | 99.7% | 60.2% | 5.1% | 88.1% | 92.5% | 0.8% | 2.6% | 11.3% | 99.7% | 10.2% | 5.1% | 7.6% | 100.0% | 98.7% | 93.6% | 99.6% | 5.9% | 8.3% | 15.9% |
| Championship | 0.9% | 0.0% | 89.7% | 42.1% | 5.6% | 51.0% | 88.3% | 0.5% | 2.6% | 9.1% | 89.7% | 6.5% | 5.6% | 8.1% | 99.4% | 95.0% | 90.1% | 96.7% | 5.9% | 8.4% | 14.4% |
| EPL | 3.0% | 0.0% | 98.6% | 61.4% | 6.1% | 86.1% | 90.7% | 0.0% | 2.4% | 12.5% | 98.6% | 9.0% | 6.1% | 8.4% | 99.9% | 97.2% | 91.5% | 99.4% | 6.1% | 8.4% | 17.5% |
| Eight leagues pooled | 0.0% | 0.0% | 92.4% | 39.4% | 3.4% | 56.4% | 63.0% | 0.0% | 3.6% | 34.6% | 92.4% | 3.4% | 3.4% | 6.9% | 97.2% | 77.4% | 64.6% | 83.3% | 3.4% | 6.9% | 36.6% |
| Eredivisie | 5.0% | 0.0% | 100.0% | 68.9% | 5.6% | 88.6% | 89.9% | 0.8% | 3.0% | 10.3% | 100.0% | 10.3% | 5.6% | 8.3% | 100.0% | 97.8% | 91.8% | 99.2% | 6.3% | 9.0% | 15.9% |
| LaLiga | 2.8% | 0.0% | 99.6% | 61.2% | 7.3% | 69.0% | 88.5% | 0.4% | 2.8% | 5.4% | 99.6% | 9.5% | 7.3% | 9.7% | 100.0% | 96.1% | 89.9% | 96.9% | 7.7% | 10.1% | 12.8% |
| Ligue1 | 3.1% | 0.0% | 99.2% | 53.3% | 5.8% | 84.3% | 93.1% | 0.3% | 2.8% | 8.3% | 99.3% | 8.9% | 5.8% | 8.5% | 100.0% | 98.1% | 94.2% | 99.5% | 6.0% | 8.7% | 13.8% |
| PrimeiraLiga | 5.1% | 0.0% | 99.8% | 66.2% | 6.1% | 56.0% | 86.5% | 0.5% | 2.2% | 3.8% | 99.8% | 10.7% | 6.1% | 8.0% | 100.0% | 96.0% | 88.6% | 93.9% | 6.5% | 8.4% | 9.9% |
| SerieA | 2.8% | 0.0% | 88.0% | 48.9% | 4.5% | 72.6% | 89.0% | 0.1% | 2.8% | 6.7% | 88.1% | 6.9% | 4.5% | 7.1% | 99.1% | 96.1% | 90.6% | 98.1% | 4.5% | 7.1% | 11.0% |
| SuperLig | 1.9% | 0.0% | 100.0% | 61.8% | 5.7% | 78.6% | 91.3% | 0.4% | 1.8% | 8.6% | 100.0% | 7.2% | 5.7% | 7.4% | 100.0% | 98.1% | 92.4% | 99.0% | 5.9% | 7.6% | 14.2% |

Known-bad models under the same truth: share of repetitions that PASS (a miss). Truth cagey-shaped (D_pow2).

| Scope | Model | Median slope | S0 | S1 | B0 | B1 | B2 | B3 | L0 | L1 | P-NL | P-ROI | S0+B0 (current calibration) | S0+B2 | S1+B2 | S1+B2+P-NL | G0 current (S0+B0+L0) | G1 (S0+B1+L0) | G2 (S0+B2+L0) | G3 (S0+B3+L0) | G4 (S1+B2+L1) | G5 (G4+P-NL) | G6 (G5+P-ROI) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | the baseline D | 1.00 | 93.0% | 100.0% | 0.3% | 40.8% | 93.0% | 20.3% | - | - | 97.4% | 86.9% | 0.3% | 86.5% | 93.0% | 90.6% | - | - | - | - | - | - | - |
| Bundesliga | too flat (t 0.8) | 1.15 | 21.8% | 91.2% | 0.0% | 20.2% | 88.6% | 7.0% | 0.0% | 53.7% | 100.0% | 88.8% | 0.0% | 20.1% | 82.6% | 82.6% | 0.0% | 0.0% | 0.0% | 0.0% | 49.1% | 49.1% | 41.0% |
| Bundesliga | too sharp (t 1.25) | 0.87 | 28.1% | 92.2% | 0.1% | 14.1% | 74.5% | 10.9% | 0.1% | 68.5% | 47.5% | 86.6% | 0.0% | 25.6% | 72.0% | 39.1% | 0.0% | 0.0% | 0.1% | 0.0% | 54.1% | 32.1% | 32.1% |
| Championship | the baseline D | 0.98 | 98.2% | 100.0% | 4.2% | 50.7% | 90.8% | 31.1% | - | - | 96.1% | 91.9% | 4.2% | 89.3% | 90.8% | 87.2% | - | - | - | - | - | - | - |
| Championship | too flat (t 0.8) | 1.15 | 10.2% | 77.9% | 2.6% | 27.2% | 70.1% | 19.1% | 0.0% | 26.5% | 100.0% | 91.1% | 0.6% | 9.1% | 59.1% | 59.1% | 0.0% | 0.0% | 0.0% | 0.0% | 22.4% | 22.4% | 18.1% |
| Championship | too sharp (t 1.25) | 0.86 | 11.2% | 76.5% | 2.7% | 22.6% | 56.9% | 18.8% | 0.0% | 20.9% | 8.0% | 92.3% | 0.6% | 8.7% | 49.6% | 5.4% | 0.0% | 0.0% | 0.0% | 0.0% | 15.0% | 3.1% | 3.1% |
| EPL | the baseline D | 0.99 | 96.1% | 100.0% | 0.5% | 35.6% | 93.3% | 9.3% | - | - | 98.1% | 87.8% | 0.5% | 89.9% | 93.3% | 91.5% | - | - | - | - | - | - | - |
| EPL | too flat (t 0.8) | 1.14 | 19.9% | 86.8% | 0.2% | 14.7% | 84.5% | 5.5% | 0.0% | 43.3% | 100.0% | 87.5% | 0.1% | 17.9% | 75.8% | 75.8% | 0.0% | 0.0% | 0.0% | 0.0% | 38.7% | 38.7% | 31.3% |
| EPL | too sharp (t 1.25) | 0.87 | 20.7% | 85.8% | 0.1% | 10.0% | 63.6% | 3.0% | 0.1% | 59.8% | 31.8% | 88.5% | 0.1% | 17.2% | 60.1% | 23.6% | 0.0% | 0.0% | 0.1% | 0.0% | 42.1% | 19.8% | 19.8% |
| Eight leagues pooled | the baseline D | 0.99 | 100.0% | 100.0% | 3.9% | 40.3% | 84.8% | 18.9% | - | - | 95.8% | 65.0% | 3.9% | 84.8% | 84.8% | 81.3% | - | - | - | - | - | - | - |
| Eight leagues pooled | too flat (t 0.8) | 1.15 | 0.6% | 35.2% | 0.9% | 20.2% | 59.2% | 19.7% | 0.0% | 0.0% | 100.0% | 63.6% | 0.0% | 0.6% | 23.1% | 23.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Eight leagues pooled | too sharp (t 1.25) | 0.86 | 0.6% | 33.1% | 0.4% | 15.6% | 48.2% | 13.8% | 0.0% | 0.1% | 0.0% | 66.3% | 0.0% | 0.5% | 19.3% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Eredivisie | the baseline D | 0.99 | 94.4% | 100.0% | 0.0% | 31.7% | 93.9% | 14.4% | - | - | 97.6% | 89.5% | 0.0% | 89.0% | 93.9% | 91.7% | - | - | - | - | - | - | - |
| Eredivisie | too flat (t 0.8) | 1.14 | 23.6% | 92.8% | 0.1% | 18.7% | 89.6% | 7.3% | 0.0% | 60.0% | 100.0% | 89.8% | 0.1% | 22.3% | 84.1% | 84.1% | 0.0% | 0.0% | 0.0% | 0.0% | 54.1% | 54.1% | 46.6% |
| Eredivisie | too sharp (t 1.25) | 0.87 | 22.9% | 89.2% | 0.0% | 10.8% | 73.3% | 7.5% | 0.0% | 75.5% | 47.9% | 90.0% | 0.0% | 20.6% | 68.3% | 37.8% | 0.0% | 0.0% | 0.0% | 0.0% | 56.5% | 33.3% | 33.3% |
| LaLiga | the baseline D | 0.98 | 92.8% | 100.0% | 0.6% | 35.6% | 90.4% | 21.3% | - | - | 96.6% | 94.9% | 0.5% | 85.3% | 90.4% | 87.8% | - | - | - | - | - | - | - |
| LaLiga | too flat (t 0.8) | 1.15 | 18.2% | 85.3% | 0.0% | 16.2% | 80.3% | 7.4% | 0.0% | 45.8% | 100.0% | 94.6% | 0.0% | 17.0% | 71.8% | 71.8% | 0.0% | 0.0% | 0.0% | 0.0% | 39.4% | 39.4% | 35.9% |
| LaLiga | too sharp (t 1.25) | 0.86 | 15.0% | 82.0% | 0.2% | 11.2% | 56.5% | 6.4% | 0.0% | 51.3% | 22.9% | 95.1% | 0.1% | 12.9% | 51.9% | 17.5% | 0.0% | 0.0% | 0.0% | 0.0% | 33.1% | 14.2% | 14.2% |
| Ligue1 | the baseline D | 0.99 | 95.2% | 100.0% | 2.4% | 42.3% | 92.4% | 19.7% | - | - | 97.4% | 91.2% | 2.4% | 88.2% | 92.4% | 89.9% | - | - | - | - | - | - | - |
| Ligue1 | too flat (t 0.8) | 1.15 | 18.7% | 87.7% | 0.3% | 17.9% | 83.4% | 11.3% | 0.0% | 47.5% | 100.0% | 91.1% | 0.3% | 17.2% | 75.9% | 75.9% | 0.0% | 0.0% | 0.0% | 0.0% | 41.6% | 41.6% | 35.3% |
| Ligue1 | too sharp (t 1.25) | 0.87 | 22.2% | 86.7% | 1.2% | 14.5% | 63.5% | 9.7% | 0.0% | 57.7% | 34.5% | 91.0% | 0.6% | 18.9% | 59.9% | 27.4% | 0.0% | 0.0% | 0.0% | 0.0% | 39.5% | 21.3% | 21.3% |
| PrimeiraLiga | the baseline D | 0.99 | 92.4% | 100.0% | 0.1% | 30.4% | 91.0% | 59.3% | - | - | 97.7% | 96.7% | 0.1% | 84.5% | 91.0% | 89.0% | - | - | - | - | - | - | - |
| PrimeiraLiga | too flat (t 0.8) | 1.15 | 21.1% | 89.3% | 0.0% | 14.7% | 89.1% | 21.9% | 0.0% | 63.5% | 100.0% | 96.4% | 0.0% | 19.6% | 80.8% | 80.8% | 0.0% | 0.0% | 0.0% | 0.0% | 56.7% | 56.7% | 53.5% |
| PrimeiraLiga | too sharp (t 1.25) | 0.86 | 21.3% | 85.8% | 0.0% | 9.9% | 66.5% | 10.3% | 0.1% | 74.7% | 38.4% | 96.0% | 0.0% | 18.3% | 62.0% | 30.8% | 0.0% | 0.0% | 0.1% | 0.0% | 50.8% | 26.9% | 26.9% |
| SerieA | the baseline D | 0.98 | 93.2% | 100.0% | 5.2% | 42.4% | 89.7% | 17.4% | - | - | 96.2% | 94.3% | 5.0% | 84.8% | 89.7% | 86.6% | - | - | - | - | - | - | - |
| SerieA | too flat (t 0.8) | 1.15 | 16.9% | 84.1% | 0.5% | 15.1% | 80.4% | 5.5% | 0.0% | 45.2% | 100.0% | 93.9% | 0.2% | 15.9% | 70.7% | 70.7% | 0.0% | 0.0% | 0.0% | 0.0% | 38.8% | 38.8% | 34.4% |
| SerieA | too sharp (t 1.25) | 0.86 | 16.5% | 82.0% | 1.7% | 12.1% | 53.1% | 9.3% | 0.0% | 55.4% | 27.0% | 93.6% | 0.8% | 13.3% | 49.8% | 19.5% | 0.0% | 0.0% | 0.0% | 0.0% | 34.8% | 15.7% | 15.7% |
| SuperLig | the baseline D | 0.99 | 97.8% | 100.0% | 0.4% | 37.6% | 93.4% | 13.8% | - | - | 98.2% | 90.5% | 0.4% | 91.6% | 93.4% | 91.7% | - | - | - | - | - | - | - |
| SuperLig | too flat (t 0.8) | 1.14 | 20.2% | 89.6% | 0.1% | 20.5% | 85.1% | 10.6% | 0.0% | 47.3% | 100.0% | 91.5% | 0.1% | 18.7% | 77.9% | 77.9% | 0.0% | 0.0% | 0.0% | 0.0% | 42.1% | 42.1% | 36.7% |
| SuperLig | too sharp (t 1.25) | 0.87 | 20.2% | 87.2% | 0.0% | 12.2% | 66.9% | 13.8% | 0.0% | 60.4% | 33.6% | 90.9% | 0.0% | 17.3% | 63.3% | 26.5% | 0.0% | 0.0% | 0.0% | 0.0% | 43.9% | 21.0% | 21.0% |

### False-fail rate, truth research-shaped (C6)

| Scope | S0 | S1 | B0 | B1 | B2 | B3 | L0 | L1 | P-NL | P-ROI | S0+B0 (current calibration) | S0+B2 | S1+B2 | S1+B2+P-NL | G0 current (S0+B0+L0) | G1 (S0+B1+L0) | G2 (S0+B2+L0) | G3 (S0+B3+L0) | G4 (S1+B2+L1) | G5 (G4+P-NL) | G6 (G5+P-ROI) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 27.3% | 0.5% | 100.0% | 73.8% | 7.1% | 93.0% | 86.3% | 0.4% | 2.4% | 0.0% | 100.0% | 31.5% | 7.6% | 9.7% | 100.0% | 97.9% | 91.5% | 99.4% | 8.0% | 10.1% | 10.1% |
| Championship | 5.0% | 0.0% | 98.2% | 58.2% | 8.8% | 67.5% | 79.9% | 0.2% | 2.6% | 0.0% | 98.2% | 13.1% | 8.8% | 11.1% | 99.7% | 92.8% | 82.6% | 94.9% | 9.0% | 11.3% | 11.3% |
| EPL | 10.5% | 0.1% | 99.7% | 68.2% | 8.0% | 84.3% | 84.4% | 0.0% | 2.1% | 0.0% | 99.7% | 17.1% | 8.0% | 9.9% | 100.0% | 95.9% | 87.5% | 98.3% | 8.0% | 9.9% | 9.9% |
| Eight leagues pooled | 0.0% | 0.0% | 99.9% | 71.0% | 7.5% | 86.6% | 29.9% | 0.0% | 3.0% | 0.0% | 99.9% | 7.5% | 7.5% | 10.5% | 99.9% | 79.7% | 35.3% | 90.1% | 7.5% | 10.5% | 10.5% |
| Eredivisie | 21.5% | 0.1% | 100.0% | 69.6% | 7.3% | 91.8% | 82.7% | 0.4% | 2.5% | 0.0% | 100.0% | 26.4% | 7.4% | 9.4% | 100.0% | 95.2% | 87.8% | 99.0% | 7.8% | 9.8% | 9.8% |
| LaLiga | 12.6% | 0.0% | 99.9% | 70.7% | 7.6% | 76.6% | 83.4% | 0.2% | 2.3% | 0.0% | 99.9% | 18.4% | 7.6% | 9.3% | 100.0% | 95.8% | 87.0% | 96.9% | 7.7% | 9.4% | 9.4% |
| Ligue1 | 14.4% | 0.2% | 99.1% | 62.7% | 8.4% | 76.9% | 87.8% | 0.3% | 2.6% | 0.0% | 99.2% | 21.1% | 8.6% | 10.7% | 100.0% | 97.1% | 91.7% | 97.8% | 8.9% | 11.0% | 11.0% |
| PrimeiraLiga | 21.5% | 0.2% | 99.9% | 72.4% | 8.4% | 71.6% | 83.5% | 0.3% | 1.6% | 0.0% | 99.9% | 26.8% | 8.4% | 9.8% | 100.0% | 95.8% | 88.5% | 96.5% | 8.6% | 10.0% | 10.0% |
| SerieA | 13.1% | 0.0% | 99.1% | 64.4% | 8.5% | 84.8% | 81.4% | 0.2% | 3.1% | 0.0% | 99.1% | 19.8% | 8.5% | 11.3% | 99.9% | 95.7% | 86.0% | 98.1% | 8.7% | 11.5% | 11.5% |
| SuperLig | 16.1% | 0.0% | 99.9% | 72.6% | 8.3% | 78.4% | 86.4% | 0.1% | 2.2% | 0.0% | 99.9% | 22.4% | 8.3% | 10.3% | 100.0% | 97.2% | 90.3% | 98.1% | 8.3% | 10.3% | 10.3% |

Known-bad models under the same truth: share of repetitions that PASS (a miss). Truth research-shaped (C6).

| Scope | Model | Median slope | S0 | S1 | B0 | B1 | B2 | B3 | L0 | L1 | P-NL | P-ROI | S0+B0 (current calibration) | S0+B2 | S1+B2 | S1+B2+P-NL | G0 current (S0+B0+L0) | G1 (S0+B1+L0) | G2 (S0+B2+L0) | G3 (S0+B3+L0) | G4 (S1+B2+L1) | G5 (G4+P-NL) | G6 (G5+P-ROI) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | the baseline C | 1.02 | 72.2% | 99.3% | 0.1% | 25.0% | 89.9% | 10.5% | - | - | 98.6% | 100.0% | 0.1% | 65.6% | 89.4% | 88.5% | - | - | - | - | - | - | - |
| Bundesliga | too flat (t 0.8) | 1.14 | 34.4% | 93.4% | 0.0% | 14.0% | 87.8% | 3.5% | 0.1% | 68.5% | 100.0% | 100.0% | 0.0% | 31.1% | 83.0% | 83.0% | 0.0% | 0.0% | 0.1% | 0.0% | 59.2% | 59.2% | 59.2% |
| Bundesliga | too sharp (t 1.25) | 0.87 | 36.4% | 95.2% | 0.0% | 8.8% | 72.9% | 3.6% | 0.4% | 83.9% | 45.4% | 100.0% | 0.0% | 30.7% | 71.2% | 36.3% | 0.0% | 0.0% | 0.3% | 0.0% | 62.1% | 34.0% | 34.0% |
| Championship | the baseline C | 1.02 | 92.3% | 100.0% | 0.3% | 36.3% | 89.6% | 22.3% | - | - | 98.7% | 100.0% | 0.3% | 82.7% | 89.6% | 88.4% | - | - | - | - | - | - | - |
| Championship | too flat (t 0.8) | 1.14 | 23.0% | 89.9% | 0.3% | 17.0% | 66.5% | 11.8% | 0.0% | 26.7% | 100.0% | 100.0% | 0.2% | 18.6% | 63.0% | 63.0% | 0.0% | 0.0% | 0.0% | 0.0% | 20.2% | 20.2% | 20.2% |
| Championship | too sharp (t 1.25) | 0.87 | 28.0% | 91.9% | 0.0% | 10.5% | 50.0% | 13.3% | 0.0% | 49.7% | 9.7% | 100.0% | 0.0% | 19.8% | 48.9% | 7.0% | 0.0% | 0.0% | 0.0% | 0.0% | 30.6% | 5.9% | 5.9% |
| EPL | the baseline C | 1.01 | 88.5% | 99.8% | 0.1% | 25.4% | 90.9% | 20.4% | - | - | 98.5% | 100.0% | 0.1% | 80.7% | 90.8% | 89.5% | - | - | - | - | - | - | - |
| EPL | too flat (t 0.8) | 1.15 | 26.7% | 92.9% | 0.1% | 12.7% | 81.7% | 7.8% | 0.0% | 57.4% | 100.0% | 100.0% | 0.1% | 24.2% | 77.5% | 77.5% | 0.0% | 0.0% | 0.0% | 0.0% | 47.9% | 47.9% | 47.9% |
| EPL | too sharp (t 1.25) | 0.87 | 29.9% | 94.0% | 0.0% | 5.3% | 61.5% | 6.9% | 0.0% | 77.9% | 28.2% | 100.0% | 0.0% | 23.0% | 60.1% | 21.5% | 0.0% | 0.0% | 0.0% | 0.0% | 49.6% | 19.4% | 19.4% |
| Eight leagues pooled | the baseline C | 1.01 | 99.9% | 100.0% | 0.2% | 22.4% | 84.4% | 15.9% | - | - | 99.4% | 100.0% | 0.2% | 84.4% | 84.4% | 83.8% | - | - | - | - | - | - | - |
| Eight leagues pooled | too flat (t 0.8) | 1.14 | 6.4% | 67.0% | 0.2% | 15.7% | 62.7% | 6.8% | 0.0% | 0.8% | 100.0% | 100.0% | 0.1% | 5.5% | 47.0% | 47.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.6% | 0.6% | 0.6% |
| Eight leagues pooled | too sharp (t 1.25) | 0.87 | 8.7% | 72.6% | 0.0% | 7.1% | 43.5% | 6.1% | 0.0% | 12.1% | 0.0% | 100.0% | 0.0% | 6.1% | 35.8% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 5.6% | 0.0% | 0.0% |
| Eredivisie | the baseline C | 1.02 | 77.1% | 99.9% | 0.0% | 22.5% | 90.1% | 11.4% | - | - | 98.8% | 100.0% | 0.0% | 70.9% | 90.0% | 89.3% | - | - | - | - | - | - | - |
| Eredivisie | too flat (t 0.8) | 1.14 | 33.8% | 93.3% | 0.0% | 15.6% | 90.6% | 5.6% | 0.0% | 72.1% | 100.0% | 100.0% | 0.0% | 31.5% | 85.4% | 85.4% | 0.0% | 0.0% | 0.0% | 0.0% | 63.8% | 63.8% | 63.8% |
| Eredivisie | too sharp (t 1.25) | 0.87 | 34.4% | 93.9% | 0.0% | 6.0% | 68.6% | 3.5% | 0.4% | 89.3% | 44.9% | 100.0% | 0.0% | 28.4% | 66.5% | 36.2% | 0.0% | 0.0% | 0.1% | 0.0% | 60.6% | 34.2% | 34.2% |
| LaLiga | the baseline C | 1.02 | 84.4% | 99.9% | 0.0% | 27.2% | 89.4% | 20.0% | - | - | 98.9% | 100.0% | 0.0% | 76.8% | 89.3% | 88.6% | - | - | - | - | - | - | - |
| LaLiga | too flat (t 0.8) | 1.15 | 25.9% | 89.3% | 0.0% | 12.3% | 82.0% | 4.3% | 0.0% | 49.6% | 100.0% | 100.0% | 0.0% | 22.8% | 75.7% | 75.7% | 0.0% | 0.0% | 0.0% | 0.0% | 41.1% | 41.1% | 41.1% |
| LaLiga | too sharp (t 1.25) | 0.87 | 28.7% | 93.0% | 0.0% | 5.4% | 55.6% | 5.7% | 0.1% | 73.6% | 27.3% | 100.0% | 0.0% | 22.2% | 54.5% | 20.7% | 0.0% | 0.0% | 0.1% | 0.0% | 45.9% | 19.0% | 19.0% |
| Ligue1 | the baseline C | 1.01 | 84.1% | 99.7% | 0.1% | 32.3% | 90.0% | 20.5% | - | - | 98.1% | 100.0% | 0.1% | 76.0% | 89.9% | 88.4% | - | - | - | - | - | - | - |
| Ligue1 | too flat (t 0.8) | 1.15 | 28.1% | 93.7% | 0.0% | 16.4% | 83.7% | 6.1% | 0.0% | 57.6% | 100.0% | 100.0% | 0.0% | 25.0% | 79.3% | 79.3% | 0.0% | 0.0% | 0.0% | 0.0% | 48.7% | 48.7% | 48.7% |
| Ligue1 | too sharp (t 1.25) | 0.87 | 31.1% | 92.0% | 0.0% | 8.3% | 63.9% | 7.6% | 0.0% | 76.1% | 31.2% | 100.0% | 0.0% | 24.5% | 61.8% | 24.5% | 0.0% | 0.0% | 0.0% | 0.0% | 50.1% | 22.6% | 22.6% |
| PrimeiraLiga | the baseline C | 1.01 | 78.5% | 99.8% | 0.0% | 25.9% | 90.3% | 19.6% | - | - | 98.5% | 100.0% | 0.0% | 72.2% | 90.2% | 89.0% | - | - | - | - | - | - | - |
| PrimeiraLiga | too flat (t 0.8) | 1.15 | 29.2% | 91.4% | 0.0% | 15.0% | 87.1% | 3.2% | 0.0% | 64.8% | 100.0% | 100.0% | 0.0% | 26.3% | 80.8% | 80.8% | 0.0% | 0.0% | 0.0% | 0.0% | 56.3% | 56.3% | 56.3% |
| PrimeiraLiga | too sharp (t 1.25) | 0.87 | 31.6% | 92.1% | 0.0% | 7.9% | 64.5% | 8.1% | 0.2% | 84.7% | 39.0% | 100.0% | 0.0% | 26.3% | 62.1% | 29.7% | 0.0% | 0.1% | 0.1% | 0.1% | 55.6% | 27.7% | 27.7% |
| SerieA | the baseline C | 1.01 | 84.8% | 99.9% | 1.3% | 30.7% | 89.4% | 14.8% | - | - | 99.0% | 100.0% | 1.3% | 76.4% | 89.3% | 88.7% | - | - | - | - | - | - | - |
| SerieA | too flat (t 0.8) | 1.14 | 30.0% | 91.5% | 0.3% | 12.1% | 82.0% | 3.8% | 0.0% | 55.3% | 100.0% | 99.9% | 0.3% | 25.9% | 76.8% | 76.8% | 0.0% | 0.0% | 0.0% | 0.0% | 45.8% | 45.8% | 45.7% |
| SerieA | too sharp (t 1.25) | 0.86 | 27.0% | 90.8% | 0.0% | 5.4% | 57.0% | 6.0% | 0.0% | 72.9% | 29.2% | 100.0% | 0.0% | 21.1% | 54.7% | 21.7% | 0.0% | 0.0% | 0.0% | 0.0% | 44.2% | 19.7% | 19.7% |
| SuperLig | the baseline C | 1.03 | 79.3% | 100.0% | 0.0% | 27.0% | 90.5% | 16.5% | - | - | 99.2% | 100.0% | 0.0% | 71.7% | 90.5% | 89.7% | - | - | - | - | - | - | - |
| SuperLig | too flat (t 0.8) | 1.14 | 29.3% | 92.5% | 0.0% | 11.2% | 83.7% | 2.7% | 0.1% | 58.5% | 100.0% | 100.0% | 0.0% | 25.9% | 79.3% | 79.3% | 0.0% | 0.0% | 0.0% | 0.0% | 49.9% | 49.9% | 49.9% |
| SuperLig | too sharp (t 1.25) | 0.87 | 34.3% | 92.5% | 0.0% | 4.8% | 63.2% | 5.8% | 0.4% | 78.4% | 34.8% | 100.0% | 0.0% | 27.6% | 61.9% | 27.5% | 0.0% | 0.0% | 0.4% | 0.0% | 52.7% | 25.4% | 25.4% |

### Pinnacle: does each version pass?

Scopes x periods (nine leagues and the eight pooled, development and validation, all quoted lines) that each version passes, with L against C6 and against M.

| Version | Passes, L vs C6 | Passes, L vs M |
| --- | ---: | ---: |
| G0 current (S0+B0+L0) | 1 of 20 | 0 of 20 |
| G1 (S0+B1+L0) | 1 of 20 | 0 of 20 |
| G2 (S0+B2+L0) | 2 of 20 | 0 of 20 |
| G3 (S0+B3+L0) | 1 of 20 | 0 of 20 |
| G4 (S1+B2+L1) | 20 of 20 | 19 of 20 |
| G5 (G4+P-NL) | 20 of 20 | 19 of 20 |
| G6 (G5+P-ROI) | 19 of 20 | 18 of 20 |

## 5. The adopted version, release-gate-v2 (Paul, 14 Dec 2026)

Added after Paul adopted the revised gate; computed by `release_gate.py`, the code the harness runs, on the same draws as sections 1-4 (whose figures are unchanged). Gate (league inclusion or simplification): pooled calibration (slope 0.90-1.10 or closer to 1 than the baseline's on the same events; bands more than 5 points off AND Bonferroni-clear) + log loss "no worse" + picks not overconfident. An improvement needs its development + validation gain clear of zero first ("Improvement precondition" = L0 on development here), then the gate on the holdout. Warnings (per league, never failing): slope clearly outside, statistically clear bands. Shares are of repetitions that FAIL.

### Perfect model, truth cagey-shaped (D_pow2); baseline D

| Scope | Gate fails | Calibration | Slope | Bands | No worse | Picks | Improvement precondition | Warning: slope | Warning: bands |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 10.1% | 7.1% | 2.2% | 5.1% | 0.8% | 2.6% | 92.5% | 0.0% | 5.1% |
| Championship | 8.9% | 6.1% | 0.5% | 5.6% | 0.5% | 2.6% | 88.3% | 0.0% | 5.6% |
| EPL | 9.8% | 7.5% | 1.4% | 6.1% | 0.0% | 2.4% | 90.7% | 0.0% | 6.1% |
| Eight leagues pooled | 6.9% | 3.4% | 0.0% | 3.4% | 0.0% | 3.6% | 63.0% | 0.0% | 3.4% |
| Eredivisie | 11.2% | 7.9% | 2.3% | 5.6% | 0.8% | 3.0% | 89.9% | 0.0% | 5.6% |
| LaLiga | 11.2% | 8.4% | 1.2% | 7.3% | 0.4% | 2.8% | 88.5% | 0.0% | 7.3% |
| Ligue1 | 10.5% | 7.6% | 1.8% | 5.8% | 0.3% | 2.8% | 93.1% | 0.0% | 5.8% |
| PrimeiraLiga | 10.5% | 8.6% | 2.8% | 6.1% | 0.5% | 2.2% | 86.5% | 0.0% | 6.1% |
| SerieA | 7.9% | 5.3% | 1.1% | 4.5% | 0.1% | 2.8% | 89.0% | 0.0% | 4.5% |
| SuperLig | 8.7% | 6.9% | 1.3% | 5.7% | 0.4% | 1.8% | 91.3% | 0.0% | 5.7% |

Known-bad models: share of repetitions that PASS the gate (a miss).

| Scope | too sharp (t 1.25) | too flat (t 0.8) |
| --- | ---: | ---: |
| Bundesliga | 18.5% | 17.3% |
| Championship | 1.9% | 6.8% |
| EPL | 9.7% | 13.8% |
| Eight leagues pooled | 0.0% | 0.0% |
| Eredivisie | 15.0% | 19.8% |
| LaLiga | 6.6% | 13.8% |
| Ligue1 | 12.8% | 14.3% |
| PrimeiraLiga | 12.7% | 17.6% |
| SerieA | 8.1% | 13.4% |
| SuperLig | 10.8% | 15.4% |

### Perfect model, truth research-shaped (C6); baseline C

| Scope | Gate fails | Calibration | Slope | Bands | No worse | Picks | Improvement precondition | Warning: slope | Warning: bands |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 19.4% | 18.5% | 12.8% | 7.1% | 0.4% | 2.4% | 86.3% | 0.5% | 7.1% |
| Championship | 12.3% | 10.4% | 2.1% | 8.8% | 0.2% | 2.6% | 79.9% | 0.0% | 8.8% |
| EPL | 13.5% | 12.1% | 5.1% | 8.0% | 0.0% | 2.1% | 84.4% | 0.1% | 8.0% |
| Eight leagues pooled | 10.5% | 7.5% | 0.0% | 7.5% | 0.0% | 3.0% | 29.9% | 0.0% | 7.5% |
| Eredivisie | 17.8% | 16.4% | 10.3% | 7.3% | 0.4% | 2.5% | 82.7% | 0.1% | 7.3% |
| LaLiga | 13.0% | 11.9% | 5.2% | 7.6% | 0.2% | 2.3% | 83.4% | 0.0% | 7.6% |
| Ligue1 | 16.8% | 15.0% | 7.7% | 8.4% | 0.3% | 2.6% | 87.8% | 0.2% | 8.4% |
| PrimeiraLiga | 17.2% | 15.8% | 8.8% | 8.4% | 0.3% | 1.6% | 83.5% | 0.2% | 8.4% |
| SerieA | 16.7% | 14.6% | 7.0% | 8.5% | 0.2% | 3.1% | 81.4% | 0.0% | 8.5% |
| SuperLig | 16.5% | 15.6% | 8.3% | 8.3% | 0.1% | 2.2% | 86.4% | 0.0% | 8.3% |

Known-bad models: share of repetitions that PASS the gate (a miss).

| Scope | too sharp (t 1.25) | too flat (t 0.8) |
| --- | ---: | ---: |
| Bundesliga | 22.8% | 25.0% |
| Championship | 4.3% | 8.0% |
| EPL | 12.4% | 17.5% |
| Eight leagues pooled | 0.0% | 0.1% |
| Eredivisie | 20.6% | 26.2% |
| LaLiga | 12.6% | 14.8% |
| Ligue1 | 14.4% | 18.7% |
| PrimeiraLiga | 16.0% | 21.5% |
| SerieA | 12.7% | 19.4% |
| SuperLig | 16.8% | 20.2% |

### Pinnacle margin-free AH probabilities (quoted lines), release-gate-v2

Each scope judged as if it were the scope of a decision; for the pooled scope the per-league warnings are listed.

| Scope | Period | Baseline | Passes | Slope (baseline) | Slope ok | Bands ok | No worse: gain (95% interval), smallest detectable | Picks ok | Improvement precondition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bundesliga | development | C6 | yes | 2.11 (-0.13) | yes | yes | yes: +0.0273 (+0.0128 to +0.0423), 0.0210 | yes | yes |
| Bundesliga | development | M | yes | 2.11 (2.18) | yes | yes | yes: -0.0001 (-0.0004 to +0.0003), 0.0005 | yes | no |
| Bundesliga | validation | C6 | yes | 2.21 (-1.20) | yes | yes | yes: +0.0464 (+0.0161 to +0.0776), 0.0455 | yes | yes |
| Bundesliga | validation | M | no | 2.21 (1.22) | no | yes | yes: +0.0007 (+0.0002 to +0.0013), 0.0008 | yes | yes |
| Championship | development | C6 | yes | 1.51 (0.17) | yes | yes | yes: +0.0149 (+0.0056 to +0.0251), 0.0142 | yes | yes |
| Championship | development | M | yes | 1.51 (1.57) | yes | yes | yes: -0.0000 (-0.0002 to +0.0001), 0.0002 | yes | no |
| Championship | validation | C6 | yes | 0.79 (0.02) | yes | yes | yes: +0.0178 (-0.0013 to +0.0402), 0.0294 | yes | no |
| Championship | validation | M | yes | 0.79 (1.22) | yes | yes | yes: -0.0004 (-0.0010 to +0.0002), 0.0009 | yes | no |
| EPL | development | C6 | yes | 0.70 (0.10) | yes | yes | yes: +0.0136 (+0.0035 to +0.0240), 0.0146 | yes | yes |
| EPL | development | M | no | 0.70 (1.08) | no | yes | no: -0.0003 (-0.0006 to -0.0000), 0.0004 | yes | no |
| EPL | validation | C6 | no | -0.68 (0.29) | no | yes | yes: +0.0028 (-0.0214 to +0.0265), 0.0347 | yes | no |
| EPL | validation | M | no | -0.68 (-0.38) | no | yes | yes: -0.0001 (-0.0008 to +0.0005), 0.0009 | yes | no |
| Eight leagues pooled | development | C6 | yes | 1.38 (-0.03) | yes | yes | yes: +0.0210 (+0.0166 to +0.0261), 0.0070 | yes | yes |
| Eight leagues pooled | development | M | yes | 1.38 (1.40) | yes | yes | yes: -0.0000 (-0.0001 to +0.0001), 0.0002 | yes | no |
| Eight leagues pooled | validation | C6 | yes | 0.78 (-0.18) | yes | yes | yes: +0.0172 (+0.0069 to +0.0261), 0.0138 | yes | yes |
| Eight leagues pooled | validation | M | yes | 0.78 (0.75) | yes | yes | yes: +0.0000 (-0.0003 to +0.0003), 0.0004 | yes | no |
| Eredivisie | development | C6 | yes | 1.33 (0.20) | yes | yes | yes: +0.0161 (+0.0011 to +0.0314), 0.0213 | yes | yes |
| Eredivisie | development | M | yes | 1.33 (1.43) | yes | yes | yes: -0.0002 (-0.0007 to +0.0002), 0.0006 | yes | no |
| Eredivisie | validation | C6 | yes | 0.18 (-0.13) | yes | yes | yes: +0.0239 (-0.0050 to +0.0544), 0.0417 | yes | no |
| Eredivisie | validation | M | no | 0.18 (0.53) | no | yes | yes: -0.0006 (-0.0019 to +0.0008), 0.0020 | yes | no |
| LaLiga | development | C6 | yes | 1.23 (-0.12) | yes | yes | yes: +0.0198 (+0.0103 to +0.0291), 0.0139 | yes | yes |
| LaLiga | development | M | no | 1.23 (0.90) | no | yes | yes: +0.0002 (-0.0000 to +0.0005), 0.0004 | yes | no |
| LaLiga | validation | C6 | yes | 1.45 (-0.01) | yes | yes | yes: +0.0045 (-0.0169 to +0.0263), 0.0306 | yes | no |
| LaLiga | validation | M | yes | 1.45 (1.65) | yes | yes | yes: -0.0001 (-0.0007 to +0.0005), 0.0009 | yes | no |
| Ligue1 | development | C6 | no | 2.30 (0.24) | no | yes | yes: +0.0136 (+0.0028 to +0.0245), 0.0159 | yes | yes |
| Ligue1 | development | M | yes | 2.30 (2.55) | yes | yes | yes: -0.0001 (-0.0004 to +0.0002), 0.0004 | yes | no |
| Ligue1 | validation | C6 | no | -1.78 (-0.05) | no | yes | yes: +0.0188 (-0.0049 to +0.0445), 0.0344 | yes | no |
| Ligue1 | validation | M | no | -1.78 (-1.73) | no | yes | yes: -0.0002 (-0.0010 to +0.0006), 0.0011 | yes | no |
| PrimeiraLiga | development | C6 | yes | 1.98 (-0.13) | yes | yes | yes: +0.0267 (+0.0097 to +0.0469), 0.0270 | yes | yes |
| PrimeiraLiga | development | M | no | 1.98 (1.64) | no | yes | yes: +0.0002 (-0.0001 to +0.0006), 0.0005 | yes | no |
| PrimeiraLiga | validation | C6 | no | 2.77 (0.44) | no | yes | yes: +0.0011 (-0.0274 to +0.0315), 0.0426 | yes | no |
| PrimeiraLiga | validation | M | no | 2.77 (2.25) | no | yes | yes: +0.0007 (-0.0007 to +0.0019), 0.0018 | yes | no |
| SerieA | development | C6 | yes | 0.74 (0.00) | yes | yes | yes: +0.0130 (+0.0028 to +0.0228), 0.0147 | yes | yes |
| SerieA | development | M | yes | 0.74 (0.67) | yes | yes | yes: +0.0001 (-0.0002 to +0.0003), 0.0003 | yes | no |
| SerieA | validation | C6 | yes | 0.93 (-0.76) | yes | yes | yes: +0.0281 (+0.0109 to +0.0472), 0.0263 | yes | yes |
| SerieA | validation | M | yes | 0.93 (0.48) | yes | yes | yes: +0.0002 (-0.0003 to +0.0008), 0.0008 | yes | no |
| SuperLig | development | C6 | yes | 1.09 (-0.19) | yes | yes | yes: +0.0414 (+0.0237 to +0.0614), 0.0274 | yes | yes |
| SuperLig | development | M | yes | 1.09 (1.24) | yes | yes | yes: -0.0002 (-0.0005 to +0.0002), 0.0005 | yes | no |
| SuperLig | validation | C6 | yes | 0.73 (-0.55) | yes | yes | yes: +0.0194 (-0.0168 to +0.0586), 0.0532 | yes | no |
| SuperLig | validation | M | yes | 0.73 (1.66) | yes | yes | yes: -0.0007 (-0.0016 to +0.0002), 0.0013 | yes | no |

Eight leagues pooled, development: per-league warnings: none.

Eight leagues pooled, validation: per-league warnings: none.

## 6. release-gate-v2.1: the slope rule where the slope cannot be measured (Paul, 15 Dec 2026)

Same draws and views as sections 1-5, computed by `release_gate.py`. A candidate slope whose 95% interval (clustered sandwich standard error) is wider than 0.5 is "not assessable" and does not decide: calibration then rests on the statistically clear band rule. A measurable slope passes inside 0.90-1.10, or closer to 1 than the baseline's when the baseline's slope is measurable too and the candidate's is within 0.80-1.25. Log loss and the pick check as in v2.

### Perfect model, truth cagey-shaped (D_pow2); baseline D

Gate fails: share of repetitions. Known-bad models: share that PASS (a miss).

| Scope | Gate fails, v2 | Gate fails, v2.1 | Slope fails, v2 | Slope fails, v2.1 | Slope not assessable, v2.1 | too sharp (t 1.25): v2 / v2.1 | too flat (t 0.8): v2 / v2.1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 10.1% | 10.1% | 2.2% | 2.2% | 0.0% | 18.5% / 18.5% | 17.3% / 17.3% |
| Championship | 8.9% | 8.9% | 0.5% | 0.5% | 0.0% | 1.9% / 1.9% | 6.8% / 6.8% |
| EPL | 9.8% | 9.8% | 1.4% | 1.4% | 0.0% | 9.7% / 9.7% | 13.8% / 13.8% |
| Eight leagues pooled | 6.9% | 6.9% | 0.0% | 0.0% | 0.0% | 0.0% / 0.0% | 0.0% / 0.0% |
| Eredivisie | 11.2% | 11.2% | 2.3% | 2.3% | 0.0% | 15.0% / 15.0% | 19.8% / 19.8% |
| LaLiga | 11.2% | 11.2% | 1.2% | 1.2% | 0.0% | 6.6% / 6.6% | 13.8% / 13.8% |
| Ligue1 | 10.5% | 10.5% | 1.8% | 1.8% | 0.0% | 12.8% / 12.8% | 14.3% / 14.3% |
| PrimeiraLiga | 10.5% | 10.5% | 2.8% | 2.8% | 0.0% | 12.7% / 12.7% | 17.6% / 17.6% |
| SerieA | 7.9% | 7.9% | 1.1% | 1.1% | 0.0% | 8.1% / 8.1% | 13.4% / 13.4% |
| SuperLig | 8.7% | 8.7% | 1.3% | 1.3% | 0.0% | 10.8% / 10.8% | 15.4% / 15.4% |

### Perfect model, truth research-shaped (C6); baseline C

Gate fails: share of repetitions. Known-bad models: share that PASS (a miss).

| Scope | Gate fails, v2 | Gate fails, v2.1 | Slope fails, v2 | Slope fails, v2.1 | Slope not assessable, v2.1 | too sharp (t 1.25): v2 / v2.1 | too flat (t 0.8): v2 / v2.1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bundesliga | 19.4% | 19.9% | 12.8% | 13.3% | 0.0% | 22.8% / 22.8% | 25.0% / 25.0% |
| Championship | 12.3% | 12.3% | 2.1% | 2.1% | 0.0% | 4.3% / 4.3% | 8.0% / 8.0% |
| EPL | 13.5% | 13.5% | 5.1% | 5.2% | 0.0% | 12.4% / 12.4% | 17.5% / 17.5% |
| Eight leagues pooled | 10.5% | 10.5% | 0.0% | 0.0% | 0.0% | 0.0% / 0.0% | 0.1% / 0.1% |
| Eredivisie | 17.8% | 17.9% | 10.3% | 10.4% | 0.0% | 20.6% / 20.6% | 26.2% / 26.2% |
| LaLiga | 13.0% | 13.0% | 5.2% | 5.3% | 0.0% | 12.6% / 12.6% | 14.8% / 14.8% |
| Ligue1 | 16.8% | 16.8% | 7.7% | 7.7% | 0.0% | 14.4% / 14.4% | 18.7% / 18.7% |
| PrimeiraLiga | 17.2% | 17.2% | 8.8% | 9.0% | 0.0% | 16.0% / 16.0% | 21.5% / 21.8% |
| SerieA | 16.7% | 16.7% | 7.0% | 7.0% | 0.0% | 12.7% / 12.7% | 19.4% / 19.4% |
| SuperLig | 16.5% | 16.5% | 8.3% | 8.3% | 0.0% | 16.8% / 16.8% | 20.2% / 20.2% |

### Pinnacle margin-free AH probabilities (quoted lines), release-gate-v2.1

| Scope | Period | Baseline | Passes v2 | Passes v2.1 | Slope (interval width) | Baseline slope (width) | Slope, v2.1 | Bands ok | No worse | Picks ok |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bundesliga | development | C6 | yes | yes | 2.11 (3.98) | -0.13 (0.81) | not assessable | yes | yes | yes |
| Bundesliga | development | M | yes | yes | 2.11 (3.98) | 2.18 (4.03) | not assessable | yes | yes | yes |
| Bundesliga | validation | C6 | yes | yes | 2.21 (9.47) | -1.20 (2.02) | not assessable | yes | yes | yes |
| Bundesliga | validation | M | no | yes | 2.21 (9.47) | 1.22 (9.46) | not assessable | yes | yes | yes |
| Championship | development | C6 | yes | yes | 1.51 (2.38) | 0.17 (0.50) | not assessable | yes | yes | yes |
| Championship | development | M | yes | yes | 1.51 (2.38) | 1.57 (2.39) | not assessable | yes | yes | yes |
| Championship | validation | C6 | yes | yes | 0.79 (5.87) | 0.02 (1.33) | not assessable | yes | yes | yes |
| Championship | validation | M | yes | yes | 0.79 (5.87) | 1.22 (5.87) | not assessable | yes | yes | yes |
| EPL | development | C6 | yes | yes | 0.70 (3.25) | 0.10 (0.70) | not assessable | yes | yes | yes |
| EPL | development | M | no | no | 0.70 (3.25) | 1.08 (3.29) | not assessable | yes | no | yes |
| EPL | validation | C6 | no | yes | -0.68 (6.86) | 0.29 (1.31) | not assessable | yes | yes | yes |
| EPL | validation | M | no | yes | -0.68 (6.86) | -0.38 (6.96) | not assessable | yes | yes | yes |
| Eight leagues pooled | development | C6 | yes | yes | 1.38 (1.22) | -0.03 (0.25) | not assessable | yes | yes | yes |
| Eight leagues pooled | development | M | yes | yes | 1.38 (1.22) | 1.40 (1.23) | not assessable | yes | yes | yes |
| Eight leagues pooled | validation | C6 | yes | yes | 0.78 (2.71) | -0.18 (0.63) | not assessable | yes | yes | yes |
| Eight leagues pooled | validation | M | yes | yes | 0.78 (2.71) | 0.75 (2.71) | not assessable | yes | yes | yes |
| Eredivisie | development | C6 | yes | yes | 1.33 (4.05) | 0.20 (0.80) | not assessable | yes | yes | yes |
| Eredivisie | development | M | yes | yes | 1.33 (4.05) | 1.43 (4.01) | not assessable | yes | yes | yes |
| Eredivisie | validation | C6 | yes | yes | 0.18 (8.25) | -0.13 (1.99) | not assessable | yes | yes | yes |
| Eredivisie | validation | M | no | yes | 0.18 (8.25) | 0.53 (7.89) | not assessable | yes | yes | yes |
| LaLiga | development | C6 | yes | yes | 1.23 (2.97) | -0.12 (0.75) | not assessable | yes | yes | yes |
| LaLiga | development | M | no | yes | 1.23 (2.97) | 0.90 (2.98) | not assessable | yes | yes | yes |
| LaLiga | validation | C6 | yes | yes | 1.45 (6.69) | -0.01 (1.83) | not assessable | yes | yes | yes |
| LaLiga | validation | M | yes | yes | 1.45 (6.69) | 1.65 (6.65) | not assessable | yes | yes | yes |
| Ligue1 | development | C6 | no | yes | 2.30 (3.42) | 0.24 (0.76) | not assessable | yes | yes | yes |
| Ligue1 | development | M | yes | yes | 2.30 (3.42) | 2.55 (3.43) | not assessable | yes | yes | yes |
| Ligue1 | validation | C6 | no | yes | -1.78 (8.04) | -0.05 (1.83) | not assessable | yes | yes | yes |
| Ligue1 | validation | M | no | yes | -1.78 (8.04) | -1.73 (8.06) | not assessable | yes | yes | yes |
| PrimeiraLiga | development | C6 | yes | yes | 1.98 (3.68) | -0.13 (0.67) | not assessable | yes | yes | yes |
| PrimeiraLiga | development | M | no | yes | 1.98 (3.68) | 1.64 (3.70) | not assessable | yes | yes | yes |
| PrimeiraLiga | validation | C6 | no | yes | 2.77 (7.75) | 0.44 (1.88) | not assessable | yes | yes | yes |
| PrimeiraLiga | validation | M | no | yes | 2.77 (7.75) | 2.25 (7.85) | not assessable | yes | yes | yes |
| SerieA | development | C6 | yes | yes | 0.74 (3.12) | 0.00 (0.76) | not assessable | yes | yes | yes |
| SerieA | development | M | yes | yes | 0.74 (3.12) | 0.67 (3.15) | not assessable | yes | yes | yes |
| SerieA | validation | C6 | yes | yes | 0.93 (6.46) | -0.76 (1.69) | not assessable | yes | yes | yes |
| SerieA | validation | M | yes | yes | 0.93 (6.46) | 0.48 (6.47) | not assessable | yes | yes | yes |
| SuperLig | development | C6 | yes | yes | 1.09 (3.45) | -0.19 (0.51) | not assessable | yes | yes | yes |
| SuperLig | development | M | yes | yes | 1.09 (3.45) | 1.24 (3.49) | not assessable | yes | yes | yes |
| SuperLig | validation | C6 | yes | yes | 0.73 (9.75) | -0.55 (2.23) | not assessable | yes | yes | yes |
| SuperLig | validation | M | yes | yes | 0.73 (9.75) | 1.66 (9.80) | not assessable | yes | yes | yes |

Passes, single leagues (nine leagues x two periods) and pooled (two periods):

| Baseline | Single leagues, v2 | Single leagues, v2.1 | Pooled, v2 | Pooled, v2.1 |
| --- | ---: | ---: | ---: | ---: |
| C6 | 14 of 18 | 18 of 18 | 2 of 2 | 2 of 2 |
| M | 10 of 18 | 17 of 18 | 2 of 2 | 2 of 2 |

