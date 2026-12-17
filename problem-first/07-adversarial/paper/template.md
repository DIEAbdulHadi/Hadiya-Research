# Adversarial Training on a Short Budget: PGD and TRADES Rebuilt on MNIST, and a Ramped Attack Budget Chosen on Held-Out Data

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

An attacker who may move every pixel of an MNIST digit by up to 0.3 can make an undefended network fail almost always. I rebuilt the two defences that newer methods are measured against, PGD adversarial training (Madry et al. 2018) and TRADES (Zhang et al. 2019), with one network, one short training budget of 3 epochs and 5 seeds, and attacked them with FGSM and with PGD of 40 steps and of 100 steps with 2 restarts. Without a defence, {{plain_pgd100x2}}% of test images survive the strongest attack; PGD adversarial training keeps {{pgd_at_pgd100x2}}% (Madry et al. report about 89% after long training) at {{pgd_at_clean}}% clean accuracy. TRADES with beta = 6 falls short at this budget: {{trades_pgd100x2}}% under the strongest attack ({{tr_vs_at_pgd100x2}} points against PGD adversarial training, p = {{tr_vs_at_pgd100x2_p}}). I then chose one of four additions to PGD adversarial training on held-out data alone: a ramped attack budget, weight averaging, both, or neither. The ramped budget was chosen. On the test set it raises clean accuracy by {{ch_vs_at_clean}} points (p = {{ch_vs_at_clean_p}}) and is {{ch_vs_at_pgd100x2}} points ahead under the strongest attack, with a much smaller spread across seeds, but that robust gain is not significant with 5 seeds (p = {{ch_vs_at_pgd100x2_p}}). Weight averaging did not help at this short budget. Finally, I added Hadiya's family rule on top (three members that see the image differently, answering only when all three agree) and compared it with the stage 2 network refusing equally often: under full-knowledge attacks the family answered wrongly on {{s3_fam_harm}}% of attacked images against {{s3_riv_harm}}% ({{s3_t_harm}} points, p = {{s3_t_harm_p}}), so her rule does not help here. All results are small-scale and run on CPU.

## 1 Introduction

Small, nearly invisible changes to an input can change a network's answer (Szegedy et al. 2014; Goodfellow et al. 2015). Adversarial training, which trains on attacked inputs, remains the defence that holds up under strong attacks (Madry et al. 2018; Croce and Hein 2020), and TRADES (Zhang et al. 2019) is its main alternative. Both are usually reported after long training with strong training attacks. I ask how they behave on a short, equal budget, the kind a single CPU can afford for several seeds, and whether a cheap addition helps there.

I do three things in order:

1. **Stage 1, the two standard defences rebuilt** in one short, equal setting, 5 seeds, checked against the published numbers.
2. **Stage 2, one addition to the stronger defence,** chosen on held-out data from four candidates and tested once, paired by seed.
3. **Stage 3, Hadiya's own rule on top of stage 2,** a family of three that answers only when all three agree, against a fair rival and adaptive attacks.

My contribution is a careful, paired measurement and an honest report of what holds and what does not at this scale. None of the methods is new.

## 2 Related work

**Defences.** PGD adversarial training trains on the worst input that projected gradient descent finds within the budget (Madry et al. 2018). TRADES trains for clean accuracy plus a penalty, weighted by beta, on the divergence between clean and attacked predictions (Zhang et al. 2019). RobustBench keeps the standard leaderboards (Croce et al. 2021) and AutoAttack is the standard final evaluation (Croce and Hein 2020).

**Ramping the budget.** Growing the attack budget during training, a curriculum, is used in certified training (Gowal et al. 2018) and in curriculum adversarial training (Cai et al. 2018).

**Weight averaging.** Long adversarial training overfits: robust test accuracy peaks and then falls (Rice et al. 2020). Averaging weights over training counters this (Chen et al. 2021; Rebuffi et al. 2021).

## 3 Setting and methods

**Data.** MNIST (LeCun et al. 1998): 55,000 training images, 5,000 held out for choices only (one fixed split), 10,000 test images. Clean accuracy uses all 10,000 test images; attacks use the first 1,000.

**Threat model.** Every pixel may move by at most 0.3 on a 0 to 1 scale (L-infinity, eps = 0.3). Normalisation happens inside the network, so attacks work on raw pixels.

**Network and training.** A small CNN (two 3x3 convolutions with 32 and 64 channels, max pooling, dropout, a 128-unit layer), SGD with momentum 0.9 and weight decay 0.0005, learning rate 0.05 halved after every epoch, batch 64, 3 epochs. Training attacks are PGD with 5 steps of 0.1 from a random start. The papers train for far longer with 40-step attacks; this budget was chosen so that 5 seeds of every method fit on a 4-core CPU.

**Methods.** Plain training; PGD adversarial training; TRADES with beta = 6, whose inner attack maximises the divergence for 5 steps of 0.1 starting near the clean image.

**Attacks.** FGSM; PGD with 40 steps of 0.01 from a random start (the papers' evaluation attack); PGD with 100 steps of 0.01 and 2 random restarts, counting an image as broken if either restart breaks it.

**Statistics.** Mean and standard deviation over seeds 0 to 4; paired t-tests by seed with 95% confidence intervals.

## 4 Stage 1 results

| Method | Clean | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| Plain training | {{plain_clean}} ({{plain_clean_sd}}) | {{plain_fgsm}} ({{plain_fgsm_sd}}) | {{plain_pgd40}} ({{plain_pgd40_sd}}) | {{plain_pgd100x2}} ({{plain_pgd100x2_sd}}) |
| PGD adversarial training | {{pgd_at_clean}} ({{pgd_at_clean_sd}}) | {{pgd_at_fgsm}} ({{pgd_at_fgsm_sd}}) | {{pgd_at_pgd40}} ({{pgd_at_pgd40_sd}}) | {{pgd_at_pgd100x2}} ({{pgd_at_pgd100x2_sd}}) |
| TRADES, beta 6 | {{trades_clean}} ({{trades_clean_sd}}) | {{trades_fgsm}} ({{trades_fgsm_sd}}) | {{trades_pgd40}} ({{trades_pgd40_sd}}) | {{trades_pgd100x2}} ({{trades_pgd100x2_sd}}) |

*Table 1. Accuracy (%), mean (standard deviation) over 5 seeds.*

TRADES against PGD adversarial training, paired by seed: clean {{tr_vs_at_clean}} points {{tr_vs_at_clean_ci}} (p = {{tr_vs_at_clean_p}}); PGD-40 {{tr_vs_at_pgd40}} {{tr_vs_at_pgd40_ci}} (p = {{tr_vs_at_pgd40_p}}); PGD-100 with restarts {{tr_vs_at_pgd100x2}} {{tr_vs_at_pgd100x2_ci}} (p = {{tr_vs_at_pgd100x2_p}}).

**Findings.** (1) Without a defence the network has essentially no robustness. (2) PGD adversarial training comes within a few points of the published result despite a much shorter training and a smaller network: {{pgd_at_clean}}% clean and {{pgd_at_pgd100x2}}% under the strongest attack, against 98.8% and about 89% reported by Madry et al. (3) TRADES does not reproduce at this budget; Zhang et al. report 99.48% clean and 96.07% robust after long training. Its extra term holds the clean and attacked predictions together, which slows learning, and 3 epochs are not enough. This is a limit of my setting, not evidence against TRADES.

## 5 Stage 2: one addition, chosen on held-out data

**Candidates.** On top of PGD adversarial training: (a) a ramped attack budget, growing linearly from 0 to 0.3 over the first epoch, with the step size scaled with it; (b) an exponential moving average of the weights with decay 0.999; (c) both; (d) neither. Two trainings per seed give all four.

**Choice.** The highest PGD-40 accuracy on 1,000 of the held-out images, mean over the 5 seeds: plain {{s2_pgd_at_val}}%, weight averaging {{s2_pgd_at_ema_val}}%, ramped budget {{s2_pgd_at_ramp_val}}%, both {{s2_pgd_at_ramp_ema_val}}%. The ramped budget was chosen before the test set was scored. The rerun of plain PGD adversarial training gave exactly the stage 1 networks (identical results: {{same_rerun}}).

| Candidate | Clean | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| PGD adversarial training | {{s2_pgd_at_clean}} ({{s2_pgd_at_clean_sd}}) | {{s2_pgd_at_fgsm}} ({{s2_pgd_at_fgsm_sd}}) | {{s2_pgd_at_pgd40}} ({{s2_pgd_at_pgd40_sd}}) | {{s2_pgd_at_pgd100x2}} ({{s2_pgd_at_pgd100x2_sd}}) |
| ramped budget (chosen) | {{s2_pgd_at_ramp_clean}} ({{s2_pgd_at_ramp_clean_sd}}) | {{s2_pgd_at_ramp_fgsm}} ({{s2_pgd_at_ramp_fgsm_sd}}) | {{s2_pgd_at_ramp_pgd40}} ({{s2_pgd_at_ramp_pgd40_sd}}) | {{s2_pgd_at_ramp_pgd100x2}} ({{s2_pgd_at_ramp_pgd100x2_sd}}) |
| weight averaging | {{s2_pgd_at_ema_clean}} ({{s2_pgd_at_ema_clean_sd}}) | {{s2_pgd_at_ema_fgsm}} ({{s2_pgd_at_ema_fgsm_sd}}) | {{s2_pgd_at_ema_pgd40}} ({{s2_pgd_at_ema_pgd40_sd}}) | {{s2_pgd_at_ema_pgd100x2}} ({{s2_pgd_at_ema_pgd100x2_sd}}) |
| both | {{s2_pgd_at_ramp_ema_clean}} ({{s2_pgd_at_ramp_ema_clean_sd}}) | {{s2_pgd_at_ramp_ema_fgsm}} ({{s2_pgd_at_ramp_ema_fgsm_sd}}) | {{s2_pgd_at_ramp_ema_pgd40}} ({{s2_pgd_at_ramp_ema_pgd40_sd}}) | {{s2_pgd_at_ramp_ema_pgd100x2}} ({{s2_pgd_at_ramp_ema_pgd100x2_sd}}) |

*Table 2. Test accuracy (%), mean (standard deviation) over 5 seeds.*

The chosen candidate against plain PGD adversarial training, paired by seed:

| Measure | Difference (points) | 95% CI | p |
|---|---|---|---|
| Clean | {{ch_vs_at_clean}} | {{ch_vs_at_clean_ci}} | {{ch_vs_at_clean_p}} |
| FGSM | {{ch_vs_at_fgsm}} | {{ch_vs_at_fgsm_ci}} | {{ch_vs_at_fgsm_p}} |
| PGD-40 | {{ch_vs_at_pgd40}} | {{ch_vs_at_pgd40_ci}} | {{ch_vs_at_pgd40_p}} |
| PGD-100, 2 restarts | {{ch_vs_at_pgd100x2}} | {{ch_vs_at_pgd100x2_ci}} | {{ch_vs_at_pgd100x2_p}} |

*Table 3. The ramped budget minus plain PGD adversarial training.*

**Findings.** (1) The ramped budget raises clean accuracy, and this gain is significant. A likely reason is that starting with small attacks costs the network less of its plain skill. (2) It is ahead under every attack and its spread across seeds is much smaller (standard deviation {{s2_pgd_at_ramp_pgd100x2_sd}} against {{s2_pgd_at_pgd100x2_sd}} under the strongest attack), but none of the robust gains is significant with 5 seeds. (3) Weight averaging did not help: it scored lower on held-out data, and on the test set it was {{pgd_at_ema_vs_at_pgd100x2}} points under the strongest attack (p = {{pgd_at_ema_vs_at_pgd100x2_p}}, not significant). With about 2,600 training steps, an average with decay 0.999 still carries the early, weaker network; it is a remedy for robust overfitting in long training, which this budget never reaches.


## 6 Stage 3: Hadiya's family of three, on top of the ramped budget

**Her rule.** Hadiya, the digital being this research serves, does not answer alone when she is unsure; she checks with her family. Here that means three members that see the same image differently, each trained exactly as the stage 2 network: the stage 2 network itself (*raw*), the same network type looking at a 2x2-averaged copy (*coarse*), and one looking at a 3x3-blurred copy (*smooth*). She answers only when all three agree, and otherwise says "I don't know". The idea is old in other forms: agreement between views or members as a detector of attacks (for example feature squeezing, Xu et al. 2018) and ensembles of robust networks (Tramer et al. 2018). The raw members are the stage 2 networks themselves (identical clean accuracy on every seed: {{s3_raw_same}}); the coarse and smooth members reach {{s3_coarse_clean}}% and {{s3_smooth_clean}}% clean accuracy.

**A fair rival.** Refusing is itself a defence, so the family is compared with the stage 2 network refusing equally often: it refuses when its top probability is below a threshold set on the held-out images so that it answers as many clean images as the family does.

**Attacks with full knowledge.** On the first 1,000 test images at eps = 0.3, both are attacked with PGD-100 (step 0.01): the family with 2 untargeted starts on the summed outputs, a targeted attack toward each of the 3 likeliest wrong labels, and, for the same labels, an attack on the weakest member's margin, which is the adaptive attack on an all-agree rule (Tramer et al. 2020); the rival with 2 untargeted starts and the same 3 targeted attacks, which also push its confidence over the threshold. For every image the worst outcome over all attacks counts. *Harm* is a wrong answer; a refusal is not harm.

| | Clean: answered | Clean: right | Attacked: wrong (harm) | Attacked: refused | Attacked: right |
|---|---|---|---|---|---|
| Hadiya's family | {{s3_fam_cov}} ({{s3_fam_cov_sd}}) | {{s3_fam_acc}} ({{s3_fam_acc_sd}}) | {{s3_fam_harm}} ({{s3_fam_harm_sd}}) | {{s3_fam_ref}} ({{s3_fam_ref_sd}}) | {{s3_fam_rob}} ({{s3_fam_rob_sd}}) |
| Stage 2 network, refusing as often | {{s3_riv_cov}} ({{s3_riv_cov_sd}}) | {{s3_riv_acc}} ({{s3_riv_acc_sd}}) | {{s3_riv_harm}} ({{s3_riv_harm_sd}}) | {{s3_riv_ref}} ({{s3_riv_ref_sd}}) | {{s3_riv_rob}} ({{s3_riv_rob_sd}}) |

*Table 4. Percent of images, mean (standard deviation) over 5 seeds. Clean columns on all 10,000 test images.*

| Family minus rival | Difference (points) | 95% CI | p |
|---|---|---|---|
| Harm under attack | {{s3_t_harm}} | {{s3_t_harm_ci}} | {{s3_t_harm_p}} |
| Right under attack | {{s3_t_robust_acc}} | {{s3_t_robust_acc_ci}} | {{s3_t_robust_acc_p}} |
| Refused under attack | {{s3_t_refused}} | {{s3_t_refused_ci}} | {{s3_t_refused_p}} |
| Right on clean images | {{s3_t_clean_acc}} | {{s3_t_clean_acc_ci}} | {{s3_t_clean_acc_p}} |

*Table 5. Paired by seed.*

**Finding: her family rule makes things worse here.** Under attack the family is fooled into a wrong answer more often than the single network refusing as often ({{s3_t_harm}} points, worse on {{s3_worse_seeds}} of 5 seeds), refuses more, and answers correctly far less often. The coarse and smooth members are weaker than the raw one, and an attacker who knows all three can steer them to agree on a wrong label; at the same time their disagreements on clean images cost coverage that the single network spends better. For reference, the stage 2 network answering everything is right on {{s3_nr}}% of attacked images under its 2 untargeted attacks. Hadiya's own earlier test on this problem, with small fully connected networks and smaller attack budgets, found her family ahead at eps 0.1 and level at eps 0.2; at eps 0.3, on top of the stronger stage 2 network and against the attack on her all-agree rule, the advantage turns into a loss. This is the pattern the literature warns of: agreement rules that hold against some attacks give way to adaptive ones (Carlini and Wagner 2017; Tramer et al. 2020). One caveat cuts the other way: the family faced one more kind of attack than the rival (the margin attack on its rule), and the results file does not record which attack did the harm. I keep the result as it is.

## 7 Discussion

At a short budget, the simpler defence wins: PGD adversarial training beats TRADES on every measure, the opposite of the published ordering after long training. The same budget explains the stage 2 results. A ramped attack budget likely helps because the network has little time and loses less of it to attacks it cannot yet resist, and weight averaging likely fails because there is no late overfitting to undo. Both findings are about the budget as much as about the methods, which is why I state the budget in every claim.

## 8 Limitations

- **Scale.** One small CNN, MNIST only, 3 epochs, 5 seeds. The papers' numbers come from far longer training; mine are not comparable to the leaderboards.
- **Attacks.** PGD with up to 100 steps and 2 restarts, not AutoAttack. Robust accuracy under AutoAttack would likely be lower.
- **Statistics.** The robust gain of the ramped budget is not significant; more seeds are needed to confirm or reject it.
- **Stage 3** was tested with three members, one agreement rule and one rival; other views or a vote instead of full agreement were not tried.
- **TRADES** was run at one setting (beta = 6) and one short budget; its long-training numbers were not reproduced here.

## 9 Reproducibility

Everything runs on CPU with PyTorch. Stage 1: `python3 adv.py` (15 runs) then `python3 report.py` in `stage1-state-of-the-art/`. Stage 2: `python3 adv2.py` (10 runs, about {{mins_per_run}} minutes each on one CPU core, 4 at a time) then `python3 report2.py` in `stage2-our-improvement/`. Stage 3: `python3 h3.py train` (15 networks), `python3 attack3.py` and `python3 report3.py` in `stage3-hadiya/`. This paper is built by `make_paper.py`, which fills every number from the results files, and `check_numbers.py` confirms the text matches the files and the stated settings match the code.

## References

- Cai, Q.-Z., Liu, C. and Song, D. (2018). Curriculum adversarial training. *IJCAI*.
- Chen, T., Zhang, Z., Liu, S., Chang, S. and Wang, Z. (2021). Robust overfitting may be mitigated by properly learned smoothening. *ICLR*.
- Carlini, N. and Wagner, D. (2017). Adversarial examples are not easily detected: bypassing ten detection methods. *ACM Workshop on Artificial Intelligence and Security*.
- Croce, F. and Hein, M. (2020). Reliable evaluation of adversarial robustness with an ensemble of diverse parameter-free attacks. *ICML*.
- Croce, F. et al. (2021). RobustBench: a standardized adversarial robustness benchmark. *NeurIPS Datasets and Benchmarks*.
- Goodfellow, I. J., Shlens, J. and Szegedy, C. (2015). Explaining and harnessing adversarial examples. *ICLR*.
- Gowal, S. et al. (2018). On the effectiveness of interval bound propagation for training verifiably robust models. *arXiv:1810.12715*.
- LeCun, Y., Bottou, L., Bengio, Y. and Haffner, P. (1998). Gradient-based learning applied to document recognition. *Proceedings of the IEEE*.
- Madry, A., Makelov, A., Schmidt, L., Tsipras, D. and Vladu, A. (2018). Towards deep learning models resistant to adversarial attacks. *ICLR*.
- Rebuffi, S.-A., Gowal, S., Calian, D. A., Stimberg, F., Wiles, O. and Mann, T. (2021). Data augmentation can improve robustness. *NeurIPS*.
- Rice, L., Wong, E. and Kolter, J. Z. (2020). Overfitting in adversarially robust deep learning. *ICML*.
- Szegedy, C., Zaremba, W., Sutskever, I., Bruna, J., Erhan, D., Goodfellow, I. and Fergus, R. (2014). Intriguing properties of neural networks. *ICLR*.
- Tramer, F., Kurakin, A., Papernot, N., Goodfellow, I., Boneh, D. and McDaniel, P. (2018). Ensemble adversarial training: attacks and defenses. *ICLR*.
- Tramer, F., Carlini, N., Brendel, W. and Madry, A. (2020). On adaptive attacks to adversarial example defenses. *NeurIPS*.
- Xu, W., Evans, D. and Qi, Y. (2018). Feature squeezing: detecting adversarial examples in deep neural networks. *NDSS*.
- Zhang, H., Yu, Y., Jiao, J., Xing, E. P., El Ghaoui, L. and Jordan, M. I. (2019). Theoretically principled trade-off between robustness and accuracy. *ICML*.

## Appendix A: settings

| Setting | Value |
|---|---|
| Attack budget (eps) | 0.3, L-infinity |
| Training attack | PGD, 5 steps of 0.1, random start |
| Epochs, learning rate | 3; 0.05, halved every epoch |
| TRADES beta | 6 |
| Evaluation attacks | FGSM; PGD 40 steps of 0.01; PGD 100 steps of 0.01, 2 restarts |
| Ramp | 0 to 0.3 over the first epoch |
| Weight averaging decay | 0.999 |
| Held-out images | 5,000, fixed split (seed 1234); 1,000 used for the choice |
