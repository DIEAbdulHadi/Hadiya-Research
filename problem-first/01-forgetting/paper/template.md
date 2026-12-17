# Augmented Memories on Top of a Complementary-Learning-System Rehearsal: a Faithful Re-evaluation and a Small Improvement on the Mammoth MNIST Benchmarks

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

Catastrophic forgetting, the loss of earlier skills when a network learns new ones, remains the central obstacle to continual learning. Before proposing anything, I rebuilt five leading rehearsal methods (DER, DER++, ER-ACE, CLS-ER and SER, with ER, fine-tuning and joint training as references) from their papers and reran them at the full published protocol on the three MNIST benchmarks of Buzzega et al. (2020), with 10 seeds each. Of the {{n_pub}} reruns that have a published number, {{n_match}} fall within two published standard deviations (or 2 points) of it. On top of the strongest method, CLS-ER (Arani et al. 2022), I then added two known ingredients, a random shift of each replayed memory and a class-balanced buffer, chosen on held-out validation data only. On Seq-MNIST in the Class-IL setting this raises accuracy from {{smn_clser_200}}% to {{smn_clser_plus_200}}% with 200 stored examples ({{smn_gain_200}} points, p = {{smn_gain_200_p}}), from {{smn_clser_500}}% to {{smn_clser_plus_500}}% with 500, and from {{smn_clser_5120}}% to {{smn_clser_plus_5120}}% with 5,120; on Rotated MNIST it adds {{rmn_gain_200}}, {{rmn_gain_500}} and {{rmn_gain_5120}} points. On Permuted MNIST validation rejected both ingredients and the method is unchanged. A control that adds the same ingredients to DER++ recovers most of the Seq-MNIST gain, so the gain comes mainly from the ingredients, which are known. I report two further rounds of ideas that did not help. Finally, I added two parts of my own design for a digital being's memory, a short sleep that replays only memory after each task and a memory that keeps the most varied examples of each class, again chosen on validation only. With 5,120 stored examples they beat the improved method by {{h3_smn_5120_d}} points on Seq-MNIST (p = {{h3_smn_5120_p}}) and by {{h3_rmn_5120_d}} points on Rotated MNIST (p = {{h3_rmn_5120_p}}); with smaller memories they tie it or were not chosen. All results are small-scale (a 784-100-100-10 network on CPU); the CIFAR benchmarks, where the published gap to joint training is far larger, are left for future work. Code and every per-seed result are in the accompanying repository.

## 1 Introduction

A network trained on a sequence of tasks forgets the earlier ones (McCloskey and Cohen 1989; French 1999). Rehearsal methods keep a small buffer of past examples and replay them. Among them, Dark Experience Replay (DER, DER++; Buzzega et al. 2020) also stores the network's outputs and matches them later, and CLS-ER (Arani et al. 2022) keeps two slowly averaged copies of the network, a plastic one and a stable one, and pulls replayed examples toward whichever copy is more confident about the true class.

Continual-learning results are hard to compare: papers differ in network, initialisation, number of passes, buffer and hyperparameter search. This paper therefore does two things in order:

1. **Stage 1, a faithful re-evaluation.** I rebuilt the leading methods from their papers and checked every rerun against the number the paper reports, at the full protocol of Buzzega et al. (2020), with 10 seeds.
2. **Stage 2, a small improvement on the best.** I tried three rounds of additions on top of CLS-ER, chose among them on validation data only, and scored the choice on the test sets with paired tests against the rerun CLS-ER, plus a control.

My contribution is a careful, fully reproducible measurement, not a new algorithm: the two ingredients that help are known (memory augmentation, as in Repeated Augmented Rehearsal, Zhang et al. 2022; class-balanced buffers, as in CBRS, Chrysakis and Moens 2020). What is new is showing, on the standard protocol and with a control, how much they add to the strongest published method, and reporting what did not help.

## 2 Related work

**Rehearsal.** Experience replay (ER; Chaudhry et al. 2019; Riemer et al. 2019) mixes stored examples into each batch. GEM and A-GEM (Lopez-Paz and Ranzato 2017; Chaudhry et al. 2019) constrain gradients with them. DER and DER++ (Buzzega et al. 2020) store logits and match them. ER-ACE (Caccia et al. 2022) lets the incoming batch compete only among its own classes, to limit the disruption of old classes. CLS-ER (Arani et al. 2022) adds fast and slow averaged models, in the spirit of complementary learning systems. SER (Zhuo et al. 2023) adds consistency to the model saved at the previous task boundary.

**Buffer content and augmentation.** Class-balanced reservoir sampling (CBRS; Chrysakis and Moens 2020) keeps classes equally represented. Augmenting replayed examples is standard on CIFAR (random crops and flips in DER++, CLS-ER and SER) and is the core of Repeated Augmented Rehearsal (Zhang et al. 2022), but it is not used on the MNIST benchmarks of Buzzega et al. (2020).

**Pretrained models.** With a large pretrained backbone, class-incremental learning on CIFAR-100 approaches joint training (e.g. RanPAC, McDonnell et al. 2023). My setting, learning features from the stream itself, is the harder one and the one these benchmarks measure.

## 3 Setting and methods

**Benchmarks** (Buzzega et al. 2020). *Seq-MNIST*: 5 tasks of 2 digits each, Class-IL (one output head, no task identity at test time), batch 10. *Permuted MNIST*: 20 tasks, each a fixed random pixel permutation, Domain-IL, batch 128. *Rotated MNIST*: 20 tasks, each a fixed random rotation in [0°, 180°), Domain-IL, batch 128. One pass over each task. Score: mean accuracy over the test sets of all tasks after the last task.

**Network and training.** A fully connected 784-100-100-10 ReLU network, initialised as in the authors' code (Xavier-uniform weights, zero biases), plain SGD with the learning rate each paper reports. Buffers of 200, 500 and 5,120 examples, filled by reservoir sampling.

**Rebuilt methods.** Fine-tuning and one-pass joint training (bounds), ER, DER, DER++, ER-ACE, CLS-ER and SER, each with the settings in its own paper's hyperparameter table (DER/DER++: Buzzega et al. 2020, Table 9; CLS-ER: Arani et al. 2022, Table S4; SER: α = β = 0.2 for MNIST, with DER++'s learning rate because SER's paper does not give one). I read CLS-ER's public code to check my rebuild; it was there that I found the initialisation, which moved every method toward its published number.

**My additions (stage 2).** (i) *Augmented memories*: each replayed image is shifted by a random whole number of pixels between -k and k in each direction (zero padding), freshly at every replay. (ii) *Class-balanced buffer*: once the buffer is full, an incoming example replaces a random example of the most represented class, unless its own class is the most represented, in which case reservoir sampling within its class decides. Both apply to CLS-ER without other change; nothing else in the training (steps, learning rate, consistency weight) changes.

## 4 Protocol

**Stage 1.** 10 seeds (0-9) per method, benchmark and buffer, settings exactly as published.

**Stage 2 selection.** The last 10% of each task's training data was held out as validation, on seeds 100-104; the test sets were not used. Three rounds were tried: (1) ER-ACE's asymmetric loss, DER's stored logits and a forward consistency to the stable model; (2) correcting recency bias after training (per-class offsets learned on the buffer, model averaging, retraining the last layer); (3) augmented memories (k ∈ {0, 1, 2}) and the class-balanced buffer. Per benchmark and buffer, the setting with the best validation accuracy was chosen; ties went to the simpler setting.

**Stage 2 test.** The chosen setting on test seeds 0-9, paired by seed with the stage-1 reruns of CLS-ER and DER++ on the same seeds; as a control, DER++ with the same additions. Paired t-tests and 95% confidence intervals of the mean paired difference.

## 5 Results

### 5.1 Stage 1: the rebuilt methods match their papers

Accuracy (%), mean (SD) over 10 seeds; published values in brackets.

| Method | Seq-MNIST 200 | Seq-MNIST 500 | Seq-MNIST 5120 | P-MNIST 200 | P-MNIST 500 | P-MNIST 5120 | R-MNIST 200 | R-MNIST 500 | R-MNIST 5120 |
|---|---|---|---|---|---|---|---|---|---|
| ER | {{smn_er_200}} [{{pub_smn_er_200}}] | {{smn_er_500}} [{{pub_smn_er_500}}] | {{smn_er_5120}} [{{pub_smn_er_5120}}] | {{pmn_er_200}} [{{pub_pmn_er_200}}] | {{pmn_er_500}} [{{pub_pmn_er_500}}] | {{pmn_er_5120}} [{{pub_pmn_er_5120}}] | {{rmn_er_200}} [{{pub_rmn_er_200}}] | {{rmn_er_500}} [{{pub_rmn_er_500}}] | {{rmn_er_5120}} [{{pub_rmn_er_5120}}] |
| DER | {{smn_der_200}} [{{pub_smn_der_200}}] | {{smn_der_500}} [{{pub_smn_der_500}}] | {{smn_der_5120}} [{{pub_smn_der_5120}}] | {{pmn_der_200}} [{{pub_pmn_der_200}}] | {{pmn_der_500}} [{{pub_pmn_der_500}}] | {{pmn_der_5120}} [{{pub_pmn_der_5120}}] | {{rmn_der_200}} [{{pub_rmn_der_200}}] | {{rmn_der_500}} [{{pub_rmn_der_500}}] | {{rmn_der_5120}} [{{pub_rmn_der_5120}}] |
| DER++ | {{smn_derpp_200}} [{{pub_smn_derpp_200}}] | {{smn_derpp_500}} [{{pub_smn_derpp_500}}] | {{smn_derpp_5120}} [{{pub_smn_derpp_5120}}] | {{pmn_derpp_200}} [{{pub_pmn_derpp_200}}] | {{pmn_derpp_500}} [{{pub_pmn_derpp_500}}] | {{pmn_derpp_5120}} [{{pub_pmn_derpp_5120}}] | {{rmn_derpp_200}} [{{pub_rmn_derpp_200}}] | {{rmn_derpp_500}} [{{pub_rmn_derpp_500}}] | {{rmn_derpp_5120}} [{{pub_rmn_derpp_5120}}] |
| ER-ACE | {{smn_erace_200}} | {{smn_erace_500}} | {{smn_erace_5120}} | {{pmn_erace_200}} | {{pmn_erace_500}} | {{pmn_erace_5120}} | {{rmn_erace_200}} | {{rmn_erace_500}} | {{rmn_erace_5120}} |
| SER | {{smn_ser_200}} | {{smn_ser_500}} | {{smn_ser_5120}} | {{pmn_ser_200}} [{{pub_pmn_ser_200}}] | {{pmn_ser_500}} [{{pub_pmn_ser_500}}] | {{pmn_ser_5120}} | {{rmn_ser_200}} [{{pub_rmn_ser_200}}] | {{rmn_ser_500}} [{{pub_rmn_ser_500}}] | {{rmn_ser_5120}} |
| CLS-ER | {{smn_clser_200}} [{{pub_smn_clser_200}}] | {{smn_clser_500}} [{{pub_smn_clser_500}}] | {{smn_clser_5120}} [{{pub_smn_clser_5120}}] | {{pmn_clser_200}} [{{pub_pmn_clser_200}}] | {{pmn_clser_500}} [{{pub_pmn_clser_500}}] | {{pmn_clser_5120}} [{{pub_pmn_clser_5120}}] | {{rmn_clser_200}} [{{pub_rmn_clser_200}}] | {{rmn_clser_500}} [{{pub_rmn_clser_500}}] | {{rmn_clser_5120}} [{{pub_rmn_clser_5120}}] |

Bounds: fine-tuning {{smn_sgd_0}} / {{pmn_sgd_0}} / {{rmn_sgd_0}}; one-pass joint training {{smn_joint_0}} / {{pmn_joint_0}} / {{rmn_joint_0}} (published {{pub_smn_joint_0}} / {{pub_pmn_joint_0}} / {{pub_rmn_joint_0}}).

{{n_match}} of {{n_pub}} reruns match. The two that do not are SER on Permuted MNIST ({{pmn_ser_200}} and {{pmn_ser_500}} against {{pub_pmn_ser_200}} and {{pub_pmn_ser_500}}), most likely because SER's learning rate is not published. CLS-ER is the strongest method overall, as its paper reports; DER++ is level with it on Permuted MNIST.

### 5.2 Stage 2: augmented memories on top of CLS-ER

| Benchmark | Buffer | My method | CLS-ER (rerun) | Difference [95% CI] | p |
|---|---|---|---|---|---|
| Seq-MNIST | 200 | **{{smn_clser_plus_200}}** ({{smn_clser_plus_200_sd}}) | {{smn_clser_200}} ({{smn_clser_200_sd}}) | {{smn_gain_200}} [{{smn_gain_200_ci}}] | {{smn_gain_200_p}} |
| Seq-MNIST | 500 | **{{smn_clser_plus_500}}** ({{smn_clser_plus_500_sd}}) | {{smn_clser_500}} ({{smn_clser_500_sd}}) | {{smn_gain_500}} [{{smn_gain_500_ci}}] | {{smn_gain_500_p}} |
| Seq-MNIST | 5,120 | **{{smn_clser_plus_5120}}** ({{smn_clser_plus_5120_sd}}) | {{smn_clser_5120}} ({{smn_clser_5120_sd}}) | {{smn_gain_5120}} [{{smn_gain_5120_ci}}] | {{smn_gain_5120_p}} |
| Rotated MNIST | 200 | **{{rmn_clser_plus_200}}** ({{rmn_clser_plus_200_sd}}) | {{rmn_clser_200}} ({{rmn_clser_200_sd}}) | {{rmn_gain_200}} [{{rmn_gain_200_ci}}] | {{rmn_gain_200_p}} |
| Rotated MNIST | 500 | **{{rmn_clser_plus_500}}** ({{rmn_clser_plus_500_sd}}) | {{rmn_clser_500}} ({{rmn_clser_500_sd}}) | {{rmn_gain_500}} [{{rmn_gain_500_ci}}] | {{rmn_gain_500_p}} |
| Rotated MNIST | 5,120 | **{{rmn_clser_plus_5120}}** ({{rmn_clser_plus_5120_sd}}) | {{rmn_clser_5120}} ({{rmn_clser_5120_sd}}) | {{rmn_gain_5120}} [{{rmn_gain_5120_ci}}] | {{rmn_gain_5120_p}} |

On Seq-MNIST and Rotated MNIST, validation chose a one-pixel shift at every buffer size, and the class-balanced buffer only for Seq-MNIST with 200 examples. On Permuted MNIST both ingredients hurt on validation (a one-pixel shift: {{r3_pmn_200_a1b0}} against {{r3_pmn_200_a0b0}} with 200 examples; the balanced buffer: {{r3_pmn_200_a0b1}}), as expected: shifting scrambled pixels destroys the pattern, and balancing classes in Domain-IL pushes out old tasks. CLS-ER is therefore left unchanged there.

With 5,120 stored examples, my method ({{smn_clser_plus_5120}}%) exceeds one-pass joint training without augmentation ({{smn_joint_0}}%); that bound is not a ceiling once memories are augmented.

### 5.3 Where the gain comes from: a control

DER++ with the same additions:

| Benchmark | Buffer | DER++ + additions | My method minus it | p |
|---|---|---|---|---|
| Seq-MNIST | 200 | {{smn_derpp_plus_200}} | {{smn_vsctrl_200}} | {{smn_vsctrl_200_p}} |
| Seq-MNIST | 500 | {{smn_derpp_plus_500}} | {{smn_vsctrl_500}} | {{smn_vsctrl_500_p}} |
| Seq-MNIST | 5,120 | {{smn_derpp_plus_5120}} | {{smn_vsctrl_5120}} | {{smn_vsctrl_5120_p}} |
| Rotated MNIST | 200 | {{rmn_derpp_plus_200}} | {{rmn_vsctrl_200}} | {{rmn_vsctrl_200_p}} |
| Rotated MNIST | 500 | {{rmn_derpp_plus_500}} | {{rmn_vsctrl_500}} | {{rmn_vsctrl_500_p}} |
| Rotated MNIST | 5,120 | {{rmn_derpp_plus_5120}} | {{rmn_vsctrl_5120}} | {{rmn_vsctrl_5120_p}} |

On Seq-MNIST most of the gain over CLS-ER is the additions themselves: with 200 examples DER++ with the same additions ties my method. CLS-ER underneath adds about half a point with larger buffers, and more on Rotated MNIST with small buffers.

### 5.4 What did not help

On Seq-MNIST with 200 examples (validation): plain CLS-ER scored {{r1_smn_200_0_0p0_0p0}}; adding ER-ACE's asymmetric loss gave {{r1_smn_200_1_0p0_0p0}}; adding DER's stored logits (weight 0.2) gave {{r1_smn_200_0_0p2_0p0}}; adding forward consistency to the stable model (weight 0.1) gave {{r1_smn_200_0_0p0_0p1}}. Correcting recency bias after training: plain {{r2_none_200}}, best correction {{r2_best_200}}. None helped. The stable model of CLS-ER already shows little recency bias on this benchmark, so there was little to correct.

### 5.5 Stage 3: sleep and varied memory

Hadiya, the digital being this research is for, was designed with two habits of memory, first tested on their own in `benchmarks/b01_continual/`. I added both on top of the stage-2 method. **Sleep:** after each task, a number of steps (0, 100 or 400) that replay only the buffer, with the same CLS-ER loss and the same slow-copy updates. **Varied memory:** at the end of each task, every buffer slot filled during that task is re-filled with the most varied examples of the same class from that task (greedy farthest-point selection in the stable model's features, from up to 1,000 candidates), keeping each class's number of slots. Both use the task boundary, which the stage-2 method does not. The six combinations were scored on the same validation seeds as stage 2; ties went to the simpler setting. With neither, the code reproduces the stage-2 runs exactly, so the test comparison is paired run for run.

| Benchmark | Buffer | Chosen | Stage 3 | Stage 2 | CLS-ER | Stage 3 minus stage 2 |
|---|---|---|---|---|---|---|
| Seq-MNIST | 200 | {{h3_smn_200_ch}} | {{h3_smn_200}} | {{h3_smn_200_s2}} | {{h3_smn_200_clser}} | {{h3_smn_200_d}} |
| Seq-MNIST | 500 | {{h3_smn_500_ch}} | {{h3_smn_500}} | {{h3_smn_500_s2}} | {{h3_smn_500_clser}} | {{h3_smn_500_d}} {{h3_smn_500_ci}}, p = {{h3_smn_500_p}} |
| Seq-MNIST | 5,120 | {{h3_smn_5120_ch}} | **{{h3_smn_5120}}** | {{h3_smn_5120_s2}} | {{h3_smn_5120_clser}} | **{{h3_smn_5120_d}}** {{h3_smn_5120_ci}}, p = {{h3_smn_5120_p}} |
| Rotated MNIST | 200 | {{h3_rmn_200_ch}} | {{h3_rmn_200}} | {{h3_rmn_200_s2}} | {{h3_rmn_200_clser}} | {{h3_rmn_200_d}} |
| Rotated MNIST | 500 | {{h3_rmn_500_ch}} | {{h3_rmn_500}} | {{h3_rmn_500_s2}} | {{h3_rmn_500_clser}} | {{h3_rmn_500_d}} {{h3_rmn_500_ci}}, p = {{h3_rmn_500_p}} |
| Rotated MNIST | 5,120 | {{h3_rmn_5120_ch}} | **{{h3_rmn_5120}}** | {{h3_rmn_5120_s2}} | {{h3_rmn_5120_clser}} | **{{h3_rmn_5120_d}}** {{h3_rmn_5120_ci}}, p = {{h3_rmn_5120_p}} |
| Permuted MNIST | 200 | {{h3_pmn_200_ch}} | {{h3_pmn_200}} | {{h3_pmn_200_s2}} | {{h3_pmn_200_clser}} | {{h3_pmn_200_d}} |
| Permuted MNIST | 500 | {{h3_pmn_500_ch}} | {{h3_pmn_500}} | {{h3_pmn_500_s2}} | {{h3_pmn_500_clser}} | {{h3_pmn_500_d}} {{h3_pmn_500_ci}}, p = {{h3_pmn_500_p}} |
| Permuted MNIST | 5,120 | {{h3_pmn_5120_ch}} | {{h3_pmn_5120}} | {{h3_pmn_5120_s2}} | {{h3_pmn_5120_clser}} | {{h3_pmn_5120_d}} |

*Table: stage 3 on the test sets, mean final accuracy (%) over seeds 0 to 9. Where neither part was chosen, stage 3 is the stage-2 method and the difference is zero by construction. On Permuted MNIST the stage-2 method is CLS-ER itself.*

Both parts help only with the largest memory. With few slots per class, the most varied examples are the unusual ones, and validation found the varied memory hurt badly there and on every Permuted MNIST setting. The gains are small but significant, and they are the first part of this work that is my own design rather than a published ingredient.

### 5.6 At CIFAR-10 scale

I repeated the comparison on Seq-CIFAR-10 (ResNet-18, class-incremental, 5 tasks, 10 epochs per task instead of the published 50, with CLS-ER's slow-copy rates scaled to keep the published number of updates; GPU runs on a free Kaggle T4). Here the order changes. CLS-ER scores {{gc_clser_200}}% (buffer 200) and {{gc_clser_500}}% (500) over 5 seeds; my stage-2 method with the class-balanced buffer scores {{gc_bal_200}}% and {{gc_bal_500}}% ({{gc_d_200}} and {{gc_d_500}} points, paired p = {{gc_p_200}} and {{gc_p_500}}). Balancing holds the newest classes out of the stable model, so the last task is barely learned. Hadiya's sleep (400 steps after each task, fixed from the MNIST work) on top of the stage-2 method recovers much of the loss: over seeds 0 to 2 it scores {{gb_sleep_200}}% and {{gb_sleep_500}}%, {{gb_vbal_200}} and {{gb_vbal_500}} points against the stage-2 method (p = {{gb_vbal_p_200}} and {{gb_vbal_p_500}}), but still {{gb_vclser_200}} and {{gb_vclser_500}} points against CLS-ER (p = {{gb_vclser_p_200}} and {{gb_vclser_p_500}}). At this scale the ranking is CLS-ER first, sleep second, my stage-2 method last. Sleep on top of CLS-ER itself is the next test. Raw results: `release/gpu/results/gpu04c_forgetting_cifar10_fixed/` and `release/gpu/results/gpu04b_forgetting_cifar10_hadiya_fixed/`.

## 6 Limitations

- **Scale.** Every result in sections 5.1 to 5.5 uses MNIST variants and a two-layer network on a 4-core CPU; section 5.6 is one CIFAR-10 check at a fifth of the published training, with 3 to 5 seeds. On Seq-CIFAR-10 and Seq-CIFAR-100 trained from scratch, the published gap to joint training is 17 to 37 points (Arani et al. 2022; Zhuo et al. 2023), and replay augmentation is already standard there, so the gain I report may shrink or vanish. I could not test it: CIFAR's download site is blocked from my machine and I had no GPU.
- **Novelty.** Both stage-2 ingredients are published; my contribution there is the measurement. The stage-3 additions are my own design, but sleep-like replay phases and diverse buffer selection both have relatives in the literature, and their gains are small and appear only at the largest buffer.
- **Single protocol.** One pass per task with the published batch sizes; multi-epoch or online variants were not studied.
- **SER.** My SER is 3.3 points below its paper on Permuted MNIST, probably because its learning rate is unpublished; I report it as found.

## 7 Conclusion

At the standard protocol, the leading rehearsal methods reproduce: {{n_match}} of {{n_pub}} published numbers were matched with an independent PyTorch rebuild, once the initialisation of the original code was used. On top of the strongest of them, CLS-ER, replaying each memory with a one-pixel random shift, and on Seq-MNIST with 200 examples also balancing the buffer across classes, raises accuracy by {{smn_gain_200}} points with 200 stored examples, and passes one-pass joint training with 5,120. The ingredients are known and cheap. My own additions, sleep and a varied memory, add {{h3_smn_5120_d}} and {{h3_rmn_5120_d}} points more with 5,120 stored examples, at the cost of using the task boundary. The open question is whether they still help where forgetting is hardest, on CIFAR from scratch.

## Reproducibility

Everything is in `problem-first/01-forgetting/` of the repository: `stage1-state-of-the-art/cl.py` (all methods; `python3 cl.py`, about 1.5 hours on 4 CPU cores; `report.py`), `stage2-our-improvement/cl2.py` (selection), `test2.py` and `report2.py`, and `stage3-hadiya/h3.py` and `report3.py` for stage 3. `results.json`, `test2.json` and the selection files hold every run of every seed. Every number in this paper is filled in from those files by `paper/make_paper.py` and checked again by `paper/check_numbers.py`.

## References

- Arani, E., Sarfraz, F. and Zonooz, B. (2022). Learning fast, learning slow: a general continual learning method based on complementary learning system. *ICLR*. arXiv:2201.12604.
- Buzzega, P., Boschini, M., Porrello, A., Abati, D. and Calderara, S. (2020). Dark experience for general continual learning: a strong, simple baseline. *NeurIPS*. arXiv:2004.07211.
- Caccia, L., Aljundi, R., Asadi, N., Tuytelaars, T., Pineau, J. and Belilovsky, E. (2022). New insights on reducing abrupt representation change in online continual learning. *ICLR*.
- Chaudhry, A., Ranzato, M., Rohrbach, M. and Elhoseiny, M. (2019). Efficient lifelong learning with A-GEM. *ICLR*.
- Chaudhry, A. et al. (2019). On tiny episodic memories in continual learning. arXiv:1902.10486.
- Chrysakis, A. and Moens, M.-F. (2020). Online continual learning from imbalanced data. *ICML*.
- French, R. M. (1999). Catastrophic forgetting in connectionist networks. *Trends in Cognitive Sciences* 3(4).
- Lopez-Paz, D. and Ranzato, M. (2017). Gradient episodic memory for continual learning. *NeurIPS*.
- McCloskey, M. and Cohen, N. J. (1989). Catastrophic interference in connectionist networks. *Psychology of Learning and Motivation* 24.
- McDonnell, M. D., Gong, D., Parvaneh, A., Abbasnejad, E. and van den Hengel, A. (2023). RanPAC: random projections and pre-trained models for continual learning. *NeurIPS*. arXiv:2307.02251.
- Riemer, M. et al. (2019). Learning to learn without forgetting by maximizing transfer and minimizing interference. *ICLR*.
- Zhang, Y., Pfahringer, B., Frank, E., Bifet, A., Lim, N. J. S. and Jia, Y. (2022). A simple but strong baseline for online continual learning: repeated augmented rehearsal. *NeurIPS*.
- Zhuo, T. et al. (2023). Continual learning with strong experience replay. arXiv:2305.13622.

## Appendix A: settings

| Benchmark | Method | Buffer 200 | Buffer 500 | Buffer 5,120 |
|---|---|---|---|---|
| Seq-MNIST (batch 10) | ER lr | 0.01 | 0.1 | 0.1 |
| | DER lr, α | 0.03, 0.2 | 0.03, 1.0 | 0.1, 0.5 |
| | DER++ lr, α, β | 0.03, 0.2, 1.0 | 0.03, 1.0, 0.5 | 0.1, 0.2, 0.5 |
| | CLS-ER lr, λ, minibatch | 0.03, 2.0, 128 | 0.1, 2.0, 32 | 0.1, 2.0, 32 |
| P-MNIST (batch 128) | ER lr | 0.2 | 0.2 | 0.2 |
| | DER++ lr, α, β | 0.1, 1.0, 1.0 | 0.2, 1.0, 0.5 | 0.2, 0.5, 1.0 |
| | CLS-ER lr, λ | 0.2, 1.0 | 0.2, 1.0 | 0.2, 1.0 |
| R-MNIST (batch 128) | DER++ lr, α, β | 0.1, 1.0, 0.5 | 0.2, 0.5, 1.0 | 0.2, 0.5, 0.5 |
| | CLS-ER lr, λ | 0.2, 0.75 | 0.2, 0.75 | 0.2, 0.75 |

The full list, with CLS-ER's averaging rates, is in `stage1-state-of-the-art/cl.py` (`HP`).
