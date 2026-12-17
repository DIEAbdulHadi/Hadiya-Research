# gpu04b: every number recomputed

Recomputed on 17 December 2026 from `results.csv` here and gpu04c's `results.csv` (seeds 0 to 2 only, paired by seed), with Python `statistics` and `scipy.stats`:

- Habits-off check: seed 0, buffer 200, sleep 0 gives 43.73%, the same as gpu04c's `clser_bal` row for that seed.
- Buffer 200: sleep 53.72% (sd 1.32), stage 2 42.13%, CLS-ER 61.34%. Sleep minus stage 2: 8.62, 12.78, 13.37; mean +11.59, 95% CI +5.2 to +18.0, t = 7.75, p = 0.016. Sleep minus CLS-ER: −6.45, −9.75, −6.64; mean −7.61, 95% CI −12.2 to −3.0, t = −7.12, p = 0.019.
- Buffer 500: sleep 65.72% (sd 3.93), stage 2 52.42%, CLS-ER 68.65%. Sleep minus stage 2: 7.90, 10.54, 21.45; mean +13.30, 95% CI −4.5 to +31.1, t = 3.21, p = 0.085. Sleep minus CLS-ER: −6.33, −1.56, −0.90; mean −2.93, 95% CI −10.3 to +4.4, t = −1.71, p = 0.23.
- Stable model on the newest task (last entry of class_il_per_task), mean over seeds 0 to 2: sleep 14.9 (200) and 36.7 (500); stage 2 1.0 and 12.9.
- Correction made on 17 December: the first write-up gave the stage-2 newest-task scores as 2% and 9%, which are gpu04c's 5-seed means; over the same 3 seeds they are 1.0% and 12.9%.
