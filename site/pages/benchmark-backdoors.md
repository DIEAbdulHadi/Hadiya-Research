# Hidden backdoors in training data

**Open problem 27. Benchmark: BadNets on MNIST (Gu et al. 2017), poisoning rates 10%, 30%, 50%.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 0.4-0.6% attack success at 93.9% accuracy | 2.4-3.7% at 91.1% (trusted-data filter) | Win at every rate |

Her family, trained on digits she lived, reads every sample and drops sources whose labels it keeps rejecting. The attack falls from 99% to under 1%. It costs about 3 points of clean accuracy.

## How it was tested

20 data sources, 2 of them poisoned with a 3x3 trigger patch; the defender holds 500 trusted digits. 8 seeds per rate. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b04_backdoor/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b04_backdoor/results_per_seed.csv)
- The code: [benchmarks/b04_backdoor/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b04_backdoor/)
- The first test of this problem: [open problem 27](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
