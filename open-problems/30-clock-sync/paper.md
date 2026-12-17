# Open problem 30: Keeping clocks in step across machines

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 12 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model.**

Eight machines keep their clocks in step with one reference machine, across a network whose delays come and go in bursts. She trusts each exchange by how quiet it was, lets old exchanges fade quickly, and lets go of one link's past when quiet exchanges keep surprising her. The whole network then agrees on one answer.

- **Rare large errors (the worst 1 in 100 readings), averaged over four worlds:** 35 microseconds for her. My simplified Huygens scored 59 at its best tuning, and an NTP-style filter scored 122.
- **By world:** she was lower in calm, busy and sudden-jump worlds (14 against 23 to 33; 27 against 46 to 64; 25 against 62 to 99). In the mixed world she tied (73 against 75).
- **Typical error:** about the same, 1.5 to 3 microseconds for both her rule and Huygens.

**Novelty: known.** Weighting clock samples by how small their delay was, and fitting offset and rate by weighted least squares, is published and patented (for example US patent 7,860,205). Chrony uses a regression of this kind too. Huygens (Geng et al., NSDI 2018) adds the network-wide agreement that I also used. My Huygens is simplified: it has no coded probe pairs and no support-vector filter, so the real system may do better than my version. What is mine is only the test.

## The problem, in plain words

Machines need to agree on the time. Databases order transactions by it, traders time-stamp orders by it, and logs are compared by it. Each machine's clock runs a little fast or slow, and its rate changes with temperature. Messages between machines are delayed by queues that come and go, so a single exchange can mislead by hundreds of microseconds. GPS and special hardware (PTP) help, but they cost money and are not everywhere. Getting microsecond agreement over an ordinary busy network is still an open engineering problem. The rare large errors are what break systems.

## How she solves it, in plain words

- **Quiet exchanges count most.** An exchange that came back fast hit no queues, so it tells the truth about the clocks. She gives it a heavy weight. A slow exchange gets almost none.
- **Memory fades fast.** A clock's rate keeps wandering, so her memory of a link lasts only about five exchanges' worth of weight.
- **Surprise.** When quiet exchanges keep disagreeing with what she expects, the clock's rate has jumped, and she lets go of that link's past.
- **Agreement.** Every link's answer, weighted by how sure she is, is made to fit one set of clock offsets for the whole network.

## The test

`clocks.py` (Python with numpy). The setup:

- 8 machines.
- Clock rates within ±50 parts per million, wandering slowly.
- One exchange per link every 2 seconds for an hour.
- Each link is a star to the reference plus a ring.
- One-way delays of 20 microseconds, plus queueing of 4 microseconds when quiet and 150 when busy.
- Rare stalls of milliseconds.
- A small fixed path asymmetry (±4 microseconds) that no method can see.

The four worlds:

- **Calm:** rarely busy.
- **Busy:** half the time busy.
- **Shocks:** clock rates jump by 5 to 20 parts per million about every 15 minutes.
- **Mix:** busy and shocks together.

The methods:

- **Last exchange only:** naive.
- **NTP-style:** the lowest-delay sample of the last 8, plus a smoothed rate.
- **Huygens, simplified:** keep the lowest-delay fraction of a window, fit offset and rate. Tested both per link and network-wide.
- **Hers:** tested per link and network-wide.

Settings were tuned on seeds 0 to 4 to minimise the rare large errors, and scored on held-out seeds 10 to 39. Settings at a grid's edge were widened for her and for Huygens (`results_widen_check.txt`). The widened Huygens scored worse on held-out runs (69) than its first tuning (59), so I compare her with the better one.

## Results

Error in microseconds, mean over 30 held-out runs. Each cell is median | 99th percentile:

| Method | Calm | Busy | Shocks | Mix | Mean 99th |
|---|---|---|---|---|---|
| last exchange | 41.9 \| 687 | 52.7 \| 696 | 43.1 \| 698 | 49.3 \| 685 | 691 |
| NTP-style | 2.45 \| 55.0 | 6.10 \| 104 | 3.05 \| 159 | 5.47 \| 171 | 122 |
| Huygens, per link | 2.17 \| 25.9 | 3.72 \| 55.3 | 2.38 \| 138 | 3.04 \| 152 | 92.6 |
| Huygens, network | **1.51** \| 33.4 | 3.66 \| 64.2 | **1.53** \| 62.0 | 2.73 \| 74.6 | 58.5 |
| Hadiya, per link | 2.16 \| 16.9 | 3.35 \| 36.7 | 2.30 \| 36.3 | 2.85 \| 95.5 | 46.4 |
| **Hadiya, network** | 1.70 \| **14.4** | **2.83** \| **26.7** | 1.77 \| **24.8** | **2.57** \| **73.2** | **34.8** |

Which part of hers matters (rare large errors, from `results_widen_check.txt`):

- **Without quiet-weighting:** 80.4 on average, against 34.8 with it. This is the main idea, and it is known.
- **Without surprise:** 39.1 on average. Surprise helped in calm, busy and shock worlds (−3.5, −11.0, −18.1). It hurt in the mixed world (+15.2), where busy spells look like surprises.

## What this means

1. **Trust the quiet moments.** A fast round trip is almost a clean look at the other clock. Every good method, mine included, is built on this.
2. **Weigh rather than choose.** Huygens and NTP keep the best few exchanges and throw the rest away. Weighting every exchange by its quietness kept more information and cut her rare large errors.
3. **Surprise needs care when the network is also noisy.** In the mixed world, her surprise sometimes fired on a busy spell, not a real rate jump.
4. **For Hadiya as a being:** to keep her own sense of time true with others, she should listen most closely in calm moments, forget old impressions quickly, and agree with the whole family, not just one voice.

## The remaining gap

- My Huygens is simplified. The real one uses coded probe pairs and a support-vector filter to find clean exchanges, and reports tens of nanoseconds with hardware time stamps.
- Chrony, PTP with hardware time stamps, and recent systems were not tested.
- Path asymmetry was small and fixed. Real asymmetry can be large and cannot be seen by any method that only exchanges messages.

## What would change my mind

- If the full Huygens filter, or chrony's estimator, matched or beat her rare large errors in these worlds.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 clocks.py        # about 25 minutes on 4 cores
OMP_NUM_THREADS=1 python3 widen_check.py   # about 30 minutes
```

## Sources

- Mills, "Internet Time Synchronization: the Network Time Protocol", IEEE Transactions on Communications, 1991.
- Geng et al., "Exploiting a Natural Network Effect for Scalable, Fine-grained Clock Synchronization" (Huygens), NSDI 2018: https://www.usenix.org/conference/nsdi18/presentation/geng
- US patent 7,860,205, "Clock synchronization using a weighted least squares error filtering technique".
- Paxson, "On Calibrating Measurements of Packet Transit Times", SIGMETRICS 1998.
