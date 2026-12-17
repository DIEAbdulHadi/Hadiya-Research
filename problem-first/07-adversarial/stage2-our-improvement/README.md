# Problem 7, stage 2: my additions to PGD adversarial training

Stage 1 showed PGD adversarial training to be the stronger of the two standard defences in my short, equal setting. Here I tried two cheap additions on top of it, chose one on held-out data only, and tested it once.

## What I tried

- **A ramped attack budget:** the attack budget grows from 0 to 0.3 over the first epoch instead of starting at 0.3, so the network first learns the digits and then learns to resist (a curriculum, as in Gowal et al. 2018 and Cai et al. 2018).
- **Weight averaging:** an exponential moving average of the weights (decay 0.999), which is known to help against robust overfitting in long training (Chen et al. 2021; Rebuffi et al. 2021).

Two trainings per seed (with and without the ramp), each also giving its averaged weights, make four candidates. The choice was the highest PGD-40 accuracy on 1,000 of the 5,000 held-out training images, mean over seeds 0 to 4. Plain PGD adversarial training was rerun with the same seeds and gave exactly the stage 1 networks.

## Choice on held-out data

| Candidate | Held-out PGD-40 |
|---|---|
| PGD adversarial training | 90.90 |
| with weight averaging | 90.36 |
| **with the ramped budget (chosen)** | **92.44** |
| ramped, with weight averaging | 90.06 |

## Test results

| Candidate | Clean | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| PGD adversarial training | 98.05 (0.18) | 92.42 (1.63) | 88.78 (2.37) | 85.40 (3.48) |
| **with the ramped budget** | **98.46** (0.10) | 93.12 (0.98) | 90.54 (0.99) | 87.18 (1.34) |
| with weight averaging | 97.77 (0.31) | 90.70 (1.25) | 88.10 (1.33) | 83.96 (2.10) |
| ramped, with weight averaging | 98.35 (0.12) | 90.82 (0.51) | 88.08 (0.64) | 84.04 (0.22) |

Accuracy (%), mean (standard deviation) over 5 seeds; attacks on the first 1,000 test images. Full table: [`results.md`](results.md).

The ramped budget against plain PGD adversarial training, paired by seed:

- **Clean:** +0.41 points [+0.12, +0.70], p = 0.018
- **FGSM:** +0.70 points [-0.27, +1.67], p = 0.11
- **PGD-40:** +1.76 points [-0.28, +3.80], p = 0.075
- **PGD-100 with restarts:** +1.78 points [-1.23, +4.79], p = 0.18

## What this shows

1. **The ramped budget improves clean accuracy, and the gain is real** (+0.41 points, p = 0.018). A likely reason is that starting with small attacks costs the network less of its plain skill.
2. **It also looks more robust, but that is not proven.** Under the strongest attack it is 1.78 points ahead, and its spread across seeds is far smaller (standard deviation 1.34 against 3.48: seed 3 of plain PGD training fell to 79.9%, the ramped run of seed 3 kept 85.7%). With 5 seeds the robust gain is not significant; more seeds would settle it.
3. **Weight averaging did not help here.** It scored lower on held-out data and on the test set (1.44 points lower under the strongest attack, p = 0.19, not significant). With only 3 epochs (about 2,600 steps) an average with decay 0.999 still carries the weights of the early, weaker network. It is meant for long training, where robust overfitting appears; this setting is too short for it to help.
4. **None of this is a new defence.** Ramping the budget is known; what I add is a clean, paired measurement of it in a short training budget, chosen without looking at the test set.

## Reproduce

```
python3 adv2.py      # 10 runs, about 30 minutes each on one CPU core, 4 at a time
python3 report2.py   # writes select2.json, tests2.json and results.md
```

Raw results: [`runs2.json`](runs2.json).
