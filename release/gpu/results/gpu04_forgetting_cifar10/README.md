# gpu04: partial run, 14 December 2026 (2 seeds), not used as results

Kept as the record of a setup fault. In all 8 runs the stable model scored 0.0 to 1.3% on the newest task (last value of `class_il_per_task`) while Task-IL stayed near 90%. At 10 epochs per task, the authors' update rates for CLS-ER's slow copies (set for 50 epochs) gave the stable copy about 312 updates per task instead of about 1,560, so it stayed mostly the previous task's network. `gpu/gpu04c_forgetting_cifar10_fixed.ipynb` scales the rates to the published number of updates and runs the comparison again.
