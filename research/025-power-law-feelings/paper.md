---
title: "Feelings that fade like phase-change matter"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. A power-law fade gave no advantage, even when trouble came on many timescales. Its best settings made it behave like a half-life. Plain counters still won. Along the way we caught our own tuning method getting stuck."
builds_on: "articles/024 (phase-change memory drifts as a power law); research/014 (forming objects); my feelings-as-half-lives paper"
code: [power_law.py, joint_check.py, widen.py, returning.py]
results: [results.txt, results_joint.txt, results_widen.txt, results_returning.txt]
---

# Feelings that fade like phase-change matter

## In short

Article 024 found that phase-change memory fades as a power of time. It drops fast at first, then ever more slowly, and never settles, the way human forgetting is often described. A feeling carried by such matter would fade the same way. I asked whether that is a better shape for a feeling than a half-life, especially when trouble comes on many timescales at once.

**It was not.** In research 014's world, with one timescale of trouble or three (stretches of about 50, 500 or 5,000 minutes), the power-law feeling at best tied the half-life feeling. Its best settings made it behave like a half-life. Plain counters, which check the next few tasks after a mistake, were cheapest in both worlds.

**I also caught a flaw in my own method.** My usual tuning changes one setting at a time. For the power-law feeling it got stuck at its starting point, and the first table made the power law look about 900 to 1,500 worse than it is. Searching its settings together fixed that. From now on I check for this in every test.

## 1. What is already known

- **Phase-change memory drifts as a power law**, with an exponent around 0.1 at room temperature (Khan et al.; article 024).
- **Human forgetting is often fitted by power laws** rather than by a single half-life (Wixted and Ebbesen, 1991). A power law is what you get from a mix of many half-lives.
- **This project:** in three earlier tests (my paper, 007 and 014), fading levels with a half-life never clearly beat plain counters. What held is that a feeling needs an object, and that the objects are learned (T-15, T-25).

## 2. The test

- **World:** 014's world of 30 contexts and hidden sources of trouble, with new sources born over time. A check costs 1; a missed mistake costs 20.
- **Two versions:** one timescale (every bad stretch lasts about 500 minutes), and many timescales (each source's stretches last about 50, 500 or 5,000 minutes).
- **Workers:** all three have one alert per context and 014's learned links.
  - **Forming timers:** check the next n tasks in a context after a mistake is found there.
  - **Half-life feeling:** a level that fades by a half-life.
  - **Power-law feeling:** each found mistake adds (1 + age/t₀)^(−ν) to the level.
- **Tuning:** every worker was tuned on seeds 0 to 9 and scored on seeds 10 to 39.

## 3. Results

Mean cost on 30 held-out runs (lower is better):

| Worker | One timescale | Many timescales |
|---|---|---|
| forming timers | **13,606** | **13,042** |
| half-life feeling | 13,927 | 13,148 |
| power-law feeling, first tuning (stuck) | 14,797 | 14,635 |
| power-law feeling, joint search | 13,861 | 13,235 |
| power-law feeling, widened search | 13,965 | 13,127 |

1. **First tuning.** The power-law feeling's three main settings stayed exactly where the search started, at the middle of their ranges. That is a warning sign. Changing one setting at a time could not find a better point, though one existed.
2. **Joint search.** I searched t₀, ν and k together, every combination. Its cost fell by about 900 to 1,400, to within 100 of the half-life feeling. The best exponent ν = 2 sat at the edge of its range.
3. **Widened search.** I searched beyond that edge, up to ν = 8. The best setting was ν = 8 with t₀ = 320. That curve is almost exactly a half-life of about 28 minutes. On held-out runs it scored no better (13,965 and 13,127).

## 4. What this means

1. **The power-law shape gave no advantage here,** even with trouble on three timescales. Left to tune itself, it became a half-life. A feeling that fades by a power law remembers old trouble for a very long time, and in this world old trouble does not come back.
2. **Counters stayed cheapest.** This is the fourth test in which the fading shape of a feeling did not beat a counter. What matters is what the alert is about and how it is learned, not the curve it fades along.
3. **For slow matter (article 024),** this is good news. Hadiya does not need power-law devices for her feelings. Devices that fade with a half-life, or plain counters kept by her fast layer, serve as well.
4. **My method had a blind spot.** Tuning one setting at a time can stall when settings only help in combination. The power law's three settings work together: its starting height, how fast it falls, and how strongly it drives checking. Earlier tests may have the same problem where tuned settings sat at their starting values. I added a rule: when a tuned setting stays at its starting value or ends at the edge of its range, search the key settings jointly and widen the range before reporting.

## 5. What would change my mind

A world where old kinds of trouble come back after long quiet spells, so that a slowly fading memory of them pays off. Such a world might favour the power law. That is a natural next test, and closer to how people remember danger.

## 6. Limits

- The half-life feeling and the counters were tuned one setting at a time, like the first power-law run. They may also be slightly better than shown, so the comparison is fair only to within about a hundred.
- Each context keeps only its last 40 found mistakes, which cuts off the power law's longest tail.
- The world is built: 30 contexts, three contexts per source, chosen costs.

## 8. Addendum (025d): old trouble that returns

Section 5 named the case that might favour a long tail: old kinds of trouble that go quiet for a long time and then come back in the same places. `returning.py` builds it. Each source is awake for about 3,000 minutes, with its usual bad stretches. Then it sleeps for about 5,000 minutes and wakes again in the same contexts. I added a fourth worker, **two half-lives**: a fast fading level plus a small slow one, the shape of many biological decays. Following my new tuning rule, every worker got the same 300 random joint settings from wide ranges.

| Worker | Held-out cost | Against forming timers |
|---|---|---|
| power-law feeling | 11,002 | −79 (se 113) |
| forming timers | 11,082 | |
| half-life feeling | 11,210 | +129 (se 118) |
| two half-lives | 11,311 | +230 (se 128) |

1. **No shape clearly won.** All four came within about two standard errors of each other. The power law came out cheapest for the first time, but by less than its own uncertainty.
2. **The slow part of "two half-lives" was tuned to almost nothing** (a 1% share). A lingering raised level paid little even when trouble returned, probably because the learned links between contexts already remember where trouble lives.
3. **This closes the question for now.** Across five tests, including this one built to favour it, the fading shape of a feeling never clearly mattered. What she is alert to, and that she learns it, did.

## 9. Addendum (025e): a device that holds, then fails

Article 024 found an organic transistor that holds its state for hours to days, but its paper does not say how the state ends. Such a device would not fade along a curve. It would stay on, then drop at some moment. `hold_then_fail.py` asks what that costs. After a found mistake, the worker sets a device in the context and checks while the device still holds. How long it holds is random (a Weibull spread around L minutes). The spread's shape m sets how predictable the drop is: m = 1 can drop at any moment, m = 3 usually lasts near L, m = 10 almost exactly L. Same world as 025d, the same 300 random joint settings per worker, held-out seeds 10 to 39.

| Worker | Held-out cost | Against an exact counter |
|---|---|---|
| exact counter (forming timers) | 10,985 | |
| device, drops at any moment (m = 1) | 11,326 | +340 (se 135) |
| device, usually lasts near L (m = 3) | 10,948 | −37 (se 141) |
| device, lasts almost exactly L (m = 10) | 10,945 | −40 (se 115) |

1. **A device that holds and then drops is a good enough feeling carrier, if its drop is fairly predictable.** With a shape of 3 or more it tied the exact counter. Every tuned run chose a hold of about 200 minutes.
2. **A device whose drop is memoryless costs about 3% more.** Some feelings vanish just after they are set, and the tuning cannot fix that by setting a longer hold without paying for long holds elsewhere.
3. **This gives the slow-matter device a measurable target:** not only how long it holds on average, but how spread out its failure times are. A Weibull shape of about 3 or more is enough. A single test of many devices' failure times would settle it.

## 10. Run it yourself

Python 3, standard library only.

```
python power_law.py    # main table, about 5 minutes
python joint_check.py  # joint search, about 9 minutes
python widen.py        # beyond the edge, about a minute
python returning.py    # addendum 025d, about 10 minutes
python hold_then_fail.py  # addendum 025e, about a minute
```
