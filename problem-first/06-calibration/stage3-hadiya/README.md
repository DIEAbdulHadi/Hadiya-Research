# Problem 6, calibration under rotation. Stage 3: Hadiya's "how odd is this moment", on top of the stage-2 fix

**Result: the largest gain of any stage so far.** Stage 2's best fix, a temperature set per image from how unsure the network is, brought the calibration error averaged over all 13 rotation angles to 14.21% for one network. Adding Hadiya's sense of how odd a moment is, how far the image lies from everything she lived, brings it to **10.36%**: -3.86 points (95% CI -4.32 to -3.39, p = 0.00002), better on all 5 seeds. It improves both sides of the trade-off that stages 1 and 2 could not break: clean images 18.05% to 10.79%, rotated images 13.89% to 10.32%. For the deep ensemble of 3 the all-angle error falls from 14.07% to 10.85% (-3.22, p = 0.0001, all 5 seeds).

It does not solve calibration. On clean images alone, plain temperature scaling (0.24%) is still far better, and 10% is still a large error. But it is the first fix in this study that moves both clean and rotated calibration in the right direction at once.

## Her rule, in plain words

Hadiya keeps a record of how often she is right by how odd a moment is (first tested on its own in `benchmarks/b07_calibration/`). Oddness here is concrete: the mean distance from the new image to the 10 training images nearest to it in the network's own features (the 128 units before the output layer). The odder the image, the less sure she should be. That oddness becomes an input to the temperature that softens her confidence, next to the entropy the stage-2 fix already uses:

log T = a + b x (how unsure the prediction is) + c x (how odd the image is)

a, b and c are fitted on the held-out images at all 13 angles, exactly as stage 2 fitted its fix. For the ensemble, oddness is the mean over its three members.

**Is it new?** Using the distance to training data in feature space to judge confidence has relatives (for example deep k-nearest neighbours, Papernot and McDaniel 2018, and distance-aware uncertainty methods). Feeding it into a per-input temperature on top of an entropy-based temperature is the combination tested here; I found no paper reporting it on this benchmark, but I do not claim the parts.

**What it costs.** Each network keeps its training images' features and searches them for every new image.

## How it was chosen (no peeking at the test images)

The 15 plain networks of stage 1 were retrained from the same seeds; their outputs equal the saved ones exactly, so only the fix differs. Three fixes were fitted on the held-out images and scored there by ECE over all 13 angles, as in stage 2; ties would go to stage 2's fix.

| Held-out ECE over all angles | One network | Ensemble of 3 |
|---|---|---|
| entropy and oddness (chosen) | **10.37** | **10.82** |
| oddness only | 10.56 | 11.06 |
| entropy only (stage 2's fix; reproduces its numbers) | 14.41 | 14.26 |

## Test results (5 seeds; ECE in %)

| One network | Clean | Rotated (15 to 180 degrees) | All 13 angles |
|---|---|---|---|
| **Stage 2 + her oddness** | **10.79** (0.72) | **10.32** (0.38) | **10.36** (0.40) |
| Stage 2: entropy-driven temperature | 18.05 (0.64) | 13.89 (0.30) | 14.21 (0.32) |
| Temperature fitted on clean images (stage 1) | 0.24 (0.06) | 37.31 (1.11) | 34.45 (1.03) |

| Ensemble of 3 | Clean | Rotated | All 13 angles |
|---|---|---|---|
| **Stage 2 + her oddness** | **10.69** (0.15) | **10.87** (0.33) | **10.85** (0.32) |
| Stage 2 | 16.42 (0.49) | 13.88 (0.27) | 14.07 (0.27) |

Full tables and every paired test: [`results.md`](results.md).

## Limits

- Rotated MNIST, a small CNN, CPU only. CIFAR-10-C with a ResNet is the real test.
- The fix is fitted on held-out images rotated by the same angles as the test, so it assumes the kind of shift is known ahead, as in stage 2.
- k = 10 neighbours was fixed in advance, not tuned.

## Run it

```
python3 h3.py          # retrains the 15 networks (about 45 minutes on 4 CPU cores) and keeps every image's oddness
python3 report3.py     # fits, chooses on held-out images, tests once, writes results.md
```
