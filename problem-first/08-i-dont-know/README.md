# Problem 8: saying "I don't know", problem first

- [`SURVEY.md`](SURVEY.md): where the field stands, with numbers read from the papers.
- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): eight leading methods rebuilt on Fashion-MNIST. The deep ensemble is best (AURC x1000 8.33 against 9.28 for softmax response, p = 2.6e-05); Feng et al.'s finding that softmax response beats a network's own abstain output holds.
- [`stage2-our-improvement/`](stage2-our-improvement/): no improvement. A disagreement penalty, an agreement-first order and averaging over shifted copies all did worse than softmax response; DOCTOR tied (8.335 against 8.328 for the ensemble, p = 0.52).
- [`paper/`](paper/paper.md): both stages written up as a paper, every number filled from the results files and checked.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's way (answer from what she lived: the nearest training images in each network's features must agree with the family's answer) on top of the deep ensemble beats it: AURC x1000 7.933 against 8.328, p = 0.00012, all 5 seeds. Hadiya's earlier, Hadiya-first work on this problem stays in `open-problems/` and `benchmarks/b08_selective/`.

**At CIFAR-10 scale (gpu05, 16 December 2026):** a small win. With ResNet-18 and the full protocol (k = 20, w = 2 chosen on held-out images, 45,000 images of memory, five test ensembles of 3), Hadiya's rule had AURC x1000 9.941 against 9.965 for the deep ensemble, lower for all 5 (paired p = 0.038, sign test p = 0.0625). The gap is 0.25%, against about 5% on Fashion-MNIST. Details and the recomputed numbers: `release/gpu/results/gpu05_selective_cifar10/`. The published CIFAR-10 benchmarks use VGG16, which this run does not.
