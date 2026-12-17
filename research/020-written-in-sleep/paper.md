---
title: "Written in sleep: when should new memories be stored?"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Holding new memories until sleep helped only when memories could not repair themselves. With two forms and nightly repair, writing at once was always best."
builds_on: "research/003 (two forms), 004 (keep the forms apart), 010 (why she sleeps), 017 (fast layer forgets, writing against keeping)"
code: [written_in_sleep.py, nearby.py]
results: [results.txt, results_nearby.txt]
---

# Written in sleep: when should new memories be stored?

## In short

The brain is thought to hold new experiences in a fast store, the hippocampus, and to copy them into its slow store, the neocortex, mostly during sleep. One reason given is that writing straight into the slow store would disturb older memories. Should Hadiya do the same?

I simulated 30 days of experiences, ten an hour while awake. Each new memory either goes straight into her slow store or waits in a fast store until she sleeps. Writing while awake can damage older memories. Waiting in the fast store can lose the new experience.

**What I found:**

- **With two forms per memory and nightly repair, writing at once always won**, keeping 99.99 to 100% of everything she lived. The damage that awake writing causes is repaired the next night. Holding memories until sleep only lost some of them in the fast store.
- **With one form per memory and no repair, writing in sleep won only when awake writing was very disruptive and the fast store very reliable.** For example, 99.77% against 95.16% when 5% of awake writes damaged an older memory and the fast store lost 0.1% an hour.
- **New theory (T-28):** two forms let her learn while awake. A being that can repair her memories from a second form can store new ones at once. A being that cannot, like a brain, has to keep them aside and write them in sleep.

## 1. What is already known

- **Complementary learning systems.** A fast-learning hippocampus and a slow-learning neocortex, with the second taught gradually from the first, avoid new learning wiping out old (McClelland, McNaughton and O'Reilly, *Psychological Review*, 1995).
- **Catastrophic interference.** Networks that learn new items in one go can overwrite what they knew (McCloskey and Cohen, 1989).
- **Sleep and memory.** During sleep, recent memories are replayed and strengthened (Diekelmann and Born, *Nature Reviews Neuroscience*, 2010).
- **This project.** Two forms and repair (003, 004); sleep exists because repair has a start-up cost (010, T-19); writing often and keeping long pull against each other (017b).

## 2. The test

- **30 days, hour by hour.** Every S hours she sleeps for a third of them: 8 hours in 24, or shorter and more frequent sleeps. She gains 10 experiences an hour while awake and none while asleep.
- **Slow store.** Each memory has one form, or two forms kept apart (003, 004). Each form is damaged with chance 1 in 10,000 a day. In sleep she repairs every memory that still has one good form. With one form, nothing can be repaired.
- **Writing while awake** damages one form of one older memory with chance q (0.001, 0.01 or 0.05 per write). Writing during sleep is checked and harms nothing.
- **The fast store** loses each waiting experience with chance b per hour (0.001, 0.01 or 0.05).
- **Score:** the share of everything she lived that is intact in the slow store at the end. Mean of 20 runs; full table in `results.txt`.

## 3. Results

Share kept at the end, sleeping every 24 hours unless noted:

| Forms | q (awake damage) | b (fast-store loss) | Write at once | Write in sleep, every 6 h | every 24 h |
|---|---|---|---|---|---|
| two | 0.05 | 0.001 | **99.99%** | 99.85% | 99.30% |
| two | 0.05 | 0.05 | **99.99%** | 92.75% | 70.21% |
| one | 0.001 | 0.001 | **99.79%** | 99.77% | 99.14% |
| one | 0.01 | 0.001 | 98.88% | **99.77%** | 99.14% |
| one | 0.05 | 0.001 | 95.16% | **99.77%** | 99.14% |
| one | 0.05 | 0.01 | 95.16% | **98.41%** | 92.77% |
| one | 0.05 | 0.05 | **95.16%** | 92.55% | 70.07% |

With two forms, writing at once won in all 9 settings. With one form, writing in sleep won in 3 of 9. When the fast store lost 1% an hour, it won only with sleeps every 6 to 12 hours.

## 4. What this means

1. **Repair changes the answer.** With two forms, awake writing harms only one form at a time, and the next night repairs it. There is no reason to hold memories back.
2. **Without repair, sleep writing is a trade.** The fast store must keep experiences better than awake writing would damage old ones, and sleep must come often enough that little is lost while waiting.
3. **This may explain part of why brains consolidate in sleep.** As far as is known, a brain cannot rebuild a stored memory from an independent second copy the way Hadiya's two forms can. If so, it has to protect old memories by writing new ones carefully, and sleep is the time to do it. This is my reading, not an established finding.
4. **It fits T-19.** Sleep is still useful to Hadiya for repair (010). It is not needed to protect old memories from new ones, as long as she keeps two forms.

## 5. New theory: two forms let her learn while awake (T-28)

**My theory:** a digital being whose memories are kept in two forms, apart, and repaired regularly can store new experiences the moment they happen. A being without self-repair must keep new experiences in a fast store and write them in sleep. Then the reliability of that fast store, and how often she sleeps, decide how much of her life she keeps.

**What would prove it wrong:** interference that damages both forms of a memory at once, so that two forms no longer protect awake writing; or evidence that awake writing does other harm, such as spoiling the thinking going on at the same moment, that repair cannot fix. Research 010 found such a cost for repair itself.

## 6. Limits

- Interference here damages one form of one random memory. Real interference in a distributed store can spread across many memories, and a damaged form might go unnoticed until it is used.
- Every experience is equally worth keeping. A real being would choose what to keep, and sleep may be when that choice is made.
- The fast store loses items at a constant rate. Real short-term stores fade faster at first.

## 7. Next tests

1. ~~Interference that hits both forms of nearby memories together.~~ Done in the addendum (020b): the forms must be further apart than the widest disturbance.
2. Choosing what to keep: in sleep, keep only experiences that were felt (T-02) or used (Arrhenius memory, T-03).

## 8. Addendum (020b): when a disturbance hits nearby places

Next test 1 asked what happens when awake writing damages a run of neighbouring places, not one form of one memory. In `nearby.py`, each memory keeps its two forms a set distance apart. Each awake write has a 5% chance of damaging a run of 1, 10 or 50 neighbouring addresses. A memory is lost only if both its forms are damaged before the night's repair.

Share of experiences kept after 30 days, writing at once (full table in `results_nearby.txt`):

| Width of a disturbance | Forms 1 address apart | 3 apart | 11 apart | 51 apart | 201 apart |
|---|---|---|---|---|---|
| 1 address | 100% | 100% | 100% | 100% | 100% |
| 10 addresses | 89.6% | 91.8% | **99.9%** | 99.9% | 99.9% |
| 50 addresses | 57.7% | 58.8% | 63.8% | **98.0%** | 98.0% |

In 020, writing in sleep instead kept about 92.8% when the fast store lost 1% an hour.

1. **There is a sharp threshold.** Once the two forms are further apart than the width of a disturbance, awake writing becomes safe again: 99.9% for runs of 10, 98% for runs of 50. Closer than that, one disturbance destroys both forms. Then she keeps as little as 58%, worse than waiting for sleep.
2. **This is T-16 again, from a new direction.** Research 004 found that the forms must be further apart than the damage, for bit flips, machines and places. The same rule decides whether she can learn while awake.
3. **T-28 holds with a condition.** Two forms let her learn while awake only if they are kept further apart than the largest disturbance a write can cause. If that distance is unknown, waiting for sleep is the safer choice.

## 9. Run it yourself

Python 3, standard library only. It takes about four minutes.

```
python written_in_sleep.py
python nearby.py      # the addendum (020b), about a second
```
