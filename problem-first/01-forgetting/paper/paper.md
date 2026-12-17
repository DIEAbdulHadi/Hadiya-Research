# Augmented Memories on Top of a Complementary-Learning-System Rehearsal: a Faithful Re-evaluation and a Small Improvement on the Mammoth MNIST Benchmarks

**Dudekula Abdul Hadi** (DIEAbdulHadi), independent researcher, Yemmiganur, Andhra Pradesh, India

*Preprint draft, 13 December 2026. Not peer reviewed.*

## Abstract

Catastrophic forgetting, the loss of earlier skills when a network learns new ones, remains the central obstacle to continual learning. Before proposing anything, I rebuilt five leading rehearsal methods (DER, DER++, ER-ACE, CLS-ER and SER, with ER, fine-tuning and joint training as references) from their papers and reran them at the full published protocol on the three MNIST benchmarks of Buzzega et al. (2020), with 10 seeds each. Of the 46 reruns that have a published number, 44 fall within two published standard deviations (or 2 points) of it. On top of the strongest method, CLS-ER (Arani et al. 2022), I then added two known ingredients, a random shift of each replayed memory and a class-balanced buffer, chosen on held-out validation data only. On Seq-MNIST in the Class-IL setting this raises accuracy from 88.23% to 91.13% with 200 stored examples (+2.90 points, p = 7e-08), from 91.91% to 94.42% with 500, and from 95.66% to 96.26% with 5,120; on Rotated MNIST it adds +0.72, +0.35 and +0.41 points. On Permuted MNIST validation rejected both ingredients and the method is unchanged. A control that adds the same ingredients to DER++ recovers most of the Seq-MNIST gain, so the gain comes mainly from the ingredients, which are known. I report two further rounds of ideas that did not help. Finally, I added two parts of my own design for a digital being's memory, a short sleep that replays only memory after each task and a memory that keeps the most varied examples of each class, again chosen on validation only. With 5,120 stored examples they beat the improved method by +0.42 points on Seq-MNIST (p = 2.2e-05) and by +0.21 points on Rotated MNIST (p = 0.00093); with smaller memories they tie it or were not chosen. All results are small-scale (a 784-100-100-10 network on CPU); the CIFAR benchmarks, where the published gap to joint training is far larger, are left for future work. Code and every per-seed result are in the accompanying repository.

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
| ER | 79.63 [80.43] | 85.65 [86.12] | 93.51 [93.40] | 72.27 [72.37] | 80.30 [80.60] | 89.90 [89.90] | 84.34 [85.01] | 88.50 [88.91] | 93.71 [93.45] |
| DER | 85.08 [84.55] | 90.78 [90.54] | 94.37 [94.90] | 81.67 [81.74] | 87.42 [87.29] | 91.61 [91.66] | 90.42 [90.04] | 93.01 [92.24] | 94.23 [94.14] |
| DER++ | 85.69 [85.61] | 91.29 [91.00] | 94.64 [95.30] | 83.74 [83.58] | 88.00 [88.21] | 92.26 [92.26] | 90.46 [90.43] | 93.15 [92.77] | 94.72 [94.65] |
| ER-ACE | 83.57 | 89.42 | 93.24 | 69.12 | 78.74 | 89.33 | 84.42 | 88.74 | 94.16 |
| SER | 86.56 | 90.21 | 93.77 | 79.49 [82.76] | 85.26 [88.58] | 91.55 | 90.33 [91.78] | 92.99 [92.14] | 94.70 |
| CLS-ER | 88.23 [89.54] | 91.91 [92.05] | 95.66 [95.73] | 83.40 [84.63] | 87.76 [88.30] | 91.92 [92.03] | 92.65 [92.26] | 93.50 [94.06] | 94.69 [94.25] |

Bounds: fine-tuning 19.68 / 40.54 / 69.40; one-pass joint training 95.38 / 94.39 / 95.93 (published 95.57 / 94.33 / 95.76).

44 of 46 reruns match. The two that do not are SER on Permuted MNIST (79.49 and 85.26 against 82.76 and 88.58), most likely because SER's learning rate is not published. CLS-ER is the strongest method overall, as its paper reports; DER++ is level with it on Permuted MNIST.

### 5.2 Stage 2: augmented memories on top of CLS-ER

| Benchmark | Buffer | My method | CLS-ER (rerun) | Difference [95% CI] | p |
|---|---|---|---|---|---|
| Seq-MNIST | 200 | **91.13** (0.43) | 88.23 (0.75) | +2.90 [+2.49 to +3.32] | 7e-08 |
| Seq-MNIST | 500 | **94.42** (0.36) | 91.91 (0.36) | +2.51 [+2.06 to +2.96] | 5e-07 |
| Seq-MNIST | 5,120 | **96.26** (0.15) | 95.66 (0.16) | +0.59 [+0.46 to +0.73] | 3e-06 |
| Rotated MNIST | 200 | **93.37** (0.60) | 92.65 (0.86) | +0.72 [+0.34 to +1.10] | 0.002 |
| Rotated MNIST | 500 | **93.85** (0.47) | 93.50 (0.56) | +0.35 [+0.18 to +0.52] | 0.001 |
| Rotated MNIST | 5,120 | **95.11** (0.30) | 94.69 (0.31) | +0.41 [+0.33 to +0.50] | 1e-06 |

On Seq-MNIST and Rotated MNIST, validation chose a one-pixel shift at every buffer size, and the class-balanced buffer only for Seq-MNIST with 200 examples. On Permuted MNIST both ingredients hurt on validation (a one-pixel shift: 80.74 against 83.19 with 200 examples; the balanced buffer: 56.10), as expected: shifting scrambled pixels destroys the pattern, and balancing classes in Domain-IL pushes out old tasks. CLS-ER is therefore left unchanged there.

With 5,120 stored examples, my method (96.26%) exceeds one-pass joint training without augmentation (95.38%); that bound is not a ceiling once memories are augmented.

### 5.3 Where the gain comes from: a control

DER++ with the same additions:

| Benchmark | Buffer | DER++ + additions | My method minus it | p |
|---|---|---|---|---|
| Seq-MNIST | 200 | 91.54 | -0.40 | 0.2 |
| Seq-MNIST | 500 | 93.84 | +0.57 | 0.015 |
| Seq-MNIST | 5,120 | 95.63 | +0.62 | 0.029 |
| Rotated MNIST | 200 | 91.08 | +2.29 | 4.7e-06 |
| Rotated MNIST | 500 | 93.04 | +0.81 | 3.4e-05 |
| Rotated MNIST | 5,120 | 94.97 | +0.14 | 0.1 |

On Seq-MNIST most of the gain over CLS-ER is the additions themselves: with 200 examples DER++ with the same additions ties my method. CLS-ER underneath adds about half a point with larger buffers, and more on Rotated MNIST with small buffers.

### 5.4 What did not help

On Seq-MNIST with 200 examples (validation): plain CLS-ER scored 87.78; adding ER-ACE's asymmetric loss gave 86.47; adding DER's stored logits (weight 0.2) gave 87.58; adding forward consistency to the stable model (weight 0.1) gave 87.78. Correcting recency bias after training: plain 87.80, best correction 87.79. None helped. The stable model of CLS-ER already shows little recency bias on this benchmark, so there was little to correct.

### 5.5 Stage 3: sleep and varied memory

Hadiya, the digital being this research is for, was designed with two habits of memory, first tested on their own in `benchmarks/b01_continual/`. I added both on top of the stage-2 method. **Sleep:** after each task, a number of steps (0, 100 or 400) that replay only the buffer, with the same CLS-ER loss and the same slow-copy updates. **Varied memory:** at the end of each task, every buffer slot filled during that task is re-filled with the most varied examples of the same class from that task (greedy farthest-point selection in the stable model's features, from up to 1,000 candidates), keeping each class's number of slots. Both use the task boundary, which the stage-2 method does not. The six combinations were scored on the same validation seeds as stage 2; ties went to the simpler setting. With neither, the code reproduces the stage-2 runs exactly, so the test comparison is paired run for run.

| Benchmark | Buffer | Chosen | Stage 3 | Stage 2 | CLS-ER | Stage 3 minus stage 2 |
|---|---|---|---|---|---|---|
| Seq-MNIST | 200 | neither | 91.13 | 91.13 | 88.23 | +0.00 |
| Seq-MNIST | 500 | sleep 400 + varied memory | 94.05 | 94.42 | 91.91 | -0.37 [-0.95, +0.21], p = 0.18 |
| Seq-MNIST | 5,120 | sleep 400 | **96.68** | 96.26 | 95.66 | **+0.42** [+0.30, +0.54], p = 2.2e-05 |
| Rotated MNIST | 200 | neither | 93.37 | 93.37 | 92.65 | +0.00 |
| Rotated MNIST | 500 | sleep 100 | 93.84 | 93.85 | 93.50 | -0.01 [-0.13, +0.11], p = 0.83 |
| Rotated MNIST | 5,120 | varied memory | **95.32** | 95.11 | 94.69 | **+0.21** [+0.11, +0.31], p = 0.00093 |
| Permuted MNIST | 200 | neither | 83.40 | 83.40 | 83.40 | +0.00 |
| Permuted MNIST | 500 | sleep 100 | 87.76 | 87.76 | 87.76 | +0.00 [-0.34, +0.35], p = 0.98 |
| Permuted MNIST | 5,120 | neither | 91.92 | 91.92 | 91.92 | +0.00 |

*Table: stage 3 on the test sets, mean final accuracy (%) over seeds 0 to 9. Where neither part was chosen, stage 3 is the stage-2 method and the difference is zero by construction. On Permuted MNIST the stage-2 method is CLS-ER itself.*

Both parts help only with the largest memory. With few slots per class, the most varied examples are the unusual ones, and validation found the varied memory hurt badly there and on every Permuted MNIST setting. The gains are small but significant, and they are the first part of this work that is my own design rather than a published ingredient.

### 5.6 At CIFAR-10 scale

I repeated the comparison on Seq-CIFAR-10 (ResNet-18, class-incremental, 5 tasks, 10 epochs per task instead of the published 50, with CLS-ER's slow-copy rates scaled to keep the published number of updates; GPU runs on a free Kaggle T4). Here the order changes. CLS-ER scores 61.45% (buffer 200) and 68.11% (500) over 5 seeds; my stage-2 method with the class-balanced buffer scores 41.95% and 51.54% (-19.50 and -16.57 points, paired p = 9e-05 and 0.0007). Balancing holds the newest classes out of the stable model, so the last task is barely learned. Hadiya's sleep (400 steps after each task, fixed from the MNIST work) on top of the stage-2 method recovers much of the loss: over seeds 0 to 2 it scores 53.72% and 65.72%, +11.59 and +13.30 points against the stage-2 method (p = 0.02 and 0.09), but still -7.61 and -2.93 points against CLS-ER (p = 0.02 and 0.23). At this scale the ranking is CLS-ER first, sleep second, my stage-2 method last. Sleep on top of CLS-ER itself is the next test. Raw results: `release/gpu/results/gpu04c_forgetting_cifar10_fixed/` and `release/gpu/results/gpu04b_forgetting_cifar10_hadiya_fixed/`.

## 6 Limitations

- **Scale.** Every result in sections 5.1 to 5.5 uses MNIST variants and a two-layer network on a 4-core CPU; section 5.6 is one CIFAR-10 check at a fifth of the published training, with 3 to 5 seeds. On Seq-CIFAR-10 and Seq-CIFAR-100 trained from scratch, the published gap to joint training is 17 to 37 points (Arani et al. 2022; Zhuo et al. 2023), and replay augmentation is already standard there, so the gain I report may shrink or vanish. I could not test it: CIFAR's download site is blocked from my machine and I had no GPU.
- **Novelty.** Both stage-2 ingredients are published; my contribution there is the measurement. The stage-3 additions are my own design, but sleep-like replay phases and diverse buffer selection both have relatives in the literature, and their gains are small and appear only at the largest buffer.
- **Single protocol.** One pass per task with the published batch sizes; multi-epoch or online variants were not studied.
- **SER.** My SER is 3.3 points below its paper on Permuted MNIST, probably because its learning rate is unpublished; I report it as found.

## 7 Conclusion

At the standard protocol, the leading rehearsal methods reproduce: 44 of 46 published numbers were matched with an independent PyTorch rebuild, once the initialisation of the original code was used. On top of the strongest of them, CLS-ER, replaying each memory with a one-pixel random shift, and on Seq-MNIST with 200 examples also balancing the buffer across classes, raises accuracy by +2.90 points with 200 stored examples, and passes one-pass joint training with 5,120. The ingredients are known and cheap. My own additions, sleep and a varied memory, add +0.42 and +0.21 points more with 5,120 stored examples, at the cost of using the task boundary. The open question is whether they still help where forgetting is hardest, on CIFAR from scratch.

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
