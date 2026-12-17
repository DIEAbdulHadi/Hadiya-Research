# Stage 3: Hadiya's oddness in the temperature

Produced by `python3 report3.py`. ECE in %, mean (SD) over 5 seeds; paired t-tests by seed.

## One network

Held-out ECE over all 13 angles: both_shift 10.37, odd_shift 10.56, ats_shift 14.41. Chosen: **both_shift**.

| Fix | Clean ECE | Shifted ECE | Shifted NLL | ECE, all 13 angles |
|---|---|---|---|---|
| odd_shift | 10.20 (0.59) | 10.60 (0.46) | 1.902 (0.013) | 10.57 (0.47) |
| both_shift (chosen) | 10.79 (0.72) | 10.32 (0.38) | 1.899 (0.012) | 10.36 (0.40) |
| ats_shift | 18.05 (0.64) | 13.89 (0.30) | 1.954 (0.012) | 14.21 (0.32) |
| ts_clean | 0.24 (0.06) | 37.31 (1.11) | 3.535 (0.067) | 34.45 (1.03) |

- **odd_shift minus stage 2 (ats_shift), all ECE:** -3.64 [-4.13, -3.15], p = 3.3e-05
- **odd_shift minus stage 2 (ats_shift), clean ECE:** -7.84 [-8.36, -7.33], p = 1.9e-06
- **odd_shift minus stage 2 (ats_shift), shifted ECE:** -3.29 [-3.78, -2.79], p = 5.1e-05
- **both_shift minus stage 2 (ats_shift), all ECE:** -3.86 [-4.32, -3.39], p = 2e-05
- **both_shift minus stage 2 (ats_shift), clean ECE:** -7.26 [-7.85, -6.66], p = 4.5e-06
- **both_shift minus stage 2 (ats_shift), shifted ECE:** -3.57 [-4.03, -3.12], p = 2.7e-05

## Deep ensemble of 3

Held-out ECE over all 13 angles: both_shift 10.82, odd_shift 11.06, ats_shift 14.26. Chosen: **both_shift**.

| Fix | Clean ECE | Shifted ECE | Shifted NLL | ECE, all 13 angles |
|---|---|---|---|---|
| odd_shift | 10.06 (0.23) | 11.18 (0.35) | 1.904 (0.003) | 11.09 (0.33) |
| both_shift (chosen) | 10.69 (0.15) | 10.87 (0.33) | 1.901 (0.004) | 10.85 (0.32) |
| ats_shift | 16.42 (0.49) | 13.88 (0.27) | 1.950 (0.005) | 14.07 (0.27) |
| ts_clean | 0.20 (0.06) | 37.15 (0.40) | 3.739 (0.055) | 34.31 (0.37) |

- **odd_shift minus stage 2 (ats_shift), all ECE:** -2.98 [-3.51, -2.45], p = 9.9e-05
- **odd_shift minus stage 2 (ats_shift), clean ECE:** -6.36 [-7.01, -5.71], p = 1.1e-05
- **odd_shift minus stage 2 (ats_shift), shifted ECE:** -2.70 [-3.27, -2.13], p = 0.00019
- **both_shift minus stage 2 (ats_shift), all ECE:** -3.22 [-3.80, -2.64], p = 0.0001
- **both_shift minus stage 2 (ats_shift), clean ECE:** -5.73 [-6.33, -5.14], p = 1.2e-05
- **both_shift minus stage 2 (ats_shift), shifted ECE:** -3.01 [-3.62, -2.40], p = 0.00016
