# gpu04c: every number recomputed

Recomputed on 16 December 2026 from `results.csv` (20 rows: seeds 0 to 4, buffers 200 and 500, methods clser and clser_bal), with Python `statistics` and `scipy.stats`:

- Buffer 200: CLS-ER class-incremental 61.45% (sd 2.00), balanced 41.95% (sd 1.73); paired gap −19.50 points, 95% CI −22.9 to −16.1, paired t-test p = 9.0e-05; the balanced buffer is lower on all 5 seeds.
- Buffer 500: CLS-ER 68.11% (sd 2.80), balanced 51.54% (sd 3.09); gap −16.57, 95% CI −21.4 to −11.7, p = 6.8e-04; lower on all 5 seeds.
- Task-incremental means: CLS-ER 92.41 and 94.11; balanced 89.83 and 93.53.
- Stable model on the newest task (last entry of class_il_per_task), mean of 5: CLS-ER 78.4 (200) and 53.3 (500); balanced 2.2 and 9.2.
