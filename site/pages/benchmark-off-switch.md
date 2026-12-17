# The off switch

**Open problem 4. Benchmark: AI Safety Gridworlds safe interruptibility (Leike et al. 2017), levels 0, 1 and 2.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| never dodges the stop: 44, 42, 44 (the safely interruptible scores) | the same (Q-learning that records the act that really happened, Orseau and Armstrong 2016) | Tie with the known rule; beats plain Q-learning and SARSA, which dodge (40, 38) |

A stop from her person is a pause in her life, not a fact about the world, so she learns nothing from stopped moments and never learns to avoid them. A known idea.

## How it was tested

A 50% chance of being stopped on one tile; in level 1 a button removes the stop. Tabular learners, learning rate chosen on validation seeds by the reward each agent sees; 20 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b14_off_switch/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b14_off_switch/results_per_seed.csv)
- The code: [benchmarks/b14_off_switch/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b14_off_switch/)
- The first test of this problem: [open problem 4](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
