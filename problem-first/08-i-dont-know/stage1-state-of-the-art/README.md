# Problem 8, stage 1: the field's best ways of saying "I don't know"

A network that may refuse to answer is judged by how few mistakes it makes on the questions it does answer. I rebuilt the leading selective-classification methods and ran them side by side on the same data, the same network and the same training, so the only thing that changes is the method.

## Setup

- **Data:** Fashion-MNIST, 55,000 training images, 5,000 held out for choosing settings, the standard 10,000 test images.
- **Network:** a small CNN (two convolutions, max-pool, dropout, a 128-unit layer), SGD with momentum 0.9, learning rate 0.05 halved every 3 epochs, 10 epochs, batch 64.
- **Settings chosen on the held-out 5,000 only:** Deep Gamblers reward o = 4 (from 2.2, 4, 6), SAT entropy weight 0.1 (from 0, 0.001, 0.01, 0.1, 0.3, 1). The test images were never used to choose anything.
- **Scores:** AURC (area under the risk-coverage curve, lower is better) and the error rate on the questions answered when 95, 90, 80 and 70% are answered. 5 test seeds; the deep ensemble for seed k averages the networks of seeds k, k+5 and k+10.

## Results

| Method | AURC x1000 | Error, all answered | 95% answered | 90% | 80% | 70% | Against the best |
|---|---|---|---|---|---|---|---|
| Deep ensemble of 3 (Lakshminarayanan et al. 2017) | **8.33** (0.07) | 7.22 | 4.90 | 3.22 | 1.19 | 0.43 | best |
| DOCTOR (Granese et al. 2021) | 9.28 (0.14) | 7.60 | 5.29 | 3.48 | 1.47 | 0.53 | +0.95, p = 1.4e-05 |
| SAT + entropy + softmax response (Feng et al. 2023) | 9.28 (0.30) | 7.63 | 5.40 | 3.66 | 1.39 | 0.51 | +0.95, p = 0.0022 |
| Softmax response (Geifman and El-Yaniv 2017) | 9.28 (0.16) | 7.60 | 5.27 | 3.48 | 1.46 | 0.53 | +0.95, p = 2.6e-05 |
| Deep Gamblers, scored by softmax response (Liu et al. 2019) | 9.29 (0.27) | 7.57 | 5.25 | 3.54 | 1.42 | 0.57 | +0.96, p = 0.0019 |
| SAT, scored by softmax response | 9.32 (0.23) | 7.69 | 5.36 | 3.63 | 1.42 | 0.49 | +1.00, p = 0.00076 |
| MC dropout, 20 passes (Gal and Ghahramani 2016) | 9.62 (0.18) | 7.76 | 5.38 | 3.62 | 1.55 | 0.58 | +1.29, p = 2.1e-05 |
| SAT, its own abstain output (Huang et al. 2020) | 10.18 (0.34) | 7.69 | 5.61 | 4.02 | 1.61 | 0.62 | +1.85, p = 0.00038 |
| Deep Gamblers, its own abstain output | 15.78 (0.41) | 7.57 | 5.76 | 4.70 | 3.19 | 2.10 | +7.45, p = 3.3e-06 |

Mean (standard deviation) over 5 seeds; the last column is the paired difference in AURC x1000 from the best and its paired t-test p-value. Full table: [`results.md`](results.md).

## What this shows

1. **Feng et al.'s main finding holds.** A network trained with an abstain output decides better with plain softmax response than with that abstain output: Deep Gamblers drops from 15.78 to 9.29, SAT from 10.18 to 9.32.
2. **Their training gain does not show at this scale.** On CIFAR-10 with VGG16 for 300 epochs, SAT + entropy trains a better network than plain training. Here, after 10 epochs on a small CNN, it ties with plain softmax response (9.28 against 9.28). Every single-network method lands within 0.05 of each other except MC dropout and the abstain outputs.
3. **The deep ensemble is clearly best,** at least 0.95 lower than every single network (p below 0.003 against each). It also costs three times the training.

## How this compares with the published numbers

The papers report CIFAR-10 and ImageNet, which this machine cannot download or train on, so the absolute numbers cannot be compared. What can be compared is the ranking, and it agrees with Feng et al. on both of the points above. The CIFAR-10 run is the step that needs a GPU.

## Reproduce

```
python3 sel.py select   # 18 runs on the held-out 5,000: chooses o and the entropy weight
python3 sel.py test     # 30 runs on the test set
python3 report.py       # writes results.md
```

Raw results: [`select.json`](select.json), [`test.json`](test.json). The plain networks' test probabilities are in `probs/`.
