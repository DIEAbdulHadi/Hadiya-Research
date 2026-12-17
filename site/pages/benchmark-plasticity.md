# Keeping the ability to learn

**Open problem 2. Benchmark: Online Permuted MNIST, 300 tasks (Dohare et al. 2024 protocol, scaled to a CPU).**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 84.9% online accuracy over the last 60 tasks | 84.6% (Shrink and Perturb); 84.4% (continual backprop) | Win (p = 0.005; margin 0.3 points); her first way, sleep replay alone, loses plasticity (80.3%) |

Plain training slowly loses its ability to learn new things. So did her first way, replay in sleep alone. Nights that also renew units that went silent and gently scale her weights down keep her a learner for the whole life.

## How it was tested

Six methods, one pixel-shuffled task after another, every image seen once, plain SGD; settings chosen on a separate life and widened at their edges; 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b12_plasticity/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b12_plasticity/results_per_seed.csv)
- The code: [benchmarks/b12_plasticity/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b12_plasticity/)
- The first test of this problem: [open problem 2](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
