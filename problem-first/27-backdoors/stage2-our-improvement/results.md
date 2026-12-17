# Problem 27, stages 2 and 3: results

Produced by `python3 report.py`. Test: 10 STRIP models of stage 1 (seeds 0-4 planned; seeds 5-9 added after seeing that stage 3 was lower on all of seeds 0-4 but not significant, with every choice unchanged) (square trigger, target 7), 2,000 clean and 2,000 triggered test images each. Thresholds from 2,000 held-out benign images only. Choices fixed on the validation backdoor (4x4 checkerboard, target 2, attack success 99.74%): stage 2 = **both**, stage 3 = **both+mem0.5**; second stage-3 variant = **entropy+mem1**.

## Validation (one model)

| Score | FAR at FRR 2% | Measured FRR |
|---|---|---|
| strip_normal | 0.60 | 1.40 |
| entropy | 0.35 | 2.65 |
| stability | 0.35 | 1.60 |
| both | 0.35 | 1.55 |
| both+mem0.5 | 0.30 | 1.65 |
| both+mem1 | 0.30 | 1.90 |
| both+mem2 | 0.30 | 2.40 |
| both+mem4 | 0.30 | 3.85 |
| entropy+mem0.5 | 0.30 | 2.55 |
| entropy+mem1 | 0.25 | 2.85 |
| entropy+mem2 | 0.25 | 3.35 |
| entropy+mem4 | 0.30 | 3.40 |

## Target FRR 3%: triggered images let through (FAR) and clean images refused (FRR), mean (SD) over 10 seeds, %

| Score | FAR | Measured FRR | FAR per seed |
|---|---|---|---|
| STRIP, normal fit (stage 1, as in the paper) | 0.83 (0.81) | 2.59 (0.40) | 2.40, 2.15, 0.45, 0.45, 0.75, 1.05, 0.35, 0.30, 0.20, 0.15 |
| STRIP score, empirical threshold | 0.80 (0.78) | 2.66 (0.23) | 2.30, 2.10, 0.45, 0.50, 0.70, 1.00, 0.35, 0.30, 0.20, 0.15 |
| stage 2: both | 1.08 (0.67) | 2.05 (0.20) | 1.65, 2.55, 0.60, 0.80, 1.15, 1.00, 1.50, 0.50, 0.30, 0.75 |
| stage 3: both + Hadiya's memory, w = 0.5 | 0.94 (0.49) | 2.15 (0.27) | 1.30, 1.85, 0.50, 0.75, 1.05, 0.95, 1.50, 0.50, 0.30, 0.75 |
| stage 3, second variant: STRIP score + Hadiya's memory, w = 1 | 0.54 (0.45) | 3.02 (0.19) | 1.10, 1.45, 0.35, 0.20, 0.60, 0.85, 0.25, 0.25, 0.20, 0.15 |

- **stage 2 minus STRIP score (FAR):** +0.27 points [-0.06, +0.61], p = 0.092
- **stage 3 minus stage 2 (FAR):** -0.13 points [-0.30, +0.03], p = 0.09
- **stage 3 minus STRIP score (FAR):** +0.14 points [-0.26, +0.54], p = 0.45
- **second variant minus STRIP score (FAR):** -0.26 points [-0.54, +0.01], p = 0.055
- **STRIP score with an empirical threshold minus the paper's normal fit (FAR):** -0.02 points [-0.05, +0.01], p = 0.17

## Target FRR 2%: triggered images let through (FAR) and clean images refused (FRR), mean (SD) over 10 seeds, %

| Score | FAR | Measured FRR | FAR per seed |
|---|---|---|---|
| STRIP, normal fit (stage 1, as in the paper) | 1.09 (1.00) | 1.46 (0.34) | 3.15, 2.65, 0.45, 0.60, 1.00, 1.15, 0.80, 0.40, 0.25, 0.40 |
| STRIP score, empirical threshold | 0.96 (0.91) | 1.82 (0.16) | 2.60, 2.60, 0.50, 0.60, 0.90, 1.10, 0.45, 0.40, 0.25, 0.20 |
| stage 2: both | 1.15 (0.74) | 1.46 (0.14) | 2.00, 2.70, 0.60, 0.95, 1.15, 1.05, 1.50, 0.50, 0.30, 0.75 |
| stage 3: both + Hadiya's memory, w = 0.5 | 0.96 (0.53) | 1.49 (0.18) | 1.30, 2.05, 0.50, 0.75, 1.05, 0.95, 1.50, 0.50, 0.30, 0.75 |
| stage 3, second variant: STRIP score + Hadiya's memory, w = 1 | 0.61 (0.45) | 1.91 (0.24) | 1.10, 1.55, 0.35, 0.35, 0.70, 0.85, 0.45, 0.30, 0.20, 0.20 |

- **stage 2 minus STRIP score (FAR):** +0.19 points [-0.11, +0.49], p = 0.19
- **stage 3 minus stage 2 (FAR):** -0.18 points [-0.38, +0.01], p = 0.056
- **stage 3 minus STRIP score (FAR):** +0.00 points [-0.44, +0.45], p = 0.98
- **second variant minus STRIP score (FAR):** -0.35 points [-0.72, +0.01], p = 0.053
- **STRIP score with an empirical threshold minus the paper's normal fit (FAR):** -0.12 points [-0.26, +0.01], p = 0.068

## Target FRR 1%: triggered images let through (FAR) and clean images refused (FRR), mean (SD) over 10 seeds, %

| Score | FAR | Measured FRR | FAR per seed |
|---|---|---|---|
| STRIP, normal fit (stage 1, as in the paper) | 2.30 (3.11) | 0.43 (0.19) | 10.45, 4.65, 0.80, 1.00, 1.40, 1.60, 1.20, 0.50, 0.50, 0.85 |
| STRIP score, empirical threshold | 1.25 (1.09) | 0.88 (0.28) | 3.10, 3.40, 0.80, 0.75, 1.05, 1.20, 0.80, 0.50, 0.45, 0.40 |
| stage 2: both | 1.36 (1.01) | 0.85 (0.20) | 2.65, 3.55, 0.65, 1.00, 1.30, 1.20, 1.50, 0.60, 0.35, 0.75 |
| stage 3: both + Hadiya's memory, w = 0.5 | 1.01 (0.61) | 0.82 (0.16) | 1.45, 2.35, 0.55, 0.75, 1.05, 0.95, 1.50, 0.50, 0.30, 0.75 |
| stage 3, second variant: STRIP score + Hadiya's memory, w = 1 | 0.70 (0.52) | 1.08 (0.29) | 1.20, 1.90, 0.35, 0.40, 0.70, 0.85, 0.70, 0.30, 0.25, 0.30 |

- **stage 2 minus STRIP score (FAR):** +0.11 points [-0.11, +0.33], p = 0.3
- **stage 3 minus stage 2 (FAR):** -0.34 points [-0.67, -0.01], p = 0.046
- **stage 3 minus STRIP score (FAR):** -0.23 points [-0.71, +0.25], p = 0.31
- **second variant minus STRIP score (FAR):** -0.55 points [-1.00, -0.10], p = 0.021
- **STRIP score with an empirical threshold minus the paper's normal fit (FAR):** -1.05 points [-2.65, +0.55], p = 0.17