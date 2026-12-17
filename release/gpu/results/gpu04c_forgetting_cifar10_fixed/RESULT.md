# gpu04c: forgetting on Seq-CIFAR-10 (problem 1, stage 2 at GPU scale), fixed setup

Run on Kaggle (GPU T4 x2) on 16 December 2026: 20 runs of about 14 minutes, all finished. Notebook: `release/gpu/gpu04c_forgetting_cifar10_fixed.ipynb`. It replaces gpu04, whose setup was faulty (`../gpu04_forgetting_cifar10/README.md`).

**Setup:** ResNet-18 (the Mammoth version), Seq-CIFAR-10 class-incremental, 5 tasks of 2 classes, 10 epochs per task, 5 seeds. CLS-ER with its slow copies' update rates scaled by 50 / epochs (plastic 1.0, stable 0.5), so they get the published number of updates. My stage-2 method is CLS-ER with a class-balanced buffer (chosen at buffer 200 on Seq-MNIST); at buffer 500, where validation on Seq-MNIST chose CLS-ER itself, the balanced buffer is an extra check.

| Buffer | CLS-ER, class-incremental | Mine (balanced buffer) | Gap, paired over 5 seeds |
|---|---|---|---|
| 200 | **61.45%** (sd 2.00) | 41.95% (sd 1.73) | −19.5 points, 95% CI −22.9 to −16.1, p = 0.00009 |
| 500 | **68.11%** (sd 2.80) | 51.54% (sd 3.09) | −16.6 points, 95% CI −21.4 to −11.7, p = 0.0007 |

Task-incremental: CLS-ER 92.41% and 94.11%, mine 89.83% and 93.53%. The published CLS-ER, trained 50 epochs per task, has 66.19% and 75.22% (Arani et al. 2022); at one fifth of the training mine lands 5 to 7 points below, as expected.

**The fix worked:** CLS-ER's stable model now scores 78.4% (buffer 200) and 53.3% (buffer 500) on the newest task, against 0.0 to 1.3% in gpu04.

**Verdict: a clear loss for my stage-2 method** on every seed at both buffer sizes. With the class-balanced buffer the stable model scores only 2.2% (200) and 9.2% (500) on the newest task: balancing holds the newest classes back in the slow copy, so the last task is barely learned. On Seq-MNIST the same change won; at CIFAR scale it does not carry over. The next try for stage 2 is to let the newest task into the stable model (for example, a reservoir share of the buffer kept for the current task).

Every number is recomputed from `results.csv` in `results_proof.md`.
