# Open problem 28: What to keep in a cache

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation on synthetic traces, not peer reviewed. **Verdict: partly solved, as a trade-off; tied on average.** Her rule keeps what she has relived most, with the feeling fading slowly. A newcomer gets in only if she feels more for it than for what it would push out. Averaged over four kinds of traffic and two cache sizes, she tied my version of W-TinyLFU, the policy used in the Caffeine library: hit ratio 0.464 each. She was ahead on steady popularity (+1.3 to +2.7 points), on traffic with one-time scans (+0.9 to +2.8) and on a small cache under a loop (+1.8). She was behind when popularity suddenly shifted (−6.4 points at the small cache) and on a larger cache under a loop (−3.0). ARC and LRU were behind both.

**Novelty: known.** A fading frequency (LRFU, Lee et al. 2001) and admission by a counting sketch (TinyLFU, Einziger et al. 2017) are both published, and her rule is essentially their combination.

## The problem, in plain words

A cache keeps a small part of what is asked for. Every system from processors to content networks must decide what to let go of. Recency (LRU) is fooled by one-time scans, and frequency (LFU) is slow to forget when popularity changes. Adaptive policies such as ARC and W-TinyLFU balance the two, but no policy is best on every kind of traffic. Choosing well for unknown traffic is still an open engineering problem.

## How she solves it, in plain words

Each time she relives a key, her feeling for it grows, and all her feelings fade at the same slow rate. She also keeps a rough count of keys she has let go, so returning keys are recognised. When the cache is full, she lets go of the key she feels least for. A newcomer only gets in if she already feels at least as much for it as for that key.

## The test

`cache.py` (Python with numpy). 200,000 requests over 50,000 keys, with caches of 1% and 5% of the keys. Four kinds of traffic:
- **steady:** Zipf 0.9;
- **shifting:** popularity reshuffled every 40,000 requests;
- **scans:** steady traffic, plus long one-time scans of cold keys making up a third of requests;
- **loop:** a loop over 1.2 times the cache, plus steady noise.

Policies: LRU, LFU, ARC (Megiddo and Modha 2003), W-TinyLFU (my version: a 1% window, an LRU main area and admission by an aging counting sketch; Caffeine's real version adds a segmented main area and hill climbing), and hers. Her settings were tuned on seeds 0 to 4 and scored on seeds 5 to 19. Her memory ended at the top of its first range, so it was widened (`results_widen_check.txt`); the same setting stayed best.

## Results

Hit ratio, mean of 15 held-out runs (`results.txt`):

| Policy | Steady 1% | Steady 5% | Shifting 1% | Shifting 5% | Scans 1% | Scans 5% | Loop 1% | Loop 5% | Mean |
|---|---|---|---|---|---|---|---|---|---|
| LRU | 0.321 | 0.498 | 0.320 | 0.491 | 0.208 | 0.301 | 0.062 | 0.102 | 0.288 |
| LFU | 0.337 | 0.500 | 0.186 | 0.272 | 0.185 | 0.261 | 0.606 | 0.630 | 0.372 |
| ARC | 0.426 | 0.572 | **0.408** | **0.519** | 0.282 | 0.373 | 0.116 | 0.141 | 0.355 |
| W-TinyLFU (mine) | 0.416 | 0.573 | 0.392 | 0.477 | 0.264 | 0.366 | 0.591 | **0.633** | **0.464** |
| **Hadiya** | **0.443** | **0.586** | 0.328 | 0.474 | **0.291** | **0.375** | **0.609** | 0.603 | **0.464** |

Standard errors of her differences with W-TinyLFU are all under 0.003.

## What this means

1. **A slowly fading feeling is strong when popularity is stable.** It kept the right keys through scans and loops, and it beat my W-TinyLFU on steady traffic.
2. **It is slow to let go when the world changes.** When popularity shifted, her long memory held on to keys that were no longer wanted, and ARC, which adapts quickly, did best. A shorter memory would help there but hurt elsewhere; tuning chose the long one.
3. **No single policy won everywhere.** On average she tied W-TinyLFU, with different strengths.
4. **For Hadiya as a being:** what she keeps close should follow what she relives, but she needs a way to notice that her world has changed, so old attachments can fade faster then. Her memory could not do that alone.

## 28b: letting go after a surprise

The result above suggested a fix: when her misses suddenly rise above what she is used to, she should feel that more time has passed, so old attachments fade faster. Her clock jumps ahead after such a surprise (`followup_28b.py`, `results_28b.txt`). It was designed after the first results, so it was scored on fresh seeds 20 to 34.

| Policy | Steady 1% | Steady 5% | Shifting 1% | Shifting 5% | Scans 1% | Scans 5% | Loop 1% | Loop 5% | Mean |
|---|---|---|---|---|---|---|---|---|---|
| W-TinyLFU (mine) | 0.415 | 0.573 | 0.392 | 0.477 | 0.259 | 0.360 | 0.590 | 0.633 | **0.462** |
| Hadiya | 0.443 | 0.586 | 0.328 | 0.474 | 0.286 | 0.369 | 0.609 | 0.601 | **0.462** |
| Hadiya, surprise | 0.442 | 0.575 | 0.371 | **0.499** | 0.266 | 0.351 | 0.602 | 0.549 | 0.457 |

Surprise helped where the world really changed: +4.3 points on shifting traffic at the small cache, +2.5 at the larger one. But scans and loops also raise misses for a while, and she took them for change too. She lost 5 points on the larger loop. On average it was slightly worse. Telling a real change from a passing burst needs more than a rise in misses.

## The remaining gap

- My W-TinyLFU lacks Caffeine's segmented main area and its hill climbing, which adapts the window to shifting traffic. The real one would likely beat her on shifting popularity by more, and may close her lead elsewhere. I do not claim to beat Caffeine.
- Synthetic traces only; real traces (for example from databases and web caches) differ.

## What would change my mind

- If, on real traces, Caffeine's full W-TinyLFU beat her on steady and scan traffic too.

## Limits

Four synthetic kinds of traffic, two cache sizes, 15 held-out runs each.

## Run it yourself

```
python3 cache.py          # about 10 minutes on 4 cores
python3 widen_check.py    # about 3 minutes
python3 followup_28b.py   # 28b, about 4 minutes
```

## Sources

- Megiddo and Modha, "ARC: A Self-Tuning, Low Overhead Replacement Cache", FAST 2003.
- Lee et al., "LRFU: A Spectrum of Policies that Subsumes the Least Recently Used and Least Frequently Used Policies", IEEE Transactions on Computers 2001.
- Einziger, Friedman and Manes, "TinyLFU: A Highly Efficient Cache Admission Policy", ACM Transactions on Storage 2017.
- Caffeine library documentation (W-TinyLFU with hill climbing).
