# Benchmark 8: selective classification ("I don't know"), proof tables

## Trained and tested on fashion

Settings chosen on validation images of seeds 0-1: {"sr": {}, "doctor": {}, "ensemble": {}, "trust": {}, "dknn": {"k": 50}, "hadiya": {"k": 5, "w": 1}}

### AURC, fashion (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.0237 | 0.0012 | [0.0222, 0.0252] | 5 |
| doctor | 0.0238 | 0.0012 | [0.0223, 0.0253] | 5 |
| ensemble | 0.0197 | 0.0002 | [0.0195, 0.0199] | 5 |
| trust | 0.0225 | 0.0005 | [0.0219, 0.0232] | 5 |
| dknn | 0.0245 | 0.0010 | [0.0232, 0.0257] | 5 |
| **hadiya** | 0.0184 | 0.0002 | [0.0182, 0.0186] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | -0.0052 | [-0.0067, -0.0038] | 0.000524 | 0.0625 | win |
| doctor | -0.0054 | [-0.0068, -0.0040] | 0.000477 | 0.0625 | win |
| ensemble | -0.0013 | [-0.0015, -0.0011] | 3.21e-05 | 0.0625 | win |
| trust | -0.0041 | [-0.0046, -0.0036] | 1.67e-05 | 0.0625 | win |
| dknn | -0.0061 | [-0.0072, -0.0049] | 0.000119 | 0.0625 | win |

### Error at 80% coverage, fashion (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.0495 | 0.0031 | [0.0456, 0.0534] | 5 |
| doctor | 0.0492 | 0.0032 | [0.0452, 0.0532] | 5 |
| ensemble | 0.0393 | 0.0011 | [0.0380, 0.0407] | 5 |
| trust | 0.0462 | 0.0023 | [0.0433, 0.0491] | 5 |
| dknn | 0.0451 | 0.0020 | [0.0426, 0.0476] | 5 |
| **hadiya** | 0.0361 | 0.0011 | [0.0348, 0.0375] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | -0.0134 | [-0.0174, -0.0093] | 0.000791 | 0.0625 | win |
| doctor | -0.0131 | [-0.0172, -0.0090] | 0.000907 | 0.0625 | win |
| ensemble | -0.0032 | [-0.0039, -0.0025] | 0.000217 | 0.0625 | win |
| trust | -0.0101 | [-0.0127, -0.0074] | 0.000452 | 0.0625 | win |
| dknn | -0.0089 | [-0.0113, -0.0065] | 0.000479 | 0.0625 | win |

### Kalai et al. score, +1 right, -1 wrong, 0 abstain, fashion (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.7571 | 0.0063 | [0.7493, 0.7649] | 5 |
| doctor | 0.7559 | 0.0060 | [0.7484, 0.7634] | 5 |
| ensemble | 0.7792 | 0.0018 | [0.7770, 0.7815] | 5 |
| trust | 0.7620 | 0.0037 | [0.7573, 0.7666] | 5 |
| dknn | 0.7632 | 0.0025 | [0.7602, 0.7663] | 5 |
| **hadiya** | 0.7851 | 0.0021 | [0.7825, 0.7876] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | 0.0280 | [0.0219, 0.0341] | 0.000214 | 0.0625 | win |
| doctor | 0.0291 | [0.0233, 0.0349] | 0.000155 | 0.0625 | win |
| ensemble | 0.0058 | [0.0038, 0.0079] | 0.0014 | 0.0625 | win |
| trust | 0.0231 | [0.0204, 0.0258] | 1.81e-05 | 0.0625 | win |
| dknn | 0.0218 | [0.0196, 0.0241] | 1.17e-05 | 0.0625 | win |

Accuracy when always answering: sr 0.8755, doctor 0.8755, ensemble 0.8874, trust 0.8755, dknn 0.8755, hadiya 0.8874

## Trained and tested on mnist

Settings chosen on validation images of seeds 0-1: {"sr": {}, "doctor": {}, "ensemble": {}, "trust": {}, "dknn": {"k": 150}, "hadiya": {"k": 20, "w": 2}}

### AURC, mnist (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.0011 | 0.0001 | [0.0010, 0.0012] | 5 |
| doctor | 0.0011 | 0.0001 | [0.0010, 0.0012] | 5 |
| ensemble | 0.0006 | 0.0001 | [0.0005, 0.0007] | 5 |
| trust | 0.0009 | 0.0000 | [0.0008, 0.0009] | 5 |
| dknn | 0.0016 | 0.0001 | [0.0015, 0.0018] | 5 |
| **hadiya** | 0.0006 | 0.0000 | [0.0005, 0.0006] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | -0.0005 | [-0.0007, -0.0004] | 0.000997 | 0.0625 | win |
| doctor | -0.0005 | [-0.0007, -0.0004] | 0.00104 | 0.0625 | win |
| ensemble | -0.0000 | [-0.0001, 0.0000] | 0.172 | 0.188 | tie (not significant) |
| trust | -0.0003 | [-0.0004, -0.0002] | 0.000331 | 0.0625 | win |
| dknn | -0.0011 | [-0.0012, -0.0009] | 3.84e-05 | 0.0625 | win |

### Error at 80% coverage, mnist (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.0007 | 0.0003 | [0.0004, 0.0011] | 5 |
| doctor | 0.0007 | 0.0003 | [0.0004, 0.0011] | 5 |
| ensemble | 0.0003 | 0.0002 | [0.0001, 0.0005] | 5 |
| trust | 0.0006 | 0.0001 | [0.0004, 0.0008] | 5 |
| dknn | 0.0011 | 0.0002 | [0.0008, 0.0014] | 5 |
| **hadiya** | 0.0002 | 0.0002 | [0.0000, 0.0005] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | -0.0005 | [-0.0009, -0.0001] | 0.027 | 0.0625 | win |
| doctor | -0.0005 | [-0.0009, -0.0001] | 0.027 | 0.0625 | win |
| ensemble | -0.0001 | [-0.0002, 0.0001] | 0.208 | 0.5 | tie (not significant) |
| trust | -0.0003 | [-0.0005, -0.0001] | 0.0123 | 0.0625 | win |
| dknn | -0.0009 | [-0.0013, -0.0004] | 0.0054 | 0.0625 | win |

### Kalai et al. score, +1 right, -1 wrong, 0 abstain, mnist (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| sr | 0.9538 | 0.0027 | [0.9504, 0.9571] | 5 |
| doctor | 0.9537 | 0.0026 | [0.9505, 0.9570] | 5 |
| ensemble | 0.9671 | 0.0011 | [0.9657, 0.9684] | 5 |
| trust | 0.9581 | 0.0016 | [0.9561, 0.9601] | 5 |
| dknn | 0.9546 | 0.0022 | [0.9519, 0.9574] | 5 |
| **hadiya** | 0.9678 | 0.0009 | [0.9667, 0.9689] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| sr | 0.0140 | [0.0099, 0.0181] | 0.000681 | 0.0625 | win |
| doctor | 0.0140 | [0.0100, 0.0181] | 0.000647 | 0.0625 | win |
| ensemble | 0.0007 | [0.0001, 0.0013] | 0.0373 | 0.0625 | win |
| trust | 0.0097 | [0.0070, 0.0123] | 0.000537 | 0.0625 | win |
| dknn | 0.0131 | [0.0097, 0.0166] | 0.000451 | 0.0625 | win |

Accuracy when always answering: sr 0.9764, doctor 0.9764, ensemble 0.9834, trust 0.9764, dknn 0.9764, hadiya 0.9834

Widening note: in the first pass her k (5) and dknn k (50) sat at the edge of their ranges; with k from 2 to 150 and her weight w up to 8, the same settings came back for Fashion-MNIST, so its tables are final. On MNIST, dknn now picks k = 150, the new edge; it is far behind every other score, so this cannot change the order. First pass: results_first_grid.txt.
