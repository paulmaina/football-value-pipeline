# Eredivisie — football model report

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

## 2026-12-19 — Excelsior vs AZ Alkmaar

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Excelsior -0.25 | 3.64 | 25.6% | 22.7% |
| Excelsior +0.00 | 3.18 | 44.9% | 45.9% |
| Excelsior +0.25 | 2.47 | 44.4% | 45.9% |
| Excelsior +0.50 | 2.10 | 44.4% | 45.9% |
| Excelsior +0.75 | 1.87 | 44.4% | 45.9% |
| Excelsior +1.00 | 1.63 | 61.3% | 69.1% |
| Excelsior +1.25 | 1.50 | 61.3% | 69.1% |
| Excelsior +1.50 | 1.40 | 61.3% | 69.1% |
| Excelsior +1.75 | 1.29 | 61.3% | 69.1% |
| AZ Alkmaar -1.75 | 3.75 | 49.8% | 30.9% |
| AZ Alkmaar -1.50 | 3.04 | 49.8% | 30.9% |
| AZ Alkmaar -1.25 | 2.72 | 49.8% | 30.9% |
| AZ Alkmaar -1.00 | 2.38 | 67.0% | 54.1% |
| AZ Alkmaar -0.75 | 2.02 | 67.0% | 54.1% |
| AZ Alkmaar -0.50 | 1.79 | 67.0% | 54.1% |
| AZ Alkmaar -0.25 | 1.58 | 67.0% | 54.1% |
| AZ Alkmaar +0.00 | 1.38 | 82.8% | 77.3% |
| AZ Alkmaar +0.25 | 1.31 | 81.4% | 77.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +0.00 @ 1.38
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.38 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +0.00 | 1.38 | 82.8% | 77.3% | +5.5 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Away +0.25 | 1.31 | 81.4% | 77.3% | +4.1 | research too optimistic | safe, below fair price | research too optimistic | eligible |
| Asian Handicap Home +1.50 | 1.40 | 61.3% | 69.1% | -7.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +1.75 | 1.29 | 61.3% | 69.1% | -7.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.63 | 61.3% | 69.1% | -7.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.50 | 61.3% | 69.1% | -7.8 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away -0.25 | 1.58 | 67.0% | 54.1% | +12.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.79 | 67.0% | 54.1% | +12.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.75 | 2.02 | 67.0% | 54.1% | +12.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 2.38 | 67.0% | 54.1% | +12.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 2.10 | 44.4% | 45.9% | -1.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.75 | 1.87 | 44.4% | 45.9% | -1.5 | both agree (gap within ±4 points) | risky, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 3.18 | 44.9% | 45.9% | -0.9 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.47 | 44.4% | 45.9% | -1.5 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 2.72 | 49.8% | 30.9% | +18.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 3.04 | 49.8% | 30.9% | +18.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.75 | 3.75 | 49.8% | 30.9% | +18.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.64 | 25.6% | 22.7% | +2.9 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — FC Utrecht vs Heerenveen

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| FC Utrecht -0.75 | 3.72 | 43.8% | 31.4% |
| FC Utrecht -0.50 | 3.01 | 43.8% | 31.4% |
| FC Utrecht -0.25 | 2.66 | 43.8% | 31.4% |
| FC Utrecht +0.00 | 2.30 | 63.4% | 56.4% |
| FC Utrecht +0.25 | 1.94 | 62.1% | 56.4% |
| FC Utrecht +0.50 | 1.72 | 62.1% | 56.4% |
| FC Utrecht +0.75 | 1.55 | 62.1% | 56.4% |
| FC Utrecht +1.00 | 1.38 | 77.1% | 75.6% |
| FC Utrecht +1.25 | 1.32 | 77.1% | 75.6% |
| Heerenveen -1.25 | 3.53 | 31.2% | 24.4% |
| Heerenveen -1.00 | 3.16 | 48.9% | 43.6% |
| Heerenveen -0.75 | 2.55 | 48.9% | 43.6% |
| Heerenveen -0.50 | 2.21 | 48.9% | 43.6% |
| Heerenveen -0.25 | 1.94 | 48.9% | 43.6% |
| Heerenveen +0.00 | 1.67 | 68.0% | 68.6% |
| Heerenveen +0.25 | 1.51 | 66.7% | 68.6% |
| Heerenveen +0.50 | 1.41 | 66.7% | 68.6% |
| Heerenveen +0.75 | 1.30 | 66.7% | 68.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.38
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.38 (safe, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.38 | 77.1% | 75.6% | +1.5 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.32 | 77.1% | 75.6% | +1.5 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.67 | 68.0% | 68.6% | -0.6 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.51 | 66.7% | 68.6% | -2.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.41 | 66.7% | 68.6% | -2.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.30 | 66.7% | 68.6% | -2.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.72 | 62.1% | 56.4% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.55 | 62.1% | 56.4% | +5.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 2.30 | 63.4% | 56.4% | +7.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.94 | 62.1% | 56.4% | +5.8 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.94 | 48.9% | 43.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.21 | 48.9% | 43.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.55 | 48.9% | 43.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.16 | 48.9% | 43.6% | +5.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.72 | 43.8% | 31.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.66 | 43.8% | 31.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.01 | 43.8% | 31.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.53 | 31.2% | 24.4% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-19 — Fortuna Sittard vs Sparta Rotterdam

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Fortuna Sittard -1.00 | 4.38 | 45.5% | 36.1% |
| Fortuna Sittard -0.75 | 3.21 | 45.5% | 36.1% |
| Fortuna Sittard -0.50 | 2.65 | 45.5% | 36.1% |
| Fortuna Sittard -0.25 | 2.31 | 45.5% | 36.1% |
| Fortuna Sittard +0.00 | 1.98 | 65.5% | 62.6% |
| Fortuna Sittard +0.25 | 1.70 | 64.2% | 62.6% |
| Fortuna Sittard +0.50 | 1.55 | 64.2% | 62.6% |
| Fortuna Sittard +0.75 | 1.40 | 64.2% | 62.6% |
| Fortuna Sittard +1.00 | 1.26 | 78.9% | 81.6% |
| Sparta Rotterdam -1.00 | 4.06 | 46.6% | 37.4% |
| Sparta Rotterdam -0.75 | 3.06 | 46.6% | 37.4% |
| Sparta Rotterdam -0.50 | 2.56 | 46.6% | 37.4% |
| Sparta Rotterdam -0.25 | 2.23 | 46.6% | 37.4% |
| Sparta Rotterdam +0.00 | 1.91 | 66.5% | 63.9% |
| Sparta Rotterdam +0.25 | 1.66 | 65.1% | 63.9% |
| Sparta Rotterdam +0.50 | 1.52 | 65.1% | 63.9% |
| Sparta Rotterdam +0.75 | 1.37 | 65.1% | 63.9% |
| Sparta Rotterdam +1.00 | 1.23 | 79.7% | 82.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.00 @ 1.23
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.23 (safe, below fair price)
- **Master shortlist:** yes: rank 12 (safe), Asian Handicap Away +1.00 @ 1.23

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.23 | 79.7% | 82.5% | -2.9 | both agree (gap within ±4 points) | safe, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.26 | 78.9% | 81.6% | -2.7 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.91 | 66.5% | 63.9% | +2.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.66 | 65.1% | 63.9% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.52 | 65.1% | 63.9% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.37 | 65.1% | 63.9% | +1.2 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.98 | 65.5% | 62.6% | +2.8 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.70 | 64.2% | 62.6% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.55 | 64.2% | 62.6% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.40 | 64.2% | 62.6% | +1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.23 | 46.6% | 37.4% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.56 | 46.6% | 37.4% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.06 | 46.6% | 37.4% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 4.06 | 46.6% | 37.4% | +9.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.31 | 45.5% | 36.1% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.65 | 45.5% | 36.1% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.21 | 45.5% | 36.1% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 4.38 | 45.5% | 36.1% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 12, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2026-12-20 — Feyenoord vs FC Twente Enschede

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Feyenoord -0.25 | 1.92 | 48.5% | 44.3% |
| FC Twente Enschede +0.25 | 1.93 | 62.5% | 55.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.25 | 1.93 | 62.5% | 55.7% | +6.8 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -0.25 | 1.92 | 48.5% | 44.3% | +4.2 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — Go Ahead Eagles vs Ajax

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Go Ahead Eagles +1.00 | 1.86 | 74.0% | 61.2% |
| Ajax -1.00 | 1.99 | 52.6% | 59.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.00 | 1.86 | 74.0% | 61.2% | +12.8 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.00 | 1.99 | 52.6% | 59.9% | -7.3 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — NEC Nijmegen vs ADO Den Haag

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| NEC Nijmegen -1.25 | 1.95 | 49.3% | 44.4% |
| ADO Den Haag +1.25 | 1.90 | 61.8% | 55.6% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.25 | 1.90 | 61.8% | 55.6% | +6.2 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.25 | 1.95 | 49.3% | 44.4% | +4.9 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — PSV vs FC Zwolle

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| PSV -2.50 | 1.92 | 47.0% | 49.6% |
| FC Zwolle +2.50 | 1.92 | 63.9% | 50.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.50 | 1.92 | 63.9% | 50.4% | +13.4 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.50 | 1.92 | 47.0% | 49.6% | -2.6 | both agree (gap within ±4 points) | risky, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2026-12-20 — SC Cambuur vs Groningen

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| SC Cambuur +0.00 | 1.98 | 62.3% | 61.6% |
| Groningen +0.00 | 1.88 | 66.9% | 63.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.88 | 66.9% | 63.8% | +3.1 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.00 | 1.98 | 62.3% | 61.6% | +0.7 | both agree (gap within ±4 points) | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
