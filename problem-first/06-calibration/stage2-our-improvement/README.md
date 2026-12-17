# Problem 6, stage 2: if rotations are expected, can one fix after training handle both?

Stage 1 found no method calibrated both on clean images and under rotation. Here I asked a narrower question: if I know ahead that rotated images will come (but not which ones), can a fix applied after training keep calibration under rotation without spoiling it on clean images?

No network is retrained; every fix uses stage 1's saved outputs. Every fix is fitted on the held-out 5,000 images, rotated by the same 13 angles, and the choice is made by ECE averaged over all 13 angles (0 included), so a fix cannot buy calibration under shift by spoiling clean data. The test images are used once.

| Fix | Idea |
|---|---|
| `ts_clean` | one temperature fitted on unrotated held-out images (stage 1's temperature scaling) |
| `ts_shift` | one temperature fitted on the held-out images at all 13 angles |
| `ats_shift` | a temperature for each input, rising with the uncertainty of the network's own prediction (log T = a + b times its standardised entropy), fitted on the rotated held-out images. Per-input temperatures are known (for example Joy et al. 2023; Balanya et al. 2024) |

## Results on the test set

| | Fix | Clean ECE | Shifted ECE | ECE, all 13 angles | All-angle ECE against `ts_clean` |
|---|---|---|---|---|---|
| One network | `ats_shift` (chosen) | 18.05 (0.64) | 13.89 (0.30) | 14.21 (0.32) | -20.24 [-21.70, -18.78], p = 2.7e-06 |
| | `ts_shift` | 20.68 (0.70) | 13.74 (0.17) | 14.27 (0.19) | -20.18 [-21.49, -18.87], p = 1.8e-06 |
| | `ts_clean` | 0.24 (0.06) | 37.31 (1.11) | 34.45 (1.03) | |
| Ensemble of 3 | `ats_shift` (chosen) | 16.42 (0.49) | 13.88 (0.27) | 14.07 (0.27) | -20.23 [-20.85, -19.62], p = 8.6e-08 |
| | `ts_shift` | 19.79 (0.68) | 13.54 (0.32) | 14.02 (0.29) | -20.28 [-20.84, -19.73], p = 5.7e-08 |
| | `ts_clean` | 0.20 (0.06) | 37.15 (0.40) | 34.31 (0.37) | |

ECE in %, mean (standard deviation) over 5 seeds; difference with its 95% interval and paired t-test. Full table with NLL and Brier: [`results.md`](results.md).

## What this shows

1. **Knowing the shift helps under shift:** fitting the temperature on rotated images cuts the shifted ECE from 37 to about 14, better than label smoothing's 19.5, the best of stage 1. The comparison with stage 1 is not equal, because stage 1's methods were not told that rotations would come.
2. **But it spoils clean calibration:** clean ECE rises from 0.2 to 16-21. The network is just as confident on a digit rotated by 90 degrees, which it gets wrong more than 80% of the time, as on an upright one, so one temperature cannot suit both.
3. **A per-input temperature does not escape this.** The network's own uncertainty cannot tell an upright digit from a confidently misread rotated one, so the per-input temperature recovers only a little clean calibration (18.05 against 20.68) and ties overall (14.21 against 14.27).

**No improvement that holds on both.** The trade-off from stage 1 remains. Solving it needs a signal that a rotated image is unusual, which the network's output does not carry. That links calibration to noticing the unfamiliar (problem 31).

## Reproduce

```
python3 cal2.py      # needs stage 1's logits/; writes select2.json, test2.json and results.md
```
