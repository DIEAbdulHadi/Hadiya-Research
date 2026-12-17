# Benchmark 9: few labels (semi-supervised MNIST), proof tables

Settings chosen on seeds 0-1 (scored on 5,000 held-out training images whose labels are used for nothing else): {"supervised": {}, "nearest": {}, "self_training": {"rounds": 4}, "label_spread": {"alpha": 0.9999}, "lp_deep": {"alpha": 0.99, "nights": 1}, "hadiya": {"alpha": 0.99, "nights": 2, "doubt": 0.0}}

### 1 label per class (10 labels), test accuracy

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| supervised | 0.4242 | 0.0380 | [0.3770, 0.4714] | 5 |
| nearest | 0.4682 | 0.0393 | [0.4195, 0.5170] | 5 |
| self_training | 0.4923 | 0.0376 | [0.4456, 0.5390] | 5 |
| label_spread | 0.7626 | 0.0557 | [0.6935, 0.8317] | 5 |
| lp_deep | 0.7475 | 0.0539 | [0.6805, 0.8144] | 5 |
| **hadiya** | 0.7537 | 0.0544 | [0.6862, 0.8212] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| supervised | 0.3295 | [0.2554, 0.4036] | 0.000247 | 0.0625 | win |
| nearest | 0.2855 | [0.2334, 0.3376] | 0.000109 | 0.0625 | win |
| self_training | 0.2614 | [0.1942, 0.3287] | 0.000418 | 0.0625 | win |
| label_spread | -0.0088 | [-0.0150, -0.0026] | 0.0167 | 0.0625 | loss |
| lp_deep | 0.0063 | [-0.0022, 0.0147] | 0.109 | 0.188 | tie (not significant) |

Settings chosen on seeds 0-1 (scored on 5,000 held-out training images whose labels are used for nothing else): {"supervised": {}, "nearest": {}, "self_training": {"rounds": 4}, "label_spread": {"alpha": 0.9999}, "lp_deep": {"alpha": 0.99, "nights": 2}, "hadiya": {"alpha": 0.99, "nights": 2, "doubt": 0.3}}

### 10 labels per class (100 labels), test accuracy

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| supervised | 0.7766 | 0.0140 | [0.7592, 0.7939] | 5 |
| nearest | 0.7617 | 0.0160 | [0.7418, 0.7816] | 5 |
| self_training | 0.8105 | 0.0192 | [0.7867, 0.8344] | 5 |
| label_spread | 0.9564 | 0.0019 | [0.9541, 0.9587] | 5 |
| lp_deep | 0.9581 | 0.0023 | [0.9551, 0.9610] | 5 |
| **hadiya** | 0.9616 | 0.0015 | [0.9597, 0.9634] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| supervised | 0.1850 | [0.1689, 0.2011] | 5.78e-06 | 0.0625 | win |
| nearest | 0.1998 | [0.1807, 0.2190] | 8.47e-06 | 0.0625 | win |
| self_training | 0.1510 | [0.1286, 0.1734] | 4.79e-05 | 0.0625 | win |
| label_spread | 0.0051 | [0.0025, 0.0077] | 0.0053 | 0.0625 | win |
| lp_deep | 0.0035 | [-0.0003, 0.0073] | 0.0634 | 0.125 | tie (not significant) |
