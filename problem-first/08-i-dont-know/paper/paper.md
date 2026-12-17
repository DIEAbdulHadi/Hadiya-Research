# Softmax Response Is Hard to Beat: a Controlled Re-evaluation of Selective Classification Methods and Refusal Scores on Fashion-MNIST

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A classifier that may refuse to answer should refuse the questions it would get wrong. I rebuilt eight leading ways of deciding when to refuse, from softmax response (Geifman and El-Yaniv 2017) to Self-Adaptive Training with entropy minimisation (Feng et al. 2023), and compared them on the same network, data and training, so that only the method differs. On Fashion-MNIST with a small CNN and 5 seeds, a deep ensemble of three networks has the lowest area under the risk-coverage curve (AURC x1000 8.33), at least 0.95 below every single-network method (p ≤ 0.0022 for each). A network trained with an abstain output refuses better by its plain softmax response than by that output (Deep Gamblers 15.78 against 9.29; SAT 10.18 against 9.32), confirming the central finding of Feng et al. (2023). Their second finding, that SAT with entropy minimisation also trains a better network, does not appear at this scale: it ties plain training (9.28 against 9.28, p = 0.97). I then tried to improve the refusal score itself, choosing on held-out data only: a disagreement penalty, an agreement-first order, averaging over shifted copies of the image, and the DOCTOR score. None beat softmax response; the disagreement penalty made the ensemble worse at every weight tried (up to +0.297, p = 1.9e-05). I report this as a negative result. All experiments are small-scale and run on CPU; CIFAR-10 with VGG16, the benchmark of the papers I follow, is left for future work. Finally, a refusal rule from my own design of a digital being, which asks the nearest training images in each member's features whether they agree with the ensemble's answer and adds the ensemble's confidence, beats the deep ensemble: AURC x1000 7.933 against 8.328 (-0.395, p = 0.00012, better on 5 of 5 seeds).

## 1 Introduction

In selective classification a model answers only when it is confident enough, and its quality is the error rate among the answers it gives at each share of questions answered (coverage). The risk-coverage curve and the area under it (AURC) summarise this trade-off (El-Yaniv and Wiener 2010; Geifman and El-Yaniv 2017).

Many methods have been proposed: scores computed from an ordinary network, networks trained with an extra "abstain" output, and averages of several networks. Comparisons across papers are hard because networks, training lengths and evaluation details differ. Feng et al. (2023) showed that much of the benefit of abstain-output methods comes from training a better network, not from the abstain output itself, which decides worse than plain softmax response.

This paper does two things in order:

1. **Stage 1, a controlled re-evaluation.** Eight methods on one network, one dataset and one training recipe, 5 seeds, with settings chosen on held-out data only.
2. **Stage 2, an attempt to improve the refusal score**, with the same discipline: candidates chosen on held-out data, tested once, compared at equal training cost.

My contribution is a careful, reproducible measurement and an honest negative result, not a new method.

## 2 Related work

**Scores from an ordinary network.** Softmax response (SR) uses the top class probability (Geifman and El-Yaniv 2017). DOCTOR uses the sum of squared probabilities (Granese et al. 2021). Monte Carlo dropout averages many passes with dropout active (Gal and Ghahramani 2016).

**Networks trained to abstain.** SelectiveNet adds a selection head (Geifman and El-Yaniv 2019). Deep Gamblers adds an abstain output trained as a bet with reward o (Liu et al. 2019). Self-Adaptive Training (SAT) trains the abstain output toward the network's own softened predictions (Huang et al. 2020). Feng et al. (2023) add entropy minimisation to SAT and decide with SR, reaching the best published results on CIFAR-10, SVHN and ImageNet-100.

**Ensembles.** Deep ensembles average independently trained networks and are among the strongest uncertainty estimates (Lakshminarayanan et al. 2017; Ovadia et al. 2019), at a multiple of the training cost.

## 3 Setting and methods

**Data.** Fashion-MNIST (Xiao et al. 2017): 60,000 training images, of which a fixed 5,000 are held out for every choice of setting, and the standard 10,000 test images.

**Network and training.** A small CNN (two 3x3 convolutions with 32 and 64 channels, max-pooling, dropout 0.25, a 128-unit layer, dropout 0.5), SGD with momentum 0.9 and weight decay 5e-4, learning rate 0.05 halved every 3 epochs, 10 epochs, batch 64. Deep Gamblers and SAT first train 2 epochs with cross-entropy, as in their papers' warm-up.

**Methods.** SR, DOCTOR and MC dropout (20 passes) on plain networks; a deep ensemble of 3 plain networks scored by SR; Deep Gamblers (reward o = 4) scored by its abstain output and by SR; SAT scored by its abstain output and by SR; SAT with entropy minimisation (weight 0.1) scored by SR, the method of Feng et al. (2023).

**Scores.** AURC (lower is better) and the selective error at 95, 90, 80 and 70% coverage, on the 10,000 test images.

## 4 Protocol

Settings were chosen on the held-out 5,000 images with seeds 100 and 101: o from {2.2, 4, 6} and the entropy weight from {0, 0.001, 0.01, 0.1, 0.3, 1}. The test images were used only for the final runs, 5 seeds each; the ensemble for test seed k averages the plain networks of seeds k, k+5 and k+10. Differences are paired by seed and tested with a paired t-test. In stage 2 the candidates were chosen on six new networks trained on the held-out split (seeds 100 to 105, two ensembles of three), and candidates were compared only with the baseline of the same training cost.

## 5 Stage 1 results

**Table 1.** AURC x1000 (mean, SD over 5 seeds) and selective error (%) at each coverage. The last column is the paired difference in AURC from the deep ensemble.

| Method | AURC x1000 | Error, 100% | 95% | 90% | 80% | 70% | Against the ensemble |
|---|---|---|---|---|---|---|---|
| Deep ensemble of 3, SR | **8.33** (0.07) | 7.22 | 4.90 | 3.22 | 1.19 | 0.43 | |
| DOCTOR | 9.28 (0.14) | 7.60 | 5.29 | 3.48 | 1.47 | 0.53 | +0.95, p = 1.4e-05 |
| SAT + entropy, SR (Feng et al.) | 9.28 (0.30) | 7.63 | 5.40 | 3.66 | 1.39 | 0.51 | +0.95, p = 0.0022 |
| Softmax response | 9.28 (0.16) | 7.60 | 5.27 | 3.48 | 1.46 | 0.53 | +0.95, p = 2.6e-05 |
| Deep Gamblers, SR | 9.29 (0.27) | 7.57 | 5.25 | 3.54 | 1.42 | 0.57 | +0.96, p = 0.0019 |
| SAT, SR | 9.32 (0.23) | 7.69 | 5.36 | 3.63 | 1.42 | 0.49 | +1.00, p = 0.00076 |
| MC dropout, 20 passes | 9.62 (0.18) | 7.76 | 5.38 | 3.62 | 1.55 | 0.58 | +1.29, p = 2.1e-05 |
| SAT, abstain output | 10.18 (0.34) | 7.69 | 5.61 | 4.02 | 1.61 | 0.62 | +1.85, p = 0.00038 |
| Deep Gamblers, abstain output | 15.78 (0.41) | 7.57 | 5.76 | 4.70 | 3.19 | 2.10 | +7.45, p = 3.3e-06 |

Three findings follow.

*The abstain output decides worse than softmax response on the same network.* For Deep Gamblers the abstain output is +6.49 worse in AURC x1000 (p = 2.5e-06); for SAT, +0.86 worse (p = 0.00031). This agrees with Feng et al. (2023).

*The training benefit of SAT with entropy minimisation does not appear here.* It differs from plain SR by -0.005 (p = 0.97). On CIFAR-10 with VGG16 for 300 epochs Feng et al. report a clear gain; after 10 epochs of a small CNN on Fashion-MNIST all single-network methods based on SR lie within a few hundredths of each other.

*The ensemble is clearly best,* at three times the training cost.

## 6 Stage 2: improving the refusal score

I tried scores that can be computed after training. For one network: SR, DOCTOR, and both of these averaged over the image and four copies shifted by one pixel, with or without a penalty on the spread across the copies, and an agreement-first order. For three networks: SR, DOCTOR, a penalty λ times the spread of the predicted class's probability across members (λ = 0.5, 1, 2), an agreement-first order, and the shifted copies again.

On the held-out images the shifted copies lost everywhere (one network: 8.71 for SR against 9.17 with copies; three networks: 7.78 against 8.40). The networks never saw shifted images in training, so a one-pixel move costs accuracy that averaging does not recover. Validation chose SR for one network and DOCTOR for three (7.760 against 7.784 for SR). The shifted-copy candidates were therefore not run on the test set.

**Table 2.** Test AURC x1000 (mean, SD over 5 seeds), against the baseline of the same cost: difference, 95% confidence interval, paired t-test.

| Cost | Score | AURC x1000 | Against the baseline |
|---|---|---|---|
| One network | SR (baseline, chosen) | 9.281 (0.158) | |
| | DOCTOR | 9.275 (0.139) | -0.006 [-0.033, +0.021], p = 0.56 |
| Three networks | SR (baseline) | 8.328 (0.069) | |
| | DOCTOR (chosen) | 8.335 (0.070) | +0.008 [-0.022, +0.038], p = 0.52 |
| | spread penalty 0.5 | 8.372 (0.071) | +0.045 [+0.028, +0.061], p = 0.0017 |
| | agreement first | 8.420 (0.065) | +0.092 [+0.063, +0.122], p = 0.00094 |
| | spread penalty 1 | 8.454 (0.072) | +0.126 [+0.100, +0.152], p = 0.00018 |
| | spread penalty 2 | 8.625 (0.073) | +0.297 [+0.262, +0.332], p = 1.9e-05 |

Nothing beats SR. The chosen DOCTOR score ties it. Penalising disagreement among members makes the ensemble worse, more so the larger the weight: the averaged probability already falls where members disagree, so the penalty counts the same evidence twice.

## 7 Stage 3: answering from what was lived

Hadiya, the digital being this research is for, was designed to answer only from what she lived; the rule was first tested on its own in an earlier benchmark. On top of the deep ensemble it works as follows. For a new image, each member looks up the k training images nearest to it in its own features (the 128 units before the output layer) and counts how many carry the ensemble's predicted label; the confidence is that share, averaged over the three members, plus w times the ensemble's top probability. Images are refused in order of lowest confidence. The rule is related to deep k-nearest neighbours (Papernot and McDaniel 2018) and the trust score (Jiang et al. 2018); what differs is that neighbours are asked in every member's own features, against the ensemble's answer, and added to the ensemble's own confidence.

The 15 test networks and 6 validation networks were retrained from the same seeds and give outputs identical to those of stages 1 and 2, so only the refusal score differs. k and w were chosen on the held-out images: k = 3, w = 1, AURC x1000 7.289 against 7.784 for the ensemble (the first grid chose its own edge, k = 5 and w = 0.5, so k = 3 and w = 0.25 were added before testing).

| Score | AURC x1000 | Error at 90% coverage | Error at 80% |
|---|---|---|---|
| Lived moments + ensemble confidence | **7.933** (0.087) | **2.98** | **1.09** |
| Deep ensemble of 3 (SR) | 8.328 (0.069) | 3.22 | 1.19 |

The difference is -0.395 (95% CI [-0.469, -0.320], p = 0.00012), better on 5 of 5 test ensembles. Unlike the scores of stage 2, which read only the ensemble's own output, this rule brings in new evidence at test time, the training images, at the cost of storing their features and searching them for every query.

## 8 Discussion

At this scale the choice of refusal score matters little as long as it reads only the network's own output: the ensemble's advantage comes from its extra training, and stage 2 found nothing to add. Bringing in the training data changes that: asking the nearest lived examples whether they agree with the answer beats the ensemble at the same training cost. The practical lesson for scores that read only the output agrees with Feng et al. (2023): decide by softmax response and spend effort on the network. The open questions are whether the gain from the training data survives on CIFAR-scale data, and how to get the ensemble's gain at the cost of one network.

## 9 Limitations

All results use Fashion-MNIST, a small CNN and 10 epochs on CPU; the papers I follow report CIFAR-10 with VGG16 for 300 epochs, SVHN and ImageNet-100, which I could not run. Their absolute numbers are therefore not comparable with mine; only the direction of each finding is. Settings were chosen on two seeds. SelectiveNet was not rebuilt. Five seeds detect differences of a few hundredths of AURC x1000 here; smaller effects would be missed.

## 10 Reproducibility

Every number in this paper is filled by `make_paper.py` from the results files, and `check_numbers.py` confirms the paper matches them and that the settings in Appendix A match the code. One command reproduces each stage: `python3 sel.py select`, `python3 sel.py test` and `python3 report.py` (stage 1); `python3 sel2.py val` and `python3 report2.py` (stage 2). Stage 3: `python3 h3.py` (retrains the 21 networks and keeps each image's nearest training labels) and `python3 report3.py` in `stage3-hadiya/`.

## References

- El-Yaniv, R. and Wiener, Y. (2010). On the foundations of noise-free selective classification. *JMLR*.
- Feng, L., Ahmed, M. O., Hajimirsadeghi, H. and Abdi, A. (2023). Towards better selective classification. *ICLR*.
- Gal, Y. and Ghahramani, Z. (2016). Dropout as a Bayesian approximation. *ICML*.
- Geifman, Y. and El-Yaniv, R. (2017). Selective classification for deep neural networks. *NeurIPS*.
- Geifman, Y. and El-Yaniv, R. (2019). SelectiveNet: a deep neural network with an integrated reject option. *ICML*.
- Granese, F., Romanelli, M., Gorla, D., Palamidessi, C. and Piantanida, P. (2021). DOCTOR: a simple method for detecting misclassification errors. *NeurIPS*.
- Huang, L., Zhang, C. and Zhang, H. (2020). Self-adaptive training: beyond empirical risk minimization. *NeurIPS*.
- Jiang, H., Kim, B., Guan, M. Y. and Gupta, M. (2018). To trust or not to trust a classifier. *NeurIPS*.
- Lakshminarayanan, B., Pritzel, A. and Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. *NeurIPS*.
- Liu, Z., Wang, Z., Liang, P. P., Salakhutdinov, R., Morency, L.-P. and Ueda, M. (2019). Deep Gamblers: learning to abstain with portfolio theory. *NeurIPS*.
- Ovadia, Y. et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. *NeurIPS*.
- Papernot, N. and McDaniel, P. (2018). Deep k-nearest neighbors: towards confident, interpretable and robust deep learning. *arXiv:1803.04765*.
- Xiao, H., Rasul, K. and Vollgraf, R. (2017). Fashion-MNIST: a novel image dataset for benchmarking machine learning algorithms. arXiv:1708.07747.

## Appendix A: settings

| Setting | Value |
|---|---|
| Deep Gamblers reward o | 4, chosen from 2.2, 4, 6 |
| SAT entropy weight | 0.1, chosen from 0, 0.001, 0.01, 0.1, 0.3, 1 |
| SAT target momentum | 0.9 |
| Warm-up epochs (Deep Gamblers, SAT) | 2 |
| MC dropout passes | 20 |
| Ensemble size | 3 |
| Held-out images | 5,000, fixed split (seed 1234) |
