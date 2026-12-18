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
| Amed SK -1.25 | 4.28 | 43.3% | 19.1% |
| Amed SK -1.00 | 3.81 | 60.8% | 40.3% |
| Amed SK -0.75 | 2.87 | 60.8% | 40.3% |
| Amed SK -0.50 | 2.39 | 60.8% | 40.3% |
| Amed SK -0.25 | 2.08 | 60.8% | 40.3% |
| Amed SK +0.00 | 1.74 | 77.7% | 68.1% |
| Amed SK +0.25 | 1.55 | 76.2% | 68.1% |
| Amed SK +0.50 | 1.43 | 76.2% | 68.1% |
| Amed SK +0.75 | 1.30 | 76.2% | 68.1% |
| Goztepe -0.75 | 3.75 | 32.2% | 31.9% |
| Goztepe -0.50 | 2.98 | 32.2% | 31.9% |
| Goztepe -0.25 | 2.59 | 32.2% | 31.9% |
| Goztepe +0.00 | 2.20 | 51.7% | 59.7% |
| Goztepe +0.25 | 1.84 | 50.8% | 59.7% |
| Goztepe +0.50 | 1.64 | 50.8% | 59.7% |
| Goztepe +0.75 | 1.47 | 50.8% | 59.7% |
| Goztepe +1.00 | 1.29 | 67.1% | 80.9% |
| Goztepe +1.25 | 1.25 | 67.1% | 80.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.74
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.29 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Away +1.00 @ 1.29

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.29 | 67.1% | 80.9% | -13.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.25 | 67.1% | 80.9% | -13.9 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.43 | 76.2% | 68.1% | +8.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.30 | 76.2% | 68.1% | +8.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 1.74 | 77.7% | 68.1% | +9.6 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.25 | 1.55 | 76.2% | 68.1% | +8.1 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 2.20 | 51.7% | 59.7% | -8.0 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.84 | 50.8% | 59.7% | -8.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.64 | 50.8% | 59.7% | -8.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.47 | 50.8% | 59.7% | -8.9 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.08 | 60.8% | 40.3% | +20.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.39 | 60.8% | 40.3% | +20.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.87 | 60.8% | 40.3% | +20.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.81 | 60.8% | 40.3% | +20.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.59 | 32.2% | 31.9% | +0.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.98 | 32.2% | 31.9% | +0.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.75 | 32.2% | 31.9% | +0.3 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.28 | 43.3% | 19.1% | +24.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Kasimpasa SK +0.25 | 3.76 | 54.6% | 32.0% |
| Kasimpasa SK +0.50 | 2.96 | 54.6% | 32.0% |
| Kasimpasa SK +0.75 | 2.63 | 54.6% | 32.0% |
| Kasimpasa SK +1.00 | 2.28 | 70.5% | 56.3% |
| Kasimpasa SK +1.25 | 1.94 | 70.5% | 56.3% |
| Kasimpasa SK +1.50 | 1.73 | 70.5% | 56.3% |
| Kasimpasa SK +1.75 | 1.56 | 70.5% | 56.3% |
| Kasimpasa SK +2.00 | 1.38 | 82.9% | 75.5% |
| Kasimpasa SK +2.25 | 1.32 | 82.9% | 75.5% |
| Fenerbahce -2.25 | 3.61 | 23.6% | 24.5% |
| Fenerbahce -2.00 | 3.22 | 39.2% | 43.7% |
| Fenerbahce -1.75 | 2.58 | 39.2% | 43.7% |
| Fenerbahce -1.50 | 2.22 | 39.2% | 43.7% |
| Fenerbahce -1.25 | 1.96 | 39.2% | 43.7% |
| Fenerbahce -1.00 | 1.69 | 56.9% | 68.0% |
| Fenerbahce -0.75 | 1.53 | 56.9% | 68.0% |
| Fenerbahce -0.50 | 1.43 | 56.9% | 68.0% |
| Fenerbahce -0.25 | 1.30 | 56.9% | 68.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.38
- **Cagey tier:** yes: Asian Handicap Home +2.00 @ 1.38 (safe, below fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Home +2.00 @ 1.38

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +2.00 | 1.38 | 82.9% | 75.5% | +7.4 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Home +2.25 | 1.32 | 82.9% | 75.5% | +7.4 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.30 | 56.9% | 68.0% | -11.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -0.50 | 1.43 | 56.9% | 68.0% | -11.0 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.53 | 56.9% | 68.0% | -11.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away -1.00 | 1.69 | 56.9% | 68.0% | -11.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home +1.00 | 2.28 | 70.5% | 56.3% | +14.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 1.94 | 70.5% | 56.3% | +14.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.73 | 70.5% | 56.3% | +14.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.75 | 1.56 | 70.5% | 56.3% | +14.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 1.96 | 39.2% | 43.7% | -4.5 | research too pessimistic | risky, fair price | none | eligible |
| Asian Handicap Away -1.50 | 2.22 | 39.2% | 43.7% | -4.5 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 2.58 | 39.2% | 43.7% | -4.5 | research too pessimistic | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 3.22 | 39.2% | 43.7% | -4.5 | research too pessimistic | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.96 | 54.6% | 32.0% | +22.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 2.63 | 54.6% | 32.0% | +22.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 3.76 | 54.6% | 32.0% | +22.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.25 | 3.61 | 23.6% | 24.5% | -0.9 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Basaksehir -1.00 | 2.02 | 68.5% | 61.2% |
| Erzurum BB +1.00 | 1.85 | 61.2% | 63.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.85 | 61.2% | 63.9% | -2.8 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.00 | 2.02 | 68.5% | 61.2% | +7.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — Galatasaray vs Alanyaspor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Galatasaray -2.00 | 1.89 | 55.1% | 61.5% |
| Alanyaspor +2.00 | 1.96 | 71.7% | 61.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.96 | 71.7% | 61.8% | +9.9 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.00 | 1.89 | 55.1% | 61.5% | -6.4 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — Torku Konyaspor vs Eyupspor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Torku Konyaspor -1.50 | 2.00 | 45.5% | 45.7% |
| Eyupspor +1.50 | 1.88 | 65.1% | 54.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.50 | 1.88 | 65.1% | 54.3% | +10.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.50 | 2.00 | 45.5% | 45.7% | -0.2 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Eyupspor +1.50 at 1.88 (Pinnacle): cagey no-loss **54.3%**, research no-loss 65.1%, cagey expected value +1.8%.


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
| Genclerbirligi SK +0.00 | 1.93 | 66.1% | 64.6% |
| Çorum FK +0.00 | 1.92 | 65.9% | 65.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.92 | 65.9% | 65.0% | +0.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.93 | 66.1% | 64.6% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |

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
