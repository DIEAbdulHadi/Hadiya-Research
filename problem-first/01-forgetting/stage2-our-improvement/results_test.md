# Stage 2: our improvement on the test sets

Produced by `python3 report2.py`. Accuracy (%) after the last task, mean (SD) over seeds 0-9; differences are paired by seed.

### Seq-MNIST, Class-IL

| Buffer | Chosen on validation | Ours | CLS-ER (best published, rerun) | Ours minus CLS-ER | Ours minus DER++ | DER++ with the same additions |
|---|---|---|---|---|---|---|
| 200 | aug 1, balanced yes | 91.13 (0.43) | 88.23 (0.75) | +2.90 [+2.49, +3.32], p 6.9e-08 | +5.44 [+4.56, +6.32], p 2e-07 | 91.54; ours -0.40 [-1.06, +0.25], p 0.2 |
| 500 | aug 1, balanced no | 94.42 (0.36) | 91.91 (0.36) | +2.51 [+2.06, +2.96], p 5e-07 | +3.12 [+2.39, +3.86], p 4.7e-06 | 93.84; ours +0.57 [+0.14, +1.01], p 0.015 |
| 5120 | aug 1, balanced no | 96.26 (0.15) | 95.66 (0.16) | +0.59 [+0.46, +0.73], p 3.5e-06 | +1.62 [+1.25, +1.99], p 3.9e-06 | 95.63; ours +0.62 [+0.08, +1.16], p 0.029 |

### Rotated MNIST, Domain-IL

| Buffer | Chosen on validation | Ours | CLS-ER (best published, rerun) | Ours minus CLS-ER | Ours minus DER++ | DER++ with the same additions |
|---|---|---|---|---|---|---|
| 200 | aug 1, balanced no | 93.37 (0.60) | 92.65 (0.86) | +0.72 [+0.34, +1.10], p 0.002 | +2.91 [+1.62, +4.20], p 0.00063 | 91.08; ours +2.29 [+1.75, +2.83], p 4.7e-06 |
| 500 | aug 1, balanced no | 93.85 (0.47) | 93.50 (0.56) | +0.35 [+0.18, +0.52], p 0.0012 | +0.70 [+0.04, +1.35], p 0.039 | 93.04; ours +0.81 [+0.57, +1.05], p 3.4e-05 |
| 5120 | aug 1, balanced no | 95.11 (0.30) | 94.69 (0.31) | +0.41 [+0.33, +0.50], p 1.3e-06 | +0.39 [+0.20, +0.58], p 0.0013 | 94.97; ours +0.14 [-0.03, +0.31], p 0.1 |
