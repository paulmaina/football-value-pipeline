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

## 2027-01-02 — AS Roma vs Frosinone

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| AS Roma -1.25 | 1.86 | 50.7% | 47.8% |
| Frosinone +1.25 | 2.02 | 60.5% | 52.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +1.25 | 2.02 | 60.5% | 52.2% | +8.3 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 1.86 | 50.7% | 47.8% | +2.9 | both agree (gap within ±4 points) | risky, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-02 — Cagliari vs Genoa

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Cagliari -1.00 | 5.13 | 47.0% | 34.5% |
| Cagliari -0.75 | 3.47 | 47.0% | 34.5% |
| Cagliari -0.50 | 2.76 | 47.0% | 34.5% |
| Cagliari -0.25 | 2.33 | 47.0% | 34.5% |
| Cagliari +0.00 | 1.91 | 70.9% | 67.0% |
| Cagliari +0.25 | 1.61 | 69.5% | 67.0% |
| Cagliari +0.50 | 1.46 | 69.5% | 67.0% |
| Cagliari +0.75 | 1.31 | 69.5% | 67.0% |
| Cagliari +1.00 | 1.17 | 84.9% | 87.6% |
| Genoa -1.00 | 5.55 | 40.4% | 33.0% |
| Genoa -0.75 | 3.67 | 40.4% | 33.0% |
| Genoa -0.50 | 2.90 | 40.4% | 33.0% |
| Genoa -0.25 | 2.44 | 40.4% | 33.0% |
| Genoa +0.00 | 2.00 | 65.2% | 65.5% |
| Genoa +0.25 | 1.66 | 63.9% | 65.5% |
| Genoa +0.50 | 1.49 | 63.9% | 65.5% |
| Genoa +0.75 | 1.34 | 63.9% | 65.5% |
| Genoa +1.00 | 1.19 | 80.9% | 86.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +0.50 @ 1.46
- **Cagey tier:** yes: Asian Handicap Home +0.75 @ 1.31 (in between, fair price)
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Home +1.00 | 1.17 | 84.9% | 87.6% | -2.7 | both agree (gap within ±4 points) | safe, fair price | both agree | eligible |
| Asian Handicap Away +1.00 | 1.19 | 80.9% | 86.7% | -5.8 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.91 | 70.9% | 67.0% | +3.9 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.25 | 1.61 | 69.5% | 67.0% | +2.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.46 | 69.5% | 67.0% | +2.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.75 | 1.31 | 69.5% | 67.0% | +2.5 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 2.00 | 65.2% | 65.5% | -0.3 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.66 | 63.9% | 65.5% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.49 | 63.9% | 65.5% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.34 | 63.9% | 65.5% | -1.6 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.75 | 3.47 | 47.0% | 34.5% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 5.13 | 47.0% | 34.5% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.33 | 47.0% | 34.5% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 2.76 | 47.0% | 34.5% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.44 | 40.4% | 33.0% | +7.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 2.90 | 40.4% | 33.0% | +7.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 3.67 | 40.4% | 33.0% | +7.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 5.55 | 40.4% | 33.0% | +7.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: the master's rule over every Pinnacle offer of this match, nominated or not (safe step); not on the master. Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Fiorentina vs Lazio

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Fiorentina -0.50 | 3.28 | 42.5% | 28.8% |
| Fiorentina -0.25 | 2.89 | 42.5% | 28.8% |
| Fiorentina +0.00 | 2.51 | 61.9% | 53.8% |
| Fiorentina +0.25 | 2.06 | 60.7% | 53.8% |
| Fiorentina +0.50 | 1.82 | 60.7% | 53.8% |
| Fiorentina +0.75 | 1.61 | 60.7% | 53.8% |
| Fiorentina +1.00 | 1.41 | 75.7% | 75.1% |
| Fiorentina +1.25 | 1.34 | 75.7% | 75.1% |
| Fiorentina +1.50 | 1.28 | 75.7% | 75.1% |
| Lazio -1.50 | 3.88 | 32.9% | 24.9% |
| Lazio -1.25 | 3.47 | 32.9% | 24.9% |
| Lazio -1.00 | 3.08 | 50.5% | 46.2% |
| Lazio -0.75 | 2.44 | 50.5% | 46.2% |
| Lazio -0.50 | 2.10 | 50.5% | 46.2% |
| Lazio -0.25 | 1.84 | 50.5% | 46.2% |
| Lazio +0.00 | 1.58 | 69.1% | 71.2% |
| Lazio +0.25 | 1.45 | 67.7% | 71.2% |
| Lazio +0.50 | 1.37 | 67.7% | 71.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Home +1.00 @ 1.41
- **Cagey tier:** yes: Asian Handicap Home +1.50 @ 1.28 (safe, below fair price)
- **Master shortlist:** yes: rank 13 (safe), Asian Handicap Home +1.00 @ 1.41

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.50 | 1.28 | 75.7% | 75.1% | +0.6 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| **best** Asian Handicap Home +1.00 | 1.41 | 75.7% | 75.1% | +0.6 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Home +1.25 | 1.34 | 75.7% | 75.1% | +0.6 | both agree (gap within ±4 points) | safe, below fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 1.58 | 69.1% | 71.2% | -2.0 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.25 | 1.45 | 67.7% | 71.2% | -3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.37 | 67.7% | 71.2% | -3.4 | both agree (gap within ±4 points) | in between, below fair price | none | eligible |
| Asian Handicap Home +0.00 | 2.51 | 61.9% | 53.8% | +8.1 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.25 | 2.06 | 60.7% | 53.8% | +6.9 | research too optimistic | in between, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home +0.50 | 1.82 | 60.7% | 53.8% | +6.9 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.75 | 1.61 | 60.7% | 53.8% | +6.9 | research too optimistic | in between, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.25 | 1.84 | 50.5% | 46.2% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | eligible |
| Asian Handicap Away -0.50 | 2.10 | 50.5% | 46.2% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 2.44 | 50.5% | 46.2% | +4.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.00 | 3.08 | 50.5% | 46.2% | +4.3 | research too optimistic | risky, fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.25 | 2.89 | 42.5% | 28.8% | +13.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.50 | 3.28 | 42.5% | 28.8% | +13.7 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.25 | 3.47 | 32.9% | 24.9% | +8.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -1.50 | 3.88 | 32.9% | 24.9% | +8.0 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 13, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-02 — Monza vs AC Milan

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Monza +0.50 | 2.05 | 52.6% | 47.3% |
| AC Milan -0.50 | 1.83 | 59.0% | 52.7% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away -0.50 | 1.83 | 59.0% | 52.7% | +6.3 | research too optimistic | in between, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home +0.50 | 2.05 | 52.6% | 47.3% | +5.3 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-02 — Torino vs Venezia

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Torino -1.25 | 4.11 | 32.9% | 19.7% |
| Torino -1.00 | 3.63 | 54.2% | 42.0% |
| Torino -0.75 | 2.74 | 54.2% | 42.0% |
| Torino -0.50 | 2.30 | 54.2% | 42.0% |
| Torino -0.25 | 1.97 | 54.2% | 42.0% |
| Torino +0.00 | 1.62 | 76.9% | 72.2% |
| Torino +0.25 | 1.45 | 75.4% | 72.2% |
| Torino +0.50 | 1.35 | 75.4% | 72.2% |
| Torino +0.75 | 1.24 | 75.4% | 72.2% |
| Venezia -0.75 | 4.39 | 33.3% | 27.8% |
| Venezia -0.50 | 3.40 | 33.3% | 27.8% |
| Venezia -0.25 | 2.92 | 33.3% | 27.8% |
| Venezia +0.00 | 2.43 | 58.3% | 58.0% |
| Venezia +0.25 | 1.93 | 57.2% | 58.0% |
| Venezia +0.50 | 1.68 | 57.2% | 58.0% |
| Venezia +0.75 | 1.50 | 57.2% | 58.0% |
| Venezia +1.00 | 1.31 | 75.7% | 80.3% |
| Venezia +1.25 | 1.26 | 75.7% | 80.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** yes: Asian Handicap Away +1.25 @ 1.26
- **Cagey tier:** yes: Asian Handicap Away +1.00 @ 1.31 (safe, fair price)
- **Master shortlist:** yes: rank 10 (safe), Asian Handicap Away +1.00 @ 1.31

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **best** Asian Handicap Away +1.00 | 1.31 | 75.7% | 80.3% | -4.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Away +1.25 | 1.26 | 75.7% | 80.3% | -4.6 | research too pessimistic | safe, fair price | none | eligible |
| Asian Handicap Home +0.00 | 1.62 | 76.9% | 72.2% | +4.6 | research too optimistic | in between, fair price | research too optimistic | eligible |
| Asian Handicap Home +0.25 | 1.45 | 75.4% | 72.2% | +3.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.50 | 1.35 | 75.4% | 72.2% | +3.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Home +0.75 | 1.24 | 75.4% | 72.2% | +3.1 | both agree (gap within ±4 points) | in between, fair price | both agree | eligible |
| Asian Handicap Away +0.00 | 2.43 | 58.3% | 58.0% | +0.3 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |
| Asian Handicap Away +0.25 | 1.93 | 57.2% | 58.0% | -0.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.50 | 1.68 | 57.2% | 58.0% | -0.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Away +0.75 | 1.50 | 57.2% | 58.0% | -0.8 | both agree (gap within ±4 points) | in between, fair price | none | eligible |
| Asian Handicap Home -0.25 | 1.97 | 54.2% | 42.0% | +12.2 | research too optimistic | risky, fair price | research too optimistic | eligible |
| Asian Handicap Home -0.50 | 2.30 | 54.2% | 42.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -0.75 | 2.74 | 54.2% | 42.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.00 | 3.63 | 54.2% | 42.0% | +12.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.25 | 2.92 | 33.3% | 27.8% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.50 | 3.40 | 33.3% | 27.8% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Away -0.75 | 4.39 | 33.3% | 27.8% | +5.5 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |
| Asian Handicap Home -1.25 | 4.11 | 32.9% | 19.7% | +13.2 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: master pick (rank 10, safe). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (18 lines checked)._


---

## 2027-01-03 — Bologna vs Juventus

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Bologna +0.50 | 1.89 | 59.3% | 51.7% |
| Juventus -0.50 | 2.02 | 52.0% | 48.3% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.50 | 1.89 | 59.3% | 51.7% | +7.6 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -0.50 | 2.02 | 52.0% | 48.3% | +3.7 | both agree (gap within ±4 points) | risky, fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Como vs Lecce

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Como -1.75 | 1.95 | 44.8% | 54.1% |
| Lecce +1.75 | 1.93 | 65.7% | 45.9% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home -1.75 | 1.95 | 44.8% | 54.1% | -9.3 | research too pessimistic | in between, below fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away +1.75 | 1.93 | 65.7% | 45.9% | +19.9 | research too optimistic | risky, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Lecce +1.75 at 1.93 (Pinnacle): cagey no-loss **45.9%**, research no-loss 65.7%, cagey expected value +0.1%.


---

## 2027-01-03 — Internazionale vs Sassuolo

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Internazionale -2.00 | 2.07 | 59.9% | 58.0% |
| Sassuolo +2.00 | 1.83 | 66.9% | 63.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Away +2.00 | 1.83 | 66.9% | 63.2% | +3.7 | both agree (gap within ±4 points) | in between, fair price | both agree | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Home -2.00 | 2.07 | 59.9% | 58.0% | +1.8 | both agree (gap within ±4 points) | in between, below fair price | none | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---

## 2027-01-03 — Parma vs Napoli

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Parma +1.25 | 1.95 | 64.0% | 57.8% |
| Napoli -1.25 | 1.95 | 46.8% | 42.2% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +1.25 | 1.95 | 64.0% | 57.8% | +6.2 | research too optimistic | in between, fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -1.25 | 1.95 | 46.8% | 42.2% | +4.6 | research too optimistic | risky, below fair price | research too optimistic | timing: reference inputs missing, future or older than fifteen minutes |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

Parma +1.25 at 1.95 (Pinnacle): cagey no-loss **57.8%**, research no-loss 64.0%, cagey expected value +0.3%.


---

## 2027-01-03 — Udinese vs Atalanta BC

**Fixture source:** The Odds API

### The two views

- **Research:** research v5, A2
- **Cagey:** cagey D_pow2 (fit B)

### No-loss on the quoted Pinnacle Asian handicap lines

| Line | Pinnacle odds | Research no-loss | Cagey no-loss |
| --- | --- | --- | --- |
| Udinese +0.50 | 1.82 | 52.7% | 53.6% |
| Atalanta BC -0.50 | 2.08 | 58.9% | 46.4% |

_No-loss: win, half win or refund, from each view's own goal-margin distribution._

### On the lists

- **Value shortlist:** no
- **Cagey tier:** no
- **Master shortlist:** no

### The master's verdict on every Pinnacle Asian handicap offer

| Offer | Pinnacle odds | Research no-loss | Cagey no-loss | Gap (points) | Gap label | Cagey tier | Master labels | Master check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Asian Handicap Home +0.50 | 1.82 | 52.7% | 53.6% | -0.8 | both agree (gap within ±4 points) | in between, fair price | none | timing: reference inputs missing, future or older than fifteen minutes |
| Asian Handicap Away -0.50 | 2.08 | 58.9% | 46.4% | +12.4 | research too optimistic | risky, below fair price | research too optimistic | offered odds outside (1.15, 2.00] |

_Best offer: none (no offer passes the master checks with a market view). Gap = research minus cagey no-loss, in points; the cagey tier decides safety (safe at 75% or more, risky below 50%) and fair price; the research view only labels. No probability is blended._

### Safest Asian handicap (cagey tier)

_No quoted Pinnacle line has cagey EV >= 0 at odds >= 1.20 (2 lines checked)._


---
