# Calibration test (test only: the site is not changed)

Model: Team ratings model (attack/defence adjusted for opponents, home and away, recent games weighted, half-life 365 days). Fitted on 14065 matches before 2025-11-26; tested on 3140 matches from 2025-11-26 to 2026-11-26 that the fit never saw.

Log-loss and Brier score: lower is better for both. A market only gets a correction if, on the same holdout matches, log-loss improves by at least 0.001 AND the Brier score also improves AND no probability band with 100+ matches gets more than 2 points worse calibrated. Each market is judged on its own. With fewer than 1000 holdout matches the result is inconclusive and nothing is switched on.

## Home / draw / away

Holdout log-loss: raw **1.0006** → calibrated **0.9995**; Brier: raw **0.5977** → calibrated **0.5969** → **diagnostic only (would be: switch on)**.

Band check (same matches, grouped by the raw favourite chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–50% | 1909 | 2.0 | 1.2 | ✓ better |
| 50–55% | 438 | 0.0 | 1.7 | ✓ no worse |
| 55–60% | 305 | 2.3 | 0.2 | ✓ better |
| 60–65% | 209 | 6.8 | 4.4 | ✓ better |
| 65–75% | 203 | 8.7 | 6.0 | ✓ better |
| 75–100% | 76 | 0.2 | 2.5 | small sample: not judged |

Favourite win chance, holdout matches:

**Raw (now)**

| Favourite given | Games | Model said | Won | Verdict |
|---|---|---|---|---|
| 0–50% | 1909 | 43% | 45% | ✓ within chance |
| 50–55% | 438 | 52% | 52% | ✓ within chance |
| 55–60% | 305 | 57% | 60% | ✓ within chance |
| 60–65% | 209 | 62% | 69% | ⚠ too low |
| 65–75% | 203 | 69% | 78% | ⚠ too low |
| 75–100% | 76 | 80% | 80% | ✓ within chance |

**Calibrated** (same favourite as raw, its calibrated chance)

| Favourite given | Games | Model said | Won | Verdict |
|---|---|---|---|---|
| 0–50% | 1773 | 43% | 44% | ✓ within chance |
| 50–55% | 454 | 52% | 51% | ✓ within chance |
| 55–60% | 309 | 57% | 58% | ✓ within chance |
| 60–65% | 243 | 62% | 66% | ✓ within chance |
| 65–75% | 246 | 69% | 74% | ✓ within chance |
| 75–100% | 115 | 80% | 82% | ✓ within chance |

Raw favourite figures by how many games the teams had played (holdout):

| Games played (fewer of the two) | Games | Model said | Won |
|---|---|---|---|
| 0–9 | 72 | 49% | 51% |
| 10–19 | 131 | 48% | 46% |
| 20–39 | 229 | 49% | 52% |
| 40–+ | 2708 | 49% | 52% |

## Over 1.5 goals

Holdout log-loss: raw **0.5229** → calibrated **0.5221**; Brier: raw **0.17025** → calibrated **0.17000** → **reject**.

Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–70% | 402 | 7.1 | 6.4 | ✓ better |
| 70–80% | 1569 | 1.4 | 3.0 | ✓ no worse |
| 80–85% | 675 | 3.4 | 0.3 | ✓ better |
| 85–100% | 494 | 2.6 | 1.1 | ✓ better |

| Model gave | Games | Raw said | Happened | Verdict |
|---|---|---|---|---|
| 0–70% | 402 | 66% | 73% | ⚠ too low |
| 70–80% | 1569 | 75% | 77% | ✓ within chance |
| 80–85% | 675 | 82% | 79% | ⚠ too high |
| 85–100% | 494 | 88% | 86% | ✓ within chance |

| Calibrated gave | Games | Said | Happened | Verdict |
|---|---|---|---|---|
| 0–70% | 453 | 67% | 74% | ⚠ too low |
| 70–80% | 1984 | 75% | 77% | ✓ within chance |
| 80–85% | 534 | 82% | 82% | ✓ within chance |
| 85–100% | 169 | 87% | 89% | ✓ within chance |

## Over 2.5 goals

Holdout log-loss: raw **0.6852** → calibrated **0.6834**; Brier: raw **0.24618** → calibrated **0.24531** → **reject**.

Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–40% | 229 | 15.5 | 12.5 | ✓ better |
| 40–55% | 1594 | 2.4 | 2.9 | ✓ no worse |
| 55–70% | 1113 | 2.9 | 1.3 | ✓ better |
| 70–100% | 204 | 2.7 | 4.8 | ✗ worse |

| Model gave | Games | Raw said | Happened | Verdict |
|---|---|---|---|---|
| 0–40% | 229 | 36% | 52% | ⚠ too low |
| 40–55% | 1594 | 48% | 51% | ✓ within chance |
| 55–70% | 1113 | 61% | 58% | ✓ within chance |
| 70–100% | 204 | 75% | 73% | ✓ within chance |

| Calibrated gave | Games | Said | Happened | Verdict |
|---|---|---|---|---|
| 0–40% | 110 | 38% | 51% | ⚠ too low |
| 40–55% | 2081 | 49% | 52% | ⚠ too low |
| 55–70% | 901 | 60% | 60% | ✓ within chance |
| 70–100% | 48 | 74% | 92% | ⚠ too low |

## Over 3.5 goals

Holdout log-loss: raw **0.6137** → calibrated **0.6128**; Brier: raw **0.21144** → calibrated **0.21106** → **reject**.

Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–20% | 249 | 7.9 | 7.0 | ✓ better |
| 20–30% | 1215 | 0.5 | 1.6 | ✓ no worse |
| 30–40% | 1046 | 1.7 | 1.8 | ✓ no worse |
| 40–100% | 630 | 5.1 | 2.1 | ✓ better |

| Model gave | Games | Raw said | Happened | Verdict |
|---|---|---|---|---|
| 0–20% | 249 | 17% | 25% | ⚠ too low |
| 20–30% | 1215 | 25% | 26% | ✓ within chance |
| 30–40% | 1046 | 34% | 33% | ✓ within chance |
| 40–100% | 630 | 48% | 43% | ⚠ too high |

| Calibrated gave | Games | Said | Happened | Verdict |
|---|---|---|---|---|
| 0–20% | 218 | 18% | 25% | ⚠ too low |
| 20–30% | 1662 | 25% | 28% | ✓ within chance |
| 30–40% | 1011 | 34% | 35% | ✓ within chance |
| 40–100% | 249 | 45% | 48% | ✓ within chance |

## Both teams score

Holdout log-loss: raw **0.6832** → calibrated **0.6832**; Brier: raw **0.24504** → calibrated **0.24507** → **reject**.

Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–45% | 234 | 4.9 | 1.6 | ✓ better |
| 45–55% | 1333 | 2.4 | 2.6 | ✓ no worse |
| 55–65% | 1256 | 0.5 | 3.3 | ✗ worse |
| 65–100% | 317 | 4.4 | 3.0 | ✓ better |

| Model gave | Games | Raw said | Happened | Verdict |
|---|---|---|---|---|
| 0–45% | 234 | 42% | 47% | ✓ within chance |
| 45–55% | 1333 | 51% | 53% | ✓ within chance |
| 55–65% | 1256 | 59% | 59% | ✓ within chance |
| 65–100% | 317 | 69% | 64% | ✓ within chance |

| Calibrated gave | Games | Said | Happened | Verdict |
|---|---|---|---|---|
| 0–45% | 75 | 44% | 52% | ✓ within chance |
| 45–55% | 2072 | 51% | 53% | ✓ within chance |
| 55–65% | 974 | 58% | 62% | ⚠ too low |
| 65–100% | 19 | 66% | 74% | ✓ within chance |

## Underdog +1.5

Holdout log-loss: raw **0.5614** → calibrated **0.5616**; Brier: raw **0.18798** → calibrated **0.18804** → **diagnostic only (would be: reject)**.

Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):

| Band | Games | Raw gap | Calibrated gap | Result |
|---|---|---|---|---|
| 0–70% | 969 | 0.6 | 0.2 | ✓ better |
| 70–80% | 1464 | 1.1 | 0.4 | ✓ better |
| 80–85% | 678 | 0.4 | 1.9 | ✓ no worse |
| 85–100% | 29 | 0.3 | 1.1 | small sample: not judged |

| Model gave | Games | Raw said | Happened | Verdict |
|---|---|---|---|---|
| 0–70% | 969 | 60% | 61% | ✓ within chance |
| 70–80% | 1464 | 76% | 77% | ✓ within chance |
| 80–85% | 678 | 82% | 82% | ✓ within chance |
| 85–100% | 29 | 86% | 86% | ✓ within chance |

| Calibrated gave | Games | Said | Happened | Verdict |
|---|---|---|---|---|
| 0–70% | 846 | 60% | 59% | ✓ within chance |
| 70–80% | 1285 | 76% | 75% | ✓ within chance |
| 80–85% | 867 | 82% | 82% | ✓ within chance |
| 85–100% | 142 | 86% | 78% | ⚠ too high |

## Summary

| Market | Log-loss raw | Log-loss cal | Brier raw | Brier cal | Decision |
|---|---|---|---|---|---|
| Home / draw / away | 1.0006 | 0.9995 | 0.5977 | 0.5969 | diagnostic only (would be: switch on) |
| Over 1.5 goals | 0.5229 | 0.5221 | 0.1702 | 0.17 | reject |
| Over 2.5 goals | 0.6852 | 0.6834 | 0.2462 | 0.2453 | reject |
| Over 3.5 goals | 0.6137 | 0.6128 | 0.2114 | 0.2111 | reject |
| Both teams score | 0.6832 | 0.6832 | 0.245 | 0.2451 | reject |
| Underdog +1.5 | 0.5614 | 0.5616 | 0.188 | 0.188 | diagnostic only (would be: reject) |

Markets that would get a correction: none.
Nothing is live: the site still shows the raw numbers until this is deliberately switched on.
