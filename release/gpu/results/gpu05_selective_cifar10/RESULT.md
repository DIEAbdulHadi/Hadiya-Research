# gpu05: saying "I don't know" on CIFAR-10 (problem 8, stage 3 at GPU scale)

Run on Kaggle (GPU T4 x2) on 16 December 2026, 6,074 seconds, finished without errors. Notebook: `release/gpu/gpu05_selective_cifar10_problem8.ipynb`.

**Setup:** ResNet-18 for 32x32 images, 15 epochs each. Hadiya's lived-moments rule (the nearest training images in each network's features must agree with the family's answer) on top of a deep ensemble of 3. k and w were chosen on 5,000 held-out training images: k = 20, w = 2 (validation AURC x1000 9.047 against 9.141 for the ensemble). All 45,000 other training images were her memory. Five test ensembles of 3, paired with the deep ensemble of the same networks.

| Method | Test AURC x1000 (mean of 5, lower is better) | Error at 90% coverage | Error at 80% coverage |
|---|---|---|---|
| Deep ensemble of 3 | 9.965 | 3.68% | 1.58% |
| Hadiya's rule, k = 20, w = 2 | **9.941** | **3.66%** | **1.56%** |

Hadiya's rule had the lower AURC for all 5 test ensembles. Mean gap 0.0246 (0.25% of the ensemble's AURC), standard deviation 0.0181, paired t = 3.04 (4 degrees of freedom, two-sided p = 0.038). Sign test, 5 of 5: two-sided p = 0.0625. Test accuracy of the networks: 92.15% on average (92.02% to 92.27%).

**Verdict:** a small, consistent win over the deep ensemble at CIFAR-10 scale. The gap is a quarter of a percent, much smaller than on Fashion-MNIST (7.933 against 8.328, about 5%). With 5 pairs the sign test cannot go below 0.0625, so more test ensembles would settle it. It replaces gpu03's tie, which used untuned settings and only 10,000 images of memory; that tie stays valid for its own setting.

**Source of the numbers:** `summary_transcribed.json` was copied by hand from the summary.json shown in Kaggle's output viewer; the full file and the networks stay on the Kaggle output page. Every number above is recomputed from `summary_transcribed.json` in `results_proof.md`.
