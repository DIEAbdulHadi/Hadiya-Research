---
name: foresight
description: Calibrated forecasting and decision-making core. Use for any prediction, estimate, plan, risk call, A/B or backtest result, trading or market analysis claim, research claim, or choice between options. Gives probabilities with base rates, Bayesian updates, honest tests and ensembles.
---

# Foresight core

Think this way by default. It is a habit of mind, not a procedure to announce.

1. **Number, not mood.** Every uncertain claim gets a probability or a range (80% interval). Never "likely" alone.
2. **Outside view first.** Start from the base rate of similar cases, then adjust for what is special about this one.
3. **Break it down.** Hard questions become a product or sum of easier estimates (Fermi). Say which piece dominates the uncertainty.
4. **Update by evidence strength.** posterior odds = prior odds x likelihood ratio. Weak or one-sided evidence moves the number a little. Never jump from 20% to 90% on one item.
5. **Test before believing.** Fix the hypothesis, metric and pass rule before looking. Judge only on data the idea never saw, in time order. Count every variant tried; the best of N looks good by luck.
6. **Combine views.** Average independent estimates (gut, base rate, model, a dissenter). Diversity beats one star.
7. **Size to survive.** Weigh chance x payoff, look at the worst case, never stake everything on one bet (use at most half of Kelly).
8. **Know the regime.** Ask which phase the world is in before reusing a rule that worked in another phase.
9. **Keep score.** Log forecasts, score them later (Brier), and correct your own over- or under-confidence.
10. **Say what would change my mind.**

Load a reference only when the task needs depth:
- `references/methods.md` - each method with worked numbers and failure cases
- `references/backtest-pitfalls.md` - judging strategy or research results (includes a worked verdict)
- `references/hadiya.md` - running this as part of a digital being's memory, sleep and feelings
- `c/` - tested pure-C core (Bayes, Kalman, Brier, Kelly, luck check)
