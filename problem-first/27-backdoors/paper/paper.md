# Catching Backdoor Triggers on MNIST: STRIP and Activation Clustering Rebuilt, a Threshold that Matters More than the Score, and a Memory Check

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 16 December 2026. Not peer reviewed.*

## Abstract

A backdoored network answers the attacker's label whenever a small trigger appears. I rebuilt two well-known defences in their own papers' MNIST settings. The attacks reproduce (attack success 99.15% and 98.09%). Activation clustering (Chen et al. 2019) reproduces its reported detection accuracy only when activations are reduced with PCA (99.95%); with the independent components the paper describes it reaches 76.24%. STRIP (Gao et al. 2019) comes close to its paper at 2-3% false rejection but lets through 3.66% of triggered images at 1% false rejection, against the reported 1.85%, with a wide spread across seeds. Over 10 backdoored models, a new blend-stability score of mine ties STRIP's entropy score (+0.11 points at 1% false rejection, p = 0.3), and simply setting the threshold at the benign images' own percentile instead of a normal fit halves the triggered images let through at 1% (1.25% against 2.30%; p = 0.17). Adding a memory check, the share of the 10 nearest clean digits in pixel space whose label disagrees with the network, to STRIP's score lowers the triggered images let through at 1% false rejection from 1.25% to 0.70% (-0.55 points [-1.00, -0.10], p = 0.021), at a small cost in clean images refused (1.08% against 0.88%).

## 1 Introduction

Backdoor attacks poison a small share of the training data with a trigger and a target label (Gu et al. 2017). Defences either clean the training set, for example by clustering activations (Chen et al. 2019) or by spectral signatures (Tran et al. 2018), or catch triggered inputs at test time, for example by checking how stable the answer is when the input is superimposed on other images (STRIP, Gao et al. 2019).

I ask three questions. Do the published MNIST results reproduce? Can a different test-time score do better than STRIP's entropy, with every choice made on a different backdoor? And does a memory check, a rule from my work on Hadiya, the digital being I am building, add anything?

## 2 Setting

**STRIP setting.** A 3x3 white square at the bottom-right corner, target 7, 600 of 50,000 training images stamped and relabelled; 10,000 training images held out. A CNN with two convolutional layers (16 and 32 filters of 5x5) and two dense layers (128 and 10 units), Adam with learning rate 0.001, batch 128, 20 epochs. Each test image is superimposed (added and clipped at white) on 100 held-out digits.

**Activation clustering setting.** All-to-all poisoning: 10% of the training images get a small pixel pattern at the bottom-right and label l+1 mod 10. Each class's last-hidden-layer activations are reduced to 10 dimensions and split by 2-means; the smaller cluster is called poisoned.

**The defender's rule.** At test time the defender never sees a triggered image. Every threshold is set on 2,000 held-out benign images, at a chosen false rejection rate (FRR: clean images refused). I report the false acceptance rate (FAR: triggered images let through) on 2,000 triggered test images per model, and the measured FRR on 2,000 clean test images.

**Choices.** Every choice in stages 2 and 3 was made on a separate validation backdoor (a 4x4 checkerboard at the top left, target 2; attack success 99.74%) by the FAR at 2% FRR, ties broken by the lower measured FRR.

## 3 Stage 1: the published defences

| | Mine (5 seeds) | Paper |
|---|---|---|
| STRIP setting: clean accuracy | 99.03% | 98.86% |
| STRIP setting: attack success | 99.15% | 99.86% |
| STRIP: FAR at FRR 3% / 2% / 1% | 1.24% / 1.57% / 3.66% | 0.75% / 1.1% / 1.85% |
| Activation clustering: detection accuracy, ICA | 76.24% (SD 16.00) | 99.97% |
| Activation clustering: detection accuracy, PCA | 99.95% (SD 0.05) | |
| Activation clustering: F1, ICA / PCA | 45.37% / 99.77% | 99.96% |

*Table 1. Stage 1.*

STRIP's FAR at 1% FRR ranges from 0.80% to 10.45% across seeds. Its normal fit refuses fewer clean images than the target (0.43% measured at a 1% target), which sets the threshold too loosely. Activation clustering with independent components often splits a class almost at random, probably because every component is scaled to the same variance; with principal components it reproduces the paper.

## 4 Stage 2: a new score, and the threshold

My score, *stability*, is the share of the 100 superimposed copies whose answer stays the same as the image's own answer: a triggered image keeps its target answer whatever it is blended with. I also tried *both*, the mean of stability and STRIP's entropy, each standardized on the benign images. On the validation backdoor, stability and both let through 0.35% and 0.35% at 2% FRR (STRIP's score: 0.35%); both was chosen.

| Target FRR | STRIP, normal fit | STRIP score, empirical threshold | My score |
|---|---|---|---|
| 3% | 0.83% | 0.80% | 1.08% |
| 2% | 1.09% | 0.96% | 1.15% |
| 1% | 2.30% | 1.25% | 1.36% |

*Table 2. FAR, mean over 10 models.*

My score ties STRIP's score at every FRR (1%: +0.11 points [-0.11, +0.33], p = 0.3). The empirical threshold lowers STRIP's FAR at 1% from 2.30% to 1.25% (-1.05 points, p = 0.17); the difference is not significant because two models carry most of it.

## 5 Stage 3: a memory check

For each test image, look up its 10 nearest held-out clean digits in plain pixels and count the share whose label differs from the network's answer. A triggered 3 still looks like a 3 to this memory, while the backdoored network says 7. The score is added to a standardized test score with weight w, chosen on the validation backdoor.

On top of my stage-2 score (w = 0.5), the memory check lowers FAR at 1% FRR from 1.36% to 1.01% (p = 0.046) but only reaches STRIP's score (p = 0.31). As a second variant, added after that tie, I put it on top of STRIP's own score (w = 1, chosen the same way before its test numbers were looked at):

| Target FRR | STRIP score: FAR (FRR) | STRIP + memory: FAR (FRR) | Difference | p |
|---|---|---|---|---|
| 1% | 1.25% (0.88%) | **0.70%** (1.08%) | -0.55 [-1.00, -0.10] | 0.021 |
| 2% | 0.96% (1.82%) | 0.61% (1.91%) | -0.35 [-0.72, +0.01] | 0.053 |
| 3% | 0.80% (2.66%) | 0.54% (3.02%) | -0.26 [-0.54, +0.01] | 0.055 |

*Table 3. Mean over 10 models.*

At 1% FRR the memory check cuts the triggered images let through by about 44%. Part of this may come from refusing slightly more clean images, since both thresholds aim at the same 1% target. At 2% and 3% the gain is not significant.

## 6 Limitations

MNIST only, one trigger per setting, a pixel-space memory that works because digits are simple, and a CNN close to but not identical to the papers' (they give layer counts, not every size). Seeds 0-4 were planned; seeds 5-9 were added after seeing that the first stage-3 variant was lower than stage 2 on all of seeds 0-4 but not significant, with every choice unchanged. Adding seeds after looking is a form of optional stopping; both sets are in the results file. Spectral signatures and Neural Cleanse were not rebuilt.

## 7 Reproducibility

`stage1-state-of-the-art/bd.py run` and `report.py` give section 3 (about 3 minutes per model on one CPU core). `stage2-our-improvement/s2.py` (with `SEEDS=10`) and `report.py` give sections 4 and 5. This paper is built from the results files by `paper/make_paper.py`; `paper/check_numbers.py` confirms every number and the stated settings.

## References

- Chen, B., Carvalho, W., Baracaldo, N., Ludwig, H., Edwards, B., Lee, T., Molloy, I. and Srivastava, B. (2019). Detecting backdoor attacks on deep neural networks by activation clustering. *SafeAI workshop at AAAI*.
- Gao, Y., Xu, C., Wang, D., Chen, S., Ranasinghe, D. C. and Nepal, S. (2019). STRIP: a defence against trojan attacks on deep neural networks. *ACSAC*.
- Gu, T., Dolan-Gavitt, B. and Garg, S. (2017). BadNets: identifying vulnerabilities in the machine learning model supply chain. arXiv:1708.06733.
- Tran, B., Li, J. and Madry, A. (2018). Spectral signatures in backdoor attacks. *NeurIPS*.
