# Benchmark 5: Colored MNIST, proof tables

Test-environment accuracy (colour flipped 90% of the time), seeds 0-4. Paper (Arjovsky et al. 2019): ERM 17%, IRM 67%, grayscale 73%, best possible 75%.

**Superseded in part (later run):** these tables use the first settings grid. With every setting widened and still chosen on the training environments, the final numbers are JTT 32.0%, hers 33.2% (tie, p = 0.17), IRM 17.1% and Group DRO 14.6%. See `results_widen.txt`, `results_widen_irm.txt` and `results_widen_groupdro.txt`.

### Settings chosen on the training environments (no test information)

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| erm | 0.1448 | 0.0240 | [0.1150, 0.1746] | 5 |
| gray | 0.7219 | 0.0039 | [0.7171, 0.7266] | 5 |
| irm | 0.4559 | 0.0242 | [0.4259, 0.4859] | 5 |
| groupdro | 0.1883 | 0.0204 | [0.1630, 0.2137] | 5 |
| jtt | 0.5317 | 0.0468 | [0.4736, 0.5898] | 5 |
| **hadiya** | 0.5312 | 0.0451 | [0.4752, 0.5872] | 5 |

| Hers minus | Difference | 95% CI | paired t p | Wilcoxon p | Verdict |
|---|---|---|---|---|---|
| erm | 0.3864 | [0.3090, 0.4638] | 0.000157 | 0.0625 | win |
| gray | -0.1906 | [-0.2466, -0.1347] | 0.000695 | 0.0625 | loss |
| irm | 0.0753 | [0.0290, 0.1216] | 0.0107 | 0.0625 | win |
| groupdro | 0.3429 | [0.2652, 0.4206] | 0.000255 | 0.0625 | win |
| jtt | -0.0005 | [-0.0146, 0.0136] | 0.926 | 1 | tie (not significant) |

### IRM with settings chosen on the test environment (oracle), to check the reproduction of the paper

| Method | Mean | SD | 95% CI | n |
|---|---|---|---|---|
| irm | 0.6553 | 0.0137 | [0.6383, 0.6724] | 5 |
