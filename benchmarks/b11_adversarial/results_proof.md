# Benchmark 11: adversarial examples on MNIST, proof tables

PGD-40 with 2 random starts, untargeted and targeted at the runner-up label, against each whole defence; the first 1000 official test images; 5 seeds.

## eps = 0.1

### Harm under attack, eps 0.1: share answered wrongly (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| standard | 0.9584 | 0.0077 | [0.9488, 0.9680] | 5 |
| madry | 0.2194 | 0.0124 | [0.2040, 0.2348] | 5 |
| madry_abstain | 0.1802 | 0.0168 | [0.1594, 0.2010] | 5 |
| ensemble3 | 0.1870 | 0.0043 | [0.1817, 0.1923] | 5 |
| **hadiya** | 0.1210 | 0.0039 | [0.1161, 0.1259] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| standard | -0.8374 | [-0.8454, -0.8294] | 8.53e-10 | 0.0625 | win |
| madry | -0.0984 | [-0.1136, -0.0832] | 5.7e-05 | 0.0625 | win |
| madry_abstain | -0.0592 | [-0.0810, -0.0374] | 0.00166 | 0.0625 | win |
| ensemble3 | -0.0660 | [-0.0731, -0.0589] | 1.32e-05 | 0.0625 | win |

### Robust accuracy, eps 0.1: share answered correctly under attack (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| standard | 0.0416 | 0.0077 | [0.0320, 0.0512] | 5 |
| madry | 0.7806 | 0.0124 | [0.7652, 0.7960] | 5 |
| madry_abstain | 0.7274 | 0.0094 | [0.7158, 0.7390] | 5 |
| ensemble3 | 0.8130 | 0.0043 | [0.8077, 0.8183] | 5 |
| **hadiya** | 0.7536 | 0.0048 | [0.7476, 0.7596] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| standard | 0.7120 | [0.7040, 0.7200] | 1.61e-09 | 0.0625 | win |
| madry | -0.0270 | [-0.0433, -0.0107] | 0.0101 | 0.0625 | loss |
| madry_abstain | 0.0262 | [0.0184, 0.0340] | 0.000744 | 0.0625 | win |
| ensemble3 | -0.0594 | [-0.0677, -0.0511] | 3.8e-05 | 0.0625 | loss |

Clean accuracy: standard 0.9784, madry 0.9558, madry_abstain 0.9344, ensemble3 0.9572, hadiya 0.9484
Clean coverage (share answered): standard 1.0000, madry 1.0000, madry_abstain 0.9622, ensemble3 1.0000, hadiya 0.9656

## eps = 0.2

### Harm under attack, eps 0.2: share answered wrongly (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| standard | 1.0000 | 0.0000 | [1.0000, 1.0000] | 5 |
| madry | 0.6630 | 0.1192 | [0.5149, 0.8111] | 5 |
| madry_abstain | 0.4346 | 0.2267 | [0.1531, 0.7161] | 5 |
| ensemble3 | 0.5852 | 0.0078 | [0.5755, 0.5949] | 5 |
| **hadiya** | 0.3624 | 0.1645 | [0.1581, 0.5667] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| standard | -0.6376 | [-0.8419, -0.4333] | 0.000975 | 0.0625 | win |
| madry | -0.3006 | [-0.6509, 0.0497] | 0.0758 | 0.0625 | tie (not significant) |
| madry_abstain | -0.0722 | [-0.1527, 0.0083] | 0.0674 | 0.125 | tie (not significant) |
| ensemble3 | -0.2228 | [-0.4227, -0.0229] | 0.0364 | 0.0625 | win |

### Robust accuracy, eps 0.2: share answered correctly under attack (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| standard | 0.0000 | 0.0000 | [0.0000, 0.0000] | 5 |
| madry | 0.3370 | 0.1192 | [0.1889, 0.4851] | 5 |
| madry_abstain | 0.2344 | 0.1314 | [0.0712, 0.3976] | 5 |
| ensemble3 | 0.4148 | 0.0078 | [0.4051, 0.4245] | 5 |
| **hadiya** | 0.2994 | 0.1038 | [0.1706, 0.4282] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| standard | 0.2994 | [0.1706, 0.4282] | 0.00297 | 0.0625 | win |
| madry | -0.0376 | [-0.0667, -0.0085] | 0.023 | 0.0625 | loss |
| madry_abstain | 0.0650 | [0.0289, 0.1011] | 0.00749 | 0.0625 | win |
| ensemble3 | -0.1154 | [-0.2489, 0.0181] | 0.0743 | 0.0625 | tie (not significant) |

Clean accuracy: standard 0.9784, madry 0.6814, madry_abstain 0.6154, ensemble3 0.8464, hadiya 0.6544
Clean coverage (share answered): standard 1.0000, madry 1.0000, madry_abstain 0.7154, ensemble3 1.0000, hadiya 0.7096
