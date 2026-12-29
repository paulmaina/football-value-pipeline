# Primeira Liga — football model report

Fixtures in this report: **3**.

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

## 2026-12-29 — Benfica vs Sporting Lisbon

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Benfica -1.75 | 3.54 | 39.5% | 33.9% |
| Benfica -1.50 | 2.89 | 39.5% | 33.9% |
| Benfica -1.25 | 2.57 | 39.5% | 33.9% |
| Benfica -1.00 | 2.24 | 57.3% | 56.7% |
| Benfica -0.75 | 1.92 | 57.3% | 56.7% |
| Benfica -0.50 | 1.72 | 57.3% | 56.7% |
| Benfica -0.25 | 1.51 | 57.3% | 56.7% |
| Benfica +0.00 | 1.30 | 75.0% | 81.3% |
| Benfica +0.25 | 1.24 | 73.5% | 81.3% |
| Sporting Lisbon -0.25 | 4.36 | 35.6% | 18.7% |
| Sporting Lisbon +0.00 | 3.78 | 55.3% | 43.3% |
| Sporting Lisbon +0.25 | 2.72 | 54.3% | 43.3% |
| Sporting Lisbon +0.50 | 2.24 | 54.3% | 43.3% |
| Sporting Lisbon +0.75 | 1.99 | 54.3% | 43.3% |
| Sporting Lisbon +1.00 | 1.71 | 70.3% | 66.1% |
| Sporting Lisbon +1.25 | 1.56 | 70.3% | 66.1% |
| Sporting Lisbon +1.50 | 1.45 | 70.3% | 66.1% |
| Sporting Lisbon +1.75 | 1.33 | 70.3% | 66.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.30
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.30 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Home +0.00 @ 1.30

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.30 | 75.0% | 81.3% | -6.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.24 | 73.5% | 81.3% | -7.7 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.71 | 70.3% | 66.1% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.56 | 70.3% | 66.1% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.45 | 70.3% | 66.1% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.33 | 70.3% | 66.1% | +4.2 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.51 | 57.3% | 56.7% | +0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.72 | 57.3% | 56.7% | +0.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.92 | 57.3% | 56.7% | +0.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.24 | 57.3% | 56.7% | +0.6 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.78 | 55.3% | 43.3% | +12.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.72 | 54.3% | 43.3% | +11.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.24 | 54.3% | 43.3% | +11.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.99 | 54.3% | 43.3% | +11.0 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.57 | 39.5% | 33.9% | +5.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.89 | 39.5% | 33.9% | +5.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.54 | 39.5% | 33.9% | +5.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.36 | 35.6% | 18.7% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-29 — Casa Pia vs Famalicao

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Casa Pia -1.00 | 5.56 | 39.4% | 32.4% |
| Casa Pia -0.75 | 3.72 | 39.4% | 32.4% |
| Casa Pia -0.50 | 2.94 | 39.4% | 32.4% |
| Casa Pia -0.25 | 2.52 | 39.4% | 32.4% |
| Casa Pia +0.00 | 2.08 | 63.3% | 63.1% |
| Casa Pia +0.25 | 1.73 | 62.1% | 63.1% |
| Casa Pia +0.50 | 1.55 | 62.1% | 63.1% |
| Casa Pia +0.75 | 1.38 | 62.1% | 63.1% |
| Casa Pia +1.00 | 1.23 | 79.1% | 84.7% |
| Famalicao -1.00 | 4.49 | 49.0% | 36.9% |
| Famalicao -0.75 | 3.19 | 49.0% | 36.9% |
| Famalicao -0.50 | 2.60 | 49.0% | 36.9% |
| Famalicao -0.25 | 2.22 | 49.0% | 36.9% |
| Famalicao +0.00 | 1.83 | 71.8% | 67.6% |
| Famalicao +0.25 | 1.58 | 70.4% | 67.6% |
| Famalicao +0.50 | 1.44 | 70.4% | 67.6% |
| Famalicao +0.75 | 1.30 | 70.4% | 67.6% |
| Famalicao +1.00 | 1.17 | 85.1% | 87.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +1.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.17 | 85.1% | 87.4% | -2.3 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| **best** Asian Handicap Home +1.00 | 1.23 | 79.1% | 84.7% | -5.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.83 | 71.8% | 67.6% | +4.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.25 | 1.58 | 70.4% | 67.6% | +2.8 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.50 | 1.44 | 70.4% | 67.6% | +2.8 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.75 | 1.30 | 70.4% | 67.6% | +2.8 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.00 | 2.08 | 63.3% | 63.1% | +0.2 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.73 | 62.1% | 63.1% | -1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.55 | 62.1% | 63.1% | -1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.38 | 62.1% | 63.1% | -1.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.22 | 49.0% | 36.9% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.60 | 49.0% | 36.9% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.19 | 49.0% | 36.9% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.49 | 49.0% | 36.9% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.52 | 39.4% | 32.4% | +7.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.94 | 39.4% | 32.4% | +7.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.72 | 39.4% | 32.4% | +7.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 5.56 | 39.4% | 32.4% | +7.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 1, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-30 — Estoril vs Alverca

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Estoril +0.00 | 1.86 | 65.4% | 65.8% |
| Alverca +0.00 | 2.01 | 67.0% | 63.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.86 | 65.4% | 65.8% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.01 | 67.0% | 63.0% | +4.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
