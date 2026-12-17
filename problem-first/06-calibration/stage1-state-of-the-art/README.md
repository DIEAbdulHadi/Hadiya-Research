# Problem 6, stage 1: the field's best ways of keeping confidence honest, under rotation

A calibrated network is right about as often as it says it is. I rebuilt six leading methods and ran them on Ovadia et al. (2019)'s rotated-MNIST benchmark: train on MNIST, then test on the test images rotated step by step from 0 to 180 degrees.

## Setup

- **Data:** MNIST, 55,000 training images, 5,000 held out (for temperature scaling), the 10,000 test images at 13 angles (0, 15, ..., 180 degrees).
- **Network:** the small CNN of problem 8, SGD with momentum 0.9, learning rate 0.05 halved every 2 epochs, 6 epochs, batch 64. The same for every method.
- **Methods, with the settings their papers use (not tuned here):** plain cross-entropy; temperature scaling (Guo et al. 2017); deep ensemble of 3 (Lakshminarayanan et al. 2017); label smoothing 0.1 (Mueller, Kornblith and Hinton 2019); focal loss with gamma 3, alone and with temperature scaling (Mukhoti et al. 2020); mixup with alpha 0.2 (Thulasidasan et al. 2019).
- **Scores:** ECE with 15 bins, log-likelihood (NLL), Brier score and accuracy. "Clean" is the unrotated test set; "shifted" is the mean over the 12 rotations. 5 seeds.

## Results

| Method | Clean ECE | Clean accuracy | Shifted ECE | Shifted NLL | Shifted Brier |
|---|---|---|---|---|---|
| Label smoothing 0.1 | 9.20 (0.68) | 99.13 | **19.54** (0.48) | **2.018** | **0.761** |
| Focal loss, gamma 3 | 3.07 (0.21) | 99.02 | 26.87 (0.31) | 2.700 | 0.843 |
| Mixup, alpha 0.2 | 0.83 (0.18) | 98.96 | 33.09 (0.76) | 3.026 | 0.893 |
| Deep ensemble of 3 | 0.22 (0.04) | 99.19 | 37.05 (0.57) | 3.724 | 0.928 |
| Temperature scaling | 0.24 (0.06) | 99.14 | 37.30 (1.11) | 3.536 | 0.934 |
| Plain cross-entropy | 0.31 (0.03) | 99.14 | 40.51 (1.13) | 4.041 | 0.965 |
| Focal loss + temperature scaling | **0.21** (0.09) | 99.02 | 41.20 (0.49) | 4.487 | 0.978 |

ECE and accuracy in %; mean (standard deviation) over 5 seeds. Full table with paired tests, and ECE and accuracy at every angle: [`results.md`](results.md).

## What this shows

1. **Every method loses calibration under rotation,** as Ovadia et al. found. At 90 degrees, where accuracy falls to 15-18%, even the best method has an ECE of 28%.
2. **Temperature scaling fixes clean data, not shift,** as Ovadia et al. found. On clean images it is as good as anything (0.24); under rotation it improves on plain training by only 3.2 points (37.30 against 40.51, p = 0.002).
3. **The deep ensemble does not stand out here.** It beats plain training under rotation (by 3.5 points, p = 0.001) but ties temperature scaling (37.05 against 37.30, p = 0.66). Ovadia et al. found ensembles the most robust under shift; with three members and short training, that advantage does not show at this size.
4. **The methods that soften training hold up best under shift, and pay for it on clean data.** Label smoothing has the best shifted ECE (19.54) and the worst clean ECE (9.20, it is under-confident there). Focal loss and mixup sit in between.
5. **Focal loss loses its advantage once it is temperature-scaled.** The temperature fitted on clean data undoes the softening, so focal loss plus temperature scaling is the worst under shift (41.20 against 26.87 without it, p = 3e-07), although Mukhoti et al. recommend the pair for clean data.

**No method is calibrated both on clean data and under shift.** That trade-off is what stage 2 looks at.

## How this compares with the published numbers

Ovadia et al. give their rotated-MNIST results as figures, not tables, so the check is on direction: findings 1 and 2 agree; finding 3 (ensembles most robust) does not show with three small members. Label smoothing, focal loss and mixup were not in their comparison.

## Reproduce

```
python3 cal.py       # 30 networks (about 70 minutes on 4 CPU cores); saves their outputs to logits/
python3 report.py    # writes results.md and metrics.json
```

The saved outputs (`logits/`, about 100 MB) are not in the repository; `cal.py` rebuilds them. Every per-seed score is in [`metrics.json`](metrics.json) and the run log in [`runs.json`](runs.json).
