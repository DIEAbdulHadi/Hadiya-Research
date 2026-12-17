# Loss of Plasticity on Long Permuted-MNIST Sequences: Eight Published Fixes Compared, and a Small Gain from Combining Two

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A network trained on one task after another gradually loses its ability to learn. I rebuilt eight published remedies and compared them on the 500-task Permuted-MNIST benchmark of Kumar, Marklund and Van Roy (2023), with every setting chosen on separate selection seeds and the test run on 5 further seeds. Plain Adam loses plasticity: its online accuracy falls by 9.33 points from the first 50 tasks to the last 50, as the paper found. L2 Init, an L2 penalty toward the initial weights, is the best single fix (online accuracy 88.45% over all 500 tasks), ahead of ReDo (87.82%), L2 toward zero (87.79%) and continual backprop (87.60%), and well ahead of layer normalisation alone (80.57%). Combining L2 Init with ReDo's recycling of silent units, chosen on the selection seeds among seven candidate settings, raises it to 88.61% (+0.15 points, 95% CI +0.10 to +0.21, p = 0.0015). Both parts are published; the gain is small and the benchmark is close to solved. A new rule of my own, a usefulness-weighted pull toward the initial weights, did worse than L2 Init on selection and is reported as such. Finally, I added one habit from my own design of a digital being, a slight scaling down of the hidden weights after each task (synaptic homeostasis), chosen on the selection seeds from eight combinations of nightly habits. It raises the combined method from 88.61% to 88.66% (+0.06 points, p = 0.026); rehearsing past tasks at night lowered selection accuracy by almost two points.

## 1 Introduction

Deep networks trained on long sequences of tasks lose their ability to learn new ones (Dohare et al. 2024; Lyle et al. 2023). Many remedies have been proposed: regularising toward the initial weights (Kumar et al. 2023), replacing little-used units (Dohare et al. 2024; Sokar et al. 2023), shrinking and perturbing the weights (Ash and Adams 2020), normalisation (Lyle et al. 2024) and activations that cannot go silent (Shang et al. 2016; Abbas et al. 2023). They are usually tested on different benchmarks with different tuning.

I do two things in order: **stage 1** compares eight of them on one benchmark with one tuning procedure, and **stage 2** tries five combinations or new variants on top of the best, chosen on selection seeds only.

## 2 Setting

**Benchmark** (Kumar et al. 2023). 10,000 MNIST images, 500 tasks, each a new random pixel permutation, one pass per task with batch 16 (625 steps per task), a 784-100-100-10 ReLU network trained with Adam. **Score:** online accuracy, each batch scored before the network learns from it, averaged per task; the main score is the mean over all 500 tasks, and the ability to learn at the end is the mean over the last 50.

**Protocol.** Each method's settings were chosen on seeds 100 to 102 over the first 200 tasks; the chosen setting then ran 500 tasks on test seeds 0 to 4. Differences are paired by seed (paired t-test).

## 3 Stage 1 results

**Table 1.** Online accuracy (%), mean over 5 test seeds; the last column is the paired difference from L2 Init over all tasks.

| Method | Chosen setting | All 500 tasks | Last 50 tasks | Drop, first 50 to last 50 | Against L2 Init |
|---|---|---|---|---|---|
| L2 Init (Kumar et al. 2023) | lam 0.001, lr 0.001 | **88.45** (0.12) | 88.50 | -0.31 | |
| ReDo (Sokar et al. 2023) | T 625, lr 0.001, tau 0.1 | 87.82 (0.11) | 87.91 | -0.35 | -0.63, p = 9e-05 |
| L2 toward zero | lam 0.001, lr 0.001 | 87.79 (0.11) | 87.84 | -0.19 | -0.67, p = 1.7e-05 |
| Continual backprop (Dohare et al. 2024) | lr 0.001, rho 0.003 | 87.60 (0.08) | 87.66 | -0.26 | -0.86, p = 8e-06 |
| Shrink and perturb (Ash and Adams 2020) | lr 0.001, p 0.9999, sigma 0.001 | 86.76 (0.10) | 86.74 | 0.03 | -1.69, p = 2.9e-08 |
| Layer norm + L2 (Lyle et al. 2024) | lam 0.0001, lr 0.001 | 85.72 (0.24) | 85.28 | 1.78 | -2.74, p = 3.4e-06 |
| Concatenated ReLU | lr 0.001 | 85.26 (0.17) | 84.69 | 2.37 | -3.20, p = 2e-07 |
| Layer norm | lr 0.001 | 80.57 (0.22) | 76.93 | 9.42 | -7.88, p = 7.7e-08 |
| Adam, no fix | lr 0.001 | 78.68 (0.15) | 75.02 | 9.33 | -9.77, p = 5.2e-09 |

Plain Adam and layer normalisation alone lose about nine points of online accuracy between the first and last 50 tasks; layer norm with L2 and concatenated ReLU lose about two; L2 Init, ReDo, L2 toward zero, continual backprop and shrink and perturb lose none. L2 Init is best and every other fix is significantly behind it. This agrees with Kumar et al. (2023), who report results as curves, so the comparison is with their ranking, not with printed numbers.

## 4 Stage 2: combinations and a new variant

Seven candidate settings were scored on the selection seeds (200 tasks, seeds 100 to 102): L2 Init with ReDo (88.23), L2 Init alone (88.13, the reference), L2 Init with continual backprop (88.09), layer norm with L2 Init (87.74 at strength 0.001, 86.54 at 0.0001), and a new rule of my own: pull each hidden unit toward its initial weights with a strength that falls as the unit becomes more useful, usefulness measured as continual backprop measures it (87.77, 87.65 and 86.99 at strengths 0.003, 0.001 and 0.0003). L2 Init with ReDo was chosen.

On the test seeds over 500 tasks it reaches **88.61%** (0.09) against 88.45% for L2 Init: +0.15 points, 95% CI +0.10 to +0.21, paired t-test p = 0.0015, Wilcoxon p = 0.062, better on 5 of 5 seeds. Over the last 50 tasks the gain is +0.12 points (p = 0.023).

Both parts are published, and I found no paper reporting this exact pair on this benchmark; I do not claim it as an invention. My own usefulness-weighted rule did worse than plain L2 Init on selection and was not carried forward.

## 5 Stage 3: a night for a digital being

The research behind this study is for Hadiya, a digital being designed to sleep. Her night does three things, each tested on its own in an earlier benchmark: she rehearses a few kept moments from the last 50 tasks (16 images and the pixel order of each, 25 steps of batch 16 after each task, not scored), she renews the 2% of hidden units that mattered least that day (usefulness as in continual backprop, on 256 images of the day), and she scales her hidden weights down by 2% (synaptic homeostasis; Tononi and Cirelli 2014). I added her night to the stage-2 method and tried all eight combinations on the selection seeds; ties went to the simpler night. With all three off the code reproduces the stage-2 runs exactly, and the night draws its own random numbers, so every setting meets the same tasks.

Selection (200 tasks, seeds 100 to 102): no night 88.23; scaling down 88.25; scaling down with renewal 88.25; renewal 88.20; every night with rehearsal between 86.38 and 86.48. Scaling down alone was chosen.

| Method | All 500 tasks | Last 50 tasks |
|---|---|---|
| Stage 2 + scaling down at night | **88.66** | **88.70** |
| Stage 2: L2 Init + ReDo | 88.61 | 88.63 |

On the test seeds the night adds +0.06 points over all 500 tasks (95% CI [+0.01, +0.10], p = 0.026) and +0.07 over the last 50 (p = 0.022); against L2 Init alone it is +0.21 points (p = 1.9e-05). The gain is small, as any gain must be on a benchmark this close to solved. Rehearsal likely hurts here because the score is how well each new task is learned, and replaying old tasks spends the network's learning on the past; renewal adds nothing over ReDo, which already renews silent units.

## 6 Limitations

One small benchmark, 5 test seeds and selection on the first 200 tasks only; Kumar et al.'s curves were compared by ranking, not by number. The open questions of the field lie at larger scale (continual ImageNet, class-incremental CIFAR-100, reinforcement learning), which this study does not reach.

## 7 Reproducibility

Every number here is filled by `make_paper.py` from the results files, and `check_numbers.py` confirms the paper matches them and that the stated protocol matches the code. Stage 1: `python3 plast.py select`, `python3 plast.py test`, `python3 report.py`; stage 2: `python3 select2.py select`, `python3 select2.py test`; stage 3: `python3 h3.py select`, `python3 h3.py test`, `python3 report3.py`.

## References

- Abbas, Z., Zhao, R., Modayil, J., White, A. and Machado, M. C. (2023). Loss of plasticity in continual deep reinforcement learning. *CoLLAs*.
- Ash, J. T. and Adams, R. P. (2020). On warm-starting neural network training. *NeurIPS*.
- Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R. and Sutton, R. S. (2024). Loss of plasticity in deep continual learning. *Nature*.
- Kumar, S., Marklund, H. and Van Roy, B. (2023). Maintaining plasticity in continual learning via regenerative regularization. arXiv:2308.11958.
- Lyle, C., Zheng, Z., Nikishin, E., Pires, B. A., Pascanu, R. and Dabney, W. (2023). Understanding plasticity in neural networks. *ICML*.
- Lyle, C., Zheng, Z., Khetarpal, K., van Hasselt, H., Pascanu, R., Martens, J. and Dabney, W. (2024). Disentangling the causes of plasticity loss in neural networks. arXiv:2402.18762.
- Shang, W., Sohn, K., Almeida, D. and Lee, H. (2016). Understanding and improving convolutional neural networks via concatenated rectified linear units. *ICML*.
- Sokar, G., Agarwal, R., Castro, P. S. and Evci, U. (2023). The dormant neuron phenomenon in deep reinforcement learning. *ICML*.
- Tononi, G. and Cirelli, C. (2014). Sleep and the price of plasticity: from synaptic and cellular homeostasis to memory consolidation and integration. *Neuron*.
