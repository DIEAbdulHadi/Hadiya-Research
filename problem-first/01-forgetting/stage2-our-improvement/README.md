# Problem 1, forgetting. Stage 2: my own improvement on the best

**Result.** On the benchmarks where it applies, I beat the best published method (CLS-ER, rerun in stage 1) at every buffer size, with every difference significant over 10 paired seeds:

| Benchmark | Buffer 200 | Buffer 500 | Buffer 5,120 |
|---|---|---|---|
| Seq-MNIST, Class-IL: mine / CLS-ER | **91.13** / 88.23 (+2.90, p < 0.001) | **94.42** / 91.91 (+2.51, p < 0.001) | **96.26** / 95.66 (+0.59, p < 0.001) |
| Rotated MNIST, Domain-IL: mine / CLS-ER | **93.37** / 92.65 (+0.72, p = 0.002) | **93.85** / 93.50 (+0.35, p = 0.001) | **95.11** / 94.69 (+0.41, p < 0.001) |
| Permuted MNIST, Domain-IL | no change: validation kept CLS-ER as it is (83.40 / 87.76 / 91.92) | | |

With 200 stored examples on Seq-MNIST, a third of the gap between the best published method and joint training (95.38) is closed. With 5,120, mine (96.26) passes one-pass joint training without augmentation (95.38), so that "upper bound" is not a ceiling once memories are augmented.

**Is it new? Mostly known parts.** The two additions are known: augmenting replayed memories (as in Repeated Augmented Rehearsal, Zhang et al. 2022) and a class-balanced buffer (in the spirit of CBRS, Chrysakis and Moens 2020). What is mine is putting them on top of CLS-ER and showing on the standard protocol that it beats the published best. The DER++ control below shows how much is CLS-ER and how much is the additions.

## What I added, in plain words

1. **Look at each memory a little differently every time it is replayed.** Each stored image is shifted by up to 1 pixel before it is replayed, so the network cannot simply memorise 200 exact images. This is what moved the needle most.
2. **Keep the memory fair to every class** (Seq-MNIST at buffer 200 only, where validation chose it). When the buffer is full, a new example replaces one from the class that holds the most, so early classes are not slowly pushed out.

Both are cheap: no extra network, no task boundaries, the same number of training steps.

## How it was chosen (no peeking at the test data)

The last 10% of each task's training data was held out as validation, on seeds 100 to 104. Only after the choice was fixed did I run the 10 test seeds (0 to 9) on the test sets. Three rounds were tried, and all three are kept:

| Round | What I tried on top of CLS-ER | Validation result | File |
|---|---|---|---|
| 1 | asymmetric cross-entropy (ER-ACE's trick), DER's stored logits, consistency with the stable model on new data | no setting beat plain CLS-ER (best 87.78 = CLS-ER's 87.78 at buffer 200; ER-ACE's trick lost 1.3 points) | `selection_round1_ace_der_fwd.json` (partial; stopped once it was clearly not helping) |
| 2 | correcting the bias toward recent classes after training (per-class offsets learned on the buffer, model averaging, retraining the last layer) | none helped (best 87.79 against 87.80) | `posthoc.py`, `posthoc_round2_select.json` |
| 3 | augmented memories (shift of 0, 1 or 2 pixels) and a class-balanced buffer | Seq-MNIST: +3.3 points at buffer 200; Rotated MNIST: +0.2 to +0.6; **Permuted MNIST: both hurt badly** (shifting scrambled pixels means nothing, and balancing classes pushes out old tasks), so it was left unchanged | `selection_round3_aug_bal.json` |

## The control: DER++ with the same additions

| Benchmark | Buffer | DER++ + additions | Mine minus it |
|---|---|---|---|
| Seq-MNIST | 200 | 91.54 | -0.40 (p = 0.2, a tie) |
| Seq-MNIST | 500 | 93.84 | +0.57 (p = 0.015) |
| Seq-MNIST | 5,120 | 95.63 | +0.62 (p = 0.029) |
| Rotated MNIST | 200 | 91.08 | +2.29 (p < 0.001) |
| Rotated MNIST | 500 | 93.04 | +0.81 (p < 0.001) |
| Rotated MNIST | 5,120 | 94.97 | +0.14 (p = 0.1, a tie) |

So most of the Seq-MNIST gain comes from the additions themselves; CLS-ER underneath adds about half a point at the larger buffers and more on Rotated MNIST.

## Limits

- Small benchmarks only (MNIST variants, a small network, CPU). Whether the same additions help on Seq-CIFAR-10 and Seq-CIFAR-100 trained from scratch, where the published gap is 17 to 37 points, is the important open question. Augmentation is already standard there (random crops and flips on the buffer in DER++, CLS-ER and SER), so the gain there will likely be smaller.
- On Permuted MNIST I found nothing that helps.

## Run it

```
python3 cl2.py          # round 3 selection on validation (seeds 100-104)
python3 test2.py        # the chosen settings on the test sets (seeds 0-9), with the DER++ control
python3 report2.py      # writes results_test.md
```
