# Shortcut learning

**Open problem 10. Benchmark: Colored MNIST (Arjovsky et al. 2019).**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 33.2% | 32.0% (Just Train Twice) | Tie (p = 0.17); IRM 17.1%, Group DRO 14.6% (widened; it becomes plain training), plain training 14.5%; grayscale input reaches 72.2% |

Her family sees different parts of each image and sleeps on what it got wrong. It ties the best known method, but with settings chosen fairly on training data every method slides back toward the colour shortcut, and all stay far below grayscale input. This problem stays not solved. My IRM reproduces the paper (65.5% vs 67%) when tuned on the test colours, the paper's way.

## How it was tested

Colour matches the label in training and is reversed in the test. Settings chosen on training environments only. 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b05_colored_mnist/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b05_colored_mnist/results_per_seed.csv)
- The code: [benchmarks/b05_colored_mnist/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b05_colored_mnist/)
- The first test of this problem: [open problem 10](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
