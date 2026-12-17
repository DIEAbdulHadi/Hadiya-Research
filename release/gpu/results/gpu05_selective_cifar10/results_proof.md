# gpu05: every number recomputed

Recomputed on 16 December 2026 from `summary_transcribed.json` (Python, `statistics` and `scipy.stats.ttest_rel`):

- Validation choice: the lowest validation AURC x1000 of the 25 settings is k20_w2 at 9.047; the ensemble's is 9.141. Matches `chosen_on_validation`.
- Test AURC x1000, mean of 5: ensemble 9.965, Hadiya's rule 9.941.
- Paired gaps (ensemble minus hers): all 5 positive; mean 0.0246, standard deviation 0.0181, t = 3.039, two-sided p = 0.0384. Matches `paired_ensemble_minus_chosen_aurc` in the file.
- Error at 90% coverage: 3.68% against 3.66%; at 80%: 1.58% against 1.56%.
- Test accuracy: 0.9208, 0.9227, 0.9225, 0.9215, 0.9202, mean 92.15%.

Caveat: the values were transcribed by hand from Kaggle's viewer, not downloaded, so a copying slip is possible. The internal checks agree (the stored per-pair gaps, mean, standard deviation and t all match what the two AURC lists give).
