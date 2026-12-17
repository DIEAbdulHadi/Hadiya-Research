# Problem 27, backdoors. Stage 3: Hadiya's memory check

**Result: a gain over STRIP at 1% false rejection, at a small cost in clean images refused.** Hadiya compares what she is told with what she has lived. Here: look up the 10 held-out clean digits nearest to the image, in plain pixels, and count how many of them carry a different label from the network's answer. A triggered 3 still looks like a 3 to her memory, while the backdoored network says 7.

## Two variants, both chosen on the validation backdoor

1. **On top of my stage-2 score** (planned first; weight 0.5 chosen on validation). It lowers my score's FAR at 1% FRR from 1.36% to 1.01% (p = 0.046, 10 models), but only reaches STRIP's own score (1.25%; p = 0.31). No gain over the best.
2. **On top of STRIP's own score** (added after variant 1 tied, because the plan says to try one more original variant when an idea loses; weight 1 chosen the same way on validation, before its test numbers were looked at).

| Target FRR | STRIP score | Variant 2: STRIP + Hadiya's memory | Difference | p |
|---|---|---|---|---|
| 1% | 1.25% (clean refused 0.88%) | **0.70%** (clean refused 1.08%) | -0.55 points | 0.021 |
| 2% | 0.96% (1.82%) | 0.61% (1.91%) | -0.35 | 0.053 |
| 3% | 0.80% (2.66%) | 0.54% (3.02%) | -0.26 | 0.055 |

*Triggered images let through, mean over 10 models; in brackets, clean images refused.*

At 1% false rejection the memory check cuts the triggered images let through by about 44% (p = 0.021). It also refuses slightly more clean images (1.08% against 0.88%; both thresholds are set on the same 1% target), so part of the gain may come from that. At 2% and 3% the gain is not significant.

## Honest notes

- Seeds 0-4 were planned. After variant 1 was lower than stage 2 on all five but not significant (p = 0.07), I added seeds 5-9 with every choice unchanged. Adding seeds after looking is a form of optional stopping; both the 5-seed and the 10-seed numbers are in `../stage2-our-improvement/runs.json`.
- The memory is plain pixel distance on MNIST, which works because digits are simple. On natural images, pixel neighbours mean much less.

The tables are in [`results.md`](results.md) (the same file as stage 2's).
