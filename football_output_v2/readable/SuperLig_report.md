# Super Lig — football model report

Fixtures in this report: **8**.

> Asian handicap lines only, as the lists and the master take them. Each match shows the two models the shortlists use, side by side, on Pinnacle's quoted Asian handicap lines, and the master's verdict: **Research** (the value shortlist's model, independent of bookmaker odds) and **Cagey** (the cagey tier's market view, built from Pinnacle's prices). Probabilities are model estimates, not guarantees. No probability here is blended or averaged.

## Quick reference

- **Research:** The value shortlist's model: team form, goal rates and xG, never bookmaker odds. Live research v5 (C6 grid) for domestic leagues and v6 (CE3n) for UCL/UEL, exactly as the forecast carries it.
- **Cagey:** The cagey tier's market view: Pinnacle's 1X2, O/U 2.5 and main AH line with the margin removed, plus the narrow-margin correction (D_pow2 for domestic leagues, D for UCL/UEL, D where D_pow2's power fit fails). Blank without Pinnacle 1X2 and O/U 2.5.
- **No-loss:** The chance a bet does not lose: a win, a half win or a refund (push) on that exact line.
- **Gap:** Research minus cagey no-loss on the same Pinnacle offer, in percentage points (the master's g). +4 or more: research too optimistic; -4 or less: research too pessimistic; -8 or less with cagey no-loss of 85% or more: flagged for inspection.
- **Cagey tier:** The master's market classes from the cagey no-loss: safe (75% or more), risky (below 50%), in between otherwise; fair price when the Pinnacle price is within its 2.70% margin of the cagey fair odds.
- **Best offer:** The fixture's master pick, or else the Pinnacle offer the master's own rule would choose for it (safe first, then chance of profit), shown with both views and the master's labels.
- **Fixture source:** Football-Data may include bookmaker prices. A schedule fallback may supply fixtures without betting prices, so EV fields can legitimately be blank.

---

## 2026-12-18 — Amed SK vs Goztepe

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Amed SK -1.25 | 3.84 | 43.3% | 21.6% |
| Amed SK -1.00 | 3.39 | 60.8% | 43.7% |
| Amed SK -0.75 | 2.61 | 60.8% | 43.7% |
| Amed SK -0.50 | 2.21 | 60.8% | 43.7% |
| Amed SK -0.25 | 1.93 | 60.8% | 43.7% |
| Amed SK +0.00 | 1.62 | 77.7% | 70.8% |
| Amed SK +0.25 | 1.47 | 76.2% | 70.8% |
| Amed SK +0.50 | 1.37 | 76.2% | 70.8% |
| Amed SK +0.75 | 1.26 | 76.2% | 70.8% |
| Goztepe -0.75 | 4.12 | 32.2% | 29.2% |
| Goztepe -0.50 | 3.24 | 32.2% | 29.2% |
| Goztepe -0.25 | 2.83 | 32.2% | 29.2% |
| Goztepe +0.00 | 2.41 | 51.7% | 56.3% |
| Goztepe +0.25 | 1.98 | 50.8% | 56.3% |
| Goztepe +0.50 | 1.73 | 50.8% | 56.3% |
| Goztepe +0.75 | 1.54 | 50.8% | 56.3% |
| Goztepe +1.00 | 1.35 | 67.1% | 78.4% |
| Goztepe +1.25 | 1.29 | 67.1% | 78.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.62
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.35 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.35 | 67.1% | 78.4% | -11.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.29 | 67.1% | 78.4% | -11.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.62 | 77.7% | 70.8% | +6.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.25 | 1.47 | 76.2% | 70.8% | +5.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.37 | 76.2% | 70.8% | +5.4 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.26 | 76.2% | 70.8% | +5.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 2.41 | 51.7% | 56.3% | -4.7 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.98 | 50.8% | 56.3% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.73 | 50.8% | 56.3% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.54 | 50.8% | 56.3% | -5.5 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.61 | 60.8% | 43.7% | +17.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.39 | 60.8% | 43.7% | +17.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.93 | 60.8% | 43.7% | +17.1 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.21 | 60.8% | 43.7% | +17.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.83 | 32.2% | 29.2% | +3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.24 | 32.2% | 29.2% | +3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.12 | 32.2% | 29.2% | +3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.84 | 43.3% | 21.6% | +21.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-18 — Kasimpasa SK vs Fenerbahce

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Kasimpasa SK +0.50 | 3.20 | 54.6% | 29.4% |
| Kasimpasa SK +0.75 | 2.85 | 54.6% | 29.4% |
| Kasimpasa SK +1.00 | 2.51 | 70.5% | 53.0% |
| Kasimpasa SK +1.25 | 2.09 | 70.5% | 53.0% |
| Kasimpasa SK +1.50 | 1.86 | 70.5% | 53.0% |
| Kasimpasa SK +1.75 | 1.66 | 70.5% | 53.0% |
| Kasimpasa SK +2.00 | 1.47 | 82.9% | 72.7% |
| Kasimpasa SK +2.25 | 1.38 | 82.9% | 72.7% |
| Kasimpasa SK +2.50 | 1.33 | 82.9% | 72.7% |
| Fenerbahce -2.50 | 3.55 | 23.6% | 27.3% |
| Fenerbahce -2.25 | 3.19 | 23.6% | 27.3% |
| Fenerbahce -2.00 | 2.85 | 39.2% | 47.0% |
| Fenerbahce -1.75 | 2.34 | 39.2% | 47.0% |
| Fenerbahce -1.50 | 2.05 | 39.2% | 47.0% |
| Fenerbahce -1.25 | 1.81 | 39.2% | 47.0% |
| Fenerbahce -1.00 | 1.58 | 56.9% | 70.6% |
| Fenerbahce -0.75 | 1.46 | 56.9% | 70.6% |
| Fenerbahce -0.50 | 1.38 | 56.9% | 70.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.50 @ 1.33
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.47 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.00 | 1.47 | 82.9% | 72.7% | +10.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| **best** Asian Handicap Home +2.25 | 1.38 | 82.9% | 72.7% | +10.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +2.50 | 1.33 | 82.9% | 72.7% | +10.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.38 | 56.9% | 70.6% | -13.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.46 | 56.9% | 70.6% | -13.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.58 | 56.9% | 70.6% | -13.6 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 2.51 | 70.5% | 53.0% | +17.5 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 2.09 | 70.5% | 53.0% | +17.5 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.50 | 1.86 | 70.5% | 53.0% | +17.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.66 | 70.5% | 53.0% | +17.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 1.81 | 39.2% | 47.0% | -7.8 | research too pessimistic | risky, below fair price | none | eligible |
| Asian Handicap Away -1.50 | 2.05 | 39.2% | 47.0% | -7.8 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.34 | 39.2% | 47.0% | -7.8 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 2.85 | 39.2% | 47.0% | -7.8 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 3.20 | 54.6% | 29.4% | +25.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.85 | 54.6% | 29.4% | +25.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.25 | 3.19 | 23.6% | 27.3% | -3.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.50 | 3.55 | 23.6% | 27.3% | -3.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Basaksehir vs Erzurum BB

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Basaksehir -2.00 | 4.35 | 50.0% | 36.1% |
| Basaksehir -1.75 | 3.22 | 50.0% | 36.1% |
| Basaksehir -1.50 | 2.67 | 50.0% | 36.1% |
| Basaksehir -1.25 | 2.35 | 50.0% | 36.1% |
| Basaksehir -1.00 | 2.03 | 68.5% | 61.0% |
| Basaksehir -0.75 | 1.75 | 68.5% | 61.0% |
| Basaksehir -0.50 | 1.59 | 68.5% | 61.0% |
| Basaksehir -0.25 | 1.41 | 68.5% | 61.0% |
| Basaksehir +0.00 | 1.24 | 85.4% | 83.1% |
| Erzurum BB +0.00 | 4.26 | 43.3% | 39.0% |
| Erzurum BB +0.25 | 3.01 | 42.8% | 39.0% |
| Erzurum BB +0.50 | 2.45 | 42.8% | 39.0% |
| Erzurum BB +0.75 | 2.16 | 42.8% | 39.0% |
| Erzurum BB +1.00 | 1.86 | 61.2% | 63.9% |
| Erzurum BB +1.25 | 1.65 | 61.2% | 63.9% |
| Erzurum BB +1.50 | 1.51 | 61.2% | 63.9% |
| Erzurum BB +1.75 | 1.37 | 61.2% | 63.9% |
| Erzurum BB +2.00 | 1.24 | 76.1% | 81.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.24
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.24 (safe, below fair price)
- **Master shortlist:** yes: rank 7 (safe), Asian Handicap Home +0.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.24 | 85.4% | 83.1% | +2.2 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +2.00 | 1.24 | 76.1% | 81.4% | -5.2 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.86 | 61.2% | 63.9% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.65 | 61.2% | 63.9% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.51 | 61.2% | 63.9% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.37 | 61.2% | 63.9% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.41 | 68.5% | 61.0% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.59 | 68.5% | 61.0% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.75 | 68.5% | 61.0% | +7.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.00 | 2.03 | 68.5% | 61.0% | +7.5 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.26 | 43.3% | 39.0% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.01 | 42.8% | 39.0% | +3.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.45 | 42.8% | 39.0% | +3.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.16 | 42.8% | 39.0% | +3.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.35 | 50.0% | 36.1% | +13.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.67 | 50.0% | 36.1% | +13.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.22 | 50.0% | 36.1% | +13.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 4.35 | 50.0% | 36.1% | +13.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 7, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Galatasaray vs Alanyaspor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Galatasaray -3.00 | 3.57 | 37.9% | 39.3% |
| Galatasaray -2.75 | 2.82 | 37.9% | 39.3% |
| Galatasaray -2.50 | 2.41 | 37.9% | 39.3% |
| Galatasaray -2.25 | 2.15 | 37.9% | 39.3% |
| Galatasaray -2.00 | 1.89 | 55.1% | 62.0% |
| Galatasaray -1.75 | 1.68 | 55.1% | 62.0% |
| Galatasaray -1.50 | 1.55 | 55.1% | 62.0% |
| Galatasaray -1.25 | 1.39 | 55.1% | 62.0% |
| Galatasaray -1.00 | 1.24 | 72.2% | 83.2% |
| Alanyaspor +1.00 | 4.19 | 56.4% | 38.0% |
| Alanyaspor +1.25 | 3.05 | 56.4% | 38.0% |
| Alanyaspor +1.50 | 2.51 | 56.4% | 38.0% |
| Alanyaspor +1.75 | 2.24 | 56.4% | 38.0% |
| Alanyaspor +2.00 | 1.98 | 71.7% | 60.7% |
| Alanyaspor +2.25 | 1.74 | 71.7% | 60.7% |
| Alanyaspor +2.50 | 1.59 | 71.7% | 60.7% |
| Alanyaspor +2.75 | 1.44 | 71.7% | 60.7% |
| Alanyaspor +3.00 | 1.30 | 83.2% | 77.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Home -1.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.00 | 1.24 | 72.2% | 83.2% | -11.0 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.30 | 83.2% | 77.7% | +5.5 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.39 | 55.1% | 62.0% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.55 | 55.1% | 62.0% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.75 | 1.68 | 55.1% | 62.0% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -2.00 | 1.89 | 55.1% | 62.0% | -6.9 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.98 | 71.7% | 60.7% | +11.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.74 | 71.7% | 60.7% | +11.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.59 | 71.7% | 60.7% | +11.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.75 | 1.44 | 71.7% | 60.7% | +11.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.75 | 2.82 | 37.9% | 39.3% | -1.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 3.57 | 37.9% | 39.3% | -1.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 2.15 | 37.9% | 39.3% | -1.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 2.41 | 37.9% | 39.3% | -1.4 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 4.19 | 56.4% | 38.0% | +18.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 3.05 | 56.4% | 38.0% | +18.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.51 | 56.4% | 38.0% | +18.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.24 | 56.4% | 38.0% | +18.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Torku Konyaspor vs Eyupspor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Torku Konyaspor -2.50 | 3.57 | 27.9% | 23.7% |
| Torku Konyaspor -2.25 | 3.16 | 27.9% | 23.7% |
| Torku Konyaspor -2.00 | 2.77 | 45.5% | 47.2% |
| Torku Konyaspor -1.75 | 2.23 | 45.5% | 47.2% |
| Torku Konyaspor -1.50 | 1.94 | 45.5% | 47.2% |
| Torku Konyaspor -1.25 | 1.69 | 45.5% | 47.2% |
| Torku Konyaspor -1.00 | 1.45 | 64.9% | 75.8% |
| Torku Konyaspor -0.75 | 1.35 | 64.9% | 75.8% |
| Torku Konyaspor -0.50 | 1.29 | 64.9% | 75.8% |
| Eyupspor +0.50 | 3.80 | 46.6% | 24.2% |
| Eyupspor +0.75 | 3.34 | 46.6% | 24.2% |
| Eyupspor +1.00 | 2.89 | 65.1% | 52.8% |
| Eyupspor +1.25 | 2.26 | 65.1% | 52.8% |
| Eyupspor +1.50 | 1.94 | 65.1% | 52.8% |
| Eyupspor +1.75 | 1.71 | 65.1% | 52.8% |
| Eyupspor +2.00 | 1.48 | 79.6% | 76.3% |
| Eyupspor +2.25 | 1.38 | 79.6% | 76.3% |
| Eyupspor +2.50 | 1.32 | 79.6% | 76.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.48
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.48 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +2.00 | 1.48 | 79.6% | 76.3% | +3.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +2.25 | 1.38 | 79.6% | 76.3% | +3.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +2.50 | 1.32 | 79.6% | 76.3% | +3.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home -0.75 | 1.35 | 64.9% | 75.8% | -10.9 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.45 | 64.9% | 75.8% | -10.9 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.29 | 64.9% | 75.8% | -10.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.89 | 65.1% | 52.8% | +12.4 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.26 | 65.1% | 52.8% | +12.4 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.94 | 65.1% | 52.8% | +12.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.71 | 65.1% | 52.8% | +12.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.69 | 45.5% | 47.2% | -1.7 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.94 | 45.5% | 47.2% | -1.7 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.75 | 2.23 | 45.5% | 47.2% | -1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.77 | 45.5% | 47.2% | -1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.80 | 46.6% | 24.2% | +22.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.34 | 46.6% | 24.2% | +22.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.16 | 27.9% | 23.7% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.57 | 27.9% | 23.7% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Eyupspor +2.00 at 1.48 (Pinnacle): cagey no-loss **76.3%**, research no-loss 79.6%, cagey expected value +1.6%.


---

## 2026-12-20 — Besiktas vs Caykur Rizespor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Besiktas -1.50 | 2.02 | 46.3% | 48.2% |
| Caykur Rizespor +1.50 | 1.84 | 64.5% | 51.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.50 | 1.84 | 64.5% | 51.8% | +12.6 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.50 | 2.02 | 46.3% | 48.2% | -1.9 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Genclerbirligi SK vs Çorum FK

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Genclerbirligi SK +0.00 | 1.94 | 66.1% | 64.3% |
| Çorum FK +0.00 | 1.91 | 65.9% | 65.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.91 | 65.9% | 65.0% | +0.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.94 | 66.1% | 64.3% | +1.7 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Samsunspor vs Gazişehir Gaziantep

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Samsunspor -0.50 | 2.01 | 54.9% | 47.8% |
| Gazişehir Gaziantep +0.50 | 1.85 | 56.6% | 52.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.85 | 56.6% | 52.2% | +4.3 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.01 | 54.9% | 47.8% | +7.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
