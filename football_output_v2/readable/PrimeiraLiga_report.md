# Primeira Liga — football model report

Fixtures in this report: **6**.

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

## 2026-12-27 — Santa Clara vs CF Estrela

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Santa Clara -1.50 | 3.87 | 30.0% | 23.2% |
| Santa Clara -1.25 | 3.41 | 30.0% | 23.2% |
| Santa Clara -1.00 | 2.96 | 50.2% | 49.0% |
| Santa Clara -0.75 | 2.31 | 50.2% | 49.0% |
| Santa Clara -0.50 | 1.99 | 50.2% | 49.0% |
| Santa Clara -0.25 | 1.70 | 50.2% | 49.0% |
| Santa Clara +0.00 | 1.43 | 72.4% | 77.1% |
| Santa Clara +0.25 | 1.33 | 70.9% | 77.1% |
| Santa Clara +0.50 | 1.26 | 70.9% | 77.1% |
| CF Estrela -0.50 | 4.09 | 38.7% | 22.9% |
| CF Estrela -0.25 | 3.55 | 38.7% | 22.9% |
| CF Estrela +0.00 | 3.01 | 62.2% | 51.0% |
| CF Estrela +0.25 | 2.26 | 60.9% | 51.0% |
| CF Estrela +0.50 | 1.92 | 60.9% | 51.0% |
| CF Estrela +0.75 | 1.68 | 60.9% | 51.0% |
| CF Estrela +1.00 | 1.44 | 78.0% | 76.8% |
| CF Estrela +1.25 | 1.35 | 78.0% | 76.8% |
| CF Estrela +1.50 | 1.29 | 78.0% | 76.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.44
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.43 (safe, fair price)
- **Master shortlist:** yes: rank 2 (safe), Asian Handicap Home +0.00 @ 1.43

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.43 | 72.4% | 77.1% | -4.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.33 | 70.9% | 77.1% | -6.2 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.26 | 70.9% | 77.1% | -6.2 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.44 | 78.0% | 76.8% | +1.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.25 | 1.35 | 78.0% | 76.8% | +1.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.50 | 1.29 | 78.0% | 76.8% | +1.2 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 3.01 | 62.2% | 51.0% | +11.2 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.26 | 60.9% | 51.0% | +10.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.92 | 60.9% | 51.0% | +10.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.75 | 1.68 | 60.9% | 51.0% | +10.0 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.70 | 50.2% | 49.0% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.99 | 50.2% | 49.0% | +1.2 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.31 | 50.2% | 49.0% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.96 | 50.2% | 49.0% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.41 | 30.0% | 23.2% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.87 | 30.0% | 23.2% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.55 | 38.7% | 22.9% | +15.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 4.09 | 38.7% | 22.9% | +15.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 2, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-28 — CS Maritimo vs Braga

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| CS Maritimo +0.75 | 2.03 | 50.1% | 41.4% |
| Braga -0.75 | 1.85 | 61.5% | 58.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away -0.75 | 1.85 | 61.5% | 58.6% | +2.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 2.03 | 50.1% | 41.4% | +8.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-28 — Gil Vicente vs Arouca

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Gil Vicente -0.25 | 1.80 | 49.8% | 45.8% |
| Arouca +0.25 | 2.09 | 61.3% | 54.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 2.09 | 61.3% | 54.2% | +7.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.80 | 49.8% | 45.8% | +4.0 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-28 — Porto vs Nacional

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Porto -2.50 | 1.99 | 40.1% | 42.8% |
| Nacional +2.50 | 1.86 | 69.8% | 57.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.50 | 1.86 | 69.8% | 57.2% | +12.7 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.50 | 1.99 | 40.1% | 42.8% | -2.8 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Nacional +2.50 at 1.86 (Pinnacle): cagey no-loss **57.2%**, research no-loss 69.8%, cagey expected value +6.4%.


---

## 2026-12-29 — Benfica vs Sporting Lisbon

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Benfica -0.75 | 1.87 | 57.1% | 57.4% |
| Sporting Lisbon +0.75 | 1.98 | 54.5% | 42.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -0.75 | 1.87 | 57.1% | 57.4% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.75 | 1.98 | 54.5% | 42.6% | +11.8 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-29 — Casa Pia vs Famalicao

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Casa Pia +0.25 | 1.79 | 62.1% | 60.7% |
| Famalicao -0.25 | 2.08 | 49.0% | 39.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.25 | 1.79 | 62.1% | 60.7% | +1.4 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -0.25 | 2.08 | 49.0% | 39.3% | +9.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
