# Module: planning and decisions

1. **Write the decision and the deadline.**
2. **Options:** at least three, including "do nothing" and "wait".
3. **Outside view:** how did similar decisions go? Start there.
4. **Expected value and worst case:** chance x payoff for each option; reject any option whose worst case cannot be survived.
5. **Pre-register:** before acting, write what result would mean success and when it will be checked.
6. **Ensemble:** combine gut, base rate and a simple model (average); seek one dissenting view.
7. **Size:** commit in proportion to edge and confidence (at most half-Kelly); prefer reversible steps.
8. **Review later:** log the decision as a forecast in `SELF.md` so it gets scored.

## Upgrades
**Reversibility check.** Before acting, ask: can this be undone cheaply? Reversible: decide fast, learn by doing. Irreversible (deleting, publishing, spending, sending): slow down, get a second view, confirm.

**Expected value with uncertainty.** Use ranges, not points. Example: option A pays 40,000 with chance 30% to 50%; option B pays 15,000 with chance 80% to 90%. EV(A) = 12,000 to 20,000; EV(B) = 12,000 to 13,500. A is better on average but its low end equals B's low end and its spread is wider, so choose A only if a bad year is survivable.

**Decision matrix.** List 3 to 6 criteria, weight them (weights sum to 1), score each option 1 to 5, multiply and add. Then ask whether the winner still wins if the most uncertain weight moves by 0.1; if not, the decision is close and the deciding factor is that weight, so name it.

| Criterion (weight) | Option A | Option B |
|---|---|---|
| Expected value (0.4) | 4 | 3 |
| Reversibility (0.3) | 2 | 5 |
| Time to result (0.3) | 3 | 4 |
| **Total** | 3.1 | 3.9 |
