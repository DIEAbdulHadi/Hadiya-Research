# Open problem 26: Tail latency

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, narrowly, as a trade-off.** Ten replicas sometimes go through slow spells. Among the rules that see only what the client itself sees, hers had the best 1-in-1,000 latency: 61.0 ms, against 71.7 ms for Linkerd's peak-latency balancer and 72.4 ms for "least requests" (−10.7 ms, standard error 2.9). But her 1-in-100 latency was worse than the peak-latency balancer's (26.7 against 20.0 ms). A balancer that can see the servers' queues beat everyone (14.0 and 39.3 ms). Hedging without cancelling copies made things worse at this load, as Dean and Barroso warn.

**Novelty: unsure.** Picking the better of two random replicas is Mitzenmacher's "power of two choices". Least outstanding requests and peak EWMA are standard in Envoy, Finagle and Linkerd. C3 is Suresh et al. (NSDI 2015). What her rule adds is feeling the age of the oldest request she is still waiting on, next to her memory of past answers. I did not find this exact signal, but load balancing is a crowded field, so I do not claim it.

## The problem, in plain words

When a service fans out to many machines, the slowest answer decides how fast the whole thing feels. One slow machine in a hundred makes a page slow for many users ("The Tail at Scale", Dean and Barroso 2013). Machines are slow now and then for reasons outside the service: pauses, busy neighbours, background jobs. The client must choose where to send each request, and whether to send a second copy, without knowing which machine is in a slow spell right now.

## How she solves it, in plain words

She feels a strain for each replica. It comes from two things: the answers she has lived from it, remembered over a long time, and how long she has been waiting on it right now. A replica whose oldest unanswered request is getting old feels strained at once, before any slow answer has come back. She picks the calmer of two random replicas, and she sends a second copy only when her chosen replica feels much more strained than usual.

## The test

`tail.py` (Python with numpy).
- **Replicas:** 10, each serving one request at a time, first come first served. Service takes about 1 ms. Each replica spends about 10% of its time in slow spells, working 8 times slower. Requests arrive at 60% of total capacity, 40,000 per run.
- **Rules:**
  - random;
  - hedging after a fixed wait;
  - the shorter queue of two, which can see the servers' queues;
  - fewer unanswered requests of two ("least requests", the same information she has);
  - peak EWMA times unanswered requests of two (Finagle and Linkerd);
  - C3 without its rate control;
  - hers.
- **Scores:** 99th and 99.9th percentile latency, mean latency, and extra work from second copies.
- **Fairness:** settings tuned on seeds 0 to 9 for the 99.9th percentile, scored on seeds 10 to 39. Her settings were widened twice (`results_widen_check_first.txt`, `results_widen_check.txt`). Her best memory reached the top of its range, meaning she remembers answers for a long time and relies on her current wait for the quick signal.

## Results

Latency in ms, mean of 30 held-out runs (`results.txt`):

| Rule | 99th percentile | 99.9th percentile | Mean | Extra work |
|---|---|---|---|---|
| random | 293 | 411 | 24.3 | 0 |
| hedge after 80 ms | 359 | 494 | 72.2 | 21% |
| C3 (no rate control) | 63.3 | 141.9 | 10.6 | 0 |
| least requests of two | 28.5 | 72.4 | 2.40 | 0 |
| peak EWMA of two | **20.0** | 71.7 | 2.44 | 0 |
| **Hadiya** | 26.7 | **61.0** | 3.36 | 1% |
| shorter queue of two (sees the servers) | 14.0 | 39.3 | 1.92 | 0 |

Hers minus peak EWMA: 99.9th percentile −10.7 ms (standard error 2.9); 99th percentile +6.7 ms (2.6).

## What this means

1. **The time she has been waiting is a strong signal.** A replica in a slow spell shows it first in the age of the request she is still waiting on, before any slow answer comes back. That gave her the best rare-worst latency of the client-only rules.
2. **But it is a trade-off.** Peak EWMA was better at the 1-in-100 level. Her rule avoids the worst spells but is a little slower in ordinary busy moments. Which matters more depends on the service.
3. **Seeing the servers' queues beats any guess from outside.** If the servers can report their queues, that is the better design.
4. **Hedging needs cancellation.** Copies that are never cancelled add load at 60% use and make the tail worse, which is why Dean and Barroso pair hedging with cancelling.
5. **For Hadiya as a being:** when she depends on others, she should feel how long she has been waiting right now, not only remember how they did before.

## The remaining gap

- My C3 lacks its rate control, so it did worse than the published C3 would. I do not claim to beat C3.
- One load level, one kind of slow spell, one client. With many clients, each sees less of the whole.
- The peak EWMA's best setting was at the edge of its range (the most reactive).

## What would change my mind

- If, with many independent clients, the age of the oldest waiting request stopped being informative.
- If a peak EWMA tuned for the 1-in-1,000 level matched her there.

## Limits

A tick-free event simulation; 30 held-out runs; 40,000 requests each.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 tail.py           # about 12 minutes on 4 cores
OMP_NUM_THREADS=1 python3 widen_check.py    # about 3 minutes
```

## Sources

- Dean and Barroso, "The Tail at Scale", Communications of the ACM 56(2), 2013.
- Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", IEEE TPDS 2001.
- Suresh, Canini, Schmid and Feldmann, "C3: Cutting Tail Latency in Cloud Data Stores via Adaptive Replica Selection", NSDI 2015.
- Finagle and Linkerd documentation, "Peak EWMA" load balancing; Envoy documentation, "least request" load balancing.
