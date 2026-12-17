# Open problem 6, calibration: where the field stands (read 13 December 2026)

A network is calibrated when its confidence matches how often it is right: of all the answers it gives with 80% confidence, about 80% should be correct. Modern networks are usually overconfident, and they get worse when the data moves away from what they were trained on.

## The leading methods

| Method | Paper | Idea |
|---|---|---|
| Temperature scaling | Guo et al. (2017, ICML, "On Calibration of Modern Neural Networks") | after training, divide the logits by one number T, fitted on held-out data; the simplest and best of the after-training fixes they compared |
| Deep ensembles | Lakshminarayanan et al. (2017) | average several independently trained networks |
| Label smoothing | Szegedy et al. (2016); Mueller, Kornblith and Hinton (2019) | train toward slightly softened targets |
| Focal loss | Mukhoti et al. (2020, NeurIPS) | down-weight examples the network already gets right; they recommend it together with temperature scaling |
| Mixup | Zhang et al. (2018); Thulasidasan et al. (2019, NeurIPS) | train on blends of two images and their labels |

## The benchmark

Ovadia et al. (2019, NeurIPS, "Can You Trust Your Model's Uncertainty?") trained on MNIST and tested on the test images rotated step by step up to 180 degrees, among other shifts. Their findings, which this stage checks:

1. Calibration gets worse as the shift grows, for every method.
2. Temperature scaling works on data like the training data, but does not protect calibration under shift.
3. Deep ensembles hold up best under shift.

Their MNIST results are given in figures, not tables, so the comparison here is with these findings and their direction, not with exact numbers.

## What I can test here

Rotated MNIST is small enough for this machine. Stage 1 trains the same small CNN with each method, 5 seeds each, and scores ECE (15 bins), log-likelihood, Brier score and accuracy at 13 angles from 0 to 180 degrees.
