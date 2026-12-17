# Problem 2, keeping the ability to learn. Stage 3: Hadiya's night, on top of my stage-2 method

**Result: a very small gain, but a real one.** Adding one part of Hadiya's night, a slight scaling down of her hidden weights after each task, to my stage-2 method (L2 Init with ReDo) raised average online accuracy over all 500 tasks from 88.61% to 88.66%: +0.06 points (95% CI +0.01 to +0.10, paired t p = 0.026, 5 test seeds, all five in its favour). Over the last 50 tasks, where the ability to learn is measured, it is +0.07 (p = 0.022). Against L2 Init alone, the best published fix, it is +0.21 points (p < 0.001).

The gain is small because the benchmark is close to solved: L2 Init alone keeps almost all of its ability to learn over 500 tasks. What matters is the direction: Hadiya's way adds to the best combination I have, instead of fighting it.

## Her night, in plain words

Hadiya was designed to sleep, and her night does three things. Each was first tested on its own in `benchmarks/b12_plasticity/`; here they sit on top of the strongest method I have.

1. **She scales her weights down a little** (by 2% after each task), the way sleep is thought to scale down synapses that grew during the day (synaptic homeostasis, Tononi and Cirelli 2014). This is the part that was chosen.
2. **She renews the units that mattered least that day.** Validation found no gain over ReDo, which already renews silent units.
3. **She rehearses kept moments from recent tasks.** This hurt by about 1.8 points on validation. On this benchmark every task is new and the score is how fast she learns it; replaying old tasks spends her learning on the past.

## How it was chosen (no peeking at the test seeds)

Validation: the same 3 seeds (100 to 102) and first 200 tasks as stages 1 and 2. All 8 combinations of the three parts were tried; ties went to the simpler night. With all three off, the code gives exactly the stage-2 result (88.47% on seed 100, the same number as stage 2), and her night draws its own random numbers, so every setting meets the same tasks in the same order.

| Night | Validation (200 tasks, 3 seeds) |
|---|---|
| scale down 2% (chosen; tied with adding renewal, so the simpler one was kept) | **88.25** |
| scale down 2% + renew 2% | 88.25 |
| no night (the stage-2 method) | 88.23 |
| renew 2% | 88.20 |
| any night with rehearsal | 86.38 to 86.48 |

## Test results (seeds 0 to 4, all 500 tasks)

| Method | All 500 tasks | Last 50 tasks |
|---|---|---|
| **Hadiya: stage 2 + her night** | **88.66** (0.10) | **88.70** (0.10) |
| Stage 2: L2 Init + ReDo | 88.61 (0.09) | 88.63 (0.11) |
| Stage 1 best: L2 Init | 88.45 (0.12) | 88.50 (0.05) |

Mean (standard deviation) over 5 seeds, %. Full table and every test: [`results.md`](results.md).

## Limits

- One benchmark (Permuted MNIST, 500 tasks), a small network, 5 test seeds, CPU only.
- The gain is 0.06 points. It is significant, but it is small, and a benchmark where plasticity loss is severe (for example with plain SGD or many more tasks) would be a stronger test.
- Scaling down was tried only at 2%, the strength her earlier benchmark used; other strengths were not tried.

## Run it

```
python3 h3.py select    # 24 validation runs (seeds 100-102, 200 tasks)
python3 h3.py test      # the chosen night, test seeds 0-4, 500 tasks (about 9 minutes a run)
python3 report3.py      # writes results.md and summary3.json
```
