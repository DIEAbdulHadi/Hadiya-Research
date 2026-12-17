# Benchmark 12: loss of plasticity on Online Permuted MNIST, proof tables

300 tasks, 6,000 images each seen once, SGD step size 0.1, 5 test seeds (0-4). Plasticity = mean online accuracy over the last 60 tasks. Settings chosen on seed 100 (table at the end).

### Plasticity: online accuracy over the last 20% of tasks (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bp | 0.7871 | 0.0024 | [0.7841, 0.7901] | 5 |
| l2 | 0.8339 | 0.0007 | [0.8330, 0.8348] | 5 |
| snp | 0.8460 | 0.0006 | [0.8452, 0.8468] | 5 |
| cbp | 0.8443 | 0.0009 | [0.8432, 0.8455] | 5 |
| sleep_only | 0.8029 | 0.0016 | [0.8009, 0.8049] | 5 |
| **hadiya** | 0.8485 | 0.0004 | [0.8480, 0.8490] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bp | 0.0614 | [0.0585, 0.0643] | 5.12e-07 | 0.0625 | win |
| l2 | 0.0146 | [0.0139, 0.0153] | 4.46e-07 | 0.0625 | win |
| snp | 0.0025 | [0.0013, 0.0037] | 0.00492 | 0.0625 | win |
| cbp | 0.0042 | [0.0030, 0.0053] | 0.000573 | 0.0625 | win |
| sleep_only | 0.0456 | [0.0433, 0.0478] | 6.13e-07 | 0.0625 | win |

### Stability: accuracy on the first 10 tasks after the whole life (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bp | 0.1067 | 0.0140 | [0.0893, 0.1241] | 5 |
| l2 | 0.1077 | 0.0070 | [0.0990, 0.1163] | 5 |
| snp | 0.1001 | 0.0030 | [0.0963, 0.1038] | 5 |
| cbp | 0.1029 | 0.0084 | [0.0925, 0.1133] | 5 |
| sleep_only | 0.1669 | 0.0100 | [0.1544, 0.1794] | 5 |
| **hadiya** | 0.1603 | 0.0075 | [0.1510, 0.1696] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bp | 0.0536 | [0.0397, 0.0675] | 0.000428 | 0.0625 | win |
| l2 | 0.0526 | [0.0399, 0.0653] | 0.000326 | 0.0625 | win |
| snp | 0.0602 | [0.0512, 0.0692] | 5e-05 | 0.0625 | win |
| cbp | 0.0574 | [0.0401, 0.0747] | 0.000776 | 0.0625 | win |
| sleep_only | -0.0066 | [-0.0151, 0.0018] | 0.0946 | 0.125 | tie (not significant) |

Online accuracy over the first 20% of tasks: bp 0.8350, l2 0.8331, snp 0.8457, cbp 0.8446, sleep_only 0.8418, hadiya 0.8497

Chosen settings: bp `{'lr': 0.1}`; l2 `{'lr': 0.1, 'wd': 0.01}`; snp `{'lr': 0.1, 'shrink': 0.0001, 'noise': 0.001}`; cbp `{'lr': 0.1, 'rate': 0.0001, 'maturity': 100}`; sleep_only `{'lr': 0.1, 'night': 100}`; hadiya `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.02, 'down': 0.02}`

## Settings chosen on the validation life (seed 100)

| Method | Setting | Plasticity (last 20%) | Stability (first 10 tasks) |
|---|---|---|---|
| bp | `{'lr': 0.1}` | 0.7849 | 0.1171 |
| l2 | `{'lr': 0.1, 'wd': 0.0001}` | 0.8127 | 0.1187 |
| l2 | `{'lr': 0.1, 'wd': 0.001}` | 0.8282 | 0.1110 |
| l2 | `{'lr': 0.1, 'wd': 0.01}` | 0.8332 | 0.1102 |
| snp | `{'lr': 0.1, 'shrink': 1e-05, 'noise': 0.0001}` | 0.8134 | 0.1268 |
| snp | `{'lr': 0.1, 'shrink': 1e-05, 'noise': 0.001}` | 0.7598 | 0.1143 |
| snp | `{'lr': 0.1, 'shrink': 0.0001, 'noise': 0.0001}` | 0.8357 | 0.1085 |
| snp | `{'lr': 0.1, 'shrink': 0.0001, 'noise': 0.001}` | 0.8472 | 0.1004 |
| cbp | `{'lr': 0.1, 'rate': 1e-05, 'maturity': 100}` | 0.8199 | 0.1127 |
| cbp | `{'lr': 0.1, 'rate': 0.0001, 'maturity': 100}` | 0.8452 | 0.1092 |
| cbp | `{'lr': 0.1, 'rate': 0.001, 'maturity': 100}` | 0.8426 | 0.1175 |
| sleep_only | `{'lr': 0.1, 'night': 25}` | 0.8018 | 0.1729 |
| sleep_only | `{'lr': 0.1, 'night': 100}` | 0.8042 | 0.1718 |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.0, 'down': 0.0}` | 0.8466 | 0.1642 |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.0, 'down': 0.02}` | 0.8482 | 0.1751 |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.02, 'down': 0.0}` | 0.8470 | 0.1676 |
| hadiya | `{'lr': 0.1, 'night': 25, 'silent': 0.01, 'renew': 0.02, 'down': 0.02}` | 0.8484 | 0.1825 |
| hadiya | `{'lr': 0.1, 'night': 100, 'silent': 0.01, 'renew': 0.0, 'down': 0.0}` | 0.8461 | 0.1746 |
| hadiya | `{'lr': 0.1, 'night': 100, 'silent': 0.01, 'renew': 0.0, 'down': 0.02}` | 0.8464 | 0.1893 |
| hadiya | `{'lr': 0.1, 'night': 100, 'silent': 0.01, 'renew': 0.02, 'down': 0.0}` | 0.8459 | 0.1417 |
| hadiya | `{'lr': 0.1, 'night': 100, 'silent': 0.01, 'renew': 0.02, 'down': 0.02}` | 0.8449 | 0.1628 |
