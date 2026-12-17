# Open problem 18: Metastable failures (retry storms)

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, narrowly, and the main fix is already known.** With a plain first-come queue on the server, her rule was the best client-side rule in all three triggers, ahead of the best circuit breaker by 0.4 to 0.8 points of requests answered in time (each about 6 standard errors). Plain retries and exponential backoff never recovered: the system stayed down until the end of every run. But the known server-side fix, dropping requests whose caller has already given up, ends the storm for every rule, and with it she only ties plain backoff.

**Novelty: known, with one unsure part.** Load shedding, circuit breakers, retry budgets, client-side adaptive throttling and serving originals before retries are all published or standard practice. Holding a retry while a shared strain is high and sending it later, freshest first, is close to retry queues and adaptive throttling. I found no paper with exactly this rule, so I label that part unsure, not new.

## The problem, in the papers' words

Bronson et al. (HotOS 2021) named **metastable failures**: a system is pushed into a bad state by a trigger, and then something keeps it there after the trigger is gone. The classic case is a retry storm. A short overload makes answers late, callers time out and retry, the retries add load, so answers stay late. Huang et al. (OSDI 2022) found such failures behind major outages at many large companies. Farahbakhsh et al. (arXiv:2606.00942, May 2026) say the field still lacks a toolbox for them comparable to the one for deadlocks, and that their own method is "a modest first step".

## How I solve it, in plain words

Her family of clients shares one feeling: **strain**, the share of recent attempts that came back too late, fading with a short half-life. While the strain is high:
- she does not retry; she keeps each unfinished request as a moment, with its age;
- when the strain has faded, she sends the kept requests again, freshest first, a few at a time, because the oldest are about to be given up anyway;
- when the strain is very high, she turns some new work away at once, because an early no is better than a late answer.

New work is never held back in normal times, and retries in normal times go out at once.

## The test

`metastable.py` (Python with numpy). One server answers 50 requests a tick from a queue. New requests arrive at 40 a tick. A caller gives up on an attempt after 10 ticks; a user gives up on a request after 100. In normal times 3% of attempts are lost, which is why retries exist.

- **Triggers**, starting at tick 300 of 1,200: none; a burst of twice the load for 40 ticks; 1.5 times the load for 150 ticks; capacity halved for 80 ticks.
- **Client rules:** no retries; retry at once (up to 3); exponential backoff with full jitter (AWS); a retry budget (Finagle/gRPC style); a circuit breaker with half-open probes; client-side adaptive throttling (Google SRE book); hers.
- **Server rules:** a plain first-come queue; a queue that drops requests whose caller has already given up (as at Facebook, with CoDel); one that serves originals before retries (Farahbakhsh et al. 2026).
- **Fairness:** every rule's settings were tuned on seeds 0 to 9 and scored on seeds 10 to 39. Settings that ended at the edge of their grid were widened, twice (`results_fifo.txt`, `results_fifo_wide.txt`, `results.txt`, `results_widen_check.txt`).

## Results

Share of requests answered in time, mean of 30 held-out runs (`results.txt`):

**Plain queue on the server**

| Rule | No trigger | Burst ×2, 40 ticks | Burst ×1.5, 150 ticks | Capacity 50%, 80 ticks | Attempts a request |
|---|---|---|---|---|---|
| no retries | 0.970 | 0.896 | 0.825 | 0.878 | 1.00 |
| retry at once | 1.000 | 0.270 (never recovers) | 0.299 (never recovers) | 0.265 (never recovers) | 2.60 |
| backoff with jitter | 0.999 | 0.270 (never recovers) | 0.299 (never recovers) | 0.264 (never recovers) | 2.09 |
| retry budget | 0.999 | 0.908 | 0.813 | 0.891 | 1.03 |
| adaptive throttling | 0.997 | 0.959 | 0.919 | 0.943 | 1.01 |
| circuit breaker | 1.000 | 0.964 | 0.952 | 0.964 | 1.01 |
| **Hadiya** | **1.000** | **0.972** | **0.957** | **0.968** | 1.02 |

Her lead over the circuit breaker: +0.008, +0.005 and +0.004 (standard error 0.001 each).

**Server drops requests whose caller has given up**

| Rule | No trigger | Burst ×2 | Burst ×1.5 | Capacity 50% |
|---|---|---|---|---|
| retry at once | 1.000 | 0.992 | 0.984 | 0.988 |
| backoff with jitter | 0.999 | 0.998 | 0.990 | 0.995 |
| circuit breaker | 1.000 | 0.981 | 0.978 | 0.981 |
| Hadiya, settings widened (`results_widen_check.txt`) | 1.000 | 0.999 | 0.988 | 0.994 |

Serving originals before retries gave almost the same picture: backoff 0.994, 0.985, 0.990; Hadiya 0.992, 0.984, 0.988.

## What this means

1. **The storm is real in my model.** With a plain queue, retrying at once or with backoff keeps the system down for the rest of the run, with 2 to 2.6 attempts per request. Backoff spreads the retries out but does not reduce how many there are, so it does not help here. This matches the published accounts.
2. **On the client side, her rule was best, narrowly.** Holding retries while the strain is high, then sending the freshest kept requests first, beat the best circuit breaker by under 1 point. The circuit breaker also turns new work away while it is open; she turns away new work only when the strain is very high.
3. **The bigger lesson is known: fix it where the work is done.** Once the server stops doing work for callers who have already left, every rule recovers, even plain retries, and the client rule hardly matters (all within about 1 point). There she ties plain backoff.
4. **For Hadiya as a being:** when she serves others, she should drop work for those who have stopped waiting; when she asks others, she should feel the strain of late answers and hold her repeats. Both are cheap.

## The remaining gap

- My model has one server and one kind of trigger at a time. Real metastable failures also come from caches going cold, garbage collection and membership changes (Huang et al. 2022), which I did not model.
- I did not test RetryGuard (Tavori et al., arXiv:2511.23278), which reports large gains over backoff and budgets. I did not reproduce its setting.
- Her settings were tuned per server rule. A real system would need them to hold when the server rule is unknown.

## What would change my mind

- If, with many servers calling each other, her shared strain spread overload instead of calming it.
- If a tuned circuit breaker that also keeps and later resends its failed requests matched her. Then her edge would come only from keeping the requests, which is a known retry queue.

## Limits

A tick model, not real networking. Requests are all the same size. Every rule was tuned with the same budget and widened where it hit an edge, but the grids are still small.

## Run it yourself

```
python3 metastable.py fifo                       # first grids
WIDE=1 python3 metastable.py fifo                # first widening
WIDE=2 python3 metastable.py fifo drop orig_first  # second widening and the server rules
python3 widen_check.py                           # her settings widened for the dropping server
```
About 3 minutes each on 4 cores.

## Sources

- Bronson, Aghayev, Charapko and Zhu, "Metastable Failures in Distributed Systems", HotOS 2021.
- Huang et al., "Metastable Failures in the Wild", OSDI 2022.
- Farahbakhsh, Lu, Alvisi, Haeberlen and Van Renesse, "Characterizing Metastable Faults and Failures", arXiv:2606.00942 (2026).
- Tavori, Bremler-Barr, Levy and Lavi, "RetryGuard: Preventing Self-Inflicted and Attack-Driven Retry Storms in Cloud Applications", arXiv:2511.23278.
- Beyer et al. (eds.), *Site Reliability Engineering* (2016), chapter "Handling Overload" (client-side adaptive throttling).
- Maurer, "Fail at Scale", ACM Queue 2015 (adaptive LIFO and CoDel at Facebook).
- AWS Architecture Blog, "Exponential Backoff and Jitter" (2015).
