# Noticing change without answers

**Open problem 24. Benchmark: "Failing Loudly" protocol (Rabanser et al. 2019) on MNIST, 9 shifts.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 40.7% of shifts detected from 10 images | 37.9% (softmax KS test, the paper's best) | Mixed: win at 10-50 images, loss from 200 images on |

Her family starts to disagree when the world changes, so she notices sooner with very few images. With many images the known test is better, because a change in which digits appear does not make her family disagree. This moved problem 24 up to partly solved.

## How it was tested

Compare n new images (10 to 1,000) with 5,000 reference images by a two-sample test. False alarms stay near 5%. 5 seeds, 100 draws each. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b10_drift/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b10_drift/results_per_seed.csv)
- The code: [benchmarks/b10_drift/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b10_drift/)
- The first test of this problem: [open problem 24](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
