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
| Besiktas -2.50 | 3.05 | 29.7% | 32.5% |
| Besiktas -2.25 | 2.74 | 29.7% | 32.5% |
| Besiktas -2.00 | 2.44 | 46.3% | 52.3% |
| Besiktas -1.75 | 2.09 | 46.3% | 52.3% |
| Besiktas -1.50 | 1.88 | 46.3% | 52.3% |
| Besiktas -1.25 | 1.67 | 46.3% | 52.3% |
| Besiktas -1.00 | 1.47 | 64.0% | 74.1% |
| Besiktas -0.75 | 1.38 | 64.0% | 74.1% |
| Besiktas -0.50 | 1.32 | 64.0% | 74.1% |
| Caykur Rizespor +0.50 | 3.61 | 47.5% | 25.9% |
| Caykur Rizespor +0.75 | 3.23 | 47.5% | 25.9% |
| Caykur Rizespor +1.00 | 2.87 | 64.5% | 47.7% |
| Caykur Rizespor +1.25 | 2.33 | 64.5% | 47.7% |
| Caykur Rizespor +1.50 | 2.03 | 64.5% | 47.7% |
| Caykur Rizespor +1.75 | 1.82 | 64.5% | 47.7% |
| Caykur Rizespor +2.00 | 1.61 | 78.3% | 67.5% |
| Caykur Rizespor +2.25 | 1.49 | 78.3% | 67.5% |
| Caykur Rizespor +2.50 | 1.41 | 78.3% | 67.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.25 @ 1.49
- **Cagey tier:** yes: Asian Handicap Home -1.00 @ 1.47 (in between, fair price)
- **Master shortlist:** yes: rank 15 (fill), Asian Handicap Home -1.00 @ 1.47

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.32 | 64.0% | 74.1% | -10.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.38 | 64.0% | 74.1% | -10.1 | research too pessimistic | in between, fair price | none | eligible |
| **best** Asian Handicap Home -1.00 | 1.47 | 64.0% | 74.1% | -10.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +2.00 | 1.61 | 78.3% | 67.5% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.25 | 1.49 | 78.3% | 67.5% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +2.50 | 1.41 | 78.3% | 67.5% | +10.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 1.67 | 46.3% | 52.3% | -6.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.50 | 1.88 | 46.3% | 52.3% | -6.0 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -1.75 | 2.09 | 46.3% | 52.3% | -6.0 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 2.44 | 46.3% | 52.3% | -6.0 | research too pessimistic | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.00 | 2.87 | 64.5% | 47.7% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 2.33 | 64.5% | 47.7% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.50 | 2.03 | 64.5% | 47.7% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.75 | 1.82 | 64.5% | 47.7% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -2.25 | 2.74 | 29.7% | 32.5% | -2.9 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.50 | 3.05 | 29.7% | 32.5% | -2.9 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 3.61 | 47.5% | 25.9% | +21.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 3.23 | 47.5% | 25.9% | +21.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 15, fill). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Samsunspor -0.50 | 1.89 | 54.9% | 51.6% |
| Gazişehir Gaziantep +0.50 | 2.02 | 56.6% | 48.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.50 | 1.89 | 54.9% | 51.6% | +3.3 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.50 | 2.02 | 56.6% | 48.4% | +8.2 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
