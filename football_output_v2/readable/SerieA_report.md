# Serie A — football model report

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

## 2026-12-19 — AC Milan vs Como

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AC Milan -1.00 | 4.69 | 47.8% | 34.9% |
| AC Milan -0.75 | 3.37 | 47.8% | 34.9% |
| AC Milan -0.50 | 2.76 | 47.8% | 34.9% |
| AC Milan -0.25 | 2.39 | 47.8% | 34.9% |
| AC Milan +0.00 | 2.03 | 69.0% | 62.8% |
| AC Milan +0.25 | 1.72 | 67.6% | 62.8% |
| AC Milan +0.50 | 1.56 | 67.6% | 62.8% |
| AC Milan +0.75 | 1.40 | 67.6% | 62.8% |
| AC Milan +1.00 | 1.25 | 82.4% | 82.5% |
| Como -1.00 | 4.31 | 42.6% | 37.2% |
| Como -0.75 | 3.14 | 42.6% | 37.2% |
| Como -0.50 | 2.59 | 42.6% | 37.2% |
| Como -0.25 | 2.25 | 42.6% | 37.2% |
| Como +0.00 | 1.90 | 64.4% | 65.1% |
| Como +0.25 | 1.65 | 63.1% | 65.1% |
| Como +0.50 | 1.51 | 63.1% | 65.1% |
| Como +0.75 | 1.36 | 63.1% | 65.1% |
| Como +1.00 | 1.22 | 79.0% | 84.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.22 (safe, fair price)
- **Master shortlist:** yes: rank 6 (safe), Asian Handicap Away +1.00 @ 1.22

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.22 | 79.0% | 84.0% | -5.1 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.25 | 82.4% | 82.5% | -0.1 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.90 | 64.4% | 65.1% | -0.7 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.65 | 63.1% | 65.1% | -2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.51 | 63.1% | 65.1% | -2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.36 | 63.1% | 65.1% | -2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.03 | 69.0% | 62.8% | +6.2 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.72 | 67.6% | 62.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.56 | 67.6% | 62.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.40 | 67.6% | 62.8% | +4.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 2.25 | 42.6% | 37.2% | +5.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.59 | 42.6% | 37.2% | +5.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.14 | 42.6% | 37.2% | +5.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.31 | 42.6% | 37.2% | +5.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.37 | 47.8% | 34.9% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.69 | 47.8% | 34.9% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.39 | 47.8% | 34.9% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.76 | 47.8% | 34.9% | +12.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — AS Roma vs Juventus

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AS Roma -1.50 | 3.89 | 35.4% | 24.6% |
| AS Roma -1.25 | 3.48 | 35.4% | 24.6% |
| AS Roma -1.00 | 3.08 | 54.8% | 46.1% |
| AS Roma -0.75 | 2.45 | 54.8% | 46.1% |
| AS Roma -0.50 | 2.12 | 54.8% | 46.1% |
| AS Roma -0.25 | 1.83 | 54.8% | 46.1% |
| AS Roma +0.00 | 1.54 | 74.7% | 73.5% |
| AS Roma +0.25 | 1.41 | 73.2% | 73.5% |
| AS Roma +0.50 | 1.33 | 73.2% | 73.5% |
| Juventus -0.50 | 3.58 | 36.0% | 26.5% |
| Juventus -0.25 | 3.11 | 36.0% | 26.5% |
| Juventus +0.00 | 2.65 | 57.8% | 53.9% |
| Juventus +0.25 | 2.10 | 56.7% | 53.9% |
| Juventus +0.50 | 1.83 | 56.7% | 53.9% |
| Juventus +0.75 | 1.62 | 56.7% | 53.9% |
| Juventus +1.00 | 1.42 | 73.7% | 75.4% |
| Juventus +1.25 | 1.34 | 73.7% | 75.4% |
| Juventus +1.50 | 1.29 | 73.7% | 75.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.54
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.42 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.42 | 73.7% | 75.4% | -1.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.34 | 73.7% | 75.4% | -1.7 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.29 | 73.7% | 75.4% | -1.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.33 | 73.2% | 73.5% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.54 | 74.7% | 73.5% | +1.2 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.41 | 73.2% | 73.5% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.65 | 57.8% | 53.9% | +3.9 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.10 | 56.7% | 53.9% | +2.8 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.83 | 56.7% | 53.9% | +2.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.62 | 56.7% | 53.9% | +2.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.45 | 54.8% | 46.1% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.08 | 54.8% | 46.1% | +8.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 1.83 | 54.8% | 46.1% | +8.6 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.12 | 54.8% | 46.1% | +8.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.11 | 36.0% | 26.5% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.58 | 36.0% | 26.5% | +9.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.48 | 35.4% | 24.6% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.89 | 35.4% | 24.6% | +10.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Sassuolo vs Parma

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Sassuolo -1.50 | 3.32 | 29.5% | 27.8% |
| Sassuolo -1.25 | 2.94 | 29.5% | 27.8% |
| Sassuolo -1.00 | 2.56 | 48.5% | 52.7% |
| Sassuolo -0.75 | 2.10 | 48.5% | 52.7% |
| Sassuolo -0.50 | 1.86 | 48.5% | 52.7% |
| Sassuolo -0.25 | 1.61 | 48.5% | 52.7% |
| Sassuolo +0.00 | 1.36 | 69.4% | 79.5% |
| Sassuolo +0.25 | 1.28 | 68.0% | 79.5% |
| Sassuolo +0.50 | 1.23 | 68.0% | 79.5% |
| Parma -0.50 | 4.58 | 42.2% | 20.5% |
| Parma -0.25 | 4.00 | 42.2% | 20.5% |
| Parma +0.00 | 3.43 | 63.8% | 47.3% |
| Parma +0.25 | 2.49 | 62.5% | 47.3% |
| Parma +0.50 | 2.08 | 62.5% | 47.3% |
| Parma +0.75 | 1.82 | 62.5% | 47.3% |
| Parma +1.00 | 1.57 | 78.4% | 72.2% |
| Parma +1.25 | 1.45 | 78.4% | 72.2% |
| Parma +1.50 | 1.37 | 78.4% | 72.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.57
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.36 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.36 | 69.4% | 79.5% | -10.1 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.28 | 68.0% | 79.5% | -11.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.23 | 68.0% | 79.5% | -11.5 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.57 | 78.4% | 72.2% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.45 | 78.4% | 72.2% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.37 | 78.4% | 72.2% | +6.2 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.61 | 48.5% | 52.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.86 | 48.5% | 52.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.10 | 48.5% | 52.7% | -4.1 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.56 | 48.5% | 52.7% | -4.1 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.43 | 63.8% | 47.3% | +16.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.49 | 62.5% | 47.3% | +15.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.08 | 62.5% | 47.3% | +15.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.82 | 62.5% | 47.3% | +15.1 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.94 | 29.5% | 27.8% | +1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.32 | 29.5% | 27.8% | +1.7 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.00 | 42.2% | 20.5% | +21.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 4.58 | 42.2% | 20.5% | +21.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Atalanta BC vs Napoli

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Atalanta BC +0.00 | 1.89 | 66.7% | 63.7% |
| Napoli +0.00 | 2.02 | 65.2% | 61.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.89 | 66.7% | 63.7% | +3.0 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +0.00 | 2.02 | 65.2% | 61.1% | +4.1 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Fiorentina vs Bologna

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Fiorentina -0.25 | 1.89 | 46.2% | 44.2% |
| Bologna +0.25 | 2.02 | 64.6% | 55.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 2.02 | 64.6% | 55.8% | +8.8 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| **best** Asian Handicap Home -0.25 | 1.89 | 46.2% | 44.2% | +2.0 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (risky fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Genoa vs Udinese

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Genoa -0.25 | 1.97 | 51.7% | 41.4% |
| Udinese +0.25 | 1.93 | 59.6% | 58.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.93 | 59.6% | 58.6% | +0.9 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.97 | 51.7% | 41.4% | +10.3 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Torino vs Cagliari

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Torino -0.50 | 2.02 | 52.8% | 48.1% |
| Cagliari +0.50 | 1.89 | 58.6% | 51.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.89 | 58.6% | 51.9% | +6.6 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.02 | 52.8% | 48.1% | +4.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Venezia vs Monza

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Venezia -0.25 | 2.03 | 54.8% | 40.9% |
| Monza +0.25 | 1.89 | 56.7% | 59.1% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.25 | 1.89 | 56.7% | 59.1% | -2.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.03 | 54.8% | 40.9% | +13.9 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
