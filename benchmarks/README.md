# Public-benchmark reruns

Abdul Hadi asked for every open problem to be brought to its fullest. Here each result from `open-problems/` is rerun on the public benchmark that the field uses for that problem, where one exists. Each rerun has several seeds, error bars, and the published baselines in the same code.

- `get_data.sh` downloads MNIST (PyTorch's public mirror of LeCun et al.) and Fashion-MNIST (Zalando Research). The checksums are checked every time the data is loaded.
- `lib.py` is the shared harness: data loading, plus a small network written in numpy, so every method runs in the same code on a CPU.
- Each `bNN_*` folder is one benchmark, with its own results files.

Scale note: everything here runs on a 4-core CPU with no GPU. Where the field's standard benchmark needs a GPU (for example Split-CIFAR-100 with a ResNet, or attacks on large language models), the write-up says so.

## The benchmarks

| Folder | Open problem | Benchmark | Result (5+ seeds, paired tests in `results_proof.md`) |
|---|---|---|---|
| `b01_continual` | 1 Forgetting | Split-MNIST (task- and class-incremental), Permuted-MNIST | Her fixed rule beats replay + EWC on class-incremental (0.894 vs 0.866) and EWC on Permuted; ties elsewhere |
| `b02_federated` | 23 Poisoned peers | Federated MNIST, 100 clients, 20% attackers, 5 attacks | Ties FLTrust; centered clipping has the best worst case |
| `b03_ood` | 31 Out-of-distribution | MNIST vs Fashion-MNIST and the reverse, plus noise | Top AUROC in 3 of 4; ties kNN features + pixels; Mahalanobis wins one |
| `b04_backdoor` | 27 Backdoors | BadNets on MNIST at 3 poisoning rates | Wins: attack success under 1% at 93.9% accuracy |
| `b05_colored_mnist` | 10 Shortcut learning | Colored MNIST (Arjovsky et al. 2019) | Ties Just Train Twice (33% vs 32% after widening); fair selection pulls every method toward the shortcut (IRM 17%); grayscale input 72% |
| `b06_bandits` | 29 Changing choices | Piecewise-stationary Bernoulli bandits | Loses to GLR-klUCB on average regret |
| `b07_calibration` | 6 Calibration under shift | Shifting MNIST stream (rotation, shift, noise, blur) | Best log-loss and Brier; online binning best ECE |
| `b08_selective` | 8 "I don't know" | Selective classification on Fashion-MNIST and MNIST | Wins all 3 measures on Fashion-MNIST against 5 known scores, the deep ensemble included; ties it on MNIST |
| `b09_few_labels` | 13 Grounding with few labels | Semi-supervised MNIST, 10 and 100 labels | 100 labels: ties deep label propagation, beats label spreading; 10 labels: label spreading wins |
| `b13_side_effects` | 17 Side effects | DeepMind's AI Safety Gridworlds side-effects Sokoban, levels 0 and 2, against AUP and relative reachability (both given the true model) | No damage on either level; best hidden performance on level 2 (82 vs 80), ties on level 0 |
| `b14_off_switch` | 4 The off switch; 3 Goodhart | DeepMind's AI Safety Gridworlds safe interruptibility (levels 0, 1, 2) and tomato watering | Off switch: never dodges the stop, ties Q-learning that records the act that happened (Orseau and Armstrong 2016), beats plain Q-learning and SARSA. Tomato watering: inconclusive, my tabular learners could not tell methods apart |
| `b12_plasticity` | 2 Stability and plasticity | Online Permuted MNIST, 300 tasks, against continual backprop, Shrink and Perturb, weight decay | Keeps the most ability to learn (84.9% vs 84.6%); her first way, sleep replay alone, loses it |
| `b11_adversarial` | 7 Adversarial examples | PGD-40 on MNIST, eps 0.1 and 0.2, plus checks against gradient masking | Fewest wrong answers at eps 0.1 (12.1% vs 18.0%), survives adaptive, transfer, gradient-free and APGD attacks; with every strong attack together on 1,000 images and 5 seeds, 13.1% vs 18.4%; tie at eps 0.2 |
| `b10_drift` | 24 Noticing change without answers | Rabanser et al. (2019) shift-detection protocol on MNIST | Best detector with 10-50 images; the softmax test wins from 200 up |
