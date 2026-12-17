# Problem 27, backdoors: every outcome

| Stage | What | Outcome |
|---|---|---|
| 1 | BadNets-style attacks in STRIP's and activation clustering's MNIST settings (5 seeds) | Reproduce: clean 99.03% / 99.06%, attack success 99.15% / 98.09% |
| 1 | STRIP, normal-fit threshold | Close to the paper at 3% and 2% false rejection (1.24%, 1.57% let through against 0.75%, 1.1%); worse at 1% (3.66% against 1.85%), large spread between seeds |
| 1 | Activation clustering with ICA, as described | **Does not reproduce:** 76.24% detection accuracy against 99.97% |
| 1 | Activation clustering with PCA | Reproduces: 99.95% |
| 2 | Blend-stability score, and its mean with entropy (chosen on a different trigger) | **No gain:** ties STRIP's score (1%: +0.11 points, p = 0.3, 10 models) |
| 2 | Empirical threshold instead of the normal fit | 1.25% against 2.30% let through at 1%; not significant (p = 0.17) |
| 3 | Hadiya's memory check on top of stage 2 | Better than stage 2 at 1% (p = 0.046); ties STRIP's score (p = 0.31) |
| 3 | Hadiya's memory check on top of STRIP's score (second variant) | **Gain at 1%:** 0.70% against 1.25% (p = 0.021), with 1.08% against 0.88% clean refused; not significant at 2% and 3% |
| 3 | Seeds 5-9 | Added after seeing seeds 0-4, every choice unchanged (noted as optional stopping) |

Limits: MNIST only, pixel-space memory, one trigger per setting, my CNN close to but not identical to the papers'.
