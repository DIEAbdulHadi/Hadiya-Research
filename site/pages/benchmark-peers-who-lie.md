# Learning together when some peers lie

**Open problem 23. Benchmark: Federated MNIST, 100 clients, 20% attackers (FLTrust setting, Cao et al. 2021).**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 84.1% on the worst attack | 88.6% (centered clipping) | Tie (p = 0.4); ties FLTrust; best against sign flipping (93.4%) |

She trusts each peer by its record of agreeing with what she lived. An early claim that she had the best worst case did not survive wider settings; it was corrected everywhere. At GPU scale (small CNNs on CIFAR-10 and Fashion-MNIST, 2 seeds) she loses: centered clipping keeps 25.5% and 47.2% on its worst attack, hers falls to 10.0%.

## How it was tested

Seven ways to combine updates, six attacks, every method's settings widened, 10 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b02_federated/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b02_federated/results_per_seed.csv)
- The code: [benchmarks/b02_federated/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b02_federated/)
- The first test of this problem: [open problem 23](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
