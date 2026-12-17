# gpu04b: catastrophic forgetting on Seq-CIFAR-10 (problem 1), stage 3: Hadiya's sleep on top of stage 2. Kaggle run 1, Dec 16-17 2026

Setup: the same code, network, data and slow-copy rates as gpu04c. Seq-CIFAR-10 Class-IL, 5 tasks, 10 epochs per task, seeds 0 to 2. Stage 3 adds 400 sleep steps after each task. In those steps only her memory is replayed, with the same CLS-ER loss. The 400 steps were fixed in advance from the MNIST work and not tuned on CIFAR. GPU T4 x2 on Kaggle, about 15 minutes per run, 7 runs, all finished.
Habits-off check (seed 0, buffer 200, sleep 0): 43.73%, identical to gpu04c's stage-2 result for that seed. The code matches.

| Buffer | CLS-ER (gpu04c) | Stage 2, balanced buffer (gpu04c) | Stage 3, Hadiya's sleep |
|---|---|---|---|
| 200 | 61.34% | 42.13% | 53.72% (sd 1.32) |
| 500 | 68.65% | 52.42% | 65.72% (sd 3.93) |

Means over the same 3 seeds (0, 1, 2), paired by seed.

- Sleep vs stage 2, buffer 200: +11.6 points (8.6, 12.8, 13.4), 95% CI +5.2 to +18.0, paired t = 7.75, df 2, p about 0.02.
- Sleep vs stage 2, buffer 500: +13.3 points (7.9, 10.5, 21.5), 95% CI -4.5 to +31.1, t = 3.21, p about 0.09. It is up on all 3 seeds, but the spread is wide.
- Sleep vs CLS-ER, buffer 200: -7.6 points (-6.5, -9.8, -6.6), 95% CI -12.2 to -3.0, t = -7.12, p about 0.02.
- Sleep vs CLS-ER, buffer 500: -2.9 points (-6.3, -1.6, -0.9), 95% CI -10.3 to +4.4, t = -1.71, p about 0.23. Not separable with 3 seeds.

Why sleep helps: it lets the stable model take in the newest task, which the balanced buffer was holding back. Over the same 3 seeds the stable model's score on the newest task goes from 1.0% to 14.9% at buffer 200, and from 12.9% to 36.7% at buffer 500. That is still well under CLS-ER's (78.4% and 53.3% over 5 seeds in gpu04c).
Her sleep uses the task boundary, which stage 2 and CLS-ER do not need.

Verdict: Hadiya's sleep is a large, clear gain over my stage-2 method on CIFAR-10, bigger than on MNIST (+0.42). It does not beat CLS-ER. It closes most of the gap at buffer 500, where the remaining gap is within noise, and about 60% of it at buffer 200. The honest ranking is CLS-ER first, sleep second, stage 2 last. The next run worth doing is sleep on top of CLS-ER itself, with seeds 3 and 4 added.
Data file: results.csv (all 7 runs, copied from the Kaggle output). Every number is recomputed in `results_proof.md`.
