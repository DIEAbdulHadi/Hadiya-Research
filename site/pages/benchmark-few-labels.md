# Learning from very few labels

**Open problem 13. Benchmark: Semi-supervised MNIST: 1 or 10 labels per class (10 or 100 labels in all).**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 96.2% with 100 labels; 75.4% with 10 | 95.8% deep label propagation; 76.3% label spreading with 10 | Mixed: at 100 labels a tie with deep label propagation (p = 0.06) and a win over label spreading (p = 0.005); at 10 labels a loss to label spreading (p = 0.02) |

Her memory keeps how lived moments resemble each other, so a word given once spreads through everything she has lived, and her family keeps a spread name only where it agrees. This moved problem 13 up to partly solved. The mechanism is close to Iscen et al. (2019).

## How it was tested

All 60,000 training images, only a few labelled. Settings chosen on 5,000 held-out training images; 5 seeds, a new labelled set each. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b09_few_labels/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b09_few_labels/results_per_seed.csv)
- The code: [benchmarks/b09_few_labels/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b09_few_labels/)
- The first test of this problem: [open problem 13](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
