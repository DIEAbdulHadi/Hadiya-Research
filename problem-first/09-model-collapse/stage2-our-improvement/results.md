# Problem 9, stages 2 and 3: results

Produced by `python3 report2.py`. Test seeds 0-4; settings chosen beforehand on validation seed 100, scored on 5,000 held-out real images (`select.json`).
Test loss = negative evidence lower bound on the 10,000 real MNIST test images, nats per image (lower is better).

## Settings chosen on held-out real images (seed 100, last generation)

| Method | Setting | Held-out loss at generation 10 |
|---|---|---|
| dw | clip 20 | 108.63 |
| pool | - | 114.31 |
| dw | clip 5 | 108.73 |
| dw | clip None | 109.59 |
| dwnear | quantile 0.5, clip 20 | 112.29 |
| dwnear | quantile 0.8, clip 20 | 109.82 |
| dwnear | quantile 0.95, clip 20 | 109.36 |

## Test loss by generation, mean (SD)

| Generation | pool, unfiltered | stage 2: detector weighting | stage 3: Hadiya's nearness filter + weighting |
|---|---|---|---|
| 0 | 105.7 (0.2) | 105.7 (0.2) | 105.7 (0.2) |
| 1 | 107.0 (0.3) | 108.3 (0.3) | 108.3 (0.4) |
| 2 | 108.2 (0.2) | 108.2 (0.2) | 108.5 (0.2) |
| 3 | 109.3 (0.1) | 108.2 (0.3) | 108.1 (0.5) |
| 4 | 110.0 (0.2) | 108.3 (0.2) | 108.1 (0.3) |
| 5 | 110.9 (0.2) | 107.9 (0.2) | 108.1 (0.1) |
| 6 | 111.6 (0.3) | 108.2 (0.3) | 108.4 (0.4) |
| 7 | 112.2 (0.3) | 108.1 (0.1) | 108.2 (0.3) |
| 8 | 112.7 (0.3) | 108.1 (0.1) | 108.2 (0.3) |
| 9 | 113.2 (0.1) | 108.1 (0.3) | 108.1 (0.2) |
| 10 | 113.9 (0.1) | 108.3 (0.2) | 108.4 (0.3) |

Real images only (generation 0, the ceiling if every real image could be told apart): 105.7 (0.2). Trusted images only (1,000): 127.6 (0.3).

## Last generation

| Method | Test loss | Digit mix | Confidence | Real share of the training weight | Real share of what is kept |
|---|---|---|---|---|---|
| pool, unfiltered | 113.90 | 2.098 | 0.679 | 0.092 | 0.091 |
| stage 2: detector weighting | 108.32 | 2.191 | 0.757 | 0.531 | 0.091 |
| stage 3: Hadiya's nearness filter + weighting | 108.38 | 2.200 | 0.755 | 0.540 | 0.087 |

Generation 0: digit mix 2.173, confidence 0.764.

## Paired tests (test loss, 5 seeds)

- **stage 2 minus pool, last generation:** -5.59 nats [-5.96, -5.22], p = 1.9e-06
- **stage 3 minus stage 2, last generation:** +0.06 nats [-0.54, +0.66], p = 0.78
- **stage 3 minus pool, last generation:** -5.52 nats [-5.77, -5.28], p = 4e-07
- **stage 2 minus pool, mean over generations 1-10:** -2.73 nats [-2.94, -2.52], p = 3.6e-06
- **stage 3 minus stage 2, mean over generations 1-10:** +0.07 nats [+0.01, +0.14], p = 0.039
- **stage 2 minus real only, last generation:** +2.66 nats [+2.34, +2.97], p = 2e-05
- **stage 2 minus trusted only, last generation:** -19.24 nats [-19.64, -18.85], p = 1.8e-08