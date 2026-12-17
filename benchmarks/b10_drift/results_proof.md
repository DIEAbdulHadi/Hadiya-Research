# Benchmark 10: detecting a changed world without answers (MNIST, Rabanser et al. 2019 protocol), proof tables

Share of 100 draws in which a shift is detected at significance 0.05, mean over 5 network seeds.

| Shift | n | bbsd_soft | bbsd_hard | pca_ks | hadiya | hadiya2 |
|---|---|---|---|---|---|---|
| none | 10 | 0.04 | 0.00 | 0.06 | 0.06 | 0.04 |
| none | 20 | 0.05 | 0.00 | 0.06 | 0.06 | 0.05 |
| none | 50 | 0.04 | 0.02 | 0.05 | 0.04 | 0.04 |
| none | 100 | 0.04 | 0.03 | 0.04 | 0.04 | 0.03 |
| none | 200 | 0.04 | 0.03 | 0.06 | 0.03 | 0.03 |
| none | 500 | 0.06 | 0.06 | 0.06 | 0.05 | 0.06 |
| none | 1000 | 0.05 | 0.04 | 0.05 | 0.02 | 0.05 |
| gn_small | 10 | 0.05 | 0.00 | 0.03 | 0.04 | 0.05 |
| gn_small | 20 | 0.04 | 0.00 | 0.06 | 0.03 | 0.03 |
| gn_small | 50 | 0.05 | 0.04 | 0.07 | 0.05 | 0.05 |
| gn_small | 100 | 0.03 | 0.03 | 0.05 | 0.05 | 0.03 |
| gn_small | 200 | 0.05 | 0.05 | 0.05 | 0.04 | 0.05 |
| gn_small | 500 | 0.06 | 0.05 | 0.05 | 0.05 | 0.06 |
| gn_small | 1000 | 0.05 | 0.04 | 0.05 | 0.02 | 0.05 |
| gn_medium | 10 | 0.06 | 0.00 | 0.03 | 0.06 | 0.06 |
| gn_medium | 20 | 0.08 | 0.01 | 0.04 | 0.11 | 0.07 |
| gn_medium | 50 | 0.14 | 0.01 | 0.05 | 0.17 | 0.14 |
| gn_medium | 100 | 0.29 | 0.04 | 0.07 | 0.30 | 0.29 |
| gn_medium | 200 | 0.57 | 0.03 | 0.07 | 0.52 | 0.61 |
| gn_medium | 500 | 0.96 | 0.04 | 0.11 | 0.91 | 0.97 |
| gn_medium | 1000 | 1.00 | 0.03 | 0.11 | 1.00 | 1.00 |
| gn_large | 10 | 1.00 | 0.03 | 0.18 | 1.00 | 1.00 |
| gn_large | 20 | 1.00 | 0.50 | 0.68 | 1.00 | 1.00 |
| gn_large | 50 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| gn_large | 100 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| gn_large | 200 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| gn_large | 500 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| gn_large | 1000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_small | 10 | 0.21 | 0.00 | 0.03 | 0.41 | 0.24 |
| img_small | 20 | 0.44 | 0.00 | 0.06 | 0.70 | 0.51 |
| img_small | 50 | 0.86 | 0.02 | 0.10 | 0.97 | 0.92 |
| img_small | 100 | 0.99 | 0.04 | 0.21 | 1.00 | 1.00 |
| img_small | 200 | 1.00 | 0.05 | 0.49 | 1.00 | 1.00 |
| img_small | 500 | 1.00 | 0.09 | 0.99 | 1.00 | 1.00 |
| img_small | 1000 | 1.00 | 0.17 | 1.00 | 1.00 | 1.00 |
| img_medium | 10 | 0.98 | 0.00 | 0.37 | 1.00 | 1.00 |
| img_medium | 20 | 1.00 | 0.06 | 0.85 | 1.00 | 1.00 |
| img_medium | 50 | 1.00 | 0.60 | 1.00 | 1.00 | 1.00 |
| img_medium | 100 | 1.00 | 0.97 | 1.00 | 1.00 | 1.00 |
| img_medium | 200 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_medium | 500 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_medium | 1000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_large | 10 | 0.99 | 0.01 | 0.94 | 1.00 | 1.00 |
| img_large | 20 | 1.00 | 0.36 | 1.00 | 1.00 | 1.00 |
| img_large | 50 | 1.00 | 0.99 | 1.00 | 1.00 | 1.00 |
| img_large | 100 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_large | 200 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_large | 500 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| img_large | 1000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| ko_small | 10 | 0.04 | 0.00 | 0.04 | 0.05 | 0.04 |
| ko_small | 20 | 0.05 | 0.01 | 0.07 | 0.05 | 0.04 |
| ko_small | 50 | 0.04 | 0.01 | 0.07 | 0.04 | 0.04 |
| ko_small | 100 | 0.04 | 0.04 | 0.05 | 0.05 | 0.04 |
| ko_small | 200 | 0.04 | 0.03 | 0.05 | 0.05 | 0.03 |
| ko_small | 500 | 0.05 | 0.08 | 0.05 | 0.04 | 0.05 |
| ko_small | 1000 | 0.05 | 0.07 | 0.03 | 0.01 | 0.04 |
| ko_medium | 10 | 0.04 | 0.00 | 0.05 | 0.06 | 0.04 |
| ko_medium | 20 | 0.06 | 0.00 | 0.06 | 0.05 | 0.05 |
| ko_medium | 50 | 0.05 | 0.04 | 0.06 | 0.06 | 0.05 |
| ko_medium | 100 | 0.05 | 0.08 | 0.04 | 0.04 | 0.04 |
| ko_medium | 200 | 0.06 | 0.23 | 0.08 | 0.06 | 0.06 |
| ko_medium | 500 | 0.20 | 0.69 | 0.13 | 0.03 | 0.19 |
| ko_medium | 1000 | 0.55 | 0.99 | 0.23 | 0.04 | 0.52 |
| ko_large | 10 | 0.04 | 0.00 | 0.05 | 0.06 | 0.04 |
| ko_large | 20 | 0.03 | 0.01 | 0.05 | 0.04 | 0.04 |
| ko_large | 50 | 0.06 | 0.09 | 0.07 | 0.04 | 0.06 |
| ko_large | 100 | 0.15 | 0.54 | 0.08 | 0.05 | 0.14 |
| ko_large | 200 | 0.43 | 1.00 | 0.20 | 0.06 | 0.41 |
| ko_large | 500 | 1.00 | 1.00 | 0.77 | 0.07 | 1.00 |
| ko_large | 1000 | 1.00 | 1.00 | 1.00 | 0.09 | 1.00 |

### Mean detection rate over the 9 shifts, n = 10 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.3793 | 0.0043 | [0.3740, 0.3846] | 5 |
| bbsd_hard | 0.0044 | 0.0018 | [0.0023, 0.0066] | 5 |
| pca_ks | 0.1924 | 0.0148 | [0.1740, 0.2109] | 5 |
| **hadiya** | 0.4071 | 0.0048 | [0.4011, 0.4131] | 5 |
| hadiya2 | 0.3858 | 0.0035 | [0.3815, 0.3901] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | 0.0278 | [0.0191, 0.0364] | 0.000883 | 0.0625 | win |
| bbsd_hard | 0.4027 | [0.3986, 0.4068] | 1.08e-09 | 0.0625 | win |
| pca_ks | 0.2147 | [0.1943, 0.2350] | 8.06e-06 | 0.0625 | win |
| hadiya2 | 0.0213 | [0.0119, 0.0308] | 0.00334 | 0.0625 | win |

False alarms on the unshifted test set, n = 10: bbsd_soft 0.04, bbsd_hard 0.00, pca_ks 0.06, hadiya 0.06, hadiya2 0.04

### Mean detection rate over the 9 shifts, n = 20 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.4107 | 0.0100 | [0.3983, 0.4231] | 5 |
| bbsd_hard | 0.1053 | 0.0208 | [0.0795, 0.1311] | 5 |
| pca_ks | 0.3182 | 0.0157 | [0.2987, 0.3377] | 5 |
| **hadiya** | 0.4407 | 0.0098 | [0.4285, 0.4529] | 5 |
| hadiya2 | 0.4167 | 0.0081 | [0.4066, 0.4267] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | 0.0300 | [0.0164, 0.0436] | 0.00355 | 0.0625 | win |
| bbsd_hard | 0.3353 | [0.3041, 0.3666] | 7.55e-06 | 0.0625 | win |
| pca_ks | 0.1224 | [0.0947, 0.1502] | 0.000254 | 0.0625 | win |
| hadiya2 | 0.0240 | [0.0113, 0.0367] | 0.00632 | 0.0625 | win |

False alarms on the unshifted test set, n = 20: bbsd_soft 0.05, bbsd_hard 0.00, pca_ks 0.06, hadiya 0.06, hadiya2 0.05

### Mean detection rate over the 9 shifts, n = 50 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.4656 | 0.0062 | [0.4579, 0.4732] | 5 |
| bbsd_hard | 0.3107 | 0.0154 | [0.2915, 0.3298] | 5 |
| pca_ks | 0.3798 | 0.0097 | [0.3678, 0.3918] | 5 |
| **hadiya** | 0.4816 | 0.0084 | [0.4712, 0.4920] | 5 |
| hadiya2 | 0.4727 | 0.0063 | [0.4649, 0.4804] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | 0.0160 | [0.0013, 0.0307] | 0.0395 | 0.0625 | win |
| bbsd_hard | 0.1709 | [0.1466, 0.1952] | 4.04e-05 | 0.0625 | win |
| pca_ks | 0.1018 | [0.0882, 0.1154] | 3.15e-05 | 0.0625 | win |
| hadiya2 | 0.0089 | [-0.0014, 0.0192] | 0.0751 | 0.125 | tie (not significant) |

False alarms on the unshifted test set, n = 50: bbsd_soft 0.04, bbsd_hard 0.02, pca_ks 0.05, hadiya 0.04, hadiya2 0.04

### Mean detection rate over the 9 shifts, n = 100 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.5064 | 0.0128 | [0.4906, 0.5223] | 5 |
| bbsd_hard | 0.4158 | 0.0175 | [0.3940, 0.4376] | 5 |
| pca_ks | 0.3889 | 0.0057 | [0.3819, 0.3959] | 5 |
| **hadiya** | 0.4991 | 0.0065 | [0.4911, 0.5071] | 5 |
| hadiya2 | 0.5056 | 0.0147 | [0.4874, 0.5238] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | -0.0073 | [-0.0259, 0.0113] | 0.335 | 0.312 | tie (not significant) |
| bbsd_hard | 0.0833 | [0.0559, 0.1108] | 0.00109 | 0.0625 | win |
| pca_ks | 0.1102 | [0.0953, 0.1252] | 3.38e-05 | 0.0625 | win |
| hadiya2 | -0.0064 | [-0.0272, 0.0144] | 0.438 | 0.625 | tie (not significant) |

False alarms on the unshifted test set, n = 100: bbsd_soft 0.04, bbsd_hard 0.03, pca_ks 0.04, hadiya 0.04, hadiya2 0.03

### Mean detection rate over the 9 shifts, n = 200 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.5716 | 0.0237 | [0.5421, 0.6010] | 5 |
| bbsd_hard | 0.4876 | 0.0018 | [0.4853, 0.4898] | 5 |
| pca_ks | 0.4378 | 0.0046 | [0.4320, 0.4435] | 5 |
| **hadiya** | 0.5244 | 0.0165 | [0.5039, 0.5450] | 5 |
| hadiya2 | 0.5729 | 0.0207 | [0.5472, 0.5986] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | -0.0471 | [-0.0887, -0.0055] | 0.0347 | 0.0625 | loss |
| bbsd_hard | 0.0369 | [0.0145, 0.0592] | 0.0102 | 0.0625 | win |
| pca_ks | 0.0867 | [0.0682, 0.1052] | 0.000201 | 0.0625 | win |
| hadiya2 | -0.0484 | [-0.0841, -0.0128] | 0.0196 | 0.0625 | loss |

False alarms on the unshifted test set, n = 200: bbsd_soft 0.04, bbsd_hard 0.03, pca_ks 0.06, hadiya 0.03, hadiya2 0.03

### Mean detection rate over the 9 shifts, n = 500 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.6958 | 0.0049 | [0.6897, 0.7019] | 5 |
| bbsd_hard | 0.5498 | 0.0128 | [0.5338, 0.5657] | 5 |
| pca_ks | 0.5653 | 0.0041 | [0.5602, 0.5704] | 5 |
| **hadiya** | 0.5653 | 0.0102 | [0.5526, 0.5780] | 5 |
| hadiya2 | 0.6958 | 0.0041 | [0.6907, 0.7009] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | -0.1304 | [-0.1442, -0.1167] | 1.22e-05 | 0.0625 | loss |
| bbsd_hard | 0.0156 | [-0.0069, 0.0381] | 0.127 | 0.125 | tie (not significant) |
| pca_ks | -0.0000 | [-0.0117, 0.0117] | 1 | 0.812 | tie (not significant) |
| hadiya2 | -0.1304 | [-0.1453, -0.1156] | 1.66e-05 | 0.0625 | loss |

False alarms on the unshifted test set, n = 500: bbsd_soft 0.06, bbsd_hard 0.06, pca_ks 0.06, hadiya 0.05, hadiya2 0.06

### Mean detection rate over the 9 shifts, n = 1000 (higher is better)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| bbsd_soft | 0.7376 | 0.0157 | [0.7181, 0.7570] | 5 |
| bbsd_hard | 0.5882 | 0.0143 | [0.5705, 0.6059] | 5 |
| pca_ks | 0.6024 | 0.0087 | [0.5917, 0.6132] | 5 |
| **hadiya** | 0.5731 | 0.0105 | [0.5601, 0.5861] | 5 |
| hadiya2 | 0.7338 | 0.0144 | [0.7160, 0.7516] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| bbsd_soft | -0.1644 | [-0.1826, -0.1462] | 1.5e-05 | 0.0625 | loss |
| bbsd_hard | -0.0151 | [-0.0418, 0.0116] | 0.192 | 0.312 | tie (not significant) |
| pca_ks | -0.0293 | [-0.0383, -0.0204] | 0.000798 | 0.0625 | loss |
| hadiya2 | -0.1607 | [-0.1772, -0.1442] | 1.12e-05 | 0.0625 | loss |

False alarms on the unshifted test set, n = 1000: bbsd_soft 0.05, bbsd_hard 0.04, pca_ks 0.05, hadiya 0.02, hadiya2 0.05

### Her joined test (hadiya2) against the softmax test (bbsd_soft), mean detection over the 9 shifts

| n | hadiya2 | bbsd_soft | Difference | 95% CI | paired t p |
|---|---|---|---|---|---|
| 10 | 0.3858 | 0.3793 | +0.0064 | [0.0026, 0.0103] | 0.009 |
| 20 | 0.4167 | 0.4107 | +0.0060 | [0.0008, 0.0112] | 0.033 |
| 50 | 0.4727 | 0.4656 | +0.0071 | [0.0015, 0.0127] | 0.024 |
| 100 | 0.5056 | 0.5064 | -0.0009 | [-0.0035, 0.0018] | 0.405 |
| 200 | 0.5729 | 0.5716 | +0.0013 | [-0.0062, 0.0089] | 0.651 |
| 500 | 0.6958 | 0.6958 | 0.0000 | [-0.0032, 0.0032] | 1 |
| 1000 | 0.7338 | 0.7376 | -0.0038 | [-0.0063, -0.0013] | 0.014 |
