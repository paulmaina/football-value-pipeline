# Serie A — football model report

Fixtures in this report: **10**.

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

## 2026-12-18 — Frosinone vs Lazio

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Frosinone -0.75 | 3.94 | 46.5% | 29.6% |
| Frosinone -0.50 | 3.19 | 46.5% | 29.6% |
| Frosinone -0.25 | 2.84 | 46.5% | 29.6% |
| Frosinone +0.00 | 2.45 | 64.2% | 54.0% |
| Frosinone +0.25 | 2.05 | 62.9% | 54.0% |
| Frosinone +0.50 | 1.80 | 62.9% | 54.0% |
| Frosinone +0.75 | 1.62 | 62.9% | 54.0% |
| Frosinone +1.00 | 1.44 | 76.5% | 71.7% |
| Frosinone +1.25 | 1.37 | 76.5% | 71.7% |
| Lazio -1.25 | 3.25 | 31.8% | 28.3% |
| Lazio -1.00 | 2.91 | 48.1% | 46.0% |
| Lazio -0.75 | 2.41 | 48.1% | 46.0% |
| Lazio -0.50 | 2.10 | 48.1% | 46.0% |
| Lazio -0.25 | 1.87 | 48.1% | 46.0% |
| Lazio +0.00 | 1.60 | 65.6% | 70.4% |
| Lazio +0.25 | 1.47 | 64.3% | 70.4% |
| Lazio +0.50 | 1.38 | 64.3% | 70.4% |
| Lazio +0.75 | 1.28 | 64.3% | 70.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.44
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.44 (in between, below fair price)
- **Master shortlist:** yes: rank 6 (fill), Asian Handicap Home +1.00 @ 1.44

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.44 | 76.5% | 71.7% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.25 | 1.37 | 76.5% | 71.7% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 1.60 | 65.6% | 70.4% | -4.8 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.47 | 64.3% | 70.4% | -6.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.38 | 64.3% | 70.4% | -6.1 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.28 | 64.3% | 70.4% | -6.1 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.45 | 64.2% | 54.0% | +10.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.05 | 62.9% | 54.0% | +8.8 | research too optimistic | in between, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 1.80 | 62.9% | 54.0% | +8.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.62 | 62.9% | 54.0% | +8.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.87 | 48.1% | 46.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | eligible |
| Asian Handicap Away -0.50 | 2.10 | 48.1% | 46.0% | +2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.41 | 48.1% | 46.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 2.91 | 48.1% | 46.0% | +2.1 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.84 | 46.5% | 29.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.19 | 46.5% | 29.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.94 | 46.5% | 29.6% | +16.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.25 | 31.8% | 28.3% | +3.6 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 6, fill). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Lazio -1.25 at 3.25 (Pinnacle): cagey no-loss **28.3%**, research no-loss 31.8%, cagey expected value +0.7%.


---

## 2026-12-18 — Lecce vs Internazionale

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Lecce +0.50 | 3.77 | 42.3% | 24.7% |
| Lecce +0.75 | 3.37 | 42.3% | 24.7% |
| Lecce +1.00 | 2.98 | 59.6% | 48.0% |
| Lecce +1.25 | 2.38 | 59.6% | 48.0% |
| Lecce +1.50 | 2.07 | 59.6% | 48.0% |
| Lecce +1.75 | 1.83 | 59.6% | 48.0% |
| Lecce +2.00 | 1.61 | 74.1% | 69.4% |
| Lecce +2.25 | 1.49 | 74.1% | 69.4% |
| Lecce +2.50 | 1.40 | 74.1% | 69.4% |
| Internazionale -2.50 | 3.08 | 34.8% | 30.6% |
| Internazionale -2.25 | 2.75 | 34.8% | 30.6% |
| Internazionale -2.00 | 2.44 | 51.7% | 52.0% |
| Internazionale -1.75 | 2.06 | 51.7% | 52.0% |
| Internazionale -1.50 | 1.85 | 51.7% | 52.0% |
| Internazionale -1.25 | 1.64 | 51.7% | 52.0% |
| Internazionale -1.00 | 1.43 | 68.9% | 75.3% |
| Internazionale -0.75 | 1.35 | 68.9% | 75.3% |
| Internazionale -0.50 | 1.30 | 68.9% | 75.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +2.00 @ 1.61
- **Cagey tier:** yes: Asian Handicap Away -1.00 @ 1.43 (safe, below fair price)
- **Master shortlist:** yes: rank 5 (safe), Asian Handicap Away -1.00 @ 1.43

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.50 | 1.30 | 68.9% | 75.3% | -6.4 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away -0.75 | 1.35 | 68.9% | 75.3% | -6.4 | research too pessimistic | safe, fair price | none | eligible |
| **best** Asian Handicap Away -1.00 | 1.43 | 68.9% | 75.3% | -6.4 | research too pessimistic | safe, below fair price | none | eligible |
| Asian Handicap Home +2.00 | 1.61 | 74.1% | 69.4% | +4.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.25 | 1.49 | 74.1% | 69.4% | +4.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +2.50 | 1.40 | 74.1% | 69.4% | +4.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -1.25 | 1.64 | 51.7% | 52.0% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -1.50 | 1.85 | 51.7% | 52.0% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -1.75 | 2.06 | 51.7% | 52.0% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.00 | 2.44 | 51.7% | 52.0% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.50 | 2.07 | 59.6% | 48.0% | +11.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.75 | 1.83 | 59.6% | 48.0% | +11.6 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home +1.00 | 2.98 | 59.6% | 48.0% | +11.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +1.25 | 2.38 | 59.6% | 48.0% | +11.6 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.25 | 2.75 | 34.8% | 30.6% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -2.50 | 3.08 | 34.8% | 30.6% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 3.77 | 42.3% | 24.7% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 3.37 | 42.3% | 24.7% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 5, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — AC Milan vs Como

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AC Milan +0.00 | 1.92 | 69.1% | 64.6% |
| Como +0.00 | 1.98 | 64.3% | 63.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.92 | 69.1% | 64.6% | +4.5 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away +0.00 | 1.98 | 64.3% | 63.4% | +0.9 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — AS Roma vs Juventus

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AS Roma -0.50 | 1.96 | 54.9% | 49.6% |
| Juventus +0.50 | 1.94 | 56.6% | 50.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.94 | 56.6% | 50.4% | +6.2 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 1.96 | 54.9% | 49.6% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-19 — Sassuolo vs Parma

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Sassuolo -0.50 | 1.93 | 48.7% | 50.7% |
| Parma +0.50 | 1.98 | 62.3% | 49.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -0.50 | 1.93 | 48.7% | 50.7% | -2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.98 | 62.3% | 49.3% | +13.0 | research too optimistic | risky, fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Atalanta BC vs Napoli

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Atalanta BC +0.00 | 1.96 | 66.8% | 62.2% |
| Napoli +0.00 | 1.94 | 65.0% | 62.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.94 | 65.0% | 62.6% | +2.4 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.00 | 1.96 | 66.8% | 62.2% | +4.6 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Fiorentina -0.25 | 1.97 | 46.3% | 42.2% |
| Bologna +0.25 | 1.93 | 64.4% | 57.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.25 | 1.93 | 64.4% | 57.8% | +6.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.25 | 1.97 | 46.3% | 42.2% | +4.1 | research too optimistic | risky, below fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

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
| Genoa -0.25 | 1.99 | 51.9% | 41.0% |
| Udinese +0.25 | 1.92 | 59.4% | 59.0% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.92 | 59.4% | 59.0% | +0.5 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.99 | 51.9% | 41.0% | +10.8 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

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
| Torino -0.50 | 2.08 | 52.9% | 46.8% |
| Cagliari +0.50 | 1.84 | 58.4% | 53.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.50 | 1.84 | 58.4% | 53.2% | +5.2 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.50 | 2.08 | 52.9% | 46.8% | +6.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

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
| Venezia -0.25 | 2.00 | 55.0% | 41.7% |
| Monza +0.25 | 1.90 | 56.5% | 58.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.25 | 1.90 | 56.5% | 58.3% | -1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 2.00 | 55.0% | 41.7% | +13.3 | research too optimistic | risky, below fair price | research too optimistic | eligible |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
