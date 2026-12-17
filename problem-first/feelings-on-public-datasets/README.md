# Feelings as half-lives, tested on a second public dataset (GoEmotions)

**Result: the half-life rule still wins, but there is almost nothing to win here.** On Reddit threads, a comment's emotion barely follows from the emotions of the comments before it. The half-life level beats a switch and a moving average in every split, but its gain over knowing nothing about the past is tiny: 0.0028 nats per comment, against 0.1221 on MELD's dialogue.

## Why this test

My feelings rule (proof B, [`../11-feelings-half-life/`](../11-feelings-half-life/)) was tested on MELD, the dialogue of one television series. A rule about feelings should also hold, or fail clearly, on people writing to each other in public. So I ran the same test, unchanged, on a second public dataset anyone can download.

## Data

GoEmotions (Demszky et al. 2020): 58,011 Reddit comments, each labelled by several raters with 27 emotions. I map them to Ekman's six emotions plus neutral with the authors' own mapping, which gives the same seven emotions as MELD. A "dialogue" is one Reddit thread in time order, and a speaker is a comment's author. Each comment takes the emotion with the most rater votes. Comments with a tie or marked very unclear are left out (7,235), and threads need at least two labelled comments. That leaves 6,182 threads and 10,627 comments to predict.

## Results (10 random halves of the threads; test halves)

| Model | Log-loss | Accuracy | Macro-F1 |
|---|---|---|---|
| Prior only | 1.4883 | 40.03% | 0.082 |
| Switch | 1.4882 | 39.85% | 0.085 |
| Moving average | 1.4880 | 39.84% | 0.089 |
| **Half-life (my rule)** | **1.4855** | 40.00% | 0.082 |
| Raw level, no saturation | 1.4858 | 39.95% | 0.083 |
| Half-life in seconds | 1.4886 | 40.05% | 0.083 |

- **Half-life beats the switch** in 10 of 10 splits (mean -0.0026 nats; p < 0.05 in 8) and **the moving average** in 9 of 10 (-0.0025; p < 0.05 in 7).
- **But the past says very little here:** half-life against prior only is -0.0028 nats (lower in 10 of 10 splits, p < 0.05 in 9), while on MELD it was -0.1221. The switch and the moving average are no better than the prior at all.
- **Saturation adds nothing proven** (-0.0003 against the raw level; p < 0.05 in 2 of 10), as on MELD.
- **Age in seconds is worse than age in comments** in 10 of 10 splits (+0.0030).

## What it means

The half-life form is the best of the memory rules tested on both datasets. But feelings carry over strongly in a face-to-face conversation (MELD) and hardly at all between strangers' comments on Reddit, so how much the past matters depends on who is talking to whom. The rule holds; the size of the effect is set by the setting.

## Not run

- **DailyDialog** (Li et al. 2017; one emotion per line of everyday two-person dialogue) would be the best third test, but its download host could not be reached from my machine.
- **EmpatheticDialogues** (Rashkin et al. 2019) labels one emotion per conversation, not per line, so this line-by-line test does not apply; its host was also not reachable.

## Run it

```
./get_data.sh                                   # GoEmotions from Google's storage (about 42 MB)
python3 goemotions_test.py data results.json    # about 5 minutes on one CPU core
```

The test code is `../11-feelings-half-life/real-data-meld/meld_test.py`, imported unchanged.
