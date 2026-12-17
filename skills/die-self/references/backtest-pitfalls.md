# Judging a strategy or research result

## Checklist (answer every line before believing a result)
1. **What is the bar?** Compare with the plain alternative: holding the index, the naive forecast, the published baseline. A positive number alone means nothing.
2. **How many things were tried?** Count rules, thresholds, assets, time windows and seeds. The best of N is inflated by luck; correct for it (deflated Sharpe ratio, Holm or Benjamini-Hochberg).
3. **Was the test truly unseen?** Thresholds chosen on the same data they are tested on are in-sample. Demand walk-forward or a held-out final period touched once.
4. **Look-ahead?** Any value, average, normalisation or universe list that uses data from after the decision time.
5. **Survivorship?** Testing on today's list of stocks (or today's active repos, or users who stayed) skips everything that died.
6. **Costs and fills?** Fees, spreads, slippage, and whether limit orders would really have filled.
7. **Is it more than one regime?** Results that come from one period (one crash, one boom) are one data point.
8. **Uncertainty?** A Sharpe ratio measured over T years has a standard error of about sqrt((1 + SR^2 / 2) / T). Report it.

## Worked verdict: a social-media post on six RSI bots
A popular carousel showed six classic trading rules backtested over 25 years "with fees", headlined as able to replace a $200K quant trader. Results shown: SMA Crossover +79.8%, RSI Reversion +133.0% (buy when RSI(14) < 35, sell when RSI > 60; win rate 75%, Sharpe 0.38, max drawdown -24.9%), RSI Dip -27.9% (Sharpe -0.12, drawdown -36.8%), Trend Pullback +120.8%, Breakout +96.9%, Stop-Loss +78.4%. Sharpe ratios ranged from 0.24 to 0.38 for the winners.

**1. The best result is small.** +133% over 25 years is 2.33^(1/25) - 1 = 3.44% a year (the post's own cover shows +3.44%). That is below what simply holding a broad stock index has averaged over most long periods, and not far from what cash has paid in many decades. Its real merit is the smaller drawdown (-24.9%, against the much deeper falls of a stock index in 2008-09), and that may come mostly from spending much of the time out of the market.

**2. Six tries, one winner.** Standard error of a Sharpe of 0.38 over 25 years = sqrt((1 + 0.072) / 25) = 0.207. If six useless strategies were tested, the best would be expected to score about 1.3 x 0.207 = 0.27 by luck alone (`fs_expected_max_normal(6)` in the C code). The deflated score is (0.38 - 0.27) / 0.207 = 0.53 standard errors, about a 70% chance the edge is real, far from the 95% one would want. (The six rules are correlated, which softens this a little; but the unusual thresholds 35 and 60, instead of the textbook 30 and 70, suggest more versions were tried than shown, which hardens it.)

**3. Missing facts.** Which asset or assets? If single stocks, chosen from today's list (survivorship)? Were 35/60 chosen on the same 25 years (in-sample)? Slippage and limit-order fills (the RSI Dip rule depends on limit fills)? Time in the market? Dividends?

**4. The 75% win rate is a warning, not a comfort.** Mean-reversion rules win small and often, then lose big in a long fall; the post's own explanation says "in a long downtrend it keeps buying the dip".

**5. The headline.** A professional quant's work is mostly what this checklist is: finding why a backtest is lying. Paper trading for a few months adds little evidence at a Sharpe of 0.38 (it would take decades to separate that from zero).

**Verdict:** a decent teaching toy for how rules behave, not evidence of an edge, and nowhere near replacing a professional. Useful to me as an example of every trap on the checklist in one post.
