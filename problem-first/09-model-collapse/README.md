# Problem 9: model collapse, problem first

A current problem: generative models are now trained on data that earlier models made. What happens to them, and what keeps them healthy? Where the field stands: [`SURVEY.md`](SURVEY.md).

- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): the published finding rebuilt on MNIST with a VAE, 10 generations, 5 seeds. Replacing real data with generated data collapses (test loss +82.1 nats, whole digits lost); accumulating at fixed compute creeps up (+8.2); keeping the real data with the newest generated set stays nearly flat (+1.8). Matches Shumailov et al. (2024) and Gerstgrasser et al. (2024).
- [`stage2-our-improvement/`](stage2-our-improvement/): the realistic case, where real and generated images are mixed in one pool without labels and only 1,000 images are known to be real. Weighting the pool with a small real-or-generated detector keeps the test loss flat: 108.3 against 113.9 unfiltered at generation 10 (p = 1.9e-06, 5 seeds). Costs 1.28 nats in generation 1; still 2.66 nats short of real images only. Built from known parts.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's nearness filter on top adds nothing (a tie at generation 10, p = 0.78; slightly worse on average, p = 0.039). Generated images are more typical than real ones, so "close to what I have lived" keeps the fakes and drops the rare real images.

Written up as a paper: [`paper/paper.md`](paper/paper.md) (every number filled from the results files and checked). Every outcome is in [`OUTCOMES.md`](OUTCOMES.md).
