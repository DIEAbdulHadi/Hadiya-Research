# Open problem 25: Predicting deadlocks before they happen

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Real C threads, not peer reviewed. **Verdict: not solved by her own rule; a known idea was perfect here.** Four small programs take locks in different orders: two can really deadlock and two are safe. Running them hard caught the real deadlocks in only 33% and 77% of runs. ThreadSanitizer and a lockdep-style graph caught every real deadlock but also flagged both safe programs every time. Her first rule judged by her own lived clock. It cleared both safe programs, but it missed real deadlocks in about half of the runs, which is the worst kind of mistake. Her second rule used shared phases, moments every thread lives through together, which is the known happens-before idea. It caught every real deadlock and flagged neither safe program.

**Novelty: known.** Predicting deadlocks from lock orders is Goodlock (Havelund 2000) and Linux lockdep. Guard locks are Bensalem and Havelund (2005). Using happens-before to rule out orders that can never meet is in iGoodlock and DeadlockFuzzer (Joshi et al., PLDI 2009). My part is only this test, including a lived-clock rule that failed.

## The problem, in plain words

A deadlock happens when two threads each hold a lock the other is waiting for. It may need a rare timing, so testing often misses it, and the program then freezes in production. Tools predict deadlocks from the order in which locks are taken, without waiting for one to happen. But they also raise false alarms, for example when a third "gate" lock makes the two orders impossible at once, or when the orders happen in phases that never overlap. Sound and precise deadlock prediction is still an active research problem.

## How she tried, in plain words

She remembers every lock order she has lived, with the moment she lived it.
- **First rule:** a cycle of orders counts only if those orders were lived in overlapping stretches of her lived clock.
- **Second rule:** a cycle counts only if its orders belong to the same shared phase. A phase is bounded by a moment every thread lives through together, here a barrier.

## The test

`locks.c` (C with pthreads) runs one of four programs for 4,000 iterations:
- **real2:** A then B in one thread, and rarely B then A in the other (a real deadlock).
- **gated:** both orders, but always inside a gate lock (safe).
- **phased:** A then B before a barrier, B then A only after it (safe).
- **real3:** a cycle of three locks across three threads (a real deadlock).

Each lock request is written to a log when it is asked for, as lockdep does, so a run that freezes still leaves the order that froze it. `predict.py` runs each program 30 times and asks five methods:
- stress testing (did it freeze?);
- ThreadSanitizer's deadlock detector (a real tool run);
- a lockdep-style graph of lock orders;
- Goodlock with guard locks;
- her two rules.

## Results

Share of 30 runs in which each method says the program can deadlock (`results.txt`):

| Method | real2 (real) | gated (safe) | phased (safe) | real3 (real) |
|---|---|---|---|---|
| stress testing | 0.33 | 0 | 0 | 0.77 |
| ThreadSanitizer | 1.00 | 1.00 | 1.00 | 1.00 |
| lockdep-style graph | 1.00 | 1.00 | 1.00 | 1.00 |
| Goodlock with guards | 1.00 | 0 | 1.00 | 1.00 |
| Hadiya, lived-clock rule | 0.47 | 0 | 0 | 0.67 |
| **Shared phases (known happens-before)** | **1.00** | **0** | **0** | **1.00** |

Earlier attempts are kept with notes. `results_log_after_lock.txt` logged locks only after they were taken, so frozen runs hid the order that froze them. `results_log_lost_tail.txt` lost the end of frozen runs' logs to buffering. `results_v1.txt` is the first rule alone.

## What this means

1. **Waiting for a freeze is not enough.** Even hammering the programs caught the real deadlocks in only a third to three quarters of runs.
2. **Order graphs catch everything and cry wolf.** ThreadSanitizer and the lockdep-style graph flagged both safe programs every time. Guard locks remove the gate case, but not the phased one.
3. **Her lived clock was the wrong measure of "at the same time".** Two orders can be lived far apart and still meet in another run, and a frozen run's two requests can sit a few moments apart. Judging by moments on her clock missed half the real deadlocks, the most dangerous failure a checker can have.
4. **What decides it is what all threads live through together.** A barrier is a moment every thread shares, and nothing before it can meet anything after it. That is happens-before, a known idea, and it was exact here.
5. **For Hadiya as a being:** when her own parts run in parallel, the question "could these ever collide?" must be answered by the moments they share, not by when each happened to occur.

## The remaining gap

- Four small programs. Real programs have many locks, condition variables and hand-off patterns where happens-before is harder to track, and where known tools still raise false alarms or miss deadlocks.
- I tracked only one kind of shared moment (a barrier).

## What would change my mind

- Nothing here argues for her lived-clock rule; it should not be used. If a richer version based on shared moments beat known happens-before tools on real programs, that would be worth reporting.

## Limits

Four programs, 30 runs each, 2 or 3 threads.

## Run it yourself

```
cc -O2 -pthread -o locks locks.c
cc -O1 -g -fsanitize=thread -pthread -o locks_tsan locks.c
python3 predict.py .          # about 10 minutes (frozen runs wait for their timeouts)
```

## Sources

- Havelund, "Using Runtime Analysis to Guide Model Checking of Java Programs" (Goodlock), SPIN 2000.
- Bensalem and Havelund, "Dynamic Deadlock Analysis of Multi-threaded Programs", Haifa Verification Conference 2005.
- Joshi, Park, Sen and Naik, "A Randomized Dynamic Program Analysis Technique for Detecting Real Deadlocks" (DeadlockFuzzer, iGoodlock), PLDI 2009.
- Linux kernel documentation, "Runtime locking correctness validator" (lockdep).
- ThreadSanitizer documentation (deadlock detector).
