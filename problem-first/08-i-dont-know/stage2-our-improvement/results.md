# Stage 2: test results

Produced by `python3 report2.py`. Choices were made on the 5,000 held-out images only (`select2.json`); the test images were used once. AURC x1000 (lower is better), selective error (%), mean (SD) over 5 test seeds; paired t-test and Wilcoxon against the baseline of the same cost.

## One network

| Score | Chosen on validation | AURC x1000 | Error at 95% | at 90% | at 80% | at 70% | Against one_sr |
|---|---|---|---|---|---|---|---|
| one_doctor |  | 9.275 (0.139) | 5.29 | 3.48 | 1.47 | 0.53 | -0.006 [-0.033, +0.021], p 0.56, Wilcoxon 0.81 |
| one_sr | **yes** | 9.281 (0.158) | 5.27 | 3.48 | 1.46 | 0.53 | baseline |

## Three networks

| Score | Chosen on validation | AURC x1000 | Error at 95% | at 90% | at 80% | at 70% | Against ens_sr |
|---|---|---|---|---|---|---|---|
| ens_sr |  | 8.328 (0.069) | 4.90 | 3.22 | 1.19 | 0.43 | baseline |
| ens_doctor | **yes** | 8.335 (0.070) | 4.92 | 3.21 | 1.20 | 0.43 | +0.008 [-0.022, +0.038], p 0.52, Wilcoxon 0.81 |
| ens_std0.5 |  | 8.372 (0.071) | 4.92 | 3.24 | 1.22 | 0.43 | +0.045 [+0.028, +0.061], p 0.0017, Wilcoxon 0.062 |
| ens_agree |  | 8.420 (0.065) | 5.04 | 3.24 | 1.19 | 0.43 | +0.092 [+0.063, +0.122], p 0.00094, Wilcoxon 0.062 |
| ens_std1 |  | 8.454 (0.072) | 5.00 | 3.30 | 1.25 | 0.43 | +0.126 [+0.100, +0.152], p 0.00018, Wilcoxon 0.062 |
| ens_std2 |  | 8.625 (0.073) | 5.09 | 3.35 | 1.28 | 0.45 | +0.297 [+0.262, +0.332], p 1.9e-05, Wilcoxon 0.062 |
