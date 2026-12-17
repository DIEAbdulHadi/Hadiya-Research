# Module: foresight

Use for predictions, estimates, risk calls, A/B tests, backtests and research claims.

- Methods with worked numbers and failure cases: `../references/methods.md`.
- Judging any strategy or result (checklist + worked verdict on a viral six-bot post): `../references/backtest-pitfalls.md`.

## Our own strategy analyser (analysis only)
`c/analyse prices.csv [cost_bps]` judges three rule families (SMA crossover, RSI reversion, short-term reversal) the way a careful quant would:
walk-forward (pick settings on the past 3 years, test on the next unseen year, repeat), out-of-sample results only, costs on every position change, buy-and-hold as the bar, a luck correction for how many families were compared (deflated Sharpe), a block-bootstrap 95% interval, worst fall from a peak, a split by halves and by up/down markets, and a plain verdict: REAL EDGE, MAYBE or LUCK / NO EDGE.

It reads a local file, places no orders, connects to nothing and needs no keys. Tested on synthetic data: random walks are never called an edge; a strong planted edge is found every time even after costs; a weak edge shows up before costs and disappears after them.
