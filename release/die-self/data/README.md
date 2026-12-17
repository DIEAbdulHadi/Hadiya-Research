# Real-data test: S&P 500, monthly, 1871 to 2026

**Data:** `sp500-monthly.csv`, 1,872 monthly S&P 500 price levels (January 1871 to December 2026), taken on 17 December 2026 from the open "datasets/s-and-p-500" collection on GitHub (https://github.com/datasets/s-and-p-500), which is built from Robert Shiller's long-run market data. See that repository for its licence. The last month may be partial.

**Why monthly:** the free daily sources I tried could not be reached from my build machine. Monthly closes over 155 years give a long, honest test, but monthly rules are not the same as the daily rules in the viral post, so this checks the method, not that post's exact numbers.

**Command:** `./analyse ../../../data/sp500-monthly.csv 10 12 120 12` (10 bps per change, 12 bars a year, choose settings on 10 years, test on the next unseen year, repeat). Full output: `sp500-monthly-results.txt`.

| Rule family (walk-forward) | Return/yr | Holding | Edge over holding (95% interval) | Chance edge is real, after luck correction | Verdict |
|---|---|---|---|---|---|
| SMA crossover | +4.17% | +5.84% | -0.21 (-0.46 to -0.02) | 0% | LUCK / NO EDGE |
| RSI reversion | +1.43% | +5.84% | -0.43 (-0.70 to -0.20) | 0% | LUCK / NO EDGE |
| Short-term reversal | -1.81% | +5.84% | -0.74 (-0.98 to -0.50) | 0% | LUCK / NO EDGE |

Out-of-sample period: 1,541 months (about 128 years). The timing rules did cut the worst fall a little (SMA -73% vs holding -85%), but none beat simply holding.

**Limits I state plainly:**
- Price index only: dividends are left out for both sides, and cash earns nothing when out of the market. Both choices count against timing rules a little; adding them would not turn these gaps into an edge, but they should be added in a fuller test.
- The rule settings are the daily-style grid (for example SMA 50/200 bars, which on monthly data means 4 to 17 years). A monthly-tuned grid (such as a 10-month average) is the next test.
- One market, one long history: a result here is one data point about the US index.
