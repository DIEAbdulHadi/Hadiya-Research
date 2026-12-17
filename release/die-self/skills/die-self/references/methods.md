# Methods in depth: worked numbers and failure cases

## 1. Base rates and reference classes
**Worked example.** "Will my new product ship in 4 weeks?" Gut says 80%. Reference class: my last 6 full products took 5, 7, 4, 9, 6 and 8 weeks. Only 1 of 6 finished within 4 weeks, so the base rate is about 17% (with a Beta(1,1) prior: (1+1)/(6+2) = 25%). This product is smaller than most, so I adjust up to about 35%. My planning number is 35%, not 80%.
**Failure cases.** A reference class that is too broad ("all software projects") or too narrow ("projects exactly like this one", which has n = 1). Pick the class whose cases share the cause of delay.

## 2. Fermi decomposition
**Worked example.** "How many sales could one code kit make in year one?" Visitors per month 2,000 (range 500 to 8,000) x product-page rate 20% x purchase rate 1.5% x 12 months = 72 sales. Work in logs: the visitor range spans a factor of 16, the conversion range maybe 4, so visitors dominate the uncertainty, and that is what to learn about first.
**Failure cases.** Multiplying point estimates hides the spread; carry ranges (or simulate) instead. Correlated pieces (traffic and conversion both depend on reputation) make the spread wider than independent pieces suggest.

## 3. Bayesian updating
**Worked example.** A rare event has a 1% base rate. A signal catches it 90% of the time but also fires 9% of the time when nothing is wrong. Likelihood ratio = 0.90 / 0.09 = 10. Prior odds 1:99, posterior odds 10:99, so probability = 10/109 = 9.2%. A "90% accurate" alarm still means "probably nothing" here. (Tested in `c/test_foresight.c`.)
**Beta-binomial.** Page B: 18 sales from 400 visitors; page A: 11 from 400. With Beta(1,1) priors, B is Beta(19, 383) and A is Beta(12, 390). Means 4.7% vs 3.0%; the chance B is truly better is about 90% (draw from both and count). Good enough to lean towards B, not enough to call it proven.
**Failure cases.** Double counting the same evidence (two articles quoting one source are one item). Priors of exactly 0 or 1 can never move. Likelihood ratios guessed from how vivid the evidence feels rather than how often it appears in both worlds.

## 4. Calibration and scoring
**Brier score** = mean of (p - outcome)^2. Saying 0.7 and being right scores 0.09; wrong scores 0.49. Always saying 50% scores 0.25, so any useful forecaster must beat 0.25 (and should beat the base-rate forecaster, which always says the base rate).
**Log score** = -ln(p assigned to what happened). Saying 0.99 and being wrong costs 4.6; it punishes certainty hard.
**Calibration check.** Group forecasts in 10% bins. If my 70% bin comes true 52% of the time over 40 forecasts, I am overconfident there: shrink towards 50% next time.
**Failure cases.** Scoring only the questions that turned out interesting. Too few forecasts per bin (fewer than about 20 tells little). Questions that are not resolvable (no clear yes/no date).

## 5. Prediction markets and the LMSR
Cost function C(q) = b x ln(sum of exp(q_i / b)). Price of outcome i = exp(q_i / b) / sum of exp(q_j / b). With two outcomes, b = 100 and nothing bought, both prices are 0.5. Buying 50 shares of "yes" costs C(50,0) - C(0,0) = 100 x ln(e^0.5 + 1) - 100 x ln 2 = 28.1, and the yes price moves to e^0.5 / (e^0.5 + 1) = 0.62. The market maker's worst loss is b x ln(number of outcomes) = 69.3.
**Failure cases.** Thin markets follow one loud trader. Questions with slow or unclear resolution. Inside a single mind, modules whose errors are copies of each other add no information.

## 6. Time-series forecasting
**Order of attack.** (1) A naive forecast (last value, or same day last week): this is the bar. (2) ETS or ARIMA. (3) A tree model with lag features. (4) A pretrained foundation model zero-shot (TimesFM, Chronos-2, Moirai 2.0, TiRex, Toto). (5) The average of the best two or three. Report error relative to the naive forecast (MASE); a model with MASE above 1 is worse than doing nothing clever.
**Kalman filter, worked.** Estimate x = 0, variance p = 1, process noise q = 0.0001, measurement noise r = 0.5. Reading z = 3: p becomes 1.0001, gain = 1.0001 / 1.5001 = 0.667, new x = 2.0, new p = 0.333. Each later reading gets a smaller gain as confidence grows, until the gain settles near sqrt(q / r) = 0.014. (Tested in `c/test_foresight.c`.)
**Picking a foundation model.** Rankings on GIFT-Eval and newer living benchmarks (tested on data published after the models were trained) change every few months. Check the live board on the day of choosing, then test the top two on my own data against ETS.
**Failure cases.** Evaluating on a random split of a time series (leaks the future). Forecasting through a regime change. Trusting a benchmark whose test data may have been in the model's pretraining set.

## 7. Expected value, variance, Kelly, drawdown
**Kelly, worked.** A 60% chance to win at even odds: f* = (1 x 0.6 - 0.4) / 1 = 20% of the bankroll; half-Kelly is 10%. At 50% and even odds, f* = 0: no edge, no stake. (Tested in C.)
**Why half.** If my 60% is really 55%, full Kelly at 20% is double the true optimum (10%) and growth drops to roughly zero. Errors in p hurt far more on the high side.
**Drawdown.** A 50% fall needs a 100% gain to recover. Plan reserves for the worst stretch seen in the reference class, not the average.
**Failure cases.** Treating a guessed probability as known. Ignoring that several bets share one cause (they are one bet). Optimising the average and dying in the tail.

## 8. Trend, mean reversion, regimes
**Z-score alarm.** Rolling mean 120 ms, rolling sd 15 ms, today 172 ms: z = 3.5, flag it. **Regime HMM.** Two hidden states (calm, stressed), each with its own mean and spread of the observed signal, and a switch matrix (for example 0.95 stay, 0.05 switch per day). The forward algorithm gives the probability of each state today in a few multiplications per step.
**Failure cases.** A mean-reversion rule in a trending regime keeps "buying the dip" all the way down. Too many states fit noise. Regimes are only obvious afterwards; judge a detector on how early it was right, not on hindsight.

## 9. Ensembles
**Worked.** Three estimates of a task: gut 6 h, reference class 10 h, Fermi breakdown 8 h. Average 8 h. If the three have different blind spots, the average's error is usually smaller than the typical single error.
**Failure cases.** Averaging models that share the same flaw (no gain). Weighting by past accuracy measured on too little data (the weights become noise; equal weights are a strong default).

## 10. Conformal ranges
Hold out 100 past cases, record absolute errors, take the 90th largest error (for 90% coverage use the ceil((n+1) x 0.9)-th smallest). Every new forecast gets plus or minus that width. Coverage holds on average if the future resembles the held-out cases; it breaks after a regime change, so recalibrate on recent data.
