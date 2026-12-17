# gpu03: noticing the unfamiliar on CIFAR-10 (open problem 31) and "I don't know" (8)

Run: 13 December 2026, free Colab T4, notebook `release/gpu/gpu03_ood_cifar10.ipynb` exactly as in the repository (no edits). 3 seeds, three ResNet-18 per seed, 15 epochs, mixed precision. Test accuracy of the first network per seed: 0.9208, 0.9183, 0.9171.

Files: `results.csv` (per seed), `summary.csv` (mean and std over 3 seeds), `selective.csv`, `selective_summary.csv`.

## Out-of-distribution detection, AUROC (higher is better) / FPR95 (lower is better), mean of 3 seeds

| Score | SVHN | CIFAR-100 | Textures |
|---|---|---|---|
| kNN (Sun et al. 2022) | **0.972 / 0.161** | 0.871 / 0.595 | **0.944 / 0.310** |
| energy | 0.921 / 0.624 | **0.876 / 0.591** | 0.907 / 0.504 |
| max softmax | 0.902 / 0.692 | 0.858 / 0.698 | 0.887 / 0.615 |
| Mahalanobis | 0.682 / 0.776 | 0.537 / 0.925 | 0.768 / 0.567 |
| kNN + pixel kNN | 0.493 / 0.878 | 0.595 / 0.892 | 0.573 / 0.827 |
| Hadiya's rule | 0.526 / 0.854 | 0.628 / 0.869 | 0.610 / 0.806 |

Verdict: loss. Hadiya's rule is far behind plain feature kNN on all three sets. The pixel-kNN term (weight r=1.0, carried over from the MNIST benchmark) drags both kNN+pixel and Hadiya's rule to near chance on CIFAR-10; raw pixels do not separate CIFAR-10 from SVHN or CIFAR-100.

## Selective classification on CIFAR-10 ("I don't know"), mean of 3 seeds

| Score | AURC (lower better) | error at 80% coverage | accuracy |
|---|---|---|---|
| deep ensemble (3 nets) | **0.00883** | **0.01292** | 0.9272 |
| Hadiya's rule (3 nets) | 0.00889 | 0.01346 | 0.9272 |
| DOCTOR | 0.01080 | 0.01721 | 0.9187 |
| softmax response | 0.01081 | 0.01713 | 0.9187 |
| deep kNN | 0.01859 | 0.01967 | 0.9187 |

Verdict: tie with the deep ensemble (paired by seed: +0.00006, 95% interval -0.00011 to +0.00023, p = 0.25; the standard deviation over seeds is about 0.0003), both clearly better than single-network scores. Not a win over the right baseline, since Hadiya's rule uses the same three networks as the ensemble.
