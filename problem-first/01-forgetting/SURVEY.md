# Open problem 1, catastrophic forgetting: where the field stands (read 13 December 2026)

Each number below was read from the paper named beside it, not remembered.

## The standard benchmarks

Buzzega et al. (2020) set the protocol most papers since have used (the "Mammoth" benchmarks): Seq-MNIST (5 tasks of 2 digits), Permuted and Rotated MNIST (20 tasks), Seq-CIFAR-10 (5 tasks), Seq-CIFAR-100 and Seq-Tiny-ImageNet, all trained from scratch with a small memory buffer of 200, 500 or 5,120 examples. In Class-IL the network must tell all classes apart with no hint of the task, which is the hard setting.

## Training from scratch with a small memory (rehearsal)

| Method (paper) | Seq-CIFAR-10, Class-IL, buffer 200 | buffer 500 | Seq-MNIST, Class-IL, buffer 500 |
|---|---|---|---|
| Joint training on everything (upper bound) | 92.20 | 92.20 | 95.57 (no buffer) |
| ER, experience replay | 44.79 | 57.74 | 86.12 |
| DER++ (Buzzega et al. 2020, NeurIPS) | 64.88 | 72.70 | 91.00 |
| CLS-ER (Arani et al. 2022, ICLR) | 66.19 | 75.22 | 92.05 |
| TAMiL (reported in Zhuo et al. 2023) | 68.84 | 74.45 | - |
| SER (Zhuo et al. 2023) | 69.86 | 75.67 | - |

On Seq-CIFAR-100 with 500 examples, SER reports 52.23 (5 tasks) and 34.14 (20 tasks) against a joint bound of about 70 to 71. Sources: [DER++](https://arxiv.org/pdf/2004.07211), [CLS-ER](https://arxiv.org/pdf/2201.12604.pdf), [SER](https://arxiv.org/pdf/2305.13622).

**The gap is real and large.** On the small MNIST benchmarks the best methods come within 3 to 6 points of joint training. On CIFAR-10 the best from-scratch method still trails joint training by about 17 points with 500 stored images, and on CIFAR-100 by about 18 to 37 points.

## Starting from a large pretrained network

With a Vision Transformer (ViT-B/16) pretrained on ImageNet, the picture changes. RanPAC (McDonnell et al. 2023, NeurIPS) lists, on Split CIFAR-100: joint linear probe 87.9, L2P 84.6, DualPrompt 81.3, CODA-Prompt 86.3, ADaM 87.6, and reports cutting final error by 10% to 62% against such methods on seven benchmarks, "approaching the CL joint training upper bound on some datasets". Source: [RanPAC](https://arxiv.org/html/2307.02251v2).

**What that means.** When a strong pretrained network already knows the features, forgetting on benchmarks close to its pretraining data is nearly solved. It is not solved when the network must learn its features from the stream itself, which is the case for a being that lives and learns, and for data far from the pretraining set.

## What I can test here

This machine has 4 CPU cores and no GPU, and CIFAR's download site is blocked from it. So stage 1 here uses the three MNIST benchmarks of the protocol, at the full protocol (same network, batch sizes, one epoch, buffers 200, 500 and 5,120, 10 seeds), and checks every rerun against the published number. Seq-CIFAR-10 at full scale needs the free Colab GPU and is written as a notebook for later.
