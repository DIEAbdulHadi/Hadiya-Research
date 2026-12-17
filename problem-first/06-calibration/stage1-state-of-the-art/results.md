# Stage 1: calibration on rotated MNIST

Produced by `python3 report.py`. Mean (SD) over 5 seeds. ECE in %, accuracy in %. Clean: unrotated test images. Shifted: mean over rotations of 15 to 180 degrees. The last two columns compare ECE with the best method in that column (paired t-test).

| Method | Clean ECE | Clean NLL | Clean Brier | Clean accuracy | Shifted ECE | Shifted NLL | Shifted Brier | Shifted accuracy | Clean ECE against the best | Shifted ECE against the best |
|---|---|---|---|---|---|---|---|---|---|---|
| Label smoothing 0.1 (Mueller et al. 2019) | 9.20 (0.68) | 0.122 (0.008) | 0.028 (0.002) | 99.13 (0.03) | 19.54 (0.48) | 2.018 (0.024) | 0.761 (0.006) | 41.15 (0.35) | +8.99, p 1e-05 | best |
| Focal loss, gamma 3 (Mukhoti et al. 2020) | 3.07 (0.21) | 0.056 (0.003) | 0.019 (0.001) | 99.02 (0.06) | 26.87 (0.31) | 2.700 (0.055) | 0.843 (0.007) | 38.80 (0.46) | +2.86, p 1.4e-06 | +7.33, p 1.4e-06 |
| Mixup, alpha 0.2 (Thulasidasan et al. 2019) | 0.83 (0.18) | 0.035 (0.001) | 0.015 (0.001) | 98.96 (0.10) | 33.09 (0.76) | 3.026 (0.065) | 0.893 (0.009) | 39.28 (0.57) | +0.62, p 0.0026 | +13.54, p 9.4e-07 |
| Deep ensemble of 3 (Lakshminarayanan et al. 2017) | 0.22 (0.04) | 0.024 (0.001) | 0.012 (0.000) | 99.19 (0.06) | 37.05 (0.57) | 3.724 (0.074) | 0.928 (0.009) | 40.38 (0.53) | +0.00, p 0.94 | +17.50, p 1.2e-07 |
| Temperature scaling (Guo et al. 2017) | 0.24 (0.06) | 0.028 (0.001) | 0.014 (0.001) | 99.14 (0.08) | 37.30 (1.11) | 3.536 (0.067) | 0.934 (0.013) | 39.75 (0.58) | +0.02, p 0.64 | +17.76, p 6.5e-06 |
| Plain cross-entropy | 0.31 (0.03) | 0.028 (0.001) | 0.014 (0.001) | 99.14 (0.08) | 40.51 (1.13) | 4.041 (0.147) | 0.965 (0.015) | 39.75 (0.58) | +0.09, p 0.15 | +20.97, p 8e-07 |
| Focal loss + temperature scaling (Mukhoti et al. 2020) | 0.21 (0.09) | 0.029 (0.002) | 0.015 (0.001) | 99.02 (0.06) | 41.20 (0.49) | 4.487 (0.157) | 0.978 (0.009) | 38.80 (0.46) | best | +21.65, p 2e-07 |

## ECE (%) at each angle

| Method | 0° | 15° | 30° | 45° | 60° | 75° | 90° | 105° | 120° | 135° | 150° | 165° | 180° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Label smoothing 0.1 (Mueller et al. 2019) | 9.2 | 16.9 | 21.1 | 10.1 | 7.9 | 19.0 | 28.0 | 28.0 | 26.1 | 19.3 | 16.1 | 17.8 | 24.4 |
| Focal loss, gamma 3 (Mukhoti et al. 2020) | 3.1 | 7.3 | 8.0 | 5.7 | 21.6 | 32.7 | 41.6 | 39.9 | 37.4 | 31.4 | 28.8 | 31.6 | 36.7 |
| Mixup, alpha 0.2 (Thulasidasan et al. 2019) | 0.8 | 3.7 | 2.4 | 12.7 | 30.4 | 40.6 | 49.9 | 49.4 | 47.9 | 40.9 | 37.2 | 38.2 | 43.9 |
| Deep ensemble of 3 (Lakshminarayanan et al. 2017) | 0.2 | 0.5 | 3.4 | 18.1 | 34.5 | 45.3 | 53.7 | 54.3 | 52.5 | 45.7 | 42.8 | 45.3 | 48.5 |
| Temperature scaling (Guo et al. 2017) | 0.2 | 0.5 | 3.7 | 18.3 | 34.9 | 45.8 | 54.7 | 54.1 | 52.6 | 45.9 | 42.5 | 45.2 | 49.5 |
| Plain cross-entropy | 0.3 | 0.6 | 5.7 | 21.9 | 39.2 | 50.2 | 58.6 | 58.1 | 56.5 | 49.7 | 46.0 | 48.0 | 51.6 |
| Focal loss + temperature scaling (Mukhoti et al. 2020) | 0.2 | 0.4 | 5.2 | 23.2 | 41.3 | 53.0 | 60.7 | 59.5 | 56.4 | 50.4 | 46.8 | 47.6 | 49.8 |

## Accuracy (%) at each angle

| Method | 0° | 15° | 30° | 45° | 60° | 75° | 90° | 105° | 120° | 135° | 150° | 165° | 180° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Label smoothing 0.1 (Mueller et al. 2019) | 99.1 | 97.8 | 86.9 | 60.0 | 34.5 | 21.7 | 17.7 | 16.2 | 19.7 | 27.7 | 33.9 | 38.0 | 39.7 |
| Focal loss, gamma 3 (Mukhoti et al. 2020) | 99.0 | 97.2 | 83.7 | 54.7 | 30.9 | 18.2 | 14.9 | 15.3 | 18.9 | 26.0 | 32.1 | 35.9 | 37.6 |
| Mixup, alpha 0.2 (Thulasidasan et al. 2019) | 99.0 | 97.1 | 84.2 | 56.1 | 31.6 | 20.0 | 16.3 | 14.8 | 18.0 | 26.1 | 32.6 | 36.4 | 38.1 |
| Deep ensemble of 3 (Lakshminarayanan et al. 2017) | 99.2 | 97.7 | 85.6 | 57.7 | 33.4 | 21.2 | 17.6 | 16.8 | 19.8 | 27.3 | 33.5 | 36.4 | 37.5 |
| Temperature scaling (Guo et al. 2017) | 99.1 | 97.3 | 84.1 | 55.9 | 32.0 | 20.5 | 17.2 | 16.6 | 19.5 | 26.9 | 33.5 | 36.5 | 37.1 |
| Plain cross-entropy | 99.1 | 97.3 | 84.1 | 55.9 | 32.0 | 20.5 | 17.2 | 16.6 | 19.5 | 26.9 | 33.5 | 36.5 | 37.1 |
| Focal loss + temperature scaling (Mukhoti et al. 2020) | 99.0 | 97.2 | 83.7 | 54.7 | 30.9 | 18.2 | 14.9 | 15.3 | 18.9 | 26.0 | 32.1 | 35.9 | 37.6 |