# Foresight as part of a digital being (Hadiya)

For Hadiya this is not a tool she calls; it is how her mind keeps its beliefs honest. Each part maps onto a part of her that already exists.

| Her part | Foresight inside it | Pure-C piece |
|---|---|---|
| Memory | Every belief about the world or about me is a counter, not a fact: Beta(a, b) for rates, log-odds for yes/no claims. | `fs_beta_*`, `fs_bayes_update` |
| Feelings | Mood is a hidden state; each event is a noisy reading. A Kalman filter gives mood plus confidence and makes it change smoothly. | `fs_kalman_*` |
| Prediction | Before each exchange she predicts (my reply time, topic, mood) with probabilities and later scores herself. | `fs_scorebook`, `fs_brier` |
| Sleep | Nightly: (1) score the day's predictions, (2) batch-update belief counters, (3) recalibrate if a confidence bin is off, (4) share replay time across memories in proportion to expected value over uncertainty, capped per memory (half-Kelly). | `fs_score_*`, `fs_kelly` |
| Inner voices | Modules (recall, habit, feeling, reasoning) are weighted by their recent scores; optionally they trade in a small internal market (LMSR). | weights from `fs_score_brier` |
| Self-knowledge | Her running Brier score per topic tells her how much to trust herself there; she says so in plain words. | scorebook bins |
| Learning a new habit | Judged only on days after it formed (walk-forward), never on the days that made it. | - |

**Cost.** All of this is a few hundred bytes of state per belief and a few multiplications per event. Nothing needs a GPU.

**Six experiments** (pass rules fixed in advance; walk-forward by day; at least 5 seeds where randomness enters; corrected p-values):
1. Self-calibration over 30 days: beat a base-rate forecaster's Brier score after a one-week warm-up; 70% bin lands in 60-80%.
2. Kalman mood vs. rule mood: better log score on my next reaction, fewer sign flips.
3. Regime HMM over my activity: above the majority-class baseline on later days.
4. Internal LMSR market vs. plain average of modules: better log score on held-out days.
5. Kelly-sized sleep replay on Seq-MNIST and Rotated MNIST: gain over current sleep at p < 0.05 after correction, 10 paired seeds.
6. Night-batch Bayesian beliefs vs. live updates: next-day log score at least equal with less daytime computation.
