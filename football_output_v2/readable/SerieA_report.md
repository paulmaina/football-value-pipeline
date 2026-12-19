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
| AC Milan -1.00 | 4.60 | 47.8% | 35.3% |
| AC Milan -0.75 | 3.32 | 47.8% | 35.3% |
| AC Milan -0.50 | 2.72 | 47.8% | 35.3% |
| AC Milan -0.25 | 2.36 | 47.8% | 35.3% |
| AC Milan +0.00 | 2.00 | 69.0% | 63.3% |
| AC Milan +0.25 | 1.71 | 67.6% | 63.3% |
| AC Milan +0.50 | 1.55 | 67.6% | 63.3% |
| AC Milan +0.75 | 1.39 | 67.6% | 63.3% |
| AC Milan +1.00 | 1.25 | 82.4% | 82.8% |
| Como -1.00 | 4.39 | 42.6% | 36.7% |
| Como -0.75 | 3.19 | 42.6% | 36.7% |
| Como -0.50 | 2.62 | 42.6% | 36.7% |
| Como -0.25 | 2.27 | 42.6% | 36.7% |
| Como +0.00 | 1.93 | 64.4% | 64.7% |
| Como +0.25 | 1.66 | 63.1% | 64.7% |
| Como +0.50 | 1.52 | 63.1% | 64.7% |
| Como +0.75 | 1.37 | 63.1% | 64.7% |
| Como +1.00 | 1.23 | 79.0% | 83.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.25
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.23 (safe, fair price)
- **Master shortlist:** yes: rank 10 (safe), Asian Handicap Home +1.00 @ 1.25

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.00 | 1.23 | 79.0% | 83.7% | -4.7 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Home +1.00 | 1.25 | 82.4% | 82.8% | -0.4 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.93 | 64.4% | 64.7% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.66 | 63.1% | 64.7% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.52 | 63.1% | 64.7% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.37 | 63.1% | 64.7% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.00 | 69.0% | 63.3% | +5.7 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.25 | 1.71 | 67.6% | 63.3% | +4.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.50 | 1.55 | 67.6% | 63.3% | +4.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.39 | 67.6% | 63.3% | +4.3 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 2.27 | 42.6% | 36.7% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.62 | 42.6% | 36.7% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.19 | 42.6% | 36.7% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.39 | 42.6% | 36.7% | +5.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.36 | 47.8% | 35.3% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.72 | 47.8% | 35.3% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.32 | 47.8% | 35.3% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.60 | 47.8% | 35.3% | +12.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 10, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| AS Roma -1.50 | 3.98 | 35.4% | 24.1% |
| AS Roma -1.25 | 3.57 | 35.4% | 24.1% |
| AS Roma -1.00 | 3.17 | 54.8% | 45.3% |
| AS Roma -0.75 | 2.51 | 54.8% | 45.3% |
| AS Roma -0.50 | 2.16 | 54.8% | 45.3% |
| AS Roma -0.25 | 1.85 | 54.8% | 45.3% |
| AS Roma +0.00 | 1.56 | 74.7% | 72.9% |
| AS Roma +0.25 | 1.42 | 73.2% | 72.9% |
| AS Roma +0.50 | 1.34 | 73.2% | 72.9% |
| Juventus -0.50 | 3.50 | 36.0% | 27.1% |
| Juventus -0.25 | 3.04 | 36.0% | 27.1% |
| Juventus +0.00 | 2.59 | 57.8% | 54.7% |
| Juventus +0.25 | 2.06 | 56.7% | 54.7% |
| Juventus +0.50 | 1.80 | 56.7% | 54.7% |
| Juventus +0.75 | 1.60 | 56.7% | 54.7% |
| Juventus +1.00 | 1.40 | 73.7% | 75.9% |
| Juventus +1.25 | 1.33 | 73.7% | 75.9% |
| Juventus +1.50 | 1.28 | 73.7% | 75.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.56
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.40 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.40 | 73.7% | 75.9% | -2.2 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.33 | 73.7% | 75.9% | -2.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.28 | 73.7% | 75.9% | -2.2 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.56 | 74.7% | 72.9% | +1.8 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.42 | 73.2% | 72.9% | +0.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.34 | 73.2% | 72.9% | +0.3 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 2.59 | 57.8% | 54.7% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.06 | 56.7% | 54.7% | +2.0 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.80 | 56.7% | 54.7% | +2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.60 | 56.7% | 54.7% | +2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.85 | 54.8% | 45.3% | +9.5 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.16 | 54.8% | 45.3% | +9.5 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.51 | 54.8% | 45.3% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.17 | 54.8% | 45.3% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.04 | 36.0% | 27.1% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.50 | 36.0% | 27.1% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.57 | 35.4% | 24.1% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.98 | 35.4% | 24.1% | +11.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Sassuolo -1.50 | 3.29 | 29.5% | 28.2% |
| Sassuolo -1.25 | 2.91 | 29.5% | 28.2% |
| Sassuolo -1.00 | 2.53 | 48.5% | 53.1% |
| Sassuolo -0.75 | 2.09 | 48.5% | 53.1% |
| Sassuolo -0.50 | 1.85 | 48.5% | 53.1% |
| Sassuolo -0.25 | 1.60 | 48.5% | 53.1% |
| Sassuolo +0.00 | 1.36 | 69.4% | 79.7% |
| Sassuolo +0.25 | 1.28 | 68.0% | 79.7% |
| Sassuolo +0.50 | 1.23 | 68.0% | 79.7% |
| Parma -0.50 | 4.60 | 42.2% | 20.3% |
| Parma -0.25 | 4.02 | 42.2% | 20.3% |
| Parma +0.00 | 3.45 | 63.8% | 46.9% |
| Parma +0.25 | 2.51 | 62.5% | 46.9% |
| Parma +0.50 | 2.09 | 62.5% | 46.9% |
| Parma +0.75 | 1.83 | 62.5% | 46.9% |
| Parma +1.00 | 1.58 | 78.4% | 71.8% |
| Parma +1.25 | 1.45 | 78.4% | 71.8% |
| Parma +1.50 | 1.37 | 78.4% | 71.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.58
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.36 (safe, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.36 | 69.4% | 79.7% | -10.2 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.28 | 68.0% | 79.7% | -11.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.23 | 68.0% | 79.7% | -11.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.58 | 78.4% | 71.8% | +6.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.25 | 1.45 | 78.4% | 71.8% | +6.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +1.50 | 1.37 | 78.4% | 71.8% | +6.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.60 | 48.5% | 53.1% | -4.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.85 | 48.5% | 53.1% | -4.6 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 2.09 | 48.5% | 53.1% | -4.6 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.53 | 48.5% | 53.1% | -4.6 | research too pessimistic | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 3.45 | 63.8% | 46.9% | +16.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.51 | 62.5% | 46.9% | +15.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.09 | 62.5% | 46.9% | +15.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 1.83 | 62.5% | 46.9% | +15.6 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.25 | 2.91 | 29.5% | 28.2% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.29 | 29.5% | 28.2% | +1.2 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.02 | 42.2% | 20.3% | +21.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 4.60 | 42.2% | 20.3% | +21.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Genoa -0.25 | 1.97 | 51.7% | 41.3% |
| Udinese +0.25 | 1.93 | 59.6% | 58.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.93 | 59.6% | 58.7% | +0.9 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.97 | 51.7% | 41.3% | +10.4 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Torino -0.50 | 2.02 | 52.8% | 48.2% |
| Cagliari +0.50 | 1.89 | 58.6% | 51.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.89 | 58.6% | 51.8% | +6.8 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.02 | 52.8% | 48.2% | +4.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
