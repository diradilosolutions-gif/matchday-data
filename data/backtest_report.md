# Model back-test (2026-12-17)

Tested on 17480 past matches. Every prediction used only games played before that match.
Models are picked on matches before 2025-12-14 (14321 matches). Matches from 2025-12-14 on (3159) were kept aside and only used to confirm the winner (last column).

Lower log loss / Brier = better. Bookmaker closing prices are shown as the benchmark to beat.

Models are ranked on results AND goals (1X2 log loss + Over 2.5 log loss).

| Model | Combined score | 1X2 log loss | Over 2.5 log loss | Lean right | Over 1.5 log loss | Underdog +1.5 log loss | Kept-aside combined score |
|---|---|---|---|---|---|---|---|
| v2: ratings, half-life 365 days, steadier (prior 12) **(now used)** | 1.6877 | 1.004 | 0.6837 | 51.3% | 0.5671 | 0.5462 | 1.6896 |
| v2: ratings, half-life 180 days, steadier (prior 12) | 1.6883 | 1.005 | 0.6833 | 51.3% | 0.5668 | 0.5465 | 1.6899 |
| v2: ratings, half-life 180 days, steadier (prior 8) | 1.6894 | 1.0036 | 0.6858 | 51.3% | 0.5687 | 0.5487 | 1.6897 |
| v2: ratings, half-life 365 days, steadier (prior 8) | 1.6895 | 1.0033 | 0.6862 | 51.2% | 0.569 | 0.5466 | 1.6901 |
| v2: ratings, half-life 180 days | 1.6953 | 1.0044 | 0.6909 | 51.1% | 0.5725 | 0.5515 | 1.6923 |
| v2: ratings, half-life 365 days | 1.6956 | 1.0046 | 0.691 | 50.8% | 0.5726 | 0.5496 | 1.6929 |
| v2: ratings, half-life 180 days, no low-score fix | 1.6958 | 1.0049 | 0.6909 | 51.1% | 0.5717 | 0.5515 | 1.6942 |
| v2: ratings, half-life 90 days | 1.6991 | 1.0067 | 0.6924 | 50.9% | 0.5737 | 0.5533 | 1.6963 |
| v1: last 10 games | 1.7373 | 1.029 | 0.7083 | 48.9% | 0.5858 | 0.5497 | 1.7328 |
| Bookmakers (average odds, margin removed, all matches) | | 0.9808 | | | | | |

**Decision:** v2: ratings, half-life 365 days, steadier (prior 12) (the model in use was still the best on past seasons).

## By league (1X2 log loss)

| League | Matches | v1: last 10 games | v2: ratings, half-life 90 days | v2: ratings, half-life 180 days | v2: ratings, half-life 365 days | v2: ratings, half-life 180 days, no low-score fix | v2: ratings, half-life 180 days, steadier (prior 8) | v2: ratings, half-life 365 days, steadier (prior 8) | v2: ratings, half-life 180 days, steadier (prior 12) | v2: ratings, half-life 365 days, steadier (prior 12) |
|---|---|---|---|---|---|---|---|---|---|---|
| Brasileirão Série A | 5389 | 1.0425 | 1.0225 | 1.0212 | 1.0217 | 1.0212 | 1.0198 | 1.0204 | 1.0199 | 1.0202 |
| Bundesliga | 1252 | 1.031 | 1.0113 | 1.0087 | 1.0093 | 1.011 | 1.0049 | 1.0053 | 1.0043 | 1.0041 |
| Premier League | 1563 | 1.024 | 0.9954 | 0.992 | 0.9917 | 0.9933 | 0.9925 | 0.9917 | 0.9948 | 0.9931 |
| Championship | 2291 | 1.0855 | 1.0571 | 1.0557 | 1.0559 | 1.0551 | 1.0532 | 1.0537 | 1.0525 | 1.0529 |
| Ligue 1 | 1324 | 1.0265 | 1.0059 | 1.0035 | 1.0035 | 1.0033 | 1.0028 | 1.0022 | 1.0045 | 1.003 |
| Serie A | 1562 | 1.0095 | 0.9905 | 0.9871 | 0.9868 | 0.9889 | 0.9899 | 0.9885 | 0.994 | 0.9915 |
| Eredivisie | 1264 | 0.9895 | 0.9715 | 0.969 | 0.9693 | 0.9724 | 0.9669 | 0.9662 | 0.9685 | 0.9664 |
| Primeira Liga | 1258 | 0.9536 | 0.9342 | 0.9287 | 0.9277 | 0.9301 | 0.9347 | 0.9317 | 0.9419 | 0.937 |
| La Liga | 1577 | 1.0186 | 0.9983 | 0.9943 | 0.9935 | 0.9953 | 0.9933 | 0.9917 | 0.9951 | 0.9925 |
