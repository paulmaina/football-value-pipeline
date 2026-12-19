# Primeira Liga — football model report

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

## 2026-12-19 — Alverca vs Gil Vicente

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Alverca -1.25 | 4.88 | 28.3% | 16.1% |
| Alverca -1.00 | 4.33 | 48.0% | 38.4% |
| Alverca -0.75 | 3.08 | 48.0% | 38.4% |
| Alverca -0.50 | 2.51 | 48.0% | 38.4% |
| Alverca -0.25 | 2.13 | 48.0% | 38.4% |
| Alverca +0.00 | 1.74 | 70.0% | 70.0% |
| Alverca +0.25 | 1.52 | 68.6% | 70.0% |
| Alverca +0.50 | 1.39 | 68.6% | 70.0% |
| Alverca +0.75 | 1.27 | 68.6% | 70.0% |
| Gil Vicente -0.75 | 4.06 | 41.5% | 30.0% |
| Gil Vicente -0.50 | 3.16 | 41.5% | 30.0% |
| Gil Vicente -0.25 | 2.69 | 41.5% | 30.0% |
| Gil Vicente +0.00 | 2.21 | 64.2% | 61.6% |
| Gil Vicente +0.25 | 1.80 | 62.9% | 61.6% |
| Gil Vicente +0.50 | 1.58 | 62.9% | 61.6% |
| Gil Vicente +0.75 | 1.41 | 62.9% | 61.6% |
| Gil Vicente +1.00 | 1.24 | 79.3% | 83.9% |
| Gil Vicente +1.25 | 1.21 | 79.3% | 83.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.24
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.24 (safe, fair price)
- **Master shortlist:** yes: rank 4 (safe), Asian Handicap Away +1.00 @ 1.24

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.24 | 79.3% | 83.9% | -4.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.21 | 79.3% | 83.9% | -4.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.39 | 68.6% | 70.0% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.27 | 68.6% | 70.0% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.74 | 70.0% | 70.0% | -0.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.52 | 68.6% | 70.0% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.21 | 64.2% | 61.6% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.80 | 62.9% | 61.6% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.58 | 62.9% | 61.6% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.41 | 62.9% | 61.6% | +1.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.13 | 48.0% | 38.4% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.51 | 48.0% | 38.4% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.08 | 48.0% | 38.4% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.33 | 48.0% | 38.4% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.69 | 41.5% | 30.0% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.16 | 41.5% | 30.0% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.06 | 41.5% | 30.0% | +11.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.88 | 28.3% | 16.1% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 4, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Arouca vs Casa Pia

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Arouca -1.50 | 4.12 | 33.4% | 21.2% |
| Arouca -1.25 | 3.65 | 33.4% | 21.2% |
| Arouca -1.00 | 3.18 | 54.1% | 46.7% |
| Arouca -0.75 | 2.44 | 54.1% | 46.7% |
| Arouca -0.50 | 2.07 | 54.1% | 46.7% |
| Arouca -0.25 | 1.77 | 54.1% | 46.7% |
| Arouca +0.00 | 1.47 | 75.8% | 75.8% |
| Arouca +0.25 | 1.35 | 74.3% | 75.8% |
| Arouca +0.50 | 1.28 | 74.3% | 75.8% |
| Casa Pia -0.50 | 3.85 | 34.6% | 24.2% |
| Casa Pia -0.25 | 3.32 | 34.6% | 24.2% |
| Casa Pia +0.00 | 2.80 | 58.5% | 53.3% |
| Casa Pia +0.25 | 2.14 | 57.4% | 53.3% |
| Casa Pia +0.50 | 1.83 | 57.4% | 53.3% |
| Casa Pia +0.75 | 1.60 | 57.4% | 53.3% |
| Casa Pia +1.00 | 1.38 | 75.3% | 78.8% |
| Casa Pia +1.25 | 1.30 | 75.3% | 78.8% |
| Casa Pia +1.50 | 1.25 | 75.3% | 78.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.47
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.38 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.38 | 75.3% | 78.8% | -3.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.30 | 75.3% | 78.8% | -3.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.25 | 75.3% | 78.8% | -3.6 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.47 | 75.8% | 75.8% | +0.0 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.35 | 74.3% | 75.8% | -1.5 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.28 | 74.3% | 75.8% | -1.5 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.80 | 58.5% | 53.3% | +5.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.14 | 57.4% | 53.3% | +4.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.83 | 57.4% | 53.3% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.60 | 57.4% | 53.3% | +4.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.77 | 54.1% | 46.7% | +7.4 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.07 | 54.1% | 46.7% | +7.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.44 | 54.1% | 46.7% | +7.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.18 | 54.1% | 46.7% | +7.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.32 | 34.6% | 24.2% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.85 | 34.6% | 24.2% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.65 | 33.4% | 21.2% | +12.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 4.12 | 33.4% | 21.2% | +12.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — CF Estrela vs CS Maritimo

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| CF Estrela -0.50 | 2.02 | 53.7% | 47.8% |
| CS Maritimo +0.50 | 1.85 | 57.8% | 52.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.50 | 1.85 | 57.8% | 52.2% | +5.5 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.02 | 53.7% | 47.8% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Nacional vs Moreirense

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Nacional +0.00 | 1.85 | 64.7% | 67.6% |
| Moreirense +0.00 | 2.02 | 69.4% | 64.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.85 | 64.7% | 67.6% | -2.9 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.00 | 2.02 | 69.4% | 64.7% | +4.7 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Santa Clara vs Vitória SC

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Santa Clara -0.25 | 2.11 | 48.3% | 38.7% |
| Vitória SC +0.25 | 1.78 | 62.7% | 61.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.78 | 62.7% | 61.3% | +1.3 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 2.11 | 48.3% | 38.7% | +9.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-21 — Famalicao vs Porto

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Famalicao +1.25 | 1.83 | 68.3% | 60.9% |
| Porto -1.25 | 2.03 | 41.8% | 39.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.25 | 1.83 | 68.3% | 60.9% | +7.4 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 2.03 | 41.8% | 39.1% | +2.8 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-21 — Rio Ave vs Benfica

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Rio Ave +2.50 | 1.89 | 67.0% | 54.0% |
| Benfica -2.50 | 1.94 | 43.4% | 46.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +2.50 | 1.89 | 67.0% | 54.0% | +13.0 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -2.50 | 1.94 | 43.4% | 46.0% | -2.6 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Rio Ave +2.50 at 1.89 (Pinnacle): cagey no-loss **54.0%**, research no-loss 67.0%, cagey expected value +2.1%.


---
