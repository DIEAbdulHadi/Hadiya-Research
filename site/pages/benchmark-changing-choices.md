# Choosing well when the best choice keeps changing

**Open problem 29. Benchmark: Piecewise-stationary Bernoulli bandits, 5 kinds of world.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| regret 548 | 502 (GLR-klUCB) | Loss (p = 0.003); she wins only in steady worlds |

She lets go of a choice's past only when it surprises her. A change-point test built for the job does better on average. This moved problem 29 down to not solved.

## How it was tested

Regret over 20,000 rounds, 30 seeds, against GLR-klUCB (Besson et al., JMLR 2022). Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b06_bandits/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b06_bandits/results_per_seed.csv)
- The code: [benchmarks/b06_bandits/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b06_bandits/)
- The first test of this problem: [open problem 29](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
