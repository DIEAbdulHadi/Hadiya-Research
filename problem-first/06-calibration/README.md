# Problem 6: calibration, problem first

- [`SURVEY.md`](SURVEY.md): where the field stands.
- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): six methods on Ovadia et al.'s rotated MNIST. Temperature scaling and the ensemble are best on clean images (ECE 0.2%); label smoothing is best under rotation (19.5% against 40.5% for plain training) but worst on clean images. No method is good at both.
- [`stage2-our-improvement/`](stage2-our-improvement/): if rotations are expected, a temperature fitted on rotated held-out images cuts the shifted ECE to about 14% but raises clean ECE to 16-21%; a per-input temperature does not escape the trade-off. No improvement that holds on both.
- [`paper/`](paper/paper.md): both stages written up as a paper, every number filled from the results files and checked.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's oddness (distance to the moments she lived) added to stage 2's temperature cuts the all-angle ECE from 14.21% to 10.36% (p = 0.00002, all 5 seeds) and improves clean and rotated calibration at once, the trade-off stages 1 and 2 could not break. Hadiya's earlier, Hadiya-first work on this problem stays in `open-problems/` and `benchmarks/b07_calibration/`.

**Still open:** CIFAR-10-C with a ResNet, which needs the free Colab GPU.
