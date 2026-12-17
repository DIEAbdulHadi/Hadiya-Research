# Stage 1: loss of plasticity, Permuted MNIST, 500 tasks

Produced by `python3 report.py` from `test.json`. Online accuracy (%), mean (SD) over 5 test seeds.

| Method | Setting (chosen on seeds 100-102) | All 500 tasks | Last 50 tasks | Drop, first 50 to last 50 | Against the best, all tasks |
|---|---|---|---|---|---|
| L2 Init (Kumar et al. 2023) | lam 0.001, lr 0.001 | 88.45 (0.12) | 88.50 (0.05) | -0.31 | best |
| ReDo (Sokar et al. 2023) | T 625, lr 0.001, tau 0.1 | 87.82 (0.11) | 87.91 (0.08) | -0.35 | -0.63, p 9e-05 |
| L2 toward zero | lam 0.001, lr 0.001 | 87.79 (0.11) | 87.84 (0.11) | -0.19 | -0.67, p 1.7e-05 |
| Continual backprop (Dohare et al. 2024) | lr 0.001, rho 0.003 | 87.60 (0.08) | 87.66 (0.11) | -0.26 | -0.86, p 8e-06 |
| Shrink and perturb (Ash and Adams 2020) | lr 0.001, p 0.9999, sigma 0.001 | 86.76 (0.10) | 86.74 (0.12) | 0.03 | -1.69, p 2.9e-08 |
| Layer norm + L2 (Lyle et al. 2024) | lam 0.0001, lr 0.001 | 85.72 (0.24) | 85.28 (0.39) | 1.78 | -2.74, p 3.4e-06 |
| Concatenated ReLU | lr 0.001 | 85.26 (0.17) | 84.69 (0.21) | 2.37 | -3.20, p 2e-07 |
| Layer norm | lr 0.001 | 80.57 (0.22) | 76.93 (0.35) | 9.42 | -7.88, p 7.7e-08 |
| Adam (baseline) | lr 0.001 | 78.68 (0.15) | 75.02 (0.12) | 9.33 | -9.77, p 5.2e-09 |