# Problem 27: backdoors, problem first

A backdoor makes a network answer the attacker's label whenever a small trigger appears. Where the field stands: [`SURVEY.md`](SURVEY.md).

- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): STRIP and activation clustering rebuilt in their papers' MNIST settings, 5 seeds. The attacks reproduce (attack success 99.15% and 98.09%). Activation clustering reproduces its 99.97% detection accuracy only with PCA in place of the ICA the paper describes (99.95% against 76.24%). STRIP comes close at 2-3% false rejection and lets through about twice as many triggered images as reported at 1% (3.66% against 1.85%).
- [`stage2-our-improvement/`](stage2-our-improvement/): my blend-stability score ties STRIP's score (no gain). STRIP's normal-fit threshold is its weak part at 1% false rejection.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's memory check (do the nearest clean digits agree with the network?) on top of STRIP's score lets through 0.70% of triggered images against 1.25% at 1% false rejection (p = 0.021, 10 models), at a small cost in clean images refused. On top of my stage-2 score it only reaches STRIP's level.

Written up as a paper: [`paper/paper.md`](paper/paper.md). Every outcome is in [`OUTCOMES.md`](OUTCOMES.md).
