# Open problem 15: Concurrency bugs

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real threads in C, not peer reviewed. **Verdict: partly solved in my test.** Re-checking, right after acting, a sample of the conditions her threads acted on caught a hidden check-then-act bug in every run when 1 in 10 acts was re-checked, including a race-free version that ThreadSanitizer, the standard race detector, never flagged. Stress testing with an end-of-run check caught nothing. The gap: she must know which check guards which act.

**Novelty: known.** Re-validating a condition after acting is optimistic concurrency control. Detectors for atomicity violations (for example AVIO, by Lu and colleagues) and runtime assertions are well studied. I did not reopen those papers. What is mine is the test on real threads against stress testing, noise injection and ThreadSanitizer, on both kinds of bug.

## The problem, in the paper's words

Lu, Park, Seo and Zhou (ASPLOS 2008) studied real concurrency bugs in large programs and found "writing correct concurrent programs is difficult". Most bugs that are not deadlocks are atomicity or order violations: a thread checks something, another thread changes it, and the first acts on a check that no longer holds. They hide because they need one rare timing of threads.

## How I solve it, in plain words

Her immune system again (research 009, open problem 9): check a sample of the real work as it happens. When one of her threads acts on something it checked, it sometimes looks again right after acting: did what I checked still hold? If not, that is a caught bug, at the moment and place it happened.

## The test

`race.c` (C, POSIX threads), run by `run.sh`. Real threads on 4 real cores.
- 4 threads each make 20,000 transfers among 16 accounts, starting at 60 each. A transfer checks the balance, then withdraws. The bug: the check and the withdrawal are not one step, so an account can briefly go below zero.
- **Two kinds of the bug:** in the first, the check reads the balance without the lock (a data race). In the second, the check reads it under the lock and releases it before acting. That version has no data race at all, but is still not atomic.
- **Detectors:** stress testing with a check at the end of the run; the same with noise injection (random pauses between check and act, as in IBM's ConTest); ThreadSanitizer (the compiler's race detector); and her re-check on 1 in 100, 1 in 10 or every act.
- 50 runs of each (10 for ThreadSanitizer, which is slow).

## Results

| Detector | Data-race bug: caught | Race-free bug: caught | Time per run |
|---|---|---|---|
| Stress test, end check | 0 / 50 | 0 / 50 | about 12 ms |
| + noise injection | 0 / 50 | 0 / 50 | about 13 ms |
| ThreadSanitizer | 10 / 10 | **0 / 10** | 80 to 720 ms |
| Her re-check, 1 in 100 acts | 29 / 50 | 21 / 50 | stops when caught |
| **Her re-check, 1 in 10 acts** | **50 / 50** | **50 / 50** | caught within 3 ms |
| Her re-check, every act | 50 / 50 | 50 / 50 | caught within 1 ms |

## What this means

1. **Checking only at the end misses bugs that heal themselves.** Balances dipped below zero and recovered before the run ended, so the end check saw nothing, with or without noise.
2. **The standard race detector misses the race-free kind.** ThreadSanitizer found the data race every time, at up to 60 times the run time, and stayed silent once the check took the lock, though the bug was still there.
3. **Checking real work as it happens catches both,** with little cost, because it asks the question that matters (does what I acted on still hold?) at the place it matters.

## The remaining gap

- She has to know which check guards which act, so that she can re-check it. Bugs where nobody wrote the condition down are not covered. Finding those automatically is the field's harder problem.
- Order violations (one thread expects another to have done something first) and deadlocks are not tested here.
- One small program. Real programs have many interleaved conditions.

## What would change my mind

- **A race-free atomicity bug that her re-check misses** while an atomicity-violation detector catches it, at similar cost.

## Run it yourself

```
gcc -O2 -pthread -o race race.c
gcc -O1 -g -fsanitize=thread -pthread -o race_tsan race.c
sh run.sh > results.txt    # about a minute
```

## Sources

- Lu, Park, Seo, Zhou, "Learning from Mistakes: A Comprehensive Study on Real World Concurrency Bug Characteristics", ASPLOS 2008 (opened earlier in this work; quoted in SOURCES.md)
