# Problem 27, backdoors. Stage 2: a new score for catching triggered images at test time

**Result: no gain.** My blend-stability score does not beat STRIP's own entropy score. Separately, STRIP's threshold rule, not its score, is its weak part at low false rejection.

## The setting

STRIP's setting from stage 1 (square trigger, target 7). The defender never sees a triggered image: every threshold comes from 2,000 held-out benign images only. I measure the triggered images let through (FAR) when the threshold is set to refuse 3%, 2% or 1% of benign images (FRR). All choices were made on a separate validation backdoor (a 4x4 checkerboard at the top left, target 2), never on the test models.

## What I tried

- **Stability:** superimpose the image on 100 held-out digits, as STRIP does, and count how often the answer stays the same as the image's own answer. A triggered image keeps its target answer whatever it is blended with.
- **Both:** the mean of stability and STRIP's entropy, each standardized on the benign images.

Validation chose **both** (FAR 0.35% at 2% FRR, the same as stability, with fewer clean images refused).

## Results (10 test models; full tables in [`results.md`](results.md))

| Target FRR | STRIP, the paper's normal-fit threshold | STRIP score, empirical threshold | My score (both) |
|---|---|---|---|
| 3% | 0.83% | 0.80% | 1.08% |
| 2% | 1.09% | 0.96% | 1.15% |
| 1% | 2.30% | 1.25% | 1.36% |

*Triggered images let through, mean over 10 models.*

- **My score ties STRIP's score** at every FRR (1%: +0.11 points, p = 0.3).
- **The threshold matters more than the score at 1% FRR:** cutting at the benign images' own 99th percentile, instead of fitting a normal curve as the paper does, lets through 1.25% instead of 2.30%. The normal fit refuses fewer clean images than the target (0.43% at a 1% target), so it is set too loosely. The difference is not significant over 10 models (p = 0.17), because two models carry most of it (10.45% and 4.65% with the normal fit).

Seeds 0-4 were planned; seeds 5-9 were added after seeing the first five, with every choice unchanged (see stage 3).

## Run it

```
python3 s2.py          # validation backdoor (one model, about 5 minutes), then the test models of stage 1; SEEDS=10 for all ten
python3 report.py      # writes results.md and summary.json here and in ../stage3-hadiya/
```
