# Stage 1: model collapse rebuilt on MNIST

Produced by `python3 report.py`. 5 seeds per setting; generation 0 is trained on the real images and is shared within a seed.
Test loss = negative evidence lower bound on the 10,000 real MNIST test images, nats per image (lower is better). Digit mix = entropy of the class mix of 10,000 samples as judged by a fixed classifier (test accuracy 98.50%); 2.303 means every digit equally common.

## Test loss by generation, mean (SD)

| Generation | replace | accumulate | keep_real |
|---|---|---|---|
| 0 | 105.8 (0.0) | 105.8 (0.0) | 105.8 (0.0) |
| 1 | 111.9 (0.1) | 106.9 (0.2) | 106.9 (0.2) |
| 2 | 119.3 (0.4) | 108.2 (0.2) | 107.4 (0.2) |
| 3 | 127.6 (0.7) | 109.3 (0.3) | 107.6 (0.2) |
| 4 | 135.9 (0.7) | 110.1 (0.2) | 107.6 (0.1) |
| 5 | 144.3 (1.3) | 110.8 (0.3) | 107.6 (0.1) |
| 6 | 155.1 (2.8) | 111.6 (0.1) | 107.6 (0.1) |
| 7 | 166.5 (2.4) | 112.5 (0.2) | 107.7 (0.0) |
| 8 | 174.9 (1.2) | 113.0 (0.2) | 107.7 (0.2) |
| 9 | 181.5 (2.9) | 113.4 (0.1) | 107.6 (0.2) |
| 10 | 187.9 (3.4) | 114.0 (0.2) | 107.6 (0.1) |

## Samples at the last generation

| Setting | Digit mix (entropy) | Classifier confidence |
|---|---|---|
| replace | 0.853 (0.139) | 0.340 (0.045) |
| accumulate | 2.072 (0.030) | 0.679 (0.006) |
| keep_real | 2.149 (0.017) | 0.736 (0.003) |

Generation 0 (real data): digit mix 2.172, confidence 0.761.

## Paired tests at the last generation (test loss)

- **replace minus accumulate:** +73.88 nats [+69.63, +78.14], p = 1.1e-06
- **keep_real minus accumulate:** -6.40 nats [-6.70, -6.09], p = 5e-07
- **replace minus keep_real:** +80.28 nats [+76.04, +84.52], p = 7.8e-07

Rise in test loss from generation 0 to 10: replace +82.1; accumulate +8.2; keep_real +1.8.