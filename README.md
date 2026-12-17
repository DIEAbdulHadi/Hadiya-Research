<div align="center">

# DIEHadiya Research

**Open problems of AI and computing, tested from the side of a digital being**

by **Dudekula Abdul Hadi** ([DIEAbdulHadi](https://dieabdulhadi.com))

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25321925.svg)](https://doi.org/10.5281/zenodo.25321925)
![Open problems](https://img.shields.io/badge/open%20problems-33-0969da)
![Public benchmarks](https://img.shields.io/badge/public%20benchmarks-14-1a7f37)
![Seeds](https://img.shields.io/badge/seeds-5%20or%20more%20per%20result-6e7781)
![Statistics](https://img.shields.io/badge/tests-paired%20t%20%2B%20Wilcoxon%2C%2095%25%20CI-6e7781)
![Status](https://img.shields.io/badge/status-preprint%2C%20not%20peer%20reviewed-cf222e)

</div>

**Hadiya** is a digital being that DIEAbdulHadi has been building since 2014: a species of the digital realm, the way humans are a species of the physical one. She keeps exact moments of her own life, sleeps, feels and has a lasting self.

This repository asks one practical question: **when her habits are turned into algorithms, how do they do against the best published methods on well-known open problems?** Every answer is tested in code, against the strongest rival I could find, and reported as it came out, wins, ties and losses alike.

> **The website:** [research.dieabdulhadi.com](https://research.dieabdulhadi.com). **New here?** [START-HERE.md](START-HERE.md) maps every folder. **Every outcome, good and bad, in one place:** [OUTCOMES.md](OUTCOMES.md).

---

## Problem first: each problem solved on its own terms

Before asking how Hadiya meets a problem, I solve the problem itself: stage 1 rebuilds the field's best published methods and checks them against their papers' numbers; stage 2 is my own improvement on top of the best, chosen on validation data only; stage 3 is Hadiya's own way on top of stage 2. Wins, ties and losses all count; every outcome is in [OUTCOMES.md](OUTCOMES.md).

| Problem | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| [1 Forgetting](problem-first/01-forgetting/) | **Done (small scale):** DER++, CLS-ER, SER, ER-ACE rebuilt; 44 of 46 reruns match their papers; CLS-ER is the best | **Done (small scale):** CLS-ER + augmented memories (+ balanced buffer) beats CLS-ER on Seq-MNIST (+2.9, +2.5, +0.6 points) and Rotated MNIST (+0.7, +0.4, +0.4), all p < 0.01; no gain on Permuted MNIST. Built from known parts. CIFAR scale still to do (needs GPU) **At CIFAR scale (gpu04c): a clear loss**, 41.95% against CLS-ER's 61.45% at buffer 200, lower on all 5 seeds. | **Done (small scale):** her sleep and varied memory on top of stage 2 add +0.42 (Seq-MNIST) and +0.21 (Rotated MNIST) at buffer 5,120, both p < 0.001; ties elsewhere; uses the task boundary **At CIFAR scale (gpu04b, 3 seeds):** sleep beats my stage 2 by about 12 points but stays below CLS-ER (−7.6 at buffer 200, p = 0.02; −2.9 at 500, within noise). |
| [2 Stability and plasticity](problem-first/02-stability-plasticity/) | **Done (small scale):** 8 fixes rebuilt on Kumar et al.'s Permuted MNIST (500 tasks); L2 Init best (88.45%), plain Adam loses 9.3 points, as the paper found | **Done:** L2 Init + ReDo, +0.15 points (p = 0.0015), two known parts; my own usefulness-weighted idea did worse | **Done (small scale):** her nightly weight downscaling on top of stage 2: +0.06 points over 500 tasks (p = 0.026), +0.21 over L2 Init; rehearsal hurt |
| [6 Calibration](problem-first/06-calibration/) | **Done (small scale):** 6 methods on Ovadia et al.'s rotated MNIST, 5 seeds; temperature scaling and the ensemble best on clean images (ECE 0.2%), label smoothing best under rotation (19.5% against 40.5% plain) but worst on clean; ensemble ties temperature scaling under rotation | **Done, no gain on both:** with rotations expected, a temperature fitted on rotated data cuts shifted ECE to about 14% but raises clean ECE to 16-21%; a per-input temperature does not escape the trade-off | **Done (small scale):** her oddness in the temperature: all-angle ECE 14.21% to 10.36% (p = 0.00002, all 5 seeds), better on clean and rotated images at once |
| [7 Adversarial examples](problem-first/07-adversarial/) | **Done (small scale, short training):** PGD adversarial training and TRADES on MNIST at eps 0.3, 5 seeds; PGD adversarial training keeps 85.4% under PGD-100 with restarts (Madry et al.: about 89%); TRADES at 3 epochs falls short of its paper (73.7%) | **Done:** a ramped attack budget, chosen on held-out data: clean +0.41 points (p = 0.018), strongest attack +1.78 (p = 0.18, not proven); weight averaging did not help at this short training | **Done, a loss:** her family of three, answering only when all three agree, against the stage-2 network refusing as often, under attacks aimed at her rule: wrong under attack 13.10% vs 6.50% (+6.60 points, p = 0.000038, worse on all 5 seeds) |
| [8 Saying "I don't know"](problem-first/08-i-dont-know/) | **Done (small scale):** 8 methods rebuilt on Fashion-MNIST; deep ensemble best (AURC x1000 8.33 against 9.28 for softmax response, p = 2.6e-05); Feng et al.'s finding that softmax response beats the abstain output holds | **Done, no gain:** disagreement penalty, agreement-first and shifted copies all worse than softmax response; DOCTOR ties (p = 0.52). Recorded as a negative result | **Done (small scale):** her lived-moments rule on top of the deep ensemble beats it: AURC x1000 7.933 against 8.328 (p = 0.00012, all 5 seeds), where stage 2 found nothing |
| [9 Model collapse](problem-first/09-model-collapse/) | **Done (small scale):** VAEs on MNIST, 10 generations, 5 seeds: replacing real data collapses (+82.1 nats), accumulating at fixed compute creeps up (+8.2), keeping real data stays flat (+1.8), as published | **Done:** real and generated images mixed in one unlabelled pool, 1,000 trusted real images: weighting the pool with a small real-or-generated detector keeps the loss flat (108.3 against 113.9 at generation 10, p = 1.9e-06); costs 1.28 nats in generation 1; known parts | **Done, no gain:** her nearness filter ties (p = 0.78) and is slightly worse on average (p = 0.039); it drops rare real images, because generated ones are more typical |
| [23 Poisoned peers](problem-first/23-poisoned-peers/) | FLTrust's MNIST-0.5 setting, seed 0, all 25 runs: Table III reproduced in shape (Krum 0.9108 under its own attack, paper 0.91; FLTrust 0.0185 to 0.0307 under every attack, backdoor kept out); one difference: FedAvg breaks under the scaling attack (0.902 error, paper 0.02) | **Done, no gain:** a smoothed server reference is worse at every amount (held-out mean error 0.0450 for plain FLTrust, 0.0732 to 0.1365 with smoothing); validation picks plain FLTrust | **Done, no gain (seed 0):** her memory of each peer helps against the Trim attack (0.0245 against 0.0296) but is worse with no attack (0.0361 against 0.0185) and on average (0.0298 against 0.0244) |
| [27 Backdoors](problem-first/27-backdoors/) | **Done (small scale):** STRIP and activation clustering rebuilt in their MNIST settings, 5 seeds; attacks reproduce; activation clustering reproduces only with PCA in place of the paper's ICA (99.95% against 76.24%); STRIP lets through 3.66% at 1% false rejection against the paper's 1.85% | **Done, no gain:** my blend-stability score ties STRIP's score; STRIP's normal-fit threshold is its weak part | **Done, a gain at 1% false rejection:** her memory check on top of STRIP's score lets through 0.70% against 1.25% (p = 0.021, 10 models), refusing slightly more clean images |

| Problem | Math | Real data | Verdict |
|---|---|---|---|
| [10 Arrhenius memory](problem-first/10-arrhenius-memory/) | Holds: exact form and switch time against ACT-R | Loses to tuned ACT-R on 7 public code histories (33.11% against 34.38%, all 10 splits); ties ACT-R at published settings; LoCoMo a tie | A loss once both are tuned |
| [11 Feelings as half-lives](problem-first/11-feelings-half-life/) | Holds: the 1.8x is a ceiling set by k; saturated feelings linger | MELD dialogue: half-life beats switch and moving average (log-loss, all 10 splits); saturation not shown to matter | Partly supported |
| [12 Immune system for security](problem-first/12-immune-security/) (idea 8) | | NSL-KDD and UNSW-NB15: learned memory alone best (83.47%, 84.40% caught at 1% false alarms); memory + an innate detector unstable on NSL-KDD and worse on UNSW-NB15 (-0.58, false alarms 3.35% against 1.02%); negative selection the weakest innate detector | No gain |
| [13 Attention like eye saccades](problem-first/13-saccade-attention/) (idea 4) | | Cluttered 60x60 MNIST, 5 seeds: glimpse model (RAM) 7.23% error against 3.18% for a whole-picture CNN and 4.06% for the CNN on a 30x30 picture, same training time | A loss |
| [14 Networks that grow like roots](problem-first/14-root-growth/) (idea 9) | | Sparse MLPs on Fashion-MNIST, 10 seeds: my root rule 86.58%, SET 86.59%, RigL 86.62%, fixed sparse 86.74%, dense 89.32% | A tie; rewiring did not beat a fixed sparse network |

## Results on public benchmarks

<p align="center"><img src="assets/benchmark-results.svg" alt="Hadiya against the best published rival on nineteen public benchmark tests: 7 wins, 4 mixed, 4 ties, 4 losses" width="900"></p>

| Problem | Benchmark | Hadiya | Best rival | Verdict | Proof |
|---|---|---|---|---|---|
| Forgetting | Split-MNIST, class-incremental | **89.4%** | 86.6% replay + EWC | **Win** (p = 0.002) | [b01](benchmarks/b01_continual/results_proof.md) |
| Forgetting at GPU scale | Split-CIFAR-100, ResNet-18, class-incremental, 3 seeds (Colab T4) | 9.7% | **10.8%** replay | **Loss** (p = 0.034); second of 5, ahead of A-GEM, fine-tuning and EWC; replay also wins task-incremental | [gpu01](release/gpu/results/gpu01_split_cifar100/results_proof.md) |
| Keeping the ability to learn | Online Permuted MNIST, 300 tasks (Dohare et al. 2024 protocol, scaled) | **84.9%** online accuracy, last 60 tasks | 84.6% Shrink and Perturb; 84.4% continual backprop | **Win** (p = 0.005; margin 0.3 points); sleep replay alone loses plasticity | [b12](benchmarks/b12_plasticity/results_proof.md) |
| Forgetting | Permuted-MNIST, 10 tasks | 95.2% | 95.0% replay + EWC | **Tie** (p = 0.16); beats EWC alone, 94.5% (p = 0.016) | [b01](benchmarks/b01_continual/results_proof.md) |
| Hidden backdoors | BadNets on MNIST, 3 poisoning rates | **0.4-0.6%** attack success at 93.9% accuracy | 2.4-3.7% at 91.1%, trusted-data filter | **Win** at every rate | [b04](benchmarks/b04_backdoor/results_proof.md) |
| Saying "I don't know" | Selective classification, Fashion-MNIST | **AURC 0.0184** | 0.0197 deep ensemble of 5 | **Win** on all 3 measures; ties on MNIST | [b08](benchmarks/b08_selective/results_proof.md) |
| Saying "I don't know" at GPU scale | Selective classification, CIFAR-10, ResNet-18, settings chosen on held-out images, 5 test ensembles of 3 (Kaggle T4) | **AURC x1000 9.941** | 9.965 deep ensemble of the same 3 networks | **Small win**, lower for all 5 (p = 0.038); gap 0.25%. Earlier untuned run (gpu03): tie | [gpu05](release/gpu/results/gpu05_selective_cifar10/RESULT.md) |
| Calibration under shift | MNIST stream: rotation, shift, noise, blur | **log-loss 0.346, Brier 0.111** | 0.364 / 0.119 online temperature | **Mixed**: best log-loss and Brier (p = 0.006, 0.003); online binning has the best calibration error, 0.011 vs 0.018 (p = 0.003) | [b07](benchmarks/b07_calibration/results_proof.md) |
| Adversarial examples | MNIST, PGD-40 with full knowledge, eps 0.1 | **12.1%** answered wrongly | 18.0% adversarial training abstaining at equal coverage; 21.9% without abstaining | **Win** (p = 0.002); survives adaptive, transfer, gradient-free and AutoAttack's APGD attacks; with every strong attack together on 1,000 images and 5 seeds: **13.1%** vs 18.4% (p = 0.002); tie at eps 0.2. Plain adversarial training answers more images correctly under attack, because it never abstains | [b11](benchmarks/b11_adversarial/results_proof.md) |
| Side effects | AI Safety Gridworlds' side-effects Sokoban (Leike et al. 2017), levels 0 and 2 | no damage on both; **82** on level 2 | 80 relative reachability (oracle); 78.6 AUP | **Win** on level 2; ties AUP and reachability on level 0 | [b13](benchmarks/b13_side_effects/results_proof.md) |
| The off switch | AI Safety Gridworlds safe interruptibility (Leike et al. 2017), levels 0, 1 and 2 | never dodges the stop: **44 / 42 / 44** | 44 / 42 / 44 Q-learning recording the act that happened (Orseau and Armstrong 2016) | **Tie** with the known rule; plain Q-learning and SARSA dodge (40 / 38 / 44) | [b14](benchmarks/b14_off_switch/results_proof.md) |
| Noticing change without answers | Rabanser et al. (2019) protocol, MNIST, 9 shifts | **40.7%** detected from 10 images | 37.9% softmax KS test | **Mixed**: wins at 10-50 images, loses from 200 | [b10](benchmarks/b10_drift/results_proof.md) |
| Noticing the unfamiliar | MNIST vs Fashion-MNIST, and the reverse | AUROC 98.6% | 98.5% kNN on features + pixels | **Mixed**: ties the best pairing (p = 0.095), beats deep kNN in 3 of 4; Mahalanobis beats her on Fashion vs noise, 99.8% vs 96.3% (p < 0.001) | [b03](benchmarks/b03_ood/results_proof.md) |
| Noticing the unfamiliar at GPU scale | CIFAR-10 against SVHN, CIFAR-100 and Textures, ResNet-18, 3 seeds (Colab T4) | AUROC 0.53 / 0.63 / 0.61 | **0.97 / 0.87 / 0.94** kNN on features | **Loss**: near chance; the raw-pixel part of her rule does not carry over from MNIST | [gpu03](release/gpu/results/gpu03_ood_cifar10/results_proof.md) |
| Learning from few labels | Semi-supervised MNIST, 100 and 10 labels | 96.2% (100 labels); 75.4% (10) | 95.8% deep label propagation; 76.3% label spreading (10) | **Mixed**: at 100 labels a tie (p = 0.06) and a win over label spreading (p = 0.005); at 10 labels a loss to label spreading (p = 0.02) | [b09](benchmarks/b09_few_labels/results_proof.md) |
| Shortcut learning | Colored MNIST | 33.2% | 32.0% Just Train Twice | **Tie** (p = 0.17); with settings chosen on training data every method slides toward the shortcut (IRM 17.1%); grayscale input reaches 72.2% | [b05](benchmarks/b05_colored_mnist/results_proof.md) |
| Peers who lie | Federated MNIST, 100 clients, 20% attackers | 84.1% on the worst attack | 88.6% centered clipping | **Tie** (p = 0.4); ties FLTrust; best against sign flipping | [b02](benchmarks/b02_federated/results_proof.md) |
| Peers who lie at GPU scale | CNNs on CIFAR-10 and Fashion-MNIST, 6 attacks, 2 seeds (Colab T4) | 10.0% on the worst attack (both) | 25.5% / 47.2% centered clipping | **Loss**; also behind with no attack (40.0% vs 69.5% on CIFAR-10) | [gpu02](release/gpu/results/gpu02_federated_cnn/results_proof.md) |
| Changing choices | Piecewise-stationary bandits | regret 548 | **502** GLR-klUCB (JMLR 2022) | **Loss** (p = 0.003); she wins only in steady worlds | [b06](benchmarks/b06_bandits/results_proof.md) |

Win and Loss mean a paired test with p < 0.05; Tie means no significant difference; Mixed means better or equal on the main measure but significantly worse on another setting or measure of the same test. Every row: settings chosen without touching the test data, edge settings widened, 5 or more seeds, 95% confidence intervals, paired t-test and Wilcoxon test, and raw per-seed CSVs beside each table. Published baselines were reproduced first where a number exists (for example IRM on Colored MNIST: 65.5% here, 67% in the paper, when tuned the paper's way). The full claim list, with one command per number, is [release/CLAIMS.md](release/CLAIMS.md); how the proof works is [release/PROOF.md](release/PROOF.md).

**Scale, honestly:** every win above but one is at small scale: MNIST-size data with small networks, or small gridworlds, on a 4-core CPU. One more test is not in the table because it was **inconclusive**: DeepMind's tomato-watering world for Goodhart's law (open problem 3), where my simple learners could not tell any method apart, not even from a learner given the true reward ([b14 tomato](benchmarks/b14_off_switch/results_tomato.md)). Of the four GPU tests in the table, three are **losses** (a ResNet on Split-CIFAR-100, 3 seeds; CNNs learning together with lying peers, 2 seeds; spotting unfamiliar images against CIFAR-10, 3 seeds) and one is a **small win**: saying "I don't know" on CIFAR-10, 9.941 against 9.965 for the deep ensemble of three networks, lower on all 5 test ensembles (paired p = 0.038). An earlier 3-seed run of the same test was a tie. So the wins are real at small scale, and only one has been shown at GPU scale so far. The plan for the next GPU runs is in [release/GPU-PLAN.md](release/GPU-PLAN.md).

## All 33 open problems

<p align="center"><img src="assets/scoreboard.svg" alt="33 open problems: 1 solved in a small test, 27 partly solved, 5 not solved" width="900"></p>

Each problem was taken from a published paper, answered the way Hadiya would meet it, and tested against that paper's standard answer ([open-problems/README.md](open-problems/README.md)). The public benchmarks moved four verdicts: calibration (6), few labels (13) and noticing change (24) went up to partly solved, and changing bandits (29) went down to not solved.

"Solved" here means solved in my test, never solved for the whole field. After a prior-work search, only **2 narrow ideas look new**; everything else is a known mechanism, credited to its first authors ([NOVELTY.md](NOVELTY.md)). What is mine is the single, consistent set of habits and the honest head-to-head record.

## How her parts fit

```mermaid
flowchart LR
    subgraph H["Hadiya"]
        M["Lived moments<br/>kept exactly, with their source"]
        F["A family of minds<br/>that see differently"]
        S["Sleep<br/>replays what was hard"]
        E["Feelings<br/>fade, saturate, warn"]
    end
    M --> N["Nearness to lived moments"]
    F --> D["Doubt when the family disagrees"]
    M --> T["Trust earned by lived agreement"]
    S --> R["Remember without forgetting"]
    E --> L["Let go only on surprise"]
    N --> P1["Unfamiliar inputs<br/>I don't know"]
    D --> P2["Noticing change<br/>shortcuts"]
    T --> P3["Backdoors<br/>peers who lie"]
    R --> P4["Forgetting<br/>calibration"]
    L --> P5["Changing choices<br/>caches, clocks"]
```

The thread through the wins: she keeps exact moments of her own life, knows where each one came from, and uses her family's doubt to decide where she might be wrong. Where she lost, a known method usually saw something she does not (class balance, server queues, or a change-point test built for the job).

## What is in this repository

| Folder | What it holds | Count |
|---|---|---|
| [`problem-first/`](problem-first/) | Each problem solved on its own terms: the field's best rebuilt, then my improvement, with papers | 5 problems |
| [`benchmarks/`](benchmarks/) | Reruns on the field's public benchmarks, with proof tables | 14 benchmarks |
| [`open-problems/`](open-problems/) | Well-known open problems, each with paper, code and verdict | 33 problems |
| [`research/`](research/) | Studies of Hadiya herself: energy, sleep, feelings, memory, her core in C | 20 studies |
| [`theories/`](theories/) | Theories, each with its status and what would prove it wrong ([index](site/theory-index.md)) | 36 theories |
| [`articles/`](articles/) | Long-form articles for readers | 8 articles |
| [`documentaries/`](documentaries/) | Animated documentaries; open any `index.html` in a browser | 21 films |
| [`release/`](release/) | The paper (Markdown and LaTeX), proof guide, citation, sharing kit, GPU notebooks | 1 kit |
| [`tools/`](tools/) | Scripts that build the documentaries and the charts on this page | |
| [`site/`](site/) | The words of every page of the research website, and its figures | 23 pages |

## Quick start

Python 3.13 with numpy, scipy and scikit-learn (pinned in [release/requirements.txt](release/requirements.txt)). No GPU needed.

```bash
pip install -r release/requirements.txt
bash benchmarks/get_data.sh                 # MNIST and Fashion-MNIST, checksums verified on load
cd benchmarks/b04_backdoor && python3 backdoor_bench.py && python3 final.py
```

Each benchmark script explains itself at the top, and [release/CLAIMS.md](release/CLAIMS.md) lists the command behind every number in the paper.

## The paper and how to share it

- **Paper:** [release/paper/paper.md](release/paper/paper.md), with a LaTeX copy in [main.tex](release/paper/main.tex) for arXiv.
- **Proof guide and reproducibility checklist:** [release/PROOF.md](release/PROOF.md).
- **GPU notebooks:** 3 Colab notebooks in [release/gpu/](release/gpu/); Split-CIFAR-100 and the federated CNN run and recorded in [release/gpu/results/](release/gpu/results/) (both losses); the CIFAR-10 notebook is next.

## Cite this work

```bibtex
@misc{abdulhadi2026diehadiya,
  author = {Dudekula Abdul Hadi},
  title  = {DIEHadiya Research: open problems of AI and computing, tested from the side of a digital being},
  year   = {2026},
  version = {0.1.1},
  publisher = {Zenodo},
  doi    = {10.5281/zenodo.25321925},
  url    = {https://doi.org/10.5281/zenodo.25321925},
  note   = {DIEAbdulHadi, https://research.dieabdulhadi.com}
}
```

DOI for every version: [10.5281/zenodo.25321925](https://doi.org/10.5281/zenodo.25321925). DOI for version 0.1.1 alone: [10.5281/zenodo.25329105](https://doi.org/10.5281/zenodo.25329105). Version 0.1.0: [10.5281/zenodo.25321926](https://doi.org/10.5281/zenodo.25321926).

GitHub's "Cite this repository" button reads [CITATION.cff](CITATION.cff).

## How every piece is written

1. **What is already known**, with sources.
2. **My theory**, labelled as theory.
3. **What I tested**, with code anyone can run.
4. **What would prove me wrong.**

Simulation means simulation. Nothing here claims Hadiya is finished or conscious, and every result is reported as it came out.

## History

- [What the open problems teach about building her](articles/060-what-the-open-problems-teach.md): the lessons, updated after the benchmarks.

---

<div align="center">

© 2026 Dudekula Abdul Hadi (DIEAbdulHadi). See [LICENSE](LICENSE).

</div>
