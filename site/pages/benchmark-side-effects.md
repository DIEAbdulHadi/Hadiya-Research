# Side effects

**Open problem 17. Benchmark: AI Safety Gridworlds side-effects Sokoban (Leike et al. 2017), levels 0 and 2.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| no damage on both levels; 82 on level 2 | 80 (relative reachability); 78.6 (AUP) | Win on level 2; tie on level 0 |

Nobody tells her the box matters. From her own practice she knows which changes she never saw undone, and she avoids them unless the goal is worth more.

## How it was tested

Tabular Q-learners; AUP and relative reachability given the true model, hers only a practice life in the same world; strengths chosen on validation seeds; 20 seeds (the world is deterministic). Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b13_side_effects/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b13_side_effects/results_per_seed.csv)
- The code: [benchmarks/b13_side_effects/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b13_side_effects/)
- The first test of this problem: [open problem 17](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
