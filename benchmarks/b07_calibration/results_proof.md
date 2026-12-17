# Benchmark 7: calibration under shift on MNIST, proof tables

Stream of 7,000 official test digits in 7 spells (clean, rotated 30, rotated 60, shifted 4 px, noise, blur, clean again); the true label follows each guess. Seeds 2-6; settings chosen on seeds 0-1: {"raw": {}, "temperature": {}, "ensemble": {}, "online_temp": {"win": 300}, "online_bins": {"h": 100}, "hadiya": {"h": 25}, "hadiya2": {"win": 50}}

### Expected calibration error (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| raw | 0.2037 | 0.0147 | [0.1855, 0.2219] | 5 |
| temperature | 0.1964 | 0.0175 | [0.1746, 0.2181] | 5 |
| ensemble | 0.1447 | 0.0053 | [0.1381, 0.1512] | 5 |
| online_temp | 0.0202 | 0.0071 | [0.0114, 0.0290] | 5 |
| online_bins | 0.0111 | 0.0031 | [0.0073, 0.0149] | 5 |
| **hadiya** | 0.0175 | 0.0016 | [0.0155, 0.0194] | 5 |
| hadiya2 | 0.0190 | 0.0045 | [0.0134, 0.0245] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| raw | -0.1862 | [-0.2043, -0.1682] | 8.82e-06 | 0.0625 | win |
| temperature | -0.1789 | [-0.2013, -0.1566] | 2.42e-05 | 0.0625 | win |
| ensemble | -0.1272 | [-0.1333, -0.1211] | 5.41e-07 | 0.0625 | win |
| online_temp | -0.0028 | [-0.0132, 0.0076] | 0.503 | 0.625 | tie (not significant) |
| online_bins | 0.0063 | [0.0037, 0.0090] | 0.0026 | 0.0625 | loss |
| hadiya2 | -0.0015 | [-0.0081, 0.0051] | 0.563 | 0.625 | tie (not significant) |

### Negative log-likelihood (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| raw | 0.7797 | 0.0443 | [0.7246, 0.8347] | 5 |
| temperature | 0.7487 | 0.0509 | [0.6855, 0.8120] | 5 |
| ensemble | 0.5768 | 0.0164 | [0.5564, 0.5972] | 5 |
| online_temp | 0.3638 | 0.0094 | [0.3521, 0.3755] | 5 |
| online_bins | 0.3922 | 0.0065 | [0.3840, 0.4003] | 5 |
| **hadiya** | 0.3462 | 0.0080 | [0.3363, 0.3562] | 5 |
| hadiya2 | 0.3526 | 0.0098 | [0.3405, 0.3648] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| raw | -0.4334 | [-0.4958, -0.3711] | 4.25e-05 | 0.0625 | win |
| temperature | -0.4025 | [-0.4701, -0.3350] | 7.82e-05 | 0.0625 | win |
| ensemble | -0.2306 | [-0.2489, -0.2123] | 3.99e-06 | 0.0625 | win |
| online_temp | -0.0176 | [-0.0269, -0.0083] | 0.00634 | 0.0625 | win |
| online_bins | -0.0459 | [-0.0579, -0.0340] | 0.000442 | 0.0625 | win |
| hadiya2 | -0.0064 | [-0.0128, 0.0000] | 0.0504 | 0.125 | tie (not significant) |

### Brier score (lower is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| raw | 0.2134 | 0.0097 | [0.2013, 0.2254] | 5 |
| temperature | 0.2093 | 0.0110 | [0.1956, 0.2229] | 5 |
| ensemble | 0.1759 | 0.0033 | [0.1719, 0.1800] | 5 |
| online_temp | 0.1186 | 0.0027 | [0.1152, 0.1220] | 5 |
| online_bins | 0.1275 | 0.0023 | [0.1246, 0.1303] | 5 |
| **hadiya** | 0.1108 | 0.0029 | [0.1072, 0.1145] | 5 |
| hadiya2 | 0.1113 | 0.0027 | [0.1080, 0.1147] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| raw | -0.1025 | [-0.1177, -0.0874] | 4.74e-05 | 0.0625 | win |
| temperature | -0.0984 | [-0.1146, -0.0822] | 7.26e-05 | 0.0625 | win |
| ensemble | -0.0651 | [-0.0701, -0.0601] | 3.56e-06 | 0.0625 | win |
| online_temp | -0.0078 | [-0.0111, -0.0044] | 0.00299 | 0.0625 | win |
| online_bins | -0.0166 | [-0.0215, -0.0117] | 0.000716 | 0.0625 | win |
| hadiya2 | -0.0005 | [-0.0014, 0.0004] | 0.216 | 0.312 | tie (not significant) |

Top-guess accuracy over the stream: raw 0.656, temperature 0.656, ensemble 0.670, online_temp 0.656, online_bins 0.656, hadiya 0.656, hadiya2 0.656
Settings at a grid edge in the first pass (her half-life 25, her fix window 50) were widened (6, 12; 20) and the same choices came back, so these are the final tables. First pass: results_first_grid.txt.
