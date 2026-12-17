# Problem 9, model collapse. Stage 1: the published finding, rebuilt on MNIST

**Result: rebuilt, and it matches the published picture.** When each new generative model is trained only on images made by the one before it, quality falls away generation after generation; when the real images are kept, it does not.

Shumailov et al. (2024, *Nature*) showed that models trained on recursively generated data collapse: they forget the rare parts of the real distribution and drift. Gerstgrasser et al. (2024) showed that keeping the real data and adding each generation's synthetic data, instead of replacing it, avoids collapse, for language models, diffusion models and variational autoencoders (VAEs). Kazdan et al. (2024) added that with a fixed compute budget per model, accumulating gives a loss that grows more slowly instead of diverging.

## What I ran

A VAE (784-400-20-400-784) on MNIST, 10 generations, 5 seeds. Generation 0 learns from the 60,000 real training images. Each later generation is a fresh VAE, trained for the same number of steps (about 10 epochs of 60,000 images), on:

- **replace:** only the 60,000 images sampled from the previous generation;
- **accumulate:** the real images and every synthetic set so far (the fixed-compute version, as in Kazdan et al.);
- **keep_real:** the real images and the newest 60,000 synthetic images.

Test loss is the negative evidence lower bound on the 10,000 real test images (nats per image): a test loss on real data, the kind of measure these papers report. A fixed classifier (98.50% test accuracy) describes the samples: how evenly the ten digits appear and how digit-like they look.

## Results (5 seeds; full table in [`results.md`](results.md))

| Generation | replace | accumulate | keep_real |
|---|---|---|---|
| 0 | 105.8 | 105.8 | 105.8 |
| 5 | 144.3 | 110.8 | 107.6 |
| 10 | **187.9** | 114.0 | **107.6** |

- **Replace collapses:** test loss rises by 82.1 nats over 10 generations; the samples lose whole digits (digit mix 0.853 against 2.172 for the real-trained model; classifier confidence 0.340 against 0.761).
- **Accumulate holds the samples** (digit mix 2.072) but its test loss still creeps up, by 8.2 nats, because at a fixed number of steps the real images become a smaller share of what each model sees.
- **Keeping the real images with only the newest synthetic set** stays almost flat (+1.8 nats) and is better than accumulating at the last generation by 6.40 nats (p = 5e-07).

These agree with the papers. The numbers also show that none of the mixtures beats training on the real images alone (105.8). Synthetic images from the model's own past add no information here; the question is only how much they hurt.

## Limits

MNIST, a small VAE, CPU only, 10 generations. Accumulating with growing compute (Gerstgrasser et al.'s main setting) was not run; only its fixed-compute version.

## Run it

```
python3 collapse.py     # 15 runs (about 25 minutes on 4 CPU cores); writes runs.json
python3 report.py       # writes results.md and summary.json
```
