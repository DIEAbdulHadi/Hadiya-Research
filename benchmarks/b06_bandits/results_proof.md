# Benchmark 6: changing bandits, proof tables

### World: abrupt, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1358.1 | 308.6 | [1242.8, 1473.3] | 30 |
| swucb | 1172.9 | 336.8 | [1047.2, 1298.7] | 30 |
| glr | 706.2 | 157.4 | [647.4, 764.9] | 30 |
| **hadiya** | 750.9 | 265.2 | [651.9, 850.0] | 30 |
| hadiya3 | 777.6 | 246.6 | [685.5, 869.7] | 30 |
| hadiya2 | 1292.6 | 478.7 | [1113.9, 1471.4] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -607.2 | [-705.2, -509.1] | 2.4e-13 | 1.86e-09 | win |
| swucb | -422.0 | [-547.9, -296.2] | 1.56e-07 | 3.86e-07 | win |
| glr | 44.8 | [-63.8, 153.4] | 0.406 | 0.641 | tie (not significant) |
| hadiya3 | -26.7 | [-129.7, 76.3] | 0.6 | 0.328 | tie (not significant) |
| hadiya2 | -541.7 | [-712.0, -371.4] | 4.02e-07 | 6.15e-08 | win |

### World: abrupt, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1358.1 | 308.6 | [1242.8, 1473.3] | 30 |
| swucb | 1172.9 | 336.8 | [1047.2, 1298.7] | 30 |
| glr | 706.2 | 157.4 | [647.4, 764.9] | 30 |
| hadiya | 750.9 | 265.2 | [651.9, 850.0] | 30 |
| hadiya3 | 777.6 | 246.6 | [685.5, 869.7] | 30 |
| **hadiya2** | 1292.6 | 478.7 | [1113.9, 1471.4] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -65.5 | [-252.9, 122.0] | 0.481 | 0.221 | tie (not significant) |
| swucb | 119.7 | [-94.6, 334.0] | 0.263 | 0.49 | tie (not significant) |
| glr | 586.5 | [417.4, 755.6] | 8.37e-08 | 5.59e-09 | loss |
| hadiya | 541.7 | [371.4, 712.0] | 4.02e-07 | 6.15e-08 | loss |
| hadiya3 | 515.0 | [356.6, 673.5] | 2.74e-07 | 1.3e-08 | loss |

### World: abrupt, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1358.1 | 308.6 | [1242.8, 1473.3] | 30 |
| swucb | 1172.9 | 336.8 | [1047.2, 1298.7] | 30 |
| glr | 706.2 | 157.4 | [647.4, 764.9] | 30 |
| hadiya | 750.9 | 265.2 | [651.9, 850.0] | 30 |
| **hadiya3** | 777.6 | 246.6 | [685.5, 869.7] | 30 |
| hadiya2 | 1292.6 | 478.7 | [1113.9, 1471.4] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -580.5 | [-672.1, -488.9] | 1.36e-13 | 1.86e-09 | win |
| swucb | -395.3 | [-528.1, -262.6] | 1.24e-06 | 1.3e-08 | win |
| glr | 71.4 | [4.3, 138.6] | 0.0379 | 0.031 | loss |
| hadiya | 26.7 | [-76.3, 129.7] | 0.6 | 0.328 | tie (not significant) |
| hadiya2 | -515.0 | [-673.5, -356.6] | 2.74e-07 | 1.3e-08 | win |

### World: rare, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 657.5 | 166.7 | [595.3, 719.8] | 30 |
| swucb | 499.2 | 175.2 | [433.8, 564.6] | 30 |
| glr | 355.5 | 209.2 | [277.4, 433.6] | 30 |
| **hadiya** | 393.2 | 134.9 | [342.8, 443.5] | 30 |
| hadiya3 | 285.6 | 158.7 | [226.3, 344.8] | 30 |
| hadiya2 | 503.5 | 384.1 | [360.0, 646.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -264.4 | [-339.0, -189.8] | 5.58e-08 | 5.72e-07 | win |
| swucb | -106.0 | [-177.7, -34.4] | 0.00516 | 0.00299 | win |
| glr | 37.7 | [-28.3, 103.7] | 0.252 | 0.0208 | tie (not significant) |
| hadiya3 | 107.6 | [53.4, 161.8] | 0.000338 | 2.69e-05 | loss |
| hadiya2 | -110.3 | [-234.1, 13.5] | 0.0788 | 0.328 | tie (not significant) |

### World: rare, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 657.5 | 166.7 | [595.3, 719.8] | 30 |
| swucb | 499.2 | 175.2 | [433.8, 564.6] | 30 |
| glr | 355.5 | 209.2 | [277.4, 433.6] | 30 |
| hadiya | 393.2 | 134.9 | [342.8, 443.5] | 30 |
| hadiya3 | 285.6 | 158.7 | [226.3, 344.8] | 30 |
| **hadiya2** | 503.5 | 384.1 | [360.0, 646.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -154.1 | [-311.9, 3.8] | 0.0553 | 0.0128 | tie (not significant) |
| swucb | 4.3 | [-160.1, 168.7] | 0.958 | 0.309 | tie (not significant) |
| glr | 148.0 | [0.2, 295.8] | 0.0498 | 0.0185 | loss |
| hadiya | 110.3 | [-13.5, 234.1] | 0.0788 | 0.328 | tie (not significant) |
| hadiya3 | 217.9 | [68.0, 367.7] | 0.00586 | 0.000256 | loss |

### World: rare, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 657.5 | 166.7 | [595.3, 719.8] | 30 |
| swucb | 499.2 | 175.2 | [433.8, 564.6] | 30 |
| glr | 355.5 | 209.2 | [277.4, 433.6] | 30 |
| hadiya | 393.2 | 134.9 | [342.8, 443.5] | 30 |
| **hadiya3** | 285.6 | 158.7 | [226.3, 344.8] | 30 |
| hadiya2 | 503.5 | 384.1 | [360.0, 646.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -372.0 | [-465.2, -278.7] | 5.42e-09 | 2.76e-06 | win |
| swucb | -213.6 | [-304.9, -122.3] | 4.61e-05 | 1.82e-05 | win |
| glr | -69.9 | [-141.2, 1.4] | 0.0544 | 0.0327 | tie (not significant) |
| hadiya | -107.6 | [-161.8, -53.4] | 0.000338 | 2.69e-05 | win |
| hadiya2 | -217.9 | [-367.7, -68.0] | 0.00586 | 0.000256 | win |

### World: drift, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 854.8 | 204.5 | [778.4, 931.1] | 30 |
| swucb | 674.3 | 155.6 | [616.1, 732.4] | 30 |
| glr | 653.3 | 146.4 | [598.7, 708.0] | 30 |
| **hadiya** | 733.0 | 153.3 | [675.8, 790.2] | 30 |
| hadiya3 | 727.6 | 191.4 | [656.1, 799.1] | 30 |
| hadiya2 | 817.6 | 328.6 | [694.9, 940.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -121.8 | [-196.9, -46.7] | 0.00246 | 0.00299 | win |
| swucb | 58.8 | [-7.6, 125.1] | 0.0805 | 0.0606 | tie (not significant) |
| glr | 79.7 | [20.8, 138.5] | 0.00969 | 0.0106 | loss |
| hadiya3 | 5.4 | [-55.6, 66.4] | 0.857 | 0.952 | tie (not significant) |
| hadiya2 | -84.6 | [-214.2, 45.0] | 0.192 | 0.318 | tie (not significant) |

### World: drift, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 854.8 | 204.5 | [778.4, 931.1] | 30 |
| swucb | 674.3 | 155.6 | [616.1, 732.4] | 30 |
| glr | 653.3 | 146.4 | [598.7, 708.0] | 30 |
| hadiya | 733.0 | 153.3 | [675.8, 790.2] | 30 |
| hadiya3 | 727.6 | 191.4 | [656.1, 799.1] | 30 |
| **hadiya2** | 817.6 | 328.6 | [694.9, 940.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -37.1 | [-156.5, 82.2] | 0.53 | 0.213 | tie (not significant) |
| swucb | 143.4 | [21.9, 264.9] | 0.0223 | 0.0248 | loss |
| glr | 164.3 | [40.7, 288.0] | 0.011 | 0.00538 | loss |
| hadiya | 84.6 | [-45.0, 214.2] | 0.192 | 0.318 | tie (not significant) |
| hadiya3 | 90.0 | [-37.5, 217.6] | 0.159 | 0.221 | tie (not significant) |

### World: drift, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 854.8 | 204.5 | [778.4, 931.1] | 30 |
| swucb | 674.3 | 155.6 | [616.1, 732.4] | 30 |
| glr | 653.3 | 146.4 | [598.7, 708.0] | 30 |
| hadiya | 733.0 | 153.3 | [675.8, 790.2] | 30 |
| **hadiya3** | 727.6 | 191.4 | [656.1, 799.1] | 30 |
| hadiya2 | 817.6 | 328.6 | [694.9, 940.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -127.2 | [-177.1, -77.3] | 1.39e-05 | 1.6e-05 | win |
| swucb | 53.3 | [-3.1, 109.8] | 0.063 | 0.1 | tie (not significant) |
| glr | 74.3 | [24.1, 124.5] | 0.00515 | 0.000952 | loss |
| hadiya | -5.4 | [-66.4, 55.6] | 0.857 | 0.952 | tie (not significant) |
| hadiya2 | -90.0 | [-217.6, 37.5] | 0.159 | 0.221 | tie (not significant) |

### World: steady, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 350.1 | 75.3 | [321.9, 378.2] | 30 |
| swucb | 231.3 | 51.1 | [212.2, 250.4] | 30 |
| glr | 111.7 | 35.9 | [98.3, 125.1] | 30 |
| **hadiya** | 304.0 | 133.8 | [254.1, 354.0] | 30 |
| hadiya3 | 81.5 | 35.0 | [68.4, 94.5] | 30 |
| hadiya2 | 129.8 | 54.8 | [109.4, 150.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -46.0 | [-83.2, -8.8] | 0.0171 | 0.00664 | win |
| swucb | 72.8 | [24.9, 120.6] | 0.00418 | 0.0128 | loss |
| glr | 192.4 | [145.0, 239.7] | 3.64e-09 | 1.86e-09 | loss |
| hadiya3 | 222.6 | [177.0, 268.2] | 6.81e-11 | 1.86e-09 | loss |
| hadiya2 | 174.2 | [136.0, 212.4] | 3.19e-10 | 1.86e-09 | loss |

### World: steady, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 350.1 | 75.3 | [321.9, 378.2] | 30 |
| swucb | 231.3 | 51.1 | [212.2, 250.4] | 30 |
| glr | 111.7 | 35.9 | [98.3, 125.1] | 30 |
| hadiya | 304.0 | 133.8 | [254.1, 354.0] | 30 |
| hadiya3 | 81.5 | 35.0 | [68.4, 94.5] | 30 |
| **hadiya2** | 129.8 | 54.8 | [109.4, 150.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -220.2 | [-240.3, -200.2] | 6.78e-20 | 1.86e-09 | win |
| swucb | -101.4 | [-119.7, -83.1] | 3.58e-12 | 1.86e-09 | win |
| glr | 18.2 | [3.4, 32.9] | 0.0177 | 0.0345 | loss |
| hadiya | -174.2 | [-212.4, -136.0] | 3.19e-10 | 1.86e-09 | win |
| hadiya3 | 48.4 | [33.5, 63.3] | 2.77e-07 | 2.05e-07 | loss |

### World: steady, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 350.1 | 75.3 | [321.9, 378.2] | 30 |
| swucb | 231.3 | 51.1 | [212.2, 250.4] | 30 |
| glr | 111.7 | 35.9 | [98.3, 125.1] | 30 |
| hadiya | 304.0 | 133.8 | [254.1, 354.0] | 30 |
| **hadiya3** | 81.5 | 35.0 | [68.4, 94.5] | 30 |
| hadiya2 | 129.8 | 54.8 | [109.4, 150.3] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -268.6 | [-291.2, -246.0] | 7.82e-21 | 1.86e-09 | win |
| swucb | -149.8 | [-165.4, -134.2] | 2.87e-18 | 1.86e-09 | win |
| glr | -30.2 | [-41.9, -18.5] | 1.19e-05 | 2.69e-05 | win |
| hadiya | -222.6 | [-268.2, -177.0] | 6.81e-11 | 1.86e-09 | win |
| hadiya2 | -48.4 | [-63.3, -33.5] | 2.77e-07 | 2.05e-07 | win |

### World: mixed, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1089.7 | 208.1 | [1012.0, 1167.4] | 30 |
| swucb | 895.7 | 236.3 | [807.5, 984.0] | 30 |
| glr | 682.3 | 133.5 | [632.4, 732.1] | 30 |
| **hadiya** | 798.1 | 179.9 | [730.9, 865.2] | 30 |
| hadiya3 | 870.2 | 203.0 | [794.4, 946.0] | 30 |
| hadiya2 | 1092.6 | 340.2 | [965.5, 1219.6] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -291.6 | [-368.4, -214.9] | 1.43e-08 | 5.72e-07 | win |
| swucb | -97.7 | [-186.8, -8.6] | 0.0328 | 0.0262 | win |
| glr | 115.8 | [58.5, 173.1] | 0.000278 | 0.000153 | loss |
| hadiya3 | -72.1 | [-136.1, -8.1] | 0.0285 | 0.0384 | win |
| hadiya2 | -294.5 | [-411.1, -177.9] | 1.6e-05 | 1.4e-05 | win |

### World: mixed, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1089.7 | 208.1 | [1012.0, 1167.4] | 30 |
| swucb | 895.7 | 236.3 | [807.5, 984.0] | 30 |
| glr | 682.3 | 133.5 | [632.4, 732.1] | 30 |
| hadiya | 798.1 | 179.9 | [730.9, 865.2] | 30 |
| hadiya3 | 870.2 | 203.0 | [794.4, 946.0] | 30 |
| **hadiya2** | 1092.6 | 340.2 | [965.5, 1219.6] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | 2.9 | [-123.3, 129.0] | 0.963 | 0.612 | tie (not significant) |
| swucb | 196.8 | [72.5, 321.2] | 0.00301 | 0.00466 | loss |
| glr | 410.3 | [294.7, 525.9] | 5.42e-08 | 9.31e-09 | loss |
| hadiya | 294.5 | [177.9, 411.1] | 1.6e-05 | 1.4e-05 | loss |
| hadiya3 | 222.4 | [102.3, 342.5] | 0.000712 | 0.00134 | loss |

### World: mixed, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 1089.7 | 208.1 | [1012.0, 1167.4] | 30 |
| swucb | 895.7 | 236.3 | [807.5, 984.0] | 30 |
| glr | 682.3 | 133.5 | [632.4, 732.1] | 30 |
| hadiya | 798.1 | 179.9 | [730.9, 865.2] | 30 |
| **hadiya3** | 870.2 | 203.0 | [794.4, 946.0] | 30 |
| hadiya2 | 1092.6 | 340.2 | [965.5, 1219.6] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -219.5 | [-289.1, -149.9] | 4.68e-07 | 1.99e-06 | win |
| swucb | -25.5 | [-114.6, 63.5] | 0.562 | 0.612 | tie (not significant) |
| glr | 187.9 | [120.7, 255.1] | 3.49e-06 | 9.98e-07 | loss |
| hadiya | 72.1 | [8.1, 136.1] | 0.0285 | 0.0384 | loss |
| hadiya2 | -222.4 | [-342.5, -102.3] | 0.000712 | 0.00134 | win |

### World: mean, regret (lower is better), compared with hadiya

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 862.0 | 96.7 | [825.9, 898.2] | 30 |
| swucb | 694.7 | 102.5 | [656.4, 733.0] | 30 |
| glr | 501.8 | 65.2 | [477.5, 526.1] | 30 |
| **hadiya** | 595.8 | 82.5 | [565.0, 626.7] | 30 |
| hadiya3 | 548.5 | 92.0 | [514.1, 582.8] | 30 |
| hadiya2 | 767.2 | 165.3 | [705.5, 828.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -266.2 | [-301.8, -230.6] | 2.06e-15 | 1.86e-09 | win |
| swucb | -98.8 | [-140.5, -57.2] | 3.85e-05 | 2.08e-05 | win |
| glr | 94.1 | [59.9, 128.2] | 4.35e-06 | 2.35e-06 | loss |
| hadiya3 | 47.4 | [11.6, 83.1] | 0.0112 | 0.0185 | loss |
| hadiya2 | -171.4 | [-228.5, -114.3] | 1.09e-06 | 4.71e-07 | win |

### World: mean, regret (lower is better), compared with hadiya2

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 862.0 | 96.7 | [825.9, 898.2] | 30 |
| swucb | 694.7 | 102.5 | [656.4, 733.0] | 30 |
| glr | 501.8 | 65.2 | [477.5, 526.1] | 30 |
| hadiya | 595.8 | 82.5 | [565.0, 626.7] | 30 |
| hadiya3 | 548.5 | 92.0 | [514.1, 582.8] | 30 |
| **hadiya2** | 767.2 | 165.3 | [705.5, 828.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -94.8 | [-157.0, -32.6] | 0.00409 | 0.00434 | win |
| swucb | 72.5 | [4.1, 141.0] | 0.0386 | 0.0803 | loss |
| glr | 265.4 | [205.2, 325.6] | 6.52e-10 | 1.86e-09 | loss |
| hadiya | 171.4 | [114.3, 228.5] | 1.09e-06 | 4.71e-07 | loss |
| hadiya3 | 218.7 | [154.0, 283.5] | 1.36e-07 | 1.3e-07 | loss |

### World: mean, regret (lower is better), compared with hadiya3

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| dts | 862.0 | 96.7 | [825.9, 898.2] | 30 |
| swucb | 694.7 | 102.5 | [656.4, 733.0] | 30 |
| glr | 501.8 | 65.2 | [477.5, 526.1] | 30 |
| hadiya | 595.8 | 82.5 | [565.0, 626.7] | 30 |
| **hadiya3** | 548.5 | 92.0 | [514.1, 582.8] | 30 |
| hadiya2 | 767.2 | 165.3 | [705.5, 828.9] | 30 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| dts | -313.5 | [-349.7, -277.4] | 4.2e-17 | 1.86e-09 | win |
| swucb | -146.2 | [-190.1, -102.3] | 1.74e-07 | 3.86e-07 | win |
| glr | 46.7 | [17.8, 75.6] | 0.00251 | 0.00158 | loss |
| hadiya | -47.4 | [-83.1, -11.6] | 0.0112 | 0.0185 | win |
| hadiya2 | -218.7 | [-283.5, -154.0] | 1.36e-07 | 1.3e-07 | win |
