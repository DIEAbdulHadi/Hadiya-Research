# Forgetting

**Open problem 1. Benchmark: Split-MNIST and Permuted-MNIST (van de Ven and Tolias 2019).**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 89.4% class-incremental; 95.2% Permuted | 86.6% replay + EWC; 95.0% replay + EWC on Permuted | Win on class-incremental (p = 0.002); tie on Permuted (p = 0.16; she beats EWC alone, 94.5%, p = 0.016) and on task-incremental |

She keeps a few random lived moments of each kind, replays them in sleep, and gently holds what mattered before. On the hardest MNIST version she beats the strongest known combination. At GPU scale (Split-CIFAR-100, ResNet-18, 3 seeds) plain replay beats her, 10.8% against 9.7%: the win does not yet carry over to larger images.

## How it was tested

A network learns digits in stages and must not forget earlier stages. Nine methods, memory of 500 images (Split) or 1,000 (Permuted), 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b01_continual/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b01_continual/results_per_seed.csv)
- The code: [benchmarks/b01_continual/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b01_continual/)
- The first test of this problem: [open problem 1](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
