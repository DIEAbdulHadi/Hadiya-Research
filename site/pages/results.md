# Results on public benchmarks

Hadiya's habits, turned into algorithms, against the best published rival on each problem. Win and Loss mean a paired test with p < 0.05 over 5 or more seeds on CPU (the GPU runs used fewer and say how many); Tie means no significant difference. Mixed means better or equal on the main measure but significantly worse on another setting or measure of the same test. Losses and ties are shown as clearly as wins.

![Results chart](../figures/benchmark-results.svg)

| Problem | Hadiya | Best rival | Verdict |
|---|---|---|---|
| [Forgetting](benchmark-forgetting.md) | 89.4% class-incremental; 95.2% Permuted | 86.6% replay + EWC; 95.0% replay + EWC on Permuted | Win on class-incremental (p = 0.002); tie on Permuted (p = 0.16; she beats EWC alone, 94.5%, p = 0.016) and on task-incremental |
| [Keeping the ability to learn](benchmark-plasticity.md) | 84.9% online accuracy over the last 60 tasks | 84.6% (Shrink and Perturb); 84.4% (continual backprop) | Win (p = 0.005; margin 0.3 points); her first way, sleep replay alone, loses plasticity (80.3%) |
| [Side effects](benchmark-side-effects.md) | no damage on both levels; 82 on level 2 | 80 (relative reachability); 78.6 (AUP) | Win on level 2; tie on level 0 |
| [The off switch](benchmark-off-switch.md) | never dodges the stop: 44, 42, 44 (the safely interruptible scores) | the same (Q-learning that records the act that really happened, Orseau and Armstrong 2016) | Tie with the known rule; beats plain Q-learning and SARSA, which dodge (40, 38) |
| [Hidden backdoors in training data](benchmark-backdoors.md) | 0.4-0.6% attack success at 93.9% accuracy | 2.4-3.7% at 91.1% (trusted-data filter) | Win at every rate |
| [Saying "I don't know"](benchmark-i-dont-know.md) | AURC 0.0184 on Fashion-MNIST | 0.0197 deep ensemble of 5 | Win on all 3 measures on Fashion-MNIST; tie with the ensemble on MNIST |
| [Calibration when the world shifts](benchmark-calibration.md) | log-loss 0.346, Brier 0.111 | 0.364, 0.119 (online temperature) | Mixed: best log-loss and Brier score (p = 0.006 and p = 0.003 against online temperature); online histogram binning has the best calibration error (0.011 vs 0.018, p = 0.003) |
| [Adversarial examples](benchmark-adversarial.md) | 12.1% wrong answers at eps 0.1 | 18.0% (adversarial training, abstaining at equal coverage) | Win at eps 0.1 (p = 0.002), surviving the masking checks; firmer check with every strong attack together: 13.1% vs 18.4% (1,000 images, 5 seeds, p = 0.002); tie at eps 0.2; plain adversarial training answers more images correctly, because it never abstains |
| [Noticing change without answers](benchmark-noticing-change.md) | 40.7% of shifts detected from 10 images | 37.9% (softmax KS test, the paper's best) | Mixed: win at 10-50 images, loss from 200 images on |
| [Noticing what is unlike anything she has lived](benchmark-unfamiliar.md) | AUROC 98.6% (MNIST vs Fashion), 99.9% (Fashion vs MNIST) | 98.5% kNN on features + pixels | Mixed: ties the best known pairing (p = 0.095) and beats deep kNN in 3 of 4 tests; Mahalanobis beats her on Fashion vs noise (99.8% vs 96.3%, p < 0.001) |
| [Learning from very few labels](benchmark-few-labels.md) | 96.2% with 100 labels; 75.4% with 10 | 95.8% deep label propagation; 76.3% label spreading with 10 | Mixed: at 100 labels a tie with deep label propagation (p = 0.06) and a win over label spreading (p = 0.005); at 10 labels a loss to label spreading (p = 0.02) |
| [Shortcut learning](benchmark-shortcuts.md) | 33.2% | 32.0% (Just Train Twice) | Tie (p = 0.17); IRM 17.1%, Group DRO 14.6% (widened; it becomes plain training), plain training 14.5%; grayscale input reaches 72.2% |
| [Learning together when some peers lie](benchmark-peers-who-lie.md) | 84.1% on the worst attack | 88.6% (centered clipping) | Tie (p = 0.4); ties FLTrust; best against sign flipping (93.4%) |
| [Choosing well when the best choice keeps changing](benchmark-changing-choices.md) | regret 548 | 502 (GLR-klUCB) | Loss (p = 0.003); she wins only in steady worlds |

Scale: the rows above ran on a 4-core CPU with small networks. Four more tests ran on a GPU and count in the totals: three are losses and one is a small win. Split-CIFAR-100 with a ResNet (3 seeds): plain replay 10.8%, hers 9.7%. Learning together with lying peers on CNNs (2 seeds): centered clipping keeps 25.5% on its worst attack on CIFAR-10, hers 10.0%. Spotting unfamiliar images against CIFAR-10 (3 seeds): her AUROC is near chance (0.53 to 0.63) where kNN on features reaches 0.87 to 0.97. Saying "I don't know" on CIFAR-10 with the full protocol: AURC x1000 9.941 against 9.965 for a deep ensemble of three networks, lower on all 5 test ensembles (p = 0.038), a gap of 0.25%. Every other win is at MNIST scale.

Every number, with the command that produces it: [CLAIMS.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/release/CLAIMS.md). How the proof works: [PROOF.md](https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/release/PROOF.md).
