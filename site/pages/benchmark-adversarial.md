# Adversarial examples

**Open problem 7. Benchmark: MNIST under projected gradient descent with full knowledge, eps 0.1 and 0.2.**

## Result

| Hadiya | Best rival | Verdict |
|---|---|---|
| 12.1% wrong answers at eps 0.1 | 18.0% (adversarial training, abstaining at equal coverage) | Win at eps 0.1 (p = 0.002), surviving the masking checks; firmer check with every strong attack together: 13.1% vs 18.4% (1,000 images, 5 seeds, p = 0.002); tie at eps 0.2; plain adversarial training answers more images correctly, because it never abstains |

Three networks that see differently must all agree before she answers. Under attack she gives the fewest wrong answers, at the price of refusing more often than a same-kind trio.

## How it was tested

Each defence is attacked as a whole, untargeted and targeted, 40 steps, 2 starts; 5 seeds. Checked against gradient masking with an adaptive attack on her decision, transfer, a gradient-free search, and the two gradient attacks of AutoAttack (APGD-CE and APGD-T). Then firmed up: every strong attack together, worst case per image, 1,000 images, 5 seeds. Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.

## Proof

- Tables with every method, confidence intervals and tests: [results_proof.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b11_adversarial/results_proof.md)
- Every seed's raw number: [results_per_seed.csv](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b11_adversarial/results_per_seed.csv)
- The code: [benchmarks/b11_adversarial/](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/benchmarks/b11_adversarial/)
- The first test of this problem: [open problem 7](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/open-problems/)
