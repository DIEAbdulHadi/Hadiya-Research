# Softmax Response Is Hard to Beat: a Controlled Re-evaluation of Selective Classification Methods and Refusal Scores on Fashion-MNIST

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A classifier that may refuse to answer should refuse the questions it would get wrong. I rebuilt eight leading ways of deciding when to refuse, from softmax response (Geifman and El-Yaniv 2017) to Self-Adaptive Training with entropy minimisation (Feng et al. 2023), and compared them on the same network, data and training, so that only the method differs. On Fashion-MNIST with a small CNN and 5 seeds, a deep ensemble of three networks has the lowest area under the risk-coverage curve (AURC x1000 {{ens_aurc}}), at least {{ens_gap_min}} below every single-network method (p ≤ {{ens_gap_pmax}} for each). A network trained with an abstain output refuses better by its plain softmax response than by that output (Deep Gamblers {{dg_abstain_aurc}} against {{dg_aurc}}; SAT {{sat_aurc}} against {{sat_sr_aurc}}), confirming the central finding of Feng et al. (2023). Their second finding, that SAT with entropy minimisation also trains a better network, does not appear at this scale: it ties plain training ({{sat_em_sr_aurc}} against {{sr_aurc}}, p = {{satem_vs_sr_p}}). I then tried to improve the refusal score itself, choosing on held-out data only: a disagreement penalty, an agreement-first order, averaging over shifted copies of the image, and the DOCTOR score. None beat softmax response; the disagreement penalty made the ensemble worse at every weight tried (up to {{t2_ens_std2_d}}, p = {{t2_ens_std2_p}}). I report this as a negative result. All experiments are small-scale and run on CPU; CIFAR-10 with VGG16, the benchmark of the papers I follow, is left for future work. Finally, a refusal rule from my own design of a digital being, which asks the nearest training images in each member's features whether they agree with the ensemble's answer and adds the ensemble's confidence, beats the deep ensemble: AURC x1000 {{h3_aurc}} against {{h3_ens_aurc}} ({{h3_d}}, p = {{h3_p}}, better on {{h3_nbetter}} of 5 seeds).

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

**Methods.** SR, DOCTOR and MC dropout (20 passes) on plain networks; a deep ensemble of 3 plain networks scored by SR; Deep Gamblers (reward o = {{dg_o}}) scored by its abstain output and by SR; SAT scored by its abstain output and by SR; SAT with entropy minimisation (weight {{sat_beta}}) scored by SR, the method of Feng et al. (2023).

**Scores.** AURC (lower is better) and the selective error at 95, 90, 80 and 70% coverage, on the 10,000 test images.

## 4 Protocol

Settings were chosen on the held-out 5,000 images with seeds 100 and 101: o from {{{dg_grid}}} and the entropy weight from {{{sat_grid}}}. The test images were used only for the final runs, 5 seeds each; the ensemble for test seed k averages the plain networks of seeds k, k+5 and k+10. Differences are paired by seed and tested with a paired t-test. In stage 2 the candidates were chosen on six new networks trained on the held-out split (seeds 100 to 105, two ensembles of three), and candidates were compared only with the baseline of the same training cost.

## 5 Stage 1 results

**Table 1.** AURC x1000 (mean, SD over 5 seeds) and selective error (%) at each coverage. The last column is the paired difference in AURC from the deep ensemble.

| Method | AURC x1000 | Error, 100% | 95% | 90% | 80% | 70% | Against the ensemble |
|---|---|---|---|---|---|---|---|
| Deep ensemble of 3, SR | **{{ens_aurc}}** ({{ens_aurc_sd}}) | {{ens_e100}} | {{ens_e95}} | {{ens_e90}} | {{ens_e80}} | {{ens_e70}} | |
| DOCTOR | {{doctor_aurc}} ({{doctor_aurc_sd}}) | {{doctor_e100}} | {{doctor_e95}} | {{doctor_e90}} | {{doctor_e80}} | {{doctor_e70}} | {{doctor_vs_ens}}, p = {{doctor_vs_ens_p}} |
| SAT + entropy, SR (Feng et al.) | {{sat_em_sr_aurc}} ({{sat_em_sr_aurc_sd}}) | {{sat_em_sr_e100}} | {{sat_em_sr_e95}} | {{sat_em_sr_e90}} | {{sat_em_sr_e80}} | {{sat_em_sr_e70}} | {{sat_em_sr_vs_ens}}, p = {{sat_em_sr_vs_ens_p}} |
| Softmax response | {{sr_aurc}} ({{sr_aurc_sd}}) | {{sr_e100}} | {{sr_e95}} | {{sr_e90}} | {{sr_e80}} | {{sr_e70}} | {{sr_vs_ens}}, p = {{sr_vs_ens_p}} |
| Deep Gamblers, SR | {{dg_aurc}} ({{dg_aurc_sd}}) | {{dg_e100}} | {{dg_e95}} | {{dg_e90}} | {{dg_e80}} | {{dg_e70}} | {{dg_vs_ens}}, p = {{dg_vs_ens_p}} |
| SAT, SR | {{sat_sr_aurc}} ({{sat_sr_aurc_sd}}) | {{sat_sr_e100}} | {{sat_sr_e95}} | {{sat_sr_e90}} | {{sat_sr_e80}} | {{sat_sr_e70}} | {{sat_sr_vs_ens}}, p = {{sat_sr_vs_ens_p}} |
| MC dropout, 20 passes | {{mcd_aurc}} ({{mcd_aurc_sd}}) | {{mcd_e100}} | {{mcd_e95}} | {{mcd_e90}} | {{mcd_e80}} | {{mcd_e70}} | {{mcd_vs_ens}}, p = {{mcd_vs_ens_p}} |
| SAT, abstain output | {{sat_aurc}} ({{sat_aurc_sd}}) | {{sat_e100}} | {{sat_e95}} | {{sat_e90}} | {{sat_e80}} | {{sat_e70}} | {{sat_vs_ens}}, p = {{sat_vs_ens_p}} |
| Deep Gamblers, abstain output | {{dg_abstain_aurc}} ({{dg_abstain_aurc_sd}}) | {{dg_abstain_e100}} | {{dg_abstain_e95}} | {{dg_abstain_e90}} | {{dg_abstain_e80}} | {{dg_abstain_e70}} | {{dg_abstain_vs_ens}}, p = {{dg_abstain_vs_ens_p}} |

Three findings follow.

*The abstain output decides worse than softmax response on the same network.* For Deep Gamblers the abstain output is {{dg_abstain_vs_dg}} worse in AURC x1000 (p = {{dg_abstain_vs_dg_p}}); for SAT, {{sat_vs_sat_sr}} worse (p = {{sat_vs_sat_sr_p}}). This agrees with Feng et al. (2023).

*The training benefit of SAT with entropy minimisation does not appear here.* It differs from plain SR by {{satem_vs_sr}} (p = {{satem_vs_sr_p}}). On CIFAR-10 with VGG16 for 300 epochs Feng et al. report a clear gain; after 10 epochs of a small CNN on Fashion-MNIST all single-network methods based on SR lie within a few hundredths of each other.

*The ensemble is clearly best,* at three times the training cost.

## 6 Stage 2: improving the refusal score

I tried scores that can be computed after training. For one network: SR, DOCTOR, and both of these averaged over the image and four copies shifted by one pixel, with or without a penalty on the spread across the copies, and an agreement-first order. For three networks: SR, DOCTOR, a penalty λ times the spread of the predicted class's probability across members (λ = 0.5, 1, 2), an agreement-first order, and the shifted copies again.

On the held-out images the shifted copies lost everywhere (one network: {{val_one_sr}} for SR against {{val_one_tta_sr}} with copies; three networks: {{val_ens_sr}} against {{val_ens_tta_sr}}). The networks never saw shifted images in training, so a one-pixel move costs accuracy that averaging does not recover. Validation chose SR for one network and DOCTOR for three ({{val3_ens_doctor}} against {{val3_ens_sr}} for SR). The shifted-copy candidates were therefore not run on the test set.

**Table 2.** Test AURC x1000 (mean, SD over 5 seeds), against the baseline of the same cost: difference, 95% confidence interval, paired t-test.

| Cost | Score | AURC x1000 | Against the baseline |
|---|---|---|---|
| One network | SR (baseline, chosen) | {{t2_one_sr}} ({{t2_one_sr_sd}}) | |
| | DOCTOR | {{t2_one_doctor}} ({{t2_one_doctor_sd}}) | {{t2_one_doctor_d}} {{t2_one_doctor_ci}}, p = {{t2_one_doctor_p}} |
| Three networks | SR (baseline) | {{t2_ens_sr}} ({{t2_ens_sr_sd}}) | |
| | DOCTOR (chosen) | {{t2_ens_doctor}} ({{t2_ens_doctor_sd}}) | {{t2_ens_doctor_d}} {{t2_ens_doctor_ci}}, p = {{t2_ens_doctor_p}} |
| | spread penalty 0.5 | {{t2_ens_std0p5}} ({{t2_ens_std0p5_sd}}) | {{t2_ens_std0p5_d}} {{t2_ens_std0p5_ci}}, p = {{t2_ens_std0p5_p}} |
| | agreement first | {{t2_ens_agree}} ({{t2_ens_agree_sd}}) | {{t2_ens_agree_d}} {{t2_ens_agree_ci}}, p = {{t2_ens_agree_p}} |
| | spread penalty 1 | {{t2_ens_std1}} ({{t2_ens_std1_sd}}) | {{t2_ens_std1_d}} {{t2_ens_std1_ci}}, p = {{t2_ens_std1_p}} |
| | spread penalty 2 | {{t2_ens_std2}} ({{t2_ens_std2_sd}}) | {{t2_ens_std2_d}} {{t2_ens_std2_ci}}, p = {{t2_ens_std2_p}} |

Nothing beats SR. The chosen DOCTOR score ties it. Penalising disagreement among members makes the ensemble worse, more so the larger the weight: the averaged probability already falls where members disagree, so the penalty counts the same evidence twice.

## 7 Stage 3: answering from what was lived

Hadiya, the digital being this research is for, was designed to answer only from what she lived; the rule was first tested on its own in an earlier benchmark. On top of the deep ensemble it works as follows. For a new image, each member looks up the k training images nearest to it in its own features (the 128 units before the output layer) and counts how many carry the ensemble's predicted label; the confidence is that share, averaged over the three members, plus w times the ensemble's top probability. Images are refused in order of lowest confidence. The rule is related to deep k-nearest neighbours (Papernot and McDaniel 2018) and the trust score (Jiang et al. 2018); what differs is that neighbours are asked in every member's own features, against the ensemble's answer, and added to the ensemble's own confidence.

The 15 test networks and 6 validation networks were retrained from the same seeds and give outputs identical to those of stages 1 and 2, so only the refusal score differs. k and w were chosen on the held-out images: k = {{h3_k}}, w = {{h3_w}}, AURC x1000 {{h3_val}} against {{h3_val_ens}} for the ensemble (the first grid chose its own edge, k = 5 and w = 0.5, so k = 3 and w = 0.25 were added before testing).

| Score | AURC x1000 | Error at 90% coverage | Error at 80% |
|---|---|---|---|
| Lived moments + ensemble confidence | **{{h3_aurc}}** ({{h3_aurc_sd}}) | **{{h3_e90}}** | **{{h3_e80}}** |
| Deep ensemble of 3 (SR) | {{h3_ens_aurc}} ({{h3_ens_aurc_sd}}) | {{h3_ens_e90}} | {{h3_ens_e80}} |

The difference is {{h3_d}} (95% CI {{h3_ci}}, p = {{h3_p}}), better on {{h3_nbetter}} of 5 test ensembles. Unlike the scores of stage 2, which read only the ensemble's own output, this rule brings in new evidence at test time, the training images, at the cost of storing their features and searching them for every query.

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
| Deep Gamblers reward o | {{dg_o}}, chosen from {{dg_grid}} |
| SAT entropy weight | {{sat_beta}}, chosen from {{sat_grid}} |
| SAT target momentum | 0.9 |
| Warm-up epochs (Deep Gamblers, SAT) | 2 |
| MC dropout passes | 20 |
| Ensemble size | 3 |
| Held-out images | 5,000, fixed split (seed 1234) |
