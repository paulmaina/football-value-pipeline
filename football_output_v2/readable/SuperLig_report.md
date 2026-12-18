# Super Lig — football model report

Fixtures in this report: **7**.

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

## 2026-12-19 — Basaksehir vs Erzurum BB

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Basaksehir -2.00 | 3.93 | 50.0% | 39.1% |
| Basaksehir -1.75 | 2.99 | 50.0% | 39.1% |
| Basaksehir -1.50 | 2.51 | 50.0% | 39.1% |
| Basaksehir -1.25 | 2.21 | 50.0% | 39.1% |
| Basaksehir -1.00 | 1.92 | 68.5% | 63.2% |
| Basaksehir -0.75 | 1.68 | 68.5% | 63.2% |
| Basaksehir -0.50 | 1.54 | 68.5% | 63.2% |
| Basaksehir -0.25 | 1.37 | 68.5% | 63.2% |
| Basaksehir +0.00 | 1.22 | 85.4% | 84.1% |
| Erzurum BB +0.00 | 4.56 | 43.3% | 36.8% |
| Erzurum BB +0.25 | 3.20 | 42.8% | 36.8% |
| Erzurum BB +0.50 | 2.59 | 42.8% | 36.8% |
| Erzurum BB +0.75 | 2.28 | 42.8% | 36.8% |
| Erzurum BB +1.00 | 1.97 | 61.2% | 60.9% |
| Erzurum BB +1.25 | 1.72 | 61.2% | 60.9% |
| Erzurum BB +1.50 | 1.56 | 61.2% | 60.9% |
| Erzurum BB +1.75 | 1.41 | 61.2% | 60.9% |
| Erzurum BB +2.00 | 1.27 | 76.1% | 78.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.22
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.22 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +0.00 @ 1.22

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.22 | 85.4% | 84.1% | +1.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +2.00 | 1.27 | 76.1% | 78.8% | -2.6 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.37 | 68.5% | 63.2% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.54 | 68.5% | 63.2% | +5.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.68 | 68.5% | 63.2% | +5.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.00 | 1.92 | 68.5% | 63.2% | +5.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.00 | 1.97 | 61.2% | 60.9% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.72 | 61.2% | 60.9% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.56 | 61.2% | 60.9% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.41 | 61.2% | 60.9% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.25 | 2.21 | 50.0% | 39.1% | +10.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.51 | 50.0% | 39.1% | +10.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.99 | 50.0% | 39.1% | +10.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.93 | 50.0% | 39.1% | +10.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.56 | 43.3% | 36.8% | +6.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.20 | 42.8% | 36.8% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.59 | 42.8% | 36.8% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.28 | 42.8% | 36.8% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Basaksehir -2.00 at 3.93 (Pinnacle): cagey no-loss **39.1%**, research no-loss 50.0%, cagey expected value +1.2%.


---

## 2026-12-19 — Galatasaray vs Alanyaspor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Galatasaray -3.00 | 3.59 | 37.9% | 39.2% |
| Galatasaray -2.75 | 2.83 | 37.9% | 39.2% |
| Galatasaray -2.50 | 2.42 | 37.9% | 39.2% |
| Galatasaray -2.25 | 2.16 | 37.9% | 39.2% |
| Galatasaray -2.00 | 1.90 | 55.1% | 61.8% |
| Galatasaray -1.75 | 1.68 | 55.1% | 61.8% |
| Galatasaray -1.50 | 1.55 | 55.1% | 61.8% |
| Galatasaray -1.25 | 1.39 | 55.1% | 61.8% |
| Galatasaray -1.00 | 1.24 | 72.2% | 83.1% |
| Alanyaspor +1.00 | 4.16 | 56.4% | 38.2% |
| Alanyaspor +1.25 | 3.03 | 56.4% | 38.2% |
| Alanyaspor +1.50 | 2.50 | 56.4% | 38.2% |
| Alanyaspor +1.75 | 2.23 | 56.4% | 38.2% |
| Alanyaspor +2.00 | 1.97 | 71.7% | 60.8% |
| Alanyaspor +2.25 | 1.72 | 71.7% | 60.8% |
| Alanyaspor +2.50 | 1.58 | 71.7% | 60.8% |
| Alanyaspor +2.75 | 1.44 | 71.7% | 60.8% |
| Alanyaspor +3.00 | 1.30 | 83.2% | 77.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +3.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 9 (safe), Asian Handicap Home -1.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -1.00 | 1.24 | 72.2% | 83.1% | -10.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +3.00 | 1.30 | 83.2% | 77.8% | +5.5 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.39 | 55.1% | 61.8% | -6.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.55 | 55.1% | 61.8% | -6.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -1.75 | 1.68 | 55.1% | 61.8% | -6.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home -2.00 | 1.90 | 55.1% | 61.8% | -6.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.97 | 71.7% | 60.8% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.72 | 71.7% | 60.8% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.58 | 71.7% | 60.8% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.75 | 1.44 | 71.7% | 60.8% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.75 | 2.83 | 37.9% | 39.2% | -1.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -3.00 | 3.59 | 37.9% | 39.2% | -1.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 2.16 | 37.9% | 39.2% | -1.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 2.42 | 37.9% | 39.2% | -1.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 4.16 | 56.4% | 38.2% | +18.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 3.03 | 56.4% | 38.2% | +18.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.50 | 56.4% | 38.2% | +18.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 2.23 | 56.4% | 38.2% | +18.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 9, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Torku Konyaspor -2.50 | 3.48 | 27.9% | 24.7% |
| Torku Konyaspor -2.25 | 3.09 | 27.9% | 24.7% |
| Torku Konyaspor -2.00 | 2.70 | 45.5% | 48.5% |
| Torku Konyaspor -1.75 | 2.18 | 45.5% | 48.5% |
| Torku Konyaspor -1.50 | 1.91 | 45.5% | 48.5% |
| Torku Konyaspor -1.25 | 1.66 | 45.5% | 48.5% |
| Torku Konyaspor -1.00 | 1.42 | 64.9% | 76.8% |
| Torku Konyaspor -0.75 | 1.33 | 64.9% | 76.8% |
| Torku Konyaspor -0.50 | 1.27 | 64.9% | 76.8% |
| Eyupspor +0.50 | 3.95 | 46.6% | 23.2% |
| Eyupspor +0.75 | 3.48 | 46.6% | 23.2% |
| Eyupspor +1.00 | 3.00 | 65.1% | 51.5% |
| Eyupspor +1.25 | 2.31 | 65.1% | 51.5% |
| Eyupspor +1.50 | 1.98 | 65.1% | 51.5% |
| Eyupspor +1.75 | 1.74 | 65.1% | 51.5% |
| Eyupspor +2.00 | 1.50 | 79.6% | 75.3% |
| Eyupspor +2.25 | 1.40 | 79.6% | 75.3% |
| Eyupspor +2.50 | 1.33 | 79.6% | 75.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.50
- **Cagey tier:** yes: Asian Handicap Home -0.75 @ 1.33 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 1.33 | 64.9% | 76.8% | -11.9 | research too pessimistic | safe, below fair price | none | eligible |
| **best** Asian Handicap Home -1.00 | 1.42 | 64.9% | 76.8% | -11.9 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.27 | 64.9% | 76.8% | -11.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.50 | 79.6% | 75.3% | +4.3 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.40 | 79.6% | 75.3% | +4.3 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.33 | 79.6% | 75.3% | +4.3 | research too optimistic | safe, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.00 | 3.00 | 65.1% | 51.5% | +13.6 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.31 | 65.1% | 51.5% | +13.6 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 1.98 | 65.1% | 51.5% | +13.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.74 | 65.1% | 51.5% | +13.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.66 | 45.5% | 48.5% | -3.0 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.91 | 45.5% | 48.5% | -3.0 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -1.75 | 2.18 | 45.5% | 48.5% | -3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.70 | 45.5% | 48.5% | -3.0 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.25 | 3.09 | 27.9% | 24.7% | +3.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.48 | 27.9% | 24.7% | +3.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.95 | 46.6% | 23.2% | +23.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.48 | 46.6% | 23.2% | +23.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Eyupspor +2.00 at 1.50 (Pinnacle): cagey no-loss **75.3%**, research no-loss 79.6%, cagey expected value +1.2%.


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
| **best** Asian Handicap Away +0.00 | 1.91 | 65.9% | 65.0% | +0.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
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

## 2026-12-21 — Trabzonspor vs Kocaelispor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Trabzonspor -1.25 | 2.06 | 32.7% | 39.9% |
| Kocaelispor +1.25 | 1.81 | 75.9% | 60.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.25 | 1.81 | 75.9% | 60.1% | +15.8 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.25 | 2.06 | 32.7% | 39.9% | -7.2 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
