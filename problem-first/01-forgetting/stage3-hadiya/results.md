# Stage 3: Hadiya's way on top of the stage-2 method

Produced by `python3 report3.py`. Final average accuracy (%) over all tasks, test seeds 0-9.

## seq-mnist

| Buffer | Chosen on validation | Validation (all settings) | Hadiya | Stage 2 | CLS-ER | Hadiya - stage 2 | Hadiya - CLS-ER |
|---|---|---|---|---|---|---|---|
| 200 | sleep 0, varied 0 | sleep 0, varied 0: 91.11, sleep 0, varied 1: 86.60, sleep 100, varied 0: 90.70, sleep 100, varied 1: 87.77, sleep 400, varied 0: 91.06, sleep 400, varied 1: 87.87 | 91.13 | 91.13 | 88.23 | +0.00 [+0.00, +0.00], p = 1 | +2.90, p = 6.9e-08 |
| 500 | sleep 400, varied 1 | sleep 0, varied 0: 93.95, sleep 0, varied 1: 93.72, sleep 100, varied 0: 93.82, sleep 100, varied 1: 93.75, sleep 400, varied 0: 93.96, sleep 400, varied 1: 94.38 | 94.05 | 94.42 | 91.91 | -0.37 [-0.95, +0.21], p = 0.18 | +2.14, p = 6.4e-05 |
| 5120 | sleep 400, varied 0 | sleep 0, varied 0: 95.75, sleep 0, varied 1: 95.80, sleep 100, varied 0: 95.85, sleep 100, varied 1: 95.88, sleep 400, varied 0: 96.33, sleep 400, varied 1: 96.30 | 96.68 | 96.26 | 95.66 | +0.42 [+0.30, +0.54], p = 2.2e-05 | +1.02, p = 3.6e-09 |

## rot-mnist

| Buffer | Chosen on validation | Validation (all settings) | Hadiya | Stage 2 | CLS-ER | Hadiya - stage 2 | Hadiya - CLS-ER |
|---|---|---|---|---|---|---|---|
| 200 | sleep 0, varied 0 | sleep 0, varied 0: 92.92, sleep 0, varied 1: 92.35, sleep 100, varied 0: 92.85, sleep 100, varied 1: 92.45, sleep 400, varied 0: 92.58, sleep 400, varied 1: 92.19 | 93.37 | 93.37 | 92.65 | +0.00 [+0.00, +0.00], p = 1 | +0.72, p = 0.002 |
| 500 | sleep 100, varied 0 | sleep 0, varied 0: 93.39, sleep 0, varied 1: 92.58, sleep 100, varied 0: 93.41, sleep 100, varied 1: 92.28, sleep 400, varied 0: 93.17, sleep 400, varied 1: 91.98 | 93.84 | 93.85 | 93.50 | -0.01 [-0.13, +0.11], p = 0.83 | +0.34, p = 0.007 |
| 5120 | sleep 0, varied 1 | sleep 0, varied 0: 94.65, sleep 0, varied 1: 94.94, sleep 100, varied 0: 94.85, sleep 100, varied 1: 94.87, sleep 400, varied 0: 94.76, sleep 400, varied 1: 94.52 | 95.32 | 95.11 | 94.69 | +0.21 [+0.11, +0.31], p = 0.00093 | +0.62, p = 2.2e-07 |

## perm-mnist

| Buffer | Chosen on validation | Validation (all settings) | Hadiya | Stage 2 | CLS-ER | Hadiya - stage 2 | Hadiya - CLS-ER |
|---|---|---|---|---|---|---|---|
| 200 | sleep 0, varied 0 | sleep 0, varied 0: 83.34, sleep 0, varied 1: 77.87, sleep 100, varied 0: 83.18, sleep 100, varied 1: 76.80, sleep 400, varied 0: 82.74, sleep 400, varied 1: 77.25 | 83.40 | 83.40 | 83.40 | +0.00 [+0.00, +0.00], p = 1 | +0.00, p = 1 |
| 500 | sleep 100, varied 0 | sleep 0, varied 0: 87.54, sleep 0, varied 1: 80.50, sleep 100, varied 0: 87.62, sleep 100, varied 1: 80.12, sleep 400, varied 0: 87.48, sleep 400, varied 1: 77.72 | 87.76 | 87.76 | 87.76 | +0.00 [-0.34, +0.35], p = 0.98 | +0.00, p = 0.98 |
| 5120 | sleep 0, varied 0 | sleep 0, varied 0: 91.44, sleep 0, varied 1: 88.44, sleep 100, varied 0: 91.38, sleep 100, varied 1: 87.64, sleep 400, varied 0: 91.27, sleep 400, varied 1: 86.63 | 91.92 | 91.92 | 91.92 | +0.00 [+0.00, +0.00], p = 1 | +0.00, p = 1 |

On Permuted MNIST stage 2 kept CLS-ER unchanged, so there the stage-2 column is CLS-ER itself.