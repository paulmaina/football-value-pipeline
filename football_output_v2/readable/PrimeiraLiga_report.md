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
| Benfica -2.00 | 4.01 | 39.5% | 38.0% |
| Benfica -1.75 | 3.07 | 39.5% | 38.0% |
| Benfica -1.50 | 2.58 | 39.5% | 38.0% |
| Benfica -1.25 | 2.29 | 39.5% | 38.0% |
| Benfica -1.00 | 2.01 | 57.3% | 60.4% |
| Benfica -0.75 | 1.76 | 57.3% | 60.4% |
| Benfica -0.50 | 1.61 | 57.3% | 60.4% |
| Benfica -0.25 | 1.43 | 57.3% | 60.4% |
| Benfica +0.00 | 1.25 | 75.0% | 82.7% |
| Sporting Lisbon +0.00 | 4.14 | 55.3% | 39.6% |
| Sporting Lisbon +0.25 | 2.95 | 54.3% | 39.6% |
| Sporting Lisbon +0.50 | 2.41 | 54.3% | 39.6% |
| Sporting Lisbon +0.75 | 2.15 | 54.3% | 39.6% |
| Sporting Lisbon +1.00 | 1.88 | 70.3% | 62.0% |
| Sporting Lisbon +1.25 | 1.67 | 70.3% | 62.0% |
| Sporting Lisbon +1.50 | 1.54 | 70.3% | 62.0% |
| Sporting Lisbon +1.75 | 1.40 | 70.3% | 62.0% |
| Sporting Lisbon +2.00 | 1.26 | 82.8% | 79.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.26
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.25 (safe, below fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Home +0.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.25 | 75.0% | 82.7% | -7.7 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.26 | 82.8% | 79.0% | +3.8 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.88 | 70.3% | 62.0% | +8.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.67 | 70.3% | 62.0% | +8.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.54 | 70.3% | 62.0% | +8.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +1.75 | 1.40 | 70.3% | 62.0% | +8.3 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.43 | 57.3% | 60.4% | -3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.61 | 57.3% | 60.4% | -3.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.76 | 57.3% | 60.4% | -3.1 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 2.01 | 57.3% | 60.4% | -3.1 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.14 | 55.3% | 39.6% | +15.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.95 | 54.3% | 39.6% | +14.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.41 | 54.3% | 39.6% | +14.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.15 | 54.3% | 39.6% | +14.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.29 | 39.5% | 38.0% | +1.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.58 | 39.5% | 38.0% | +1.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 3.07 | 39.5% | 38.0% | +1.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 4.01 | 39.5% | 38.0% | +1.5 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Benfica -2.00 at 4.01 (Pinnacle): cagey no-loss **38.0%**, research no-loss 39.5%, cagey expected value +1.1%.


---

## 2026-12-29 — Casa Pia vs Famalicao

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Casa Pia -1.00 | 5.32 | 39.4% | 33.0% |
| Casa Pia -0.75 | 3.61 | 39.4% | 33.0% |
| Casa Pia -0.50 | 2.87 | 39.4% | 33.0% |
| Casa Pia -0.25 | 2.46 | 39.4% | 33.0% |
| Casa Pia +0.00 | 2.04 | 63.3% | 63.4% |
| Casa Pia +0.25 | 1.70 | 62.1% | 63.4% |
| Casa Pia +0.50 | 1.53 | 62.1% | 63.4% |
| Casa Pia +0.75 | 1.37 | 62.1% | 63.4% |
| Casa Pia +1.00 | 1.23 | 79.1% | 84.6% |
| Famalicao -1.00 | 4.46 | 49.0% | 36.6% |
| Famalicao -0.75 | 3.19 | 49.0% | 36.6% |
| Famalicao -0.50 | 2.61 | 49.0% | 36.6% |
| Famalicao -0.25 | 2.23 | 49.0% | 36.6% |
| Famalicao +0.00 | 1.85 | 71.8% | 67.0% |
| Famalicao +0.25 | 1.60 | 70.4% | 67.0% |
| Famalicao +0.50 | 1.45 | 70.4% | 67.0% |
| Famalicao +0.75 | 1.31 | 70.4% | 67.0% |
| Famalicao +1.00 | 1.18 | 85.1% | 86.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 1 (safe), Asian Handicap Home +1.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.18 | 85.1% | 86.7% | -1.6 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| **best** Asian Handicap Home +1.00 | 1.23 | 79.1% | 84.6% | -5.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.85 | 71.8% | 67.0% | +4.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.25 | 1.60 | 70.4% | 67.0% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.45 | 70.4% | 67.0% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.31 | 70.4% | 67.0% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.04 | 63.3% | 63.4% | -0.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.70 | 62.1% | 63.4% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.53 | 62.1% | 63.4% | -1.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.37 | 62.1% | 63.4% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.23 | 49.0% | 36.6% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.61 | 49.0% | 36.6% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.19 | 49.0% | 36.6% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.46 | 49.0% | 36.6% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.46 | 39.4% | 33.0% | +6.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.87 | 39.4% | 33.0% | +6.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.61 | 39.4% | 33.0% | +6.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 5.32 | 39.4% | 33.0% | +6.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Estoril +0.00 | 1.85 | 65.4% | 65.8% |
| Alverca +0.00 | 2.00 | 67.0% | 63.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.85 | 65.4% | 65.8% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.00 | 67.0% | 63.0% | +4.0 | research too optimistic | in between, below fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
