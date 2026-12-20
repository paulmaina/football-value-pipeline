# Super Lig — football model report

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

## 2026-12-20 — Besiktas vs Caykur Rizespor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Besiktas -2.50 | 3.04 | 29.7% | 32.6% |
| Besiktas -2.25 | 2.73 | 29.7% | 32.6% |
| Besiktas -2.00 | 2.44 | 46.3% | 52.4% |
| Besiktas -1.75 | 2.08 | 46.3% | 52.4% |
| Besiktas -1.50 | 1.87 | 46.3% | 52.4% |
| Besiktas -1.25 | 1.66 | 46.3% | 52.4% |
| Besiktas -1.00 | 1.46 | 64.0% | 74.3% |
| Besiktas -0.75 | 1.37 | 64.0% | 74.3% |
| Besiktas -0.50 | 1.32 | 64.0% | 74.3% |
| Caykur Rizespor +0.50 | 3.63 | 47.5% | 25.7% |
| Caykur Rizespor +0.75 | 3.25 | 47.5% | 25.7% |
| Caykur Rizespor +1.00 | 2.88 | 64.5% | 47.6% |
| Caykur Rizespor +1.25 | 2.34 | 64.5% | 47.6% |
| Caykur Rizespor +1.50 | 2.04 | 64.5% | 47.6% |
| Caykur Rizespor +1.75 | 1.82 | 64.5% | 47.6% |
| Caykur Rizespor +2.00 | 1.61 | 78.3% | 67.4% |
| Caykur Rizespor +2.25 | 1.49 | 78.3% | 67.4% |
| Caykur Rizespor +2.50 | 1.41 | 78.3% | 67.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.25 @ 1.49
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.46 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.32 | 64.0% | 74.3% | -10.2 | research too pessimistic | in between, fair price | none | eligible |
| **best** Asian Handicap Home -0.75 | 1.37 | 64.0% | 74.3% | -10.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.46 | 64.0% | 74.3% | -10.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.61 | 78.3% | 67.4% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.49 | 78.3% | 67.4% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.41 | 78.3% | 67.4% | +10.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.66 | 46.3% | 52.4% | -6.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.87 | 46.3% | 52.4% | -6.2 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.75 | 2.08 | 46.3% | 52.4% | -6.2 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.44 | 46.3% | 52.4% | -6.2 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 2.88 | 64.5% | 47.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.34 | 64.5% | 47.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.04 | 64.5% | 47.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 1.82 | 64.5% | 47.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.25 | 2.73 | 29.7% | 32.6% | -3.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.04 | 29.7% | 32.6% | -3.0 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.63 | 47.5% | 25.7% | +21.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.25 | 47.5% | 25.7% | +21.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Samsunspor vs Gazişehir Gaziantep

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Samsunspor -1.25 | 3.48 | 35.4% | 24.8% |
| Samsunspor -1.00 | 3.07 | 54.9% | 45.8% |
| Samsunspor -0.75 | 2.45 | 54.9% | 45.8% |
| Samsunspor -0.50 | 2.11 | 54.9% | 45.8% |
| Samsunspor -0.25 | 1.84 | 54.9% | 45.8% |
| Samsunspor +0.00 | 1.56 | 75.1% | 72.4% |
| Samsunspor +0.25 | 1.43 | 73.6% | 72.4% |
| Samsunspor +0.50 | 1.34 | 73.6% | 72.4% |
| Samsunspor +0.75 | 1.24 | 73.6% | 72.4% |
| Gazişehir Gaziantep -0.75 | 4.35 | 35.5% | 27.6% |
| Gazişehir Gaziantep -0.50 | 3.43 | 35.5% | 27.6% |
| Gazişehir Gaziantep -0.25 | 3.01 | 35.5% | 27.6% |
| Gazişehir Gaziantep +0.00 | 2.57 | 57.6% | 54.2% |
| Gazişehir Gaziantep +0.25 | 2.07 | 56.6% | 54.2% |
| Gazişehir Gaziantep +0.50 | 1.80 | 56.6% | 54.2% |
| Gazişehir Gaziantep +0.75 | 1.60 | 56.6% | 54.2% |
| Gazişehir Gaziantep +1.00 | 1.41 | 73.7% | 75.2% |
| Gazişehir Gaziantep +1.25 | 1.34 | 73.7% | 75.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.25 @ 1.34
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.41 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.41 | 73.7% | 75.2% | -1.5 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.34 | 73.7% | 75.2% | -1.5 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.56 | 75.1% | 72.4% | +2.6 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.43 | 73.6% | 72.4% | +1.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.34 | 73.6% | 72.4% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.24 | 73.6% | 72.4% | +1.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 2.57 | 57.6% | 54.2% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.07 | 56.6% | 54.2% | +2.3 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.80 | 56.6% | 54.2% | +2.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.60 | 56.6% | 54.2% | +2.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.84 | 54.9% | 45.8% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.11 | 54.9% | 45.8% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.45 | 54.9% | 45.8% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.07 | 54.9% | 45.8% | +9.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.01 | 35.5% | 27.6% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.43 | 35.5% | 27.6% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.35 | 35.5% | 27.6% | +7.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.48 | 35.4% | 24.8% | +10.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-21 — Trabzonspor vs Kocaelispor

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Trabzonspor -1.00 | 1.82 | 53.8% | 65.1% |
| Kocaelispor +1.00 | 2.06 | 75.9% | 61.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.00 | 1.82 | 53.8% | 65.1% | -11.3 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.00 | 2.06 | 75.9% | 61.1% | +14.7 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
