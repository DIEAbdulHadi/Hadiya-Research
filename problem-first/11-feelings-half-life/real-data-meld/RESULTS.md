# Proof B on real data: does emotion carry over like a half-life? (MELD)

16 December 2026. Numbers from `results.txt`, written by `meld_test.py`.

## Result in one paragraph

On 12,276 utterances from 1,432 dialogues of MELD (emotion labels for every line of the series Friends), predicting each line's emotion from the emotions of the lines before it, **a half-life level beats a switch and a moving average** on log-loss in all 10 splits (half-life 1.4217 against switch 1.4403 and moving average 1.4358; p < 0.001 on every split) and on MELD's own test split (1.3887 against 1.4032, p = 0.008). **But two parts of my claim are not supported:** the saturation step adds nothing proven over a plain fading level (-0.0017, no split significant), and the switch keeps a higher macro-F1 (0.238 against 0.215), so the half-life wins on calibrated probabilities and accuracy, not on rare emotions. The half-life chosen on held-out data is very short: about 1 to 2 lines of dialogue.

## The test

- **Data.** MELD (Poria et al. 2019), the three label files from the authors' repository: 13,708 lines, 7 emotions (neutral, joy, surprise, anger, sadness, disgust, fear). The first line of each dialogue is not predicted (it has no past).
- **Task.** Predict the emotion of each line from the emotion labels of the earlier lines of its dialogue only (no words), split into the speaker's own earlier lines and other speakers' lines. Each memory model turns the past into 14 numbers; the same multinomial logistic regression, fitted on the tuning half, turns them into probabilities. Settings are chosen by two-way cross-fitting inside the tuning half.
- **Models.**
  - Prior only (no features).
  - Switch: the speaker's own last emotion, and the emotion of the line just before.
  - Moving average: share of each emotion among the last n lines (n from 1 to 12, tuned).
  - **Half-life (my rule):** level per emotion = Σ 2^(-age / h) over earlier lines with that emotion; effect = level / (k + level); h and k tuned; age counted in lines.
  - Half-life without saturation (the raw level): the ablation for the saturation step.
  - Half-life with age in seconds (MELD's time stamps, where they increase within a dialogue).
- **Splits.** 10 random halves of the dialogues, plus MELD's own split (train + dev to tune, test to test). Paired test: sign-flip of dialogue sums of per-line log-loss differences, 10,000 flips.

## Results (10 random splits, test halves)

| Model | Log-loss | Accuracy | Macro-F1 | Settings chosen |
|---|---|---|---|---|
| Prior only | 1.5438 | 46.93% | 0.091 | |
| Switch | 1.4403 | 49.28% | **0.238** | |
| Moving average | 1.4358 | 49.14% | 0.201 | n = 2 |
| **Half-life (my rule)** | **1.4217** | 49.53% | 0.215 | h = 1 line, k = 0.3 (or h = 2, k = 1) |
| Raw level, no saturation | 1.4233 | **49.66%** | 0.215 | h = 1 or 2 lines |
| Half-life in seconds | 1.4233 | 49.40% | 0.201 | h = 5 s |

| Paired log-loss difference | Mean | Splits lower | p |
|---|---|---|---|
| Half-life - switch | -0.0186 | 10 / 10 | < 0.001 on all 10 |
| Half-life - moving average | -0.0141 | 10 / 10 | ≤ 0.0002 on all 10 |
| Half-life - prior | -0.1221 | 10 / 10 | < 0.001 on all 10 |
| Half-life - raw level (saturation's share) | -0.0017 | 10 / 10 | 0.12 to 0.77, none significant |
| Seconds - lines | +0.0016 | 1 / 10 | one split p = 0.03 |

MELD's own split: half-life 1.3887 (accuracy 50.69%, macro-F1 0.230), switch 1.4032 (50.34%, 0.255), moving average 1.4072 (50.21%, 0.196); half-life against switch -0.0146 (p = 0.008), against moving average -0.0186 (p = 0.0002).

## What this shows, and what it does not

- **Supported:** in real dialogue, an emotion's influence on the next lines fades smoothly, the way a level with a half-life does, better than an on/off switch or an equal-weight window. This fits the psychology of "emotional inertia" (see `../NOVELTY.md`).
- **Not supported:** that saturation (level / (k + level)) is needed. A plain fading level does as well here.
- **Not supported:** better detection of rare emotions; the switch is better on macro-F1.
- **Limits:** MELD labels are what annotators saw in each line, not what the speaker felt; dialogues are short scenes (median 9 lines), so only short half-lives can be measured; one TV series.
