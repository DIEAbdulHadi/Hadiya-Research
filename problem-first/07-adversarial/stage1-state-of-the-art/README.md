# Problem 7, stage 1: the two standard defences against adversarial examples, rebuilt

An attacker may move every pixel of an MNIST digit by up to 0.3 (on a 0 to 1 scale) to make the network answer wrongly. I rebuilt the two defences every newer method is measured against and attacked them with the standard white-box attacks.

## Setup

- **Data:** MNIST, 55,000 training images; clean accuracy on all 10,000 test images; attacks on the first 1,000.
- **Network and training:** the small CNN of problems 6 and 8, SGD with momentum 0.9, learning rate 0.05 halved every epoch, batch 64, **3 epochs**, the same for every method. Training attacks use 5 PGD steps of 0.1 from a random start; the papers train much longer with 40-step attacks, which this CPU cannot afford for 5 seeds.
- **Methods:** plain training; PGD adversarial training (Madry et al. 2018); TRADES with beta = 6 (Zhang et al. 2019).
- **Attacks:** FGSM; PGD with 40 steps of 0.01 from a random start (the papers' evaluation attack); PGD with 100 steps and 2 random restarts, keeping any restart that succeeds. 5 seeds.

## Results

| Method | Clean | FGSM | PGD-40 | PGD-100, 2 restarts |
|---|---|---|---|---|
| Plain training | 98.93 (0.08) | 21.52 (3.24) | 0.18 (0.25) | 0.04 (0.09) |
| PGD adversarial training | 98.05 (0.18) | 92.42 (1.63) | 88.78 (2.37) | **85.40** (3.48) |
| TRADES, beta 6 | 94.81 (0.41) | 82.46 (1.14) | 78.82 (1.53) | 73.74 (2.06) |

Accuracy (%), mean (standard deviation) over 5 seeds. TRADES against PGD adversarial training, paired by seed: clean -3.25 points (p = 0.00018), PGD-40 -9.96 (p = 0.0012), PGD-100 with restarts -11.66 (p = 0.005). Full table: [`results.md`](results.md).

## What this shows

1. **Without a defence the network has no robustness at all:** 0.04% survive the strongest attack.
2. **PGD adversarial training reproduces closely.** 98.05% clean and 85.40% under PGD-100 with restarts, against Madry et al.'s 98.8% clean and about 89% under their strongest attack, with a much shorter training and a smaller network.
3. **TRADES does not reproduce at this short training.** It loses to PGD adversarial training on every measure here, clean and robust, while Zhang et al. report 99.48% clean and 96.07% robust after long training. Its extra term holds the clean and attacked predictions together, which slows learning; three epochs are not enough for it. This is a limit of my setting, not evidence against TRADES, and the longer run is the next step.

## Reproduce

```
python3 adv.py       # 15 runs (about 90 minutes on 4 CPU cores)
python3 report.py    # writes results.md
```

Raw results: [`results.json`](results.json).
