# Noticing what is unlike anything she has lived

**Open problem 31. Benchmark: MNIST against Fashion-MNIST and the reverse, plus noise.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| AUROC 98.6% (MNIST vs Fashion), 99.9% (Fashion vs MNIST) | 98.5% kNN on features + pixels | Mixed: ties the best known pairing (p = 0.095) and beats deep kNN in 3 of 4 tests; Mahalanobis beats her on Fashion vs noise (99.8% vs 96.3%, p < 0.001) |

She judges the unfamiliar by nearness to lived moments, not by how confident she feels.

## How it was tested

Eight scores, settings tuned only on rotated images, 5 test seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b03_ood/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b03_ood/results_per_seed.csv)
- The code: [benchmarks/b03_ood/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b03_ood/)
- The first test of this problem: [open problem 31](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
