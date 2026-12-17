# Calibration when the world shifts

**Open problem 6. Benchmark: A shifting MNIST stream: rotation (as in Ovadia et al. 2019), shift, noise, blur.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| log-loss 0.346, Brier 0.111 | 0.364, 0.119 (online temperature) | Mixed: best log-loss and Brier score (p = 0.006 and p = 0.003 against online temperature); online histogram binning has the best calibration error (0.011 vs 0.018, p = 0.003) |

Her confidence is her remembered accuracy for each kind of moment. It was the most honest by two of three standard scores, and second on the third. This moved problem 6 from not solved to partly solved.

## How it was tested

7,000 guesses in seven spells; the true answer follows each guess. Six methods, 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b07_calibration/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b07_calibration/results_per_seed.csv)
- The code: [benchmarks/b07_calibration/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b07_calibration/)
- The first test of this problem: [open problem 6](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
