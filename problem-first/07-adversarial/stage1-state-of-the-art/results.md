# Stage 1: adversarial examples on MNIST, eps = 0.3

Produced by `python3 report.py`. Accuracy (%), mean (SD) over 5 seeds; attacks on the first 1,000 test images.

| Method | Clean (10,000) | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| Plain training | 98.93 (0.08) | 21.52 (3.24) | 0.18 (0.25) | 0.04 (0.09) |
| PGD adversarial training (Madry et al. 2018) | 98.05 (0.18) | 92.42 (1.63) | 88.78 (2.37) | 85.40 (3.48) |
| TRADES, beta 6 (Zhang et al. 2019) | 94.81 (0.41) | 82.46 (1.14) | 78.82 (1.53) | 73.74 (2.06) |

## TRADES against PGD adversarial training (paired by seed)

- **Clean (10,000):** -3.25 points [-3.92, -2.58], p = 0.00018
- **FGSM:** -9.96 points [-11.90, -8.02], p = 0.00014
- **PGD-40:** -9.96 points [-13.29, -6.63], p = 0.0012
- **PGD-100, 2 restarts:** -11.66 points [-17.43, -5.89], p = 0.005