# Stage 2: adversarial examples on MNIST, eps = 0.3

Produced by `python3 report2.py`. Accuracy (%), mean (SD) over 5 seeds.

## Choice on held-out data (PGD-40 on 1,000 of the 5,000 held-out training images)

| Candidate | Held-out PGD-40 |
|---|---|
| PGD adversarial training (stage 1, rerun) | 90.90 |
| ... with weight averaging | 90.36 |
| ... with the attack budget ramped up **(chosen)** | 92.44 |
| ... ramped up, with weight averaging | 90.06 |

## Test numbers (attacks on the first 1,000 test images)

| Candidate | Clean (10,000) | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| PGD adversarial training (stage 1, rerun) | 98.05 (0.18) | 92.42 (1.63) | 88.78 (2.37) | 85.40 (3.48) |
| ... with weight averaging | 97.77 (0.31) | 90.70 (1.25) | 88.10 (1.33) | 83.96 (2.10) |
| ... with the attack budget ramped up | 98.46 (0.10) | 93.12 (0.98) | 90.54 (0.99) | 87.18 (1.34) |
| ... ramped up, with weight averaging | 98.35 (0.12) | 90.82 (0.51) | 88.08 (0.64) | 84.04 (0.22) |

## The chosen candidate against PGD adversarial training (paired by seed)

- **Clean (10,000):** +0.41 points [+0.12, +0.70], p = 0.018
- **FGSM:** +0.70 points [-0.27, +1.67], p = 0.11
- **PGD-40:** +1.76 points [-0.28, +3.80], p = 0.075
- **PGD-100, 2 restarts:** +1.78 points [-1.23, +4.79], p = 0.18