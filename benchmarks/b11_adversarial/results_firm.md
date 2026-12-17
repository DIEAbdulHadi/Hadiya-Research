# Benchmark 11, firmer: every strong attack together, 1,000 images, 5 seeds (eps 0.1)

Worst case per image over PGD-40 (2 attacks), APGD-CE, APGD-T with DLR (3 targets) and the adaptive margin attack on the weakest member (3 targets). The rival abstains as often as she does on clean validation images.

### Harm: share answered wrongly under the worst attack (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| madry_abstain | 0.1844 | 0.0174 | [0.1628, 0.2060] | 5 |
| **hadiya** | 0.1312 | 0.0036 | [0.1268, 0.1356] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| madry_abstain | -0.0532 | [-0.0729, -0.0335] | 0.00169 | 0.0625 | win |

### Robust accuracy: share answered correctly under the worst attack (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| madry_abstain | 0.7250 | 0.0093 | [0.7135, 0.7365] | 5 |
| **hadiya** | 0.7528 | 0.0054 | [0.7460, 0.7596] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| madry_abstain | 0.0278 | [0.0213, 0.0343] | 0.000294 | 0.0625 | win |

Clean accuracy: madry_abstain 0.9344, hadiya 0.9484
Clean coverage: madry_abstain 0.9622, hadiya 0.9656
