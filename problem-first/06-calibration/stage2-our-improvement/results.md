# Stage 2: test results

Produced by `python3 cal2.py`. Fitted and chosen on the held-out 5,000 images (rotated by the same angles); the test images were used once. Mean (SD) over 5 seeds; ECE in %. The comparison column is a paired t-test on ECE over all 13 angles against one temperature fitted on clean held-out images, the stage-1 baseline of the same cost.

## One network

Held-out ECE over all 13 angles, used for the choice: ats_shift 14.41, ts_shift 14.54, ts_clean 34.44. Chosen: **ats_shift**.

| Fix | Clean ECE | Clean NLL | Shifted ECE | Shifted NLL | Shifted Brier | ECE, all 13 angles | All-angle ECE against ts_clean |
|---|---|---|---|---|---|---|---|
| ats_shift (chosen) | 18.05 (0.64) | 0.243 (0.007) | 13.89 (0.30) | 1.954 (0.012) | 0.758 (0.005) | 14.21 (0.32) | -20.24 [-21.70, -18.78], p 2.7e-06 |
| ts_shift | 20.68 (0.70) | 0.275 (0.008) | 13.74 (0.17) | 1.955 (0.011) | 0.759 (0.005) | 14.27 (0.19) | -20.18 [-21.49, -18.87], p 1.8e-06 |
| ts_clean | 0.24 (0.06) | 0.028 (0.001) | 37.31 (1.11) | 3.535 (0.067) | 0.934 (0.013) | 34.45 (1.03) | baseline |
| none | 0.31 (0.03) | 0.028 (0.001) | 40.51 (1.13) | 4.040 (0.146) | 0.965 (0.015) | 37.42 (1.05) | +2.97 [+1.82, +4.11], p 0.002 |

## Deep ensemble of 3

Held-out ECE over all 13 angles, used for the choice: ats_shift 14.26, ts_shift 14.31, ts_clean 34.37. Chosen: **ats_shift**.

| Fix | Clean ECE | Clean NLL | Shifted ECE | Shifted NLL | Shifted Brier | ECE, all 13 angles | All-angle ECE against ts_clean |
|---|---|---|---|---|---|---|---|
| ts_shift | 19.79 (0.68) | 0.262 (0.008) | 13.54 (0.32) | 1.953 (0.007) | 0.756 (0.003) | 14.02 (0.29) | -20.28 [-20.84, -19.73], p 5.7e-08 |
| ats_shift (chosen) | 16.42 (0.49) | 0.221 (0.006) | 13.88 (0.27) | 1.950 (0.005) | 0.755 (0.003) | 14.07 (0.27) | -20.23 [-20.85, -19.62], p 8.6e-08 |
| none | 0.22 (0.04) | 0.024 (0.001) | 37.05 (0.57) | 3.724 (0.074) | 0.928 (0.009) | 34.21 (0.52) | -0.09 [-0.87, +0.69], p 0.76 |
| ts_clean | 0.20 (0.06) | 0.024 (0.001) | 37.15 (0.40) | 3.739 (0.055) | 0.929 (0.006) | 34.31 (0.37) | baseline |
