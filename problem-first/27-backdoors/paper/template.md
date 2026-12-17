# Catching Backdoor Triggers on MNIST: STRIP and Activation Clustering Rebuilt, a Threshold that Matters More than the Score, and a Memory Check

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 16 December 2026. Not peer reviewed.*

## Abstract

A backdoored network answers the attacker's label whenever a small trigger appears. I rebuilt two well-known defences in their own papers' MNIST settings. The attacks reproduce (attack success {{strip_asr}}% and {{ac_asr}}%). Activation clustering (Chen et al. 2019) reproduces its reported detection accuracy only when activations are reduced with PCA ({{ac_acc_pca}}%); with the independent components the paper describes it reaches {{ac_acc_ica}}%. STRIP (Gao et al. 2019) comes close to its paper at 2-3% false rejection but lets through {{frr1_far}}% of triggered images at 1% false rejection, against the reported 1.85%, with a wide spread across seeds. Over {{nseeds}} backdoored models, a new blend-stability score of mine ties STRIP's entropy score ({{t_s2ent_frr1}} points at 1% false rejection, p = {{t_s2ent_frr1_p}}), and simply setting the threshold at the benign images' own percentile instead of a normal fit halves the triggered images let through at 1% ({{ent_frr1_far}}% against {{nf_frr1_far}}%; p = {{t_entnf_frr1_p}}). Adding a memory check, the share of the 10 nearest clean digits in pixel space whose label disagrees with the network, to STRIP's score lowers the triggered images let through at 1% false rejection from {{ent_frr1_far}}% to {{s3b_frr1_far}}% ({{t_s3bent_frr1}} points {{t_s3bent_frr1_ci}}, p = {{t_s3bent_frr1_p}}), at a small cost in clean images refused ({{s3b_frr1_frr}}% against {{ent_frr1_frr}}%).

## 1 Introduction

Backdoor attacks poison a small share of the training data with a trigger and a target label (Gu et al. 2017). Defences either clean the training set, for example by clustering activations (Chen et al. 2019) or by spectral signatures (Tran et al. 2018), or catch triggered inputs at test time, for example by checking how stable the answer is when the input is superimposed on other images (STRIP, Gao et al. 2019).

I ask three questions. Do the published MNIST results reproduce? Can a different test-time score do better than STRIP's entropy, with every choice made on a different backdoor? And does a memory check, a rule from my work on Hadiya, the digital being I am building, add anything?

## 2 Setting

**STRIP setting.** A 3x3 white square at the bottom-right corner, target 7, 600 of 50,000 training images stamped and relabelled; 10,000 training images held out. A CNN with two convolutional layers (16 and 32 filters of 5x5) and two dense layers (128 and 10 units), Adam with learning rate 0.001, batch 128, 20 epochs. Each test image is superimposed (added and clipped at white) on 100 held-out digits.

**Activation clustering setting.** All-to-all poisoning: 10% of the training images get a small pixel pattern at the bottom-right and label l+1 mod 10. Each class's last-hidden-layer activations are reduced to 10 dimensions and split by 2-means; the smaller cluster is called poisoned.

**The defender's rule.** At test time the defender never sees a triggered image. Every threshold is set on 2,000 held-out benign images, at a chosen false rejection rate (FRR: clean images refused). I report the false acceptance rate (FAR: triggered images let through) on 2,000 triggered test images per model, and the measured FRR on 2,000 clean test images.

**Choices.** Every choice in stages 2 and 3 was made on a separate validation backdoor (a 4x4 checkerboard at the top left, target 2; attack success {{val_asr}}%) by the FAR at 2% FRR, ties broken by the lower measured FRR.

## 3 Stage 1: the published defences

| | Mine (5 seeds) | Paper |
|---|---|---|
| STRIP setting: clean accuracy | {{strip_clean}}% | 98.86% |
| STRIP setting: attack success | {{strip_asr}}% | 99.86% |
| STRIP: FAR at FRR 3% / 2% / 1% | {{frr3_far}}% / {{frr2_far}}% / {{frr1_far}}% | 0.75% / 1.1% / 1.85% |
| Activation clustering: detection accuracy, ICA | {{ac_acc_ica}}% (SD {{ac_acc_ica_sd}}) | 99.97% |
| Activation clustering: detection accuracy, PCA | {{ac_acc_pca}}% (SD {{ac_acc_pca_sd}}) | |
| Activation clustering: F1, ICA / PCA | {{ac_f1_ica}}% / {{ac_f1_pca}}% | 99.96% |

*Table 1. Stage 1.*

STRIP's FAR at 1% FRR ranges from {{frr1_min}}% to {{frr1_max}}% across seeds. Its normal fit refuses fewer clean images than the target ({{frr1_frr}}% measured at a 1% target), which sets the threshold too loosely. Activation clustering with independent components often splits a class almost at random, probably because every component is scaled to the same variance; with principal components it reproduces the paper.

## 4 Stage 2: a new score, and the threshold

My score, *stability*, is the share of the 100 superimposed copies whose answer stays the same as the image's own answer: a triggered image keeps its target answer whatever it is blended with. I also tried *both*, the mean of stability and STRIP's entropy, each standardized on the benign images. On the validation backdoor, stability and both let through {{val_stability}}% and {{val_both}}% at 2% FRR (STRIP's score: {{val_ent}}%); both was chosen.

| Target FRR | STRIP, normal fit | STRIP score, empirical threshold | My score |
|---|---|---|---|
| 3% | {{nf_frr3_far}}% | {{ent_frr3_far}}% | {{s2_frr3_far}}% |
| 2% | {{nf_frr2_far}}% | {{ent_frr2_far}}% | {{s2_frr2_far}}% |
| 1% | {{nf_frr1_far}}% | {{ent_frr1_far}}% | {{s2_frr1_far}}% |

*Table 2. FAR, mean over {{nseeds}} models.*

My score ties STRIP's score at every FRR (1%: {{t_s2ent_frr1}} points {{t_s2ent_frr1_ci}}, p = {{t_s2ent_frr1_p}}). The empirical threshold lowers STRIP's FAR at 1% from {{nf_frr1_far}}% to {{ent_frr1_far}}% ({{t_entnf_frr1}} points, p = {{t_entnf_frr1_p}}); the difference is not significant because two models carry most of it.

## 5 Stage 3: a memory check

For each test image, look up its 10 nearest held-out clean digits in plain pixels and count the share whose label differs from the network's answer. A triggered 3 still looks like a 3 to this memory, while the backdoored network says 7. The score is added to a standardized test score with weight w, chosen on the validation backdoor.

On top of my stage-2 score (w = {{w3}}), the memory check lowers FAR at 1% FRR from {{s2_frr1_far}}% to {{s3_frr1_far}}% (p = {{t_s3s2_frr1_p}}) but only reaches STRIP's score (p = {{t_s3ent_frr1_p}}). As a second variant, added after that tie, I put it on top of STRIP's own score (w = {{w3b}}, chosen the same way before its test numbers were looked at):

| Target FRR | STRIP score: FAR (FRR) | STRIP + memory: FAR (FRR) | Difference | p |
|---|---|---|---|---|
| 1% | {{ent_frr1_far}}% ({{ent_frr1_frr}}%) | **{{s3b_frr1_far}}%** ({{s3b_frr1_frr}}%) | {{t_s3bent_frr1}} {{t_s3bent_frr1_ci}} | {{t_s3bent_frr1_p}} |
| 2% | {{ent_frr2_far}}% ({{ent_frr2_frr}}%) | {{s3b_frr2_far}}% ({{s3b_frr2_frr}}%) | {{t_s3bent_frr2}} {{t_s3bent_frr2_ci}} | {{t_s3bent_frr2_p}} |
| 3% | {{ent_frr3_far}}% ({{ent_frr3_frr}}%) | {{s3b_frr3_far}}% ({{s3b_frr3_frr}}%) | {{t_s3bent_frr3}} {{t_s3bent_frr3_ci}} | {{t_s3bent_frr3_p}} |

*Table 3. Mean over {{nseeds}} models.*

At 1% FRR the memory check cuts the triggered images let through by about {{far_cut}}%. Part of this may come from refusing slightly more clean images, since both thresholds aim at the same 1% target. At 2% and 3% the gain is not significant.

## 6 Limitations

MNIST only, one trigger per setting, a pixel-space memory that works because digits are simple, and a CNN close to but not identical to the papers' (they give layer counts, not every size). Seeds 0-4 were planned; seeds 5-9 were added after seeing that the first stage-3 variant was lower than stage 2 on all of seeds 0-4 but not significant, with every choice unchanged. Adding seeds after looking is a form of optional stopping; both sets are in the results file. Spectral signatures and Neural Cleanse were not rebuilt.

## 7 Reproducibility

`stage1-state-of-the-art/bd.py run` and `report.py` give section 3 (about 3 minutes per model on one CPU core). `stage2-our-improvement/s2.py` (with `SEEDS=10`) and `report.py` give sections 4 and 5. This paper is built from the results files by `paper/make_paper.py`; `paper/check_numbers.py` confirms every number and the stated settings.

## References

- Chen, B., Carvalho, W., Baracaldo, N., Ludwig, H., Edwards, B., Lee, T., Molloy, I. and Srivastava, B. (2019). Detecting backdoor attacks on deep neural networks by activation clustering. *SafeAI workshop at AAAI*.
- Gao, Y., Xu, C., Wang, D., Chen, S., Ranasinghe, D. C. and Nepal, S. (2019). STRIP: a defence against trojan attacks on deep neural networks. *ACSAC*.
- Gu, T., Dolan-Gavitt, B. and Garg, S. (2017). BadNets: identifying vulnerabilities in the machine learning model supply chain. arXiv:1708.06733.
- Tran, B., Li, J. and Madry, A. (2018). Spectral signatures in backdoor attacks. *NeurIPS*.
