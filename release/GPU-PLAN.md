# Experiments that need a GPU to reach full scale

Everything in `benchmarks/` runs on a 4-core CPU. This list covers the experiments where the field's standard benchmark is too big for a CPU.

Each one has a Colab notebook in `release/gpu/`. To run one:

1. On GitHub, open the notebook.
2. Click the "Open in Colab" badge, or go to colab.research.google.com > File > Open notebook > GitHub, and paste the repo name.
3. Choose a T4 GPU (Runtime > Change runtime type).
4. Run all cells.

## Next to run (16 December 2026): problem 1 at CIFAR scale, fixed

**Run this first:** `gpu/gpu04c_forgetting_cifar10_fixed.ipynb`. It replaces gpu04.

**Why gpu04 was replaced.** gpu04 ran 2 seeds on 14 December (`gpu/results/gpu04_forgetting_cifar10/results_partial_2seeds.csv`). In all 8 runs the stable model, the one CLS-ER answers with, scored 0.0 to 1.3% on the newest task, while Task-IL stayed near 90%. The cause was the shortened training: the slow copies' update rates are set for 50 epochs per task, and at 10 epochs the stable copy got about 312 updates per task instead of about 1,560, so it was still mostly the previous task's network. gpu04c scales those rates by 50 / epochs for both methods. It also follows what validation chose on Seq-MNIST: the class-balanced buffer is my method at buffer 200 only; at 500 my stage 2 is CLS-ER itself and the balanced buffer is run as an extra check. The gpu04 numbers are kept but are not used as results.

- **Time:** about 1 hour per seed on a free T4 (4 runs of about 15 minutes), so 3 to 4 seeds per session. Each finished seed is a full paired comparison.
- **Survives a stop:** saved to Drive after every task; press Run all again to continue.
- **Datasets in Drive:** CIFAR-10 loads from `DIEHadiya_Research_GPU_results/datasets/`.
- **Results:** `DIEHadiya_Research_GPU_results/gpu04c_forgetting_cifar10_fixed/results.csv`, to be copied to `gpu/results/gpu04c_forgetting_cifar10_fixed/`.

**Second:** `gpu/gpu05_selective_cifar10_problem8.ipynb`, problem 8 ("I don't know") at CIFAR scale with the full protocol of its Fashion-MNIST win: Hadiya's lived-moments rule against the deep ensemble, k and w chosen on 5,000 held-out training images, all 45,000 remaining training images as her memory, five test ensembles of 3, paired by seed. gpu03's earlier tie used untuned settings and only 10,000 images of memory. About 2 hours on a T4 (21 networks of 15 epochs); every network is saved to Drive, so a stop loses at most one. Results: `DIEHadiya_Research_GPU_results/gpu05_selective_cifar10/summary.json` and `nets/`, to be copied to `gpu/results/gpu05_selective_cifar10/` (summary.json only; the nets folder is large).

**Third:** `gpu/gpu04b_forgetting_cifar10_hadiya.ipynb`, stage 3 for the same problem: Hadiya's sleep (400 replay-only steps after each task, set in advance from the MNIST work) on top of my stage 2, with gpu04c's code and fix, paired by seed with gpu04c's results, which it reads from Drive. It first reruns stage 2 for seed 0, buffer 200 with sleep off as a check. About 2 to 2.5 hours on a T4 for 3 seeds. Results: `DIEHadiya_Research_GPU_results/gpu04b_forgetting_cifar10_hadiya_fixed/results.csv`, to be copied to `gpu/results/gpu04b_forgetting_cifar10_hadiya/`.

The older Hadiya-first 5-seed notebooks below come after these three. They now also keep their datasets in Drive, since downloads took about 23 minutes of GPU time on 13 December.

Each notebook saves its results to your Google Drive in a folder named `DIEHadiya_Research_GPU_results`. From there they are copied back into this repo, so the repo stays the single home.

The free Colab GPU is a T4. The times below are estimates for a T4, Notebook 01 ran on 12 December (35 minutes; one fix: EWC importance capped); its results are in `gpu/results/gpu01_split_cifar100/`. Notebook 02 ran the same day (2 seeds; results in `gpu/results/gpu02_federated_cnn/`). Notebook 03 ran on 13 December (3 seeds; results in `gpu/results/gpu03_ood_cifar10/`).

| No. | Experiment | Benchmark | GPU | Estimated GPU-hours | Notebook |
|---|---|---|---|---|---|
| 01 | Forgetting (open problems 1 and 2) | Split-CIFAR-100, 10 tasks, reduced ResNet-18, class- and task-incremental, 5 methods, 3 seeds | T4 | 1.5 | `gpu/gpu01_split_cifar100.ipynb` |
| 02 | Poisoned peers (open problem 23) | Fashion-MNIST and CIFAR-10, 100 clients, CNN, 6 attacks, 7 combiners, 2 seeds | T4 | 1.5 | `gpu/gpu02_federated_cnn.ipynb` |
| 03 | Noticing the unfamiliar (31) and "I don't know" (8) | CIFAR-10 against SVHN, CIFAR-100 and Textures; 3 ResNet-18 per seed, 3 seeds; 6 scores; plus selective classification on CIFAR-10 with the same networks | T4 | 1.3 | `gpu/gpu03_ood_cifar10.ipynb` |

Notes:

- **Notebook 01:** EWC's strength is fixed at 100 rather than tuned, to fit one session. A tuned run would take about 3 more GPU-hours.
- **Not possible on a free GPU at all:** problems about large language models, such as prompt injection (12) and hallucination in chat models (8). These need a 7-billion-parameter model or larger and an A100-class GPU.

## Overnight: 5-seed versions (added 12 December 2026)

The first GPU runs used 3 seeds (gpu01) and 2 seeds (gpu02), too few for significance tests. These copies run 5 seeds with the same code and settings:

| Notebook | What it adds | Estimated T4 time |
|---|---|---|
| `gpu/gpu01_split_cifar100_5seeds.ipynb` | seeds 3 and 4 for every method and scenario | about 25 minutes |
| `gpu/gpu02_federated_cnn_5seeds.ipynb` | seeds 2, 3 and 4 for every combiner, attack and dataset | about 3 hours |
| `gpu/gpu03_ood_cifar10_5seeds.ipynb` | all 5 seeds; reworked so each network trains 15 epochs with mixed precision, every network and every seed is saved to Drive, and a stopped run resumes | about 65 to 85 minutes |

Each one writes into the same Drive folder as before and **skips every run already saved in `results.csv`**. If Colab disconnects in the night, open the notebook again and press Run all: it carries on from where it stopped. When a notebook finishes, copy `results.csv` and `summary.csv` back into `release/gpu/results/<name>/`, add paired tests to `results_proof.md`, and update README, CLAIMS, the paper and `tools/theory_site/build.py`.

### gpu03 reworked after the first try (12 December 2026)

The first try of gpu03 was stopped by Colab's free GPU limit after about 50 minutes, with no results saved (about 4.5 GPU-hours had been used that day). Both gpu03 notebooks now:
- train each ResNet-18 for **15 epochs instead of 30**, with mixed precision, so a 3-seed run takes about 40 to 55 minutes and a 5-seed run about 65 to 85 minutes;
- save every trained network to `models/` in the Drive folder and load it instead of retraining after a restart;
- write each seed's results as soon as that seed finishes and skip finished seeds.
Shorter training lowers accuracy a little for every method alike; the notebook says so at the top.
