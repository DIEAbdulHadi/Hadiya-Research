# Stage 1: reruns against published numbers

Produced by `python3 report.py` from `results.json`.

### Seq-MNIST, Class-IL

| Method | Buffer | Ours: mean (SD), n | Published: mean (SD) | Matches? |
|---|---|---|---|---|
| Fine-tuning (lower bound) | - | 19.68 (0.06), 10 | 19.60 (0.04) | yes |
| Joint training (upper bound) | - | 95.38 (0.56), 10 | 95.57 (0.24) | yes |
| ER | 200 | 79.63 (1.75), 10 | 80.43 (1.89) | yes |
| ER | 500 | 85.65 (1.19), 10 | 86.12 (1.89) | yes |
| ER | 5120 | 93.51 (1.18), 10 | 93.40 (1.29) | yes |
| DER | 200 | 85.08 (0.99), 10 | 84.55 (1.64) | yes |
| DER | 500 | 90.78 (0.51), 10 | 90.54 (1.18) | yes |
| DER | 5120 | 94.37 (0.47), 10 | 94.90 (0.57) | yes |
| DER++ | 200 | 85.69 (1.08), 10 | 85.61 (1.40) | yes |
| DER++ | 500 | 91.29 (0.82), 10 | 91.00 (1.49) | yes |
| DER++ | 5120 | 94.64 (0.57), 10 | 95.30 (1.20) | yes |
| ER-ACE | 200 | 83.57 (0.92), 10 | not published here | - |
| ER-ACE | 500 | 89.42 (0.67), 10 | not published here | - |
| ER-ACE | 5120 | 93.24 (1.36), 10 | not published here | - |
| CLS-ER | 200 | 88.23 (0.75), 10 | 89.54 (0.21) | yes |
| CLS-ER | 500 | 91.91 (0.36), 10 | 92.05 (0.32) | yes |
| CLS-ER | 5120 | 95.66 (0.16), 10 | 95.73 (0.11) | yes |
| SER | 200 | 86.56 (1.03), 10 | not published here | - |
| SER | 500 | 90.21 (0.69), 10 | not published here | - |
| SER | 5120 | 93.77 (0.43), 10 | not published here | - |

### Permuted MNIST, Domain-IL

| Method | Buffer | Ours: mean (SD), n | Published: mean (SD) | Matches? |
|---|---|---|---|---|
| Fine-tuning (lower bound) | - | 40.54 (2.56), 10 | 40.70 (2.33) | yes |
| Joint training (upper bound) | - | 94.39 (0.10), 10 | 94.33 (0.17) | yes |
| ER | 200 | 72.27 (1.31), 10 | 72.37 (0.87) | yes |
| ER | 500 | 80.30 (1.07), 10 | 80.60 (0.86) | yes |
| ER | 5120 | 89.90 (0.14), 10 | 89.90 (0.13) | yes |
| DER | 200 | 81.67 (1.20), 10 | 81.74 (1.07) | yes |
| DER | 500 | 87.42 (0.41), 10 | 87.29 (0.46) | yes |
| DER | 5120 | 91.61 (0.12), 10 | 91.66 (0.11) | yes |
| DER++ | 200 | 83.74 (0.52), 10 | 83.58 (0.59) | yes |
| DER++ | 500 | 88.00 (0.51), 10 | 88.21 (0.39) | yes |
| DER++ | 5120 | 92.26 (0.14), 10 | 92.26 (0.17) | yes |
| ER-ACE | 200 | 69.12 (2.03), 10 | not published here | - |
| ER-ACE | 500 | 78.74 (1.09), 10 | not published here | - |
| ER-ACE | 5120 | 89.33 (0.28), 10 | not published here | - |
| CLS-ER | 200 | 83.40 (0.80), 10 | 84.63 (0.40) | yes |
| CLS-ER | 500 | 87.76 (0.34), 10 | 88.30 (0.14) | yes |
| CLS-ER | 5120 | 91.92 (0.12), 10 | 92.03 (0.05) | yes |
| SER | 200 | 79.49 (1.07), 10 | 82.76 (0.62) | no, lower |
| SER | 500 | 85.26 (0.38), 10 | 88.58 (0.51) | no, lower |
| SER | 5120 | 91.55 (0.10), 10 | not published here | - |

### Rotated MNIST, Domain-IL

| Method | Buffer | Ours: mean (SD), n | Published: mean (SD) | Matches? |
|---|---|---|---|---|
| Fine-tuning (lower bound) | - | 69.40 (8.65), 10 | 67.66 (8.53) | yes |
| Joint training (upper bound) | - | 95.93 (0.19), 10 | 95.76 (0.04) | yes |
| ER | 200 | 84.34 (3.50), 10 | 85.01 (1.90) | yes |
| ER | 500 | 88.50 (2.16), 10 | 88.91 (1.44) | yes |
| ER | 5120 | 93.71 (0.64), 10 | 93.45 (0.56) | yes |
| DER | 200 | 90.42 (2.10), 10 | 90.04 (2.61) | yes |
| DER | 500 | 93.01 (1.06), 10 | 92.24 (1.12) | yes |
| DER | 5120 | 94.23 (0.43), 10 | 94.14 (0.31) | yes |
| DER++ | 200 | 90.46 (2.12), 10 | 90.43 (1.87) | yes |
| DER++ | 500 | 93.15 (1.10), 10 | 92.77 (1.05) | yes |
| DER++ | 5120 | 94.72 (0.42), 10 | 94.65 (0.33) | yes |
| ER-ACE | 200 | 84.42 (3.76), 10 | not published here | - |
| ER-ACE | 500 | 88.74 (2.21), 10 | not published here | - |
| ER-ACE | 5120 | 94.16 (0.67), 10 | not published here | - |
| CLS-ER | 200 | 92.65 (0.86), 10 | 92.26 (0.18) | yes |
| CLS-ER | 500 | 93.50 (0.56), 10 | 94.06 (0.07) | yes |
| CLS-ER | 5120 | 94.69 (0.31), 10 | 94.25 (0.06) | yes |
| SER | 200 | 90.33 (1.68), 10 | 91.78 (0.81) | yes |
| SER | 500 | 92.99 (0.90), 10 | 92.14 (0.63) | yes |
| SER | 5120 | 94.70 (0.39), 10 | not published here | - |
