# Stage 3: Hadiya's night on top of the stage-2 method

Produced by `python3 report3.py`.

## Choice on held-out seeds 100-102 (first 200 tasks)

| Night | Average online accuracy |
|---|---|
| down 0.02, renew 0.02 | 88.25 |
| down 0.02 **(chosen)** | 88.25 |
| no night | 88.23 |
| renew 0.02 | 88.20 |
| down 0.02, rehearse 25, renew 0.02 | 86.48 |
| down 0.02, rehearse 25 | 86.44 |
| rehearse 25 | 86.43 |
| rehearse 25, renew 0.02 | 86.38 |

## Test seeds 0-4, all 500 tasks

| Method | All 500 tasks | Last 50 tasks |
|---|---|---|
| Hadiya: stage 2 + her night (down 0.02) | 88.66 (0.10) | 88.70 (0.10) |
| Stage 2: L2 Init + ReDo | 88.61 (0.09) | 88.63 (0.11) |
| Stage 1 best: L2 Init | 88.45 (0.12) | 88.50 (0.05) |

Mean (standard deviation) over 5 seeds, %.

## Paired by seed

- **Hadiya minus stage 2, all 500 tasks:** +0.06 points [+0.01, +0.10], p = 0.026
- **Hadiya minus stage 2, last 50 tasks:** +0.07 points [+0.02, +0.13], p = 0.022
- **Hadiya minus L2 Init, all 500 tasks:** +0.21 points [+0.19, +0.24], p = 1.9e-05
- **Hadiya minus L2 Init, last 50 tasks:** +0.19 points [+0.11, +0.28], p = 0.0038