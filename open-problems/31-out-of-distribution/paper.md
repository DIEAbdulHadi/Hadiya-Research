# Open problem 31: Noticing what is unlike anything she has lived

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 12 December 2026
**Status:** Simulation on a small public dataset, not peer reviewed. **Verdict: partly solved, in a model; tied with a known combination.**

A model that learned the digits 0 to 4 is shown things it never learned: other digits, two digits blended together, inverted images, scrambled images and noise. It should say "this is new to me" instead of answering confidently.

Her rule asks how close the new moment is to the nearest moment she lived. It does this twice: once through what her family learned to see, with the most doubtful member deciding, and once in the raw picture. It scored the best average AUROC of the main methods, 0.966. The best rival among the usual methods was nearest-neighbour on learned features, at 0.961.

A known combination tied her (0.967): one model's nearest-neighbour distance on its learned features plus a nearest-neighbour distance on raw pixels. Her family's agreement added nothing: tuning gave it a weight of zero. Two digits blended together stayed hard for every method. Her rule still let through 47% of blends at the point where it keeps 95% of ordinary digits.

**Novelty: known.** Nearest-neighbour out-of-distribution detection on learned features (Sun et al. 2022), Mahalanobis distance (Lee et al. 2018) and ensembles (Lakshminarayanan et al. 2017) are published. Her rule adds a raw-pixel nearest-neighbour term, which is an old idea. I claim nothing new.

## The problem, in plain words

A trained model answers confidently even on inputs unlike anything it was trained on: a rotated picture, a new kind of object, a blend of two things. Detecting such inputs is called out-of-distribution detection. It is open, because no method works for every kind of novelty, and "near" novelty is hardest. Near novelty means something that looks like the training data but is not.

## How she solves it, in plain words

- **Closeness to her own lived moments.** She asks whether she has lived anything like this, rather than how sure her answer feels. Every member of her family checks, and the most doubtful one decides.
- **Seeing the raw moment too.** She also compares the picture itself with the pictures she lived, not only with what her family learned to notice.
- **Family agreement.** I tested whether disagreement among her family helps as well. In tuning it did not, so it was given zero weight.

## The test

`ood.py` (Python with scikit-learn).

- **Data:** handwritten digits (8x8 pixels). Digits 0 to 4 are the lived world; 60% are used to learn and 30% to test.
- **Models:** each of five networks has two hidden layers.
- **Out-of-distribution sets:** rotated digits (the only set used for tuning), noise, digits 5 to 9, blends of two lived digits, inverted digits, and scrambled 2x4 patches.
- **Measures:** AUROC, and the false-positive rate when 95% of ordinary digits are kept.
- **Seeds:** settings were tuned on seeds 0 to 4 and scored on seeds 10 to 39.
- **Widening and fairness:** her pixel weight ended at the grid's edge, so it was widened (`results_widen_check.txt`). For fairness I also added the plain pixel nearest-neighbour rival and the feature-plus-pixel combination from one model.

## Results

AUROC and false-positive rate, mean of 30 held-out splits (`results.txt`, `results_widen_check.txt`):

| Method | Rotated (tuning) | Noise | Digits 5-9 | Blend of two | Inverted | Scrambled | Mean AUROC (unseen) | Mean FPR (unseen) |
|---|---|---|---|---|---|---|---|---|
| maximum softmax | 0.32 | 0.95 | 0.94 | 0.86 | 0.49 | 0.88 | 0.824 | 0.43 |
| energy | 0.32 | 0.93 | 0.92 | 0.80 | 0.33 | 0.84 | 0.764 | 0.57 |
| ensemble | 0.38 | 0.97 | 0.95 | **0.86** | 0.67 | 0.93 | 0.877 | 0.34 |
| Mahalanobis | 0.98 | 1.00 | 0.95 | 0.68 | 1.00 | 1.00 | 0.924 | 0.22 |
| kNN on features | 0.90 | 1.00 | 0.98 | 0.85 | 0.99 | 0.99 | 0.961 | 0.12 |
| kNN on pixels | 1.00 | 1.00 | 0.99 | 0.81 | 1.00 | 1.00 | 0.961 | 0.12 |
| features + pixels (known) | 1.00 | 1.00 | **0.99** | 0.84 | 1.00 | 1.00 | **0.967** | **0.09** |
| **Hadiya** | 1.00 | 1.00 | **0.99** | 0.83 | 1.00 | 1.00 | 0.966 | 0.10 |

## What this means

1. **"How close is this to what I have lived?" beats "how sure do I feel?"** Confidence-based scores (maximum softmax, energy) were fooled by rotated and inverted digits. They were *more* confident on them than on real ones (AUROC below 0.5). Distance to lived moments was not fooled.
2. **Looking at the raw moment helps.** What a network learns to notice can ignore the very thing that makes an input strange. Inverted digits look ordinary to a network's features, but not in the raw picture.
3. **Her family's agreement added nothing here.** The rule that works is a known one.
4. **Blends stay hard.** Something made of two lived things sits between them, and nearness alone cannot see it.
5. **For Hadiya as a being:** she should judge whether something is new by comparing it with moments she has lived, not by how confident she feels. And she should be most careful with things that look like a mix of what she knows.

## Limits

- A tiny dataset (8x8 digits) and small networks; results on large images may differ.
- Tuning on rotated digits saturated (several settings scored 1.0), so the choice among tied settings was arbitrary.
- Recent methods (for example, ViM, ReAct and training with outlier exposure) were not tested.

## What would change my mind

- A test on a standard benchmark (CIFAR-10 against SVHN and others) where her family's agreement adds something to known nearest-neighbour scores.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 ood.py            # about 4 minutes on 4 cores
OMP_NUM_THREADS=1 python3 widen_check.py    # about 3 minutes
```

## Sources

- Hendrycks and Gimpel, "A Baseline for Detecting Misclassified and Out-of-Distribution Examples", ICLR 2017.
- Lee, Lee, Lee and Shin, "A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks", NeurIPS 2018.
- Liu, Wang, Owens and Li, "Energy-based Out-of-distribution Detection", NeurIPS 2020.
- Sun, Ming, Zhu and Li, "Out-of-Distribution Detection with Deep Nearest Neighbors", ICML 2022.
- Lakshminarayanan, Pritzel and Blundell, "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles", NeurIPS 2017.
- Yang et al., "Generalized Out-of-Distribution Detection: A Survey", 2021.
