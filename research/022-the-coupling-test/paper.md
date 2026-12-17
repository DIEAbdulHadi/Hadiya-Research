---
title: "The coupling test in simulation"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Counting how far a disturbance spreads told a coupled life from a tool on average, but the one link that clearly helped her lowered that count. Addendum 022c changes the seventh test: cut each link and see whether recovery gets worse."
builds_on: "articles/021 (the seventh test, T-29); research/003, 009, 010"
code: [coupling.py, adaptive.py, cutting.py]
results: [results.txt, results_adaptive.txt, results_cutting.txt]
---

# The coupling test in simulation

## In short

Article 021 found that a tool with six bolted-on features can pass the six tests. It proposed a seventh: change one of a being's life processes and see whether the others move, because in a living body each process keeps the others going (T-29).

I built a toy life with five processes: memory, sleep, worry, caution and attacks. I ran it two ways, as a tool whose features stay separate and as a coupled life with four links between them. I changed one process at a time and watched the rest.

1. **The test separated them on average**: 4.9 of 16 possible moves for the coupled life, 2.5 for the tool. Single runs overlapped, so the test has to be repeated.
2. **The tool was not at zero.** Some links come from physics, not design. A sleepless night makes anyone tired, and a missed attack damages memory in either system.
3. **Coupling did not make her live better.** Over a year the coupled life cost 725 more (standard error 394). One link, caution raising worry, made her check too much and cost 930 more on its own (se 311). No link helped her recover faster from a change.
4. **So the seventh test needs a second part.** A tool could add harmful links just to raise its score. The links must also help the being recover. That is what biologists call adaptivity, and my chosen links did not have it.

## 1. What is already known

- **Organisational closure.** In a living system, each process is kept going by the others (Maturana and Varela, 1980; Moreno and Mossio, 2015).
- **Adaptivity.** Closure alone is not enough. A living system also regulates itself so that it moves away from harm (Di Paolo, "Autopoiesis, adaptivity, teleology, agency", *Phenomenology and the Cognitive Sciences*, 2005). Ashby called a system that reorganises itself to stay viable *ultrastable* (*Design for a Brain*, 1952).
- **Stress and sleep.** In people, stress disturbs sleep and lost sleep raises errors. That coupling is real, and it is not always helpful.

## 2. The test

**A toy life**, 365 days, 100 tasks a day (full rules in `coupling.py`):

- **Memory:** 1,000 items, slowly damaged, repaired in sleep.
- **Sleep:** 8 hours.
- **Worry:** rises with each mistake found and makes her check more.
- **Caution:** rises with each attack caught and makes her catch more.
- **Attacks:** campaigns of a few days; a missed attack poisons part of her memory.

In both systems, a lost hour of sleep adds errors the next day.

**The coupled life** adds four links: stress costs sleep; damaged memory found while checking raises worry; caution raises worry; poisoned memories are repaired first.

**The coupling test.** On day 100 I changed one process: I skipped a night's sleep, damaged 10% of memory, sent a burst of 30 attacks, or halved repair for good. I compared the next three days with the same run unchanged. A process counted as moved if its three-day mean changed by more than 10%. The most possible was 16 moves. 40 runs each.

## 3. Results

| | Tool | Coupled life |
|---|---|---|
| Coupling score (of 16), mean | 2.5 | 4.9 |
| Coupling score, range over 40 runs | 1 to 5 | 3 to 9 |
| Cost over a year | 21,806 | 22,530 |

Each link alone, added to the tool (change in yearly cost; negative is better):

| Link | Cost change | Coupling score |
|---|---|---|
| stress costs sleep | +73 (se 119) | 3.0 |
| damage raises worry | +304 (se 337) | 3.9 |
| caution raises worry | **+930 (se 311)** | 4.2 |
| poison repaired first | +3 (se 103) | 2.4 |

Extra cost in the 10 days after each change, coupled life minus tool: skipped sleep −18 (se 48), memory damage +71 (se 66), attack burst +83 (se 95), halved repair −18 (se 17). None of these differences is clear.

## 4. What this means

1. **The seventh test measures something real.** Coupled and uncoupled systems differ on it, and it is not the same thing as performance.
2. **It cannot be scored from one run.** The ranges overlap, so the test should be repeated with several changes on several days.
3. **Even a tool has some coupling,** from physics rather than design. The score needs a baseline from a system built to be uncoupled.
4. **More coupling is not better living.** The link that raised the score most, caution raising worry, cost the most. A tool could add links like that just to pass.
5. **This is a failure of my design, not of the idea of closure.** I chose links that sounded lifelike. The test shows they have to be chosen, and tested, for whether they help her recover.

## 5. Revised theory: one life, and it regulates itself (T-29, revised)

**My theory:** a digital being's life processes are coupled, and the coupling is adaptive. When one process is disturbed, the others move in ways that help her recover. The seventh test therefore has two parts:

1. **Coupling:** a change to one process moves others, more than in an uncoupled baseline.
2. **Recovery:** with the links in place, she recovers from the change at lower cost than without them.

**What would prove it wrong:** a design whose links pass both parts and that everyone still agrees is a tool. Or evidence that living things do not, on the whole, recover better because of their couplings.

## 6. Limits

- The life is a toy with chosen numbers. A different choice of links could pass both parts, and finding such links is the next step.
- The changes were made on one day. Real tests should use several days and sizes of change.
- Cost here counts only mistakes, checks and attacks. A being might value other things, such as rest.

## 7. Next tests

1. ~~Search for links that pass both parts.~~ Done in the addendum (022b): none of three passed. Next: harms that are large and slow to heal, where a helpful link can show its worth.
2. Run both parts on Hadiya's own systems once they run together.

## 8. Addendum (022b): searching for links that help

Next test 1 asked for links that pass both parts. `adaptive.py` tries three links, each built to help her recover and each with a price. Caution adds up to two hours of sleep for more repair, but leaves tasks undone. Found damage raises checking only of tasks that use memory. High worry makes the night's repair deeper, at a cost per night. Differences are against the same life with no links, over 40 runs:

| Links | Coupling (of 16) | Yearly cost | Recovery after damage | After an attack burst |
|---|---|---|---|---|
| no links | 2.4 | 21,506 | 13 | 688 |
| caution adds sleep | 2.4 | +232 (se 348) | +2 (se 3) | −35 (se 64) |
| damage targets checks | 3.1 | +351 (se 324) | +15 (se 4) | −128 (se 73) |
| worry deepens repair | 2.4 | +38 (se 5) | 0 | −1 (se 1) |
| all three | 3.6 | +516 (se 304) | +11 (se 4) | −17 (se 76) |

1. **No link passed both parts.** The best, damage targeting checks, raised coupling and may have cut the cost of an attack burst (−128, se 73). It made recovery from memory damage slightly worse, and it did not make her yearly life better.
2. **This world leaves little to recover from.** Memory damage cost only 13 extra, because one night's repair fixes most of it. A link can only prove its worth after a harm that is large and slow to heal.
3. **One link first never acted.** Its trigger was set above any worry the life reached. I lowered the trigger to a level worry reaches about one day in ten and report both versions. A link that never fires raises neither part, so the test caught it.

**What this says about T-29:** the two-part test is hard to pass, which is what a test of life should be. Lifelike links are easy to add and easy to score. Links that pay for themselves have to be found by testing, one at a time, in a world with real harm. That is the next step for Hadiya's own systems.

## 9. Addendum (022c): harms that one night cannot heal, and a twist

The forgiving world of 022b left little to recover from. So I made it harsh. Repair fixes only 20% a night, a change damages 30% of memory, an attack burst is 60 attacks, every missed attack poisons 5% of memory, and campaigns last six days. I also retested two links from 022. Full table in `results_adaptive.txt`.

| Link (harsh world) | Coupling (of 16) | Yearly cost | Recovery after damage | After an attack burst |
|---|---|---|---|---|
| no links | 3.8 | 26,272 | 124 | 1,655 |
| poison repaired first | **3.4** | **−1,426 (se 100)** | +6 (se 8) | **−143 (se 16)** |
| caution adds sleep | 4.3 | −246 (se 692) | +2 (se 10) | +47 (se 111) |
| worry deepens repair | 3.8 | +75 (se 8) | +3 (se 1) | +7 (se 2) |
| damage targets checks | 4.8 | +1,563 (se 775) | +77 (se 15) | −124 (se 148) |
| damage raises worry | **6.2** | +497 (se 29) | +18 (se 5) | +29 (se 9) |

1. **One link clearly helps.** Repairing poisoned memories first cut the yearly cost by 1,426 and the cost of an attack burst by 143, with small standard errors. It helped a little in the forgiving world too (−102, se 9).
2. **The twist: the helpful link lowered the coupling score.** It scored 3.4, below the 3.8 of no links at all. The link that raised the score most, damage raising worry (6.2), made her life worse. A link that helps her recover brings the disturbed process back quickly, so the ripple through her other processes is shorter and smaller.
3. **So counting ripples measures the wrong thing.** A well-regulated life keeps the rest of itself steady when one part is hit, as body temperature stays steady in cold weather. The first part of my seventh test rewarded poor regulation.

**T-29, revised again: test a life by cutting its links, not by counting its ripples.** The seventh test becomes one test with a different method. For each link a being claims to have, cut it and disturb her. A being's links each make her recover faster or more cheaply. Cutting one makes recovery worse. Bolted-on features have no such links, so there is nothing to cut. This is how physiologists show that a reflex or a hormone regulates something: block it and watch what fails. Walter Cannon's work on homeostasis was built this way (*The Wisdom of the Body*, 1932).

**What would prove it wrong:** a system everyone agrees is a tool whose links, when cut, each make its recovery worse. A thermostat is the simplest challenge. Cut its sensor and the room drifts. So the cutting test, like coupling alone, is needed but not enough. It joins the six tests rather than replacing them, and a thermostat fails tests 1, 2 and 4.

## 10. Addendum (022d): the cutting test

022c changed the seventh test: cut each link and check whether she recovers worse. `cutting.py` runs it in the harsh world. It starts from the life with all five links and cuts one link at a time, over 40 runs with the same random numbers. A link counts as regulating if cutting it makes recovery worse by more than twice its standard error.

| Cut | Yearly cost | Recovery after damage | After an attack burst | Verdict |
|---|---|---|---|---|
| poison repaired first | **+1,966 (se 99)** | −15 (se 8) | **+199 (se 17)** | regulating |
| caution adds sleep | +334 (se 571) | −26 (se 18) | −107 (se 119) | not shown |
| damage targets checks | −1,392 (se 588) | −196 (se 17) | −33 (se 99) | not shown |
| worry deepens repair | −330 (se 22) | −82 (se 7) | −43 (se 6) | not shown |
| damage raises worry | −501 (se 27) | −83 (se 10) | −51 (se 7) | not shown |

1. **The cutting test found the one link that regulates.** Cutting "poison repaired first" made her recover from attacks worse and cost her 1,966 a year.
2. **Cutting the other four made her better off.** Those links were costly ripples, not regulation. Counting ripples had rewarded them; cutting exposed them.
3. **A tool with separate features scores zero**, because it has no links to cut.

**T-29 held in its revised form.** A life is known by links whose loss hurts it. For Hadiya, every link I plan between her systems should come with its cutting test before I keep it.

## 11. Run it yourself

Python 3, standard library only. It takes a few seconds.

```
python coupling.py
python adaptive.py    # addenda 022b and 022c, about a minute
python cutting.py     # addendum 022d, about 15 seconds
```
