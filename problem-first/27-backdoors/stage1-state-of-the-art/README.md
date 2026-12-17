# Problem 27, backdoors. Stage 1: two published defences rebuilt on MNIST

**Result: the attacks match their papers; activation clustering matches its paper only with one change; STRIP comes close at 2-3% false rejection and is worse at 1%.**

I rebuilt two defences in their own papers' MNIST settings, 5 seeds each (full tables in [`results.md`](results.md)).

## STRIP (Gao et al. 2019)

A 3x3 white square at the bottom-right corner, target 7, 600 of 50,000 training images poisoned; a CNN of 2 convolutional and 2 dense layers (about 80,000 parameters); batch 128, 20 epochs, learning rate 0.001. Each test image is superimposed on 100 held-out digits and scored by the mean entropy of the 100 answers; the threshold comes from 2,000 held-out benign images only (a normal fit, as in the paper).

| | Mine | Paper |
|---|---|---|
| Clean accuracy | 99.03% | 98.86% |
| Attack success | 99.15% | 99.86% |
| Triggered images let through at 3% / 2% / 1% false rejection | 1.24% / 1.57% / 3.66% | 0.75% / 1.1% / 1.85% |

The attack reproduces. STRIP is close to its paper at 3% and 2% false rejection, but its results vary a lot between seeds (at 1%: 0.80% to 10.45%), and on average it lets through about twice as many triggered images as reported at 1%. The normal fit also rejects fewer clean images than the target (0.43% measured at a 1% target), which shifts the threshold.

## Activation clustering (Chen et al. 2019)

All-to-all poisoning (label l relabelled l+1) with a small pixel pattern at the bottom-right, 10% of the training images; each class's last-hidden-layer activations are reduced to 10 dimensions and split by 2-means; the smaller cluster is called poisoned.

| | ICA to 10 components (as the paper describes) | PCA to 10 components | Paper |
|---|---|---|---|
| Detection accuracy | 76.24% | **99.95%** | 99.97% |
| Detection F1 | 45.37% | **99.77%** | 99.96% |

With independent components, 2-means often splits a class almost at random, probably because every component is scaled to the same variance, so the direction that separates the poison gets no extra weight. With principal components the paper's result reproduces. Clean accuracy 99.06%, attack success 98.09%.

## Limits

MNIST only; one trigger per setting; my CNN is close to, not identical to, the papers' (they give the layer counts, not every size). Spectral signatures and Neural Cleanse were not rebuilt.

## Run it

```
python3 bd.py run       # 10 runs, about 3 minutes each on one CPU core; writes runs.json and models/
python3 report.py       # writes results.md and summary.json
```
