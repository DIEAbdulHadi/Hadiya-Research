# Loss of Plasticity on Long Permuted-MNIST Sequences: Eight Published Fixes Compared, and a Small Gain from Combining Two

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

A network trained on one task after another gradually loses its ability to learn. I rebuilt eight published remedies and compared them on the 500-task Permuted-MNIST benchmark of Kumar, Marklund and Van Roy (2023), with every setting chosen on separate selection seeds and the test run on 5 further seeds. Plain Adam loses plasticity: its online accuracy falls by {{adam_drop}} points from the first 50 tasks to the last 50, as the paper found. L2 Init, an L2 penalty toward the initial weights, is the best single fix (online accuracy {{l2init_all}}% over all 500 tasks), ahead of ReDo ({{redo_all}}%), L2 toward zero ({{l2_all}}%) and continual backprop ({{cbp_all}}%), and well ahead of layer normalisation alone ({{layernorm_all}}%). Combining L2 Init with ReDo's recycling of silent units, chosen on the selection seeds among seven candidate settings, raises it to {{l2init_redo_all}}% ({{l2init_redo_vs}} points, 95% CI {{gain_ci}}, p = {{l2init_redo_vs_p}}). Both parts are published; the gain is small and the benchmark is close to solved. A new rule of my own, a usefulness-weighted pull toward the initial weights, did worse than L2 Init on selection and is reported as such. Finally, I added one habit from my own design of a digital being, a slight scaling down of the hidden weights after each task (synaptic homeostasis), chosen on the selection seeds from eight combinations of nightly habits. It raises the combined method from {{h3_s2_total}}% to {{h3_total}}% ({{h3_vs_stage2_total}} points, p = {{h3_vs_stage2_total_p}}); rehearsing past tasks at night lowered selection accuracy by almost two points.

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
| L2 Init (Kumar et al. 2023) | {{l2init_hp}} | **{{l2init_all}}** ({{l2init_all_sd}}) | {{l2init_l50}} | {{l2init_drop}} | |
| ReDo (Sokar et al. 2023) | {{redo_hp}} | {{redo_all}} ({{redo_all_sd}}) | {{redo_l50}} | {{redo_drop}} | {{redo_vs}}, p = {{redo_vs_p}} |
| L2 toward zero | {{l2_hp}} | {{l2_all}} ({{l2_all_sd}}) | {{l2_l50}} | {{l2_drop}} | {{l2_vs}}, p = {{l2_vs_p}} |
| Continual backprop (Dohare et al. 2024) | {{cbp_hp}} | {{cbp_all}} ({{cbp_all_sd}}) | {{cbp_l50}} | {{cbp_drop}} | {{cbp_vs}}, p = {{cbp_vs_p}} |
| Shrink and perturb (Ash and Adams 2020) | {{snp_hp}} | {{snp_all}} ({{snp_all_sd}}) | {{snp_l50}} | {{snp_drop}} | {{snp_vs}}, p = {{snp_vs_p}} |
| Layer norm + L2 (Lyle et al. 2024) | {{ln_l2_hp}} | {{ln_l2_all}} ({{ln_l2_all_sd}}) | {{ln_l2_l50}} | {{ln_l2_drop}} | {{ln_l2_vs}}, p = {{ln_l2_vs_p}} |
| Concatenated ReLU | {{crelu_hp}} | {{crelu_all}} ({{crelu_all_sd}}) | {{crelu_l50}} | {{crelu_drop}} | {{crelu_vs}}, p = {{crelu_vs_p}} |
| Layer norm | {{layernorm_hp}} | {{layernorm_all}} ({{layernorm_all_sd}}) | {{layernorm_l50}} | {{layernorm_drop}} | {{layernorm_vs}}, p = {{layernorm_vs_p}} |
| Adam, no fix | {{adam_hp}} | {{adam_all}} ({{adam_all_sd}}) | {{adam_l50}} | {{adam_drop}} | {{adam_vs}}, p = {{adam_vs_p}} |

Plain Adam and layer normalisation alone lose about nine points of online accuracy between the first and last 50 tasks; layer norm with L2 and concatenated ReLU lose about two; L2 Init, ReDo, L2 toward zero, continual backprop and shrink and perturb lose none. L2 Init is best and every other fix is significantly behind it. This agrees with Kumar et al. (2023), who report results as curves, so the comparison is with their ranking, not with printed numbers.

## 4 Stage 2: combinations and a new variant

Seven candidate settings were scored on the selection seeds (200 tasks, seeds 100 to 102): L2 Init with ReDo ({{sel_l2init_redo}}), L2 Init alone ({{sel_l2init}}, the reference), L2 Init with continual backprop ({{sel_l2init_cbp}}), layer norm with L2 Init ({{sel_ln_l2init_0p001}} at strength 0.001, {{sel_ln_l2init_0p0001}} at 0.0001), and a new rule of my own: pull each hidden unit toward its initial weights with a strength that falls as the unit becomes more useful, usefulness measured as continual backprop measures it ({{sel_ul2init_0p003}}, {{sel_ul2init_0p001}} and {{sel_ul2init_0p0003}} at strengths 0.003, 0.001 and 0.0003). L2 Init with ReDo was chosen.

On the test seeds over 500 tasks it reaches **{{l2init_redo_all}}%** ({{l2init_redo_all_sd}}) against {{l2init_all}}% for L2 Init: {{l2init_redo_vs}} points, 95% CI {{gain_ci}}, paired t-test p = {{l2init_redo_vs_p}}, Wilcoxon p = {{gain_pw}}, better on {{n_better}} of 5 seeds. Over the last 50 tasks the gain is {{gain_l50}} points (p = {{gain_l50_p}}).

Both parts are published, and I found no paper reporting this exact pair on this benchmark; I do not claim it as an invention. My own usefulness-weighted rule did worse than plain L2 Init on selection and was not carried forward.

## 5 Stage 3: a night for a digital being

The research behind this study is for Hadiya, a digital being designed to sleep. Her night does three things, each tested on its own in an earlier benchmark: she rehearses a few kept moments from the last 50 tasks (16 images and the pixel order of each, 25 steps of batch 16 after each task, not scored), she renews the 2% of hidden units that mattered least that day (usefulness as in continual backprop, on 256 images of the day), and she scales her hidden weights down by 2% (synaptic homeostasis; Tononi and Cirelli 2014). I added her night to the stage-2 method and tried all eight combinations on the selection seeds; ties went to the simpler night. With all three off the code reproduces the stage-2 runs exactly, and the night draws its own random numbers, so every setting meets the same tasks.

Selection (200 tasks, seeds 100 to 102): no night {{h3_val_do0_re0_re0}}; scaling down {{h3_val_do0p02_re0_re0}}; scaling down with renewal {{h3_val_do0p02_re0_re0p02}}; renewal {{h3_val_do0_re0_re0p02}}; every night with rehearsal between {{h3_val_do0_re25_re0p02}} and {{h3_val_do0p02_re25_re0p02}}. Scaling down alone was chosen.

| Method | All 500 tasks | Last 50 tasks |
|---|---|---|
| Stage 2 + scaling down at night | **{{h3_total}}** | **{{h3_last50}}** |
| Stage 2: L2 Init + ReDo | {{h3_s2_total}} | {{h3_s2_last50}} |

On the test seeds the night adds {{h3_vs_stage2_total}} points over all 500 tasks (95% CI {{h3_vs_stage2_total_ci}}, p = {{h3_vs_stage2_total_p}}) and {{h3_vs_stage2_last50}} over the last 50 (p = {{h3_vs_stage2_last50_p}}); against L2 Init alone it is {{h3_vs_l2init_total}} points (p = {{h3_vs_l2init_total_p}}). The gain is small, as any gain must be on a benchmark this close to solved. Rehearsal likely hurts here because the score is how well each new task is learned, and replaying old tasks spends the network's learning on the past; renewal adds nothing over ReDo, which already renews silent units.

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
