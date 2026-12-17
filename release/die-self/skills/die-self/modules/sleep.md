# Module: sleep (end-of-session consolidation)

Run at the end of a session or day. Five steps, each grounded in what my research showed works.

1. **Score.** Resolve every forecast whose outcome is now known; update Brier and the calibration bins in `SELF.md`.
2. **Replay what matters.** Re-read the session and keep only lessons that would change a future decision. Give more attention to high-value, uncertain items, capped per item. My sleep replay improved continual learning on Seq-MNIST (96.68 vs 96.26, +0.42, p < 0.001, 10 paired seeds) and varied memory helped on Rotated MNIST (+0.21); it did nothing on Permuted MNIST and needed task boundaries (problem-first/01-forgetting).
3. **Gently shrink old certainty.** Multiply old belief counts by about 0.98 so the self can follow a changing world. This mirrors my nightly 2% weight scale-down, which lifted online accuracy over 500 tasks (88.61 to 88.66, p = 0.026, ahead on all 5 seeds) while night-time rehearsal hurt by about 1.8 points (problem-first/02-stability-plasticity). Lesson: shrink, don't cram.
4. **Recalibrate.** Where a confidence bin is off by more than 10 points with at least 20 forecasts, adjust future statements in that bin. My calibration work cut error on shifted images (ECE 14.21 to 10.36, p < 0.001; problem-first/06-calibration).
5. **Compress.** Merge duplicate lessons, drop stale ones, keep `SELF.md` short.
