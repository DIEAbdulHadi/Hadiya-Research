# Problem 2, stability and plasticity. Stage 1: the real-world best, rebuilt and checked

**What this is.** Eight published fixes for loss of plasticity, plus the plain Adam baseline, rebuilt in PyTorch on Kumar et al.'s Permuted MNIST benchmark (500 tasks). Settings were chosen on 3 seeds over the first 200 tasks, as in Kumar et al. (who used 3 seeds and every task), then each method was scored on 5 new seeds over all 500 tasks. Two settings that first landed at the edge of their range (continual backprop's replacement rate, ReDo's period) were widened before scoring. The survey is in [`../SURVEY.md`](../SURVEY.md).

**Result: it matches the paper.** Plain Adam loses its ability to learn: from the first 50 tasks to the last 50, its online accuracy drops 9.3 points, to 75.0%. L2 Init is the best fix, at 88.45% over all 500 tasks with no drop at all, and every other method is significantly behind it (p < 0.001). This is what Kumar et al. report in their curves.

| Method | All 500 tasks | Last 50 tasks | Drop, first 50 to last 50 |
|---|---|---|---|
| L2 Init (Kumar et al. 2023) | **88.45** | **88.50** | -0.31 (none) |
| ReDo (Sokar et al. 2023) | 87.82 | 87.91 | -0.35 |
| L2 toward zero | 87.79 | 87.84 | -0.19 |
| Continual backprop (Dohare et al. 2024) | 87.60 | 87.66 | -0.26 |
| Shrink and perturb (Ash and Adams 2020) | 86.76 | 86.74 | 0.03 |
| Layer norm + L2 (Lyle et al. 2024) | 85.72 | 85.28 | 1.78 |
| Concatenated ReLU | 85.26 | 84.69 | 2.37 |
| Layer norm alone | 80.57 | 76.93 | 9.42 |
| Adam, no fix | 78.68 | 75.02 | 9.33 |

Full table with settings and paired tests: [`results.md`](results.md). Layer norm alone does not help here, and layer norm + L2, the combination Lyle et al. recommend, is beaten by plain L2 on this benchmark.

## Run it

```
python3 plast.py select   # choose settings: 90 runs on 3 seeds, 200 tasks
python3 plast.py test     # score: 45 runs on 5 seeds, 500 tasks (about 3 hours on 4 CPU cores)
python3 report.py
```
