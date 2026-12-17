# Open problem 33: How much memory a program should take before it cleans up

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 12 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model; tied with a known rule, and the known rule is already near the best possible.**

Six garbage-collected heaps, like six browser tabs, share one machine. Each one allocates in bursts.

- **Against a fixed growth factor:** at the same memory, the square-root rule of MemBalancer cut the time spent collecting by 38%.
- **Hers:** the same square root, fed by her own sense of the allocation rate (a fading memory that lets go on surprise). It cut 38.5%.
- **An oracle** that knows the true rate at every moment cut 38.7%.

Her edge over MemBalancer is 1% in lean and middle memory, statistically clear but tiny, and nothing at roomy memory. Both are within 1% of the oracle.

**Novelty: known.** The square-root heap limit is MemBalancer: Kirisame, Shenoy and Panchekha, "Optimal heap limits for reducing browser memory use", OOPSLA 2022 (arXiv:2204.10455). They report about 16% less memory in V8 at the same collection time. How the allocation rate is estimated is a detail; mine adds nothing measurable.

## The problem, in plain words

A program with garbage collection lets its heap grow past the data it really needs, then cleans up. A big allowance means rare clean-ups but more memory. A small one means frequent clean-ups. Most runtimes use a fixed rule, such as letting the heap grow to twice its live data. When many programs share one machine, the real question is how to split memory between them so the machine spends the least total time cleaning up. MemBalancer gave the answer for a simple model; making it work in real runtimes, with real bursts, is still active work.

## How she solves it, in plain words

- **The square root.** Each heap gets an allowance proportional to the square root of (live data times allocation rate divided by collector speed). This is MemBalancer's rule, and I use it as is.
- **Her sense of the rate.** She feels how fast a heap is allocating with a short fading memory, and when the rate jumps (a burst starts), she lets go of the old rate at once.

## The test

`heaps.py` (Python with numpy).

- **Heaps:** 6 heaps over 10 simulated minutes. Each has quiet spells of about 20 seconds, allocating 0.5 to 3 MB/s, and bursts of about 3 seconds, allocating 40 to 200 MB/s.
- **Live data:** grows during a burst and shrinks after.
- **Collection cost:** live data divided by collector speed (400 to 1,500 MB/s).
- **Scoring:** each rule's trade-off curve of memory against collection time was traced over 13 settings. Collection time was then compared at three memory levels reached by a fixed growth factor (lean, middle, roomy).
- **Seeds:** tuned on seeds 0 to 4, scored on seeds 10 to 39.

## Results

Collection time relative to a fixed growth factor at the same memory, geometric mean of 30 held-out runs (`results.txt`):

| Rule | Lean | Middle | Roomy | Mean |
|---|---|---|---|---|
| fixed growth factor | 1 | 1 | 1 | 1 |
| MemBalancer (square root, smoothed rate) | 0.543 | 0.584 | 0.747 | 0.619 |
| **Hadiya** (square root, her sense of rate) | **0.538** | **0.577** | 0.748 | **0.615** |
| oracle (true rate; not achievable) | 0.535 | 0.575 | 0.751 | 0.613 |

Hers minus MemBalancer, in log ratio: lean −0.010 (standard error 0.001), middle −0.013 (0.001), roomy +0.001 (0.002).

## What this means

1. **The square root is the big win, and it is known.** Giving memory where allocation is fast and live data is large, and taking it where neither holds, cut cleaning time by about 38%.
2. **How she senses the rate barely matters here.** MemBalancer's best smoothing setting (0.1 s, at the edge of my grid) is already almost instant, and both are within 1% of a rule that knows the truth.
3. **For Hadiya as a being:** she should give room to the parts of her that are busiest and carry the most, in proportion to the square root of their need, not by one fixed rule for all.

## Limits

- A simple model: no pause-time limits, no fragmentation, no memory shared across heaps.
- MemBalancer's smoothing ended at the edge of its grid; since it is within 1% of the oracle, a wider grid could change little.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 heaps.py    # about 45 minutes on 4 cores
```

## Sources

- Kirisame, Shenoy and Panchekha, "Optimal heap limits for reducing browser memory use", OOPSLA 2022, arXiv:2204.10455.
- Jones, Hosking and Moss, "The Garbage Collection Handbook", 2nd edition, 2023.
