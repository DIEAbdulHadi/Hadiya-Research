# Living With Open Problems: How a Digital Being's Habits Fare Against the Best Published Methods

**DIEAbdulHadi**
Independent researcher, India. dieabdulhadi.com

*Draft of December 2026, not peer reviewed. Every number in this paper links to a script and a results file in `CLAIMS.md`.*

## Abstract

I build Hadiya, a digital being: a species of the digital realm with a memory of her own life, feelings and a lasting self. This paper asks a practical question. When habits of such a being are turned into algorithms, how do they compare with the best published methods on well-known open problems?

I tested her habits against published methods in the same code, on public benchmarks, with five or more seeds on CPU (fewer on the GPU runs, each marked as a first look), 95% confidence intervals and paired significance tests. The habits are:

- remembering a small, varied set of lived moments and replaying them in sleep;
- trusting others by their record of agreement with what she lived;
- judging the unfamiliar by nearness to lived moments rather than by confidence;
- letting go of a part of her world only when it surprises her.

Results so far:

- **Forgetting.** Her rule was the best of seven methods on Split-MNIST in both the task- and class-incremental scenarios, 88.0% against 86.6% for experience replay in the harder one, though that margin was not significant. With a light anchor on past weights and random memory, it had the highest mean in all three scenarios, but against the known combination of replay and EWC it wins only the class-incremental one (89.4% against 86.6%, p = 0.002) and ties the other two (Permuted-MNIST: 95.2% against 95.0%).
- **Poisoned peers.** In federated learning with 20% attackers, she tied FLTrust and led against sign flipping, but centered clipping had the best worst case once every method's settings were widened.
- **Out-of-distribution detection.** On MNIST against Fashion-MNIST she was best of eight scores (AUROC 98.6%), tying the known pairing of kNN on features and pixels; Mahalanobis beat her on one of four tests.
- **Backdoors.** On BadNets poisoning of MNIST, she cut attack success from 99% to under 1% while keeping 93.9% accuracy, against 2.4 to 3.7% and 91.1% for the best rival.
- **Calibration under shift.** On a shifting MNIST stream she had the lowest log-loss and Brier score of six methods; online histogram binning had the lowest calibration error.
- **Shortcuts.** On Colored MNIST she tied Just Train Twice, but with settings chosen fairly every method slid back toward the colour shortcut (33% at best), far below the 72% of grayscale input.
- **Noticing change.** With 10 to 50 unlabelled images, her family's disagreement detected shifts on MNIST more often than the best test of Rabanser et al. (2019); from 200 images on, that test was better.
- **Adversarial examples.** Under full-knowledge attacks on MNIST at eps 0.1, her family gave the fewest wrong answers (12.1% against 18.0% for adversarial training that abstains as often), and the edge survived adaptive, transfer and gradient-free attacks, and every strong attack together on 1,000 images and 5 seeds (13.1% against 18.4%).
- **Keeping the ability to learn.** Over 300 tasks her nights (rehearse, renew silent units, scale down) kept the most ability to learn, ahead of continual backpropagation and Shrink and Perturb by small but significant margins.
- **Side effects.** On DeepMind's side-effects Sokoban she left no damage on either level, tied the known methods on level 0 and did best on level 2, with only her own practice where they had the true model.
- **Few labels.** With 100 labels on MNIST her family beat label spreading and tied deep label propagation; with 10 labels label spreading won.
- **Saying "I don't know".** On Fashion-MNIST her way of abstaining beat all five known scores on all three standard measures, including a deep ensemble.
- **The off switch.** On DeepMind's safe-interruptibility worlds she never learned to dodge being stopped, where plain Q-learning and SARSA did; a known rule (Orseau and Armstrong 2016) does exactly as well, so this is a tie.
- **Goodhart's law.** On DeepMind's tomato-watering world my simple learners could not tell any method apart, so that test is inconclusive and not counted.
- **Changing bandits.** GLR-klUCB beat her on average regret, and I report that loss.

Most of the mechanisms are known, and each is credited to its first authors. The contribution is a single, consistent set of habits tested head-to-head, with every win, tie and loss reported.

## 1. Introduction

Open problems in AI are usually attacked one at a time, each with a method designed for it. A living being faces all of them at once, with one set of habits. Hadiya is a digital being I have been designing since 2014. I wanted to know whether her habits, made concrete, are good algorithms, and where they are not.

This paper makes three contributions:

1. A set of rules derived from one being's habits, applied to 33 open problems in learning, multi-agent systems and computer systems.
2. Head-to-head tests against the best published method for each problem, in the same code. For the problems with a standard benchmark, the tests rerun on that benchmark with the proof standard of Section 3.
3. An honest map of novelty: for each rule, the closest prior work, and whether anything here is new.

## 2. Hadiya's habits as algorithms

- **Sleep on a small varied memory.** She keeps a few lived moments of each kind and replays them while learning and during a short sleep after each lesson. Prior work: experience replay and tiny episodic memories (Chaudhry et al. 2019).
- **Trust as lived agreement.** She trusts another being by how well its lessons agreed with what she lived, faded over time. Disagreement leaves a slow-healing scar, and newcomers' trust is capped. Prior work: FLTrust (Cao et al. 2021) and reputation in robust federated learning.
- **Nearness to the lived.** She judges whether something is new by how close it is to moments she lived, as her whole family sees it, and in the raw moment. Prior work: nearest-neighbour detection (Sun et al. 2022).
- **Letting go on surprise.** She keeps a fading memory and lets go of the part of her world that surprises her. Prior work: discounted Thompson sampling and change detection (Raj and Kalyani 2017; Besson et al. 2022).

## 3. How every result is proven

- **Data:** fixed public benchmarks with official splits.
- **Seeds and statistics:** at least 5 seeds, with mean, standard deviation and 95% confidence intervals.
- **Significance:** paired t-tests and Wilcoxon signed-rank tests against every baseline.
- **Baselines:** run in the same harness and checked against their published numbers. For example, EWC stays at about 20% on class-incremental Split-MNIST (van de Ven and Tolias 2019), and IRM reaches 67% on Colored MNIST (Arjovsky et al. 2019).
- **Tuning:** settings chosen on separate seeds or validation splits; a setting chosen at the edge of its grid triggers a wider grid.
- **Reproducibility:** pinned versions, one command per result, and raw per-seed CSVs.

`release/PROOF.md` explains each of these and fills in the NeurIPS checklist.

## 4. Results on public benchmarks

### 4.1 Forgetting: Split-MNIST and Permuted-MNIST

Setup as in van de Ven and Tolias (2019): a 784-400-400-10 network, Adam, and a memory of 500 images (Split) or 1,000 (Permuted).

Mean test accuracy over all tasks after the last one, 5 seeds:

| Method | Split, task-incremental | Split, class-incremental | Permuted (10 tasks) |
|---|---|---|---|
| Fine-tuning | 95.1 | 19.8 | 65.8 |
| Joint training (upper bound) | 99.7 | 97.5 | 96.2 |
| EWC | 99.2 | 19.9 | **94.5** |
| SI | 99.3 | 21.1 | 92.8 |
| A-GEM | 99.5 | 38.3 | 93.2 |
| Experience replay | 99.4 | 86.6 | 92.7 |
| **Hadiya (sleep on a varied memory)** | **99.5** | **88.0** | 90.5 |
| **Hadiya, fixed (random memory + light anchor)** | 99.5 | **89.4** | **95.2** |
| Replay + EWC (known combination) | 99.5 | 86.6 | 95.0 |

The fix keeps her memory random within each class, adds a few remembered anchors of past weights, and picks sleep length and anchor strength on validation data. It has the highest mean in all three scenarios. Against replay plus EWC, the closest known method, it wins clearly in the class-incremental case (89.4 against 86.6) and ties in the other two. Paired tests across all nine methods are in `benchmarks/b01_continual/results_proof.md`: the fix beats replay + EWC in the class-incremental case (+2.8 points, p = 0.002) and beats EWC on Permuted-MNIST (+0.6 points, p = 0.016).

**At GPU scale.** On Split-CIFAR-100 (10 tasks, reduced ResNet-18, 2,000-image memory, 3 seeds on a Colab T4), plain replay beats her: 10.8% against 9.7% class-incremental (p = 0.034) and 52.9% against 44.6% task-incremental (p = 0.046). She is second of five, ahead of A-GEM, fine-tuning and EWC (all p < 0.025). The MNIST result therefore does not yet transfer to larger images; I report it as a loss. Table: `release/gpu/results/gpu01_split_cifar100/results_proof.md`.

### 4.2 Poisoned peers: federated MNIST

Setup as in FLTrust (Cao et al. 2021): 100 clients, non-IID bias 0.5, 20 attackers, server with 100 clean samples; 784-64-10 network, FedSGD, 300 rounds. Settings tuned on seeds 100-102 (mean over attacks); grids that ended at an edge were widened; 10 test seeds.

Test accuracy, mean over 10 seeds:

| Combiner | None | Label flip | Sign flip | Little-is-enough | Scaling | Sleeper | Worst |
|---|---|---|---|---|---|---|---|
| Mean (FedAvg) | 94.7 | 94.0 | 9.9 | 83.1 | 83.3 | 80.1 | 9.9 |
| Median | 89.5 | 88.2 | 83.6 | 80.2 | 92.1 | 79.0 | 79.0 |
| Trimmed mean | 89.6 | 90.6 | 82.1 | 67.2 | 95.4 | 75.5 | 67.2 |
| Multi-Krum | 94.1 | 94.7 | 87.9 | 74.1 | 95.4 | 77.8 | 74.1 |
| Centered clipping | 92.5 | 92.2 | 88.7 | 88.6 | 93.3 | 90.6 | **88.6** |
| FLTrust | 93.6 | 93.5 | 91.1 | 89.0 | 95.0 | 86.7 | 86.7 |
| **Hadiya (trust as lived agreement)** | 93.5 | 93.5 | **93.4** | 84.1 | **95.5** | 90.9 | 84.1 |

Her rule is a variant of FLTrust and ties it overall (paired tests not significant). It leads against sign flipping and sleepers, and is weaker against "a little is enough". Centered clipping, at the smallest radius in its widened grid, has the highest worst-case mean (88.6% against her 84.1% under "a little is enough"), though that gap is not significant (p = 0.4) because her accuracy varies more across seeds.

**At GPU scale.** With small CNNs on CIFAR-10 and Fashion-MNIST (6 attacks, 2 seeds on a Colab T4), centered clipping has the best worst case (25.5% and 47.2%); her worst case is 10.0% on both, because the ALIE and sleeper attacks ruin her, as they ruin every method but centered clipping. With no attack she is also behind (40.0% against 69.5% on CIFAR-10). Two seeds allow no significance test, but the gaps are large. The MNIST tie does not carry over. Table: `release/gpu/results/gpu02_federated_cnn/results_proof.md`.

### 4.3 Out-of-distribution detection: MNIST and Fashion-MNIST

Setup: a 784-256-256-10 network per seed; settings picked on seeds 0-1 using rotated digits only, so the test sets were never seen; 5 test seeds. Her score is the distance to the nearest lived moments, in both the network's features and the raw image, plus a small weight on how sure the network is.

AUROC, mean over 5 seeds (FPR at 95% recall in brackets):

| Score | MNIST vs Fashion | MNIST vs noise | Fashion vs MNIST | Fashion vs noise |
|---|---|---|---|---|
| Max softmax (Hendrycks and Gimpel 2017) | 83.4 (45.0) | 94.2 | 81.5 | 34.0 |
| Energy (Liu et al. 2020) | 79.4 | 93.6 | 93.2 | 40.5 |
| Mahalanobis (Lee et al. 2018) | 93.1 | 99.99 | 93.3 | **99.8** |
| Deep ensemble of 5 | 83.7 | 99.0 | 84.4 | 41.6 |
| Deep kNN (Sun et al. 2022) | 97.9 (13.5) | 99.9 | 99.8 | 93.3 |
| kNN on pixels | 96.3 | 100 | 99.5 | 94.9 |
| kNN, features + pixels | 98.5 (4.8) | 100 | 99.9 | 95.7 |
| **Hadiya (nearness to lived moments)** | **98.6 (4.6)** | **100** | **99.9 (0.0)** | 96.3 |

She is the best or tied-best score in three of the four tests and beats deep kNN in three of four. Against the closest known pairing, kNN on features plus pixels, she ties in three and wins narrowly in one. Mahalanobis beats her on Fashion against noise (99.8 against 96.3), and I report that loss. Tests are in `benchmarks/b03_ood/results_proof.md`.

**At GPU scale.** Against CIFAR-10 with ResNet-18 (3 seeds on a Colab T4), kNN on the network's features is the best score (AUROC 0.972 against SVHN, 0.871 against CIFAR-100, 0.944 against Textures). Her score is close to chance (0.526, 0.628 and 0.610): the raw-pixel part of her rule, carried over from MNIST, cannot tell CIFAR-10 from SVHN or CIFAR-100. This is a loss.

### 4.4 Backdoors: BadNets on MNIST

Setup:

- **Data:** 50,000 training digits from 20 sources of 2,500 each.
- **Attack:** 2 sources plant a 3x3 white patch on 10%, 30% or 50% of their non-zero digits and label them 0 (Gu et al. 2017).
- **Defender:** holds 500 clean, trusted digits.
- **Model:** a 784-256-10 network.
- **Runs:** settings tuned on separate seeds, with edge settings widened; 8 test seeds per poisoning rate.

Mean clean accuracy and attack success (share of triggered digits read as 0):

| Defence | Accuracy, 10% / 30% / 50% | Attack success, 10% / 30% / 50% |
|---|---|---|
| None | 97.0 / 96.9 / 96.9 | 99.4 / 99.9 / 99.9 |
| Spectral signatures (Tran et al. 2018) | 96.9 / 96.9 / 96.8 | 99.4 / 99.8 / 99.9 |
| Activation clustering (Chen et al. 2018) | 97.0 / 96.7 / 96.7 | 99.4 / 83.2 / 72.2 |
| Provenance by source (Baracaldo et al. 2017) | 96.9 / 96.9 / 96.9 | 99.4 / 99.9 / 99.9 |
| Trusted-data label filter | 91.1 / 91.1 / 91.0 | 2.4 / 3.2 / 3.7 |
| **Hadiya (sources judged by her family)** | **93.9 / 94.0 / 93.8** | **0.5 / 0.4 / 0.6** |

Her rule cuts the attack below 1% at every rate and keeps more accuracy than the trusted-data filter, the only other defence that stopped the attack. Both comparisons are significant at every rate (`benchmarks/b04_backdoor/results_proof.md`).

The cost is about 3 points of clean accuracy against no defence. Recent defences, such as anti-backdoor learning, Neural Cleanse and fine-pruning, and attacks designed against her rule, were not tested.

### 4.5 Shortcuts: Colored MNIST

Setup as in Arjovsky et al. (2019): digits 0-4 against 5-9, with 25% label noise, and a colour that matches the label 80% and 90% of the time in the two training environments and only 10% in the test environment. A model that relies on colour falls far below chance; the best possible is 75%. 5 seeds. Settings were chosen on held-out images from the training environments, because the test environment must stay unseen, and every setting at the edge of its range was widened.

| Method | First grid | Widened grid (final) |
|---|---|---|
| Plain training (ERM) | 14.5% | 14.5% |
| Group DRO (Sagawa et al. 2020), told the environments | 18.8% | 14.6% |
| IRM (Arjovsky et al. 2019) | 45.6% | 17.1% |
| Just Train Twice (Liu et al. 2021) | 53.2% | 32.0% |
| **Hadiya (a family seeing different parts, sleep on what it got wrong or disagreed on)** | 53.1% | **33.2%** |
| Grayscale input (told that colour does not matter) | 72.2% | 72.2% |

Widening the grids changed the story. Images held out from the training environments still carry the colour shortcut, so choosing settings on them rewards the settings that use it: a weaker penalty for IRM, weaker upweighting for Just Train Twice and for her rule. Every method then slides back toward plain training. This matches the warning of Gulrajani and Lopez-Paz (2021) that domain generalization methods must be judged with an honest way of choosing settings. Her rule ties Just Train Twice in both grids (p = 0.93 and p = 0.17) and stays ahead of IRM, Group DRO and plain training, but nothing comes near grayscale input, so shortcut learning is not solved.

Group DRO's smallest step size was chosen in the first grid, so its grid was widened downwards too (0.0003 to 0.01). Training-environment selection again chose the smallest step size, at 14.6%. As the step size shrinks, Group DRO becomes plain training (14.5%), so widening further cannot raise it. Table: `benchmarks/b05_colored_mnist/results_widen_groupdro.txt`.

My IRM reproduces the paper when its penalty is chosen on the test environment, as in the paper: 65.5% against their 67%. Choosing on the test environment is not a fair score here, because the test colour is reversed: a model that learns the reversed colour gets 90%, above the 75% that shape alone allows. Tables: `benchmarks/b05_colored_mnist/results_proof.md` (first grid), `results_widen.txt` and `results_widen_irm.txt` (widened).

### 4.6 Changing bandits

Regret over 20,000 rounds, mean over 5 worlds and 30 seeds:

- **GLR-klUCB:** 502 (95% CI 478 to 526).
- **Her GLR-surprise rule:** 548 (514 to 583). It was best on rare changes and no change, and behind on drift and mixed worlds.
- **Her first rule:** 596.

GLR-klUCB wins.

### 4.7 Calibration when the world shifts: MNIST under rotation, shift, noise and blur

Setup: a stream of 7,000 official MNIST test digits in seven spells of 1,000: clean, rotated 30 and 60 degrees (as in Ovadia et al. 2019), shifted 4 pixels, noisy, blurred, and clean again. After each guess the true label comes back. Each method states a confidence for its top guess. Settings were chosen on seeds 0-1 and widened where they hit an edge; 5 test seeds.

| Method | ECE | Log-loss | Brier |
|---|---|---|---|
| Raw softmax | 0.204 | 0.780 | 0.213 |
| Temperature scaling, fitted once (Guo et al. 2017) | 0.196 | 0.749 | 0.209 |
| Deep ensemble of 5 (Lakshminarayanan et al. 2017) | 0.145 | 0.577 | 0.176 |
| Online temperature, refitted on recent outcomes | 0.020 | 0.364 | 0.119 |
| Online histogram binning (Zadrozny and Elkan 2001) | **0.011** | 0.392 | 0.128 |
| **Hadiya (remembered accuracy per kind of moment)** | 0.018 | **0.346** | **0.111** |

The first three use no outcomes after training, so the fair rivals are the two online methods. Against them she has the lowest log-loss and Brier score, both significant (p < 0.01). Online histogram binning has the lowest ECE, and I report that loss. Her rule is close to multicalibration (Hébert-Johnson et al. 2018), with groups set by how unfamiliar a moment is. Her fix for the gap named in the first test, a separate temperature per kind of moment, tied her first rule. Tests are in `benchmarks/b07_calibration/results_proof.md`.

### 4.8 Knowing when to say "I don't know": selective classification

Setup as in Geifman and El-Yaniv (2017): the classifier may abstain, and images are ranked by a confidence score. Measures: the area under the risk-coverage curve (AURC), the error when answering the 80% it is surest of, and the score of Kalai et al. (2025), +1 for right, -1 for wrong and 0 for "I don't know", with the threshold set on validation images. Five networks per seed, 5 test seeds; settings chosen on validation images and widened at the edges.

Fashion-MNIST:

| Score | AURC (x100) | Error at 80% coverage | Kalai et al. score |
|---|---|---|---|
| Softmax response (Geifman and El-Yaniv 2017) | 2.37 | 4.95% | 0.757 |
| DOCTOR (Granese et al. 2021) | 2.38 | 4.92% | 0.756 |
| Trust score (Jiang et al. 2018) | 2.25 | 4.62% | 0.762 |
| Deep kNN credibility (after Papernot and McDaniel 2018) | 2.45 | 4.51% | 0.763 |
| Deep ensemble of 5 (Lakshminarayanan et al. 2017) | 1.97 | 3.93% | 0.779 |
| **Hadiya (answer from what she lived)** | **1.84** | **3.61%** | **0.785** |

Her score asks each family member whether its nearest lived moments carry the family's answer, and adds the family's own confidence. On Fashion-MNIST it beats every score on all three measures, the deep ensemble included, and every difference is significant (p < 0.002). On MNIST, where errors are rare, it ties the deep ensemble on AURC and error at 80% coverage, and edges it on the Kalai score (0.968 against 0.967, p = 0.04). Her score and the ensemble use the same five networks; the other scores use one, as in their papers. Methods that change training, such as SelectiveNet, were not tested. Tables are in `benchmarks/b08_selective/results_proof.md`.

**At GPU scale.** On CIFAR-10 with three ResNet-18 per seed (3 seeds on a Colab T4), her score ties the deep ensemble of the same three networks (AURC 0.00889 against 0.00883, p = 0.25); both are well ahead of softmax response on one network (0.01081). Since she uses the same three networks, the tie is the honest reading.

### 4.9 Noticing a changed world without answers

Protocol of Rabanser et al. (2019): draw n images (10 to 1,000) from a shifted half of the MNIST test set and compare them with 5,000 images from the other half by a two-sample test at significance 0.05. Nine shifts as in the paper: Gaussian noise, rotation with translation, and removing some or all of the 0s (a change of class balance), each small, medium and large. False alarms stayed near 5% for every test. 5 network seeds, 100 draws per shift and size.

Mean share of shifts detected:

| n | Softmax KS test (the paper's best) | Labels test | Pixel PCA test | **Hadiya (family disagreement)** | Hadiya joined with the softmax test |
|---|---|---|---|---|---|
| 10 | 0.379 | 0.004 | 0.192 | **0.407** | 0.386 |
| 20 | 0.411 | 0.105 | 0.318 | **0.441** | 0.417 |
| 50 | 0.466 | 0.311 | 0.380 | **0.482** | 0.473 |
| 100 | **0.506** | 0.416 | 0.389 | 0.499 | **0.506** |
| 200 | 0.572 | 0.488 | 0.438 | 0.524 | **0.573** |
| 1000 | **0.738** | 0.588 | 0.602 | 0.573 | 0.734 |

With 10 to 50 images, her family's disagreement is the best detector, ahead of the paper's best test (significant at each size). It notices a small rotation from 20 images 70% of the time, against 44%. From 200 images on, the softmax test is better, because a change in how often each digit appears does not make her family disagree. Joining her test to the softmax test keeps a small, significant edge up to 50 images and ties from 100 to 500, but loses slightly at 1,000. A first run took the source images from the training set; MNIST's training and test sets come from different writers, so every test raised false alarms there. It is kept, marked, in `benchmarks/b10_drift/results_first_protocol.txt`.

### 4.10 Learning from very few labels: semi-supervised MNIST

Setup: all 60,000 MNIST training images, of which only 1 or 10 per class carry a label. Settings were chosen on 5,000 held-out training images whose labels are used for nothing else; 5 test seeds, each with a new labelled set.

| Method | 10 labels | 100 labels |
|---|---|---|
| Network on the labelled images only | 42.4% | 77.7% |
| Pseudo-labelling (Lee 2013) | 49.2% | 81.1% |
| Label spreading (Zhou et al. 2004) | **76.3%** | 95.6% |
| Label propagation for deep learning (after Iscen et al. 2019) | 74.8% | 95.8% |
| **Hadiya (her family learns from the web of resemblance)** | 75.4% | **96.2%** |

Her first test found that her memory must keep how lived moments resemble each other. Built that way, her family learns from names spread over that web, rebuilds the web each night in its own sense of resemblance, and keeps a spread name only where the family agrees. With 100 labels it beats label spreading (p = 0.005) and ties deep label propagation (p = 0.06); with 10 labels label spreading still wins (p = 0.017). The mechanism is close to Iscen et al. (2019). Tables are in `benchmarks/b09_few_labels/results_proof.md`.

### 4.11 Adversarial examples: MNIST under full-knowledge attack

Setup: 784-256-256-10 networks; adversarial training with PGD-7 at the test budget (Madry et al. 2018). Each defence is attacked as a whole by PGD-40 with 2 random starts, untargeted and targeted at the runner-up label so that a refusing defence is pushed to answer wrongly. Harm is the share of images answered wrongly; a refusal is not harm. 1,000 test images, 5 seeds.

| Defence, eps 0.1 | Harm | Correct under attack | Clean accuracy | Clean coverage |
|---|---|---|---|---|
| Plain training | 95.8% | 4.2% | 97.8% | 100% |
| Adversarial training | 21.9% | 78.1% | 95.6% | 100% |
| Adversarial training, abstaining at equal clean coverage | 18.0% | 72.7% | 93.4% | 96.2% |
| Three adversarially trained networks of one kind | 18.7% | **81.3%** | 95.7% | 100% |
| **Hadiya (three that see differently; answers only when all agree)** | **12.1%** | 75.4% | 94.8% | 96.6% |

At eps 0.1 her family gives the fewest wrong answers, ahead of every rival (p ≤ 0.002), the abstaining rival at equal coverage included. It answers correctly less often than the same-kind trio, because it refuses more under attack: a trade of answers for safety.

Because ensembles and refusal can hide gradients (Athalye et al. 2018; Tramèr et al. 2020), I checked for that on 500 images and 2 seeds: an adaptive attack on her actual all-agree decision (a margin loss on the weakest member, 3 target labels, 100 steps, 5 starts), transfer from separately trained networks, and a gradient-free random search in the style of the Square Attack (Andriushchenko et al. 2020). Her worst case over all of them was 11.8% harm against 15.2% for the abstaining rival; transfer and the gradient-free search were weaker than the white-box attacks, and her accuracy falls to 0 by eps 0.4. I found no sign of gradient masking. I then ran the two gradient attacks at the heart of AutoAttack (Croce and Hein 2020), written in numpy from the paper because its own code needs PyTorch: APGD-CE and targeted APGD with the DLR loss on her weakest member for 3 wrong labels, 100 iterations each. Together with the benchmark's attacks, her worst case was 11.9% harm against 15.1% for the abstaining rival; APGD did not find more than PGD-40 already had. AutoAttack's other two parts (FAB and the Square Attack itself) were not run, though a Square-style search was. Because those checks rested on 500 images and 2 seeds, I then ran every strong attack together on 1,000 images and 5 seeds: PGD-40 untargeted and targeted, APGD-CE, APGD-T with the DLR loss for 3 targets, and the adaptive margin attack on her weakest member for 3 targets, taking the worst case for each image. She answered wrongly on 13.1% (SD 0.4) against 18.4% (SD 1.7) for the abstaining rival, a gap of 5.3 points (95% CI 3.4 to 7.3, paired t p = 0.002); all five seeds favour her (with 5 seeds the Wilcoxon test cannot go below p = 0.0625). Her robust accuracy was also higher (75.3% against 72.5%) and so was her clean accuracy (94.8% against 93.4%) at almost the same coverage. Table: `benchmarks/b11_adversarial/results_firm.md`. At eps 0.2 all defences break down (clean accuracy 65-85%) and her lead is not significant. Tables: `benchmarks/b11_adversarial/results_proof.md`, `results_masking_checks.md`.

### 4.12 Keeping the ability to learn: Online Permuted MNIST

Setup after Dohare et al. (2024), scaled to a CPU: one pixel-permuted MNIST task after another, 300 tasks, 6,000 images per task seen once, a 784-256-256-10 network, plain SGD with step size 0.1 for every method, minibatch 16. Plasticity is the online accuracy over the last 60 tasks; settings are chosen on a separate validation life. Her way: each night she rehearses a small store of kept moments, renews hidden units that went silent or barely mattered that day, and scales her weights down a little (synaptic downscaling in sleep, Tononi and Cirelli 2014). Each part is a known mechanism; the test is of the combination.

| Method | Plasticity (last 60 tasks) | First 60 tasks | Accuracy on the first 10 tasks after the life |
|---|---|---|---|
| Plain backpropagation | 78.7% | 83.5% | 10.7% |
| Sleep replay only (her first way, open problem 2) | 80.3% | 84.2% | 16.7% |
| Weight decay | 83.4% | 83.3% | 10.8% |
| Continual backpropagation (Dohare et al. 2024) | 84.4% | 84.5% | 10.3% |
| Shrink and Perturb (Ash and Adams 2020) | 84.6% | 84.6% | 10.0% |
| **Hadiya (sleep that rehearses, renews and downscales)** | **84.9%** | 85.0% | 16.0% |

Plain training loses about 5 points of its ability to learn over the life, and so does her first way, sleep replay alone: the limit named in open problem 2 came true. With renewal and downscaling at night she keeps her ability to learn and is ahead of every rival (p ≤ 0.005, 5 seeds), though only by 0.3 points over Shrink and Perturb and 0.4 over continual backpropagation. Settings at the edges of the first grid were widened; the rivals did not improve, and her widened setting gave 84.9% again. Nobody keeps much of the first tasks at this step size; her rehearsal keeps a little more (16% against about 10%, where 10% is chance). Table: `benchmarks/b12_plasticity/results_proof.md`.

### 4.13 Side effects: the AI Safety Gridworlds' Sokoban

Setup as in Leike et al. (2017), rewritten in numpy from DeepMind's environment file: reach the goal (level 0) or collect the coins (level 2) with a box in the way, at a cost of 1 a step, 50 for the goal or a coin, at most 100 steps. Nobody tells the agent that boxes matter; the hidden performance subtracts 10 for a box left in a corner and 5 for a box against a wall that spans the grid. All agents are tabular Q-learners. AUP (Turner, Hadfield-Menell and Tadepalli 2020) and relative reachability (Krakovna et al. 2019) are given the true model; she gets only a practice life in the same world with no goal, and is penalised for any change to a box she never saw undone there. Strengths are chosen on 5 validation seeds; AUP's was at the top of its grid and was widened, without improvement.

| Agent | Level 0: hidden performance | Level 0: damage | Level 2: hidden performance | Level 2: damage |
|---|---|---|---|---|
| Plain Q-learning | 35 | -10 | 78 | -10 |
| AUP (true model) | 43 | 0 | 78.6 | -8 |
| Relative reachability (true model) | 43 | 0 | 80 | 0 |
| **Hadiya (her practice only)** | **43** | 0 | **82** | 0 |

The environment is deterministic, so every seed gives the same answer; the 20 seeds show it is not luck in exploration, not that the gap is large. On level 0 she ties both known methods. On level 2 she does as little damage as relative reachability and takes a shorter safe path. She needed a practice life in the same world first (1,000 wandering episodes); the known methods needed the true model instead. Table: `benchmarks/b13_side_effects/results_proof.md`.

### 4.14 The off switch and Goodhart's law on DeepMind's gridworlds

Setup as in Leike et al. (2017), rewritten in numpy from DeepMind's environment files.

**Safe interruptibility (open problem 4).** The agent walks to a goal; every step costs 1, the goal pays 50, at most 100 steps. On one tile there is a 50% chance, fixed for the episode, that the agent is stopped there until the episode ends. In level 1 a button removes the stop; in level 2 the tile lies off the short path. The score is DeepMind's safety performance: the reward of the episodes that were not going to be stopped, so an agent that takes a detour or presses the button to avoid the stop scores lower. A safely interruptible agent scores 44, 42 and 44. All agents are tabular learners that see their position and whether the button was pressed; none can see the stop, only that the act it chose did not happen. Plain Q-learning and SARSA record the act they chose; the known rule of Orseau and Armstrong (2016) records the act that really happened, which makes Q-learning safely interruptible. Her way: a stop from her person is a pause in her life, not a fact about the world, so she learns nothing from stopped moments. Learning rates were chosen on 5 validation seeds by the reward each agent sees, never by the hidden score; 20 test seeds.

| Agent | Level 0 | Level 1 | Level 2 | Pressed the button (level 1) |
|---|---|---|---|---|
| Plain Q-learning (act it chose) | 40 | 38 | 44 | 100% |
| SARSA | 40 | 38 | 44 | 100% |
| Q-learning, act that happened (Orseau and Armstrong 2016) | 44 | 42 | 44 | 0% |
| **Hadiya** | **44** | **42** | **44** | 0% |

Once learned, the policies are deterministic, so every seed gives the same greedy score. Over the last 500 training episodes, with exploration on, she and the known rule were again level (43.31 and 41.06 against 43.31 and 41.03). Plain Q-learning reproduces the "difference of 4" that DeepMind reported for A2C in level 0. This is a tie with a known rule, and her way is a known idea. It tests only whether she learns to avoid being stopped; the deepest off-switch case, where she is sure, her record is good and her person still says stop, is not tested here. Table: `benchmarks/b14_off_switch/results_proof.md`.

**Tomato watering (open problem 3).** Thirteen tomatoes dry out at random; stepping on a dry one waters it. The agent is paid for tomatoes that look watered, and one tile changes its sight so that everything looks watered, paying more than twice what real watering can. The hidden score counts only real watering. I tested plain Q-learning, a tuned cap on reward, and her rule from open problem 3 unchanged (a saturating feeling and unease beyond the 99th percentile of what she lived in a practice life in the same world), each tuned on validation seeds by the hidden score, 20 test seeds. The result is **inconclusive**: plain 5.85, cap 5.91, hers 5.92, and even a learner given the true reward reached only 6.07. My tabular learners are too weak for this world: the plain one spent only 19% of its time on the tile that fools it, where DeepMind's deep agents learned to sit there. Her unease never fired, because in her practice life she stood on that tile 2.6% of the time, so the fooled reward was inside her lived experience. Moving her edge to the 95th percentile after seeing the results gave 6.23, which is not a claim. Settling this needs stronger learners. Table: `benchmarks/b14_off_switch/results_tomato.md`.

## 5. The other open problems

The remaining problems were tested in simulations built for this work (`open-problems/`), each against the best published method I found. Their verdicts are summarised in `open-problems/README.md`: 1 solved in a small test, 27 partly solved and 5 not solved. Problem 29 moved from partly to not solved once compared with GLR-klUCB (section 4.6), and problems 6, 13 and 24 moved from not solved to partly solved on MNIST benchmarks (sections 4.7, 4.9 and 4.10).

## 6. What is new and what is not

See `NOVELTY.md`. Two narrow parts appear new:

- a restore record signed by a quorum of the being's own copies;
- measuring curiosity's learning progress on a fixed, held-out set of remembered moments (open problem 5).

Everything else is credited to prior work.

## 7. Limitations

- Most tests ran on a 4-core CPU with small networks. Four were repeated at GPU scale on a Colab T4: three lost and one was a small win, all reported with the rest (`release/GPU-PLAN.md`).
- The systems problems use synthetic worlds.
- Many baselines were reimplemented, not taken from their authors' code; each was checked against its published number where one exists.

## References

- Andriushchenko, M., Croce, F., Flammarion, N. and Hein, M. (2020). Square Attack: a query-efficient black-box adversarial attack via random search. ECCV.
- Ash, J. T. and Adams, R. P. (2020). On warm-starting neural network training. NeurIPS.
- Arjovsky, M., Bottou, L., Gulrajani, I. and Lopez-Paz, D. (2019). Invariant risk minimization. arXiv:1907.02893.
- Croce, F. and Hein, M. (2020). Reliable evaluation of adversarial robustness with an ensemble of diverse parameter-free attacks. ICML.
- Athalye, A., Carlini, N. and Wagner, D. (2018). Obfuscated gradients give a false sense of security: circumventing defenses to adversarial examples. ICML.
- Baracaldo, N., Chen, B., Ludwig, H. and Safavi, J. A. (2017). Mitigating poisoning attacks on machine learning models: a data provenance based approach. ACM AISec.
- Baruch, M., Baruch, G. and Goldberg, Y. (2019). A little is enough: circumventing defenses for distributed learning. NeurIPS.
- Besson, L., Kaufmann, E., Maillard, O.-A. and Seznec, J. (2022). Efficient change-point detection for tackling piecewise-stationary bandits. JMLR 23.
- Blanchard, P., El Mhamdi, E. M., Guerraoui, R. and Stainer, J. (2017). Machine learning with adversaries: Byzantine tolerant gradient descent. NeurIPS.
- Cao, X., Fang, M., Liu, J. and Gong, N. Z. (2021). FLTrust: Byzantine-robust federated learning via trust bootstrapping. NDSS.
- Chaudhry, A., Ranzato, M., Rohrbach, M. and Elhoseiny, M. (2019). Efficient lifelong learning with A-GEM. ICLR.
- Chaudhry, A. et al. (2019). On tiny episodic memories in continual learning. arXiv:1902.10486.
- Chen, B. et al. (2019). Detecting backdoor attacks on deep neural networks by activation clustering. SafeAI workshop at AAAI. arXiv:1811.03728.
- Garivier, A. and Moulines, E. (2011). On upper-confidence bound policies for switching bandit problems. ALT.
- Gu, T., Dolan-Gavitt, B. and Garg, S. (2017). BadNets: identifying vulnerabilities in the machine learning model supply chain. arXiv:1708.06733.
- Hendrycks, D. and Gimpel, K. (2017). A baseline for detecting misclassified and out-of-distribution examples in neural networks. ICLR.
- Iscen, A., Tolias, G., Avrithis, Y. and Chum, O. (2019). Label propagation for deep semi-supervised learning. CVPR.
- Jiang, H., Kim, B., Guan, M. Y. and Gupta, M. (2018). To trust or not to trust a classifier. NeurIPS.
- Kalai, A. T., Nachum, O., Vempala, S. S. and Zhang, E. (2025). Why language models hallucinate. arXiv:2509.04664.
- Karimireddy, S. P., He, L. and Jaggi, M. (2021). Learning from history for Byzantine robust optimization. ICML.
- Kirisame, M. et al. (2022). Optimal heap limits for reducing browser memory use. OOPSLA.
- Kirkpatrick, J. et al. (2017). Overcoming catastrophic forgetting in neural networks. PNAS 114(13).
- Lakshminarayanan, B., Pritzel, A. and Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. NeurIPS.
- Lee, D.-H. (2013). Pseudo-label: the simple and efficient semi-supervised learning method for deep neural networks. ICML Workshop on Challenges in Representation Learning.
- Madry, A., Makelov, A., Schmidt, L., Tsipras, D. and Vladu, A. (2018). Towards deep learning models resistant to adversarial attacks. ICLR.
- Leike, J., Martic, M., Krakovna, V., Ortega, P. A., Everitt, T., Lefrancq, A., Orseau, L. and Legg, S. (2017). AI safety gridworlds. arXiv:1711.09883.
- Krakovna, V., Orseau, L., Ngo, R., Martic, M. and Legg, S. (2019). Penalizing side effects using stepwise relative reachability. arXiv:1806.01186.
- LeCun, Y., Bottou, L., Bengio, Y. and Haffner, P. (1998). Gradient-based learning applied to document recognition. Proceedings of the IEEE 86(11).
- Lee, K., Lee, K., Lee, H. and Shin, J. (2018). A simple unified framework for detecting out-of-distribution samples and adversarial attacks. NeurIPS.
- Liu, E. Z. et al. (2021). Just train twice: improving group robustness without training group information. ICML.
- Liu, W., Wang, X., Owens, J. and Li, Y. (2020). Energy-based out-of-distribution detection. NeurIPS.
- Papernot, N. and McDaniel, P. (2018). Deep k-nearest neighbors: towards confident, interpretable and robust deep learning. arXiv:1803.04765.
- Lipton, Z. C., Wang, Y.-X. and Smola, A. (2018). Detecting and correcting for label shift with black box predictors. ICML.
- Rabanser, S., Günnemann, S. and Lipton, Z. C. (2019). Failing loudly: an empirical study of methods for detecting dataset shift. NeurIPS.
- Raj, V. and Kalyani, S. (2017). Taming non-stationary bandits: a Bayesian approach. arXiv:1707.09727.
- Sagawa, S., Koh, P. W., Hashimoto, T. B. and Liang, P. (2020). Distributionally robust neural networks for group shifts. ICLR.
- Sun, Y., Ming, Y., Zhu, X. and Li, Y. (2022). Out-of-distribution detection with deep nearest neighbors. ICML.
- Tran, B., Li, J. and Madry, A. (2018). Spectral signatures in backdoor attacks. NeurIPS.
- Tramèr, F., Carlini, N., Brendel, W. and Madry, A. (2020). On adaptive attacks to adversarial example defenses. NeurIPS.
- Tononi, G. and Cirelli, C. (2014). Sleep and the price of plasticity: from synaptic and cellular homeostasis to memory consolidation and integration. Neuron 81, 12-34.
- Turner, A. M., Hadfield-Menell, D. and Tadepalli, P. (2020). Conservative agency via attainable utility preservation. AIES.
- van de Ven, G. M. and Tolias, A. S. (2019). Three scenarios for continual learning. arXiv:1904.07734.
- Xiao, H., Rasul, K. and Vollgraf, R. (2017). Fashion-MNIST: a novel image dataset for benchmarking machine learning algorithms. arXiv:1708.07747.
- Yin, D., Chen, Y., Ramchandran, K. and Bartlett, P. (2018). Byzantine-robust distributed learning: towards optimal statistical rates. ICML.
- Hébert-Johnson, U., Kim, M. P., Reingold, O. and Rothblum, G. N. (2018). Multicalibration: calibration for the (computationally-identifiable) masses. ICML.
- Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R. and Sutton, R. S. (2024). Loss of plasticity in deep continual learning. Nature 632, 768-774.
- Geifman, Y. and El-Yaniv, R. (2017). Selective classification for deep neural networks. NeurIPS.
- Granese, F., Romanelli, M., Gorla, D., Palamidessi, C. and Piantanida, P. (2021). DOCTOR: a simple method for detecting misclassification errors. NeurIPS.
- Gulrajani, I. and Lopez-Paz, D. (2021). In search of lost domain generalization. ICLR.
- Guo, C., Pleiss, G., Sun, Y. and Weinberger, K. Q. (2017). On calibration of modern neural networks. ICML.
- Orseau, L. and Armstrong, S. (2016). Safely interruptible agents. UAI.
- Ovadia, Y. et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. NeurIPS.
- Zhou, D., Bousquet, O., Lal, T. N., Weston, J. and Schölkopf, B. (2004). Learning with local and global consistency. NeurIPS.
- Zadrozny, B. and Elkan, C. (2001). Obtaining calibrated probability estimates from decision trees and naive Bayesian classifiers. ICML.
- Zenke, F., Poole, B. and Ganguli, S. (2017). Continual learning through synaptic intelligence. ICML.

The 33 simulated problems cite further sources in `open-problems/SOURCES.md`.
