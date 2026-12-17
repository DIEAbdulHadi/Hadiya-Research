# Problem 27, stage 1: results

Produced by `python3 report.py`. Seeds 0-4; mean (SD), in %. (Seeds 5-9 of the STRIP setting were added later for stage 3 and are in `runs.json`.)

## STRIP setting (Gao et al. 2019)

| Measure | Mine | Paper |
|---|---|---|
| Clean accuracy | 99.03 (0.12) | 98.86 |
| Attack success | 99.15 (0.32) | 99.86 |

| Target FRR | Measured FRR | FAR (mine) | FAR (paper) | FAR per seed |
|---|---|---|---|---|
| 3% | 2.68 (0.38) | 1.24 (0.96) | 0.75 | 2.40, 2.15, 0.45, 0.45, 0.75 |
| 2% | 1.45 (0.39) | 1.57 (1.24) | 1.10 | 3.15, 2.65, 0.45, 0.60, 1.00 |
| 1% | 0.43 (0.25) | 3.66 (4.11) | 1.85 | 10.45, 4.65, 0.80, 1.00, 1.40 |

## Activation clustering setting (Chen et al. 2019)

| Measure | Mine, ICA (as the paper describes) | Mine, PCA to 10 dimensions instead | Paper |
|---|---|---|---|
| Clean accuracy | 99.06 (0.13) | | |
| Attack success | 98.09 (0.29) | | |
| Detection accuracy | 76.24 (16.00) | 99.95 (0.05) | 99.97 |
| Detection F1 | 45.37 (24.90) | 99.77 (0.27) | 99.96 |
| Poisoned images caught | 77.64 (20.63) | 99.98 (0.02) |  |
| Clean images flagged | 23.92 (15.67) | 0.05 (0.06) |  |