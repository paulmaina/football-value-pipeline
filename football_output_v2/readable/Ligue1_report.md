# Ligue 1 — football model report

Fixtures in this report: **9**.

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

## 2027-01-02 — AS Monaco vs Nice

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AS Monaco -1.50 | 3.73 | 43.3% | 25.7% |
| AS Monaco -1.25 | 3.31 | 43.3% | 25.7% |
| AS Monaco -1.00 | 2.91 | 61.7% | 48.5% |
| AS Monaco -0.75 | 2.32 | 61.7% | 48.5% |
| AS Monaco -0.50 | 2.01 | 61.7% | 48.5% |
| AS Monaco -0.25 | 1.73 | 61.7% | 48.5% |
| AS Monaco +0.00 | 1.47 | 79.3% | 75.6% |
| AS Monaco +0.25 | 1.36 | 77.9% | 75.6% |
| AS Monaco +0.50 | 1.29 | 77.9% | 75.6% |
| Nice -0.50 | 3.84 | 30.2% | 24.4% |
| Nice -0.25 | 3.35 | 30.2% | 24.4% |
| Nice +0.00 | 2.86 | 50.7% | 51.5% |
| Nice +0.25 | 2.21 | 50.0% | 51.5% |
| Nice +0.50 | 1.90 | 50.0% | 51.5% |
| Nice +0.75 | 1.68 | 50.0% | 51.5% |
| Nice +1.00 | 1.45 | 67.0% | 74.3% |
| Nice +1.25 | 1.36 | 67.0% | 74.3% |
| Nice +1.50 | 1.30 | 67.0% | 74.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.47
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.47 (safe, fair price)
- **Master shortlist:** yes: rank 14 (safe), Asian Handicap Home +0.00 @ 1.47

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.47 | 79.3% | 75.6% | +3.8 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.36 | 77.9% | 75.6% | +2.3 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.29 | 77.9% | 75.6% | +2.3 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.45 | 67.0% | 74.3% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.36 | 67.0% | 74.3% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.30 | 67.0% | 74.3% | -7.3 | research too pessimistic | in between, below fair price | none | eligible |
| Asian Handicap Away +0.00 | 2.86 | 50.7% | 51.5% | -0.7 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.21 | 50.0% | 51.5% | -1.5 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 1.90 | 50.0% | 51.5% | -1.5 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.68 | 50.0% | 51.5% | -1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.73 | 61.7% | 48.5% | +13.1 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.01 | 61.7% | 48.5% | +13.1 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.32 | 61.7% | 48.5% | +13.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 2.91 | 61.7% | 48.5% | +13.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 3.31 | 43.3% | 25.7% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.73 | 43.3% | 25.7% | +17.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 3.35 | 30.2% | 24.4% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.84 | 30.2% | 24.4% | +5.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 14, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Brest vs Marseille

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Brest -0.75 | 3.61 | 43.3% | 32.6% |
| Brest -0.50 | 2.92 | 43.3% | 32.6% |
| Brest -0.25 | 2.55 | 43.3% | 32.6% |
| Brest +0.00 | 2.17 | 63.0% | 59.5% |
| Brest +0.25 | 1.84 | 61.7% | 59.5% |
| Brest +0.50 | 1.64 | 61.7% | 59.5% |
| Brest +0.75 | 1.47 | 61.7% | 59.5% |
| Brest +1.00 | 1.31 | 76.7% | 79.6% |
| Brest +1.25 | 1.26 | 76.7% | 79.6% |
| Marseille -1.25 | 4.13 | 31.7% | 20.4% |
| Marseille -1.00 | 3.68 | 49.4% | 40.5% |
| Marseille -0.75 | 2.83 | 49.4% | 40.5% |
| Marseille -0.50 | 2.38 | 49.4% | 40.5% |
| Marseille -0.25 | 2.08 | 49.4% | 40.5% |
| Marseille +0.00 | 1.76 | 68.4% | 67.4% |
| Marseille +0.25 | 1.56 | 67.1% | 67.4% |
| Marseille +0.50 | 1.44 | 67.1% | 67.4% |
| Marseille +0.75 | 1.32 | 67.1% | 67.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.31
- **Cagey tier:** yes: Asian Handicap Home +1.00 @ 1.31 (safe, fair price)
- **Master shortlist:** yes: rank 8 (safe), Asian Handicap Home +1.00 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.31 | 76.7% | 79.6% | -2.9 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.26 | 76.7% | 79.6% | -2.9 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Away +0.00 | 1.76 | 68.4% | 67.4% | +1.1 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.56 | 67.1% | 67.4% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.44 | 67.1% | 67.4% | -0.3 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.32 | 67.1% | 67.4% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.17 | 63.0% | 59.5% | +3.4 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 1.84 | 61.7% | 59.5% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.64 | 61.7% | 59.5% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home +0.75 | 1.47 | 61.7% | 59.5% | +2.2 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away -0.25 | 2.08 | 49.4% | 40.5% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.38 | 49.4% | 40.5% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.83 | 49.4% | 40.5% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.68 | 49.4% | 40.5% | +8.9 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.55 | 43.3% | 32.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.92 | 43.3% | 32.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 3.61 | 43.3% | 32.6% | +10.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 4.13 | 31.7% | 20.4% | +11.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 8, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Lorient vs Auxerre

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Lorient -1.75 | 3.81 | 43.8% | 29.3% |
| Lorient -1.50 | 3.03 | 43.8% | 29.3% |
| Lorient -1.25 | 2.66 | 43.8% | 29.3% |
| Lorient -1.00 | 2.27 | 62.3% | 57.4% |
| Lorient -0.75 | 1.91 | 62.3% | 57.4% |
| Lorient -0.50 | 1.69 | 62.3% | 57.4% |
| Lorient -0.25 | 1.48 | 62.3% | 57.4% |
| Lorient +0.00 | 1.27 | 80.0% | 82.8% |
| Lorient +0.25 | 1.22 | 78.5% | 82.8% |
| Auxerre -0.25 | 4.72 | 29.3% | 17.2% |
| Auxerre +0.00 | 4.07 | 50.1% | 42.6% |
| Auxerre +0.25 | 2.81 | 49.3% | 42.6% |
| Auxerre +0.50 | 2.27 | 49.3% | 42.6% |
| Auxerre +0.75 | 2.00 | 49.3% | 42.6% |
| Auxerre +1.00 | 1.69 | 66.6% | 70.7% |
| Auxerre +1.25 | 1.52 | 66.6% | 70.7% |
| Auxerre +1.50 | 1.41 | 66.6% | 70.7% |
| Auxerre +1.75 | 1.29 | 66.6% | 70.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.00 @ 1.27
- **Cagey tier:** yes: Asian Handicap Home +0.00 @ 1.27 (safe, fair price)
- **Master shortlist:** yes: rank 3 (safe), Asian Handicap Home +0.00 @ 1.27

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.00 | 1.27 | 80.0% | 82.8% | -2.8 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home +0.25 | 1.22 | 78.5% | 82.8% | -4.3 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.00 | 1.69 | 66.6% | 70.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.52 | 66.6% | 70.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.41 | 66.6% | 70.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.29 | 66.6% | 70.7% | -4.1 | research too pessimistic | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.48 | 62.3% | 57.4% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 1.69 | 62.3% | 57.4% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -0.75 | 1.91 | 62.3% | 57.4% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home -1.00 | 2.27 | 62.3% | 57.4% | +4.8 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 4.07 | 50.1% | 42.6% | +7.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 2.81 | 49.3% | 42.6% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.27 | 49.3% | 42.6% | +6.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.00 | 49.3% | 42.6% | +6.8 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -1.75 | 3.81 | 43.8% | 29.3% | +14.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 2.66 | 43.8% | 29.3% | +14.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 3.03 | 43.8% | 29.3% | +14.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 4.72 | 29.3% | 17.2% | +12.1 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 3, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Auxerre +1.25 at 1.52 (Pinnacle): cagey no-loss **70.7%**, research no-loss 66.6%, cagey expected value +0.4%.


---

## 2027-01-02 — Toulouse vs Angers

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Toulouse -2.00 | 3.65 | 48.2% | 39.0% |
| Toulouse -1.75 | 2.80 | 48.2% | 39.0% |
| Toulouse -1.50 | 2.37 | 48.2% | 39.0% |
| Toulouse -1.25 | 2.09 | 48.2% | 39.0% |
| Toulouse -1.00 | 1.82 | 67.4% | 65.0% |
| Toulouse -0.75 | 1.62 | 67.4% | 65.0% |
| Toulouse -0.50 | 1.50 | 67.4% | 65.0% |
| Toulouse -0.25 | 1.34 | 67.4% | 65.0% |
| Toulouse +0.00 | 1.19 | 85.1% | 85.6% |
| Angers +0.00 | 5.07 | 44.5% | 35.0% |
| Angers +0.25 | 3.43 | 44.0% | 35.0% |
| Angers +0.50 | 2.74 | 44.0% | 35.0% |
| Angers +0.75 | 2.41 | 44.0% | 35.0% |
| Angers +1.00 | 2.11 | 62.7% | 61.0% |
| Angers +1.25 | 1.81 | 62.7% | 61.0% |
| Angers +1.50 | 1.64 | 62.7% | 61.0% |
| Angers +1.75 | 1.47 | 62.7% | 61.0% |
| Angers +2.00 | 1.31 | 77.7% | 79.8% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +2.00 @ 1.31
- **Cagey tier:** yes: Asian Handicap Away +2.00 @ 1.31 (safe, fair price)
- **Master shortlist:** yes: rank 10 (safe), Asian Handicap Away +2.00 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.00 | 1.19 | 85.1% | 85.6% | -0.5 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| **best** Asian Handicap Away +2.00 | 1.31 | 77.7% | 79.8% | -2.0 | both agree (gap within ±4 points) | safe, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.34 | 67.4% | 65.0% | +2.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -0.50 | 1.50 | 67.4% | 65.0% | +2.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 1.62 | 67.4% | 65.0% | +2.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home -1.00 | 1.82 | 67.4% | 65.0% | +2.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +1.00 | 2.11 | 62.7% | 61.0% | +1.8 | both agree (gap within ±4 points) | in between, fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +1.25 | 1.81 | 62.7% | 61.0% | +1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.50 | 1.64 | 62.7% | 61.0% | +1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +1.75 | 1.47 | 62.7% | 61.0% | +1.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -1.25 | 2.09 | 48.2% | 39.0% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.50 | 2.37 | 48.2% | 39.0% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.75 | 2.80 | 48.2% | 39.0% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -2.00 | 3.65 | 48.2% | 39.0% | +9.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.00 | 5.07 | 44.5% | 35.0% | +9.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 3.43 | 44.0% | 35.0% | +9.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.50 | 2.74 | 44.0% | 35.0% | +9.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.75 | 2.41 | 44.0% | 35.0% | +9.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 10, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Angers +1.50 at 1.64 (Pinnacle): cagey no-loss **61.0%**, research no-loss 62.7%, cagey expected value +0.0%.


---

## 2027-01-02 — Troyes vs Rennes

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Troyes -0.50 | 3.57 | 39.2% | 26.5% |
| Troyes -0.25 | 3.15 | 39.2% | 26.5% |
| Troyes +0.00 | 2.74 | 58.1% | 51.1% |
| Troyes +0.25 | 2.20 | 57.0% | 51.1% |
| Troyes +0.50 | 1.92 | 57.0% | 51.1% |
| Troyes +0.75 | 1.70 | 57.0% | 51.1% |
| Troyes +1.00 | 1.49 | 72.2% | 72.6% |
| Troyes +1.25 | 1.39 | 72.2% | 72.6% |
| Troyes +1.50 | 1.33 | 72.2% | 72.6% |
| Rennes -1.50 | 3.50 | 37.2% | 27.4% |
| Rennes -1.25 | 3.13 | 37.2% | 27.4% |
| Rennes -1.00 | 2.77 | 54.4% | 48.9% |
| Rennes -0.75 | 2.27 | 54.4% | 48.9% |
| Rennes -0.50 | 1.99 | 54.4% | 48.9% |
| Rennes -0.25 | 1.74 | 54.4% | 48.9% |
| Rennes +0.00 | 1.50 | 72.0% | 73.5% |
| Rennes +0.25 | 1.39 | 70.6% | 73.5% |
| Rennes +0.50 | 1.32 | 70.6% | 73.5% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.49
- **Cagey tier:** yes: Asian Handicap Away +0.00 @ 1.50 (in between, below fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +0.00 | 1.50 | 72.0% | 73.5% | -1.5 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| **best** Asian Handicap Away +0.25 | 1.39 | 70.6% | 73.5% | -3.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.32 | 70.6% | 73.5% | -3.0 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +1.00 | 1.49 | 72.2% | 72.6% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +1.25 | 1.39 | 72.2% | 72.6% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +1.50 | 1.33 | 72.2% | 72.6% | -0.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.50 | 1.92 | 57.0% | 51.1% | +5.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.70 | 57.0% | 51.1% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Home +0.00 | 2.74 | 58.1% | 51.1% | +7.0 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.20 | 57.0% | 51.1% | +5.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 1.74 | 54.4% | 48.9% | +5.6 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 1.99 | 54.4% | 48.9% | +5.6 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.75 | 2.27 | 54.4% | 48.9% | +5.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 2.77 | 54.4% | 48.9% | +5.6 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.13 | 37.2% | 27.4% | +9.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 3.50 | 37.2% | 27.4% | +9.8 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 3.15 | 39.2% | 26.5% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.57 | 39.2% | 26.5% | +12.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-03 — Le Mans vs Lyon

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Le Mans +0.50 | 1.89 | 57.8% | 51.7% |
| Lyon -0.50 | 2.01 | 53.6% | 48.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +0.50 | 1.89 | 57.8% | 51.7% | +6.1 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.01 | 53.6% | 48.3% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Lille vs Strasbourg

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Lille -0.50 | 1.90 | 50.0% | 51.3% |
| Strasbourg +0.50 | 2.01 | 61.2% | 48.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home -0.50 | 1.90 | 50.0% | 51.3% | -1.4 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 2.01 | 61.2% | 48.7% | +12.5 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (fill step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Paris FC vs Le Havre

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Paris FC -1.50 | 2.01 | 49.8% | 47.7% |
| Le Havre +1.50 | 1.89 | 61.4% | 52.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.50 | 1.89 | 61.4% | 52.3% | +9.0 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -1.50 | 2.01 | 49.8% | 47.7% | +2.1 | both agree (gap within ±4 points) | risky, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — RC Lens vs Paris Saint-Germain

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| RC Lens +1.00 | 1.95 | 72.2% | 61.4% |
| Paris Saint-Germain -1.00 | 1.95 | 55.0% | 61.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.00 | 1.95 | 72.2% | 61.4% | +10.8 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.00 | 1.95 | 55.0% | 61.2% | -6.2 | research too pessimistic | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
