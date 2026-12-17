# Open problem 20: Memory leaks in long-running services

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Real C service with tracked allocations, not peer reviewed. **Verdict: not solved by her rule; a known combination did better.** Her rule flags a kind of object when its pile of untouched objects keeps growing. It caught all three hidden leaks first, after 8,000 requests against 10,000 to 12,000 for the others. But it also wrongly flagged a used, growing table in two of the three checks. The combination of heap growth and staleness, close to published tools, found all three leaks with no false alarms at 50,000 and 200,000 requests. Valgrind, the standard exit-time checker, found only the one leak whose memory was unreachable, and only when the service stopped.

**Novelty: known.** Staleness detection is SWAT (Chilimbi and Hauswirth, ASPLOS 2004). Growth of a kind of object in the heap is Cork (Jump and McKinley, POPL 2007). Their combination is what won here. Her pile-of-untouched-objects signal is a small variant of both.

## The problem, in plain words

A leak in a service that runs for months is memory that is kept but never used again. Tools such as Valgrind and LeakSanitizer look for memory nobody can reach any more, and they report when the program exits. Two things go wrong for a long-running service. Most real leaks are still reachable: the object sits in a list nobody reads again. And the service rarely exits. Finding such leaks while the service runs, without flagging caches and tables that are big for good reason, is an old problem that is still hard in practice.

## How she tries to solve it, in plain words

She treats each object as a moment. At each sleep (a checkpoint) she asks, for each kind of object, how many she has kept without ever going back to them. A pile that keeps growing, sleep after sleep, means moments she neither relives nor lets go. That is her signal for a leak.

## The test

`service.c` (C). A toy service handles 200,000 requests. Each request allocates from seven sites:
- **True leaks:** `history`, a list appended to and never read; `lost`, memory whose pointer is dropped; `drip`, a list appended to rarely and never read.
- **Not leaks:** `cache`, bounded at 3,000 entries and often hit; `sessions`, a table that grows all run but whose every entry is read on a regular sweep; `config`, a few objects made at start and read only at exit; and `scratch`, freed after each request.

How often each leak happens, and how fast sessions grow, differ by seed. Built with `-DTRACK`, every object carries a small header with its kind and the checkpoint it was last used, on a list per kind. Every 2,000 requests the service writes, per kind, its live count and how many live objects were unused for at least 2, 5, 10 or 20 checkpoints. `detect.py` runs four detectors on that trace: heap growth (Cork-style), staleness (SWAT-style), both together, and hers. Each detector's settings were tuned on seeds 0 to 9, scoring leaks found minus twice the false alarms at 50,000 requests, and then scored on seeds 10 to 39.

## Results

Leaks found out of 3, and false alarms out of 3, mean over 30 held-out runs (`results.txt`):

| Detector | After 10,000 requests | After 50,000 | After 200,000 | Median first catch |
|---|---|---|---|---|
| heap growth | 0 found, 0 false | 3 found, 1 false (sessions) | 3, 1 false | 12,000 |
| staleness | 1.77, 1 false (config) | 3, 1 false | 3, 1 false | 10,000 |
| **growth and staleness** | 1.77, 0 false | **3, 0 false** | **3, 0 false** | 10,000 |
| Hadiya (growing pile of unused) | **3**, 1 false | 3, 0 false | 3, 1 false (sessions) | **8,000** |

**Valgrind at exit** (`results_valgrind_and_cost.txt`): `lost` reported as "definitely lost". `history` and `drip` are listed as "still reachable", alongside the cache, the sessions and the config, with nothing to tell them apart.

**Cost per request:** plain 25 ns; with tracking and a full scan of every object at each checkpoint, 99 ns (about 4 times); under Valgrind, about 2,000 ns.

## What this means

1. **Exit-time tools miss most of this kind of leak.** Valgrind caught one leak of three, and only because the service stopped. The two leaks that stayed reachable look the same to it as a healthy cache.
2. **The known combination won.** A kind of object that keeps growing and whose objects go unused is a leak. That needs both signals: growth alone flags the used sessions table, and staleness alone flags the cold config.
3. **Her signal was fastest but noisier.** Watching the pile of unused objects grow caught every leak by 8,000 requests. But when the sessions table grew past the length of her short memory (2 checkpoints), its slowly swept entries began to look unused, and her pile grew with them. A longer memory would have avoided that, at the cost of catching leaks later. Tuning at 50,000 requests chose speed.
4. **For Hadiya as a being:** in sleep, she should notice the kinds of moments she keeps piling up and never revisits. But she should only let them go once both the pile and the kind are growing, and she should look over a span longer than any regular sweep of her own.

## The remaining gap

- My tracking scans every object at every checkpoint. SWAT samples to keep the cost low; I did not.
- The service is a toy with seven kinds of object. Real services have thousands, and many legitimate kinds grow for a while.
- LeakSanitizer could not run in my container, so Valgrind stood in for exit-time checkers.

## What would change my mind

- If, with a span longer than the sessions sweep, her signal kept its speed and lost its false alarms. I did not test that, because the span was tuned with the others.

## Limits

One toy service; 40 seeds; a fixed checkpoint every 2,000 requests.

## Run it yourself

```
cc -O2 -DTRACK -o service_track service.c
python3 detect.py ./service_track                 # about 10 s
cc -O1 -g -fno-inline -o service_g service.c && valgrind --leak-check=full --show-leak-kinds=all ./service_g 20000 3
```

## Sources

- Chilimbi and Hauswirth, "Low-overhead memory leak detection using adaptive statistical profiling" (SWAT), ASPLOS 2004.
- Jump and McKinley, "Cork: dynamic memory leak detection for garbage-collected languages", POPL 2007.
- Nethercote and Seward, "Valgrind: a framework for heavyweight dynamic binary instrumentation", PLDI 2007.
- LeakSanitizer documentation (LLVM).
