# Problem 8, stage 2: trying to beat the best way of saying "I don't know"

Stage 1 found the deep ensemble best, and among single networks plain softmax response as good as anything trained specially for refusing. Here I tried to improve the refusal score itself, at the same training cost as each baseline.

## What I tried

Every candidate was scored on the 5,000 held-out images (6 new networks: seeds 100 to 105, two ensembles of 3). Only the candidate with the lowest AURC there went forward. The test images were used once.

| Idea | One network | Three networks |
|---|---|---|
| Softmax response, the baseline | yes | yes |
| DOCTOR score (sum of squared probabilities) | yes | yes |
| Penalise disagreement: top probability minus 0.5, 1 or 2 times its spread across ensemble members | | yes |
| Agreement first: answer first where all members agree | | yes |
| Shifted copies: average the network over the image and four copies moved by one pixel, then any of the scores above | yes | yes |

## Result on validation

The shifted copies lost everywhere, and lost clearly. For one network, softmax response 8.71 against 9.17 with shifted copies (AURC x1000); for three networks, 7.78 against 8.40. The networks were trained without shifts, so a one-pixel move costs accuracy and the averaging cannot win it back. Because they lost on validation, the test networks were not retrained for them.

The choices were softmax response for one network (the baseline itself) and DOCTOR for three networks (7.760 against 7.784 for softmax response, a margin too small to mean anything).

## Result on the test set

| | Score | AURC x1000 | Against the baseline |
|---|---|---|---|
| One network | softmax response (chosen; the baseline) | 9.281 (0.158) | |
| | DOCTOR | 9.275 (0.139) | -0.006 [-0.033, +0.021], p = 0.56 |
| Three networks | softmax response (baseline) | 8.328 (0.069) | |
| | DOCTOR (chosen) | 8.335 (0.070) | +0.008 [-0.022, +0.038], p = 0.52 |
| | disagreement penalty 0.5 | 8.372 (0.071) | +0.045 [+0.028, +0.061], p = 0.0017 (worse) |
| | agreement first | 8.420 (0.065) | +0.092 [+0.063, +0.122], p = 0.00094 (worse) |
| | disagreement penalty 1 | 8.454 (0.072) | +0.126 [+0.100, +0.152], p = 0.00018 (worse) |
| | disagreement penalty 2 | 8.625 (0.073) | +0.297 [+0.262, +0.332], p = 1.9e-05 (worse) |

Mean (standard deviation) over 5 test seeds; difference from the baseline with its 95% interval and paired t-test p-value. Full table with errors at each coverage: [`results.md`](results.md).

## What this shows

**No improvement.** Nothing I tried beats softmax response on the same networks. The averaged probability of an ensemble already carries the members' disagreement; subtracting it again counts it twice and makes things worse, the harder the more weight it gets. This is a negative result and it stays in the record as one.

The way forward is not a cleverer score but a better trained network or a cheaper ensemble: the ensemble's 0.95 lead in stage 1 comes from three times the training.

## Reproduce

```
python3 sel2.py val     # 6 networks on the held-out images, with their shifted copies
python3 report2.py      # chooses on validation, scores the test set from stage 1's saved networks, writes results.md
```

Raw results: [`select2.json`](select2.json), [`test2.json`](test2.json), [`train_val.json`](train_val.json).
