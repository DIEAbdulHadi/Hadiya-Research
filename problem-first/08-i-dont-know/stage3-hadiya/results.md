# Stage 3: Hadiya's lived-moments score on top of the deep ensemble

Produced by `python3 report3.py`. AURC x1000, lower is better.

## Choice on the held-out images (two ensembles of 3)

| Score | AURC x1000 |
|---|---|
| k3_w1 **(chosen)** | 7.289 |
| k5_w0.5 | 7.319 |
| k10_w0.25 | 7.322 |
| k3_w0.5 | 7.324 |
| k5_w1 | 7.325 |
| k10_w0.5 | 7.325 |
| k3_w2 | 7.339 |
| k10_w1 | 7.358 |
| k5_w0.25 | 7.369 |
| k3_w0.25 | 7.382 |
| k5_w2 | 7.389 |
| k10_w2 | 7.435 |
| k20_w0.5 | 7.438 |
| k20_w0.25 | 7.441 |
| k3_w4 | 7.445 |
| k20_w1 | 7.456 |
| k5_w4 | 7.494 |
| k20_w2 | 7.515 |
| k10_w4 | 7.536 |
| k50_w1 | 7.563 |
| k50_w0.5 | 7.566 |
| k50_w0.25 | 7.589 |
| k50_w2 | 7.591 |
| k20_w4 | 7.597 |
| k50_w4 | 7.638 |
| ensemble | 7.784 |

## Test (5 ensembles of 3, the networks of stages 1 and 2)

| Score | AURC x1000 | Error at 90% coverage | Error at 80% |
|---|---|---|---|
| k3_w1 | 7.933 (0.087) | 2.98 | 1.09 |
| ensemble | 8.328 (0.069) | 3.22 | 1.19 |

**k3_w1 minus the deep ensemble:** -0.395 [-0.469, -0.320], p = 0.00012, better on 5 of 5 seeds