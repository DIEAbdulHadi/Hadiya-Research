# Saying "I don't know"

**Open problem 8. Benchmark: Selective classification (Geifman and El-Yaniv 2017) on Fashion-MNIST and MNIST.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| AURC 0.0184 on Fashion-MNIST | 0.0197 deep ensemble of 5 | Win on all 3 measures on Fashion-MNIST; tie with the ensemble on MNIST |

She answers only when her nearest lived moments back the answer. That beat five known scores, a deep ensemble included.

## How it was tested

A classifier may abstain. Measures: area under the risk-coverage curve, error at 80% coverage, and the +1 / -1 / 0 score of Kalai et al. (2025). 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b08_selective/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b08_selective/results_per_seed.csv)
- The code: [benchmarks/b08_selective/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b08_selective/)
- The first test of this problem: [open problem 8](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
