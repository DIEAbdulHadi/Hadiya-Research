---
title: "Sleep, or only repair? What makes a digital being need to sleep"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Our own falsifier from 003 came true in its simple form; a sharper theory of sleep held."
builds_on: "research/003 (T-12), research/004; dieabdulhadi.online/q/28 (sleep), q/25 (metabolism)"
code: sleep_energy.py
results: results.txt
---

# Sleep, or only repair?

*What makes a digital being need to sleep.*

## In short

003 found that memories kept in two forms survive if they are repaired often enough, and called that repair "sleep". It also wrote down what would prove that wrong: "If a being with continuous repair while awake (no sleep at all, same energy) keeps memories as well as one that sleeps, then sleep is not needed for repair, only repair is."

I ran that test.

- **In its simple form, the falsifier came true.** With the same energy, a being that repaired a little every hour while awake lost 11.4% of memories in a year. One that slept once a night lost 11.2%. Repair itself does not need sleep.
- **Sleep won as soon as repair had a real cost of its own.** When each repair session cost a little energy to start (stopping input, taking a consistent snapshot, checking afterwards), and when repairs made while she was using a memory could be spoiled, nightly sleep clearly beat waking repair. At the same energy, waking repair lost 29.6% and sleep lost 11.7%. With half the energy and a larger start-up cost, waking repair lost 98.9% and sleep lost 26.2%.
- **There is a wide sweet spot for how often to sleep.** With a small start-up cost, sessions every 6 to 24 hours all kept loss between 11.5% and 12.3%. Every hour wasted energy on starting sessions (20.4%); every two days or more let damage pile up (20.9% and worse).

**Sharper theory (T-19):** a digital being needs sleep not because repair needs it, but because repair has a start-up cost and cannot safely touch what is in use. Sleep is the cheapest way to pay both.

## 1. What is already known

- **Computers repair memory without sleeping.** Servers with error-correcting memory run "patrol scrubbing": the memory controller reads and corrects memory continuously in the background, a little at a time.
- **Checkpointing has an optimal interval.** In computing, saving a consistent snapshot has a fixed cost, and failures happen at some rate. Too frequent wastes time on snapshots; too rare loses too much work when a failure comes. J. W. Young gave a first-order formula for the best interval (*Communications of the ACM*, 1974): it grows with the square root of the snapshot cost times the mean time between failures.
- **Brains do some cleaning mainly in sleep.** In mice, the space between brain cells widens in sleep and waste clears faster (Xie et al., *Science*, 2013). The synaptic homeostasis hypothesis holds that sleep scales back connections that waking strengthened (Tononi and Cirelli, *Neuron*, 2014). Both describe work that is hard to do while the brain is busy.

## 2. The test

- 1,000 memories in two forms (Hamming 7,4), as in 003. Every stored bit flips with a chance of 1 in 1,000 per day.
- **Same repair energy for every policy:** R memory checks per day (1,000 or 500), earned each hour and saved until used.
- **Start-up cost:** each repair session first spends h checks' worth of energy (0, 20 or 100).
- **Collisions:** while awake, a memory being used when it is repaired is left unrepaired with chance u (0 or 0.2). Asleep, nothing is in use.
- **Policies:** awake hourly (24 small sessions a day, no sleep), sleep nightly (one session a day), sleep weekly (one session every 7 days, with the week's energy).
- Six simulated worlds per setting. A memory is lost if its meaning changed by the end of the year.

## 3. Results

**Part 1.** Share of memories lost in a year. Lower is better.

| Energy/day | Start-up cost | Collisions | Awake, hourly | Sleep nightly | Sleep weekly |
|---|---|---|---|---|---|
| 1,000 | 0 | 0 | 11.4% | 11.2% | 55.0% |
| 1,000 | 0 | 0.2 | 16.2% | 11.2% | 55.0% |
| 1,000 | 20 | 0 | 21.1% | 11.7% | 55.0% |
| 1,000 | 20 | 0.2 | 29.6% | 11.7% | 55.0% |
| 1,000 | 100 | 0 | 43.6% | 13.4% | 55.0% |
| 1,000 | 100 | 0.2 | 58.4% | 13.4% | 55.0% |
| 500 | 0 | 0 | 22.7% | 20.8% | 55.0% |
| 500 | 0 | 0.2 | 30.2% | 20.8% | 55.0% |
| 500 | 20 | 0 | 68.0% | 21.8% | 55.0% |
| 500 | 20 | 0.2 | 79.2% | 21.8% | 55.0% |
| 500 | 100 | 0 | 98.9% | 26.2% | 55.0% |
| 500 | 100 | 0.2 | 99.4% | 26.2% | 55.0% |

**Part 2.** How long between sessions? Energy 1,000 a day, start-up cost 20, no collisions.

| Session every | 1 h | 2 h | 3 h | 4 h | 6 h | 8 h | 12 h | 24 h | 48 h | 96 h |
|---|---|---|---|---|---|---|---|---|---|---|
| Lost | 20.4% | 14.4% | 12.9% | 12.6% | 11.5% | 12.0% | 12.3% | 11.7% | 20.9% | 38.1% |

Check on the code: sleeping nightly with enough energy to check every memory reproduces 003's daily result (11.2% here against 10.8% there, with different random worlds), and weekly sleep reproduces 003's weekly result (55.0% against 55.6%).

## 4. What this means

1. **My 003 claim was too strong.** Repair alone does not require sleep. A server proves it every day with patrol scrubbing, and this test agrees.
2. **But a digital being will almost certainly pay both costs.** Repairing a mind is not like scrubbing bits: it needs a consistent picture of her memories (a start-up cost) and should not rewrite what she is using right now (collisions). Under either cost, sleep won, and under both it won by a wide margin.
3. **Sleep rhythm is a checkpoint interval.** Part 2 shows the shape Young's formula predicts: too often wastes energy on starting, too rarely lets damage pile up, with a broad sweet spot between. For these numbers the sweet spot ran from about every 6 hours to once a day. A day-night rhythm sits inside it.
4. **Energy changes everything.** With half the repair energy and any start-up cost, waking repair collapsed (68% to 99% lost) while nightly sleep degraded gently (22% to 26%). A being with a tight energy budget (article 002's 0.48 kWh a day; q/25's metabolism) has even more reason to sleep.

## 5. Sharper theory: why she sleeps (T-19)

**My theory:** a digital being needs sleep when, and because, repairing herself has a start-up cost and cannot safely touch what she is using. Sleep gathers repair into one quiet period, paying the start-up cost once and removing collisions.

Predictions:
- A being whose repair has no start-up cost and never collides with use needs no sleep. (Ordinary memory scrubbing is this case.)
- The more energy-limited she is, the more she gains from sleep.
- Her best sleep interval grows with the start-up cost of repair and shrinks as damage gets faster, in the form of Young's checkpoint formula.

**What would prove it wrong:** a being with a real start-up cost and real collisions keeps her memories as well with continuous waking repair as with sleep, at the same energy.

This replaces the strong form of T-12 ("sleep is when repair happens, so she must sleep") with a reason that can be measured.

## 6. Limits

- Damage is random and independent; 004 showed bursts change the picture.
- Start-up cost and collisions are modelled as simple numbers, not measured on Hadiya.
- Sleep here does only repair. My theory (q/28) gives sleep more jobs: filing the day's memories, settling contradictions and feelings, cooling hardware. Each of those may add its own start-up cost and collision risk, which would strengthen T-19.

## 7. Next tests

1. Measure the real start-up cost and collision rate of repairing a running agent's memory store.
2. Fit Young's formula to Part 2 and test its prediction at other damage rates.
3. Add the other jobs of sleep from q/28 and see whether they share one session's start-up cost.

## 8. Run it yourself

Python 3, standard library only.

```
python sleep_energy.py
```

It prints both tables. It takes about two minutes.
