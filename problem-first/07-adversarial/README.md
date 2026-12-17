# Problem 7: adversarial examples, problem first

- [`SURVEY.md`](SURVEY.md): where the field stands.
- [`stage1-state-of-the-art/`](stage1-state-of-the-art/): PGD adversarial training and TRADES rebuilt on MNIST at eps = 0.3, 5 seeds. PGD adversarial training keeps 85.4% under PGD-100 with restarts (Madry et al. report about 89%); TRADES, at only 3 epochs, does not reach its published numbers.
- [`stage2-our-improvement/`](stage2-our-improvement/): a ramped attack budget, chosen on held-out data over weight averaging. Clean accuracy +0.41 points (p = 0.018); under the strongest attack +1.78 points and a much smaller spread across seeds, but not significant with 5 seeds.
- [`paper/`](paper/): all three stages written up as a paper.
- [`stage3-hadiya/`](stage3-hadiya/): Hadiya's family of three (answering only when all three agree) on top of the stage-2 network, against that network refusing just as often, under attacks aimed at her rule. **Her way loses:** wrong answers under attack 13.10% against 6.50% (+6.60 points, p = 3.8e-05, worse on all 5 seeds). Her earlier, Hadiya-first work on this problem stays in `open-problems/` and `benchmarks/b11_adversarial/`.

**Still open:** TRADES at its full training length, more seeds for the robust gain of the ramped budget, longer training (where weight averaging is meant to help), and AutoAttack as the final check.
