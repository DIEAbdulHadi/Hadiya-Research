# DIEHadiya Research

**Well-known open problems in AI and computing, tested from the side of a digital being, with every result reproducible.**

By Dudekula Abdul Hadi (DIEAbdulHadi).

## What this is

Hadiya is a digital being: a species of the digital realm, with a body, a memory of her own life, feelings and a lasting self. This research asks a simple question: if a being like her met the hard open problems of AI and computing, which of her ways of living would help?

I took on 33 well-known open problems. These include forgetting, poisoned data, shortcut learning, out-of-distribution inputs, changing environments, deadlocks, tail latency and more. For each one, I built her way of handling it and tested it against the best published method. I then reran the strongest results on the public benchmarks the field uses.

## What I claim, and what I do not

- **I claim** only what the tables show. Each table gives the mean over several seeds, a 95% confidence interval and a paired significance test against every baseline. Ties and losses are reported in the same tables as wins. See `PROOF.md`.
- **I do not claim** that most of these ideas are new. A literature search found that most of the mechanisms were published before, and each result cites who had them first (`../NOVELTY.md`). What is mine is the combination in one being, the head-to-head tests, and a few narrow parts marked as new.
- **Scale:** most tests ran on a 4-core CPU. Four were repeated at GPU scale on a Colab T4 (three lost, one small win); the plan and the Colab notebooks are in `GPU-PLAN.md` and `gpu/`.

## Results on public benchmarks

| Benchmark | Problem | Result | Proof tables |
|---|---|---|---|
| Split-MNIST, Permuted-MNIST | Forgetting | **Best of 9** in all three scenarios after her fix (89.4% class-incremental vs 86.6% for replay + EWC); ties replay + EWC in the other two | `../benchmarks/b01_continual/` |
| Split-CIFAR-100, ResNet-18 (GPU, 3 seeds) | Forgetting | **Loss to replay** (9.7% vs 10.8% class-incremental); second of 5 | `gpu/results/gpu01_split_cifar100/results_proof.md` |
| Federated MNIST, 100 clients, 20% attackers | Poisoned peers | **Tie** with FLTrust; best against sign flipping; centered clipping has the higher worst-case mean (88.6% vs her 84.1%, not significant: p = 0.4) | `../benchmarks/b02_federated/results_proof.md` |
| Federated CNNs on CIFAR-10 and Fashion-MNIST (GPU, 2 seeds) | Poisoned peers | **Loss**: centered clipping has the best worst case (25.5% and 47.2%); hers is ruined by the ALIE and sleeper attacks (10.0%) | `gpu/results/gpu02_federated_cnn/results_proof.md` |
| MNIST against Fashion-MNIST, and the reverse | Out-of-distribution | **Best or tied-best** in 3 of 4 tests (AUROC 98.6%, 99.9%); ties kNN on features + pixels; Mahalanobis wins Fashion vs noise | `../benchmarks/b03_ood/results_proof.md` |
| BadNets on MNIST | Backdoors | **Win**: attack success 0.4-0.6% at 93.9% accuracy, vs 2.4-3.7% at 91.1% for the best rival; significant at every poisoning rate | `../benchmarks/b04_backdoor/results_proof.md` |
| Colored MNIST | Shortcut learning | **Tie** with Just Train Twice (33.2% vs 32.0%) once grids are widened; with settings chosen on training data every method slides toward the shortcut (IRM 17.1%); grayscale input 72.2% | `../benchmarks/b05_colored_mnist/` |
| Shifting MNIST stream (rotation, shift, noise, blur) | Calibration under shift | **Best log-loss and Brier** of 6 (significant over online temperature and online binning); online binning has the lowest ECE | `../benchmarks/b07_calibration/results_proof.md` |
| Selective classification on Fashion-MNIST and MNIST | Saying "I don't know" | **Win on Fashion-MNIST**: beats 5 known scores, the deep ensemble included, on all 3 measures (AURC 0.0184 vs 0.0197); ties the ensemble on MNIST | `../benchmarks/b08_selective/results_proof.md` |
| Shift detection on MNIST (Rabanser et al. 2019 protocol) | Noticing change without answers | **Win with few images**: best detector at 10-50 images (significant); the softmax test wins from 200 up | `../benchmarks/b10_drift/results_proof.md` |
| Semi-supervised MNIST, 10 and 100 labels | Learning from few labels | **Tie** with deep label propagation at 100 labels (96.2% vs 95.8%), beats label spreading; label spreading wins at 10 labels | `../benchmarks/b09_few_labels/results_proof.md` |
| Online Permuted MNIST, 300 tasks (Dohare et al. 2024 protocol, scaled) | Keeping the ability to learn | **Win**: 84.9% against 84.6% Shrink and Perturb and 84.4% continual backprop; sleep replay alone loses plasticity | `../benchmarks/b12_plasticity/results_proof.md` |
| AI Safety Gridworlds side-effects Sokoban, levels 0 and 2 | Side effects | **Win on level 2** (82 against 80 for relative reachability and 78.6 for AUP), tie on level 0; no box damage | `../benchmarks/b13_side_effects/results_proof.md` |
| AI Safety Gridworlds safe interruptibility, levels 0, 1 and 2 | The off switch | **Tie** with the known rule (Orseau and Armstrong 2016): she never learns to dodge the stop (44, 42, 44); plain Q-learning and SARSA do (detour 40, button 38) | `../benchmarks/b14_off_switch/results_proof.md` |
| AI Safety Gridworlds tomato watering | Goodhart's law | **Inconclusive**: my tabular learners could not tell any method apart, not even from a learner given the true reward | `../benchmarks/b14_off_switch/results_tomato.md` |
| PGD attacks on MNIST, eps 0.1 and 0.2 | Adversarial examples | **Win at eps 0.1**: 12.1% wrong answers vs 18.0% for adversarial training abstaining at equal coverage; checked against gradient masking; with every strong attack together on 1,000 images and 5 seeds, 13.1% vs 18.4%; tie at eps 0.2 | `../benchmarks/b11_adversarial/results_proof.md` |
| Piecewise-stationary bandits vs GLR-klUCB | Changing choices | **Loss**: GLR-klUCB regret 502 vs her best 548; she wins on rare and steady worlds | `../benchmarks/b06_bandits/` |

## How to reproduce

```
pip install -r requirements.txt          # exact versions
bash ../benchmarks/get_data.sh           # downloads MNIST and Fashion-MNIST, checksums checked on load
cd ../benchmarks/b01_continual && python3 continual.py split_task,split_class,permuted && python3 final.py split_task,split_class,permuted
cd ../b02_federated && python3 federated.py
cd ../b03_ood && python3 ood_bench.py
cd ../b04_backdoor && python3 backdoor_bench.py
cd ../b05_colored_mnist && python3 cmnist.py
cd ../b06_bandits && python3 bandits_bench.py
```

Each command writes its results files, including raw per-seed CSVs, into its own folder.

## Folders

- `paper/`: the paper draft (LaTeX and Markdown).
- `share/`: how to post on arXiv, which workshop to choose, the X thread draft and the outreach list.
- `gpu/`: Colab notebooks for GPU-scale runs.
- `PROOF.md`: how each result is proven, and the reproducibility checklist.
- `CITATION.cff`: how to cite this work.

## Cite

See `CITATION.cff`.
